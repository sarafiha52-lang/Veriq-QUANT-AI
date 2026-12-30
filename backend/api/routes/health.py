"""
Project Q-Veritas: System Health & Hardware Diagnostic Endpoint
Distinguishes connected, disconnected, and unavailable database states using active ping.
"""

from datetime import datetime, timezone
from fastapi import APIRouter
from backend.core.config import settings
from backend.core.database import get_db_state, is_db_connected, ping_db
from backend.core.hardware import detect_hardware
from backend.api.routes.analyze import get_pipeline_status

router = APIRouter(tags=["Health & Telemetry"])


@router.get("/health", summary="System Health & Hardware Diagnostics")
async def health_check():
    """
    Returns real-time execution environment metrics, active compute device,
    verified scientific artifact readiness, and verified live database connectivity via active ping.
    """
    hw = detect_hardware(force_cpu=settings.FORCE_CPU)
    pca_d4_ready = (settings.PCA_MODEL_DIR / "pca_vit_d4.joblib").exists()
    pca_d8_ready = (settings.PCA_MODEL_DIR / "pca_vit_d8.joblib").exists()

    # Active DB verification: if configured or connected, execute actual ping
    if is_db_connected():
        await ping_db()

    db_state = get_db_state()
    pipeline_state = get_pipeline_status()
    overall_status = "degraded" if db_state == "unavailable" else "healthy"

    return {
        "status": overall_status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "database": {
            "engine": "mongodb",
            "state": db_state,
            "connected": is_db_connected(),
            "database_name": settings.MONGODB_DB_NAME if is_db_connected() else None,
        },
        "hardware": hw.to_dict(),
        "scientific_subsystems": {
            "classical_vision": {
                "model": "vit_b_16",
                "native_dimension": 768,
                "status": pipeline_state["status"],
                "initialization_error": pipeline_state["error"],
            },
            "compression_pca": {
                "d4_artifact_ready": pca_d4_ready,
                "d8_artifact_ready": pca_d8_ready,
                "status": "operational" if (pca_d4_ready and pca_d8_ready) else "artifacts_pending",
            },
            "quantum_simulation": {
                "backend": settings.QUANTUM_DEVICE,
                "ansatz": "StronglyEntanglingLayers",
                "status": "operational",
            },
        },
    }
