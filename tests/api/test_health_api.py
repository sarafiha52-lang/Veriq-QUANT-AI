"""
Project Q-Veritas: Health API Endpoint Test
"""

import pytest
from httpx import AsyncClient, ASGITransport
from backend.main import app


@pytest.mark.asyncio
async def test_health_check_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "Q-Veritas"
        assert "hardware" in data
        assert "device" in data["hardware"]
        assert "scientific_subsystems" in data
        vision = data["scientific_subsystems"]["classical_vision"]
        assert vision["status"] in {"not_loaded", "loading", "ready", "error"}
        assert "initialization_error" in vision
        # Container cgroup telemetry is distinct from host RAM telemetry.
        assert "ram_total_gb" in data["hardware"]
        assert "container_memory_limit_gb" in data["hardware"]
        assert "container_memory_current_gb" in data["hardware"]
        assert "container_memory_available_gb" in data["hardware"]
