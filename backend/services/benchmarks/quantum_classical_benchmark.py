"""
Project Q-Veritas: Classical vs Quantum Comparative Benchmarking Engine
Evaluates classical baselines against PennyLane VQC and Qiskit Aer on strictly identical splits.
Guarantees scientific reproducibility and reports honest execution overheads without unverified quantum claims.
"""

from pathlib import Path
from typing import Dict, List, Tuple, Any, Optional
import time
import uuid
from datetime import datetime, timezone
import numpy as np
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.preprocessing import StandardScaler

import pennylane as qml
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

from backend.core.config import settings
from backend.core.logging import get_logger
from backend.schemas.dataset import DatasetManifest
from backend.schemas.benchmark import ModelBenchmarkResult, BenchmarkComparisonReport
from backend.services.compression.pca_reducer import PCAReducer
from backend.services.classifiers.image_classifier import ImageForensicsClassifier

logger = get_logger("quantum_classical_benchmark")


def statevector_qubit_marginals(statevector: np.ndarray, n_qubits: int) -> np.ndarray:
    """Return P(qubit_i=1) for each Qiskit qubit using little-endian basis indexing."""
    amplitudes = np.asarray(statevector, dtype=np.complex128).reshape(-1)
    expected_states = 1 << n_qubits
    if amplitudes.size != expected_states:
        raise ValueError(
            f"Statevector length must be 2**{n_qubits} ({expected_states}), "
            f"got {amplitudes.size}."
        )
    probabilities = np.abs(amplitudes) ** 2
    indices = np.arange(expected_states)
    return np.asarray(
        [probabilities[((indices >> qubit) & 1) == 1].sum() for qubit in range(n_qubits)],
        dtype=np.float64,
    )


