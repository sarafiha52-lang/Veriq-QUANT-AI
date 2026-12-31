"""
Project Q-Veritas: Natural Image Reference PCA Calibration Script
Fits PCA compression models on an approved empirical natural-image reference corpus.
Enforces training/reference split isolation, calculates component standard deviations,
and serializes artifacts with comprehensive provenance metadata.
"""

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Tuple

import joblib
import numpy as np
import torch
from PIL import Image
import torchvision.transforms.functional as TF

# Ensure project root in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.core.config import settings
from backend.core.logging import setup_logging, get_logger
from backend.services.vision.vit_extractor import ViTFeatureExtractor
from backend.schemas.dataset import DatasetManifest

setup_logging("INFO")
logger = get_logger("fit_pca_natural")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Fit PCA compression artifacts on a legitimate natural image reference corpus."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        required=True,
        help="Path to directory containing approved natural reference images (.png, .jpg, .jpeg).",
    )
    parser.add_argument(
        "--manifest-path",
        type=Path,
        required=True,
        help="Dataset manifest JSON containing source-group-isolated train/validation/test IDs.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=settings.PCA_MODEL_DIR,
        help="Destination directory for serialized PCA artifacts and metadata.",
    )
    parser.add_argument(
        "--train-split-ratio",
        type=float,
        default=0.8,
        help="Deprecated; split membership is now taken exclusively from the source-isolated manifest.",
    )
    parser.add_argument(
        "--dataset-provenance",
        type=str,
        required=True,
        help="Documented provenance or identifier of the dataset (e.g., 'FaceForensics++ v1.0 c23 reference split').",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=settings.QUANTUM_SEED,
        help="Random seed for reproducible dataset train/val partitioning and PCA initialization.",
    )
    return parser.parse_args()


def extract_features_from_files(
    image_paths: List[Path],
    extractor: ViTFeatureExtractor,
) -> np.ndarray:
    """Extracts 768-dimensional ViT-B/16 representations from a list of image paths."""
    mean = [0.485, 0.456, 0.406]
    std = [0.229, 0.224, 0.225]
    feature_list = []

    for idx, p in enumerate(image_paths):
        try:
            with Image.open(p) as img:
                rgb = img.convert("RGB").resize((224, 224), Image.Resampling.BICUBIC)
                t = TF.normalize(TF.to_tensor(rgb), mean=mean, std=std).unsqueeze(0)
                feats, _ = extractor.extract_features(t, apply_512_projection=False)
                feature_list.append(feats.squeeze(0).numpy())
        except Exception as e:
            raise ValueError(
                f"Reference image could not be processed; refusing a partial PCA fit: {p}"
            ) from e

    if not feature_list:
        raise ValueError("Zero valid images could be processed from the provided input path.")

    return np.stack(feature_list, axis=0)


def verify_manifest_image_file(item, candidate: Path, dataset_root: Path) -> None:
    """Verify path containment, supported format, size, and SHA-256 against the manifest."""
    resolved_root = dataset_root.resolve()
    resolved_candidate = candidate.resolve()
    try:
        resolved_candidate.relative_to(resolved_root)
    except ValueError as exc:
        raise ValueError(
            f"Manifest path escapes dataset root: {item.relative_path}"
        ) from exc

    if resolved_candidate.suffix.lower() not in (".png", ".jpg", ".jpeg"):
        raise ValueError(f"Manifest image has unsupported format: {resolved_candidate}")
    if not resolved_candidate.is_file():
        raise ValueError(f"Manifest image is missing: {resolved_candidate}")
    if resolved_candidate.stat().st_size != item.file_size_bytes:
        raise ValueError(
            f"Manifest file-size mismatch for {item.item_id}: "
            f"expected {item.file_size_bytes}, found {resolved_candidate.stat().st_size}"
        )

    digest = hashlib.sha256()
    with resolved_candidate.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest().lower() != item.sha256.lower():
        raise ValueError(f"Manifest SHA-256 mismatch for item {item.item_id}")


def ensure_output_paths_available(output_dir: Path) -> None:
    """Fail closed rather than replacing any previously generated PCA artifact."""
    output_dir.mkdir(parents=True, exist_ok=True)
    expected_paths = [
        output_dir / f"pca_natural_vit_d{dim}.joblib"
        for dim in (4, 8)
    ] + [
        output_dir / f"pca_natural_vit_d{dim}.meta.json"
        for dim in (4, 8)
    ]
    existing = [path for path in expected_paths if path.exists()]
    if existing:
        names = ", ".join(path.name for path in existing)
        raise FileExistsError(
            "Refusing to overwrite existing natural PCA outputs: "
            f"{names}. Choose a new --output-dir to preserve prior artifacts."
        )


