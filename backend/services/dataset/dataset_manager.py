"""
Project Q-Veritas: Dataset Manager and Benchmark Registry
Provides unified dataset lifecycle management, anti-leakage splitting, and local calibration generation.
"""

from pathlib import Path
from typing import List, Dict, Any, Optional
import json
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

from backend.core.config import settings
from backend.core.logging import get_logger
from backend.schemas.dataset import DatasetManifest, DatasetSummary, DatasetSplitManifest
from backend.services.dataset.manifest import (
    build_manifest_from_directory,
    save_manifest,
    load_manifest,
)
from backend.services.dataset.split_generator import generate_anti_leakage_splits

logger = get_logger("dataset_manager")


class DatasetManager:
    """
    Manages local dataset storage, manifests, and reproducible benchmarks.
    Default base directory: `data/datasets/`
    """

    def __init__(self, base_dir: Optional[Path] = None):
        self.base_dir = base_dir or (settings.PROJECT_ROOT / "data" / "datasets")
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def list_datasets(self) -> List[DatasetSummary]:
        """Scans the dataset directory and returns summaries of all registered manifests."""
        summaries: List[DatasetSummary] = []
        if not self.base_dir.exists():
            return summaries

        for ds_dir in self.base_dir.iterdir():
            if not ds_dir.is_dir():
                continue
            for v_dir in ds_dir.iterdir():
                if not v_dir.is_dir():
                    continue
                manifest_file = v_dir / "manifest.json"
                if manifest_file.exists():
                    try:
                        manifest = load_manifest(manifest_file)
                        dist = manifest.class_distribution
                        summaries.append(
                            DatasetSummary(
                                name=manifest.dataset_name,
                                version=manifest.version,
                                total_samples=manifest.total_items,
                                authentic_count=dist.get("authentic", 0),
                                manipulated_count=dist.get("manipulated", 0),
                                ai_generated_count=dist.get("ai_generated", 0),
                                has_splits=manifest.splits is not None,
                                leakage_verified=bool(manifest.splits and manifest.splits.leakage_check_passed),
                                manifest_path=str(manifest_file),
                            )
                        )
                    except Exception as e:
                        logger.warning(f"Error loading manifest at {manifest_file}: {e}")

        return summaries

    def get_dataset(self, name: str, version: str = "1.0.0") -> DatasetManifest:
        """Loads and returns a dataset manifest by name and version."""
        manifest_path = self.base_dir / name / version / "manifest.json"
        if not manifest_path.exists():
            raise FileNotFoundError(f"Dataset manifest not found: {manifest_path}")
        return load_manifest(manifest_path)

    def index_dataset(
        self,
        name: str,
        version: str = "1.0.0",
        description: str = "Forensic research dataset",
        license_terms: str = "Academic Research and Non-Commercial Scientific Evaluation Only",
        citation: Optional[str] = None,
    ) -> DatasetManifest:
        """
        Scans a dataset directory, builds its cryptographic manifest, and writes `manifest.json`.
        """
        dataset_path = self.base_dir / name / version
        if not dataset_path.exists():
            raise FileNotFoundError(f"Dataset path does not exist: {dataset_path}")

        manifest = build_manifest_from_directory(
            dataset_dir=dataset_path,
            dataset_name=name,
            version=version,
            description=description,
            license_terms=license_terms,
            citation=citation,
        )

        manifest_file = dataset_path / "manifest.json"
        save_manifest(manifest, manifest_file)
        return manifest

    def create_splits(
        self,
        name: str,
        version: str = "1.0.0",
        train_ratio: float = 0.70,
        val_ratio: float = 0.15,
        test_ratio: float = 0.15,
        random_seed: int = 42,
    ) -> DatasetManifest:
        """
        Computes and attaches anti-leakage train/validation/test splits to an existing dataset manifest.
        """
        manifest = self.get_dataset(name, version)
        splits = generate_anti_leakage_splits(
            items=manifest.items,
            train_ratio=train_ratio,
            val_ratio=val_ratio,
            test_ratio=test_ratio,
            random_seed=random_seed,
        )
        manifest.splits = splits

        # Re-save updated manifest
        manifest_path = self.base_dir / name / version / "manifest.json"
        save_manifest(manifest, manifest_path)
        return manifest

    def generate_synthetic_benchmark_dataset(
        self,
        name: str = "qv_synthetic_benchmark",
        version: str = "1.0.0",
        samples_per_class: int = 12,
        seed: int = 42,
    ) -> DatasetManifest:
        """
        Creates a reproducible, self-contained multi-class media forensics dataset
        using local algorithmic synthesizers (zero cloud cost).
        
        Classes:
        - `authentic`: Natural textured images with organic frequency spectra.
        - `manipulated`: Images with local splice boundaries and spatial gradient discontinuities.
        - `ai_generated`: Images with checkerboard high-frequency deconvolution artifacts.
        
        Each class features multiple distinct subject source IDs (e.g. subj_01, subj_02)
        to enable verifiable anti-leakage train/val/test splitting.
        """
        dataset_dir = self.base_dir / name / version
        dataset_dir.mkdir(parents=True, exist_ok=True)

        rng = np.random.RandomState(seed)
        classes = ["authentic", "manipulated", "ai_generated"]
        subjects = [f"subj_{i:02d}" for i in range(1, 7)]  # 6 subjects for grouping

        for c in classes:
            class_dir = dataset_dir / c
            class_dir.mkdir(parents=True, exist_ok=True)

            for i in range(samples_per_class):
                # Assign subject ID cyclically to ensure multiple samples per subject
                subj_id = subjects[i % len(subjects)]
                subj_dir = class_dir / subj_id
                subj_dir.mkdir(parents=True, exist_ok=True)

                img_path = subj_dir / f"{c}_{subj_id}_sample_{i:03d}.png"
                if not img_path.exists():
                    img = self._generate_specimen_image(c, seed=seed + i * 13, rng=rng)
                    img.save(img_path, format="PNG")

        # Build and sign the manifest
        manifest = self.index_dataset(
            name=name,
            version=version,
            description="Algorithmic multi-class calibration benchmark for authentic, manipulated, and AI-generated media",
            license_terms="Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)",
            citation="Q-Veritas Algorithmic Media Forensics Benchmark (2026)",
        )

        # Generate verified anti-leakage splits
        manifest = self.create_splits(
            name=name,
            version=version,
            train_ratio=0.70,
            val_ratio=0.15,
            test_ratio=0.15,
            random_seed=seed,
        )

        logger.info(f"Generated synthetic benchmark dataset: {manifest.total_items} samples in {dataset_dir}")
        return manifest

    def _generate_specimen_image(self, class_label: str, seed: int, rng: np.random.RandomState) -> Image.Image:
        """Generates a 224x224 RGB image with class-characteristic frequency and gradient features."""
        base_arr = rng.uniform(50, 200, (224, 224, 3)).astype(np.uint8)
        img = Image.fromarray(base_arr)
        draw = ImageDraw.Draw(img)

        # Draw structured natural geometric elements
        for _ in range(5):
            x1, y1 = rng.randint(20, 180, 2)
            x2, y2 = x1 + rng.randint(20, 60), y1 + rng.randint(20, 60)
            color = tuple(rng.randint(30, 230, 3).tolist())
            draw.rectangle([x1, y1, x2, y2], fill=color, outline=(255, 255, 255))

        if class_label == "authentic":
            # Smooth organic Gaussian blur mimicking natural lens point spread
            img = img.filter(ImageFilter.GaussianBlur(radius=1.2))
        elif class_label == "manipulated":
            # Introduce sharp rectangular splice artifact with abrupt boundary
            splice_box = [60, 60, 140, 140]
            splice_noise = rng.randint(0, 255, (80, 80, 3), dtype=np.uint8)
            splice_img = Image.fromarray(splice_noise).filter(ImageFilter.EDGE_ENHANCE_MORE)
            img.paste(splice_img, splice_box)
            # Sharp un-blurred boundary
            draw.rectangle(splice_box, outline=(200, 50, 50), width=1)
        elif class_label == "ai_generated":
            # Introduce periodic checkerboard artifact from deconvolution / upsampling layers
            arr = np.array(img, dtype=np.float32)
            grid_y, grid_x = np.mgrid[0:224, 0:224]
            checker = np.sin(grid_x * np.pi / 2.0) * np.sin(grid_y * np.pi / 2.0) * 25.0
            for c in range(3):
                arr[:, :, c] = np.clip(arr[:, :, c] + checker, 0, 255)
            img = Image.fromarray(arr.astype(np.uint8))

        return img

    @staticmethod
    def get_public_benchmark_registry() -> Dict[str, Any]:
        """
        Returns structured documentation and licensing information for major academic deepfake benchmarks.
        """
        return {
            "FaceForensics++": {
                "citation": "Rössler et al., 'FaceForensics++: Learning to Detect Manipulated Facial Images', ICCV 2019",
                "classes": ["authentic", "manipulated (Deepfakes, Face2Face, FaceSwap, NeuralTextures)"],
                "license": "Non-Commercial Research Use Only",
                "access_method": "Official benchmark terms of use application (TUM Visual Computing)",
                "recommended_structure": "data/datasets/faceforensics_pp/1.0.0/",
            },
            "Celeb-DF-v2": {
                "citation": "Li et al., 'Celeb-DF: A Large-scale Challenging Dataset for DeepFake Forensics', CVPR 2020",
                "classes": ["authentic (Celeb-real, YouTube-real)", "manipulated (Celeb-synthesis)"],
                "license": "University at Buffalo Research Agreement (Non-Commercial)",
                "access_method": "Academic download request to authors",
                "recommended_structure": "data/datasets/celeb_df_v2/2.0.0/",
            },
            "DFDC": {
                "citation": "Dolhansky et al., 'The Deepfake Detection Challenge Dataset', arXiv:2006.07397 (2020)",
                "classes": ["authentic", "manipulated"],
                "license": "Deepfake Detection Challenge Official Terms",
                "access_method": "Kaggle research dataset access",
                "recommended_structure": "data/datasets/dfdc/1.0.0/",
            },
            "GenImage": {
                "citation": "Zhu et al., 'GenImage: A Million-Scale Dataset for Detecting AI-Generated Images', NeurIPS 2023",
                "classes": ["authentic (ImageNet)", "ai_generated (Midjourney, StableDiffusion, DALL-E)"],
                "license": "Academic Research Use",
                "access_method": "Open academic benchmark repository",
                "recommended_structure": "data/datasets/genimage/1.0.0/",
            },
        }
