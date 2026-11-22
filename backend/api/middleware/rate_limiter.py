"""
Project Q-Veritas: Ingress Rate Limiting Middleware
Enforces client IP token-bucket throttling using SlowAPI to mitigate API flood DoS attacks.
"""

from fastapi import Request
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from backend.core.config import settings
from backend.core.logging import get_logger

logger = get_logger("rate_limiter")

# Initialize central limiter with remote IP key function
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[f"{settings.RATE_LIMIT_PER_MINUTE}/minute"],
    headers_enabled=True,
)


async def rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    """
    Transforms SlowAPI RateLimitExceeded into standardized, structured JSON response.
    """
    client_ip = get_remote_address(request)
    logger.warning(f"Rate limit exceeded for client {client_ip} on {request.url.path}: {exc.detail}")

    retry_after = getattr(exc, "retry_after", 60) or 60
    return JSONResponse(
        status_code=429,
        content={
            "error": "RateLimitExceeded",
            "message": f"Client request rate exceeded the configured ceiling of {settings.RATE_LIMIT_PER_MINUTE} requests/minute.",
            "retry_after_seconds": retry_after,
        },
        headers={"Retry-After": str(retry_after)},
    )
