"""
Project Q-Veritas: Temporal Video Forensics Subsystem
Performs frame-level visual feature extraction, inter-frame temporal sequence divergence modeling,
and segment-level anomaly localization. Strictly separates frame, temporal, and video predictions.
"""

from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
import time
import uuid
import numpy as np
import cv2
from PIL import Image
import torch
import torchvision.transforms.functional as TF

from backend.core.config import settings
from backend.core.exceptions import MediaDecodingError, MediaValidationError
from backend.core.logging import get_logger
from backend.schemas.video_forensics import (
    FrameAnalysisResult,
    SegmentAnomaly,
    TemporalVideoAnalysisResult,
    VideoPredictionClass,
    LearnedSequencePrediction,
)
from backend.services.vision.vit_extractor import ViTFeatureExtractor
from backend.services.classifiers.image_classifier import ImageForensicsClassifier
from backend.services.video_forensics.temporal_model import TemporalSequenceClassifier

logger = get_logger("temporal_video_analyzer")


class TemporalVideoAnalyzer:
    """
    Analyzes video sequences by coupling high-capacity spatial Transformer features
    with temporal sequence divergence modeling.
    """

    def __init__(
        self,
        classifier: Optional[ImageForensicsClassifier] = None,
        sequence_model: Optional[TemporalSequenceClassifier] = None,
        max_frames: int = settings.MAX_VIDEO_FRAMES_EXTRACT,
        divergence_threshold: float = 0.28,
    ):
        self.vit_extractor = ViTFeatureExtractor.get_instance()
        self.classifier = classifier
        self.sequence_model = sequence_model or TemporalSequenceClassifier()
        self.max_frames = max_frames
        self.divergence_threshold = divergence_threshold

    def analyze_video(
        self,
        video_path: Path,
        sampling_stride: Optional[int] = None,
    ) -> TemporalVideoAnalysisResult:
        """
        Executes complete video forensics workflow:
        1. Container validation & metadata extraction
        2. Uniform reproducible frame sampling
        3. Frame-level ViT feature extraction [K, 768]
        4. Temporal sequence divergence modeling Δ_temp(t)
        5. Segment anomaly clustering
        6. Video-level verdict computation
        """
        if not video_path.exists():
            raise MediaDecodingError(f"Target video does not exist: {video_path}")

        start_time = time.perf_counter()
        analysis_id = f"qv-vid-{uuid.uuid4()}"

        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise MediaDecodingError(f"Failed to open video container: {video_path.name}")

        try:
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = float(cap.get(cv2.CAP_PROP_FPS)) or 30.0
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            duration = round(total_frames / fps, 2) if fps > 0 and total_frames > 0 else 0.0

            if total_frames <= 0:
                raise MediaDecodingError(f"Video file has zero decodable frames: {video_path.name}")

            # Compute uniform sample indices
            k_samples = min(self.max_frames, total_frames)
            if k_samples <= 1:
                frame_indices = [0]
            else:
                step = (total_frames - 1) / (k_samples - 1)
                frame_indices = [int(round(i * step)) for i in range(k_samples)]

            # Extract and preprocess frames
            frame_tensors: List[torch.Tensor] = []
            sampled_meta: List[Tuple[int, float]] = []  # (frame_idx, timestamp_sec)

            mean = [0.485, 0.456, 0.406]
            std = [0.229, 0.224, 0.225]

            for f_idx in frame_indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, f_idx)
                ret, frame = cap.read()
                if not ret or frame is None:
                    continue

                ts = round(f_idx / fps, 3) if fps > 0 else 0.0
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_img = Image.fromarray(frame_rgb).resize((224, 224), Image.Resampling.BICUBIC)

                tensor = TF.to_tensor(pil_img)
                norm_tensor = TF.normalize(tensor, mean=mean, std=std)
                frame_tensors.append(norm_tensor)
                sampled_meta.append((f_idx, ts))

        finally:
            cap.release()

        if not frame_tensors:
            raise MediaDecodingError(f"Could not extract any decodable frames from {video_path.name}")

        # Batch feature extraction through ViT-B/16
        batch = torch.stack(frame_tensors, dim=0)  # [K, 3, 224, 224]
        features_tensor, _ = self.vit_extractor.extract_features(batch)  # [K, 768]
        feat_matrix = features_tensor.cpu().numpy()  # [K, 768]

        # 1. Temporal Sequence Divergence Modeling: Δ_temp(k) = 1 - cos(f_k, f_{k-1})
        divergences: List[float] = [0.0]
        for i in range(1, len(feat_matrix)):
            f_prev = feat_matrix[i - 1]
            f_curr = feat_matrix[i]
            norm_prev = np.linalg.norm(f_prev)
            norm_curr = np.linalg.norm(f_curr)
            if norm_prev > 1e-8 and norm_curr > 1e-8:
                cos_sim = np.dot(f_curr, f_prev) / (norm_curr * norm_prev)
                div = float(np.clip(1.0 - cos_sim, 0.0, 2.0))
            else:
                div = 0.0
            divergences.append(round(div, 4))

        mean_div = float(np.mean(divergences))
        max_div = float(np.max(divergences))
        # Normalized temporal inconsistency index [0.0, 1.0]
        inconsistency_idx = float(np.clip(max_div / 0.5, 0.0, 1.0))

        # 2. Frame-Level Classification / Anomaly Scoring
        frame_results: List[FrameAnalysisResult] = []
        for i in range(len(feat_matrix)):
            f_idx, ts = sampled_meta[i]
            div = divergences[i]

            if self.classifier and self.classifier.model:
                pred = self.classifier.predict(feat_matrix[i])
                p_class = pred.predicted_class
                conf = pred.confidence
                probs = pred.probabilities
                is_anom = (p_class in ("manipulated", "ai_generated")) or (div > self.divergence_threshold)
            else:
                # Default baseline evaluation based on feature norm and temporal divergence
                p_class = "manipulated" if div > self.divergence_threshold else "authentic"
                conf = round(float(np.clip(0.60 + div, 0.5, 0.95)), 4)
                probs = {
                    "authentic": round(1.0 - conf if p_class == "manipulated" else conf, 4),
                    "manipulated": round(conf if p_class == "manipulated" else 1.0 - conf, 4),
                    "ai_generated": 0.0,
                }
                is_anom = div > self.divergence_threshold

            frame_results.append(
                FrameAnalysisResult(
                    frame_index=f_idx,
                    timestamp_seconds=ts,
                    predicted_class=p_class,
                    confidence=conf,
                    probabilities=probs,
                    temporal_divergence=div,
                    is_anomaly=is_anom,
                )
            )

        # 3. Localized Segment Anomaly Clustering
        anomalous_segments: List[SegmentAnomaly] = []
        seg_start_idx: Optional[int] = None

        for i, fr in enumerate(frame_results):
            if fr.is_anomaly:
                if seg_start_idx is None:
                    seg_start_idx = i
            else:
                if seg_start_idx is not None:
                    anomalous_segments.append(
                        self._build_segment(seg_start_idx, i - 1, frame_results, sampled_meta)
                    )
                    seg_start_idx = None

        if seg_start_idx is not None:
            anomalous_segments.append(
                self._build_segment(seg_start_idx, len(frame_results) - 1, frame_results, sampled_meta)
            )

        # 4. Deep Learned Temporal Sequence Model Evaluation
        learned_seq_pred: Optional[LearnedSequencePrediction] = None
        if self.sequence_model is not None:
            try:
                learned_seq_pred = self.sequence_model.predict_sequence(feat_matrix)
            except Exception as e:
                logger.warning(f"Learned temporal sequence prediction failed: {e}")

        # 5. Video-Level Prediction Aggregation (Multi-Evidence Fusion)
        # Combine frame anomaly ratio, handcrafted temporal divergence, and learned deep sequence prediction
        anom_frames_count = sum(1 for fr in frame_results if fr.is_anomaly)
        anom_ratio = anom_frames_count / max(1, len(frame_results))

        video_pred: VideoPredictionClass
        if learned_seq_pred and learned_seq_pred.predicted_class in ("manipulated", "ai_generated") and learned_seq_pred.confidence > 0.60:
            video_pred = learned_seq_pred.predicted_class
            v_conf = learned_seq_pred.confidence
            v_probs = learned_seq_pred.probabilities
        elif anom_ratio >= 0.35 or max_div > 0.40:
            video_pred = "manipulated"
            v_conf = round(float(np.clip(0.65 + anom_ratio * 0.3, 0.65, 0.98)), 4)
            v_probs = {
                "authentic": round(1.0 - v_conf, 4),
                "manipulated": v_conf,
                "ai_generated": 0.0,
            }
        elif anom_ratio <= 0.10 and max_div < self.divergence_threshold:
            video_pred = "authentic"
            v_conf = round(float(np.clip(0.70 + (1.0 - anom_ratio) * 0.25, 0.70, 0.98)), 4)
            v_probs = {
                "authentic": v_conf,
                "manipulated": round(1.0 - v_conf, 4),
                "ai_generated": 0.0,
            }
        else:
            video_pred = "inconclusive"
            v_conf = 0.52
            v_probs = {"authentic": 0.50, "manipulated": 0.48, "ai_generated": 0.02}

        total_exec_ms = round((time.perf_counter() - start_time) * 1000.0, 2)

        return TemporalVideoAnalysisResult(
            analysis_id=analysis_id,
            video_filename=video_path.name,
            duration_seconds=duration,
            fps=fps,
            total_frames_in_video=total_frames,
            sampled_frames_count=len(frame_results),
            sampling_stride=int(round(total_frames / max(1, len(frame_results)))),
            video_level_prediction=video_pred,
            video_level_confidence=v_conf,
            video_level_probabilities=v_probs,
            is_inconclusive=(video_pred == "inconclusive"),
            temporal_model_name="TemporalSequenceDivergenceAnalyzer",
            mean_temporal_divergence=round(mean_div, 4),
            max_temporal_divergence=round(max_div, 4),
            temporal_inconsistency_index=round(inconsistency_idx, 4),
            learned_temporal_prediction=learned_seq_pred,
            frame_timeline=frame_results,
            detected_anomalous_segments=anomalous_segments,
            execution_time_ms=total_exec_ms,
        )

    def _build_segment(
        self,
        start_i: int,
        end_i: int,
        frame_results: List[FrameAnalysisResult],
        sampled_meta: List[Tuple[int, float]],
    ) -> SegmentAnomaly:
        """Constructs a structured segment record from contiguous anomalous frames."""
        f_start, t_start = sampled_meta[start_i]
        f_end, t_end = sampled_meta[end_i]
        seg_frames = frame_results[start_i:end_i + 1]

        confs = [fr.confidence for fr in seg_frames]
        divs = [fr.temporal_divergence for fr in seg_frames]

        mean_conf = round(float(np.mean(confs)), 4)
        peak_div = round(float(np.max(divs)), 4)
        seg_dur = round(max(0.05, t_end - t_start), 3)

        return SegmentAnomaly(
            segment_id=f"seg-{start_i:02d}-{end_i:02d}",
            start_seconds=t_start,
            end_seconds=t_end,
            start_frame=f_start,
            end_frame=f_end,
            duration_seconds=seg_dur,
            mean_confidence=mean_conf,
            peak_temporal_divergence=peak_div,
            anomaly_type="TEMPORAL_INCOHERENCE_CLUSTER" if peak_div > 0.35 else "MANIPULATED_FRAME_SPAN",
            description=f"Span from {t_start}s to {t_end}s exhibits anomalous feature variance (peak divergence {peak_div}).",
        )
