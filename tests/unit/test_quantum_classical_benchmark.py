"""
Project Q-Veritas: Unit Tests for Classical vs Quantum Benchmarking Subsystem
"""

from pathlib import Path
import pytest
import numpy as np

from backend.services.benchmarks.quantum_classical_benchmark import (
    QuantumClassicalBenchmark,
    statevector_qubit_marginals,
)
from backend.services.dataset.dataset_manager import DatasetManager


def test_classical_models_execution():
    benchmark = QuantumClassicalBenchmark(target_dim=4)
    rng = np.random.RandomState(42)
    X_train = rng.randn(16, 4)
    y_train = rng.randint(0, 3, 16)
    X_test = rng.randn(6, 4)
    y_test = rng.randint(0, 3, 6)

    results = benchmark.benchmark_classical_models(X_train, y_train, X_test, y_test)
    assert len(results) == 3
    for r in results:
        assert 0.0 <= r.test_accuracy <= 1.0
        assert 0.0 <= r.test_macro_f1 <= 1.0
        assert r.inference_latency_ms_per_sample >= 0.0
        assert r.parameter_count > 0


def test_pennylane_vqc_benchmark():
    benchmark = QuantumClassicalBenchmark(target_dim=4)
    rng = np.random.RandomState(42)
    X_train = rng.randn(8, 4)
    y_train = rng.randint(0, 3, 8)
    X_test = rng.randn(4, 4)
    y_test = rng.randint(0, 3, 4)

    vqc_res = benchmark.benchmark_pennylane_vqc(X_train, y_train, X_test, y_test)
    assert vqc_res.model_family == "quantum_vqc"
    assert vqc_res.circuit_qubit_count == 4
    assert vqc_res.circuit_depth is not None
    assert 0.0 <= vqc_res.test_accuracy <= 1.0
    assert vqc_res.inference_latency_ms_per_sample > 0.0


def test_qiskit_aer_benchmark():
    benchmark = QuantumClassicalBenchmark(target_dim=4)
    rng = np.random.RandomState(42)
    X_train = rng.randn(8, 4)
    y_train = rng.randint(0, 3, 8)
    X_test = rng.randn(4, 4)
    y_test = rng.randint(0, 3, 4)

    qiskit_res = benchmark.benchmark_qiskit_aer(X_train, y_train, X_test, y_test)
    assert qiskit_res.model_family == "quantum_qiskit"
    assert qiskit_res.circuit_qubit_count == 4
    assert "AerSimulator" in qiskit_res.simulator_backend
    assert 0.0 <= qiskit_res.test_accuracy <= 1.0
    assert qiskit_res.inference_latency_ms_per_sample > 0.0


def test_comparative_benchmark_report_on_identical_splits():
    manager = DatasetManager()
    manifest = manager.get_dataset("qv_synthetic_benchmark", "1.0.0")
    dataset_root = manager.base_dir / "qv_synthetic_benchmark" / "1.0.0"

    benchmark = QuantumClassicalBenchmark(target_dim=4)
    report = benchmark.run_comparative_benchmark(manifest, dataset_root)

    assert report.benchmark_id.startswith("bm-")
    assert len(report.results) == 5
    assert report.target_dimension == 4
    assert report.quantum_simulation_overhead_ratio >= 1.0
    assert "quantum simulation on classical cpu" in report.scientific_conclusions.lower()
    assert "quantum computational advantage" in report.quantum_limitations.lower()
    assert "not demonstrate quantum computational advantage" in report.quantum_limitations.lower()



def test_qiskit_statevector_features_are_qubit_marginals():
    # Qiskit basis-state indices are little-endian: index 1 is |q1 q0> = |01>.
    state = np.zeros(4, dtype=np.complex128)
    state[1] = 1.0
    marginals = statevector_qubit_marginals(state, n_qubits=2)
    np.testing.assert_allclose(marginals, [1.0, 0.0])

    bell_state = np.array([1.0, 0.0, 0.0, 1.0], dtype=np.complex128) / np.sqrt(2.0)
    np.testing.assert_allclose(
        statevector_qubit_marginals(bell_state, n_qubits=2), [0.5, 0.5]
    )


def test_trainable_vqc_supports_binary_labels():
    benchmark = QuantumClassicalBenchmark(target_dim=4)
    rng = np.random.RandomState(7)
    X_train = rng.normal(size=(6, 4))
    y_train = np.array([10, 20, 10, 20, 10, 20])
    X_test = rng.normal(size=(2, 4))
    y_test = np.array([10, 20])

    result = benchmark.benchmark_trainable_vqc(
        X_train, y_train, X_test, y_test, epochs=1, seed=7
    )
    assert result.model_family == "quantum_trainable_vqc"
    assert 0.0 <= result.test_accuracy <= 1.0



def test_trainable_vqc_rejects_test_label_missing_from_training():
    benchmark = QuantumClassicalBenchmark(target_dim=4)
    X_train = np.zeros((4, 4), dtype=np.float32)
    y_train = np.array([0, 1, 0, 1])
    X_test = np.zeros((1, 4), dtype=np.float32)
    y_test = np.array([2])

    with pytest.raises(ValueError, match="absent from y_train"):
        benchmark.benchmark_trainable_vqc(
            X_train, y_train, X_test, y_test, epochs=1
        )
