"""
Project Q-Veritas: API Integration Tests for Datasets and Experiments Endpoints
"""

import pytest
from starlette.testclient import TestClient
from backend.main import app
from backend.core.config import settings
from backend.core.auth import get_current_user
from types import SimpleNamespace

client = TestClient(app)
AUTH_HEADERS = {settings.API_KEY_HEADER_NAME: settings.API_KEY}


def test_datasets_endpoints_auth_required():
    # Missing API key must be rejected with 401
    res = client.get("/api/v1/datasets")
    assert res.status_code == 401


def test_list_datasets():
    res = client.get("/api/v1/datasets", headers=AUTH_HEADERS)
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    bench = next((d for d in data if d["name"] == "qv_synthetic_benchmark"), None)
    assert bench is not None
    assert bench["has_splits"] is True
    assert bench["leakage_verified"] is True


def test_public_benchmark_registry():
    res = client.get("/api/v1/datasets/benchmarks/registry", headers=AUTH_HEADERS)
    assert res.status_code == 200
    data = res.json()
    assert "FaceForensics++" in data
    assert "Celeb-DF-v2" in data
    assert "GenImage" in data


def test_get_dataset_manifest():
    res = client.get("/api/v1/datasets/qv_synthetic_benchmark/1.0.0", headers=AUTH_HEADERS)
    assert res.status_code == 200
    data = res.json()
    assert data["dataset_name"] == "qv_synthetic_benchmark"
    assert "splits" in data
    assert data["splits"]["leakage_check_passed"] is True


def test_comparative_benchmark_api():
    async def mock_researcher():
        return SimpleNamespace(
            user_id="test-researcher",
            role="researcher",
            is_active=True,
            token_version=0,
        )

    app.dependency_overrides[get_current_user] = mock_researcher
    try:
        res = client.get(
            "/api/v1/experiments/benchmark?dataset_name=qv_synthetic_benchmark&dataset_version=1.0.0&target_dim=4",
            headers=AUTH_HEADERS,
        )
        assert res.status_code == 200
        data = res.json()
        assert "benchmark_id" in data
        assert len(data["results"]) == 5
        assert data["quantum_simulation_overhead_ratio"] >= 1.0
    finally:
        app.dependency_overrides.pop(get_current_user, None)
