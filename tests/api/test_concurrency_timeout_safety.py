"""
Q-VERITAS inference admission and worker-lifecycle tests.

These tests replace only the expensive worker function. Real ViT/PCA/quantum
end-to-end behavior remains covered by tests/api/test_analyze_api.py.
"""
import asyncio
import io
import time

import pytest
from httpx import AsyncClient, ASGITransport
from PIL import Image

from backend.main import app
from backend.core.config import settings
from backend.api.routes import analyze as analyze_module


def create_dummy_png_bytes() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (32, 32), color=(128, 64, 32)).save(buf, format="PNG")
    return buf.getvalue()


def fake_worker(delay: float):
    """Return a deterministic worker that avoids loading ViT or quantum dependencies."""
    def run(*args, **kwargs):
        time.sleep(delay)
        raise RuntimeError("intentional test worker failure")
    return run


async def post_image(client: AsyncClient, name: str):
    headers = {settings.API_KEY_HEADER_NAME: settings.API_KEY}
    return await client.post(
        "/api/v1/analyze",
        headers=headers,
        files={"file": (name, create_dummy_png_bytes(), "image/png")},
        data={"target_dimension": "4"},
    )


@pytest.mark.asyncio
async def test_concurrency_ceiling_enforcement(monkeypatch):
    """Only configured worker slots are admitted; the next upload is rejected."""
    monkeypatch.setattr(analyze_module, "inference_semaphore", asyncio.Semaphore(settings.MAX_CONCURRENT_ANALYSIS_REQUESTS))
    monkeypatch.setattr(analyze_module, "_execute_pipeline_worker", fake_worker(0.45))
    monkeypatch.setattr(settings, "ANALYSIS_TIMEOUT_SECONDS", 3.0)
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        capacity = settings.MAX_CONCURRENT_ANALYSIS_REQUESTS
        tasks = [
            asyncio.create_task(post_image(client, f"parallel_{i}.png"))
            for i in range(capacity)
        ]
        await asyncio.sleep(0.12)
        rejected = await post_image(client, "over_capacity.png")
        assert rejected.status_code == 503
        assert "maximum concurrent processing capacity" in rejected.text

        admitted = await asyncio.gather(*tasks)
        # The fake worker deliberately raises after occupying each slot.
        assert all(response.status_code == 500 for response in admitted)


@pytest.mark.asyncio
async def test_timeout_keeps_slot_until_worker_really_finishes(monkeypatch):
    """A 504 does not release capacity while its executor thread is still running."""
    monkeypatch.setattr(analyze_module, "inference_semaphore", asyncio.Semaphore(settings.MAX_CONCURRENT_ANALYSIS_REQUESTS))
    monkeypatch.setattr(analyze_module, "_execute_pipeline_worker", fake_worker(0.55))
    monkeypatch.setattr(settings, "ANALYSIS_TIMEOUT_SECONDS", 0.12)
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        first = await post_image(client, "timeout_worker.png")
        assert first.status_code == 504
        assert "timeout ceiling" in first.text

        # The worker still owns its slot; with a single-slot configuration this
        # request is rejected. With multiple slots it may be admitted, so inspect
        # the semaphore directly for the invariant under test.
        assert analyze_module.inference_semaphore._value == (
            settings.MAX_CONCURRENT_ANALYSIS_REQUESTS - 1
        )

        await asyncio.sleep(0.6)
        assert analyze_module.inference_semaphore._value == settings.MAX_CONCURRENT_ANALYSIS_REQUESTS


@pytest.mark.asyncio
async def test_repeated_timeouts_do_not_leak_capacity(monkeypatch):
    """Sequential timed-out jobs eventually return every semaphore permit."""
    monkeypatch.setattr(analyze_module, "inference_semaphore", asyncio.Semaphore(settings.MAX_CONCURRENT_ANALYSIS_REQUESTS))
    monkeypatch.setattr(analyze_module, "_execute_pipeline_worker", fake_worker(0.28))
    monkeypatch.setattr(settings, "ANALYSIS_TIMEOUT_SECONDS", 0.08)
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        for index in range(3):
            response = await post_image(client, f"timeout_{index}.png")
            assert response.status_code == 504
            await asyncio.sleep(0.32)
            assert analyze_module.inference_semaphore._value == (
                settings.MAX_CONCURRENT_ANALYSIS_REQUESTS
            )


def test_staged_media_cleanup_after_worker():
    """The production worker owns staged-file cleanup in its finally block."""
    import inspect

    source = inspect.getsource(analyze_module._execute_pipeline_worker)
    assert "cleanup_staged_file(file_path)" in source
    assert "finally:" in source


def test_one_inference_slot_is_default_for_1gb_runtime():
    """The 1 GB deployment must default to one concurrent inference job."""
    assert settings.MAX_CONCURRENT_ANALYSIS_REQUESTS == 1
