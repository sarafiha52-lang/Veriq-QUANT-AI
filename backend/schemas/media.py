"""
Project Q-Veritas: Media Schemas
Validates metadata, dimensional constraints, and decoding metrics.
"""

from typing import List, Optional, Tuple
from pydantic import BaseModel, Field


class MediaMetadata(BaseModel):
    filename: str = Field(..., description="Sanitized original filename")
    mime_type: str = Field(..., description="Verified MIME type")
    file_size_bytes: int = Field(..., description="File size in bytes")
    media_type: str = Field(..., description="'image' or 'video'")
    dimensions: Tuple[int, int] = Field(..., description="(Width, Height) in pixels")
    frame_count: Optional[int] = Field(default=1, description="Number of sampled frames")
    fps: Optional[float] = Field(default=None, description="Frames per second for video")
    duration_seconds: Optional[float] = Field(default=None, description="Duration in seconds for video")
