"""
Project Q-Veritas: Comprehensive Analysis Result Schemas
The authoritative end-to-end payload contract returned to researchers and the API.
"""

from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field

from .media import MediaMetadata
from .vision import ViTFeatureResponse
from .compression import CompressionResponse
from .quantum import QuantumAnalyticsResponse


class ScientificEvaluation(BaseModel):
    classification_label: str = Field(
        default="EXPLORATORY_RESEARCH_RECORD",
        description="Formal status label adhering to academic integrity standards",
    )
    reference_distance_mahalanobis: float = Field(
        ..., description="Mahalanobis distance relative to reference manifold"
    )
    anomaly_score_normalized: float = Field(
        ..., description="Normalized anomaly divergence metric [0.0, 1.0]"
    )
    baseline_comparison: Dict[str, float] = Field(
        ..., description="Classical baseline comparison metrics"
    )
    disclaimer: str = Field(
        default=(
            "Quantum-enhanced feature measurements represent exploratory research hypotheses. "
            "Metrics are mathematically reproducible but do not constitute legal forensic proof."
        ),
        description="Academic caution statement",
    )


class AnalysisExecutionTimings(BaseModel):
    validation_ms: float
    ingestion_ms: float
    vit_extraction_ms: float
    compression_ms: float
    quantum_circuit_ms: float
    total_ms: float


class AnalysisResult(BaseModel):
    analysis_id: str = Field(..., description="Unique UUID for this analysis run")
    timestamp: str = Field(..., description="ISO 8601 execution timestamp")
    media_metadata: MediaMetadata
    classical_vision: ViTFeatureResponse
    compression: CompressionResponse
    quantum_analytics: QuantumAnalyticsResponse
    scientific_evaluation: ScientificEvaluation
    execution_timings: AnalysisExecutionTimings
