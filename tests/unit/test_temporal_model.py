"""
Project Q-Veritas: Unit Tests for Learned Temporal Video Sequence Model
"""

from pathlib import Path
import pytest
import numpy as np
import torch

from backend.services.video_forensics.temporal_model import (
    BiGRUTemporalSequenceModel,
    TemporalSequenceClassifier,
)
from backend.services.video_forensics.temporal_analyzer import TemporalVideoAnalyzer


def test_bigru_architecture_forward_pass():
    model = BiGRUTemporalSequenceModel(input_dim=768, hidden_dim=64, num_layers=2, num_classes=3)
    model.eval()

    # Batch of 2 video sequences with 10 frames each
    x = torch.randn(2, 10, 768)
    logits, att_weights = model(x)

    assert logits.shape == (2, 3)
    assert att_weights.shape == (2, 10)
    # Check that attention weights sum to 1 per sequence
    assert torch.allclose(att_weights.sum(dim=-1), torch.ones(2), atol=1e-5)


def test_bigru_masked_forward_pass():
    model = BiGRUTemporalSequenceModel(input_dim=768, hidden_dim=64, num_layers=2, num_classes=3)
    model.eval()

    # Sequence 1: 5 valid frames, 5 padded
    x = torch.randn(2, 10, 768)
    mask = torch.tensor([[True] * 5 + [False] * 5, [True] * 10])

    logits, att_weights = model(x, mask=mask)
    assert logits.shape == (2, 3)
    # Masked positions should have 0 attention
    assert torch.all(att_weights[0, 5:] == 0.0)
    assert torch.allclose(att_weights[0, :5].sum(), torch.tensor(1.0), atol=1e-5)


def test_temporal_sequence_classifier_inference(tmp_path: Path):
    chk_path = tmp_path / "test_sequence_model.pt"
    classifier = TemporalSequenceClassifier(checkpoint_path=chk_path)

    # 12-frame feature matrix
    feat_matrix = np.random.randn(12, 768).astype(np.float32)
    pred = classifier.predict_sequence(feat_matrix)

    assert pred.predicted_class in ("authentic", "manipulated", "ai_generated", "inconclusive")
    assert 0.0 <= pred.confidence <= 1.0
    assert len(pred.probabilities) == 3
    assert len(pred.attention_weights) == 12
    assert pred.inference_time_ms >= 0.0
    assert pred.model_name == "BiGRU_TemporalAttention_v1"


def test_temporal_video_analyzer_with_sequence_model(tmp_path: Path):
    # Verify analyzer initializes and holds the sequence model
    analyzer = TemporalVideoAnalyzer()
    assert analyzer.sequence_model is not None
    assert isinstance(analyzer.sequence_model, TemporalSequenceClassifier)
