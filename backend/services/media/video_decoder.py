"""
Project Q-Veritas: Video Decoding & Frame Extraction Subsystem
Parses MP4 video streams, applies uniform temporal stride sampling, and prepares frame tensors.
"""

from pathlib import Path
from typing import Tuple, Dict, Any, List
import cv2
from PIL import Image

from backend.core.config import settings
from backend.core.exceptions import MediaDecodingError, MediaValidationError
from backend.core.logging import get_logger

logger = get_logger("video_decoder")


def load_and_preprocess_video(
    file_path: Path,
    max_frames: int = settings.MAX_VIDEO_FRAMES_EXTRACT,
):
    """
    Decodes an MP4 video, extracts up to `max_frames` uniformly spaced keyframes,
    and returns a batched PyTorch tensor of shape [K, 3, 224, 224].

    Returns:
        (batch_tensor [K, 3, 224, 224], metadata_dict)
    """
    if not file_path.exists():
        raise MediaDecodingError(f"Target video does not exist: {file_path}")

    cap = cv2.VideoCapture(str(file_path))
    if not cap.isOpened():
        raise MediaDecodingError(f"OpenCV failed to open video container: {file_path.name}")

    try:
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = float(cap.get(cv2.CAP_PROP_FPS)) or 30.0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        duration = round(total_frames / fps, 2) if fps > 0 and total_frames > 0 else 0.0

        if total_frames <= 0:
            raise MediaDecodingError(f"Video file contains zero decodable frames: {file_path.name}")

        if width > settings.MAX_IMAGE_DIMENSION or height > settings.MAX_IMAGE_DIMENSION:
            raise MediaValidationError(
                f"Video resolution ({width}x{height}) exceeds maximum threshold ({settings.MAX_IMAGE_DIMENSION}px)."
            )

        # Calculate uniform sampling frame indices
        k_frames = min(max_frames, total_frames)
        if k_frames == 1:
            frame_indices = [0]
        else:
            step = (total_frames - 1) / (k_frames - 1)
            frame_indices = [int(round(i * step)) for i in range(k_frames)]

        import torch
        import torchvision.transforms.functional as TF

        mean = [0.485, 0.456, 0.406]
        std = [0.229, 0.224, 0.225]

        frame_tensors: List[torch.Tensor] = []

        for target_idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, target_idx)
            ret, frame = cap.read()
            if not ret or frame is None:
                continue

            # Convert BGR (OpenCV) to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(frame_rgb)

            # Resize to ViT standard resolution (224x224)
            img_resized = pil_img.resize((224, 224), Image.Resampling.BICUBIC)

            tensor = TF.to_tensor(img_resized)
            tensor_norm = TF.normalize(tensor, mean=mean, std=std)
            frame_tensors.append(tensor_norm)

        if not frame_tensors:
            raise MediaDecodingError("Failed to extract any valid frames from the video container.")

        # Stack into [K, 3, 224, 224]
        batch_tensor = torch.stack(frame_tensors, dim=0)

        metadata: Dict[str, Any] = {
            "dimensions": (width, height),
            "fps": round(fps, 2),
            "duration_seconds": duration,
            "total_frames_in_video": total_frames,
            "sampled_frames_count": len(frame_tensors),
            "preprocessed_shape": list(batch_tensor.shape),
            "is_video": True,
            "sampled_frame_indices": frame_indices,
        }

        logger.info(
            f"Successfully decoded video {file_path.name}: {len(frame_tensors)} frames -> Tensor {list(batch_tensor.shape)}"
        )
        return batch_tensor, metadata

    except Exception as e:
        if isinstance(e, (MediaValidationError, MediaDecodingError)):
            raise
        raise MediaDecodingError(f"Error decoding video stream: {str(e)}")
    finally:
        cap.release()
