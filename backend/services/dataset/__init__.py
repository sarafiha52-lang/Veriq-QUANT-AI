"""
Project Q-Veritas: Dataset Subsystem Exports
"""

from backend.schemas.dataset import DatasetItem, DatasetManifest, DatasetSplitManifest, DatasetSummary
from backend.services.dataset.manifest import (
    compute_sha256,
    inspect_media_item,
    detect_duplicates,
    build_manifest_from_directory,
    save_manifest,
    load_manifest,
)
from backend.services.dataset.split_generator import generate_anti_leakage_splits, DataLeakageError
from backend.services.dataset.dataset_manager import DatasetManager

__all__ = [
    "DatasetItem",
    "DatasetManifest",
    "DatasetSplitManifest",
    "DatasetSummary",
    "compute_sha256",
    "inspect_media_item",
    "detect_duplicates",
    "build_manifest_from_directory",
    "save_manifest",
    "load_manifest",
    "generate_anti_leakage_splits",
    "DataLeakageError",
    "DatasetManager",
]
