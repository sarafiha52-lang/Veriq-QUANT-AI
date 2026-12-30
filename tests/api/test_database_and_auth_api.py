"""
Project Q-Veritas: MongoDB Persistence & User Authentication API Tests
Uses mongomock-motor to verify all 8 Beanie collections, JWT auth, and history CRUD
without requiring an external mongod daemon.
"""

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from mongomock_motor import AsyncMongoMockClient, AsyncMongoMockDatabase

from backend.core.config import settings
from backend.core.database import close_db, get_db_state, init_db, is_db_connected
from backend.main import app
from backend.models import (
    ALL_DOCUMENT_MODELS,
    AnalysisDocument,
    AuditLogDocument,
    DatasetDocument,
    ExperimentDocument,
    ModelRegistryDocument,
    PredictionDocument,
    QuantumJobDocument,
    UserDocument,
)
from backend.schemas.analysis import (
    AnalysisExecutionTimings,
    AnalysisResult,
    ScientificEvaluation,
)
from backend.schemas.compression import CompressionResponse
from backend.schemas.media import MediaMetadata
from backend.schemas.quantum import QuantumAnalyticsResponse
from backend.schemas.vision import TensorStats, ViTFeatureResponse
from backend.services.persistence.analysis_store import persist_image_analysis


@pytest_asyncio.fixture
async def mock_db():
    orig_list_collections = AsyncMongoMockDatabase.list_collection_names

    async def _compat_list_collection_names(self, *args, **kwargs):
        kwargs.pop("authorizedCollections", None)
        kwargs.pop("nameOnly", None)
        return await orig_list_collections(self, *args, **kwargs)

    AsyncMongoMockDatabase.list_collection_names = _compat_list_collection_names  # type: ignore[method-assign]
    client = AsyncMongoMockClient()
    connected = await init_db(client=client)
    assert connected is True
    assert is_db_connected() is True
    yield client
    await close_db()
    AsyncMongoMockDatabase.list_collection_names = orig_list_collections  # type: ignore[method-assign]


@pytest.mark.asyncio
async def test_all_eight_collections_registered(mock_db):
    assert len(ALL_DOCUMENT_MODELS) == 8

    ds = DatasetDocument(
        name="qv_synthetic_benchmark",
        version="1.0.0",
        source_type="synthetic",
        manifest_path="data/datasets/qv_synthetic_benchmark/1.0.0/manifest.json",
        sha256_hash="abc123",
        total_samples=36,
        unique_sources=6,
        split_counts={"train": 24, "val": 6, "test": 6},
    )
    await ds.insert()

    exp = ExperimentDocument(
        experiment_id="exp-test-001",
        dataset_name="qv_synthetic_benchmark",
        model_names=["LogisticRegression", "PennyLaneVQC"],
        metrics={"accuracy": 0.8333},
    )
    await exp.insert()

    reg = ModelRegistryDocument(
        model_type="image_classifier",
        version="1.0.0",
        artifact_path="artifacts/classifiers/vit_b16_supervised_head_1.0.0.joblib",
        artifact_sha256="def456",
    )
    await reg.insert()

    assert await DatasetDocument.count() == 1
    assert await ExperimentDocument.count() == 1
    assert await ModelRegistryDocument.count() == 1


@pytest.mark.asyncio
async def test_auth_register_login_me_and_audit(mock_db):
    headers = {"X-API-Key": settings.API_KEY}
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # Health reports DB connected
        health_res = await ac.get("/api/v1/health")
        assert health_res.status_code == 200
        assert health_res.json()["database"]["connected"] is True

        # Register user
        reg_res = await ac.post(
            "/api/v1/auth/register",
            headers=headers,
            json={
                "email": "Researcher@QVeritas.edu",
                "password": "StrongPassword123!",
                "full_name": "Dr. Ada Lovelace",
            },
        )
        assert reg_res.status_code == 201
        reg_data = reg_res.json()
        assert reg_data["user"]["email"] == "researcher@qveritas.edu"
        token = reg_data["access_token"]

        # Duplicate email rejected
        dup_res = await ac.post(
            "/api/v1/auth/register",
            headers=headers,
            json={
                "email": "researcher@qveritas.edu",
                "password": "StrongPassword123!",
            },
        )
        assert dup_res.status_code == 409

        # Wrong password rejected
        bad_login = await ac.post(
            "/api/v1/auth/login",
            headers=headers,
            json={
                "email": "researcher@qveritas.edu",
                "password": "WrongPassword!",
            },
        )
        assert bad_login.status_code == 401

        # Valid login
        login_res = await ac.post(
            "/api/v1/auth/login",
            headers=headers,
            json={
                "email": "researcher@qveritas.edu",
                "password": "StrongPassword123!",
            },
        )
        assert login_res.status_code == 200
        assert "access_token" in login_res.json()

        # /me with X-User-Token
        me_res = await ac.get(
            "/api/v1/auth/me",
            headers={**headers, "X-User-Token": token},
        )
        assert me_res.status_code == 200
        assert me_res.json()["email"] == "researcher@qveritas.edu"

        # Logout revokes active JWT server-side
        logout_res = await ac.post(
            "/api/v1/auth/logout",
            headers={**headers, "X-User-Token": token},
        )
        assert logout_res.status_code == 200
        assert logout_res.json()["logged_out"] is True

        revoked_me = await ac.get(
            "/api/v1/auth/me",
            headers={**headers, "X-User-Token": token},
        )
        assert revoked_me.status_code == 401

        # Audit logs recorded (register, duplicate, bad login, login, logout)
        assert await AuditLogDocument.count() >= 5


