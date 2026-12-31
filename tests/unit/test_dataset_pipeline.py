"""
Project Q-Veritas: Unit Tests for Dataset Management & Anti-Leakage Splitting Subsystem
"""

import tempfile
from pathlib import Path
import pytest
from PIL import Image

from backend.schemas.dataset import DatasetItem
from backend.services.dataset.manifest import (
    compute_sha256,
    detect_duplicates,
    build_manifest_from_directory,
)
from backend.services.dataset.split_generator import (
    generate_anti_leakage_splits,
    DataLeakageError,
)
from backend.services.dataset.dataset_manager import DatasetManager


def test_sha256_computation(tmp_path: Path):
    test_file = tmp_path / "test.txt"
    test_file.write_bytes(b"Q-Veritas Deterministic Provenance")
    sha = compute_sha256(test_file)
    assert len(sha) == 64
    # Recomputing must be bitwise identical
    assert sha == compute_sha256(test_file)


def test_duplicate_detection():
    item1 = DatasetItem(
        item_id="item-001",
        relative_path="authentic/subj_1/img1.png",
        media_type="image",
        label="authentic",
        source_id="subj_1",
        sha256="abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890",
        file_size_bytes=1024,
        dimensions=[224, 224],
    )
    # Duplicate item with same SHA256
    item2 = DatasetItem(
        item_id="item-002",
        relative_path="authentic/subj_2/img2.png",
        media_type="image",
        label="authentic",
        source_id="subj_2",
        sha256="abcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890",
        file_size_bytes=1024,
        dimensions=[224, 224],
    )
    unique_items, collisions = detect_duplicates([item1, item2])
    assert len(unique_items) == 1
    assert len(collisions) == 1
    assert collisions[0]["original_item_id"] == "item-001"
    assert collisions[0]["duplicate_item_id"] == "item-002"


def test_anti_leakage_split_disjointness():
    """Verifies that samples from the same subject source NEVER cross split boundaries."""
    items = []
    # 6 subjects, 4 images each = 24 images
    for subj_idx in range(1, 7):
        subj_id = f"subject_{subj_idx:02d}"
        for img_idx in range(4):
            item = DatasetItem(
                item_id=f"item-{subj_id}-{img_idx}",
                relative_path=f"authentic/{subj_id}/img_{img_idx}.png",
                media_type="image",
                label="authentic" if subj_idx % 2 == 0 else "manipulated",
                source_id=subj_id,
                sha256=f"hash_{subj_id}_{img_idx}".ljust(64, "0"),
                file_size_bytes=2048,
                dimensions=[224, 224],
            )
            items.append(item)

    splits = generate_anti_leakage_splits(
        items=items,
        train_ratio=0.60,
        val_ratio=0.20,
        test_ratio=0.20,
        random_seed=42,
    )

    assert splits.leakage_check_passed is True

    train_sources = set(splits.isolated_source_ids_train)
    val_sources = set(splits.isolated_source_ids_val)
    test_sources = set(splits.isolated_source_ids_test)

    # Invariant: Disjoint source identity sets
    assert len(train_sources & val_sources) == 0, "Train and Val share source identities!"
    assert len(train_sources & test_sources) == 0, "Train and Test share source identities!"
    assert len(val_sources & test_sources) == 0, "Val and Test share source identities!"

    # Invariant: Disjoint item IDs
    set_train = set(splits.train_ids)
    set_val = set(splits.val_ids)
    set_test = set(splits.test_ids)

    assert len(set_train & set_val) == 0
    assert len(set_train & set_test) == 0
    assert len(set_val & set_test) == 0
    assert len(set_train | set_val | set_test) == len(items)


def test_synthetic_benchmark_generation_and_manifest(tmp_path: Path):
    manager = DatasetManager(base_dir=tmp_path)
    manifest = manager.generate_synthetic_benchmark_dataset(
        name="test_bench",
        version="1.0.0",
        samples_per_class=4,
        seed=101,
    )

    assert manifest.total_items == 12  # 3 classes * 4 samples
    assert manifest.class_distribution["authentic"] == 4
    assert manifest.class_distribution["manipulated"] == 4
    assert manifest.class_distribution["ai_generated"] == 4
    assert manifest.splits is not None
    assert manifest.splits.leakage_check_passed is True

    # Check manifest loaded back from disk
    loaded = manager.get_dataset("test_bench", "1.0.0")
    assert loaded.total_items == 12
    assert loaded.manifest_sha256 == manifest.manifest_sha256


def test_public_benchmark_registry():
    registry = DatasetManager.get_public_benchmark_registry()
    assert "FaceForensics++" in registry
    assert "Celeb-DF-v2" in registry
    assert "DFDC" in registry
    assert "GenImage" in registry
    for name, meta in registry.items():
        assert "citation" in meta
        assert "classes" in meta
        assert "license" in meta



def test_anti_leakage_split_preserves_mixed_label_source_groups():
    items = []
    for source_index in range(6):
        source_id = f"mixed_source_{source_index}"
        labels = ("authentic", "manipulated") if source_index < 3 else ("ai_generated",)
        for item_index, label in enumerate(labels):
            items.append(
                DatasetItem(
                    item_id=f"{source_id}_{item_index}",
                    relative_path=f"{label}/{source_id}/{item_index}.png",
                    media_type="image",
                    label=label,
                    source_id=source_id,
                    sha256=(f"{source_id}_{item_index}".encode().hex() * 4)[:64].ljust(64, "0"),
                    file_size_bytes=100,
                    dimensions=[224, 224],
                )
            )

    splits = generate_anti_leakage_splits(items, 0.5, 0.25, 0.25, random_seed=11)
    assert splits.leakage_check_passed is True
    source_sets = [
        set(splits.isolated_source_ids_train),
        set(splits.isolated_source_ids_val),
        set(splits.isolated_source_ids_test),
    ]
    assert not (source_sets[0] & source_sets[1])
    assert not (source_sets[0] & source_sets[2])
    assert not (source_sets[1] & source_sets[2])
    assigned = set(splits.train_ids + splits.val_ids + splits.test_ids)
    assert assigned == {item.item_id for item in items}
