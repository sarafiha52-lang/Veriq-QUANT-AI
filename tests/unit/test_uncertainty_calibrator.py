"""
Project Q-Veritas: Unit Tests for Selective Classification & Uncertainty Calibration
"""

import pytest
import numpy as np

from backend.services.classifiers.uncertainty_calibrator import (
    UncertaintyCalibrator,
    SelectiveCalibrationReport,
)


def test_uncertainty_calibrator_small_sample_warning():
    calibrator = UncertaintyCalibrator()
    rng = np.random.RandomState(42)

    # 6 validation samples (< 15 threshold)
    val_probs = rng.dirichlet(np.ones(3), size=6)
    val_true = np.array([0, 1, 2, 0, 1, 2])

    report = calibrator.calibrate(val_probs, val_true)
    assert report.validation_sample_count == 6
    assert report.calibration_status == "INSUFFICIENT_VALIDATION_EVIDENCE"
    assert report.evidence_warning is not None
    assert "below statistical reliability threshold" in report.evidence_warning
    assert 0.40 <= report.optimal_confidence_threshold <= 0.90
    assert 0.60 <= report.optimal_max_entropy_threshold <= 0.95
    assert 0.0 <= report.multi_class_brier_score <= 2.0
    assert 0.0 <= report.expected_calibration_error <= 1.0


def test_uncertainty_calibrator_reliable_sample():
    calibrator = UncertaintyCalibrator()
    rng = np.random.RandomState(42)

    # 30 validation samples (>= 15 threshold)
    val_probs = rng.dirichlet(np.ones(3), size=30)
    val_true = rng.randint(0, 3, size=30)

    report = calibrator.calibrate(val_probs, val_true, target_risk=0.10, min_coverage=0.40)
    assert report.validation_sample_count == 30
    assert report.calibration_status == "CALIBRATED_EMPIRICAL"
    assert report.evidence_warning is None
    assert 0.0 <= report.validation_coverage <= 1.0
    assert 0.0 <= report.validation_selective_risk <= 1.0
