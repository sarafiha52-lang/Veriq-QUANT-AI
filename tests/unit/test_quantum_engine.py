"""
Project Q-Veritas: Quantum Engine Unit Tests
Verifies PennyLane angle embedding, VQC execution, and Pauli-Z expectation values range [-1, 1].
"""

import pytest
import numpy as np
import torch
from backend.services.quantum.pennylane_engine import QuantumEngine
from quantum.encoders.angle_encoder import map_features_to_angles
from backend.core.exceptions import QuantumCircuitError


def test_angle_embedding_mapping():
    coords = [0.0, 1.0, -1.0, 10.0]
    angles = map_features_to_angles(coords, method="arctan")
    assert len(angles) == 4
    for theta in angles:
        assert -np.pi <= theta <= np.pi


def test_quantum_circuit_execution_4_qubits():
    engine = QuantumEngine(device_type="default.qubit", num_layers=2, seed=42)
    latent_coords = torch.tensor([[0.5, -0.8, 1.2, -0.1]])

    expvals, meta = engine.execute_circuit(latent_coords, target_dim=4)

    assert len(expvals) == 4
    assert meta["qubit_count"] == 4
    assert meta["measurement_observables"] == ["Z0", "Z1", "Z2", "Z3"]
    # Invariant: Every Pauli-Z expectation value must be bounded within [-1.0, 1.0]
    for val in expvals:
        assert -1.0 <= val <= 1.0


def test_quantum_circuit_execution_8_qubits():
    engine = QuantumEngine(device_type="default.qubit", num_layers=2, seed=42)
    latent_coords = np.array([0.1, -0.2, 0.3, -0.4, 0.5, -0.6, 0.7, -0.8])

    expvals, meta = engine.execute_circuit(latent_coords, target_dim=8)

    assert len(expvals) == 8
    assert meta["qubit_count"] == 8
    for val in expvals:
        assert -1.0 <= val <= 1.0


def test_quantum_invalid_dimension_rejection():
    engine = QuantumEngine()
    coords = torch.randn(1, 5)  # 5 is not 4 or 8
    with pytest.raises(QuantumCircuitError) as exc_info:
        engine.execute_circuit(coords, target_dim=5)
    assert "wire count 4 or 8" in str(exc_info.value)
