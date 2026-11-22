"""
Project Q-Veritas: Classical Vision Schemas
Validates ViT-B/16 extraction statistics, tensor shapes, and projections.
"""

from typing import List, Optional
from pydantic import BaseModel, Field, AliasChoices


class TensorStats(BaseModel):
    mean: float = Field(..., description="Mean of feature components")
    std: float = Field(..., description="Standard deviation of feature components")
    min_val: float = Field(..., validation_alias=AliasChoices("min_val", "min"), description="Minimum component value")
    max_val: float = Field(..., validation_alias=AliasChoices("max_val", "max"), description="Maximum component value")


class ViTFeatureResponse(BaseModel):
    model: str = Field(default="vit_b_16", description="Vision model architecture")
    native_feature_dim: int = Field(default=768, description="True feature vector width")
    extracted_shape: List[int] = Field(..., description="Extracted PyTorch tensor shape [B, D]")
    l2_norm: float = Field(..., description="L2 norm of extracted feature vector")
    projection_applied: bool = Field(default=False, description="Whether 768->512 projection was applied")
    intermediate_dim: Optional[int] = Field(default=None, description="512 if projected, else None")
    feature_summary: TensorStats = Field(..., description="Summary statistics of feature tensor")
