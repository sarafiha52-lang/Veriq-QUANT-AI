import pytest
from types import SimpleNamespace
from fastapi import HTTPException
from httpx import AsyncClient, ASGITransport
from backend.main import app
from backend.core.config import settings
from backend.core.auth import get_current_user

IMPORT_URL = "/api/v1/datasets/import"
PAYLOAD = {
    "source_directory": "security-test",
    "benchmark_key": "dfdc",
    "dataset_name": "security-test",
    "version": "1.0.0",
    "description": "Security test",
    "train_ratio": 0.7,
    "val_ratio": 0.15,
    "test_ratio": 0.15,
    "seed": 42,
}

@pytest.mark.asyncio
async def test_dataset_import_rejects_researcher():
    async def researcher():
        return SimpleNamespace(role="researcher")
    app.dependency_overrides[get_current_user] = researcher
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post(IMPORT_URL, headers={"X-API-Key": settings.API_KEY}, json=PAYLOAD)
        assert response.status_code == 403
    finally:
        app.dependency_overrides.pop(get_current_user, None)

@pytest.mark.asyncio
async def test_dataset_import_rejects_unauthenticated_user():
    async def unauthenticated():
        raise HTTPException(status_code=401, detail="Authentication required")
    app.dependency_overrides[get_current_user] = unauthenticated
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post(IMPORT_URL, headers={"X-API-Key": settings.API_KEY}, json=PAYLOAD)
        assert response.status_code == 401
    finally:
        app.dependency_overrides.pop(get_current_user, None)
