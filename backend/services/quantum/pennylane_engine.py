"""
Project Q-Veritas: PennyLane Quantum Simulation Service
Orchestrates device allocation, circuit execution, and Pauli-Z measurement evaluation.
"""

import time
from typing import List, Dict, Any, Union, Optional, Tuple
import numpy as np
import torch

from backend.core.config import settings
from backend.core.exceptions import QuantumCircuitError
from backend.core.logging import get_logger
from quantum.encoders.angle_encoder import map_features_to_angles
from quantum.circuits.vqc import build_vqc_qnode, initialize_vqc_weights
from quantum.measurements.pauli_z import format_expectation_measurements

logger = get_logger("quantum_engine")


class QuantumEngine:
    """
    Manages PennyLane simulation devices and executes Parameterized Quantum Circuits (VQC).
    """

    _devices: Dict[int, Any] = {}
    _qnodes: Dict[int, Any] = {}
    _weights: Dict[int, np.ndarray] = {}

    def __init__(
        self,
        device_type: Optional[str] = None,
        num_layers: int = 2,
        seed: Optional[int] = None,
    ):
        self.device_type = device_type or settings.QUANTUM_DEVICE
        self.num_layers = num_layers
        self.seed = seed or settings.QUANTUM_SEED

    def _get_or_create_circuit(self, num_wires: int):
        """Lazy initialization and caching of PennyLane devices and QNodes."""
        if num_wires not in self._qnodes:
            import pennylane as qml

            logger.info(
                f"Allocating PennyLane device '{self.device_type}' with {num_wires} wires (Layers: {self.num_layers})."
            )
            try:
                dev = qml.device(self.device_type, wires=num_wires)
            except Exception as e:
                logger.warning(
                    f"Failed to allocate requested device '{self.device_type}': {e}. Falling back to 'default.qubit'."
                )
                dev = qml.device("default.qubit", wires=num_wires)

            qnode = build_vqc_qnode(dev, num_wires=num_wires, num_layers=self.num_layers)
            weights = initialize_vqc_weights(
                num_layers=self.num_layers,
                num_wires=num_wires,
                seed=self.seed,
            )

            self._devices[num_wires] = dev
            self._qnodes[num_wires] = qnode
            self._weights[num_wires] = weights

        return self._qnodes[num_wires], self._weights[num_wires]

    def execute_circuit(
        self,
        features: Union[torch.Tensor, np.ndarray, List[float]],
        target_dim: int = 4,
        method: str = "arctan",
        scales: Optional[Union[np.ndarray, List[float]]] = None,
    ) -> Tuple[List[float], Dict[str, Any]]:
        """
        Executes the Variational Quantum Circuit for a single compressed feature sample.

        Args:
            features: Compressed latent coordinates [d] or [1, d]
            target_dim: Exact wire count (4 or 8)
            method: Angle encoding scheme ('arctan' or 'arctan_calibrated')
            scales: Optional component standard deviations for calibrated scaling

        Returns:
            (expectation_values, quantum_metadata_dict)
        """
        if target_dim not in (4, 8):
            raise QuantumCircuitError(
                f"Quantum circuit requires wire count 4 or 8; received {target_dim}"
            )

        start_time = time.perf_counter()

        # Step 1: Angle Embedding Mapping
        angles = map_features_to_angles(features, method=method, scales=scales)
        if len(angles) != target_dim:
            raise QuantumCircuitError(
                f"Feature angle count mismatch: expected {target_dim} angles, got {len(angles)}"
            )

        # Step 2: Retrieve QNode and variational parameters
        qnode, weights = self._get_or_create_circuit(num_wires=target_dim)

        # Step 3: Circuit execution on simulator backend
        try:
            raw_expvals = qnode(angles, weights)
            # PennyLane QNode returns a list or tensor of expectations
            expvals_list = [float(val) for val in raw_expvals]
        except Exception as e:
            raise QuantumCircuitError(f"PennyLane quantum simulation runtime fault: {str(e)}")

        execution_duration_ms = round((time.perf_counter() - start_time) * 1000.0, 2)

        # Step 4: Formatting and validation of Pauli-Z observables
        meas_data = format_expectation_measurements(expvals_list, num_wires=target_dim)

        metadata = {
            "simulator_backend": self.device_type,
            "qubit_count": target_dim,
            "ansatz": "StronglyEntanglingLayers",
            "layers": self.num_layers,
            "encoding_method": method,
            "calibrated": bool(scales is not None and method in ("arctan_calibrated", "calibrated")),
            "measurement_observables": meas_data["observables"],
            "expectation_values": meas_data["expectation_values"],
            "state_purity": 1.0,  # Exact statevector simulation has purity Tr(rho^2) = 1.0
            "execution_time_ms": execution_duration_ms,
        }

        logger.info(
            f"VQC executed: {target_dim} qubits, measurements={meas_data['expectation_values']} in {execution_duration_ms}ms"
        )
        return meas_data["expectation_values"], metadata
