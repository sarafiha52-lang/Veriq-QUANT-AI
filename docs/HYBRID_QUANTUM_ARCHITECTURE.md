# Q-Veritas — Hybrid Classical-Quantum Architecture

**Document Identifier:** QV-HYBRID-ARCH-001  
**Date:** November 12, 2026  
**Baseline Commit:** `42771f3`

---

## 1. End-to-End Hybrid Pipeline Overview

Q-Veritas implements a modular classical-to-quantum media forensics pipeline orchestrated by `HybridAnalysisPipeline` in `backend/pipelines/hybrid_pipeline.py`:

```text
Media Upload (PNG / JPEG / MP4)
  │
  ▼
[1] Magic-Byte Validation & Ephemeral Staging
    (backend/services/media/validator.py → tmp/qv_scratch/)
  │
  ▼
[2] Classical Vision Feature Extraction: ViT-B/16
    (backend/services/vision/vit_extractor.py → [CLS] 768-dim, optional 512-dim proj)
  │
  ▼
[3] Dimensionality Reduction & Normalization: PCA
    (backend/services/compression/pca_reducer.py → d=4 or d=8 latent vector)
  │
  ▼
[4] Calibrated Angle Encoding
    (quantum/encoders/angle_encoder.py → arctan-calibrated rotation angles)
  │
  ▼
[5] Variational Quantum Circuit (VQC) Execution
    (quantum/circuits/vqc.py + backend/services/quantum/pennylane_engine.py)
  │
  ▼
[6] Pauli-Z Expectation Value Measurement
    (quantum/measurements/pauli_z.py → ⟨Z_0⟩ ... ⟨Z_{d-1}⟩)
  │
  ▼
[7] Scientific Evaluation & Uncertainty Calibration
    (compute_scientific_evaluation() + image_classifier.py + uncertainty_calibrator.py)
  │
  ▼
AnalysisResult JSON → Returned to Client (Currently NOT persisted server-side)
```

---

## 2. Stage-by-Stage Source Mapping

| Stage | Module / Artifact | Key Details |
|---|---|---|
| **Ingestion & Validation** | `backend/services/media/validator.py` | Validates magic bytes (PNG, JPEG, MP4), enforces 20 MB upload ceiling (`UPLOAD_MAX_FILE_SIZE_BYTES`), stages to UUID filename, cleans up via `cleanup_staged_file()`. |
| **Classical Vision** | `backend/services/vision/vit_extractor.py` | Singleton PyTorch ViT-B/16 extractor producing 768-dimensional `[CLS]` token embeddings. |
| **PCA Compression** | `backend/services/compression/pca_reducer.py` | Loads pre-fitted `.joblib` artifacts (`artifacts/pca/pca_vit_d4.joblib`, `d8.joblib`, `p512` variants) to compress 768-dim embeddings to `target_dim` $\in \{4, 8\}$. |
| **Quantum Angle Encoding** | `quantum/encoders/angle_encoder.py` | Maps compressed latent features into bounded rotation angles via calibrated `arctan` scaling to prevent wrap-around aliasing. |
| **Quantum Circuit (VQC)** | `quantum/circuits/vqc.py` | Builds a PennyLane `StronglyEntanglingLayers` ansatz over 4 or 8 qubits. Inference weights are fixed at initialization (`seed=42`) as a deterministic quantum reservoir/feature map. |
| **Quantum Measurement** | `quantum/measurements/pauli_z.py` | Measures single-qubit Pauli-Z expectation values $\langle Z_i \rangle \in [-1, 1]$ for each qubit $i \in [0, d-1]$. |
| **Supervised Head & Calibration** | `backend/services/classifiers/image_classifier.py`, `uncertainty_calibrator.py` | Logistic regression head (`artifacts/classifiers/vit_b16_supervised_head_1.0.0.joblib`) + validation-derived confidence/entropy rejection thresholds. |
| **Temporal Video Branch** | `backend/services/video_forensics/temporal_analyzer.py`, `temporal_model.py` | Extracts up to 16 frames via OpenCV, computes inter-frame cosine divergence, and runs 2-layer BiGRU (`artifacts/classifiers/bigru_temporal_sequence_v1.pt`). |

---

## 3. Quantum Execution Modes

### 3.1 PennyLane Simulator Mode (`ACTIVE — PRIMARY`)
- **Backend:** `default.qubit` (CPU statevector simulator).
- **Role:** Primary quantum execution engine invoked by `backend/services/quantum/pennylane_engine.py` during `/api/v1/analyze` requests.
- **Properties:** Exact statevector simulation, zero shot noise, deterministic across runs with `seed=42`.

### 3.2 Qiskit Aer Simulator Mode (`ACTIVE — BENCHMARK ONLY`)
- **Backend:** `AerSimulator(method="statevector")` via `qiskit 2.6.2` and `qiskit-aer 0.18.2`.
- **Role:** Used exclusively in `backend/services/benchmarks/quantum_classical_benchmark.py` for cross-framework comparison against PennyLane and classical baselines (Logistic Regression, SVM, MLP, Random Forest).
- **Properties:** CPU statevector simulation; not wired into the live `/api/v1/analyze` inference endpoint.

### 3.3 Real Quantum Hardware Mode (`NOT IMPLEMENTED`)
- **Status:** Zero implementation exists. No IBM Quantum (`qiskit-ibm-runtime`), IonQ, Rigetti, or AWS Braket clients, tokens, or transpilation pipelines are present.
- **Requirements for Future Enablement:** Authenticated cloud QPU provider credentials, hardware-aware circuit transpilation, shot-based sampling (`shots >= 1024`), queue/async job tracking (`quantum_jobs` MongoDB collection), and error mitigation (e.g., Zero-Noise Extrapolation).

---

## 4. Academic Transparency & Scientific Disclaimer

- **No Unsupported Quantum Advantage Claims:** Q-Veritas does **not** claim quantum supremacy or empirical quantum advantage over classical baselines. Current 4-qubit and 8-qubit circuits are small-scale NISQ-compatible feature maps evaluated alongside classical models on identical latent splits.
- **Inference VQC vs. Trainable VQC:** During live media analysis, VQC weights are fixed at initialization (`seed=42`) to act as a deterministic quantum reservoir. End-to-end parameter-shift gradient training is implemented separately for controlled experimental benchmarks.
- **Synthetic vs. Real Data:** Current classifier calibration and benchmark metrics rely on the 36-sample synthetic corpus (`data/datasets/qv_synthetic_benchmark/1.0.0/manifest.json`) until external research corpora (FaceForensics++, Celeb-DF v2, DFDC, GenImage) are legitimately mounted.
