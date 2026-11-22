"""
Project Q-Veritas: Academic Dataset Ingestion & Normalization Subsystem
Provides formal import adapters, label mappings, and provenance tracking for major forensics benchmarks:
- FaceForensics++ (TUM)
- Celeb-DF v2 (University at Buffalo)
- DFDC (Meta / Kaggle)
- GenImage (NeurIPS 2023)
"""

from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import json
import hashlib
import shutil
from datetime import datetime, timezone
from PIL import Image

from backend.core.config import settings
from backend.core.logging import get_logger
from backend.schemas.dataset import DatasetManifest, DatasetItem, MediaClassLabel, MediaType
from backend.services.dataset.manifest import compute_sha256, detect_duplicates, save_manifest
from backend.services.dataset.split_generator import generate_anti_leakage_splits

logger = get_logger("dataset_ingestion")

# Standardized benchmark metadata and terms of use
BENCHMARK_SPECIFICATIONS: Dict[str, Dict[str, Any]] = {
    "faceforensics_pp": {
        "title": "FaceForensics++: Learning to Detect Manipulated Facial Images",
        "citation": "Rössler et al., ICCV 2019",
        "official_url": "https://github.com/ondyari/FaceForensics",
        "access_requirement": "Submission of academic Terms of Use agreement to TUM Visual Computing group.",
        "license": "Non-commercial research and scientific evaluation use only.",
        "default_folder_structure": {
            "authentic": ["original_sequences/youtube/c23/videos/"],
            "manipulated": [
                "manipulated_sequences/Deepfakes/c23/videos/",
                "manipulated_sequences/Face2Face/c23/videos/",
                "manipulated_sequences/FaceSwap/c23/videos/",
                "manipulated_sequences/NeuralTextures/c23/videos/",
            ],
            "ai_generated": [],
        },
        "supported_media": ["video", "image"],
    },
    "celeb_df_v2": {
        "title": "Celeb-DF: A Large-scale Challenging Dataset for DeepFake Forensics",
        "citation": "Li et al., CVPR 2020",
        "official_url": "https://github.com/yuezunli/celeb-deepfakeforensics",
        "access_requirement": "Formal request to University at Buffalo (UB Media Forensic Lab).",
        "license": "Research and non-commercial educational use.",
        "default_folder_structure": {
            "authentic": ["Celeb-real/", "YouTube-real/"],
            "manipulated": ["Celeb-synthesis/"],
            "ai_generated": [],
        },
        "supported_media": ["video", "image"],
    },
    "dfdc": {
        "title": "The Deepfake Detection Challenge Dataset",
        "citation": "Dolhansky et al., arXiv:2006.07397, 2020",
        "official_url": "https://www.kaggle.com/c/deepfake-detection-challenge",
        "access_requirement": "Kaggle research verification & competition license agreement.",
        "license": "DFDC Official Dataset Terms.",
        "default_folder_structure": {
            "authentic": ["real/"],
            "manipulated": ["fake/"],
            "ai_generated": [],
        },
        "supported_media": ["video"],
    },
    "genimage": {
        "title": "GenImage: A Million-Scale Dataset for Detecting AI-Generated Images",
        "citation": "Zhu et al., NeurIPS 2023",
        "official_url": "https://github.com/GenImage-Dataset/GenImage",
        "access_requirement": "Public open research repository download (OpenDataLab).",
        "license": "Academic research use.",
        "default_folder_structure": {
            "authentic": ["nature/"],
            "ai_generated": [
                "midjourney/",
                "stable_diffusion_v1_4/",
                "stable_diffusion_v1_5/",
                "wukong/",
                "glide/",
                "adm/",
                "vqdm/",
                "biggan/",
            ],
            "manipulated": [],
        },
        "supported_media": ["image"],
    },
}


