# Q-Veritas — Quantum Execution Design

**Document Identifier:** QV-QUANTUM-EXEC-001  
**Date:** November 12, 2026  
**Baseline Commit:** `42771f3`

---

## 1. Execution Mode Separation Policy

Q-Veritas enforces strict provenance separation between **local CPU statevector simulators** and **real quantum processing units (QPUs)**. Simulator outputs must never be labeled or reported as hardware QPU runs.

| Mode | Engine / Provider | Execution Target | Current Status | Purpose in Q-Veritas |
|---|---|---|---|---|
| **Mode 1: PennyLane Simulator** | `pennylane>=0.38.0` (`default.qubit`) | Local CPU (exact statevector) | `VERIFIED` (Operational) | Primary inference VQC & parameter-shift training experiments |
| **Mode 2: Qiskit Aer Simulator** | `qiskit 2.6.2` + `qiskit-aer 0.18.2` (`AerSimulator`) | Local CPU (statevector) | `VERIFIED` (Operational) | 5-model comparative benchmark (`quantum_classical_benchmark.py`) |
| **Mode 3: Real QPU Hardware** | IBM Quantum / IonQ / AWS Braket | Cloud QPU | `NOT IMPLEMENTED` (`BLOCKED`) | Future hardware validation (requires credentials & cloud quota) |

---

## 2. Mode 1: PennyLane `default.qubit` (Current Primary Engine)

- **Source Files:**
  - `backend/services/quantum/pennylane_engine.py`
  - `quantum/circuits/vqc.py`
  - `quantum/encoders/angle_encoder.py`
  - `quantum/measurements/pauli_z.py`
- **Circuit Specification:**
  - Qubit count: `4` or `8` (matching PCA `target_dim`).
  - Encoding: Calibrated `arctan` angle embedding (`RX`/`RY` rotations) keeping angles strictly bounded.
  - Ansatz: `qml.StronglyEntanglingLayers` with fixed initialization (`seed=42`) during live inference (quantum reservoir/feature-map mode).
  - Observable: Per-qubit Pauli-Z expectation $\langle Z_i \rangle$, deterministic without shot sampling.
- **Trainable VQC Variant:**
  - Parameter-shift differentiation (`diff_method="parameter-shift"`) is verified in unit/benchmark tests, showing monotonic loss reduction on synthetic splits with ~38.6× CPU simulation overhead compared to classical baselines.

---

## 3. Mode 2: Qiskit Aer `AerSimulator` (Benchmark Only)

- **Source File:** `backend/services/benchmarks/quantum_classical_benchmark.py`
- **Specification:**
  - Runs `AerSimulator(method="statevector")` on CPU.
  - Evaluates identical PCA-compressed latent vectors alongside PennyLane VQC and classical classifiers so cross-framework behavior can be audited without data-split bias.
  - Not invoked during `/api/v1/analyze` or `/api/v1/analyze/video`.

---

## 4. Mode 3: Real Quantum Hardware Integration Design (Future)

Real QPU execution is **not implemented**. Enabling it in a future milestone requires the following architecture:

### 4.1 Required Dependencies & Credentials
- **SDK:** `qiskit-ibm-runtime` (for IBM Quantum backends) or `amazon-braket-sdk` (for IonQ / Rigetti).
- **Environment Secrets (Never Hardcoded):**
  - `QISKIT_IBM_TOKEN` / `IBM_QUANTUM_INSTANCE` (or provider-specific API credentials).
  - `QUANTUM_EXECUTION_MODE` (`simulator` | `hardware`), defaulting strictly to `simulator`.
- **Cost & Access:** Cloud QPU minutes may incur commercial billing or require institutional/academic researcher allocations. No paid cloud accounts are configured.

### 4.2 Asynchronous Job Lifecycle
Unlike sub-second local CPU simulation, real QPU jobs are queued remotely and must execute asynchronously:
1. Submit transpiled circuit with `shots >= 1024` via provider runtime.
2. Persist a `quantum_jobs` record in MongoDB (`status: "QUEUED"`, `backend_type: "hardware"`, `provider_job_id`, `qubit_count`, `shots`, `circuit_depth`).
3. Poll or receive callback until `COMPLETED` or `FAILED`.
4. Store raw counts, mitigated expectation values, and `execution_time_ms` with explicit hardware provenance flags.

### 4.3 Noise & Error Mitigation Requirements
- **Transpilation:** Map logical qubits to hardware coupling map (`optimization_level=3`).
- **Error Mitigation:** Apply readout error mitigation and Zero-Noise Extrapolation (ZNE) where supported by the runtime.
- **Transparency:** Hardware results must record calibration timestamp, backend name (e.g., `ibm_brisbane`), shot count, and variance alongside simulator baselines.
