"""
Project Q-Veritas: Quantum Analytics Schemas
Validates circuit parameters, observables, and expectation values.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class QuantumCircuitConfig(BaseModel):
    simulator_backend: str = Field(default="default.qubit", description="PennyLane device backend")
    qubit_count: int = Field(..., description="Number of qubits (4 or 8)")
    ansatz: str = Field(default="StronglyEntanglingLayers", description="Variational ansatz")
    layers: int = Field(default=2, description="Number of variational entangling layers")
    seed: int = Field(default=42, description="Reproducible pseudorandom seed")


class QuantumAnalyticsResponse(BaseModel):
    simulator_backend: str = Field(..., description="Active simulation backend")
    qubit_count: int = Field(..., description="Number of qubits in circuit")
    ansatz: str = Field(..., description="Circuit ansatz name")
    layers: int = Field(..., description="Number of variational layers")
    measurement_observables: List[str] = Field(..., description="Measured observables e.g. ['Z0', 'Z1', ...]")
    expectation_values: List[float] = Field(..., description="Genuine Pauli-Z expectation values in [-1, 1]")
    state_purity: float = Field(default=1.0, description="Purity of final quantum state Tr(rho^2)")
    execution_time_ms: float = Field(..., description="Quantum execution duration in ms")
