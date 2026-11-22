"""
Project Q-Veritas: Trainable Non-Linear Autoencoder Bottleneck Network
Provides non-linear dimensionality compression and reconstruction residual quantification.
"""

from typing import Tuple, Dict, Any, Optional
import torch
import torch.nn as nn

from backend.core.exceptions import CompressionError
from backend.core.logging import get_logger

logger = get_logger("autoencoder")


class LatentBottleneckAutoencoder(nn.Module):
    """
    Symmetric non-linear deep autoencoder compressing 768-dimensional ViT features
    down to a compact d-dimensional latent vector (d=4 or d=8).
    """

    def __init__(self, in_features: int = 768, bottleneck_dim: int = 4):
        super().__init__()
        self.in_features = in_features
        self.bottleneck_dim = bottleneck_dim

        # Encoder network
        self.encoder = nn.Sequential(
            nn.Linear(in_features, 256),
            nn.LeakyReLU(0.2),
            nn.BatchNorm1d(256),
            nn.Linear(256, 64),
            nn.LeakyReLU(0.2),
            nn.BatchNorm1d(64),
            nn.Linear(64, bottleneck_dim),
            nn.Tanh(),  # Bounds latent features within [-1.0, 1.0] for quantum angle mapping
        )

        # Decoder network
        self.decoder = nn.Sequential(
            nn.Linear(bottleneck_dim, 64),
            nn.LeakyReLU(0.2),
            nn.BatchNorm1d(64),
            nn.Linear(64, 256),
            nn.LeakyReLU(0.2),
            nn.BatchNorm1d(256),
            nn.Linear(256, in_features),
        )

    def encode(self, x: torch.Tensor) -> torch.Tensor:
        """Projects [B, 768] -> [B, d]"""
        return self.encoder(x)

    def decode(self, z: torch.Tensor) -> torch.Tensor:
        """Reconstructs [B, d] -> [B, 768]"""
        return self.decoder(z)

    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """Returns (latent_z, reconstructed_x)"""
        z = self.encode(x)
        x_recon = self.decode(z)
        return z, x_recon


class AutoencoderReducer:
    """Service wrapper for Autoencoder inference and residual metrics."""

    def __init__(self, model_checkpoint_path: Optional[str] = None, bottleneck_dim: int = 4):
        self.bottleneck_dim = bottleneck_dim
        self.model = LatentBottleneckAutoencoder(in_features=768, bottleneck_dim=bottleneck_dim)
        self.model.eval()

    def compress(self, features: torch.Tensor) -> Tuple[torch.Tensor, Dict[str, Any]]:
        if features.shape[-1] != 768:
            raise CompressionError(f"Autoencoder expects 768 features, received {features.shape[-1]}")

        with torch.no_grad():
            z, recon = self.model(features)
            loss_l2 = torch.linalg.norm(features - recon, dim=-1).mean().item()

        metadata = {
            "method": "Autoencoder",
            "target_dim": self.bottleneck_dim,
            "compressed_shape": list(z.shape),
            "latent_vector": [round(float(v), 5) for v in z[0].tolist()],
            "reconstruction_error": round(loss_l2, 5),
        }
        return z, metadata
