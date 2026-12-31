"""Regression tests for the empirical PCA fitting script's artifact safety guard."""

import hashlib
from types import SimpleNamespace

import pytest

from scripts.fit_pca_natural import (
    ensure_output_paths_available,
    verify_manifest_image_file,
)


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


def test_natural_pca_input_verification_accepts_matching_manifest_hash(tmp_path):
    payload = b"approved image bytes"
    image_path = tmp_path / "sample.jpg"
    image_path.write_bytes(payload)
    item = SimpleNamespace(
        item_id="sample-001",
        relative_path="sample.jpg",
        file_size_bytes=len(payload),
        sha256=hashlib.sha256(payload).hexdigest(),
    )

    verify_manifest_image_file(item, image_path, tmp_path)


@pytest.mark.parametrize("mutation", ["size", "sha256"])
def test_natural_pca_input_verification_rejects_manifest_mismatch(
    tmp_path, mutation
):
    payload = b"approved image bytes"
    image_path = tmp_path / "sample.jpg"
    image_path.write_bytes(payload)
    expected_size = len(payload) + (1 if mutation == "size" else 0)
    expected_hash = (
        hashlib.sha256(b"different bytes").hexdigest()
        if mutation == "sha256"
        else hashlib.sha256(payload).hexdigest()
    )
    item = SimpleNamespace(
        item_id="sample-001",
        relative_path="sample.jpg",
        file_size_bytes=expected_size,
        sha256=expected_hash,
    )

    with pytest.raises(ValueError, match="Manifest file-size mismatch|Manifest SHA-256 mismatch"):
        verify_manifest_image_file(item, image_path, tmp_path)


def test_natural_pca_input_verification_rejects_path_escape(tmp_path):
    outside = tmp_path.parent / "outside.jpg"
    outside.write_bytes(b"outside")
    item = SimpleNamespace(
        item_id="outside-001",
        relative_path="../outside.jpg",
        file_size_bytes=7,
        sha256=hashlib.sha256(b"outside").hexdigest(),
    )

    with pytest.raises(ValueError, match="escapes dataset root"):
        verify_manifest_image_file(item, tmp_path / "../outside.jpg", tmp_path)
