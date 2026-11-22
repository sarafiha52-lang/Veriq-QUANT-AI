"""
Project Q-Veritas: Automated Production Bundle Secret Scanner Test
Verifies that client-side JavaScript bundles and React client components
contain ZERO privileged backend API keys or secrets.
"""

from pathlib import Path
import pytest

from backend.core.config import settings

FRONTEND_DIR = settings.PROJECT_ROOT / "frontend"
STATIC_DIR = FRONTEND_DIR / ".next" / "static"
APP_DIR = FRONTEND_DIR / "app"
COMPONENTS_DIR = FRONTEND_DIR / "components"


def test_no_privileged_secret_in_static_client_chunks():
    """Production client bundles (.next/static/**/*.js) must not contain the backend API secret."""
    if not STATIC_DIR.exists():
        pytest.skip("Next.js production build not found in frontend/.next/static. Run 'npm run build' first.")

    target_secret = settings.API_KEY
    js_files = list(STATIC_DIR.rglob("*.js"))
    assert len(js_files) > 0, "Expected compiled static JS chunks in .next/static"

    leaked_files = []
    for js_path in js_files:
        content = js_path.read_text(encoding="utf-8", errors="ignore")
        if target_secret in content:
            leaked_files.append(str(js_path.relative_to(FRONTEND_DIR)))

    assert len(leaked_files) == 0, (
        f"CRITICAL SECURITY LEAK: Privileged API key '{target_secret}' detected in "
        f"production client JS chunks: {leaked_files}"
    )


def test_no_direct_api_key_headers_in_static_client_chunks():
    """Client bundles must not transmit 'X-API-Key' directly from the browser."""
    if not STATIC_DIR.exists():
        pytest.skip("Next.js production build not found in frontend/.next/static.")

    js_files = list(STATIC_DIR.rglob("*.js"))
    leaked_files = []
    for js_path in js_files:
        content = js_path.read_text(encoding="utf-8", errors="ignore")
        if "X-API-Key" in content:
            leaked_files.append(str(js_path.relative_to(FRONTEND_DIR)))

    assert len(leaked_files) == 0, (
        f"Browser chunks contain direct 'X-API-Key' header references: {leaked_files}. "
        "All authenticated requests must route through server proxy /api/analyze."
    )


def test_no_next_public_api_key_in_client_components():
    """No client component (.tsx) should reference NEXT_PUBLIC_API_KEY."""
    tsx_files = list(APP_DIR.rglob("*.tsx")) + list(COMPONENTS_DIR.rglob("*.tsx"))
    assert len(tsx_files) > 0

    offending_files = []
    for tsx_path in tsx_files:
        content = tsx_path.read_text(encoding="utf-8", errors="ignore")
        if "NEXT_PUBLIC_API_KEY" in content:
            offending_files.append(str(tsx_path.relative_to(FRONTEND_DIR)))

    assert len(offending_files) == 0, (
        f"Forbidden NEXT_PUBLIC_API_KEY detected in client source files: {offending_files}"
    )
