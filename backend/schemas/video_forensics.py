"""
Project Q-Veritas: Video Forensics and Temporal Modeling Schemas
Defines structured contracts for frame-level classification, temporal sequence modeling, and segment localization.
"""

from typing import List, Dict, Optional, Literal
from pydantic import BaseModel, Field

VideoPredictionClass = Literal["authentic", "manipulated", "ai_generated", "inconclusive"]


class FrameAnalysisResult(BaseModel):
    """Detailed forensic results for an individual video frame."""
    frame_index: int
    timestamp_seconds: float
    predicted_class: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    probabilities: Dict[str, float]
    temporal_divergence: float = Field(
        ...,
        description="Cosine divergence from previous frame: 1 - cos(f_t, f_{t-1}). Zero for first frame.",
    )
    is_anomaly: bool = False


class SegmentAnomaly(BaseModel):
    """Localized temporal segment exhibiting high manipulation probability or splice artifacts."""
    segment_id: str
    start_seconds: float
    end_seconds: float
    start_frame: int
    end_frame: int
    duration_seconds: float
    mean_confidence: float
    peak_temporal_divergence: float
    anomaly_type: str = "TEMPORAL_INCOHERENCE_CLUSTER"
    description: str


class LearnedSequencePrediction(BaseModel):
    """Prediction from the PyTorch BiGRU + temporal attention sequence model."""
    model_name: str = "BiGRU_TemporalAttention_v1"
    architecture: str = "BiGRU (2-layer, 128-dim) + Temporal Attention Pooling"
    predicted_class: VideoPredictionClass
    confidence: float = Field(..., ge=0.0, le=1.0)
    probabilities: Dict[str, float]
    attention_weights: List[float] = Field(
        ...,
        description="Per-frame attention weights from temporal pooling highlighting anomalous moments",
    )
    temporal_anomaly_detected: bool
    inference_time_ms: float


class TemporalVideoAnalysisResult(BaseModel):
    """Complete temporal video analysis dossier distinguishing frame, sequence, and video verdicts."""
    analysis_id: str
    video_filename: str
    duration_seconds: float
    fps: float
    total_frames_in_video: int
    sampled_frames_count: int
    sampling_stride: int
    
    # 1. Video-Level Verdict
    video_level_prediction: VideoPredictionClass
    video_level_confidence: float = Field(..., ge=0.0, le=1.0)
    video_level_probabilities: Dict[str, float]
    is_inconclusive: bool = False
    
    # 2. Handcrafted Temporal Sequence Modeling Metrics
    temporal_model_name: str = "TemporalSequenceDivergenceAnalyzer"
    mean_temporal_divergence: float
    max_temporal_divergence: float
    temporal_inconsistency_index: float = Field(
        ...,
        description="Normalized measure [0.0, 1.0] of temporal flicker, splice boundary jumps, or synthetic instability",
    )

    # 3. Learned PyTorch Deep Sequence Model
    learned_temporal_prediction: Optional[LearnedSequencePrediction] = Field(
        default=None,
        description="Trained PyTorch BiGRU sequence model evaluation over ViT feature sequence [K, 768]",
    )
    
    # 4. Frame-Level Timeline and Segment Localization
    frame_timeline: List[FrameAnalysisResult]
    detected_anomalous_segments: List[SegmentAnomaly]
    
    execution_time_ms: float
    disclaimer: str = (
        "ACADEMIC NOTICE: Video temporal forensics metrics quantify feature sequence stability "
        "and frame classification consistency. Findings should be corroborated with multi-modal forensic tooling."
    )
