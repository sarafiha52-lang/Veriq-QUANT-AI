"""
Project Q-Veritas: Image Ingestion & Preprocessing Subsystem
Safely decodes, validates dimensions, and prepares PyTorch tensors matching ViT-B/16 expectations.
"""

from pathlib import Path
from typing import Tuple, Dict, Any
from PIL import Image, ImageOps

from backend.core.config import settings
from backend.core.exceptions import MediaDecodingError, MediaValidationError
from backend.core.logging import get_logger

logger = get_logger("image_loader")

# Mitigate decompression bomb vulnerabilities
Image.MAX_IMAGE_PIXELS = settings.MAX_IMAGE_DIMENSION * settings.MAX_IMAGE_DIMENSION


def load_and_preprocess_image(file_path: Path):
    """
    Safely opens an image file, validates constraints, and constructs a preprocessed PyTorch tensor.

    Returns:
        (tensor [1, 3, 224, 224], metadata_dict)
    """
    if not file_path.exists():
        raise MediaDecodingError(f"Target image does not exist: {file_path}")

    try:
        with Image.open(file_path) as img:
            # Enforce dimensional boundaries
            width, height = img.size
            if width > settings.MAX_IMAGE_DIMENSION or height > settings.MAX_IMAGE_DIMENSION:
                raise MediaValidationError(
                    f"Image dimensions ({width}x{height}) exceed maximum allowed threshold ({settings.MAX_IMAGE_DIMENSION}px)."
                )

            # Auto-orient based on EXIF if present
            try:
                img = ImageOps.exif_transpose(img)
            except Exception:
                pass

            # Convert to RGB color space
            if img.mode != "RGB":
                img = img.convert("RGB")

            orig_dimensions = (width, height)
            orig_mode = img.mode

            # Resize to ViT standard resolution (224x224) using bicubic interpolation
            img_resized = img.resize((224, 224), Image.Resampling.BICUBIC)

            # Convert to PyTorch Tensor [1, 3, 224, 224] with ImageNet normalization
            import torch
            import torchvision.transforms.functional as TF

            tensor = TF.to_tensor(img_resized)  # Shape: [3, 224, 224], values in [0.0, 1.0]

            # Standard ImageNet normalization parameters
            mean = [0.485, 0.456, 0.406]
            std = [0.229, 0.224, 0.225]
            tensor_norm = TF.normalize(tensor, mean=mean, std=std)

            # Add batch dimension: [1, 3, 224, 224]
            batch_tensor = tensor_norm.unsqueeze(0)

            metadata: Dict[str, Any] = {
                "dimensions": orig_dimensions,
                "color_mode": orig_mode,
                "preprocessed_shape": list(batch_tensor.shape),
                "is_video": False,
                "frame_count": 1,
            }

            logger.info(
                f"Successfully ingested image {file_path.name} -> Tensor {list(batch_tensor.shape)}"
            )
            return batch_tensor, metadata

    except Exception as e:
        if isinstance(e, (MediaValidationError, MediaDecodingError)):
            raise
        raise MediaDecodingError(f"Corrupt or unreadable image file: {str(e)}")
