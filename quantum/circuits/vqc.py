"""
Project Q-Veritas: Variational Quantum Circuit (VQC) Ansatzes
Implements parameterized quantum circuits with multi-qubit entanglement for media authentication.
"""

from typing import List, Tuple, Any
import numpy as np


def build_vqc_qnode(device: Any, num_wires: int, num_layers: int = 2):
    """
    Constructs a PennyLane QNode implementing a strongly entangling variational circuit.

    Args:
        device: PennyLane quantum device (e.g., qml.device('default.qubit', wires=num_wires))
        num_wires: Number of qubits (4 or 8)
        num_layers: Number of entangling variational layers

    Returns:
        Callable QNode executing (angles, weights) -> List[expectation_values]
    """
    import pennylane as qml

    @qml.qnode(device, diff_method="best")
    def circuit(angles: List[float], weights: np.ndarray):
        # 1. Feature Angle Embedding onto single-qubit rotations
        qml.AngleEmbedding(features=angles, wires=range(num_wires), rotation="Y")

        # 2. Parameterized Variational Layers with circular CNOT entanglement
        for l in range(num_layers):
            # Arbitrary single-qubit rotations
            for i in range(num_wires):
                qml.Rot(
                    weights[l, i, 0],
                    weights[l, i, 1],
                    weights[l, i, 2],
                    wires=i,
                )

            # Circular CNOT ladder generating multi-qubit entanglement
            if num_wires > 1:
                for i in range(num_wires):
                    qml.CNOT(wires=[i, (i + 1) % num_wires])

        # 3. Measurement extraction: Pauli-Z expectation values for each qubit
        return [qml.expval(qml.PauliZ(i)) for i in range(num_wires)]

    return circuit


def initialize_vqc_weights(num_layers: int, num_wires: int, seed: int = 42) -> np.ndarray:
    """
    Generates deterministic variational rotation angles in [0, 2*pi).
    Shape: [num_layers, num_wires, 3]
    """
    rng = np.random.default_rng(seed)
    return rng.uniform(0.0, 2.0 * np.pi, size=(num_layers, num_wires, 3))
