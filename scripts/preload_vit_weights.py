"""Pre-cache the official torchvision ViT-B/16 weights before serving requests.

This keeps the first user upload from triggering a large network download inside
the request timeout window. The download is streamed to disk and SHA-256 checked.
"""
from __future__ import annotations

import hashlib
from pathlib import Path


def checkpoint_metadata(weights_url: str) -> tuple[str, str]:
    """Return the checkpoint filename and torchvision's embedded hash prefix."""
    filename = weights_url.rsplit("/", 1)[-1]
    if "-" not in filename or "." not in filename:
        raise ValueError(f"Unexpected torchvision weights URL: {weights_url}")
    hash_prefix = filename.rsplit("-", 1)[-1].split(".", 1)[0]
    if not hash_prefix:
        raise ValueError(f"Missing hash prefix in weights URL: {weights_url}")
    return filename, hash_prefix


def file_matches_hash_prefix(path: Path, hash_prefix: str) -> bool:
    """Check a cached checkpoint without loading model weights into RAM."""
    digest = hashlib.sha256()
    with path.open("rb") as checkpoint:
        for chunk in iter(lambda: checkpoint.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().startswith(hash_prefix)


def ensure_vit_b16_weights_cached() -> Path:
    """Download and verify torchvision's default ViT-B/16 checkpoint if absent."""
    import torch
    from torchvision.models import ViT_B_16_Weights

    weights_url = ViT_B_16_Weights.DEFAULT.url
    filename, hash_prefix = checkpoint_metadata(weights_url)
    checkpoint_dir = Path(torch.hub.get_dir()) / "checkpoints"
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    destination = checkpoint_dir / filename

    if destination.is_file() and file_matches_hash_prefix(destination, hash_prefix):
        print(f"Verified cached ViT-B/16 weights: {destination}")
        return destination

    destination.unlink(missing_ok=True)
    temporary = destination.with_name(destination.name + ".download")
    temporary.unlink(missing_ok=True)
    try:
        print(f"Downloading official ViT-B/16 weights to {destination}")
        torch.hub.download_url_to_file(
            weights_url,
            str(temporary),
            hash_prefix=hash_prefix,
            progress=True,
        )
        temporary.replace(destination)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise

    if not file_matches_hash_prefix(destination, hash_prefix):
        destination.unlink(missing_ok=True)
        raise RuntimeError("Downloaded ViT-B/16 checkpoint failed SHA-256 verification.")

    print(f"Verified downloaded ViT-B/16 weights: {destination}")
    return destination


if __name__ == "__main__":
    ensure_vit_b16_weights_cached()
