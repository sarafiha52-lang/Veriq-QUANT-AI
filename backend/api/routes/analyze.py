"""
Project Q-Veritas: Media Analysis API Route
Ingests digital media, performs full hybrid classical-quantum analysis, and returns verified metrics.
Hardened with API key authentication, SlowAPI rate limiting, concurrency throttles, and processing timeouts.
"""

import asyncio
import concurrent.futures
import threading
import time
import uuid
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends, Request, Response, status
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from backend.core.config import settings
from backend.core.auth import get_optional_current_user
from backend.core.logging import get_logger
from backend.core.security import require_api_key, compute_sha256
from backend.models.documents import UserDocument
from backend.services.persistence.analysis_store import (
    persist_image_analysis,
    persist_video_analysis,
)
from backend.core.exceptions import (
    MediaValidationError,
    MediaDecodingError,
    CompressionError,
    QuantumCircuitError,
)
from backend.api.middleware.rate_limiter import limiter
from backend.schemas.analysis import AnalysisResult
from backend.schemas.video_forensics import TemporalVideoAnalysisResult
from backend.services.media.validator import validate_and_stage_upload, cleanup_staged_file

logger = get_logger("analyze_route")
router = APIRouter(tags=["Analysis Engine"])

_service_init_lock = threading.Lock()
_pipeline = None
_pipeline_status = "not_loaded"
_pipeline_error = None
_video_temporal_analyzer = None


def get_pipeline_status():
    """Return lazy pipeline lifecycle state without triggering model initialization."""
    return {"status": _pipeline_status, "error": _pipeline_error}


def _get_pipeline():
    global _pipeline, _pipeline_status, _pipeline_error
    if _pipeline is None:
        with _service_init_lock:
            if _pipeline is None:
                _pipeline_status = "loading"
                try:
                    from backend.pipelines.hybrid_pipeline import HybridAnalysisPipeline
                    _pipeline = HybridAnalysisPipeline()
                    _pipeline_status = "ready"
                    _pipeline_error = None
                except Exception as exc:
                    _pipeline_status = "error"
                    _pipeline_error = type(exc).__name__
                    raise
    return _pipeline


def _get_video_temporal_analyzer():
    global _video_temporal_analyzer
    if _video_temporal_analyzer is None:
        with _service_init_lock:
            if _video_temporal_analyzer is None:
                from backend.services.video_forensics.temporal_analyzer import TemporalVideoAnalyzer
                _video_temporal_analyzer = TemporalVideoAnalyzer()
    return _video_temporal_analyzer

# Dedicated bounded worker pool for heavy ViT/VQC inference
inference_executor = concurrent.futures.ThreadPoolExecutor(
    max_workers=settings.MAX_CONCURRENT_ANALYSIS_REQUESTS,
    thread_name_prefix="qv_inference_worker",
)

# Concurrency semaphore to constrain active worker threads
inference_semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT_ANALYSIS_REQUESTS)

# In-process job registry for serverless-friendly polling from the frontend BFF.
# Jobs are intentionally short-lived; the durable analysis record is persisted separately.
_analysis_jobs = {}
_ANALYSIS_JOB_TTL_SECONDS = 3600

async def _complete_analysis_job(
    job_id: str,
    future: concurrent.futures.Future,
    user_id: Optional[str],
    file_sha256: str,
    client_ip: str,
) -> None:
    """Await a worker without holding the browser/BFF request open."""
    try:
        result = await asyncio.wrap_future(future)
        await persist_image_analysis(
            result=result,
            user_id=user_id,
            file_sha256=file_sha256,
            client_ip=client_ip,
        )
        _analysis_jobs[job_id].update(
            status="completed",
            result=result.model_dump(mode="json"),
            detail=None,
            updated_at=time.time(),
        )
    except Exception as exc:
        logger.exception("Asynchronous analysis job %s failed: %s", job_id, exc)
        _analysis_jobs[job_id].update(
            status="failed",
            result=None,
            detail="Analysis processing failed. Please retry with another image.",
            updated_at=time.time(),
        )


def _execute_pipeline_worker(
    file_path: Path,
    mime_type: str,
    media_type: str,
    target_dim: int,
    apply_512_projection: bool,
) -> AnalysisResult:
    """
    Synchronous worker executed within inference_executor thread pool.
    Guarantees that staged temporary file is cleaned up strictly AFTER
    all file handles (OpenCV, PIL, PyTorch) have been closed, avoiding Windows NTFS lock conflicts.
    """
    try:
        return _get_pipeline().process_media(
            file_path=file_path,
            mime_type=mime_type,
            media_type=media_type,
            target_dim=target_dim,
            apply_512_projection=apply_512_projection,
        )
    finally:
        cleanup_staged_file(file_path)


