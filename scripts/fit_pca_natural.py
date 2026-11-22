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
        "--output-dir",
        type=Path,
        default=settings.PCA_MODEL_DIR,
        help="Destination directory for serialized PCA artifacts and metadata.",
    )
    parser.add_argument(
        "--train-split-ratio",
        type=float,
        default=0.8,
        help="Fraction of reference samples allocated to the reference fitting split (default: 0.8).",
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
            logger.warning(f"Skipping corrupt or unreadable image {p.name}: {e}")

    if not feature_list:
        raise ValueError("Zero valid images could be processed from the provided input path.")

    return np.stack(feature_list, axis=0)


def main():
    args = parse_args()
    logger.info("=" * 60)
    logger.info("Project Q-Veritas: Natural Image PCA Calibration Pipeline")
    logger.info(f"Dataset Provenance: {args.dataset_provenance}")
    logger.info(f"Data Source Directory: {args.data_dir}")
    logger.info(f"Seed: {args.seed} | Train Split Ratio: {args.train_split_ratio}")
    logger.info("=" * 60)

    if not args.data_dir.exists():
        logger.error(f"Provided dataset directory does not exist: {args.data_dir}")
        sys.exit(1)

    all_files = sorted(
        [p for p in args.data_dir.glob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg")]
    )
    total_count = len(all_files)
    logger.info(f"Discovered {total_count} candidate images in {args.data_dir}")

    if total_count < 20:
        logger.error(
            f"Insufficient sample count ({total_count}). Reference fitting requires at least 20 natural images."
        )
        sys.exit(1)

    # Deterministic train/validation split
    rng = np.random.default_rng(args.seed)
    indices = np.arange(total_count)
    rng.shuffle(indices)

    train_size = int(np.floor(total_count * args.train_split_ratio))
    train_indices = indices[:train_size]
    val_indices = indices[train_size:]

    train_files = [all_files[i] for i in train_indices]
    val_files = [all_files[i] for i in val_indices]
    logger.info(f"Partitioned dataset: {len(train_files)} training samples, {len(val_files)} validation samples.")

    extractor = ViTFeatureExtractor.get_instance()

    logger.info("Extracting ViT-B/16 representations for training split...")
    X_train_768 = extract_features_from_files(train_files, extractor)
    logger.info(f"Extracted feature matrix shape: {X_train_768.shape}")

    from sklearn.decomposition import PCA

    args.output_dir.mkdir(parents=True, exist_ok=True)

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
            "total_images_in_dataset": total_count,
            "training_samples_fitted": len(train_files),
            "validation_samples_held_out": len(val_files),
            "random_seed": args.seed,
            "train_split_ratio": args.train_split_ratio,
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