class DatasetIngestionManager:
    """
    Handles local dataset mounting, schema normalization, anti-leakage splitting,
    and provenance tracking for both local specimens and academic benchmarks.
    """

    def __init__(self, datasets_root: Optional[Path] = None):
        self.datasets_root = datasets_root or (settings.PROJECT_ROOT / "data" / "datasets")
        self.datasets_root.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def get_benchmark_specifications() -> Dict[str, Dict[str, Any]]:
        """Returns official access specifications, licensing terms, and directory structures."""
        return BENCHMARK_SPECIFICATIONS

    def import_local_benchmark_directory(
        self,
        source_dir: Path,
        benchmark_key: str,
        dataset_name: str,
        version: str = "1.0.0",
        custom_description: Optional[str] = None,
        train_ratio: float = 0.70,
        val_ratio: float = 0.15,
        test_ratio: float = 0.15,
        seed: int = 42,
    ) -> DatasetManifest:
        """
        Scans a legitimately downloaded academic dataset directory,
        maps its subfolders into standardized Q-Veritas classes:
        - `authentic`
        - `manipulated`
        - `ai_generated`
        Preserves original technique labels, generates SHA-256 manifests,
        and creates strictly group-isolated anti-leakage train/val/test splits.
        """
        if not source_dir.exists():
            raise FileNotFoundError(f"Source directory does not exist: {source_dir}")

        spec = BENCHMARK_SPECIFICATIONS.get(benchmark_key)
        license_terms = spec["license"] if spec else "Academic Research Use"
        citation = spec["citation"] if spec else "Local Forensic Benchmark"
        description = custom_description or (spec["title"] if spec else f"Imported {dataset_name} dataset")

        valid_exts = {".png", ".jpg", ".jpeg", ".webp", ".mp4"}
        collected_items: List[DatasetItem] = []

        # Target directory in Q-Veritas storage
        target_dir = self.datasets_root / dataset_name / version
        target_dir.mkdir(parents=True, exist_ok=True)

        # Label resolution map: maps folder names to standard taxonomy
        folder_label_map: Dict[str, Tuple[MediaClassLabel, Optional[str]]] = {
            # Authentic
            "authentic": ("authentic", None),
            "real": ("authentic", None),
            "original": ("authentic", None),
            "nature": ("authentic", None),
            "celeb-real": ("authentic", None),
            "youtube-real": ("authentic", None),
            # Manipulated (Deepfakes / splicing)
            "manipulated": ("manipulated", None),
            "fake": ("manipulated", None),
            "deepfakes": ("manipulated", "Deepfakes"),
            "face2face": ("manipulated", "Face2Face"),
            "faceswap": ("manipulated", "FaceSwap"),
            "neuraltextures": ("manipulated", "NeuralTextures"),
            "celeb-synthesis": ("manipulated", "Celeb-Synthesis"),
            # AI-Generated (Diffusion / GAN synthesis)
            "ai_generated": ("ai_generated", None),
            "synthetic": ("ai_generated", None),
            "midjourney": ("ai_generated", "Midjourney"),
            "stable_diffusion": ("ai_generated", "StableDiffusion"),
            "stable_diffusion_v1_4": ("ai_generated", "StableDiffusion_v1_4"),
            "stable_diffusion_v1_5": ("ai_generated", "StableDiffusion_v1_5"),
            "dalle": ("ai_generated", "DALL-E"),
            "glide": ("ai_generated", "GLIDE"),
            "biggan": ("ai_generated", "BigGAN"),
        }

        # Scan source directory recursively
        for path in source_dir.rglob("*"):
            if path.is_file() and path.suffix.lower() in valid_exts:
                # Infer label and technique from path segments
                norm_label: MediaClassLabel = "authentic"
                technique: Optional[str] = None

                for part in reversed(path.parts[:-1]):
                    part_lower = part.lower().replace(" ", "_")
                    if part_lower in folder_label_map:
                        norm_label, technique = folder_label_map[part_lower]
                        break

                # Source grouping for anti-leakage:
                # For videos: video file stem is the unique source_id.
                # For images: parent directory or subject token is source_id.
                is_video = path.suffix.lower() == ".mp4"
                if is_video:
                    source_id = path.stem.split("_")[0] if "_" in path.stem else path.stem
                else:
                    source_id = path.parent.name if path.parent != source_dir else path.stem.split("_")[0]

                # Compute hash and inspect dimensions
                file_hash = compute_sha256(path)
                file_size = path.stat().st_size
                rel_path = path.relative_to(source_dir).as_posix()

                dims = [0, 0]
                if not is_video:
                    try:
                        with Image.open(path) as img:
                            dims = [img.width, img.height]
                    except Exception:
                        dims = [224, 224]
                else:
                    dims = [1920, 1080]

                item = DatasetItem(
                    item_id=f"item-{file_hash[:16]}",
                    relative_path=rel_path,
                    media_type="video" if is_video else "image",
                    label=norm_label,
                    source_id=source_id,
                    sha256=file_hash,
                    file_size_bytes=file_size,
                    dimensions=dims,
                    manipulation_technique=technique,
                    license=license_terms,
                    attribution=citation,
                )
                collected_items.append(item)

        if not collected_items:
            raise ValueError(f"No valid media files found in source directory: {source_dir}")

        # Deduplicate identical SHA-256 hashes
        unique_items, collisions = detect_duplicates(collected_items)

        # Ensure files are placed inside target_dir if imported from an external folder
        if source_dir.resolve() != target_dir.resolve():
            for item in unique_items:
                src_path = source_dir / item.relative_path
                dst_path = target_dir / item.relative_path
                dst_path.parent.mkdir(parents=True, exist_ok=True)
                if not dst_path.exists() or dst_path.stat().st_size != item.file_size_bytes:
                    shutil.copy2(src_path, dst_path)

        # Compute distributions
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

        # Compute and attach verified anti-leakage splits
        manifest.splits = generate_anti_leakage_splits(
            items=manifest.items,
            train_ratio=train_ratio,
            val_ratio=val_ratio,
            test_ratio=test_ratio,
            random_seed=seed,
        )

        # Digest
        m_bytes = json.dumps(manifest.model_dump(exclude={"manifest_sha256"}), sort_keys=True).encode("utf-8")
        manifest.manifest_sha256 = hashlib.sha256(m_bytes).hexdigest()

        # Save manifest
        manifest_file = target_dir / "manifest.json"
        save_manifest(manifest, manifest_file)
        logger.info(
            f"Successfully imported benchmark '{dataset_name}' ({manifest.total_items} items, "
            f"{len(sources)} source groups) -> {manifest_file}"
        )
        return manifest

    def create_import_guide_markdown(self) -> str:
        """Generates formal user documentation detailing how to mount external benchmarks."""
        lines = [
            "# Q-Veritas Academic Benchmark Ingestion Guide",
            "",
            "This guide provides exact directory structures and access procedures for integrating",
            "legitimately obtained research datasets into Q-Veritas without data leakage.",
            "",
            "---",
            "",
            "## 1. Supported Academic Benchmarks",
            "",
        ]
        for key, spec in BENCHMARK_SPECIFICATIONS.items():
            lines.extend([
                f"### {spec['title']}",
                f"- **Citation:** {spec['citation']}",
                f"- **Official URL:** [{spec['official_url']}]({spec['official_url']})",
                f"- **Access Requirements:** {spec['access_requirement']}",
                f"- **Licensing:** {spec['license']}",
                "- **Expected Directory Structure:**",
                "```text",
                f"data/datasets/{key}/1.0.0/",
            ])
            for cls, folders in spec["default_folder_structure"].items():
                for f in folders:
                    lines.append(f"  └── {f} ({cls})")
            lines.extend([
                "```",
                "",
            ])

        lines.extend([
            "---",
            "",
            "## 2. Ingestion CLI / Python Command",
            "",
            "To index and generate anti-leakage splits for an imported dataset:",
            "```python",
            "from pathlib import Path",
            "from backend.services.dataset.ingestion import DatasetIngestionManager",
            "",
            "manager = DatasetIngestionManager()",
            "manifest = manager.import_local_benchmark_directory(",
            "    source_dir=Path('data/datasets/faceforensics_pp/1.0.0'),",
            "    benchmark_key='faceforensics_pp',",
            "    dataset_name='faceforensics_pp',",
            "    version='1.0.0',",
            ")",
            "print(f'Imported {manifest.total_items} samples across {manifest.unique_sources_count} source groups.')",
            "```",
        ])
        return "\n".join(lines)