@router.post(
    "/analyze",
    response_model=AnalysisResult,
    summary="Execute Hybrid Classical-Quantum Media Analysis",
    description="Accepts an image (.png, .jpg) or video (.mp4) and executes the complete scientific pipeline. Requires API key.",
)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def analyze_media(
    request: Request,
    response: Response,
    file: UploadFile = File(..., description="Target image (.png, .jpg) or video (.mp4) file binary"),
    target_dimension: int = Form(default=4, description="Quantum target register dimension: exactly 4 or 8"),
    apply_512_projection: bool = Form(default=False, description="Apply optional 768->512 linear projection"),
    api_key: str = Depends(require_api_key),
    current_user: Optional[UserDocument] = Depends(get_optional_current_user),
):
    if target_dimension not in (4, 8):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Target dimension must be exactly 4 or 8; received {target_dimension}",
        )

    # 1. Concurrency Check: reject immediately if all worker slots are active
    if inference_semaphore.locked():
        logger.warning(
            f"Inference concurrency ceiling reached ({settings.MAX_CONCURRENT_ANALYSIS_REQUESTS} active). Rejecting request."
        )
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Inference engine is at maximum concurrent processing capacity ({settings.MAX_CONCURRENT_ANALYSIS_REQUESTS} requests). Please retry shortly.",
            headers={"Retry-After": "5"},
        )

    staged_path: Optional[Path] = None
    task_submitted_to_worker = False

    try:
        # 2. Security Validation & Isolated Staging
        staged_path, verified_mime, media_type = await validate_and_stage_upload(file)
        file_sha256 = compute_sha256(staged_path)

        # 3. Acquire concurrency slot (non-blocking with slight margin)
        try:
            await asyncio.wait_for(inference_semaphore.acquire(), timeout=0.05)
        except asyncio.TimeoutError:
            logger.warning("Inference slot acquisition timed out under concurrent load.")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Inference engine is at maximum concurrent processing capacity ({settings.MAX_CONCURRENT_ANALYSIS_REQUESTS} requests). Please retry shortly.",
                headers={"Retry-After": "5"},
            )

        loop = asyncio.get_running_loop()
        future = inference_executor.submit(
            _execute_pipeline_worker,
            staged_path,
            verified_mime,
            media_type,
            target_dimension,
            apply_512_projection,
        )
        task_submitted_to_worker = True

        # Release semaphore slot strictly when the underlying worker thread actually finishes!
        # This prevents timed-out requests from leaking CPU capacity to new requests.
        def _on_worker_complete(_):
            loop.call_soon_threadsafe(inference_semaphore.release)

        future.add_done_callback(_on_worker_complete)

        # 4. Await completion with strict timeout guard
        try:
            result = await asyncio.wait_for(
                asyncio.wrap_future(future),
                timeout=settings.ANALYSIS_TIMEOUT_SECONDS,
            )
            client_ip = request.client.host if request.client else "unknown"
            await persist_image_analysis(
                result=result,
                user_id=current_user.user_id if current_user else None,
                file_sha256=file_sha256,
                client_ip=client_ip,
            )
            return result
        except asyncio.TimeoutError:
            logger.error(
                f"Media analysis processing timed out after {settings.ANALYSIS_TIMEOUT_SECONDS}s. "
                "Worker thread will release semaphore slot upon actual thread completion."
            )
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail=f"Analysis processing exceeded timeout ceiling of {settings.ANALYSIS_TIMEOUT_SECONDS} seconds.",
            )

    except HTTPException:
        raise
    except MediaValidationError as e:
        logger.warning(f"Media validation failure: {e.message}")
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=e.message)
    except MediaDecodingError as e:
        logger.warning(f"Media decoding failure: {e.message}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except CompressionError as e:
        logger.error(f"Compression subsystem failure: {e.message}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Dimensionality compression error.")
    except QuantumCircuitError as e:
        logger.error(f"Quantum circuit failure: {e.message}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Quantum circuit simulation error.")
    except Exception as e:
        logger.exception(f"Unhandled analysis exception: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal scientific pipeline processing error.",
        )
    finally:
        # If staging occurred but the task was NOT submitted to the worker thread
        # (e.g. semaphore acquisition failed or validation error), clean up the file here.
        # Otherwise, the worker's own finally block handles file cleanup.
        if staged_path and not task_submitted_to_worker:
            cleanup_staged_file(staged_path)


@router.post(
    "/analyze/jobs",
    summary="Queue Hybrid Media Analysis",
    description="Accepts a validated media upload and returns a job ID for polling, avoiding serverless request-duration limits.",
    status_code=status.HTTP_202_ACCEPTED,
)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def submit_analysis_job(
    request: Request,
    file: UploadFile = File(...),
    target_dimension: int = Form(default=4),
    apply_512_projection: bool = Form(default=False),
    api_key: str = Depends(require_api_key),
    current_user: Optional[UserDocument] = Depends(get_optional_current_user),
):
    if target_dimension not in (4, 8):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Target dimension must be exactly 4 or 8; received {target_dimension}",
        )
    if inference_semaphore.locked():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Inference engine is at maximum concurrent processing capacity. Please retry shortly.",
            headers={"Retry-After": "5"},
        )

    staged_path: Optional[Path] = None
    slot_acquired = False
    worker_submitted = False
    try:
        staged_path, verified_mime, media_type = await validate_and_stage_upload(file)
        file_sha256 = compute_sha256(staged_path)
        try:
            await asyncio.wait_for(inference_semaphore.acquire(), timeout=0.05)
            slot_acquired = True
        except asyncio.TimeoutError:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Inference engine is at maximum concurrent processing capacity. Please retry shortly.",
                headers={"Retry-After": "5"},
            )

        future = inference_executor.submit(
            _execute_pipeline_worker,
            staged_path,
            verified_mime,
            media_type,
            target_dimension,
            apply_512_projection,
        )
        worker_submitted = True
        loop = asyncio.get_running_loop()
        future.add_done_callback(lambda _: loop.call_soon_threadsafe(inference_semaphore.release))

        now = time.time()
        for old_id, old_job in list(_analysis_jobs.items()):
            if now - old_job.get("created_at", now) > _ANALYSIS_JOB_TTL_SECONDS:
                _analysis_jobs.pop(old_id, None)

        job_id = uuid.uuid4().hex
        _analysis_jobs[job_id] = {
            "status": "processing",
            "result": None,
            "detail": None,
            "created_at": now,
            "updated_at": now,
        }
        asyncio.create_task(
            _complete_analysis_job(
                job_id=job_id,
                future=future,
                user_id=current_user.user_id if current_user else None,
                file_sha256=file_sha256,
                client_ip=request.client.host if request.client else "unknown",
            )
        )
        return JSONResponse(
            status_code=status.HTTP_202_ACCEPTED,
            content={"job_id": job_id, "status": "processing", "poll_after_ms": 2500},
        )
    except HTTPException:
        raise
    except MediaValidationError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=exc.message)
    except MediaDecodingError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=exc.message)
    except Exception as exc:
        logger.exception("Could not queue asynchronous analysis: %s", exc)
        raise HTTPException(status_code=500, detail="Unable to queue media analysis.")
    finally:
        if staged_path and not worker_submitted:
            cleanup_staged_file(staged_path)
        if slot_acquired and not worker_submitted:
            inference_semaphore.release()


