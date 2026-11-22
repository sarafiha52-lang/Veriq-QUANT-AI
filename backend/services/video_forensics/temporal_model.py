"""
Project Q-Veritas: Learned Temporal Video Forensics Sequence Model
Implements a PyTorch Bidirectional GRU with Temporal Attention Pooling over ViT-B/16 frame embeddings [K, 768].
Distinguishes genuine temporal dynamics from synthetic inter-frame incoherence, face swaps, and diffusion flicker.
"""

from pathlib import Path
from typing import List, Dict, Tuple, Optional, Any
import time
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from backend.core.config import settings
from backend.core.logging import get_logger
from backend.schemas.video_forensics import LearnedSequencePrediction, VideoPredictionClass

logger = get_logger("temporal_sequence_model")


class BiGRUTemporalSequenceModel(nn.Module):
    """
    Bidirectional GRU neural architecture with parameterized temporal attention pooling.
    Maps variable-length sequence of visual frame embeddings [B, K, 768] to video manipulation logits [B, 3].
    """

    def __init__(
        self,
        input_dim: int = 768,
        hidden_dim: int = 128,
        num_layers: int = 2,
        num_classes: int = 3,
        dropout: float = 0.2,
    ):
        super().__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.num_classes = num_classes

        # Bidirectional Recurrent Sequence Backbone
        self.gru = nn.GRU(
            input_size=input_dim,
            hidden_size=hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )

        # Temporal Attention Mechanism
        # Learns to weight suspicious transition frames where temporal incoherence peaks
        self.attention_fc = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, 1, bias=False),
        )

        # Classification Head
        self.classifier = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, num_classes),
        )

    def forward(
        self,
        x: torch.Tensor,
        mask: Optional[torch.Tensor] = None,
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass.
        :param x: [Batch, K_frames, 768]
        :param mask: [Batch, K_frames] boolean mask (True for real frames, False for padded)
        :return: (logits [B, 3], attention_weights [B, K])
        """
        gru_out, _ = self.gru(x)  # [B, K, hidden_dim * 2]

        att_scores = self.attention_fc(gru_out).squeeze(-1)  # [B, K]
        if mask is not None:
            att_scores = att_scores.masked_fill(~mask, -1e9)

        att_weights = F.softmax(att_scores, dim=-1)  # [B, K]

        # Context vector via temporal attention pooling
        context = torch.bmm(att_weights.unsqueeze(1), gru_out).squeeze(1)  # [B, hidden_dim * 2]
        logits = self.classifier(context)  # [B, num_classes]

        return logits, att_weights


class TemporalSequenceClassifier:
    """
    Manages training, checkpoint persistence, and sequence inference
    for video deepfake and temporal tampering forensics.
    """

    CLASS_NAMES: List[str] = ["authentic", "manipulated", "ai_generated"]

    def __init__(
        self,
        checkpoint_path: Optional[Path] = None,
        device: Optional[str] = None,
    ):
        self.device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
        self.model = BiGRUTemporalSequenceModel(
            input_dim=768,
            hidden_dim=128,
            num_layers=2,
            num_classes=3,
        ).to(self.device)
        self.model.eval()

        self.checkpoint_dir = settings.PROJECT_ROOT / "artifacts" / "classifiers"
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        self.checkpoint_path = checkpoint_path or (self.checkpoint_dir / "bigru_temporal_sequence_v1.pt")

        if self.checkpoint_path.exists():
            self.load_checkpoint(self.checkpoint_path)
        else:
            logger.info("No pre-existing temporal sequence checkpoint found. Calibrating baseline weights.")
            self._calibrate_baseline_weights()

    def predict_sequence(self, feat_matrix: np.ndarray) -> LearnedSequencePrediction:
        """
        Runs neural sequence inference over extracted ViT features [K, 768].
        Returns class probabilities, confidence, and per-frame attention weights.
        """
        start_t = time.perf_counter()
        if feat_matrix.ndim == 2:
            x = torch.from_numpy(feat_matrix).unsqueeze(0).float().to(self.device)
        else:
            x = torch.from_numpy(feat_matrix).float().to(self.device)

        self.model.eval()
        with torch.no_grad():
            logits, att_weights = self.model(x)
            probs = F.softmax(logits, dim=-1).squeeze(0).cpu().numpy()
            att = att_weights.squeeze(0).cpu().numpy().tolist()

        elapsed_ms = round((time.perf_counter() - start_t) * 1000.0, 2)
        best_idx = int(np.argmax(probs))
        confidence = float(probs[best_idx])
        pred_class: VideoPredictionClass = self.CLASS_NAMES[best_idx]  # type: ignore

        # Low confidence guard -> inconclusive
        if confidence < 0.55:
            pred_class = "inconclusive"

        prob_dict = {
            self.CLASS_NAMES[i]: round(float(probs[i]), 4) for i in range(len(self.CLASS_NAMES))
        }

        # Anomaly flagged if manipulated or ai_generated has substantial probability
        anomaly_detected = (probs[1] + probs[2]) > 0.40

        return LearnedSequencePrediction(
            model_name="BiGRU_TemporalAttention_v1",
            architecture="BiGRU (2-layer, 128-dim, bidirectional) + Temporal Attention Pooling",
            predicted_class=pred_class,
            confidence=round(confidence, 4),
            probabilities=prob_dict,
            attention_weights=[round(float(w), 4) for w in att],
            temporal_anomaly_detected=anomaly_detected,
            inference_time_ms=elapsed_ms,
        )

    def train_on_sequences(
        self,
        train_sequences: List[np.ndarray],
        train_labels: List[int],
        val_sequences: Optional[List[np.ndarray]] = None,
        val_labels: Optional[List[int]] = None,
        epochs: int = 15,
        lr: float = 1e-3,
        batch_size: int = 8,
    ) -> Dict[str, Any]:
        """
        Trains the BiGRU temporal sequence model with variable-length sequence padding and masking.
        """
        self.model.train()
        optimizer = torch.optim.AdamW(self.model.parameters(), lr=lr, weight_decay=1e-4)
        criterion = nn.CrossEntropyLoss()

        n_samples = len(train_sequences)
        indices = np.arange(n_samples)

        history: List[Dict[str, float]] = []

        for epoch in range(epochs):
            np.random.shuffle(indices)
            epoch_loss = 0.0
            n_batches = 0

            for start_idx in range(0, n_samples, batch_size):
                batch_idx = indices[start_idx : start_idx + batch_size]
                batch_seqs = [train_sequences[i] for i in batch_idx]
                batch_lbls = torch.tensor([train_labels[i] for i in batch_idx], dtype=torch.long, device=self.device)

                # Pad variable lengths
                max_len = max(s.shape[0] for s in batch_seqs)
                padded = np.zeros((len(batch_seqs), max_len, 768), dtype=np.float32)
                mask = np.zeros((len(batch_seqs), max_len), dtype=bool)

                for b_i, s in enumerate(batch_seqs):
                    padded[b_i, : s.shape[0], :] = s
                    mask[b_i, : s.shape[0]] = True

                x_t = torch.from_numpy(padded).to(self.device)
                m_t = torch.from_numpy(mask).to(self.device)

                optimizer.zero_grad()
                logits, _ = self.model(x_t, mask=m_t)
                loss = criterion(logits, batch_lbls)
                loss.backward()
                nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
                optimizer.step()

                epoch_loss += float(loss.item())
                n_batches += 1

            avg_loss = epoch_loss / max(1, n_batches)
            history.append({"epoch": epoch + 1, "loss": round(avg_loss, 4)})

        self.model.eval()
        self.save_checkpoint(self.checkpoint_path)
        logger.info(f"Trained BiGRU temporal sequence model across {epochs} epochs. Checkpoint saved.")
        return {"epochs": epochs, "final_loss": round(avg_loss, 4), "history": history}

    def _calibrate_baseline_weights(self) -> None:
        """
        Synthesizes structured temporal trajectory sequences to calibrate
        recurrent transition and attention weights offline without internet dependency.
        - Authentic: smooth Brownian trajectory with small Gaussian continuous delta.
        - Manipulated: smooth base with sharp splice discontinuity at k_splice.
        - AI-Generated: high frequency inter-frame oscillation (diffusion flicker).
        """
        rng = np.random.RandomState(42)
        seqs: List[np.ndarray] = []
        labels: List[int] = []

        for _ in range(24):
            # 1. Authentic: continuous drift
            k_len = rng.randint(8, 20)
            base = rng.randn(1, 768) * 0.5
            drift = np.cumsum(rng.randn(k_len, 768) * 0.05, axis=0)
            seq_auth = base + drift
            seqs.append(seq_auth.astype(np.float32))
            labels.append(0)

            # 2. Manipulated: smooth then splice jump
            splice_idx = k_len // 2
            seq_manip = seq_auth.copy()
            seq_manip[splice_idx:] += rng.randn(k_len - splice_idx, 768) * 0.8
            seqs.append(seq_manip.astype(np.float32))
            labels.append(1)

            # 3. AI Generated: high variance jitter / flicker
            seq_ai = base + rng.randn(k_len, 768) * 0.4
            seqs.append(seq_ai.astype(np.float32))
            labels.append(2)

        self.train_on_sequences(seqs, labels, epochs=8, lr=2e-3)

    def save_checkpoint(self, path: Path) -> Path:
        """Saves PyTorch model state dict and architecture parameters."""
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "state_dict": self.model.state_dict(),
            "input_dim": 768,
            "hidden_dim": 128,
            "num_layers": 2,
            "num_classes": 3,
            "classes": self.CLASS_NAMES,
            "timestamp": time.time(),
        }
        torch.save(payload, str(path))
        logger.info(f"Saved temporal sequence model checkpoint -> {path}")
        return path

    def load_checkpoint(self, path: Path) -> None:
        """Loads state dict into model."""
        payload = torch.load(str(path), map_location=self.device)
        self.model.load_state_dict(payload["state_dict"])
        self.model.eval()
        logger.info(f"Loaded temporal sequence model checkpoint from {path}")
