"""
Project Q-Veritas: Production CORS Security Tests
Verifies origin allowlisting, production localhost isolation, and zero wildcard acceptance.
"""

import pytest
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.testclient import TestClient
from backend.core.config import Settings


def create_app_with_settings(s: Settings) -> FastAPI:
    app = FastAPI()
    allowed_origins = s.CORS_ORIGINS if isinstance(s.CORS_ORIGINS, list) else [s.CORS_ORIGINS]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    @app.get("/test-endpoint")
    def test_ep():
        return {"status": "ok"}

    return app


def test_development_allows_localhost_by_default():
    """Development settings allow localhost:3000 and 127.0.0.1:3000."""
    dev_settings = Settings(ENVIRONMENT="development")
    assert "http://localhost:3000" in dev_settings.CORS_ORIGINS
    app = create_app_with_settings(dev_settings)
    client = TestClient(app)

    # Preflight OPTIONS request from localhost
    resp = client.options(
        "/test-endpoint",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert resp.status_code == 200
    assert resp.headers.get("access-control-allow-origin") == "http://localhost:3000"


_PROD_SECRETS = {
    "API_KEY": "prod-test-api-key-9f8e7d6c5b4a",
    "JWT_SECRET_KEY": "prod-test-jwt-secret-9f8e7d6c5b4a",
    "MONGODB_URI": "mongodb://localhost:27017",
}


def test_production_default_isolates_from_localhost():
    """Production settings without explicit CORS_ORIGINS fail closed and reject localhost."""
    prod_settings = Settings(ENVIRONMENT="production", _env_file=None, **_PROD_SECRETS)
    assert prod_settings.CORS_ORIGINS == []

    app = create_app_with_settings(prod_settings)
    client = TestClient(app)

    # Preflight OPTIONS request from localhost in production
    resp = client.options(
        "/test-endpoint",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )
    # Origin is not allowed, so access-control-allow-origin is NOT present
    assert resp.headers.get("access-control-allow-origin") is None


def test_production_explicit_netlify_domain_support():
    """A Netlify domain configured via environment variable is cleanly accepted without code changes."""
    netlify_domain = "https://custom-deploy-qveritas.netlify.app"
    prod_settings = Settings(
        ENVIRONMENT="production",
        CORS_ORIGINS=netlify_domain,
        **_PROD_SECRETS,
    )
    assert prod_settings.CORS_ORIGINS == [netlify_domain]

    app = create_app_with_settings(prod_settings)
    client = TestClient(app)

    # Authorized Netlify origin
    resp_auth = client.options(
        "/test-endpoint",
        headers={
            "Origin": netlify_domain,
            "Access-Control-Request-Method": "POST",
        },
    )
    assert resp_auth.status_code == 200
    assert resp_auth.headers.get("access-control-allow-origin") == netlify_domain

    # Unauthorized attacker origin
    resp_unauth = client.options(
        "/test-endpoint",
        headers={
            "Origin": "https://attacker-spoofed-site.com",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert resp_unauth.headers.get("access-control-allow-origin") is None


def test_cors_rejects_wildcard():
    """Settings must explicitly reject wildcard '*' origin to prevent credentialed CSRF vulnerabilities."""
    with pytest.raises(ValueError, match="Wildcard.*prohibited"):
        Settings(CORS_ORIGINS="*")

    with pytest.raises(ValueError, match="Wildcard.*prohibited"):
        Settings(CORS_ORIGINS=["*", "https://domain.com"])


def test_production_enforces_secrets_and_mongodb():
    """Production mode must fail closed if default dev secrets or empty MONGODB_URI are used."""
    with pytest.raises(ValueError, match="Default development API key"):
        Settings(
            ENVIRONMENT="production",
            API_KEY="qv-academic-research-key-2026",
            JWT_SECRET_KEY=_PROD_SECRETS["JWT_SECRET_KEY"],
            MONGODB_URI=_PROD_SECRETS["MONGODB_URI"],
            _env_file=None,
        )

    with pytest.raises(ValueError, match="Default development JWT secret"):
        Settings(
            ENVIRONMENT="production",
            API_KEY=_PROD_SECRETS["API_KEY"],
            JWT_SECRET_KEY="qv-dev-jwt-secret-change-in-production",
            MONGODB_URI=_PROD_SECRETS["MONGODB_URI"],
            _env_file=None,
        )

    with pytest.raises(ValueError, match="MONGODB_URI is required"):
        Settings(
            ENVIRONMENT="production",
            API_KEY=_PROD_SECRETS["API_KEY"],
            JWT_SECRET_KEY=_PROD_SECRETS["JWT_SECRET_KEY"],
            MONGODB_URI="",
            _env_file=None,
        )
