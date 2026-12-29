"""
Project Q-Veritas: Vision Transformer Classical Feature Extractor
Extracts verified high-dimensional embeddings using torchvision's pretrained ViT-B/16.
Enforces evaluation mode and gradient isolation.
"""

from pathlib import Path
from typing import Tuple, Dict, Any, Optional
import torch
import torch.nn as nn
from torchvision.models import vit_b_16, ViT_B_16_Weights

from backend.core.config import settings
from backend.core.hardware import detect_hardware
from backend.core.logging import get_logger
from .projection import DimensionProjector

logger = get_logger("vit_extractor")


def _load_pretrained_vit_memory_efficient():
    """Load official ViT-B/16 weights without a duplicate full-size RAM copy."""
    weights = ViT_B_16_Weights.DEFAULT
    filename = weights.url.rsplit("/", 1)[-1]
    checkpoint_dir = Path(torch.hub.get_dir()) / "checkpoints"
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_path = checkpoint_dir / filename

    if not checkpoint_path.exists():
        hash_prefix = filename.rsplit("-", 1)[-1].split(".", 1)[0]
        logger.info("Downloading official ViT-B/16 pretrained checkpoint to the Torch cache.")
        torch.hub.download_url_to_file(weights.url, str(checkpoint_path), hash_prefix=hash_prefix, progress=True)

    try:
        state_dict = torch.load(checkpoint_path, map_location="cpu", mmap=True, weights_only=True)
    except TypeError as exc:
        raise RuntimeError("Memory-efficient ViT loading requires PyTorch mmap and weights_only support.") from exc

    # Meta construction avoids allocating random parameters before checkpoint assignment.
    with torch.device("meta"):
        model = vit_b_16(weights=None)

    model.load_state_dict(state_dict, strict=True, assign=True)
    del state_dict
    return model


class ViTFeatureExtractor:
    """
    Manages the lifecycle and inference execution of the Vision Transformer (ViT-B/16).
    Taps the 768-dimensional [CLS] representation directly from the encoder LayerNorm.
    """

    _instance: Optional["ViTFeatureExtractor"] = None

    def __init__(self, device: Optional[str] = None):
        hw = detect_hardware(force_cpu=settings.FORCE_CPU)
        self.device = torch.device(device or hw.device)
        self.native_dim = 768

        logger.info(f"Initializing ViT-B/16 on device: {self.device}")

        # Load official ImageNet-1K V1 weights without duplicating the full checkpoint in RAM.
        self.model = _load_pretrained_vit_memory_efficient()

        # Replace the linear classification head with Identity to extract raw [CLS] embeddings
        self.model.heads = nn.Identity()

        # Enforce evaluation mode (disables dropout and training stochasticity)
        self.model.eval()
        self.model.to(self.device)

        # Initialize optional deterministic 768->512 projector
        self.projector_512 = DimensionProjector(in_features=768, out_features=512).to(self.device)
        self.projector_512.eval()

        logger.info("ViT-B/16 feature extractor successfully initialized in eval() mode.")

    @classmethod
    def get_instance(cls) -> "ViTFeatureExtractor":
        """Singleton pattern ensuring model weights are loaded into memory exactly once."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def extract_features(
        self,
        image_batch: torch.Tensor,
        apply_512_projection: bool = False,
    ) -> Tuple[torch.Tensor, Dict[str, Any]]:
        """
        Extracts feature vectors for a batch of preprocessed image/frame tensors.

        Args:
            image_batch: Tensor of shape [batch_size, 3, 224, 224]
            apply_512_projection: If True, executes documented linear projection to 512 dimensions.

        Returns:
            (feature_tensor, metadata_summary_dict)
            Feature tensor shape is [batch_size, 768] (or [batch_size, 512] if projected).
        """
        if image_batch.ndim != 4 or image_batch.shape[1:] != (3, 224, 224):
            raise ValueError(
                f"Expected tensor shape [batch_size, 3, 224, 224], received {list(image_batch.shape)}"
            )

        batch_size = image_batch.shape[0]
        inputs = image_batch.to(self.device)

        # Strict inference without gradient tracking to avoid memory bloat
        with torch.no_grad():
            raw_features = self.model(inputs)  # Shape: [batch_size, 768]
            
            # Verify actual feature dimension
            actual_native_dim = raw_features.shape[-1]
            if actual_native_dim != self.native_dim:
                raise RuntimeError(
                    f"ViT feature extraction produced unexpected dimension {actual_native_dim}; expected {self.native_dim}"
                )

            if apply_512_projection:
                output_features = self.projector_512(raw_features)
                active_dim = 512
                proj_applied = True
            else:
                output_features = raw_features
                active_dim = self.native_dim
                proj_applied = False

        # Compute summary tensor metrics
        features_cpu = output_features.detach().cpu()
        l2_norm = float(torch.linalg.norm(features_cpu, dim=-1).mean().item())
        mean_val = float(features_cpu.mean().item())
        std_val = float(features_cpu.std().item())
        min_val = float(features_cpu.min().item())
        max_val = float(features_cpu.max().item())

        summary = {
            "model": "vit_b_16",
            "native_feature_dim": self.native_dim,
            "extracted_shape": list(features_cpu.shape),
            "l2_norm": round(l2_norm, 4),
            "projection_applied": proj_applied,
            "intermediate_dim": 512 if proj_applied else None,
            "feature_summary": {
                "mean": round(mean_val, 5),
                "std": round(std_val, 5),
                "min": round(min_val, 5),
                "max": round(max_val, 5),
                "min_val": round(min_val, 5),
                "max_val": round(max_val, 5),
            },
        }

        logger.info(
            f"Extracted ViT features: batch_size={batch_size}, shape={list(features_cpu.shape)}, L2 norm={l2_norm:.2f}"
        )
        return features_cpu, summary