@pytest.mark.asyncio
async def test_database_unavailable_and_production_fail_closed(monkeypatch):
    # Unreachable URI in development degrades to 'unavailable'
    monkeypatch.setattr(settings, "ENVIRONMENT", "development")
    monkeypatch.setattr(settings, "MONGODB_URI", "mongodb://127.0.0.1:27999/?serverSelectionTimeoutMS=200")
    ok = await init_db()
    assert ok is False
    assert get_db_state() == "unavailable"

    # Unreachable URI in production must fail closed
    monkeypatch.setattr(settings, "ENVIRONMENT", "production")
    with pytest.raises(RuntimeError, match="Production MongoDB connection failed"):
        await init_db()
    await close_db()


@pytest.mark.asyncio
async def test_analysis_persistence_and_history_isolation(mock_db):
    headers = {"X-API-Key": settings.API_KEY}
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        u1 = await ac.post(
            "/api/v1/auth/register",
            headers=headers,
            json={"email": "u1@qveritas.edu", "password": "Password123!"},
        )
        u2 = await ac.post(
            "/api/v1/auth/register",
            headers=headers,
            json={"email": "u2@qveritas.edu", "password": "Password123!"},
        )
        t1 = u1.json()["access_token"]
        u1_id = u1.json()["user"]["user_id"]
        t2 = u2.json()["access_token"]

        sample_result = AnalysisResult(
            analysis_id="ana-test-uuid-001",
            timestamp="2026-11-12T14:00:00Z",
            media_metadata=MediaMetadata(
                filename="sample.png",
                mime_type="image/png",
                media_type="image",
                file_size_bytes=2048,
                dimensions=(224, 224),
            ),
            classical_vision=ViTFeatureResponse(
                model="vit_b_16",
                native_feature_dim=768,
                extracted_shape=[1, 768],
                l2_norm=1.0,
                projection_applied=False,
                intermediate_dim=None,
                feature_summary=TensorStats(mean=0.01, std=0.05, min_val=-0.2, max_val=0.3),
            ),
            compression=CompressionResponse(
                method="PCA",
                target_dim=4,
                compressed_shape=[1, 4],
                latent_vector=[0.1, -0.2, 0.3, -0.4],
                variance_explained_ratio=[0.4, 0.3, 0.2, 0.1],
                cumulative_variance=1.0,
            ),
            quantum_analytics=QuantumAnalyticsResponse(
                simulator_backend="default.qubit",
                qubit_count=4,
                ansatz="StronglyEntanglingLayers",
                layers=2,
                measurement_observables=["Z0", "Z1", "Z2", "Z3"],
                expectation_values=[0.25, -0.15, 0.4, -0.3],
                state_purity=1.0,
                execution_time_ms=8.4,
            ),
            scientific_evaluation=ScientificEvaluation(
                classification_label="EXPLORATORY_RESEARCH_RECORD",
                reference_distance_mahalanobis=1.75,
                anomaly_score_normalized=0.32,
                baseline_comparison={"confidence": 0.65, "entropy": 0.42},
            ),
            execution_timings=AnalysisExecutionTimings(
                validation_ms=1.0,
                ingestion_ms=2.0,
                vit_extraction_ms=12.5,
                compression_ms=1.2,
                quantum_circuit_ms=8.4,
                total_ms=25.1,
            ),
        )

        await persist_image_analysis(
            result=sample_result,
            user_id=u1_id,
            file_sha256="deadbeef" * 8,
            client_ip="127.0.0.1",
        )

        assert await AnalysisDocument.count() == 1
        assert await PredictionDocument.count() == 1
        assert await QuantumJobDocument.count() == 1

        # User 1 sees their record
        h1 = await ac.get("/api/v1/history", headers={**headers, "X-User-Token": t1})
        assert h1.status_code == 200
        assert h1.json()["count"] == 1
        assert h1.json()["records"][0]["id"] == "ana-test-uuid-001"

        # Detail read must serialize Beanie ObjectIds safely for JSON clients.
        detail = await ac.get(
            "/api/v1/history/ana-test-uuid-001",
            headers={**headers, "X-User-Token": t1},
        )
        assert detail.status_code == 200
        detail_data = detail.json()
        assert detail_data["record"]["id"] == "ana-test-uuid-001"
        assert detail_data["prediction"]["analysis_id"] == "ana-test-uuid-001"
        assert detail_data["quantum_job"]["analysis_id"] == "ana-test-uuid-001"
        assert "id" not in detail_data["prediction"]
        assert "id" not in detail_data["quantum_job"]

        # User 2 cannot see or delete User 1's record
        h2 = await ac.get("/api/v1/history", headers={**headers, "X-User-Token": t2})
        assert h2.status_code == 200
        assert h2.json()["count"] == 0

        d2 = await ac.delete(
            "/api/v1/history/ana-test-uuid-001",
            headers={**headers, "X-User-Token": t2},
        )
        assert d2.status_code == 403

        # User 1 deletes their record
        d1 = await ac.delete(
            "/api/v1/history/ana-test-uuid-001",
            headers={**headers, "X-User-Token": t1},
        )
        assert d1.status_code == 200
        assert await AnalysisDocument.count() == 0
        assert await PredictionDocument.count() == 0
        assert await QuantumJobDocument.count() == 0
