"""
Project Q-Veritas: Feature Projection Reconciliation Module
Provides an explicit, documented linear transformation from native 768 dimensions to 512 dimensions.
Resolves the PRD requirement while preserving mathematical transparency.
"""

from typing import Optional
import torch
import torch.nn as nn
from backend.core.logging import get_logger

logger = get_logger("feature_projection")


class DimensionProjector(nn.Module):
    """
    Deterministic linear projector mapping 768-dimensional native ViT representations
    to a 512-dimensional subspace.
    Uses an orthonormal projection initialized with a fixed seed for exact reproducibility.
    """

    def __init__(self, in_features: int = 768, out_features: int = 512, seed: int = 42):
        super().__init__()
        self.in_features = in_features
        self.out_features = out_features
        self.seed = seed

        # Deterministic orthonormal projection matrix via QR decomposition
        generator = torch.Generator().manual_seed(seed)
        random_matrix = torch.randn(in_features, out_features, generator=generator)
        q, _ = torch.linalg.qr(random_matrix)

        self.projection = nn.Parameter(q, requires_grad=False)
        self.layer_norm = nn.LayerNorm(out_features)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Projects [batch_size, 768] -> [batch_size, 512] with LayerNorm conditioning.
        """
        if x.shape[-1] != self.in_features:
            raise ValueError(
                f"Expected input feature width {self.in_features}, got {x.shape[-1]}"
            )
        
        # Linear projection: x @ Q
        projected = torch.matmul(x, self.projection)
        # Normalize to prevent scale drift
        out = self.layer_norm(projected)
        return out
