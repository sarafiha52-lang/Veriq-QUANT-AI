"""
Project Q-Veritas: Selective Classification & Uncertainty Calibration Engine
Calibrates rejection thresholds (confidence and entropy) exclusively on validation partitions.
Evaluates selective risk vs. coverage tradeoffs and guards against overconfident false positives.
"""

from typing import Dict, List, Tuple, Optional, Any
from pydantic import BaseModel, Field
import numpy as np
from sklearn.metrics import brier_score_loss

from backend.core.logging import get_logger

logger = get_logger("uncertainty_calibrator")


def compute_normalized_entropy(probs: np.ndarray, num_classes: int) -> float:
    """Computes Shannon entropy normalized to [0.0, 1.0]."""
    if num_classes <= 1:
        return 0.0
    eps = 1e-12
    p = np.clip(probs, eps, 1.0)
    ent = -np.sum(p * np.log(p))
    max_ent = np.log(num_classes)
    return float(np.clip(ent / max_ent, 0.0, 1.0))


class SelectiveCalibrationReport(BaseModel):
    """Evaluation of selective prediction thresholding on a validation partition."""
    calibration_status: str = Field(
        ...,
        description="'CALIBRATED_EMPIRICAL' or 'INSUFFICIENT_VALIDATION_EVIDENCE'",
    )
    validation_sample_count: int
    optimal_confidence_threshold: float
    optimal_max_entropy_threshold: float
    validation_coverage: float = Field(..., description="Proportion of samples accepted (not inconclusive)")
    validation_selective_risk: float = Field(..., description="Error rate exclusively on accepted samples")
    baseline_unfiltered_error_rate: float
    multi_class_brier_score: float
    expected_calibration_error: float
    risk_coverage_curve: List[Dict[str, float]]
    evidence_warning: Optional[str] = None


class UncertaintyCalibrator:
    """
    Selects rejection thresholds by evaluating the risk-coverage tradeoff on validation data.
    Never touches test splits.
    """

    MIN_SAMPLES_FOR_RELIABLE_CALIBRATION: int = 15

    def calibrate(
        self,
        val_probs: np.ndarray,
        val_true: np.ndarray,
        target_risk: float = 0.05,
        min_coverage: float = 0.50,
    ) -> SelectiveCalibrationReport:
        """
        Tunes (tau_conf, tau_entropy) to minimize selective risk below target_risk
        while maintaining at least min_coverage on the validation split.
        """
        n_samples, n_classes = val_probs.shape
        if n_samples == 0:
            raise ValueError("Validation probabilities matrix is empty.")

        val_preds = np.argmax(val_probs, axis=1)
        val_confidences = np.max(val_probs, axis=1)
        val_entropies = np.array([
            compute_normalized_entropy(val_probs[i], n_classes) for i in range(n_samples)
        ])

        # Baseline unfiltered error rate
        unfiltered_errors = np.sum(val_preds != val_true)
        baseline_error_rate = float(unfiltered_errors / n_samples)

        # Multi-class Brier score
        one_hot = np.zeros_like(val_probs)
        for i, t in enumerate(val_true):
            if t < n_classes:
                one_hot[i, t] = 1.0
        brier = float(np.mean(np.sum((val_probs - one_hot) ** 2, axis=1)))

        # Expected Calibration Error (ECE) across 10 confidence bins
        ece = self._compute_ece(val_confidences, val_preds == val_true)

        # Flag small sample warning
        status = "CALIBRATED_EMPIRICAL"
        warning = None
        if n_samples < self.MIN_SAMPLES_FOR_RELIABLE_CALIBRATION:
            status = "INSUFFICIENT_VALIDATION_EVIDENCE"
            warning = (
                f"Validation set size (N={n_samples}) is below statistical reliability threshold "
                f"(N={self.MIN_SAMPLES_FOR_RELIABLE_CALIBRATION}). Calibrated thresholds must be "
                f"treated as exploratory estimates."
            )
            logger.warning(warning)

        # Grid search over candidate thresholds
        candidate_confs = np.linspace(0.40, 0.90, 11)
        candidate_entropies = np.linspace(0.60, 0.95, 8)

        curve_points: List[Dict[str, float]] = []
        best_conf = 0.60
        best_entropy = 0.85
        best_risk = baseline_error_rate
        best_coverage = 1.0
        found_viable = False

        for conf in candidate_confs:
            for ent in candidate_entropies:
                accepted_mask = (val_confidences >= conf) & (val_entropies <= ent)
                n_accepted = int(np.sum(accepted_mask))

                if n_accepted == 0:
                    continue

                coverage = float(n_accepted / n_samples)
                errors_in_accepted = int(np.sum((val_preds != val_true) & accepted_mask))
                selective_risk = float(errors_in_accepted / n_accepted)

                curve_points.append({
                    "tau_conf": round(float(conf), 3),
                    "tau_entropy": round(float(ent), 3),
                    "coverage": round(coverage, 4),
                    "selective_risk": round(selective_risk, 4),
                })

                # Selection logic: prioritize risk <= target_risk with coverage >= min_coverage
                if selective_risk <= target_risk and coverage >= min_coverage:
                    if not found_viable or coverage > best_coverage:
                        best_conf = float(conf)
                        best_entropy = float(ent)
                        best_risk = selective_risk
                        best_coverage = coverage
                        found_viable = True
                elif not found_viable and selective_risk < best_risk and coverage >= min_coverage:
                    # Fallback to lowest risk achievable
                    best_conf = float(conf)
                    best_entropy = float(ent)
                    best_risk = selective_risk
                    best_coverage = coverage

        return SelectiveCalibrationReport(
            calibration_status=status,
            validation_sample_count=n_samples,
            optimal_confidence_threshold=round(best_conf, 3),
            optimal_max_entropy_threshold=round(best_entropy, 3),
            validation_coverage=round(best_coverage, 4),
            validation_selective_risk=round(best_risk, 4),
            baseline_unfiltered_error_rate=round(baseline_error_rate, 4),
            multi_class_brier_score=round(brier, 4),
            expected_calibration_error=round(ece, 4),
            risk_coverage_curve=curve_points[:15],
            evidence_warning=warning,
        )

    def _compute_ece(self, confidences: np.ndarray, accuracies: np.ndarray, n_bins: int = 5) -> float:
        """Computes Expected Calibration Error across confidence bins."""
        bin_boundaries = np.linspace(0, 1, n_bins + 1)
        ece = 0.0
        n_samples = len(confidences)

        for i in range(n_bins):
            in_bin = (confidences > bin_boundaries[i]) & (confidences <= bin_boundaries[i + 1])
            bin_size = np.sum(in_bin)
            if bin_size > 0:
                bin_acc = np.mean(accuracies[in_bin])
                bin_conf = np.mean(confidences[in_bin])
                ece += (bin_size / n_samples) * np.abs(bin_acc - bin_conf)

        return float(ece)