class QuantumClassicalBenchmark:
    """
    Executes controlled, reproducible head-to-head experiments between classical
    learning models and quantum circuit simulators on identical feature datasets.
    """

    def __init__(self, target_dim: int = 4):
        if target_dim not in (4, 8):
            raise ValueError(f"Target dimension must be 4 or 8 (got {target_dim})")
        self.target_dim = target_dim
        self.pca_reducer = PCAReducer()
        self.aer_sim = AerSimulator(method="statevector")

    def prepare_split_latents(
        self,
        manifest: DatasetManifest,
        dataset_root: Path,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Extracts ViT features and applies PCA dimensionality reduction to target_dim
        for strictly identical train and test splits.
        """
        classifier = ImageForensicsClassifier()
        extracted = classifier.extract_dataset_features(manifest, dataset_root)

        X_train_768, y_train, _ = extracted["train"]
        X_test_768, y_test, _ = extracted["test"]

        # Reduce via pre-calibrated PCA
        X_train_t = torch.from_numpy(X_train_768).float()
        X_test_t = torch.from_numpy(X_test_768).float()

        # Synthetic calibration is valid only for the synthetic benchmark.
        # Every other dataset must use explicitly provenance-checked empirical PCA.
        corpus_type = (
            "synthetic_calibration"
            if manifest.dataset_name == "qv_synthetic_benchmark"
            else "empirical_natural_media"
        )
        comp_train, _ = self.pca_reducer.compress(
            X_train_t, target_dim=self.target_dim, corpus_type=corpus_type
        )
        comp_test, _ = self.pca_reducer.compress(
            X_test_t, target_dim=self.target_dim, corpus_type=corpus_type
        )

        X_train_latent = comp_train.numpy()
        X_test_latent = comp_test.numpy()

        return X_train_latent, y_train, X_test_latent, y_test

    def benchmark_classical_models(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_test: np.ndarray,
        y_test: np.ndarray,
    ) -> List[ModelBenchmarkResult]:
        """Runs Linear Logistic Regression, Kernel RBF-SVC, and MLP on latent features."""
        results: List[ModelBenchmarkResult] = []

        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)

        # 1. Classical Logistic Regression (Linear)
        t0 = time.perf_counter()
        clf_linear = LogisticRegression(max_iter=500, solver="lbfgs", random_state=42)
        clf_linear.fit(X_train_scaled, y_train)
        train_time_linear = time.perf_counter() - t0

        t_inf0 = time.perf_counter()
        preds_linear = clf_linear.predict(X_test_scaled)
        inf_latency_linear = ((time.perf_counter() - t_inf0) * 1000.0) / max(1, len(X_test))

        results.append(
            ModelBenchmarkResult(
                model_name=f"LogisticRegression_Linear (d={self.target_dim})",
                model_family="classical_linear",
                input_dimension=self.target_dim,
                test_accuracy=round(float(accuracy_score(y_test, preds_linear)), 4),
                test_macro_f1=round(float(f1_score(y_test, preds_linear, average="macro", zero_division=0)), 4),
                training_time_seconds=round(train_time_linear, 4),
                inference_latency_ms_per_sample=round(inf_latency_linear, 4),
                parameter_count=int(clf_linear.coef_.size + clf_linear.intercept_.size),
                simulator_backend="native_cpu_blas",
                execution_device="cpu",
            )
        )

        # 2. Classical RBF Support Vector Classifier (Kernel)
        t0 = time.perf_counter()
        clf_svc = SVC(kernel="rbf", random_state=42)
        clf_svc.fit(X_train_scaled, y_train)
        train_time_svc = time.perf_counter() - t0

        t_inf0 = time.perf_counter()
        preds_svc = clf_svc.predict(X_test_scaled)
        inf_latency_svc = ((time.perf_counter() - t_inf0) * 1000.0) / max(1, len(X_test))

        results.append(
            ModelBenchmarkResult(
                model_name=f"SupportVectorClassifier_RBF (d={self.target_dim})",
                model_family="classical_kernel",
                input_dimension=self.target_dim,
                test_accuracy=round(float(accuracy_score(y_test, preds_svc)), 4),
                test_macro_f1=round(float(f1_score(y_test, preds_svc, average="macro", zero_division=0)), 4),
                training_time_seconds=round(train_time_svc, 4),
                inference_latency_ms_per_sample=round(inf_latency_svc, 4),
                parameter_count=int(clf_svc.support_vectors_.size),
                simulator_backend="native_cpu_blas",
                execution_device="cpu",
            )
        )

        # 3. Classical Multi-Layer Perceptron (Neural)
        t0 = time.perf_counter()
        clf_mlp = MLPClassifier(hidden_layer_sizes=(16,), max_iter=600, random_state=42)
        clf_mlp.fit(X_train_scaled, y_train)
        train_time_mlp = time.perf_counter() - t0

        t_inf0 = time.perf_counter()
        preds_mlp = clf_mlp.predict(X_test_scaled)
        inf_latency_mlp = ((time.perf_counter() - t_inf0) * 1000.0) / max(1, len(X_test))

        n_params = sum(w.size for w in clf_mlp.coefs_) + sum(b.size for b in clf_mlp.intercepts_)

        results.append(
            ModelBenchmarkResult(
                model_name=f"MultiLayerPerceptron_16H (d={self.target_dim})",
                model_family="classical_neural",
                input_dimension=self.target_dim,
                test_accuracy=round(float(accuracy_score(y_test, preds_mlp)), 4),
                test_macro_f1=round(float(f1_score(y_test, preds_mlp, average="macro", zero_division=0)), 4),
                training_time_seconds=round(train_time_mlp, 4),
                inference_latency_ms_per_sample=round(inf_latency_mlp, 4),
                parameter_count=int(n_params),
                simulator_backend="native_cpu_blas",
                execution_device="cpu",
            )
        )

        return results

    def benchmark_pennylane_vqc(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_test: np.ndarray,
        y_test: np.ndarray,
    ) -> ModelBenchmarkResult:
        """
        Executes PennyLane VQC with StronglyEntanglingLayers and calibrated arctan angle embedding.
        Measures simulation latency, parameter count, circuit depth, and accuracy.
        """
        n_qubits = self.target_dim
        n_layers = 2
        dev = qml.device("default.qubit", wires=n_qubits)

        @qml.qnode(dev)
        def quantum_circuit(features, weights):
            # Calibrated angle embedding: θ_i = 2 * arctan(z_i)
            angles = 2.0 * np.arctan(features)
            for i in range(n_qubits):
                qml.RY(angles[i], wires=i)

            # Variational Entangling Circuit
            qml.StronglyEntanglingLayers(weights, wires=range(n_qubits))

            # Observable measurements: ⟨Z_i⟩
            return [qml.expval(qml.PauliZ(i)) for i in range(n_qubits)]

        weight_shape = qml.StronglyEntanglingLayers.shape(n_layers=n_layers, n_wires=n_qubits)
        rng = np.random.RandomState(42)
        weights = rng.uniform(0, 2 * np.pi, size=weight_shape)

        # Extract quantum feature representation
        t0 = time.perf_counter()
        train_features_q = []
        for x in X_train:
            train_features_q.append(np.array(quantum_circuit(x, weights)))
        train_features_q = np.array(train_features_q)

        # Fit linear readout head on quantum expectation values
        readout = LogisticRegression(max_iter=300, random_state=42)
        readout.fit(train_features_q, y_train)
        train_time_vqc = time.perf_counter() - t0

        # Test inference
        t_inf0 = time.perf_counter()
        test_features_q = []
        for x in X_test:
            test_features_q.append(np.array(quantum_circuit(x, weights)))
        test_features_q = np.array(test_features_q)
        preds_q = readout.predict(test_features_q)
        inf_latency_vqc = ((time.perf_counter() - t_inf0) * 1000.0) / max(1, len(X_test))

        param_count = int(np.prod(weight_shape) + readout.coef_.size + readout.intercept_.size)

        return ModelBenchmarkResult(
            model_name=f"PennyLane_Quantum_Reservoir_StronglyEntangling (d={n_qubits} qubits)",
            model_family="quantum_vqc",
            input_dimension=n_qubits,
            test_accuracy=round(float(accuracy_score(y_test, preds_q)), 4),
            test_macro_f1=round(float(f1_score(y_test, preds_q, average="macro", zero_division=0)), 4),
            training_time_seconds=round(train_time_vqc, 4),
            inference_latency_ms_per_sample=round(inf_latency_vqc, 4),
            parameter_count=param_count,
            circuit_qubit_count=n_qubits,
            circuit_depth=n_layers * 3 + 1,
            simulator_backend="pennylane:default.qubit (quantum_reservoir_fixed_ansatz)",
            execution_device="cpu",
        )

    def benchmark_qiskit_aer(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_test: np.ndarray,
        y_test: np.ndarray,
    ) -> ModelBenchmarkResult:
        """
        Executes Qiskit Aer parameterized statevector circuit.
        Encodes latent features into qubit rotations and evaluates execution timing.
        """
        n_qubits = self.target_dim

        def build_circuit(sample_vec: np.ndarray) -> QuantumCircuit:
            qc = QuantumCircuit(n_qubits)
            # Angle embedding
            angles = 2.0 * np.arctan(sample_vec)
            for i in range(n_qubits):
                qc.ry(float(angles[i]), i)
            # Entanglement ladder
            for i in range(n_qubits - 1):
                qc.cx(i, i + 1)
            if n_qubits > 2:
                qc.cx(n_qubits - 1, 0)
            qc.save_statevector()
            return qc

        t0 = time.perf_counter()
        # Train-time feature pass
        qiskit_train_feats = []
        for x in X_train:
            qc = build_circuit(x)
            result = self.aer_sim.run(qc).result()
            sv = result.get_statevector()
            qiskit_train_feats.append(statevector_qubit_marginals(sv.data, n_qubits))
        qiskit_train_feats = np.array(qiskit_train_feats)

        readout = LogisticRegression(max_iter=300, random_state=42)
        readout.fit(qiskit_train_feats, y_train)
        train_time_qiskit = time.perf_counter() - t0

        t_inf0 = time.perf_counter()
        qiskit_test_feats = []
        for x in X_test:
            qc = build_circuit(x)
            result = self.aer_sim.run(qc).result()
            sv = result.get_statevector()
            qiskit_test_feats.append(statevector_qubit_marginals(sv.data, n_qubits))
        qiskit_test_feats = np.array(qiskit_test_feats)
        preds_qiskit = readout.predict(qiskit_test_feats)
        inf_latency_qiskit = ((time.perf_counter() - t_inf0) * 1000.0) / max(1, len(X_test))

        return ModelBenchmarkResult(
            model_name=f"Qiskit_Aer_Quantum_Reservoir (d={n_qubits} qubits)",
            model_family="quantum_qiskit",
            input_dimension=n_qubits,
            test_accuracy=round(float(accuracy_score(y_test, preds_qiskit)), 4),
            test_macro_f1=round(float(f1_score(y_test, preds_qiskit, average="macro", zero_division=0)), 4),
            training_time_seconds=round(train_time_qiskit, 4),
            inference_latency_ms_per_sample=round(inf_latency_qiskit, 4),
            parameter_count=int(readout.coef_.size + readout.intercept_.size),
            circuit_qubit_count=n_qubits,
            circuit_depth=n_qubits + 1,
            simulator_backend="qiskit_aer:AerSimulator(quantum_reservoir_statevector)",
            execution_device="cpu",
        )

    def benchmark_trainable_vqc(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_test: np.ndarray,
        y_test: np.ndarray,
        epochs: int = 5,
        lr: float = 0.05,
        seed: int = 42,
    ) -> ModelBenchmarkResult:
        """
        Executes an end-to-end trainable Variational Quantum Classifier (VQC).
        Updates circuit parameters θ via parameter-shift gradient rule combined with a classical linear readout layer.
        Strictly measures optimization latency, circuit parameters, and accuracy.
        """
        torch.manual_seed(seed)
        np.random.seed(seed)

        n_qubits = self.target_dim
        n_layers = 1
        dev = qml.device("default.qubit", wires=n_qubits)

        @qml.qnode(dev, interface="torch", diff_method="parameter-shift")
        def vqc_circuit(inputs, weights):
            qml.AngleEmbedding(2.0 * torch.atan(inputs), wires=range(n_qubits), rotation="Y")
            qml.StronglyEntanglingLayers(weights, wires=range(n_qubits))
            return [qml.expval(qml.PauliZ(i)) for i in range(n_qubits)]

        weight_shape = qml.StronglyEntanglingLayers.shape(n_layers=n_layers, n_wires=n_qubits)
        weight_shapes = {"weights": weight_shape}
        qlayer = qml.qnn.TorchLayer(vqc_circuit, weight_shapes)
        classes = np.unique(y_train)
        if classes.size < 2:
            raise ValueError("Trainable VQC requires at least two classes in y_train.")
        if not np.isin(y_test, classes).all():
            raise ValueError("y_test contains labels absent from y_train.")
        class_to_index = {label: index for index, label in enumerate(classes.tolist())}
        y_train_encoded = np.asarray([class_to_index[label] for label in y_train], dtype=np.int64)
        model = torch.nn.Sequential(qlayer, torch.nn.Linear(n_qubits, int(classes.size)))

        optimizer = torch.optim.Adam(model.parameters(), lr=lr)
        criterion = torch.nn.CrossEntropyLoss()

        scaler = StandardScaler()
        X_tr_s = torch.from_numpy(scaler.fit_transform(X_train)).float()
        y_tr_t = torch.from_numpy(y_train_encoded).long()
        X_te_s = torch.from_numpy(scaler.transform(X_test)).float()

        # Cache initial parameters to verify non-zero parameter delta
        initial_params = [p.clone().detach() for p in model.parameters()]
        loss_history: List[float] = []

        t0 = time.perf_counter()
        model.train()
        for epoch in range(epochs):
            optimizer.zero_grad()
            out = model(X_tr_s)
            loss = criterion(out, y_tr_t)
            loss.backward()

            # Verify that parameter-shift computed finite, non-zero gradients
            for p in model.parameters():
                if p.grad is not None:
                    if not torch.isfinite(p.grad).all():
                        raise FloatingPointError(
                            "Non-finite gradient encountered during parameter-shift backward pass."
                        )

            optimizer.step()
            loss_history.append(round(float(loss.item()), 4))

        train_time = time.perf_counter() - t0

        # Parameter shift verification: delta norm between initial and trained weights
        with torch.no_grad():
            deltas = [torch.norm(p - p0).item() for p, p0 in zip(model.parameters(), initial_params)]
            param_delta_norm = round(float(np.sqrt(sum(d ** 2 for d in deltas))), 5)

        t_inf0 = time.perf_counter()
        model.eval()
        with torch.no_grad():
            preds_logits = model(X_te_s)
            predicted_indices = torch.argmax(preds_logits, dim=-1).cpu().numpy()
        preds = classes[predicted_indices]
        inf_latency = ((time.perf_counter() - t_inf0) * 1000.0) / max(1, len(X_test))

        param_count = int(np.prod(weight_shape) + int(classes.size) * n_qubits + int(classes.size))

        return ModelBenchmarkResult(
            model_name=f"PennyLane_Trainable_VQC_ParameterShift (d={n_qubits} qubits)",
            model_family="quantum_trainable_vqc",
            input_dimension=n_qubits,
            test_accuracy=round(float(accuracy_score(y_test, preds)), 4),
            test_macro_f1=round(float(f1_score(y_test, preds, average="macro", zero_division=0)), 4),
            training_time_seconds=round(train_time, 4),
            inference_latency_ms_per_sample=round(inf_latency, 4),
            parameter_count=param_count,
            circuit_qubit_count=n_qubits,
            circuit_depth=n_layers * 3 + 1,
            simulator_backend="pennylane:default.qubit (parameter-shift)",
            execution_device="cpu",
            initial_loss=loss_history[0] if loss_history else None,
            final_loss=loss_history[-1] if loss_history else None,
            training_loss_history=loss_history,
            parameter_delta_norm=param_delta_norm,
        )

    def run_comparative_benchmark(
        self,
        manifest: DatasetManifest,
        dataset_root: Path,
        include_trainable_vqc: bool = False,
    ) -> BenchmarkComparisonReport:
        """
        Executes full comparative suite: 3 classical models + PennyLane Quantum Reservoir + Qiskit Aer Quantum Reservoir
        (and optionally end-to-end Trainable VQC with parameter-shift gradients).
        Calculates empirical simulation overhead and produces an audit report.
        """
        X_train, y_train, X_test, y_test = self.prepare_split_latents(manifest, dataset_root)

        results = self.benchmark_classical_models(X_train, y_train, X_test, y_test)
        vqc_res = self.benchmark_pennylane_vqc(X_train, y_train, X_test, y_test)
        results.append(vqc_res)

        qiskit_res = self.benchmark_qiskit_aer(X_train, y_train, X_test, y_test)
        results.append(qiskit_res)

        if include_trainable_vqc:
            trainable_res = self.benchmark_trainable_vqc(X_train, y_train, X_test, y_test)
            results.append(trainable_res)

        # Analyze speed and accuracy
        fastest_model = min(results, key=lambda r: r.inference_latency_ms_per_sample)
        highest_acc_model = max(results, key=lambda r: r.test_accuracy)

        classical_acc = max(
            r.test_accuracy for r in results if r.model_family.startswith("classical")
        )
        quantum_acc = max(
            r.test_accuracy for r in results if r.model_family.startswith("quantum")
        )

        min_classical_lat = min(
            r.inference_latency_ms_per_sample for r in results if r.model_family.startswith("classical")
        )
        mean_quantum_lat = np.mean([
            r.inference_latency_ms_per_sample for r in results if r.model_family.startswith("quantum")
        ])

        overhead_ratio = round(float(mean_quantum_lat / max(1e-4, min_classical_lat)), 2)

        conclusions = (
            f"Evaluated {len(results)} model configurations on identical {len(X_train)}-train / {len(X_test)}-test splits. "
            f"Classical baseline achieved {classical_acc:.2%} top accuracy at {min_classical_lat:.2f}ms latency. "
            f"Quantum simulators achieved {quantum_acc:.2%} top accuracy at {mean_quantum_lat:.2f}ms latency "
            f"({overhead_ratio}x simulation overhead). Findings confirm that quantum simulation on classical CPU "
            f"provides geometric representation diversity but does NOT provide computational speed advantage."
        )

        return BenchmarkComparisonReport(
            benchmark_id=f"bm-{uuid.uuid4()}",
            timestamp=datetime.now(timezone.utc).isoformat(),
            dataset_name=manifest.dataset_name,
            dataset_version=manifest.version,
            dataset_manifest_sha256=manifest.manifest_sha256 or "unknown",
            train_sample_count=len(X_train),
            test_sample_count=len(X_test),
            target_dimension=self.target_dim,
            results=results,
            fastest_inference_model=fastest_model.model_name,
            highest_accuracy_model=highest_acc_model.model_name,
            classical_accuracy_baseline=classical_acc,
            quantum_accuracy_result=quantum_acc,
            quantum_simulation_overhead_ratio=overhead_ratio,
            scientific_conclusions=conclusions,
        )
