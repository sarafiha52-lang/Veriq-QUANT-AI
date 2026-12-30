"""
Project Q-Veritas: Media Analysis API Route Integration Tests
Verifies full REST API cycle: upload, magic-byte check, ViT extraction, PCA, VQC, and response schemas.
Updated with API key authentication headers.
"""

from pathlib import Path
import pytest
from httpx import AsyncClient, ASGITransport
from backend.main import app
from backend.core.config import settings

AUTH_HEADERS = {"X-API-Key": settings.API_KEY}


@pytest.mark.asyncio
async def test_analyze_valid_image_d4(fake_analysis_worker):
    sample_path = settings.PROJECT_ROOT / "data" / "samples" / "sample.jpg"
    assert sample_path.exists(), "Sample test image must exist"

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        with open(sample_path, "rb") as f:
            files = {"file": ("sample.jpg", f, "image/jpeg")}
            data = {"target_dimension": "4", "apply_512_projection": "false"}
            response = await client.post(
                "/api/v1/analyze",
                headers=AUTH_HEADERS,
                files=files,
                data=data,
            )

        assert response.status_code == 200, f"Expected 200 OK, got: {response.text}"
        res = response.json()

        assert res["compression"]["target_dim"] == 4
        assert res["classical_vision"]["native_feature_dim"] == 768
        assert len(res["compression"]["latent_vector"]) == 4
        assert res["quantum_analytics"]["qubit_count"] == 4
        assert len(res["quantum_analytics"]["expectation_values"]) == 4

        # Verify Pauli-Z expectation bounds [-1, 1]
        for val in res["quantum_analytics"]["expectation_values"]:
            assert -1.0 <= val <= 1.0


@pytest.mark.asyncio
async def test_analyze_valid_image_d8(fake_analysis_worker):
    sample_path = settings.PROJECT_ROOT / "data" / "samples" / "sample.jpg"
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        with open(sample_path, "rb") as f:
            files = {"file": ("sample.jpg", f, "image/jpeg")}
            data = {"target_dimension": "8", "apply_512_projection": "false"}
            response = await client.post(
                "/api/v1/analyze",
                headers=AUTH_HEADERS,
                files=files,
                data=data,
            )

        assert response.status_code == 200
        res = response.json()
        assert res["compression"]["target_dim"] == 8
        assert len(res["quantum_analytics"]["expectation_values"]) == 8


@pytest.mark.asyncio
async def test_analyze_invalid_dimension_rejection():
    sample_path = settings.PROJECT_ROOT / "data" / "samples" / "sample.jpg"
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        with open(sample_path, "rb") as f:
            files = {"file": ("sample.jpg", f, "image/jpeg")}
            data = {"target_dimension": "5"}  # 5 is invalid
            response = await client.post(
                "/api/v1/analyze",
                headers=AUTH_HEADERS,
                files=files,
                data=data,
            )

        assert response.status_code == 422
        assert "Target dimension must be exactly 4 or 8" in response.text


@pytest.mark.asyncio
async def test_analyze_malicious_file_signature_rejection():
    fake_exe = b"MZ\x90\x00\x03\x00\x00\x00\x04\x00\x00\x00\xFF\xFF"
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        files = {"file": ("malware.jpg", fake_exe, "image/jpeg")}
        data = {"target_dimension": "4"}
        response = await client.post(
            "/api/v1/analyze",
            headers=AUTH_HEADERS,
            files=files,
            data=data,
        )

        assert response.status_code == 422
        assert "Unsupported or unrecognized file signature" in response.text
