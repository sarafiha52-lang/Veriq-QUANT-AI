"""
Project Q-Veritas: Inference Concurrency, Timeout, and Async Job Lifecycle Tests.
Uses a deterministic fake pipeline so API lifecycle tests never download or load ViT weights.
"""
import asyncio
import io
import time
from pathlib import Path

import pytest
from httpx import AsyncClient, ASGITransport
from PIL import Image

from backend.main import app
from backend.core.config import settings
from backend.api.routes import analyze as analyze_module
from backend.schemas.analysis import AnalysisResult, AnalysisExecutionTimings, ScientificEvaluation
from backend.schemas.media import MediaMetadata
from backend.schemas.vision import ViTFeatureResponse, TensorStats
from backend.schemas.compression import CompressionResponse
from backend.schemas.quantum import QuantumAnalyticsResponse


def create_dummy_png_bytes() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (32, 32), color=(128, 64, 32)).save(buf, format="PNG")
    return buf.getvalue()


def build_fake_result() -> AnalysisResult:
    return AnalysisResult(
        analysis_id="qv-test-analysis",
        timestamp="2026-12-29T00:00:00+00:00",
        media_metadata=MediaMetadata(
            filename="test.png", mime_type="image/png", file_size_bytes=100,
            media_type="image", dimensions=(32, 32),
        ),
        classical_vision=ViTFeatureResponse(
            model="vit_b_16", native_feature_dim=768, extracted_shape=[1, 768],
            l2_norm=1.0, projection_applied=False, intermediate_dim=None,
            feature_summary=TensorStats(mean=0.0, std=1.0, min_val=-1.0, max_val=1.0),
        ),
        compression=CompressionResponse(
            method="PCA", target_dim=4, compressed_shape=[1, 4],
            latent_vector=[0.1, 0.2, 0.3, 0.4],
        ),
        quantum_analytics=QuantumAnalyticsResponse(
            simulator_backend="default.qubit", qubit_count=4,
            ansatz="StronglyEntanglingLayers", layers=2,
            measurement_observables=["Z0", "Z1", "Z2", "Z3"],
            expectation_values=[0.1, 0.2, 0.3, 0.4], execution_time_ms=1.0,
        ),
        scientific_evaluation=ScientificEvaluation(
            classification_label="EXPLORATORY_RESEARCH_RECORD",
            reference_distance_mahalanobis=0.1, anomaly_score_normalized=0.2,
            baseline_comparison={"confidence": 0.8, "entropy": 0.2},
        ),
        execution_timings=AnalysisExecutionTimings(
            validation_ms=1.0, ingestion_ms=1.0, vit_extraction_ms=1.0,
            compression_ms=1.0, quantum_circuit_ms=1.0, total_ms=5.0,
        ),
    )


class FakePipeline:
    def __init__(self, delay: float = 0.0):
        self.delay = delay

    def process_media(self, **kwargs):
        if self.delay:
            time.sleep(self.delay)
        return build_fake_result()


async def _noop_persist(**kwargs):
    return None


def install_fake_pipeline(monkeypatch, delay: float = 0.0) -> FakePipeline:
    monkeypatch.setattr(
        analyze_module,
        "inference_semaphore",
        asyncio.Semaphore(settings.MAX_CONCURRENT_ANALYSIS_REQUESTS),
    )
    pipeline = FakePipeline(delay=delay)
    monkeypatch.setattr(analyze_module, "_get_pipeline", lambda: pipeline)
    monkeypatch.setattr(analyze_module, "persist_image_analysis", _noop_persist)
    return pipeline


@pytest.mark.asyncio
async def test_concurrency_ceiling_enforcement(monkeypatch):
    """A third request is rejected while both configured worker slots are occupied."""
    pipeline = install_fake_pipeline(monkeypatch, delay=1.2)
    transport = ASGITransport(app=app)
    headers = {settings.API_KEY_HEADER_NAME: settings.API_KEY}
    capacity = settings.MAX_CONCURRENT_ANALYSIS_REQUESTS

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        tasks = [
            asyncio.create_task(client.post(
                "/api/v1/analyze", headers=headers,
                files={"file": (f"test{i}.png", create_dummy_png_bytes(), "image/png")},
                data={"target_dimension": "4"},
            ))
            for i in range(capacity)
        ]
        await asyncio.sleep(0.15)
        rejected = await client.post(
            "/api/v1/analyze", headers=headers,
            files={"file": ("over_capacity.png", create_dummy_png_bytes(), "image/png")},
            data={"target_dimension": "4"},
        )
        assert rejected.status_code == 503
        assert "maximum concurrent processing capacity" in rejected.text
        admitted = await asyncio.gather(*tasks)
        assert all(response.status_code == 200 for response in admitted)
    pipeline.delay = 0.0


