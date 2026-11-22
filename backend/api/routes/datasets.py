"""
Project Q-Veritas: Dataset Registry and Manifest REST API Endpoints
Provides authenticated access to dataset manifests, split verification, and synthetic calibration generation.
"""

from pathlib import Path
import logging
import math
import re
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from backend.core.security import require_api_key
from backend.core.auth import get_current_user
from backend.core.config import settings
from backend.schemas.dataset import DatasetManifest, DatasetSummary
from backend.services.dataset.dataset_manager import DatasetManager
from backend.services.dataset.ingestion import DatasetIngestionManager

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/datasets", tags=["Datasets"])
manager = DatasetManager()
ingestion_manager = DatasetIngestionManager()


class DatasetImportRequest(BaseModel):
    source_directory: str = Field(..., description="Absolute or relative path to local benchmark directory")
    benchmark_key: str = Field(default="faceforensics_pp", description="'faceforensics_pp', 'celeb_df_v2', 'dfdc', or 'genimage'")
    dataset_name: str = Field(..., description="Internal registry name for the imported dataset")
    version: str = Field(default="1.0.0")
    train_ratio: float = Field(default=0.70, ge=0.1, le=0.9)
    val_ratio: float = Field(default=0.15, ge=0.05, le=0.5)
    test_ratio: float = Field(default=0.15, ge=0.05, le=0.5)
    seed: int = Field(default=42)
    description: Optional[str] = None


@router.get("", response_model=List[DatasetSummary])
async def list_datasets(_: str = Depends(require_api_key)):
    """Lists all registered datasets with sample counts, class distributions, and leakage verification flags."""
    return manager.list_datasets()


@router.get("/benchmarks/registry", response_model=Dict[str, Any])
async def get_public_benchmarks_registry(_: str = Depends(require_api_key)):
    """Returns official research benchmark documentation and licensing terms for FaceForensics++, Celeb-DF, DFDC, and GenImage."""
    return manager.get_public_benchmark_registry()


@router.get("/{name}/{version}", response_model=DatasetManifest)
async def get_dataset_manifest(name: str, version: str, _: str = Depends(require_api_key)):
    """Retrieves full cryptographic provenance manifest including anti-leakage train/val/test splits."""
    try:
        return manager.get_dataset(name, version)
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dataset '{name}' (v{version}) manifest not found on disk.",
        )


@router.post("/synthetic/generate", response_model=DatasetManifest)
async def generate_synthetic_benchmark(
    samples_per_class: int = Query(default=12, ge=4, le=60),
    seed: int = Query(default=42),
    _: str = Depends(require_api_key),
):
    """Generates a reproducible offline calibration dataset with authentic, manipulated, and AI-generated specimens."""
    return manager.generate_synthetic_benchmark_dataset(
        name="qv_synthetic_benchmark",
        version="1.0.0",
        samples_per_class=samples_per_class,
        seed=seed,
    )


@router.post("/import", response_model=DatasetManifest)
async def import_local_benchmark(
    request: DatasetImportRequest,
    _: str = Depends(require_api_key),
    current_user=Depends(get_current_user),
):
    """
    Securely imports an approved academic benchmark from the staging directory.
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required for dataset imports.",
        )

    allowed_benchmarks = {
        "faceforensics_pp",
        "celeb_df_v2",
        "dfdc",
        "genimage",
    }

    if request.benchmark_key not in allowed_benchmarks:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported benchmark key.",
        )

    if (
        not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", request.dataset_name)
        or request.dataset_name in {".", ".."}
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid dataset name.",
        )

    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.+_-]{0,31}", request.version):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid dataset version.",
        )

    if not math.isclose(
        request.train_ratio + request.val_ratio + request.test_ratio,
        1.0,
        rel_tol=0.0,
        abs_tol=1e-6,
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Dataset split ratios must add up to 1.0.",
        )

    staging_root = (settings.PROJECT_ROOT / "data" / "import_staging").resolve()
    staging_root.mkdir(parents=True, exist_ok=True)

    try:
        supplied_path = Path(request.source_directory)
        if not supplied_path.is_absolute():
            supplied_path = staging_root / supplied_path

        source_p = supplied_path.resolve(strict=True)

        if not source_p.is_relative_to(staging_root):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Dataset source must be inside the import staging directory.",
            )

        if not source_p.is_dir():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Dataset source must be a directory.",
            )

        manifest = ingestion_manager.import_local_benchmark_directory(
            source_dir=source_p,
            benchmark_key=request.benchmark_key,
            dataset_name=request.dataset_name,
            version=request.version,
            custom_description=request.description,
            train_ratio=request.train_ratio,
            val_ratio=request.val_ratio,
            test_ratio=request.test_ratio,
            seed=request.seed,
        )
        return manifest

    except HTTPException:
        raise
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset source directory was not found in the staging area.",
        )
    except Exception:
        logger.exception("Dataset ingestion failed.")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Dataset ingestion failed. Check the dataset structure and server logs.",
        )
