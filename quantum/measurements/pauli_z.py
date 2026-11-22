"""
Project Q-Veritas: Quantum Measurement Extraction
Extracts and validates single-qubit and multi-qubit Pauli expectation values.
"""

from typing import List, Dict, Any
import numpy as np


def format_expectation_measurements(
    expvals: List[float],
    num_wires: int,
) -> Dict[str, Any]:
    """
    Validates and structures Pauli-Z expectation values within [-1.0, 1.0].
    """
    clean_vals: List[float] = []
    observables: List[str] = [f"Z{i}" for i in range(num_wires)]

    for i, val in enumerate(expvals):
        float_val = float(val)
        # Numerical guard: expectation values of Pauli-Z must strictly lie within [-1.0, 1.0]
        clamped_val = max(-1.0, min(1.0, float_val))
        clean_vals.append(round(clamped_val, 5))

    return {
        "observables": observables,
        "expectation_values": clean_vals,
        "mean_polarization": round(float(np.mean(clean_vals)), 5),
        "polarization_variance": round(float(np.var(clean_vals)), 5),
    }
