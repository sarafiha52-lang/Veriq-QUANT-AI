"""
Project Q-Veritas: Classical vs Quantum Benchmark Schemas
Defines structured contracts for head-to-head empirical model comparisons on identical splits.
"""

from typing import List, Dict, Optional, Literal
from pydantic import BaseModel, Field


class ModelBenchmarkResult(BaseModel):
    """Benchmark outcome for an individual classical or quantum architecture."""
    model_name: str
    model_family: Literal[
        "classical_linear",
        "classical_kernel",
        "classical_neural",
        "quantum_vqc",
        "quantum_qiskit",
        "quantum_trainable_vqc",
    ]
    input_dimension: int = Field(..., description="Target PCA dimension d=4 or d=8")
    test_accuracy: float = Field(..., ge=0.0, le=1.0)
    test_macro_f1: float = Field(..., ge=0.0, le=1.0)
    training_time_seconds: float = Field(..., ge=0.0)
    inference_latency_ms_per_sample: float = Field(..., ge=0.0)
    parameter_count: int = Field(..., ge=0)
    circuit_qubit_count: Optional[int] = None
    circuit_depth: Optional[int] = None
    simulator_backend: str
    execution_device: str = "cpu"
    initial_loss: Optional[float] = None
    final_loss: Optional[float] = None
    training_loss_history: Optional[List[float]] = None
    parameter_delta_norm: Optional[float] = None


class BenchmarkComparisonReport(BaseModel):
    """Comprehensive comparative study between classical and quantum classifiers on identical splits."""
    benchmark_id: str
    timestamp: str
    dataset_name: str
    dataset_version: str
    dataset_manifest_sha256: str
    train_sample_count: int
    test_sample_count: int
    target_dimension: int
    
    # Model entries
    results: List[ModelBenchmarkResult]
    
    # Comparative Summary
    fastest_inference_model: str
    highest_accuracy_model: str
    classical_accuracy_baseline: float
    quantum_accuracy_result: float
    quantum_simulation_overhead_ratio: float = Field(
        ...,
        description="Ratio of quantum simulator latency vs fastest classical baseline (>1.0 indicates simulation overhead)",
    )
    
    # Scientific Limitations and Disclaimers
    scientific_conclusions: str
    quantum_limitations: str = (
        "Classical statevector simulation of variational quantum circuits scales exponentially O(2^n) "
        "and incurs substantial computational overhead relative to optimized classical BLAS routines. "
        "Measured results do NOT demonstrate quantum computational advantage. Quantum representations "
        "are evaluated strictly as exploratory geometric embeddings."
    )
