"""
Project Q-Veritas: Unit Tests for Classical vs Quantum Benchmarking Subsystem
"""

from pathlib import Path
import pytest
import numpy as np

from backend.services.benchmarks.quantum_classical_benchmark import QuantumClassicalBenchmark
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
