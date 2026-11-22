"""
Project Q-Veritas: Dataset Manifest and Provenance Builder
Indexes media files, detects duplicate SHA-256 hashes, extracts geometry, and writes signed manifests.
"""

import hashlib
import json
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
from datetime import datetime, timezone
import cv2
from PIL import Image

from backend.schemas.dataset import DatasetItem, DatasetManifest, MediaClassLabel, MediaType
from backend.core.logging import get_logger

logger = get_logger("dataset_manifest")


def compute_sha256(file_path: Path) -> str:
    """Computes standard SHA-256 hexadecimal hash of a file on disk."""
    hasher = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()


def inspect_media_item(
    file_path: Path,
    dataset_root: Path,
    label: MediaClassLabel,
    source_id: Optional[str] = None,
    manipulation_technique: Optional[str] = None,
    license_str: str = "Academic Research Use Only",
    attribution: Optional[str] = None,
) -> DatasetItem:
    """
    Extracts deterministic metadata from an image or video file.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Media item does not exist: {file_path}")

    sha256_hash = compute_sha256(file_path)
    file_size = file_path.stat().st_size
    rel_path = file_path.relative_to(dataset_root).as_posix()
    suffix = file_path.suffix.lower()

    is_video = suffix in (".mp4", ".avi", ".mov", ".mkv")
    media_type: MediaType = "video" if is_video else "image"

    # Default source_id to parent directory or file stem if not provided
    effective_source_id = source_id or file_path.parent.name or file_path.stem

    dimensions: List[int] = [0, 0]
    frame_count: Optional[int] = None
    fps: Optional[float] = None
    duration: Optional[float] = None

    if is_video:
        cap = cv2.VideoCapture(str(file_path))
        if cap.isOpened():
            w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fc = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            f_rate = float(cap.get(cv2.CAP_PROP_FPS)) or 30.0
            cap.release()
            dimensions = [w, h]
            frame_count = max(1, fc)
            fps = round(f_rate, 2)
            duration = round(fc / f_rate, 2) if f_rate > 0 else 0.0
        else:
            dimensions = [0, 0]
    else:
        try:
            with Image.open(file_path) as img:
                dimensions = [img.width, img.height]
        except Exception as e:
            logger.warning(f"Failed to read image dimensions for {file_path.name}: {e}")
            dimensions = [0, 0]

    item_id = f"item-{sha256_hash[:16]}"

    return DatasetItem(
        item_id=item_id,
        relative_path=rel_path,
        media_type=media_type,
        label=label,
        source_id=effective_source_id,
        sha256=sha256_hash,
        file_size_bytes=file_size,
        dimensions=dimensions,
        frame_count=frame_count,
        fps=fps,
        duration_seconds=duration,
        manipulation_technique=manipulation_technique,
        license=license_str,
        attribution=attribution,
    )


def detect_duplicates(items: List[DatasetItem]) -> Tuple[List[DatasetItem], List[Dict[str, Any]]]:
    """
    Identifies SHA-256 hash collisions.
    Returns:
        (unique_items, duplicate_collision_records)
    """
    seen_hashes: Dict[str, str] = {}
    unique_items: List[DatasetItem] = []
    collisions: List[Dict[str, Any]] = []

    for item in items:
        if item.sha256 in seen_hashes:
            original_id = seen_hashes[item.sha256]
            collisions.append({
                "duplicate_item_id": item.item_id,
                "duplicate_path": item.relative_path,
                "original_item_id": original_id,
                "sha256": item.sha256,
            })
            logger.warning(f"Duplicate hash detected: {item.relative_path} matches {original_id}")
        else:
            seen_hashes[item.sha256] = item.item_id
            unique_items.append(item)

    return unique_items, collisions


def build_manifest_from_directory(
    dataset_dir: Path,
    dataset_name: str,
    version: str = "1.0.0",
    description: str = "Standard Q-Veritas research media dataset",
    license_terms: str = "Academic Research and Scientific Non-Commercial Evaluation Only",
    citation: Optional[str] = None,
) -> DatasetManifest:
    """
    Walks a dataset directory structured by class subdirectories:
        dataset_dir/
            authentic/
            manipulated/
            ai_generated/
    Extracts all valid media items, removes duplicate byte-identical files, and compiles a manifest.
    """
    if not dataset_dir.exists():
        raise FileNotFoundError(f"Dataset root does not exist: {dataset_dir}")

    valid_extensions = {".png", ".jpg", ".jpeg", ".webp", ".mp4"}
    collected_items: List[DatasetItem] = []

    # Map class directories
    class_folders: Dict[str, MediaClassLabel] = {
        "authentic": "authentic",
        "manipulated": "manipulated",
        "ai_generated": "ai_generated",
        "real": "authentic",
        "fake": "manipulated",
        "deepfake": "manipulated",
        "synthetic": "ai_generated",
    }

    found_classes = set()
    for child in dataset_dir.iterdir():
        if child.is_dir() and child.name.lower() in class_folders:
            c_label = class_folders[child.name.lower()]
            found_classes.add(c_label)
            for f in child.rglob("*"):
                if f.is_file() and f.suffix.lower() in valid_extensions:
                    # Group source_id by parent folder within class (e.g. subject ID)
                    subject_id = f.parent.name if f.parent != child else f.stem
                    item = inspect_media_item(
                        file_path=f,
                        dataset_root=dataset_dir,
                        label=c_label,
                        source_id=subject_id,
                        license_str=license_terms,
                        attribution=citation,
                    )
                    collected_items.append(item)

    # If no standard class folders exist, inspect root files directly
    if not collected_items:
        for f in dataset_dir.glob("*"):
            if f.is_file() and f.suffix.lower() in valid_extensions:
                item = inspect_media_item(
                    file_path=f,
                    dataset_root=dataset_dir,
                    label="unknown",
                    source_id=f.stem,
                    license_str=license_terms,
                    attribution=citation,
                )
                collected_items.append(item)

    unique_items, collisions = detect_duplicates(collected_items)

    # Calculate distributions
    class_dist: Dict[str, int] = {}
    media_dist: Dict[str, int] = {}
    sources = set()

    for item in unique_items:
        class_dist[item.label] = class_dist.get(item.label, 0) + 1
        media_dist[item.media_type] = media_dist.get(item.media_type, 0) + 1
        sources.add(item.source_id)

    manifest = DatasetManifest(
        dataset_name=dataset_name,
        version=version,
        description=description,
        created_at=datetime.now(timezone.utc).isoformat(),
        total_items=len(unique_items),
        class_distribution=class_dist,
        media_type_distribution=media_dist,
        unique_sources_count=len(sources),
        duplicate_count=len(collisions),
        items=unique_items,
        license_terms=license_terms,
        citation=citation,
    )

    # Compute manifest integrity digest
    manifest_bytes = json.dumps(manifest.model_dump(exclude={"manifest_sha256"}), sort_keys=True).encode("utf-8")
    manifest.manifest_sha256 = hashlib.sha256(manifest_bytes).hexdigest()

    return manifest


def save_manifest(manifest: DatasetManifest, output_path: Path) -> Path:
    """Serializes dataset manifest to disk as formatted JSON."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(manifest.model_dump(), f, indent=2)
    logger.info(f"Saved dataset manifest ({manifest.total_items} items) -> {output_path}")
    return output_path


def load_manifest(manifest_path: Path) -> DatasetManifest:
    """Loads and validates a dataset manifest from disk."""
    if not manifest_path.exists():
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")

    with open(manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    manifest = DatasetManifest(**data)
    return manifest
