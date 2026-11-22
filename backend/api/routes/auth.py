"""
Project Q-Veritas: Researcher Authentication API Routes
Provides registration, login (JWT issuance), and profile inspection backed by MongoDB.
"""

from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

from backend.api.middleware.rate_limiter import limiter
from backend.core.auth import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from backend.core.database import is_db_connected
from backend.core.security import require_api_key
from backend.models.documents import AuditLogDocument, UserDocument
from backend.schemas.auth import (
    AuthTokenResponse,
    LoginRequest,
    RegisterRequest,
    UserProfileResponse,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _to_profile(user: UserDocument) -> UserProfileResponse:
    return UserProfileResponse(
        user_id=user.user_id,
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at,
        last_login=user.last_login,
    )


async def _record_audit(
    action: str,
    endpoint: str,
    outcome: str,
    request: Request,
    user_id: str | None = None,
    details: dict | None = None,
) -> None:
    if not is_db_connected():
        return
    client_ip = request.client.host if request.client else "unknown"
    await AuditLogDocument(
        user_id=user_id,
        action=action,
        endpoint=endpoint,
        ip_address=client_ip,
        outcome=outcome,  # type: ignore[arg-type]
        details=details or {},
    ).insert()


@router.post(
    "/register",
    response_model=AuthTokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register Researcher Account",
)
@limiter.limit("5/minute")
async def register_user(
    payload: RegisterRequest,
    request: Request,
    response: Response,
    _api_key: str = Depends(require_api_key),
):
    if not is_db_connected():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not connected; registration is unavailable.",
        )

    normalized_email = payload.email.strip().lower()
    existing = await UserDocument.find_one(UserDocument.email == normalized_email)
    if existing:
        await _record_audit(
            action="USER_REGISTER",
            endpoint="/api/v1/auth/register",
            outcome="DENIED",
            request=request,
            details={"reason": "duplicate_email"},
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = UserDocument(
        email=normalized_email,
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        role="researcher",
        last_login=datetime.now(timezone.utc),
    )
    await user.insert()

    await _record_audit(
        action="USER_REGISTER",
        endpoint="/api/v1/auth/register",
        outcome="SUCCESS",
        request=request,
        user_id=user.user_id,
    )

    token = create_access_token(
        user_id=user.user_id,
        email=user.email,
        role=user.role,
        token_version=user.token_version,
    )
    return AuthTokenResponse(access_token=token, user=_to_profile(user))


@router.post(
    "/login",
    response_model=AuthTokenResponse,
    summary="Authenticate Researcher & Issue JWT",
)
@limiter.limit("10/minute")
async def login_user(
    payload: LoginRequest,
    request: Request,
    response: Response,
    _api_key: str = Depends(require_api_key),
):
    if not is_db_connected():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not connected; login is unavailable.",
        )

    normalized_email = payload.email.strip().lower()
    user = await UserDocument.find_one(UserDocument.email == normalized_email)
    if not user or not verify_password(payload.password, user.hashed_password):
        await _record_audit(
            action="USER_LOGIN",
            endpoint="/api/v1/auth/login",
            outcome="DENIED",
            request=request,
            user_id=user.user_id if user else None,
            details={"reason": "invalid_credentials"},
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive.",
        )

    user.last_login = datetime.now(timezone.utc)
    await user.save()

    await _record_audit(
        action="USER_LOGIN",
        endpoint="/api/v1/auth/login",
        outcome="SUCCESS",
        request=request,
        user_id=user.user_id,
    )

    token = create_access_token(
        user_id=user.user_id,
        email=user.email,
        role=user.role,
        token_version=user.token_version,
    )
    return AuthTokenResponse(access_token=token, user=_to_profile(user))


@router.post(
    "/logout",
    summary="Revoke Active Researcher Sessions",
)
async def logout_user(
    request: Request,
    current_user: UserDocument = Depends(get_current_user),
    _api_key: str = Depends(require_api_key),
):
    current_user.token_version += 1
    await current_user.save()
    await _record_audit(
        action="USER_LOGOUT",
        endpoint="/api/v1/auth/logout",
        outcome="SUCCESS",
        request=request,
        user_id=current_user.user_id,
    )
    return {"logged_out": True}


@router.get(
    "/me",
    response_model=UserProfileResponse,
    summary="Get Current Authenticated Researcher Profile",
)
async def get_me(
    current_user: UserDocument = Depends(get_current_user),
    _api_key: str = Depends(require_api_key),
):
    return _to_profile(current_user)
