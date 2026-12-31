"""
Project Q-Veritas: PCA Reference Provenance & Metadata Unit Tests
Verifies that all PCA models have documented provenance, metadata JSON records,
and exact component scale standard deviations for quantum encoder calibration.
"""

from pathlib import Path
import json
import pytest
import numpy as np

from backend.core.config import settings
from backend.services.compression.pca_reducer import PCAReducer
from backend.core.exceptions import CompressionError


def test_pca_metadata_files_exist():
    """Each joblib PCA artifact must have an accompanying .meta.json file."""
    pca_dir = settings.PCA_MODEL_DIR
    for name in ("pca_vit_d4", "pca_vit_d8", "pca_vit_p512_d4", "pca_vit_p512_d8"):
        joblib_path = pca_dir / f"{name}.joblib"
        meta_path = pca_dir / f"{name}.meta.json"

        assert joblib_path.exists(), f"Missing artifact: {joblib_path}"
        assert meta_path.exists(), f"Missing companion metadata: {meta_path}"

        with open(meta_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert data["corpus_type"] == "synthetic_calibration"
        assert data["is_synthetic"] is True
        assert data["sample_count"] == 128
        assert data["random_seed"] == 42
        assert "sha256" in data
        assert len(data["sha256"]) == 64
        assert "scientific_disclaimer" in data


def test_pca_component_scales_retrieval():
    """PCAReducer must retrieve valid positive standard deviations for quantum calibration."""
    reducer = PCAReducer()
    scales_d4 = reducer.get_component_scales(target_dim=4, input_dim=768)
    assert len(scales_d4) == 4
    assert np.all(scales_d4 > 0), "All component scales must be positive standard deviations"

    scales_d8 = reducer.get_component_scales(target_dim=8, input_dim=768)
    assert len(scales_d8) == 8
    assert np.all(scales_d8 > 0)


def test_compression_includes_provenance_metadata():
    """Compression output metadata must explicitly label the reference corpus provenance."""
    reducer = PCAReducer()
    dummy_features = np.random.randn(1, 768).astype(np.float32)

    _, meta = reducer.compress(dummy_features, target_dim=4)
    assert meta["corpus_type"] == "synthetic_calibration"
    assert "scientific_disclaimer" in meta or "provenance_disclaimer" in meta


def test_pca_artifact_selection_is_explicit_by_corpus(tmp_path):
    reducer = PCAReducer(model_dir=tmp_path)

    synthetic = reducer.get_artifact_path(
        target_dim=4, input_dim=768, corpus_type="synthetic_calibration"
    )
    empirical = reducer.get_artifact_path(
        target_dim=4, input_dim=768, corpus_type="empirical_natural_media"
    )

    assert synthetic.name == "pca_vit_d4.joblib"
    assert empirical.name == "pca_natural_vit_d4.joblib"
    assert synthetic != empirical


def test_empirical_pca_never_falls_back_to_synthetic_metadata(tmp_path):
    reducer = PCAReducer(model_dir=tmp_path)

    with pytest.raises(CompressionError, match="Natural-media PCA metadata missing"):
        reducer.load_metadata(
            target_dim=4, input_dim=768, corpus_type="empirical_natural_media"
        )


def test_pca_provenance_mismatch_is_rejected(tmp_path):
    reducer = PCAReducer(model_dir=tmp_path)
    metadata_path = reducer.get_artifact_path(
        target_dim=4, input_dim=768, corpus_type="empirical_natural_media"
    ).with_suffix(".meta.json")
    metadata_path.write_text(
        json.dumps({"corpus_type": "synthetic_calibration", "is_synthetic": True}),
        encoding="utf-8",
    )

    with pytest.raises(CompressionError, match="PCA provenance mismatch"):
        reducer.load_metadata(
            target_dim=4, input_dim=768, corpus_type="empirical_natural_media"
        )
