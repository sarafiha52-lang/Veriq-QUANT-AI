"""
Project Q-Veritas: Automated Prototype Verification Script (test_pipeline.py)
Validates the complete classical-to-quantum pipeline in accordance with client criteria:
1. Input image/video loading & decoding
2. ViT-B/16 feature extraction and tensor shape logging ([batch_size, 768])
3. PCA compression to d=4 and d=8 ([batch_size, 4] and [batch_size, 8])
4. PennyLane Variational Quantum Circuit execution
5. Pauli-Z expectation value measurements extraction
6. Terminal evidence logging and non-zero exit on failure.
"""

import sys
import argparse
from pathlib import Path
import torch
import numpy as np
from PIL import Image

# Ensure project root is on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from backend.core.config import settings
from backend.core.logging import setup_logging, get_logger
from backend.services.media.image_loader import load_and_preprocess_image
from backend.services.media.video_decoder import load_and_preprocess_video
from backend.services.vision.vit_extractor import ViTFeatureExtractor
from backend.services.compression.pca_reducer import PCAReducer
from backend.services.quantum.pennylane_engine import QuantumEngine
from backend.services.reporting.report_generator import compute_scientific_evaluation

setup_logging("INFO")
logger = get_logger("test_pipeline")


def create_mock_evaluation_image(path: Path) -> Path:
    """Creates a deterministic RGB image if no test sample is passed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    # Generate high-frequency synthetic visual pattern
    arr = (rng.uniform(0, 255, size=(512, 512, 3))).astype(np.uint8)
    img = Image.fromarray(arr)
    img.save(path)
    return path


def run_pipeline_test(target_path: Path, target_dim: int = 4, apply_512: bool = False) -> bool:
    print("\n" + "=" * 70)
    print("PROJECT Q-VERITAS: VERIFIABLE HYBRID PIPELINE TEST")
    print("=" * 70)
    print(f"Input file: {target_path}")
    print(f"Target quantum register dimension: d={target_dim}")
    print(f"Apply explicit 768->512 linear projection: {apply_512}")

    try:
        # Step 1: Ingestion
        is_video = target_path.suffix.lower() == ".mp4"
        if is_video:
            tensor_batch, media_meta = load_and_preprocess_video(target_path)
            print(f"Video decoded successfully: {media_meta['sampled_frames_count']} frames extracted")
        else:
            tensor_batch, media_meta = load_and_preprocess_image(target_path)
            print(f"Image decoded successfully: {media_meta['dimensions']}")

        print(f"Ingested tensor shape: {list(tensor_batch.shape)} (dtype: {tensor_batch.dtype})")

        # Step 2: ViT-B/16 Feature Extraction
        extractor = ViTFeatureExtractor.get_instance()
        features, vit_summary = extractor.extract_features(tensor_batch, apply_512_projection=apply_512)
        print(f"ViT native feature dimension: {vit_summary['native_feature_dim']}")
        print(f"ViT extracted tensor shape: {vit_summary['extracted_shape']} (dtype: {features.dtype})")
        print(f"L2 feature norm: {vit_summary['l2_norm']}")

        eval_features = features.mean(dim=0, keepdim=True) if is_video else features[:1]

        # Step 3: Dimensionality Compression (PCA)
        pca_reducer = PCAReducer()
        # Verify artifact exists; if not, calibrate on reference data
        if not pca_reducer.get_artifact_path(target_dim).exists():
            print(f"Notice: PCA d={target_dim} artifact not found. Calibrating on reference manifold...")
            from scripts.fit_pca import main as calibrate_pca
            calibrate_pca()

        compressed, comp_meta = pca_reducer.compress(eval_features, target_dim=target_dim)
        print(f"Compressed features (d={target_dim}): {list(compressed.shape)}")
        print(f"Compressed latent coordinates: {comp_meta['latent_vector']}")
        print(f"Cumulative explained variance: {comp_meta.get('cumulative_variance', 0.0) * 100:.2f}%")

        # Assert shape requirement exactly [batch_size, target_dim]
        assert list(compressed.shape) == [1, target_dim], (
            f"Shape invariant failed! Expected [1, {target_dim}], got {list(compressed.shape)}"
        )

        # Step 4: Quantum Computing Engine (PennyLane VQC)
        q_engine = QuantumEngine()
        expvals, q_meta = q_engine.execute_circuit(compressed, target_dim=target_dim)
        print(f"Quantum simulator backend: {q_meta['simulator_backend']}")
        print(f"Qubit wires: {q_meta['qubit_count']}")
        print(f"Pauli-Z expectation values <Zi>: {expvals}")
        print(f"Quantum execution duration: {q_meta['execution_time_ms']} ms")

        # Step 5: Scientific Evaluation
        eval_meta = compute_scientific_evaluation(
            latent_vector=comp_meta["latent_vector"],
            reconstruction_error=comp_meta.get("reconstruction_error", 0.0),
            quantum_expvals=expvals,
            target_dim=target_dim,
        )
        print(f"Scientific status label: {eval_meta['classification_label']}")
        print(f"Mahalanobis reference distance: {eval_meta['reference_distance_mahalanobis']}")
        print(f"Normalized anomaly score: {eval_meta['anomaly_score_normalized']}")

        print("-" * 70)
        print("Status: PIPELINE TEST PASSED")
        print("=" * 70 + "\n")
        return True

    except Exception as e:
        print(f"\nStatus: PIPELINE TEST FAILED - {str(e)}")
        import traceback
        traceback.print_exc()
        print("=" * 70 + "\n")
        return False


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Q-Veritas Hybrid Pipeline Test")
    parser.add_argument("--input", type=str, default=None, help="Path to input image or video")
    parser.add_argument("--dim", type=int, default=4, choices=[4, 8], help="Target dimension d=4 or d=8")
    parser.add_argument("--project512", action="store_true", help="Apply explicit 768->512 linear projection")
    args = parser.parse_args()

    test_input = Path(args.input) if args.input else settings.PROJECT_ROOT / "data" / "samples" / "sample.jpg"
    if not test_input.exists():
        test_input = create_mock_evaluation_image(test_input)

    success = run_pipeline_test(test_input, target_dim=args.dim, apply_512=args.project512)
    sys.exit(0 if success else 1)
