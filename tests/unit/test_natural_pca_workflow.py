"""Regression tests for the empirical PCA fitting script's artifact safety guard."""

import pytest

from scripts.fit_pca_natural import ensure_output_paths_available


def test_natural_pca_output_guard_accepts_new_versioned_directory(tmp_path):
    output_dir = tmp_path / "run-001"

    ensure_output_paths_available(output_dir)

    assert output_dir.is_dir()
    assert list(output_dir.iterdir()) == []


@pytest.mark.parametrize(
    "existing_name",
    [
        "pca_natural_vit_d4.joblib",
        "pca_natural_vit_d4.meta.json",
        "pca_natural_vit_d8.joblib",
        "pca_natural_vit_d8.meta.json",
    ],
)
def test_natural_pca_output_guard_refuses_to_overwrite_any_existing_artifact(
    tmp_path, existing_name
):
    output_dir = tmp_path / "run-001"
    output_dir.mkdir()
    existing_path = output_dir / existing_name
    existing_path.write_text("preserve-this-artifact", encoding="utf-8")

    with pytest.raises(FileExistsError, match="Refusing to overwrite"):
        ensure_output_paths_available(output_dir)

    assert existing_path.read_text(encoding="utf-8") == "preserve-this-artifact"
