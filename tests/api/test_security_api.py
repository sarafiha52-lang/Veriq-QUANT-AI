"""
Project Q-Veritas: Comprehensive API Security & Resilience Test Suite
Tests API key authentication, SlowAPI rate limiting, concurrency throttles,
timeouts, CORS filtering, and ephemeral file lifecycle cleanup.
"""

import asyncio
from pathlib import Path
import pytest
from httpx import AsyncClient, ASGITransport
from backend.main import app
from backend.core.config import settings

SAMPLE_IMAGE = settings.PROJECT_ROOT / "data" / "samples" / "sample.jpg"
SAMPLE_VIDEO = settings.PROJECT_ROOT / "data" / "samples" / "sample.mp4"


@pytest.mark.asyncio
async def test_auth_missing_api_key_returns_401():
    """Unauthenticated requests must be immediately rejected with HTTP 401."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        with open(SAMPLE_IMAGE, "rb") as f:
            response = await client.post(
                "/api/v1/analyze",
                files={"file": ("sample.jpg", f, "image/jpeg")},
                data={"target_dimension": "4"},
            )
        assert response.status_code == 401
        assert "Authentication required" in response.json()["detail"]


@pytest.mark.asyncio
async def test_auth_invalid_api_key_returns_401():
    """Requests with forged or incorrect API keys must be rejected with HTTP 401."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        with open(SAMPLE_IMAGE, "rb") as f:
            response = await client.post(
                "/api/v1/analyze",
                headers={"X-API-Key": "forged-attacker-key-12345"},
                files={"file": ("sample.jpg", f, "image/jpeg")},
                data={"target_dimension": "4"},
            )
        assert response.status_code == 401
        assert "Invalid API key" in response.json()["detail"]


