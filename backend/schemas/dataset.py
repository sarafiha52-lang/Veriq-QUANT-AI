"""
Project Q-Veritas: Dataset Schemas and Manifest Data Contracts
Defines reproducible dataset structures, sample metadata, and anti-leakage split specifications.
"""

from datetime import datetime, timezone
from typing import Dict, List, Optional, Literal, Any
from pydantic import BaseModel, Field, field_validator


MediaClassLabel = Literal["authentic", "manipulated", "ai_generated", "unknown"]
MediaType = Literal["image", "video"]
SplitType = Literal["train", "validation", "test"]


class DatasetItem(BaseModel):
    """Metadata record for an individual media item within a dataset."""
    item_id: str = Field(..., description="Unique sample identifier (UUID or deterministic hash)")
    relative_path: str = Field(..., description="Path relative to the dataset root")
    media_type: MediaType
    label: MediaClassLabel
    source_id: str = Field(
        ...,
        description="Source identifier (subject identity, parent video, or generator ID) used for anti-leakage grouping",
    )
    sha256: str = Field(..., description="Cryptographic SHA-256 checksum of raw media file")
    file_size_bytes: int = Field(..., ge=0)
    dimensions: List[int] = Field(..., description="Resolution [width, height] or [frames, width, height]")
    frame_count: Optional[int] = Field(default=None, ge=1)
    fps: Optional[float] = Field(default=None, ge=0.0)
    duration_seconds: Optional[float] = Field(default=None, ge=0.0)
    manipulation_technique: Optional[str] = Field(default=None, description="e.g. Deepfakes, Face2Face, StableDiffusion")
    license: str = Field(default="Academic Research Use Only", description="Permitted usage terms")
    attribution: Optional[str] = Field(default=None, description="Dataset creator or benchmark origin")


class DatasetSplitManifest(BaseModel):
    """Defines deterministic train, validation, and test splits with strict group-level isolation."""
    split_strategy: str = Field(default="group_kfold_or_stratified_by_source_id")
    train_ratio: float = 0.70
    val_ratio: float = 0.15
    test_ratio: float = 0.15
    random_seed: int = 42
    train_ids: List[str] = Field(default_factory=list)
    val_ids: List[str] = Field(default_factory=list)
    test_ids: List[str] = Field(default_factory=list)
    isolated_source_ids_train: List[str] = Field(default_factory=list)
    isolated_source_ids_val: List[str] = Field(default_factory=list)
    isolated_source_ids_test: List[str] = Field(default_factory=list)
    leakage_check_passed: bool = Field(default=True, description="Strict invariant: disjoint source_id sets")


class DatasetManifest(BaseModel):
    """Full cryptographic provenance manifest for a Q-Veritas dataset."""
    dataset_name: str
    version: str
    description: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    total_items: int = Field(..., ge=0)
    class_distribution: Dict[str, int] = Field(default_factory=dict)
    media_type_distribution: Dict[str, int] = Field(default_factory=dict)
    unique_sources_count: int = Field(..., ge=0)
    duplicate_count: int = 0
    items: List[DatasetItem] = Field(default_factory=list)
    splits: Optional[DatasetSplitManifest] = None
    manifest_sha256: Optional[str] = None
    license_terms: str = "Research and Non-Commercial Scientific Evaluation Only"
    citation: Optional[str] = None


class DatasetSummary(BaseModel):
    """Compact summary of an indexed dataset."""
    name: str
    version: str
    total_samples: int
    authentic_count: int
    manipulated_count: int
    ai_generated_count: int
    has_splits: bool
    leakage_verified: bool
    manifest_path: str
