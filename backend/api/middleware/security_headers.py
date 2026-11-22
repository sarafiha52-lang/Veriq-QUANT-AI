"""
Project Q-Veritas: Security Headers Middleware
Injects defense-in-depth headers into all outgoing HTTP responses.
"""

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        response: Response = await call_next(request)

        # Content-Type sniffing protection
        response.headers["X-Content-Type-Options"] = "nosniff"
        # Clickjacking mitigation
        response.headers["X-Frame-Options"] = "DENY"
        # XSS filtering
        response.headers["X-XSS-Protection"] = "1; mode=block"
        # Referrer policy
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        # Permissions policy
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"

        return response