@router.get("/analyze/jobs/{job_id}", summary="Get Analysis Job Status")
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def get_analysis_job_status(
    request: Request,
    response: Response,
    job_id: str,
    api_key: str = Depends(require_api_key),
):
    job = _analysis_jobs.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Analysis job was not found or has expired.")
    return {
        "job_id": job_id,
        "status": job["status"],
        "result": job.get("result"),
        "detail": job.get("detail"),
    }


@router.post(
    "/analyze/video/temporal",
    response_model=TemporalVideoAnalysisResult,
    summary="Execute Deep Temporal Video Forensics",
    description="Analyzes video frame sequence with ViT-B/16, BiGRU temporal sequence model, and consecutive frame divergence.",
)
@limiter.limit(f"{settings.RATE_LIMIT_PER_MINUTE}/minute")
async def analyze_video_temporal(
    request: Request,
    response: Response,
    file: UploadFile = File(..., description="Target video (.mp4) file binary"),
    api_key: str = Depends(require_api_key),
    current_user: Optional[UserDocument] = Depends(get_optional_current_user),
):
    staged_path: Optional[Path] = None
    try:
        staged_path, verified_mime, media_type = await validate_and_stage_upload(file)
        file_sha256 = compute_sha256(staged_path)
        if media_type != "video":
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Expected video file (.mp4); received media_type='{media_type}' ({verified_mime})",
            )

        # Run analysis in thread pool
        loop = asyncio.get_running_loop()
        result = await loop.run_in_executor(
            inference_executor,
            _get_video_temporal_analyzer().analyze_video,
            staged_path,
        )
        client_ip = request.client.host if request.client else "unknown"
        await persist_video_analysis(
            result=result,
            user_id=current_user.user_id if current_user else None,
            file_sha256=file_sha256,
            client_ip=client_ip,
        )
        return result
    except HTTPException:
        raise
    except MediaValidationError as e:
        logger.warning(f"Video validation failure: {e.message}")
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=e.message)
    except MediaDecodingError as e:
        logger.warning(f"Video decoding failure: {e.message}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception as e:
        logger.exception(f"Unhandled video temporal analysis exception: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal temporal video analysis error.",
        )
    finally:
        if staged_path:
            cleanup_staged_file(staged_path)
