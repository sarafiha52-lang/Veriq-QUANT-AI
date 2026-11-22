"""
Project Q-Veritas: FastAPI Application Gateway
Primary entrypoint for the high-throughput academic research API.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.core.config import settings
from backend.core.database import close_db, init_db
from backend.core.logging import setup_logging, get_logger
from backend.core.hardware import detect_hardware
from backend.core.exceptions import QVeritasException
from backend.api.middleware.security_headers import SecurityHeadersMiddleware
from backend.api.middleware.rate_limiter import limiter, rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from backend.api.routes import health, analyze, datasets, experiments, auth, history

# Initialize structured logging
setup_logging(log_level="INFO")
logger = get_logger("gateway")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup lifecycle
    logger.info("=" * 60)
    logger.info(f"Starting {settings.PROJECT_NAME} API Gateway v{settings.VERSION}")
    logger.info(f"Environment: {settings.ENVIRONMENT} | Debug: {settings.DEBUG}")

    # Inspect hardware
    hw = detect_hardware(force_cpu=settings.FORCE_CPU)
    logger.info(
        f"Active compute device: {hw.device} ({hw.device_name}) | RAM Free: {hw.ram_available_gb} GB"
    )
    logger.info(f"Quantum simulation engine: {settings.QUANTUM_DEVICE}")
    db_ok = await init_db()
    logger.info(f"MongoDB persistence: {'connected' if db_ok else 'stateless_mode'}")
    logger.info("=" * 60)
    yield
    # Shutdown lifecycle
    logger.info(f"Shutting down {settings.PROJECT_NAME} API Gateway.")
    await close_db()
    try:
        from backend.api.routes.analyze import inference_executor
        logger.info("Terminating inference worker thread pool...")
        inference_executor.shutdown(wait=False, cancel_futures=True)
    except Exception as e:
        logger.warning(f"Error during inference executor shutdown: {e}")


app = FastAPI(
    title="Project Q-Veritas API",
    description=(
        "Academic-Grade Hybrid Classical-Quantum Media Authentication Platform API. "
        "Integrates PyTorch Vision Transformers (ViT-B/16), PCA compression, and PennyLane VQCs."
    ),
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/api/v1/openapi.json",
    lifespan=lifespan,
)

# Attach SlowAPI Limiter state
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)

# Ingress Middleware - Explicit Origin Allowlist Only
allowed_origins = settings.CORS_ORIGINS if isinstance(settings.CORS_ORIGINS, list) else [settings.CORS_ORIGINS]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)
app.add_middleware(SecurityHeadersMiddleware)


# Global Domain Exception Handler
@app.exception_handler(QVeritasException)
async def qveritas_exception_handler(request: Request, exc: QVeritasException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.code,
            "message": exc.message,
            "details": exc.details,
        },
    )


# Generic Fallback Exception Handler - Zero Internal Path/Stacktrace Leakage
@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled gateway exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "InternalServerError",
            "message": "An internal server error occurred during request processing.",
        },
    )


# API Sub-routes
app.include_router(health.router, prefix=settings.API_V1_STR)
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(history.router, prefix=settings.API_V1_STR)
app.include_router(analyze.router, prefix=settings.API_V1_STR)
app.include_router(datasets.router, prefix=settings.API_V1_STR)
app.include_router(experiments.router, prefix=settings.API_V1_STR)


@app.get("/", include_in_schema=False)
async def root():
    return {
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "docs": "/docs",
        "health": f"{settings.API_V1_STR}/health",
    }
