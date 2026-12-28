"""Tests for the ViT-B/16 deployment weight preloader (no network access)."""
import hashlib

from scripts.preload_vit_weights import checkpoint_metadata, file_matches_hash_prefix


def test_checkpoint_metadata_extracts_official_hash_prefix():
    filename, prefix = checkpoint_metadata(
        "https://download.pytorch.org/models/vit_b_16-c867db91.pth"
    )
    assert filename == "vit_b_16-c867db91.pth"
    assert prefix == "c867db91"


def test_checkpoint_metadata_rejects_unverifiable_filename():
    import pytest

    with pytest.raises(ValueError):
        checkpoint_metadata("https://example.com/vit_b_16.pth")


def test_file_matches_hash_prefix(tmp_path):
    checkpoint = tmp_path / "weights.pth"
    payload = b"verified test checkpoint"
    checkpoint.write_bytes(payload)
    digest = hashlib.sha256(payload).hexdigest()

    assert file_matches_hash_prefix(checkpoint, digest[:8]) is True
    assert file_matches_hash_prefix(checkpoint, "00000000") is False
