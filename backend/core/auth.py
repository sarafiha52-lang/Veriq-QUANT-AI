"""
Project Q-Veritas: Researcher Authentication & JWT Service
Implements bcrypt password hashing, HMAC-SHA256 JWT issuance/verification,
and FastAPI dependencies for authenticated user resolution.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
import jwt
from fastapi import Depends, Header, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from backend.core.config import settings
from backend.core.database import is_db_connected
from backend.models.documents import UserDocument

jwt_bearer_scheme = HTTPBearer(
    auto_error=False,
    description="Researcher JWT Bearer access token.",
)


def hash_password(plain_password: str) -> str:
    """Hashes a plaintext password using bcrypt with a random salt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(plain_password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plaintext password against a stored bcrypt hash."""
    if not plain_password or not hashed_password:
        return False
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))


def create_access_token(user_id: str, email: str, role: str, token_version: int = 0) -> str:
    """Creates a signed JWT access token for an authenticated user."""
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    payload = {
        "sub": user_id,
        "email": email,
        "role": role,
        "tv": token_version,
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Decodes and validates a JWT access token."""
    try:
        return jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token has expired.",
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid access token.",
        )


def _extract_user_jwt(
    x_user_token: Optional[str],
    bearer: Optional[HTTPAuthorizationCredentials],
) -> Optional[str]:
    if x_user_token and x_user_token.strip():
        return x_user_token.strip()
    if bearer and bearer.credentials:
        # Ignore master API key if passed via Bearer in API-key-only mode
        if bearer.credentials.strip() != settings.API_KEY:
            return bearer.credentials.strip()
    return None


async def get_current_user(
    x_user_token: Optional[str] = Header(default=None, alias="X-User-Token"),
    bearer: Optional[HTTPAuthorizationCredentials] = Security(jwt_bearer_scheme),
) -> UserDocument:
    """Requires a connected MongoDB instance and a valid active researcher JWT."""
    if not is_db_connected():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not connected; user authentication is unavailable.",
        )

    token = _extract_user_jwt(x_user_token, bearer)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Researcher authentication required.",
        )

    payload = decode_access_token(token)
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Malformed token payload.",
        )

    user = await UserDocument.find_one(UserDocument.user_id == user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found or inactive.",
        )
    if payload.get("tv", 0) != user.token_version:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session has been revoked. Please log in again.",
        )
    return user


async def get_optional_current_user(
    x_user_token: Optional[str] = Header(default=None, alias="X-User-Token"),
    bearer: Optional[HTTPAuthorizationCredentials] = Security(jwt_bearer_scheme),
) -> Optional[UserDocument]:
    """Resolves the authenticated user if a user JWT is provided, otherwise returns None."""
    if not is_db_connected():
        return None
    token = _extract_user_jwt(x_user_token, bearer)
    if not token:
        return None
    payload = decode_access_token(token)
    user_id = payload.get("sub")
    if not user_id:
        return None
    user = await UserDocument.find_one(UserDocument.user_id == user_id)
    if not user or not user.is_active or payload.get("tv", 0) != user.token_version:
        return None
    return user
