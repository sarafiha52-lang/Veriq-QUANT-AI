"""
Project Q-Veritas: Supervised Classifier Schemas and Evaluation Contracts
Defines types for multi-class classification, uncertainty/inconclusive handling, and empirical metrics.
"""

from typing import Dict, List, Optional, Literal, Any
from pydantic import BaseModel, Field

PredictedClass = Literal["authentic", "manipulated", "ai_generated", "inconclusive"]


class ClassificationPrediction(BaseModel):
    """Result of a supervised forensic classification inference."""
    predicted_class: PredictedClass
    confidence: float = Field(..., ge=0.0, le=1.0)
    probabilities: Dict[str, float] = Field(..., description="Calibrated softmax probabilities per class")
    is_inconclusive: bool = Field(default=False)
    inconclusive_reason: Optional[str] = None
    entropy: float = Field(..., ge=0.0, description="Normalized prediction entropy in [0.0, 1.0]")
    model_name: str
    model_version: str
    feature_backbone: str = "vit_b_16"
    inference_time_ms: float = Field(..., ge=0.0)


class EvaluationMetrics(BaseModel):
    """Empirically computed classification metrics on a held-out test split."""
    accuracy: float = Field(..., ge=0.0, le=1.0)
    macro_precision: float = Field(..., ge=0.0, le=1.0)
    macro_recall: float = Field(..., ge=0.0, le=1.0)
    macro_f1: float = Field(..., ge=0.0, le=1.0)
    weighted_f1: float = Field(..., ge=0.0, le=1.0)
    roc_auc: Optional[float] = Field(default=None, description="One-vs-Rest Macro ROC-AUC")
    brier_score: float = Field(..., ge=0.0, description="Multi-class Brier calibration score")
    classes: List[str]
    confusion_matrix: List[List[int]] = Field(..., description="Confusion matrix: rows=true, cols=pred")
    support_per_class: Dict[str, int]
    total_test_samples: int
    eval_timestamp: str
    dataset_manifest_sha256: str
    leakage_check_verified: bool = True
    calibration_report: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Selective prediction calibration results obtained strictly on validation split",
    )


class CrossDatasetEvaluationReport(BaseModel):
    """Empirical assessment of model generalization across distinct research datasets (domain shift)."""
    source_model: str
    source_version: str
    source_manifest_sha256: str
    source_test_accuracy: Optional[float] = None
    target_dataset_name: str
    target_manifest_sha256: str
    target_samples: int
    target_metrics: EvaluationMetrics
    domain_shift_accuracy_drop: Optional[float] = Field(
        default=None,
        description="source_test_accuracy - target_accuracy (positive indicates degradation under domain shift)",
    )
    domain_shift_f1_drop: Optional[float] = None
    scientific_interpretation: str
