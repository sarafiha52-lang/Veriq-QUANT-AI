"""
Project Q-Veritas: Principal Component Analysis (PCA) Compression Engine
Provides mathematically rigorous, deterministic dimensionality reduction to d=4 or d=8.
Guarantees anti-leakage invariants: models are pre-fitted on reference manifolds, NEVER on single inference samples.
"""

from pathlib import Path
from typing import Tuple, Dict, Any, Union, Optional
import json
import numpy as np
import torch
import joblib
from sklearn.decomposition import PCA

from backend.core.config import settings
from backend.core.exceptions import CompressionError
from backend.core.logging import get_logger

logger = get_logger("pca_reducer")


class PCAReducer:
    """
    Manages loading, fitting, and inference execution of pre-fitted PCA models.
    Supports target dimensions d=4 and d=8.
    """


    SUPPORTED_CORPUS_TYPES = (
        "synthetic_calibration",
        "empirical_natural_media",
    )

    _cached_models: Dict[Tuple[str, int, int], PCA] = {}

    def __init__(self, model_dir: Optional[Path] = None):
        self.model_dir = model_dir or settings.PCA_MODEL_DIR
        self.model_dir.mkdir(parents=True, exist_ok=True)

    def get_artifact_path(
        self,
        target_dim: int,
        input_dim: int = 768,
        corpus_type: str = "synthetic_calibration",
    ) -> Path:
        if target_dim not in (4, 8):
            raise CompressionError(f"Invalid target dimension d={target_dim}.")
        if corpus_type not in self.SUPPORTED_CORPUS_TYPES:
            raise CompressionError(f"Unsupported PCA corpus type: {corpus_type}")
        if corpus_type == "empirical_natural_media":
            if input_dim != 768:
                raise CompressionError(
                    "Natural-media PCA artifacts currently support ViT-B/16 input_dim=768 only."
                )
            filename = f"pca_natural_vit_d{target_dim}.joblib"
        else:
            filename = (
                f"pca_vit_p512_d{target_dim}.joblib"
                if input_dim == 512
                else f"pca_vit_d{target_dim}.joblib"
            )
        return self.model_dir / filename

    def load_metadata(
        self,
        target_dim: int,
        input_dim: int = 768,
        corpus_type: str = "synthetic_calibration",
    ) -> Dict[str, Any]:
        artifact_path = self.get_artifact_path(target_dim, input_dim, corpus_type)
        meta_path = artifact_path.with_suffix(".meta.json")

        if not meta_path.exists():
            if corpus_type == "empirical_natural_media":
                raise CompressionError(
                    f"Natural-media PCA metadata missing: {meta_path}. "
                    "No synthetic fallback is permitted."
                )
            return {
                "corpus_type": "synthetic_calibration",
                "is_synthetic": True,
                "dataset_provenance": None,
                "scientific_disclaimer": (
                    "Calibrated on synthetic reference patterns; "
                    "does not establish empirical natural media bounds."
                ),
            }

        try:
            with meta_path.open("r", encoding="utf-8") as f:
                metadata = json.load(f)
        except Exception as e:
            if corpus_type == "empirical_natural_media":
                raise CompressionError(
                    f"Cannot read natural-media PCA metadata: {e}"
                ) from e
            logger.warning(f"Could not parse artifact metadata at {meta_path}: {e}")
            return {
                "corpus_type": "synthetic_calibration",
                "is_synthetic": True,
                "dataset_provenance": None,
                "scientific_disclaimer": (
                    "Calibrated on synthetic reference patterns; "
                    "does not establish empirical natural media bounds."
                ),
            }

        if metadata.get("corpus_type") != corpus_type:
            raise CompressionError(
                f"PCA provenance mismatch: requested {corpus_type}, "
                f"artifact metadata declares {metadata.get('corpus_type')!r}."
            )
        return metadata

    def load_model(
        self,
        target_dim: int,
        input_dim: int = 768,
        corpus_type: str = "synthetic_calibration",
    ) -> PCA:
        # Validate provenance before returning even a cached model.
        self.load_metadata(target_dim, input_dim, corpus_type)
        cache_key = (corpus_type, target_dim, input_dim)
        if cache_key in self._cached_models:
            return self._cached_models[cache_key]

        artifact_path = self.get_artifact_path(target_dim, input_dim, corpus_type)
        if not artifact_path.exists():
            raise CompressionError(
                f"Fitted PCA artifact not found at '{artifact_path}'. "
                "Run the appropriate approved PCA fitting workflow first."
            )

        try:
            model: PCA = joblib.load(artifact_path)
            if model.n_components_ != target_dim:
                raise CompressionError(
                    f"Corrupted PCA artifact: expected {target_dim} components, "
                    f"found {model.n_components_}"
                )
            if model.n_features_in_ != input_dim:
                raise CompressionError(
                    f"PCA input dimension mismatch: expected {input_dim}, "
                    f"artifact has {model.n_features_in_}"
                )
            self._cached_models[cache_key] = model
            logger.info(
                f"Loaded PCA model (corpus={corpus_type}, d={target_dim}, "
                f"in={input_dim}) from {artifact_path.name}"
            )
            return model
        except Exception as e:
            if isinstance(e, CompressionError):
                raise
            raise CompressionError(f"Failed to deserialize PCA model: {e}") from e

    def get_component_scales(
        self,
        target_dim: int,
        input_dim: int = 768,
        corpus_type: str = "synthetic_calibration",
    ) -> np.ndarray:
        model = self.load_model(target_dim, input_dim, corpus_type)
        return np.sqrt(model.explained_variance_).astype(np.float32)

    def compress(
        self,
        features: Union[torch.Tensor, np.ndarray],
        target_dim: int = 4,
        corpus_type: str = "synthetic_calibration",
    ) -> Tuple[torch.Tensor, Dict[str, Any]]:
        if target_dim not in (4, 8):
            raise CompressionError(
                f"Target dimension must be exactly 4 or 8; received d={target_dim}"
            )

        if isinstance(features, torch.Tensor):
            X = features.detach().cpu().numpy()
        elif isinstance(features, np.ndarray):
            X = features
        else:
            raise CompressionError(f"Unsupported feature type: {type(features)}")

        if X.ndim == 1:
            X = np.expand_dims(X, axis=0)
        if X.ndim != 2:
            raise CompressionError("Features must be a 1D or 2D matrix.")

        batch_size, in_dim = X.shape
        model = self.load_model(target_dim, in_dim, corpus_type)

        if in_dim != model.n_features_in_:
            raise CompressionError(
                f"Dimension mismatch: PCA model was fitted on "
                f"{model.n_features_in_} features, received {in_dim}."
            )

        z = model.transform(X)
        if z.shape != (batch_size, target_dim):
            raise CompressionError(
                f"Shape invariant violation: expected ({batch_size}, {target_dim}), "
                f"got {z.shape}"
            )

        residual = np.linalg.norm(X - model.inverse_transform(z), axis=-1).mean()
        explained_var = [
            round(float(v), 5) for v in model.explained_variance_ratio_
        ]
        cumulative_var = round(float(np.sum(model.explained_variance_ratio_)), 5)
        compressed_tensor = torch.from_numpy(z).float()

        artifact_meta = self.load_metadata(target_dim, in_dim, corpus_type)
        metadata = {
            "method": "PCA",
            "target_dim": target_dim,
            "compressed_shape": list(compressed_tensor.shape),
            "latent_vector": [round(float(v), 5) for v in z[0].tolist()],
            "variance_explained_ratio": explained_var,
            "cumulative_variance": cumulative_var,
            "reconstruction_error": round(float(residual), 5),
            "corpus_type": artifact_meta["corpus_type"],
            "is_synthetic": artifact_meta.get(
                "is_synthetic", corpus_type == "synthetic_calibration"
            ),
            "dataset_provenance": artifact_meta.get("dataset_provenance"),
            "provenance_disclaimer": artifact_meta.get(
                "scientific_disclaimer",
                artifact_meta.get("provenance_disclaimer"),
            ),
        }

        logger.info(
            f"PCA compressed {list(X.shape)} -> {list(compressed_tensor.shape)} "
            f"(corpus={corpus_type}, cumulative variance={cumulative_var * 100:.1f}%)"
        )
        return compressed_tensor, metadata

    def fit_and_save(
        self,
        reference_features: np.ndarray,
        target_dim: int,
        overwrite: bool = True,
    ) -> Path:
        """
        Fits PCA on an approved reference dataset and serializes the resulting model artifact.
        """
        if reference_features.ndim != 2:
            raise CompressionError("Reference features must be a 2D matrix of shape [N, D]")

        n_samples, n_features = reference_features.shape

        if n_samples < target_dim:
            raise CompressionError(
                f"Insufficient sample count: N={n_samples} is less than target dimension d={target_dim}. "
                "PCA cannot fit variance on fewer samples than components."
            )

        logger.info(f"Fitting PCA (d={target_dim}) on {n_samples} reference feature vectors...")
        pca = PCA(n_components=target_dim, random_state=settings.QUANTUM_SEED)
        pca.fit(reference_features)

        artifact_path = self.get_artifact_path(target_dim, input_dim=n_features)
        if artifact_path.exists() and not overwrite:
            logger.info(f"Artifact {artifact_path.name} already exists. Skipping write.")
            return artifact_path

        joblib.dump(pca, artifact_path)
        self._cached_models[("synthetic_calibration", target_dim, n_features)] = pca
        logger.info(f"Serialized fitted PCA artifact to: {artifact_path}")
        return artifact_path
