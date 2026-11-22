"""
Project Q-Veritas: PCA Dimensionality Compression Tests
Verifies mathematical invariants:
1. Output tensor shape is exactly [batch_size, 4] or [batch_size, 8]
2. Insufficient samples (< d) raises CompressionError during fitting
3. Reuse of fitted transform for inference without single-sample refitting
"""

import pytest
import numpy as np
import torch
from backend.services.compression.pca_reducer import PCAReducer
from backend.core.exceptions import CompressionError


def test_pca_insufficient_samples_rejection(tmp_path):
    reducer = PCAReducer(model_dir=tmp_path)
    # Only 2 samples for target_dim=4
    few_samples = np.random.randn(2, 768)
    with pytest.raises(CompressionError) as exc_info:
        reducer.fit_and_save(few_samples, target_dim=4)
    assert "Insufficient sample count" in str(exc_info.value)


def test_pca_fit_and_compress_d4(tmp_path):
    reducer = PCAReducer(model_dir=tmp_path)
    # 50 reference samples, 768 dimensions
    X_ref = np.random.randn(50, 768)
    artifact_path = reducer.fit_and_save(X_ref, target_dim=4)
    assert artifact_path.exists()

    # Inference test on single sample [1, 768]
    test_feature = torch.randn(1, 768)
    compressed, meta = reducer.compress(test_feature, target_dim=4)

    # Strictly verify shape invariant: [batch_size, 4]
    assert list(compressed.shape) == [1, 4]
    assert len(meta["latent_vector"]) == 4
    assert meta["target_dim"] == 4
    assert len(meta["variance_explained_ratio"]) == 4


def test_pca_fit_and_compress_d8(tmp_path):
    reducer = PCAReducer(model_dir=tmp_path)
    X_ref = np.random.randn(50, 768)
    artifact_path = reducer.fit_and_save(X_ref, target_dim=8)
    assert artifact_path.exists()

    # Inference test on batch of 3 samples [3, 768]
    test_batch = torch.randn(3, 768)
    compressed, meta = reducer.compress(test_batch, target_dim=8)

    # Strictly verify shape invariant: [3, 8]
    assert list(compressed.shape) == [3, 8]
    assert meta["target_dim"] == 8
    assert len(meta["variance_explained_ratio"]) == 8


def test_pca_invalid_target_dimension(tmp_path):
    reducer = PCAReducer(model_dir=tmp_path)
    test_feature = torch.randn(1, 768)
    with pytest.raises(CompressionError) as exc_info:
        reducer.compress(test_feature, target_dim=16)
    assert "Target dimension must be exactly 4 or 8" in str(exc_info.value)
