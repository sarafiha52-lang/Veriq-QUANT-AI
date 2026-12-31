"""
Project Q-Veritas: Anti-Leakage Dataset Split Generator
Partitions datasets into train, validation, and test sets using strict group-aware isolation.
Guarantees zero data leakage: samples sharing the same source identity or video never cross split boundaries.
"""

import random
from collections import defaultdict
from typing import List, Dict, Set, Tuple
from backend.schemas.dataset import DatasetItem, DatasetSplitManifest
from backend.core.exceptions import QVeritasException
from backend.core.logging import get_logger

logger = get_logger("split_generator")


class DataLeakageError(QVeritasException):
    """Raised when data leakage between train, validation, or test partitions is detected."""
    def __init__(self, message: str):
        super().__init__(message=message, code="DATA_LEAKAGE_ERROR", status_code=400)


def generate_anti_leakage_splits(
    items: List[DatasetItem],
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    test_ratio: float = 0.15,
    random_seed: int = 42,
) -> DatasetSplitManifest:
    """
    Partitions dataset items into train/val/test splits grouped strictly by `source_id`.
    
    Invariants Enforced:
    1. Disjoint source IDs: No source identity appears in more than one partition.
    2. Comprehensive: Every unique item is assigned to exactly one partition.
    3. Deterministic: Given the same seed and items, the exact same partitions are produced.
    """
    if abs(train_ratio + val_ratio + test_ratio - 1.0) > 1e-4:
        raise ValueError(
            f"Split ratios must sum to 1.0 (got {train_ratio} + {val_ratio} + {test_ratio} = {train_ratio + val_ratio + test_ratio})"
        )

    if not items:
        raise ValueError("Cannot split empty items list.")

    # Group items by source_id
    source_to_items: Dict[str, List[DatasetItem]] = defaultdict(list)
    source_to_labels: Dict[str, Set[str]] = defaultdict(set)

    for item in items:
        source_to_items[item.source_id].append(item)
        source_to_labels[item.source_id].add(item.label)

    unique_sources = sorted(list(source_to_items.keys()))
    rng = random.Random(random_seed)
    rng.shuffle(unique_sources)

    # Stratify by each source's complete label signature. A source may contain
    # multiple media labels; assigning only its alphabetically first label would
    # silently misrepresent the group and distort class-level split accounting.
    label_to_sources: Dict[Tuple[str, ...], List[str]] = defaultdict(list)
    for src in unique_sources:
        label_signature = tuple(sorted(source_to_labels[src])) or ("unknown",)
        label_to_sources[label_signature].append(src)

    train_sources: Set[str] = set()
    val_sources: Set[str] = set()
    test_sources: Set[str] = set()

    # Stratify by class across splits at the group (source_id) level
    for label, sources_in_label in label_to_sources.items():
        n_sources = len(sources_in_label)
        n_train = int(round(n_sources * train_ratio))
        n_val = int(round(n_sources * val_ratio))
        # Ensure at least 1 in val and test if sufficient sources exist
        if n_sources >= 3:
            n_train = max(1, min(n_train, n_sources - 2))
            n_val = max(1, min(n_val, n_sources - n_train - 1))
        elif n_sources == 2:
            n_train = 1
            n_val = 0
        elif n_sources == 1:
            n_train = 1
            n_val = 0

        train_part = sources_in_label[:n_train]
        val_part = sources_in_label[n_train:n_train + n_val]
        test_part = sources_in_label[n_train + n_val:]

        train_sources.update(train_part)
        val_sources.update(val_part)
        test_sources.update(test_part)

    # If any sources remain unassigned, place in train
    all_assigned = train_sources | val_sources | test_sources
    for src in unique_sources:
        if src not in all_assigned:
            train_sources.add(src)

    # STRICT INVARIANT CHECK: Disjoint source sets
    intersection_tv = train_sources & val_sources
    intersection_tt = train_sources & test_sources
    intersection_vt = val_sources & test_sources

    if intersection_tv or intersection_tt or intersection_vt:
        raise DataLeakageError(
            f"CRITICAL LEAKAGE DETECTED! Overlapping sources between splits: "
            f"Train/Val: {intersection_tv}, Train/Test: {intersection_tt}, Val/Test: {intersection_vt}"
        )

    # Resolve items into partitions
    train_ids: List[str] = []
    val_ids: List[str] = []
    test_ids: List[str] = []

    for src in sorted(list(train_sources)):
        train_ids.extend([item.item_id for item in source_to_items[src]])

    for src in sorted(list(val_sources)):
        val_ids.extend([item.item_id for item in source_to_items[src]])

    for src in sorted(list(test_sources)):
        test_ids.extend([item.item_id for item in source_to_items[src]])

    # Verify item-level disjointness
    set_train_ids = set(train_ids)
    set_val_ids = set(val_ids)
    set_test_ids = set(test_ids)

    if (set_train_ids & set_val_ids) or (set_train_ids & set_test_ids) or (set_val_ids & set_test_ids):
        raise DataLeakageError("Item-level overlap detected across train/val/test splits.")

    logger.info(
        f"Generated anti-leakage splits: Train={len(train_ids)} ({len(train_sources)} sources), "
        f"Val={len(val_ids)} ({len(val_sources)} sources), "
        f"Test={len(test_ids)} ({len(test_sources)} sources)"
    )

    return DatasetSplitManifest(
        split_strategy="group_stratified_by_source_id",
        train_ratio=train_ratio,
        val_ratio=val_ratio,
        test_ratio=test_ratio,
        random_seed=random_seed,
        train_ids=sorted(train_ids),
        val_ids=sorted(val_ids),
        test_ids=sorted(test_ids),
        isolated_source_ids_train=sorted(list(train_sources)),
        isolated_source_ids_val=sorted(list(val_sources)),
        isolated_source_ids_test=sorted(list(test_sources)),
        leakage_check_passed=True,
    )
