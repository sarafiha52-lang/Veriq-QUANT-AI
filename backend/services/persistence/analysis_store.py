"""
Project Q-Veritas: Analysis & Quantum Job Persistence Store
Saves image and temporal video analysis results into MongoDB collections
(analyses, predictions, quantum_jobs, audit_logs) when DB is connected.
"""

from datetime import datetime, timezone
from typing import Optional

from backend.core.database import is_db_connected
from backend.core.logging import get_logger
from backend.models.documents import (
    AnalysisDocument,
    AuditLogDocument,
    PredictionDocument,
    QuantumJobDocument,
)
from backend.schemas.analysis import AnalysisResult
from backend.schemas.video_forensics import TemporalVideoAnalysisResult

logger = get_logger("analysis_store")


async def persist_image_analysis(
    result: AnalysisResult,
    user_id: Optional[str] = None,
    file_sha256: Optional[str] = None,
    client_ip: str = "unknown",
) -> None:
    """Persists an AnalysisResult into analyses, predictions, quantum_jobs, and audit_logs."""
    if not is_db_connected():
        return

    try:
        media_meta = result.media_metadata.model_dump()
        if file_sha256:
            media_meta["sha256_hash"] = file_sha256

        qa = result.quantum_analytics
        se = result.scientific_evaluation

        await AnalysisDocument(
            analysis_id=result.analysis_id,
            user_id=user_id,
            timestamp=datetime.now(timezone.utc),
            media_type=result.media_metadata.media_type,
            media_metadata=media_meta,
            pipeline_results={
                "classical_vision": result.classical_vision.model_dump(),
                "compression": result.compression.model_dump(),
                "execution_timings": result.execution_timings.model_dump(),
            },
            quantum_metadata={
                "backend_name": qa.simulator_backend,
                "qubit_count": qa.qubit_count,
                "circuit_depth": qa.layers,
                "execution_ms": result.execution_timings.quantum_circuit_ms,
            },
            full_payload=result.model_dump(),
            status="COMPLETED",
        ).insert()

        await PredictionDocument(
            analysis_id=result.analysis_id,
            classification_label=se.classification_label,
            confidence_score=float(se.baseline_comparison.get("confidence", 0.0)),
            entropy=float(se.baseline_comparison.get("entropy", 0.0)),
            mahalanobis_distance=se.reference_distance_mahalanobis,
            anomaly_score=se.anomaly_score_normalized,
            quantum_expvals=list(qa.expectation_values),
            is_inconclusive="INCONCLUSIVE" in se.classification_label or "EXPLORATORY" in se.classification_label,
        ).insert()

        await QuantumJobDocument(
            analysis_id=result.analysis_id,
            backend_type="simulator",
            backend_name=qa.simulator_backend,
            qubit_count=qa.qubit_count,
            shots=None,
            circuit_depth=qa.layers,
            execution_time_ms=result.execution_timings.quantum_circuit_ms,
            status="COMPLETED",
        ).insert()

        await AuditLogDocument(
            user_id=user_id,
            action="ANALYZE_MEDIA",
            endpoint="/api/v1/analyze",
            ip_address=client_ip,
            outcome="SUCCESS",
            details={"analysis_id": result.analysis_id, "media_type": result.media_metadata.media_type},
        ).insert()
    except Exception as exc:
        logger.warning(f"Non-fatal persistence error for analysis {result.analysis_id}: {exc}")


async def persist_video_analysis(
    result: TemporalVideoAnalysisResult,
    user_id: Optional[str] = None,
    file_sha256: Optional[str] = None,
    client_ip: str = "unknown",
) -> None:
    """Persists a TemporalVideoAnalysisResult into analyses, predictions, and audit_logs."""
    if not is_db_connected():
        return

    try:
        payload = result.model_dump()
        analysis_id = payload.get("analysis_id") or f"vid-{int(datetime.now(timezone.utc).timestamp() * 1000)}"
        media_meta = {
            "filename": payload.get("filename", "video.mp4"),
            "media_type": "video",
            "sha256_hash": file_sha256,
        }

        await AnalysisDocument(
            analysis_id=analysis_id,
            user_id=user_id,
            timestamp=datetime.now(timezone.utc),
            media_type="video",
            media_metadata=media_meta,
            pipeline_results={
                "frames_analyzed": payload.get("frames_analyzed", 0),
                "temporal_stability_score": payload.get("temporal_stability_score", 0.0),
            },
            quantum_metadata={},
            full_payload=payload,
            status="COMPLETED",
        ).insert()

        await PredictionDocument(
            analysis_id=analysis_id,
            classification_label=str(payload.get("classification_label", "TEMPORAL_EXPLORATORY")),
            confidence_score=float(payload.get("confidence", 0.0)),
            anomaly_score=float(payload.get("anomaly_score", 0.0)),
            is_inconclusive=True,
        ).insert()

        await AuditLogDocument(
            user_id=user_id,
            action="ANALYZE_VIDEO_TEMPORAL",
            endpoint="/api/v1/analyze/video/temporal",
            ip_address=client_ip,
            outcome="SUCCESS",
            details={"analysis_id": analysis_id},
        ).insert()
    except Exception as exc:
        logger.warning(f"Non-fatal persistence error for video analysis: {exc}")