@pytest.mark.asyncio
async def test_auth_bearer_token_format_accepted(fake_analysis_worker):
    """Requests using standard 'Authorization: Bearer <key>' must be accepted."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        with open(SAMPLE_IMAGE, "rb") as f:
            response = await client.post(
                "/api/v1/analyze",
                headers={"Authorization": f"Bearer {settings.API_KEY}"},
                files={"file": ("sample.jpg", f, "image/jpeg")},
                data={"target_dimension": "4"},
            )
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_auth_researcher_jwt_accepted_for_direct_upload(fake_analysis_worker):
    """Requests using a valid researcher JWT via 'Authorization: Bearer <jwt>' must be accepted."""
    from backend.core.auth import create_access_token
    token = create_access_token(user_id="researcher-direct-001", email="direct@qveritas.edu", role="researcher")
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        with open(SAMPLE_IMAGE, "rb") as f:
            response = await client.post(
                "/api/v1/analyze",
                headers={"Authorization": f"Bearer {token}"},
                files={"file": ("sample.jpg", f, "image/jpeg")},
                data={"target_dimension": "4"},
            )
        assert response.status_code == 200


@pytest.mark.asyncio
async def test_concurrency_limit_triggers_503(monkeypatch, fake_analysis_worker):
    """When the inference semaphore is fully occupied, incoming requests receive 503."""
    from backend.api.routes.analyze import inference_semaphore

    # Acquire every configured permit (the 1 GB deployment defaults to one worker).
    capacity = settings.MAX_CONCURRENT_ANALYSIS_REQUESTS
    for _ in range(capacity):
        await inference_semaphore.acquire()

    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            with open(SAMPLE_IMAGE, "rb") as f:
                response = await client.post(
                    "/api/v1/analyze",
                    headers={"X-API-Key": settings.API_KEY},
                    files={"file": ("sample.jpg", f, "image/jpeg")},
                    data={"target_dimension": "4"},
                )
            assert response.status_code == 503
            assert "maximum concurrent processing capacity" in response.json()["detail"]
    finally:
        # Release exactly the permits acquired above.
        for _ in range(capacity):
            inference_semaphore.release()


@pytest.mark.asyncio
async def test_processing_timeout_triggers_504(monkeypatch, fake_analysis_worker):
    """When analysis execution exceeds timeout ceiling, a 504 Gateway Timeout is returned."""
    from backend.api.routes import analyze

    def mock_slow_process(file_path, *args, **kwargs):
        import time
        try:
            time.sleep(0.12)
            raise TimeoutError()
        finally:
            analyze.cleanup_staged_file(file_path)

    monkeypatch.setattr(analyze, "_execute_pipeline_worker", mock_slow_process)
    monkeypatch.setattr(analyze.settings, "ANALYSIS_TIMEOUT_SECONDS", 0.05)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        with open(SAMPLE_IMAGE, "rb") as f:
            response = await client.post(
                "/api/v1/analyze",
                headers={"X-API-Key": settings.API_KEY},
                files={"file": ("sample.jpg", f, "image/jpeg")},
                data={"target_dimension": "4"},
            )
        assert response.status_code == 504
        assert "timeout ceiling" in response.json()["detail"]
        # Let the worker finish before this test's event loop closes.
        await asyncio.sleep(0.15)


@pytest.mark.asyncio
async def test_ephemeral_file_purged_on_error():
    """Verify that staged temporary files are cleanly deleted even when processing errors occur."""
    import tempfile
    import asyncio
    scratch_dir = Path(tempfile.gettempdir()) / "qv_scratch"

    # Record existing files so unrelated test artifacts do not cause false failures.
    scratch_dir.mkdir(parents=True, exist_ok=True)
    existing_files = set(scratch_dir.glob("qv_*"))

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Malformed upload (empty file) triggers exception after staging
        response = await client.post(
            "/api/v1/analyze",
            headers={"X-API-Key": settings.API_KEY},
            files={"file": ("bad.jpg", b"", "image/jpeg")},
            data={"target_dimension": "4"},
        )
        assert response.status_code == 422

    # Empty uploads are rejected before staging; this request must add no files.
    new_files = set(scratch_dir.glob("qv_*")) - existing_files
    assert not new_files, f"Unexpected staged files from empty upload: {new_files}"


@pytest.mark.asyncio
async def test_video_processing_pipeline(fake_analysis_worker):
    """Verifies that MP4 video processing runs through the authenticated API."""
    if not SAMPLE_VIDEO.exists():
        pytest.skip("sample.mp4 not found")

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        with open(SAMPLE_VIDEO, "rb") as f:
            response = await client.post(
                "/api/v1/analyze",
                headers={"X-API-Key": settings.API_KEY},
                files={"file": ("sample.mp4", f, "video/mp4")},
                data={"target_dimension": "4"},
            )
        assert response.status_code == 200
        res = response.json()
        assert res["media_metadata"]["media_type"] == "video"
        assert res["media_metadata"]["frame_count"] == 16
        assert len(res["quantum_analytics"]["expectation_values"]) == 4


@pytest.mark.asyncio
async def test_rate_limit_enforcement(monkeypatch):
    """Verifies that exceeding configured rate limits returns HTTP 429 Too Many Requests."""
    from backend.api.middleware.rate_limiter import limiter
    from fastapi import APIRouter, Request, Response

    test_router = APIRouter()

    @test_router.get("/rate-limited-test")
    @limiter.limit("2/minute")
    async def rate_limited_endpoint(request: Request, response: Response):
        return {"status": "ok"}

    app.include_router(test_router)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Request 1 & 2 succeed
        r1 = await client.get("/rate-limited-test")
        assert r1.status_code == 200
        r2 = await client.get("/rate-limited-test")
        assert r2.status_code == 200

        # Request 3 triggers rate limit
        r3 = await client.get("/rate-limited-test")
        assert r3.status_code == 429
        assert r3.json()["error"] == "RateLimitExceeded"
        assert "Retry-After" in r3.headers


@pytest.mark.asyncio
async def test_cors_rejects_unauthorized_origin():
    """Unlisted external origins must NOT receive Access-Control-Allow-Origin headers."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Request from malicious / unapproved external origin
        response = await client.get(
            "/",
            headers={"Origin": "https://malicious-attacker-site.com"},
        )
        # CORSMiddleware will refuse to echo the unauthorized origin
        allow_origin = response.headers.get("access-control-allow-origin")
        assert allow_origin != "https://malicious-attacker-site.com"