@pytest.mark.asyncio
async def test_timeout_followed_by_successful_second_request(monkeypatch):
    """A timed-out HTTP request does not cancel or leak its underlying worker slot."""
    pipeline = install_fake_pipeline(monkeypatch, delay=0.7)
    monkeypatch.setattr(settings, "ANALYSIS_TIMEOUT_SECONDS", 0.3)
    transport = ASGITransport(app=app)
    headers = {settings.API_KEY_HEADER_NAME: settings.API_KEY}

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp1 = await client.post(
            "/api/v1/analyze", headers=headers,
            files={"file": ("timeout.png", create_dummy_png_bytes(), "image/png")},
            data={"target_dimension": "4"},
        )
        assert resp1.status_code == 504
        assert "timeout ceiling" in resp1.text
        await asyncio.sleep(0.8)

        pipeline.delay = 0.0
        monkeypatch.setattr(settings, "ANALYSIS_TIMEOUT_SECONDS", 30.0)
        resp2 = await client.post(
            "/api/v1/analyze", headers=headers,
            files={"file": ("second.png", create_dummy_png_bytes(), "image/png")},
            data={"target_dimension": "4"},
        )
        assert resp2.status_code == 200
        assert resp2.json()["classical_vision"]["model"] == "vit_b_16"


@pytest.mark.asyncio
async def test_repeated_timeout_attempts_do_not_leak_capacity(monkeypatch):
    """Repeated timed-out jobs release their permits after the worker actually exits."""
    pipeline = install_fake_pipeline(monkeypatch, delay=0.4)
    monkeypatch.setattr(settings, "ANALYSIS_TIMEOUT_SECONDS", 0.2)
    transport = ASGITransport(app=app)
    headers = {settings.API_KEY_HEADER_NAME: settings.API_KEY}

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        for i in range(3):
            resp = await client.post(
                "/api/v1/analyze", headers=headers,
                files={"file": (f"timeout_{i}.png", create_dummy_png_bytes(), "image/png")},
                data={"target_dimension": "4"},
            )
            assert resp.status_code == 504
            await asyncio.sleep(0.45)

        pipeline.delay = 0.0
        monkeypatch.setattr(settings, "ANALYSIS_TIMEOUT_SECONDS", 30.0)
        final_resp = await client.post(
            "/api/v1/analyze", headers=headers,
            files={"file": ("final.png", create_dummy_png_bytes(), "image/png")},
            data={"target_dimension": "4"},
        )
        assert final_resp.status_code == 200


@pytest.mark.asyncio
async def test_async_job_submission_and_polling(monkeypatch):
    """The async endpoint returns quickly and exposes the completed result via polling."""
    install_fake_pipeline(monkeypatch, delay=0.05)
    transport = ASGITransport(app=app)
    headers = {settings.API_KEY_HEADER_NAME: settings.API_KEY}

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        submitted = await client.post(
            "/api/v1/analyze/jobs", headers=headers,
            files={"file": ("queued.png", create_dummy_png_bytes(), "image/png")},
            data={"target_dimension": "4"},
        )
        assert submitted.status_code == 202
        job_id = submitted.json()["job_id"]

        status_response = None
        for _ in range(40):
            status_response = await client.get(
                f"/api/v1/analyze/jobs/{job_id}", headers=headers
            )
            assert status_response.status_code == 200
            if status_response.json()["status"] == "completed":
                break
            await asyncio.sleep(0.025)

        assert status_response is not None
        assert status_response.json()["status"] == "completed"
        assert status_response.json()["result"]["classical_vision"]["model"] == "vit_b_16"


def test_staged_media_cleanup_after_pipeline():
    """Verify that staged files are removed after worker execution."""
    upload_dir = settings.TEMP_DIR
    if upload_dir.exists():
        files_left = list(upload_dir.glob("qv_staged_*"))
        assert len(files_left) == 0, f"Orphaned upload files found: {files_left}"