def main():
    args = parse_args()
    logger.info("=" * 60)
    logger.info("Project Q-Veritas: Natural Image PCA Calibration Pipeline")
    logger.info(f"Dataset Provenance: {args.dataset_provenance}")
    logger.info(f"Data Source Directory: {args.data_dir}")
    logger.info(f"Seed: {args.seed} | Split membership: verified dataset manifest")
    logger.info("=" * 60)

    if not args.data_dir.exists():
        logger.error(f"Provided dataset directory does not exist: {args.data_dir}")
        sys.exit(1)

    if not args.manifest_path.is_file():
        logger.error(f"Dataset manifest does not exist: {args.manifest_path}")
        sys.exit(1)

    try:
        manifest = DatasetManifest.model_validate_json(
            args.manifest_path.read_text(encoding="utf-8")
        )
    except Exception as exc:
        logger.error(f"Dataset manifest is invalid: {exc}")
        sys.exit(1)

    if manifest.splits is None or not manifest.splits.leakage_check_passed:
        logger.error("A manifest with verified source-group splits is required for empirical PCA fitting.")
        sys.exit(1)

    split_ids = {
        "train": set(manifest.splits.train_ids),
        "validation": set(manifest.splits.val_ids),
        "test": set(manifest.splits.test_ids),
    }
    if not split_ids["train"] or not split_ids["validation"]:
        logger.error("Manifest must contain non-empty train and validation partitions.")
        sys.exit(1)
    if (split_ids["train"] & split_ids["validation"]) or (split_ids["train"] & split_ids["test"]) or (split_ids["validation"] & split_ids["test"]):
        logger.error("Manifest item IDs overlap across splits.")
        sys.exit(1)

    item_by_id = {item.item_id: item for item in manifest.items}
    if len(item_by_id) != len(manifest.items):
        logger.error("Manifest contains duplicate item_id values.")
        sys.exit(1)
    missing_ids = (split_ids["train"] | split_ids["validation"] | split_ids["test"]) - set(item_by_id)
    if missing_ids:
        logger.error(f"Manifest split references unknown item IDs: {sorted(missing_ids)[:5]}")
        sys.exit(1)

    def resolve_split_files(item_ids):
        paths = []
        source_ids = set()
        for item_id in sorted(item_ids):
            item = item_by_id[item_id]
            if item.media_type != "image":
                continue
            candidate = args.data_dir / item.relative_path
            verify_manifest_image_file(item, candidate, args.data_dir)
            paths.append(candidate.resolve())
            source_ids.add(item.source_id)
        return paths, source_ids

    train_files, train_sources = resolve_split_files(split_ids["train"])
    val_files, val_sources = resolve_split_files(split_ids["validation"])
    _, test_sources = resolve_split_files(split_ids["test"])
    if train_sources & val_sources or train_sources & test_sources or val_sources & test_sources:
        logger.error("Source IDs overlap across manifest partitions; refusing PCA fit.")
        sys.exit(1)

    total_count = len(manifest.items)
    logger.info(
        f"Loaded {total_count} manifest items; fitting on {len(train_files)} train images "
        f"from {len(train_sources)} isolated sources; holding out {len(val_files)} validation images."
    )
    if len(train_files) < 20:
        logger.error(
            f"Insufficient training images ({len(train_files)}). Reference fitting requires at least 20."
        )
        sys.exit(1)

    try:
        ensure_output_paths_available(args.output_dir)
    except FileExistsError as exc:
        logger.error(str(exc))
        sys.exit(1)

    extractor = ViTFeatureExtractor.get_instance()

    logger.info("Extracting ViT-B/16 representations for training split...")
    X_train_768 = extract_features_from_files(train_files, extractor)
    logger.info(f"Extracted feature matrix shape: {X_train_768.shape}")

    from sklearn.decomposition import PCA

    # Fit PCA for target dimensions d=4 and d=8
    for target_dim in (4, 8):
        pca = PCA(n_components=target_dim, random_state=args.seed)
        pca.fit(X_train_768)

        artifact_name = f"pca_natural_vit_d{target_dim}.joblib"
        artifact_path = args.output_dir / artifact_name
        joblib.dump(pca, artifact_path)

        with open(artifact_path, "rb") as f:
            sha256 = hashlib.sha256(f.read()).hexdigest()

        meta = {
            "artifact_filename": artifact_name,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "corpus_type": "empirical_natural_media",
            "is_synthetic": False,
            "dataset_provenance": args.dataset_provenance,
            "total_manifest_items": total_count,
            "training_samples_fitted": len(train_files),
            "validation_samples_held_out": len(val_files),
            "training_source_groups": len(train_sources),
            "validation_source_groups": len(val_sources),
            "test_source_groups": len(test_sources),
            "dataset_manifest_sha256": manifest.manifest_sha256,
            "random_seed": args.seed,
            "train_split_ratio": manifest.splits.train_ratio,
            "feature_extractor": "torchvision.models.vit_b_16 (weights=ViT_B_16_Weights.DEFAULT)",
            "input_dimension": 768,
            "target_dimension": target_dim,
            "explained_variance": [round(float(v), 5) for v in pca.explained_variance_],
            "component_standard_deviations": [round(float(v), 5) for v in np.sqrt(pca.explained_variance_)],
            "explained_variance_ratio": [round(float(v), 5) for v in pca.explained_variance_ratio_],
            "cumulative_variance": round(float(np.sum(pca.explained_variance_ratio_)), 5),
            "sha256": sha256,
            "scientific_disclaimer": (
                "Fitted exclusively on approved natural media reference training split. "
                "Provides empirical reference manifold for Mahalanobis anomaly quantification."
            ),
        }

        meta_path = args.output_dir / f"pca_natural_vit_d{target_dim}.meta.json"
        with open(meta_path, "w", encoding="utf-8") as mf:
            json.dump(meta, mf, indent=2)

        logger.info(
            f"Successfully fitted and serialized {artifact_name} (Cumulative Variance: {meta['cumulative_variance']*100:.2f}%)"
        )
        logger.info(f"Saved metadata to {meta_path.name} (SHA-256: {sha256[:16]}...)")

    logger.info("Natural Image PCA Calibration complete.")


if __name__ == "__main__":
    main()
