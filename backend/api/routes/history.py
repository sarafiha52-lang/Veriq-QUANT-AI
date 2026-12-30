"""
Project Q-Veritas: Persisted Analysis History API Routes
Provides CRUD access to stored analyses in MongoDB, scoped to the authenticated user
when a user JWT is supplied or research-wide when accessed via API key only.
"""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status

from backend.core.auth import get_optional_current_user
from backend.core.database import is_db_connected
from backend.core.security import require_api_key
from backend.models.documents import (
    AnalysisDocument,
    PredictionDocument,
    QuantumJobDocument,
    UserDocument,
)

router = APIRouter(prefix="/history", tags=["Analysis History"])


def _require_db() -> None:
    if not is_db_connected():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not connected; server-side history is unavailable.",
        )


def _serialize_summary(doc: AnalysisDocument, pred: Optional[PredictionDocument]) -> Dict[str, Any]:
    meta = doc.media_metadata or {}
    timings = (doc.pipeline_results or {}).get("execution_timings", {})
    compression = (doc.pipeline_results or {}).get("compression", {})
    vision = (doc.pipeline_results or {}).get("classical_vision", {})
    qmeta = doc.quantum_metadata or {}

    return {
        "id": doc.analysis_id,
        "timestamp": doc.timestamp.isoformat(),
        "fileName": meta.get("filename", "unknown"),
        "fileSizeBytes": meta.get("file_size_bytes", 0),
        "mediaType": doc.media_type,
        "dimensions": meta.get("dimensions", [0, 0]),
        "targetDim": compression.get("target_dim", qmeta.get("qubit_count", 4)),
        "projectionApplied": vision.get("projection_applied", False),
        "classificationLabel": pred.classification_label if pred else "EXPLORATORY_RESEARCH_RECORD",
        "mahalanobisDistance": pred.mahalanobis_distance if pred else 0.0,
        "anomalyScore": pred.anomaly_score if pred else 0.0,
        "quantumExecutionMs": qmeta.get("execution_ms", 0.0),
        "totalMs": timings.get("total_ms", 0.0),
        "fullResult": doc.full_payload,
    }


@router.get("", summary="List Persisted Analysis History")
async def list_history(
    limit: int = Query(default=50, ge=1, le=200),
    current_user: Optional[UserDocument] = Depends(get_optional_current_user),
    _api_key: str = Depends(require_api_key),
) -> Dict[str, Any]:
    _require_db()

    if current_user is not None and current_user.role != "admin":
        docs: List[AnalysisDocument] = (
            await AnalysisDocument.find(AnalysisDocument.user_id == current_user.user_id)
            .sort(-AnalysisDocument.timestamp)
            .limit(limit)
            .to_list()
        )
    else:
        docs = (
            await AnalysisDocument.find_all()
            .sort(-AnalysisDocument.timestamp)
            .limit(limit)
            .to_list()
        )

    records = []
    for doc in docs:
        pred = await PredictionDocument.find_one(PredictionDocument.analysis_id == doc.analysis_id)
        records.append(_serialize_summary(doc, pred))

    return {"records": records, "count": len(records)}


@router.get("/{analysis_id}", summary="Get Persisted Analysis Detail")
async def get_history_item(
    analysis_id: str,
    current_user: Optional[UserDocument] = Depends(get_optional_current_user),
    _api_key: str = Depends(require_api_key),
) -> Dict[str, Any]:
    _require_db()

    doc = await AnalysisDocument.find_one(AnalysisDocument.analysis_id == analysis_id)
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis record not found.")

    if current_user is not None and current_user.role != "admin" and doc.user_id not in (None, current_user.user_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    pred = await PredictionDocument.find_one(PredictionDocument.analysis_id == analysis_id)
    qjob = await QuantumJobDocument.find_one(QuantumJobDocument.analysis_id == analysis_id)

    return {
        "record": _serialize_summary(doc, pred),
        "prediction": pred.model_dump(mode="json", exclude={"id"}) if pred else None,
        "quantum_job": qjob.model_dump(mode="json", exclude={"id"}) if qjob else None,
    }


@router.delete("/{analysis_id}", summary="Delete Persisted Analysis Record")
async def delete_history_item(
    analysis_id: str,
    current_user: Optional[UserDocument] = Depends(get_optional_current_user),
    _api_key: str = Depends(require_api_key),
) -> Dict[str, Any]:
    _require_db()

    doc = await AnalysisDocument.find_one(AnalysisDocument.analysis_id == analysis_id)
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis record not found.")

    if current_user is not None and current_user.role != "admin" and doc.user_id not in (None, current_user.user_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    await PredictionDocument.find(PredictionDocument.analysis_id == analysis_id).delete()
    await QuantumJobDocument.find(QuantumJobDocument.analysis_id == analysis_id).delete()
    await doc.delete()

    return {"deleted": True, "analysis_id": analysis_id}
