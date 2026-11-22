"""
Project Q-Veritas: Unit Tests for Supervised Image Forensics Classifier
"""

from pathlib import Path
import pytest
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from backend.services.classifiers.image_classifier import (
    ImageForensicsClassifier,
    compute_normalized_entropy,
)
from backend.services.dataset.dataset_manager import DatasetManager
from backend.core.config import settings


def test_normalized_entropy():
    # Degenerate (100% confidence on class 0)
    p_certain = np.array([1.0, 0.0, 0.0])
    ent_certain = compute_normalized_entropy(p_certain, 3)
    assert pytest.approx(ent_certain, abs=1e-4) == 0.0

    # Uniform (1/3 on each class = maximum ambiguity)
    p_uniform = np.array([1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0])
    ent_uniform = compute_normalized_entropy(p_uniform, 3)
    assert pytest.approx(ent_uniform, abs=1e-4) == 1.0


def test_inconclusive_prediction_behavior():
    classifier = ImageForensicsClassifier(confidence_threshold=0.70)
    # Mock model and scaler
    classifier.scaler = StandardScaler()
    classifier.scaler.mean_ = np.zeros(768)
    classifier.scaler.scale_ = np.ones(768)

    classifier.model = LogisticRegression()
    classifier.model.classes_ = np.array([0, 1, 2])
    # Set mock weights and intercept so prediction produces ambiguous probabilities [0.4, 0.35, 0.25]
    classifier.model.coef_ = np.zeros((3, 768))
    classifier.model.intercept_ = np.array([0.4, 0.35, 0.25])

    feat = np.zeros(768)
    pred = classifier.predict(feat)

    # Since peak probability is 0.37 (below 0.70 threshold), it must be inconclusive
    assert pred.is_inconclusive is True
    assert pred.predicted_class == "inconclusive"
    assert "below decision threshold" in pred.inconclusive_reason.lower()


def test_training_and_checkpoint_on_benchmark_dataset(tmp_path: Path):
    manager = DatasetManager()
    manifest = manager.get_dataset("qv_synthetic_benchmark", "1.0.0")
    dataset_root = manager.base_dir / "qv_synthetic_benchmark" / "1.0.0"

    classifier = ImageForensicsClassifier(checkpoint_dir=tmp_path)
    metrics = classifier.train(
        manifest=manifest,
        dataset_root=dataset_root,
        model_name="test_vit_head",
        version="1.0.0",
    )

    # Verify metrics structure
    assert 0.0 <= metrics.accuracy <= 1.0
    assert 0.0 <= metrics.macro_f1 <= 1.0
    assert metrics.total_test_samples > 0
    assert len(metrics.confusion_matrix) == 3
    assert metrics.leakage_check_verified is True

    # Verify checkpoint on disk
    chk_file = tmp_path / "test_vit_head_1.0.0.joblib"
    meta_file = tmp_path / "test_vit_head_1.0.0.meta.json"
    assert chk_file.exists()
    assert meta_file.exists()

    # Verify loading checkpoint and prediction
    loaded_classifier = ImageForensicsClassifier(checkpoint_dir=tmp_path)
    loaded_classifier.load_checkpoint(chk_file)
    assert loaded_classifier.model is not None

    sample_img = dataset_root / manifest.items[0].relative_path
    pred = loaded_classifier.predict_from_image(sample_img)
    assert pred.predicted_class in ["authentic", "manipulated", "ai_generated", "inconclusive"]
    assert 0.0 <= pred.confidence <= 1.0
