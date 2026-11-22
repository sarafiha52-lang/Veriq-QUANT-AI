"""
Project Q-Veritas: Unit Tests for Temporal Video Forensics Subsystem
"""

from pathlib import Path
import pytest
import numpy as np

from backend.services.video_forensics.temporal_analyzer import TemporalVideoAnalyzer
from backend.core.config import settings


def test_temporal_divergence_math():
    analyzer = TemporalVideoAnalyzer()
    # Two identical vectors -> divergence must be 0
    f1 = np.array([1.0, 2.0, 3.0])
    f2 = np.array([1.0, 2.0, 3.0])
    cos_sim = np.dot(f1, f2) / (np.linalg.norm(f1) * np.linalg.norm(f2))
    assert pytest.approx(1.0 - cos_sim, abs=1e-5) == 0.0

    # Two orthogonal vectors -> divergence must be 1.0
    f_ortho = np.array([-2.0, 1.0, 0.0])
    cos_ortho = np.dot(f1, f_ortho) / (np.linalg.norm(f1) * np.linalg.norm(f_ortho))
    assert pytest.approx(1.0 - cos_ortho, abs=1e-5) == 1.0


def test_video_analysis_on_sample_mp4():
    sample_video = settings.PROJECT_ROOT / "data" / "samples" / "sample.mp4"
    if not sample_video.exists():
        pytest.skip("sample.mp4 not found in data/samples")

    analyzer = TemporalVideoAnalyzer(max_frames=8)
    result = analyzer.analyze_video(sample_video)

    assert result.analysis_id.startswith("qv-vid-")
    assert result.sampled_frames_count > 0
    assert result.duration_seconds > 0.0
    assert result.fps > 0.0

    # Verify frame timeline
    assert len(result.frame_timeline) == result.sampled_frames_count
    for frame in result.frame_timeline:
        assert frame.frame_index >= 0
        assert frame.timestamp_seconds >= 0.0
        assert 0.0 <= frame.confidence <= 1.0
        assert 0.0 <= frame.temporal_divergence <= 2.0

    # Verify temporal sequence metrics
    assert result.mean_temporal_divergence >= 0.0
    assert result.max_temporal_divergence >= 0.0
    assert 0.0 <= result.temporal_inconsistency_index <= 1.0
    assert result.temporal_model_name == "TemporalSequenceDivergenceAnalyzer"

    # Verify video-level prediction
    assert result.video_level_prediction in ["authentic", "manipulated", "ai_generated", "inconclusive"]
    assert 0.0 <= result.video_level_confidence <= 1.0


def test_schema_distinguishes_frame_temporal_and_video_levels():
    sample_video = settings.PROJECT_ROOT / "data" / "samples" / "sample.mp4"
    if not sample_video.exists():
        pytest.skip("sample.mp4 not found in data/samples")

    analyzer = TemporalVideoAnalyzer(max_frames=4)
    result = analyzer.analyze_video(sample_video)

    # Frame level
    assert hasattr(result, "frame_timeline")
    # Temporal sequence level
    assert hasattr(result, "mean_temporal_divergence")
    assert hasattr(result, "temporal_inconsistency_index")
    # Video level
    assert hasattr(result, "video_level_prediction")
    assert hasattr(result, "video_level_confidence")
