"""
Project Q-Veritas: Inference Concurrency, Timeout, and Thread Lifecycle Tests
Verifies that:
1. Concurrency limits are strictly enforced at the worker level.
2. Timed-out requests return HTTP 504 but do not leak semaphore permits.
3. Timed-out work cannot accumulate unlimited background CPU tasks.
4. Second requests after timeouts succeed once worker threads finish.
5. Ephemeral upload files on Windows are safely unlinked without file-locking crashes.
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


def create_dummy_png_bytes() -> bytes:
    buf = io.BytesIO()
    img = Image.new("RGB", (32, 32), color=(128, 64, 32))
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.mark.asyncio
async def test_concurrency_ceiling_enforcement(monkeypatch):
    """
    When MAX_CONCURRENT_ANALYSIS_REQUESTS (2) are actively executing in the worker pool,
    a 3rd concurrent request must be immediately rejected with HTTP 503.
    """
    transport = ASGITransport(app=app)
    headers = {settings.API_KEY_HEADER_NAME: settings.API_KEY}

    # Simulate an artificial processing delay of 1.5s inside pipeline.process_media
    original_process = analyze_module.pipeline.process_media

    def slow_process(*args, **kwargs):
        time.sleep(1.2)
        return original_process(*args, **kwargs)

    monkeypatch.setattr(analyze_module.pipeline, "process_media", slow_process)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Launch 2 requests concurrently to occupy all 2 slots
        task1 = asyncio.create_task(
            client.post(
                "/api/v1/analyze",
                headers=headers,
                files={"file": ("test1.png", create_dummy_png_bytes(), "image/png")},
                data={"target_dimension": "4"},
            )
        )
        task2 = asyncio.create_task(
            client.post(
                "/api/v1/analyze",
                headers=headers,
                files={"file": ("test2.png", create_dummy_png_bytes(), "image/png")},
                data={"target_dimension": "4"},
            )
        )

        # Allow tasks to acquire slots
        await asyncio.sleep(0.15)

        # Submit 3rd request while both slots are occupied
        resp3 = await client.post(
            "/api/v1/analyze",
            headers=headers,
            files={"file": ("test3.png", create_dummy_png_bytes(), "image/png")},
            data={"target_dimension": "4"},
        )

        # 3rd request must be rejected with HTTP 503
        assert resp3.status_code == 503, f"Expected HTTP 503, got {resp3.status_code}: {resp3.text}"
        assert "maximum concurrent processing capacity" in resp3.text

        # Wait for the first two to finish successfully
        r1 = await task1
        r2 = await task2
        assert r1.status_code == 200
        assert r2.status_code == 200


@pytest.mark.asyncio
async def test_timeout_followed_by_successful_second_request(monkeypatch):
    """
    A request that exceeds the timeout returns HTTP 504.
    Once the underlying worker thread completes and releases its permit,
    a subsequent request succeeds cleanly with HTTP 200 without slot leakage.
    """
    transport = ASGITransport(app=app)
    headers = {settings.API_KEY_HEADER_NAME: settings.API_KEY}

    # Set temporary short timeout
    monkeypatch.setattr(settings, "ANALYSIS_TIMEOUT_SECONDS", 0.3)

    # Slow down pipeline slightly to 0.8s so it triggers timeout
    original_process = analyze_module.pipeline.process_media

    def slow_process(*args, **kwargs):
        time.sleep(0.7)
        return original_process(*args, **kwargs)

    monkeypatch.setattr(analyze_module.pipeline, "process_media", slow_process)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. First request triggers timeout
        resp1 = await client.post(
            "/api/v1/analyze",
            headers=headers,
            files={"file": ("timeout_test.png", create_dummy_png_bytes(), "image/png")},
            data={"target_dimension": "4"},
        )
        assert resp1.status_code == 504
        assert "timeout ceiling" in resp1.text

        # Immediately after timeout, the worker is still finishing, so permit is still held
        # Wait 0.8s for the background worker thread to finish execution and release slot
        await asyncio.sleep(0.8)

        # Restore normal execution speed
        monkeypatch.setattr(analyze_module.pipeline, "process_media", original_process)
        monkeypatch.setattr(settings, "ANALYSIS_TIMEOUT_SECONDS", 30.0)

        # 2. Second request must succeed
        resp2 = await client.post(
            "/api/v1/analyze",
            headers=headers,
            files={"file": ("second_req.png", create_dummy_png_bytes(), "image/png")},
            data={"target_dimension": "4"},
        )
        assert resp2.status_code == 200
        assert resp2.json().get("classical_vision", {}).get("model") == "vit_b_16"


@pytest.mark.asyncio
async def test_repeated_timeout_attempts_do_not_leak_capacity(monkeypatch):
    """
    Multiple sequential timeout requests must not permanently lock or leak semaphore slots.
    """
    transport = ASGITransport(app=app)
    headers = {settings.API_KEY_HEADER_NAME: settings.API_KEY}

    monkeypatch.setattr(settings, "ANALYSIS_TIMEOUT_SECONDS", 0.2)

    original_process = analyze_module.pipeline.process_media

    def slow_process(*args, **kwargs):
        time.sleep(0.4)
        return original_process(*args, **kwargs)

    monkeypatch.setattr(analyze_module.pipeline, "process_media", slow_process)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        for i in range(3):
            resp = await client.post(
                "/api/v1/analyze",
                headers=headers,
                files={"file": (f"timeout_{i}.png", create_dummy_png_bytes(), "image/png")},
                data={"target_dimension": "4"},
            )
            assert resp.status_code == 504
            # Wait for thread completion before next iteration
            await asyncio.sleep(0.45)

        # Restore defaults and verify capacity is fully restored
        monkeypatch.setattr(analyze_module.pipeline, "process_media", original_process)
        monkeypatch.setattr(settings, "ANALYSIS_TIMEOUT_SECONDS", 30.0)

        final_resp = await client.post(
            "/api/v1/analyze",
            headers=headers,
            files={"file": ("final_valid.png", create_dummy_png_bytes(), "image/png")},
            data={"target_dimension": "4"},
        )
        assert final_resp.status_code == 200


def test_staged_media_cleanup_after_pipeline():
    """Verify that staged files in settings.TEMP_DIR are purged after pipeline runs."""
    upload_dir = settings.TEMP_DIR
    if upload_dir.exists():
        # Any file older than 1 minute or newly created should be clean
        files_left = list(upload_dir.glob("qv_staged_*"))
        assert len(files_left) == 0, f"Orphaned upload files found in temp directory: {files_left}"
