"""
Project Q-Veritas: Schemas Package
"""

from .media import MediaMetadata
from .vision import ViTFeatureResponse, TensorStats
from .compression import CompressionConfig, CompressionResponse
from .quantum import QuantumCircuitConfig, QuantumAnalyticsResponse
from .analysis import AnalysisResult, ScientificEvaluation, AnalysisExecutionTimings

__all__ = [
    "MediaMetadata",
    "ViTFeatureResponse",
    "TensorStats",
    "CompressionConfig",
    "CompressionResponse",
    "QuantumCircuitConfig",
    "QuantumAnalyticsResponse",
    "AnalysisResult",
    "ScientificEvaluation",
    "AnalysisExecutionTimings",
]
