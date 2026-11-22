"""
Project Q-Veritas: Security & Cryptographic Verification Service
Implements constant-time credential comparison, API key authentication dependencies,
researcher JWT authorization acceptance for direct ingestion, and artifact integrity checks.
"""

import hashlib
import secrets
from pathlib import Path
from typing import Optional

from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader, HTTPBearer, HTTPAuthorizationCredentials

from backend.core.config import settings
from backend.core.logging import get_logger

logger = get_logger("security")

# Authentication Schemes: X-API-Key header and Authorization: Bearer
api_key_header_scheme = APIKeyHeader(
    name=settings.API_KEY_HEADER_NAME,
    auto_error=False,
    description="Header-based API Key authentication.",
)

bearer_scheme = HTTPBearer(
    auto_error=False,
    description="Bearer token API Key or Researcher JWT authentication.",
)


def verify_api_key_constant_time(provided_key: str, expected_key: str) -> bool:
    """
    Performs constant-time string comparison to prevent timing side-channel attacks.
    """
    if not provided_key or not expected_key:
        return False
    return secrets.compare_digest(provided_key.strip(), expected_key.strip())


async def require_api_key(
    header_key: Optional[str] = Security(api_key_header_scheme),
    bearer_token: Optional[HTTPAuthorizationCredentials] = Security(bearer_scheme),
) -> str:
    """
    FastAPI dependency that enforces valid API key or researcher session authentication.
    Accepts keys via 'X-API-Key' header or 'Authorization: Bearer <token>'.
    Permits master API key or valid researcher JWT for direct browser-to-backend ingestion.
    Rejects missing or invalid credentials with HTTP 401 Unauthorized.
    """
    extracted_key: Optional[str] = None

    if header_key:
        extracted_key = header_key
    elif bearer_token and bearer_token.credentials:
        extracted_key = bearer_token.credentials

    if not extracted_key:
        logger.warning("Rejected unauthenticated request: missing API key credentials.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Provide a valid API key via 'X-API-Key' header or 'Authorization: Bearer <token>'.",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    # 1. Primary check: Constant-time master API key verification
    if verify_api_key_constant_time(extracted_key, settings.API_KEY):
        return extracted_key

    # 2. Secondary check: Authenticated researcher JWT for direct browser-to-backend uploads
    try:
        from backend.core.auth import decode_access_token
        payload = decode_access_token(extracted_key)
        if payload and payload.get("sub"):
            return extracted_key
    except Exception:
        pass

    logger.warning("Rejected unauthorized request: invalid API key or session token provided.")
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid API key credentials provided.",
        headers={"WWW-Authenticate": "ApiKey"},
    )


def compute_sha256(file_path: Path) -> str:
    """Computes the SHA-256 hex digest of a local artifact file."""
    if not file_path.exists():
        raise FileNotFoundError(f"Cannot compute hash for missing file: {file_path}")
    hasher = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()
