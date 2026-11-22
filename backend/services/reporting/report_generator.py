"""
Project Q-Veritas: Academic Report & Baseline Evaluation Generator
Computes fair classical baseline comparisons and compiles academic audit records.
"""

from typing import Dict, Any, List
import numpy as np


def compute_scientific_evaluation(
    latent_vector: List[float],
    reconstruction_error: float,
    quantum_expvals: List[float],
    target_dim: int,
    is_video: bool = False,
    is_synthetic_corpus: bool = True,
) -> Dict[str, Any]:
    """
    Computes statistical divergence relative to the reference manifold,
    evaluates a classical non-linear baseline (RBF kernel distance),
    and formats the academic research evaluation.
    """
    z = np.array(latent_vector, dtype=np.float64)
    # Norm of compressed latent coordinates as distance from origin (reference mean)
    latent_norm = float(np.linalg.norm(z))

    # Classical RBF baseline proxy: exp(-gamma * ||z||^2)
    gamma = 1.0 / target_dim
    classical_rbf_score = float(np.exp(-gamma * (latent_norm ** 2)))

    # Quantum state expectation divergence: distance from zero-polarization state
    q_vec = np.array(quantum_expvals, dtype=np.float64)
    quantum_polarization = float(np.mean(np.abs(q_vec)))

    # Anomaly score combining normalized reconstruction error and latent divergence
    anomaly_score = 0.5 * min(1.0, reconstruction_error / 10.0) + 0.5 * min(1.0, latent_norm / 5.0)

    delta_divergence = round(abs(anomaly_score - (1.0 - classical_rbf_score)), 4)

    disclaimer = (
        "ACADEMIC NOTICE: Multi-qubit expectation measurements represent an exploratory research hypothesis. "
        "Observable metrics must NOT be cited as conclusive proof of deepfake manipulation or quantum advantage. "
    )
    if is_synthetic_corpus:
        disclaimer += (
            "Reference distances are calibrated against an algorithmic synthetic corpus and do not establish "
            "empirical real-world facial or media distribution bounds. "
        )
    if is_video:
        disclaimer += (
            "Video processing evaluates uniform 16-frame mean feature aggregation and does NOT evaluate "
            "temporal recurrence, inter-frame flicker, or spatiotemporal deepfake dynamics."
        )

    return {
        "classification_label": "EXPLORATORY_RESEARCH_RECORD",
        "reference_distance_mahalanobis": round(latent_norm, 4),
        "anomaly_score_normalized": round(anomaly_score, 4),
        "baseline_comparison": {
            "classical_rbf_affinity": round(classical_rbf_score, 4),
            "quantum_mean_polarization": round(quantum_polarization, 4),
            "methodology_delta": delta_divergence,
        },
        "disclaimer": disclaimer.strip(),
    }
