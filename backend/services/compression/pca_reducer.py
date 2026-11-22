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

    _cached_models: Dict[Tuple[int, int], PCA] = {}

    def __init__(self, model_dir: Optional[Path] = None):
        self.model_dir = model_dir or settings.PCA_MODEL_DIR
        self.model_dir.mkdir(parents=True, exist_ok=True)

    def get_artifact_path(self, target_dim: int, input_dim: int = 768) -> Path:
        """Returns the serialized joblib artifact path for the specified target and input dimension."""
        if target_dim not in (4, 8):
            raise CompressionError(
                f"Invalid target dimension d={target_dim}. Only d=4 and d=8 are supported."
            )
        prefix = f"pca_vit_p512_d{target_dim}.joblib" if input_dim == 512 else f"pca_vit_d{target_dim}.joblib"
        return self.model_dir / prefix

    def load_model(self, target_dim: int, input_dim: int = 768) -> PCA:
        """Loads and caches the pre-fitted PCA model from disk."""
        cache_key = (target_dim, input_dim)
        if cache_key in self._cached_models:
            return self._cached_models[cache_key]

        artifact_path = self.get_artifact_path(target_dim, input_dim=input_dim)
        if not artifact_path.exists():
            raise CompressionError(
                f"Fitted PCA artifact not found at '{artifact_path}'. "
                "Ensure Phase 4 reference fitting has been executed via scripts/fit_pca.py."
            )

        try:
            model: PCA = joblib.load(artifact_path)
            if model.n_components_ != target_dim:
                raise CompressionError(
                    f"Corrupted PCA artifact: expected {target_dim} components, found {model.n_components_}"
                )
            self._cached_models[cache_key] = model
            logger.info(f"Loaded verified PCA model (d={target_dim}, in={input_dim}) from {artifact_path.name}")
            return model
        except Exception as e:
            if isinstance(e, CompressionError):
                raise
            raise CompressionError(f"Failed to deserialize PCA model: {str(e)}")

    def load_metadata(self, target_dim: int, input_dim: int = 768) -> Dict[str, Any]:
        """Loads accompanying JSON metadata specifying dataset provenance, sample count, and variance."""
        artifact_path = self.get_artifact_path(target_dim, input_dim=input_dim)
        meta_path = artifact_path.with_suffix(".meta.json")
        if meta_path.exists():
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Could not parse artifact metadata at {meta_path}: {e}")
        return {
            "corpus_type": "synthetic_calibration",
            "is_synthetic": True,
            "provenance_disclaimer": "Calibrated on synthetic reference patterns; does not establish empirical natural media bounds.",
        }

    def get_component_scales(self, target_dim: int, input_dim: int = 768) -> np.ndarray:
        """
        Returns component standard deviations sigma_i = sqrt(lambda_i) from reference PCA variance.
        Used for standardized quantum coordinate mapping to eliminate arctan edge saturation.
        """
        model = self.load_model(target_dim=target_dim, input_dim=input_dim)
        return np.sqrt(model.explained_variance_).astype(np.float32)

    def compress(
        self,
        features: Union[torch.Tensor, np.ndarray],
        target_dim: int = 4,
    ) -> Tuple[torch.Tensor, Dict[str, Any]]:
        """
        Compresses input feature representations into exact [batch_size, target_dim] latent coordinates.

        Args:
            features: Feature tensor/array of shape [batch_size, feature_dim]
            target_dim: Exact target dimension (4 or 8)

        Returns:
            (compressed_tensor, compression_metadata)
            Shape of compressed_tensor is strictly [batch_size, target_dim].
        """
        if target_dim not in (4, 8):
            raise CompressionError(f"Target dimension must be exactly 4 or 8; received d={target_dim}")

        # Convert torch.Tensor to numpy for scikit-learn transform
        if isinstance(features, torch.Tensor):
            X = features.detach().cpu().numpy()
        elif isinstance(features, np.ndarray):
            X = features
        else:
            raise CompressionError(f"Unsupported feature type: {type(features)}")

        if X.ndim == 1:
            X = np.expand_dims(X, axis=0)

        batch_size, in_dim = X.shape
        model = self.load_model(target_dim=target_dim, input_dim=in_dim)

        if in_dim != model.n_features_in_:
            raise CompressionError(
                f"Dimension mismatch: PCA model was fitted on {model.n_features_in_} features, "
                f"but received input with {in_dim} features."
            )

        # Execute deterministic linear projection: z = (X - mu) @ W
        z = model.transform(X)

        # STRICT INVARIANT ASSERTION
        if z.shape != (batch_size, target_dim):
            raise CompressionError(
                f"Shape invariant violation: expected ({batch_size}, {target_dim}), got {z.shape}"
            )

        # Compute reconstruction residual for microstructural anomaly quantification
        X_reconstructed = model.inverse_transform(z)
        residual = np.linalg.norm(X - X_reconstructed, axis=-1).mean()

        explained_var = [round(float(v), 5) for v in model.explained_variance_ratio_]
        cumulative_var = round(float(np.sum(model.explained_variance_ratio_)), 5)

        compressed_tensor = torch.from_numpy(z).float()

        artifact_meta = self.load_metadata(target_dim=target_dim, input_dim=in_dim)

        metadata = {
            "method": "PCA",
            "target_dim": target_dim,
            "compressed_shape": list(compressed_tensor.shape),
            "latent_vector": [round(float(val), 5) for val in z[0].tolist()],
            "variance_explained_ratio": explained_var,
            "cumulative_variance": cumulative_var,
            "reconstruction_error": round(float(residual), 5),
            "corpus_type": artifact_meta.get("corpus_type", "synthetic_calibration"),
            "provenance_disclaimer": artifact_meta.get(
                "scientific_disclaimer",
                "Calibrated on synthetic reference patterns; does not establish empirical natural media bounds.",
            ),
        }

        logger.info(
            f"PCA compressed features {list(X.shape)} -> {list(compressed_tensor.shape)} (Cumulative Var: {cumulative_var*100:.1f}%)"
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
        self._cached_models[(target_dim, n_features)] = pca
        logger.info(f"Serialized fitted PCA artifact to: {artifact_path}")
        return artifact_path
