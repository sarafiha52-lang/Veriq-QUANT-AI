"""
Project Q-Veritas: Dimensionality Compression Schemas
Validates PCA and Autoencoder output dimensions and variance ratios.
"""

from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class CompressionConfig(BaseModel):
    method: Literal["PCA", "Autoencoder"] = Field(default="PCA")
    target_dim: Literal[4, 8] = Field(default=4, description="Output dimension d=4 or d=8")


class CompressionResponse(BaseModel):
    method: str = Field(..., description="Compression technique applied")
    target_dim: int = Field(..., description="Target dimension (4 or 8)")
    compressed_shape: List[int] = Field(..., description="Output tensor shape [batch_size, d]")
    latent_vector: List[float] = Field(..., description="Compressed feature vector")
    variance_explained_ratio: Optional[List[float]] = Field(
        default=None, description="Explained variance per principal component"
    )
    cumulative_variance: Optional[float] = Field(
        default=None, description="Sum of explained variance ratios"
    )
    reconstruction_error: Optional[float] = Field(
        default=None, description="L2 norm reconstruction residual for micro-anomaly evaluation"
    )
