"""
Project Q-Veritas: Unit Tests for Academic Dataset Ingestion & Provenance Subsystem
"""

from pathlib import Path
import pytest
import numpy as np
from PIL import Image

from backend.services.dataset.ingestion import (
    DatasetIngestionManager,
    BENCHMARK_SPECIFICATIONS,
)


def test_benchmark_specifications_completeness():
    specs = DatasetIngestionManager.get_benchmark_specifications()
    expected_benchmarks = ["faceforensics_pp", "celeb_df_v2", "dfdc", "genimage"]
    for b in expected_benchmarks:
        assert b in specs
        assert "citation" in specs[b]
        assert "license" in specs[b]
        assert "default_folder_structure" in specs[b]
        assert "access_requirement" in specs[b]


def test_import_local_benchmark_directory_with_anti_leakage(tmp_path: Path):
    # Construct a synthetic mock FaceForensics++ directory structure
    src_dir = tmp_path / "mock_ffpp"
    real_dir = src_dir / "original_sequences" / "youtube" / "c23" / "videos"
    fake_dir = src_dir / "manipulated_sequences" / "Deepfakes" / "c23" / "videos"
    real_dir.mkdir(parents=True)
    fake_dir.mkdir(parents=True)

    # Create dummy image files acting as video frames or specimen frames
    for i in range(6):
        img = Image.fromarray((np.random.rand(224, 224, 3) * 255).astype(np.uint8))
        img.save(real_dir / f"subject_{i:02d}_001.png")

    for i in range(6):
        img = Image.fromarray((np.random.rand(224, 224, 3) * 255).astype(np.uint8))
        img.save(fake_dir / f"subject_{i:02d}_001.png")

    ingestion_mgr = DatasetIngestionManager(datasets_root=tmp_path / "imported")
    manifest = ingestion_mgr.import_local_benchmark_directory(
        source_dir=src_dir,
        benchmark_key="faceforensics_pp",
        dataset_name="test_ffpp_imported",
        version="1.0.0",
        train_ratio=0.60,
        val_ratio=0.20,
        test_ratio=0.20,
        seed=42,
    )

    assert manifest.dataset_name == "test_ffpp_imported"
    assert manifest.total_items == 12
    assert manifest.class_distribution["authentic"] == 6
    assert manifest.class_distribution["manipulated"] == 6
    assert manifest.splits is not None
    assert manifest.manifest_sha256 is not None

    # Check zero source identity overlap across partitions
    id_to_source = {item.item_id: item.source_id for item in manifest.items}
    train_sources = {id_to_source[i] for i in manifest.splits.train_ids}
    val_sources = {id_to_source[i] for i in manifest.splits.val_ids}
    test_sources = {id_to_source[i] for i in manifest.splits.test_ids}

    assert train_sources.isdisjoint(val_sources)
    assert train_sources.isdisjoint(test_sources)
    assert val_sources.isdisjoint(test_sources)
