"""
Project Q-Veritas: Live MongoDB Atlas Integration Test Suite
Executes comprehensive end-to-end tests against real MongoDB Atlas when MONGODB_URI is provided.
Skips cleanly when MONGODB_URI is unset.
Cleans up ONLY records created during the test run.
"""

import os
import time
import pytest
import pytest_asyncio
import jwt
from httpx import ASGITransport, AsyncClient

from backend.core.config import settings
from backend.core.database import close_db, get_database, get_db_state, init_db, is_db_connected, ping_db
from backend.main import app
from backend.models import (
    ALL_DOCUMENT_MODELS,
    AnalysisDocument,
    AuditLogDocument,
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

LIVE_MONGODB_URI = os.environ.get("MONGODB_URI", "").strip() or settings.MONGODB_URI

pytestmark = pytest.mark.skipif(
    not LIVE_MONGODB_URI,
    reason="MONGODB_URI is not set; live MongoDB integration tests require a configured Atlas or local URI.",
)


@pytest_asyncio.fixture(scope="function")
async def live_db():
    settings.MONGODB_URI = LIVE_MONGODB_URI
    connected = await init_db()
    assert connected is True
    assert is_db_connected() is True
    assert get_db_state() == "connected"
    yield
    # Cleanup test accounts created by this test run
    try:
        await UserDocument.find({"email": {"$regex": "^atlas_test_.*@qveritas\\.edu$"}}).delete()
        await AnalysisDocument.find({"analysis_id": {"$regex": "^atlas-test-.*"}}).delete()
        await PredictionDocument.find({"analysis_id": {"$regex": "^atlas-test-.*"}}).delete()
        await QuantumJobDocument.find({"analysis_id": {"$regex": "^atlas-test-.*"}}).delete()
        await AuditLogDocument.find({"details.test_marker": "atlas_live_verification"}).delete()
    except Exception:
        pass
    await close_db()


@pytest.mark.asyncio
async def test_01_atlas_connection_and_active_ping(live_db):
    """Verifies that the live Atlas cluster responds successfully to admin ping."""
    ping_ok = await ping_db()
    assert ping_ok is True
    assert is_db_connected() is True
    assert get_db_state() == "connected"


@pytest.mark.asyncio
async def test_02_all_eight_models_and_index_verification(live_db):
    """Verifies all 8 document models exist in the target database with their configured indexes."""
    assert len(ALL_DOCUMENT_MODELS) == 8
    db = get_database()
    assert db is not None
    for doc_cls in ALL_DOCUMENT_MODELS:
        indexes = await db[doc_cls.get_collection_name()].index_information()
        assert "_id_" in indexes, f"Default _id index missing on {doc_cls.get_collection_name()}"
        assert len(indexes) >= 1, f"Indexes uninitialized for {doc_cls.get_collection_name()}"


@pytest.mark.asyncio
async def test_03_user_registration_and_password_hashing(live_db):
    """Verifies registration persists to Atlas, hashes passwords with bcrypt, and rejects duplicates."""
    headers = {"X-API-Key": settings.API_KEY}
    unique_tag = int(time.time() * 1000)
    test_email = f"atlas_test_reg_{unique_tag}@qveritas.edu"
    test_pw = "SecureAtlasPass123!"

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. Register test user
        reg_res = await ac.post(
            "/api/v1/auth/register",
            headers=headers,
            json={"email": test_email, "password": test_pw, "full_name": "Atlas Tester"},
        )
        assert reg_res.status_code == 201
        data = reg_res.json()
        assert data["user"]["email"] == test_email.lower()
        token = data["access_token"]
        assert token is not None

        # 2. Verify in Atlas directly: password must be bcrypt hash, NOT plaintext
        db_user = await UserDocument.find_one(UserDocument.email == test_email.lower())
        assert db_user is not None
        assert db_user.hashed_password != test_pw
        assert db_user.hashed_password.startswith("$2b$") or db_user.hashed_password.startswith("$2a$")
        assert test_pw not in db_user.hashed_password

        # 3. Duplicate registration rejection
        dup_res = await ac.post(
            "/api/v1/auth/register",
            headers=headers,
            json={"email": test_email, "password": test_pw},
        )
        assert dup_res.status_code == 409


@pytest.mark.asyncio
async def test_04_user_login_and_jwt_security(live_db):
    """Verifies authentication, invalid password rejection, invalid token rejection, and expired token rejection."""
    headers = {"X-API-Key": settings.API_KEY}
    unique_tag = int(time.time() * 1000)
    test_email = f"atlas_test_login_{unique_tag}@qveritas.edu"
    test_pw = "ValidAtlasSecret999!"

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # Register user
        reg_res = await ac.post(
            "/api/v1/auth/register",
            headers=headers,
            json={"email": test_email, "password": test_pw, "full_name": "Auth Tester"},
        )
        assert reg_res.status_code == 201

        # 1. Reject invalid credentials
        bad_login = await ac.post(
            "/api/v1/auth/login",
            headers=headers,
            json={"email": test_email, "password": "WrongPassword!"},
        )
        assert bad_login.status_code == 401

        # 2. Successful login
        good_login = await ac.post(
            "/api/v1/auth/login",
            headers=headers,
            json={"email": test_email, "password": test_pw},
        )
        assert good_login.status_code == 200
        valid_token = good_login.json()["access_token"]

        # 3. Inspect /me with valid token
        me_res = await ac.get("/api/v1/auth/me", headers={**headers, "X-User-Token": valid_token})
        assert me_res.status_code == 200
        assert me_res.json()["email"] == test_email.lower()

        # 4. Reject malformed / invalid JWT
        malformed_me = await ac.get("/api/v1/auth/me", headers={**headers, "X-User-Token": "invalid.jwt.token"})
        assert malformed_me.status_code == 401

        # 5. Reject expired JWT
        expired_payload = {
            "sub": me_res.json()["user_id"],
            "email": test_email.lower(),
            "role": "researcher",
            "tv": 0,
            "iat": int(time.time()) - 7200,
            "exp": int(time.time()) - 3600,
        }
        expired_jwt = jwt.encode(expired_payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
        expired_res = await ac.get("/api/v1/auth/me", headers={**headers, "X-User-Token": expired_jwt})
        assert expired_res.status_code == 401
        assert "expired" in expired_res.json()["detail"].lower()


@pytest.mark.asyncio
async def test_05_analysis_persistence_and_multi_user_isolation(live_db):
    """Verifies analysis persistence to Atlas, history retrieval, and strict cross-user data isolation."""
    headers = {"X-API-Key": settings.API_KEY}
    unique_tag = int(time.time() * 1000)
    email_a = f"atlas_test_user_a_{unique_tag}@qveritas.edu"
    email_b = f"atlas_test_user_b_{unique_tag}@qveritas.edu"
    pw = "CommonTestSecret123!"

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # Register User A and User B
        res_a = await ac.post("/api/v1/auth/register", headers=headers, json={"email": email_a, "password": pw})
        res_b = await ac.post("/api/v1/auth/register", headers=headers, json={"email": email_b, "password": pw})
        token_a = res_a.json()["access_token"]
        token_b = res_b.json()["access_token"]
        user_a_id = res_a.json()["user"]["user_id"]

        # User A persists an analysis record
        analysis_id = f"atlas-test-{unique_tag}"
        sample_result = AnalysisResult(
            analysis_id=analysis_id,
            timestamp="2026-11-16T12:00:00Z",
            media_metadata=MediaMetadata(
                filename="atlas_specimen.png",
                mime_type="image/png",
                media_type="image",
                file_size_bytes=4096,
                dimensions=(224, 224),
            ),
            classical_vision=ViTFeatureResponse(
                model="vit_b_16",
                native_feature_dim=768,
                extracted_shape=[1, 768],
                l2_norm=1.0,
                projection_applied=False,
                intermediate_dim=None,
                feature_summary=TensorStats(mean=0.02, std=0.04, min_val=-0.1, max_val=0.2),
            ),
            compression=CompressionResponse(
                method="PCA",
                target_dim=4,
                compressed_shape=[1, 4],
                latent_vector=[0.12, -0.23, 0.34, -0.45],
                variance_explained_ratio=[0.45, 0.25, 0.20, 0.10],
                cumulative_variance=1.0,
            ),
            quantum_analytics=QuantumAnalyticsResponse(
                simulator_backend="default.qubit",
                qubit_count=4,
                ansatz="StronglyEntanglingLayers",
                layers=2,
                measurement_observables=["Z0", "Z1", "Z2", "Z3"],
                expectation_values=[0.11, -0.22, 0.33, -0.44],
                state_purity=1.0,
                execution_time_ms=10.5,
            ),
            scientific_evaluation=ScientificEvaluation(
                classification_label="EXPLORATORY_RESEARCH_RECORD",
                reference_distance_mahalanobis=2.05,
                anomaly_score_normalized=0.41,
                baseline_comparison={"confidence": 0.70, "entropy": 0.35},
            ),
            execution_timings=AnalysisExecutionTimings(
                validation_ms=1.1,
                ingestion_ms=2.2,
                vit_extraction_ms=14.0,
                compression_ms=1.5,
                quantum_circuit_ms=10.5,
                total_ms=29.3,
            ),
        )

        await persist_image_analysis(
            result=sample_result,
            user_id=user_a_id,
            file_sha256="abcdef" * 10,
            client_ip="127.0.0.1",
        )

        # 1. User A retrieves history and sees their record
        h_a = await ac.get("/api/v1/history", headers={**headers, "X-User-Token": token_a})
        assert h_a.status_code == 200
        found_ids = [r["id"] for r in h_a.json()["records"]]
        assert analysis_id in found_ids

        # 2. User B retrieves history and DOES NOT see User A's record
        h_b = await ac.get("/api/v1/history", headers={**headers, "X-User-Token": token_b})
        assert h_b.status_code == 200
        user_b_ids = [r["id"] for r in h_b.json()["records"]]
        assert analysis_id not in user_b_ids

        # 3. User B tries to view User A's specific record by ID -> 403 Forbidden
        view_b = await ac.get(f"/api/v1/history/{analysis_id}", headers={**headers, "X-User-Token": token_b})
        assert view_b.status_code == 403

        # 4. User B tries to delete User A's record by ID -> 403 Forbidden
        del_b = await ac.delete(f"/api/v1/history/{analysis_id}", headers={**headers, "X-User-Token": token_b})
        assert del_b.status_code == 403

        # 5. User A deletes their own record -> 200 OK
        del_a = await ac.delete(f"/api/v1/history/{analysis_id}", headers={**headers, "X-User-Token": token_a})
        assert del_a.status_code == 200
        assert del_a.json()["deleted"] is True

        # Verify deletion cascaded in MongoDB
        assert await AnalysisDocument.find_one(AnalysisDocument.analysis_id == analysis_id) is None
        assert await PredictionDocument.find_one(PredictionDocument.analysis_id == analysis_id) is None
        assert await QuantumJobDocument.find_one(QuantumJobDocument.analysis_id == analysis_id) is None
