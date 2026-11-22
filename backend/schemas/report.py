"""
Project Q-Veritas: Academic Research Experiment and Evaluation Report Schemas
Defines contracts for exportable, peer-review-ready forensic experiment dossiers.
"""

from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from backend.schemas.classifier import EvaluationMetrics


class RocCurvePoint(BaseModel):
    """Coordinates on an empirical ROC curve."""
    fpr: float
    tpr: float
    threshold: float


class ClassRocData(BaseModel):
    """ROC curve coordinate sequence and AUC for a specific class."""
    class_name: str
    auc: float
    points: List[RocCurvePoint]


class MisclassifiedSpecimen(BaseModel):
    """Detailed error analysis record for a misclassified specimen."""
    item_id: str
    relative_path: str
    true_label: str
    predicted_label: str
    confidence: float
    entropy: float
    error_type: str = "FALSE_PREDICTION"


class ResearchExperimentReport(BaseModel):
    """Complete reproducible scientific experiment report."""
    experiment_id: str
    title: str
    timestamp: str
    dataset_name: str
    dataset_version: str
    dataset_manifest_sha256: str
    model_name: str
    model_version: str
    feature_backbone: str
    
    # Quantitative Results
    metrics: EvaluationMetrics
    roc_curves: Optional[List[ClassRocData]] = None
    
    # Qualitative Error Analysis
    error_analysis_summary: Dict[str, Any]
    misclassified_samples: List[MisclassifiedSpecimen]
    
    # Provenance & Reproducibility
    reproducibility: Dict[str, Any]
    academic_conclusions: str
    export_formats: List[str] = ["json", "markdown"]
