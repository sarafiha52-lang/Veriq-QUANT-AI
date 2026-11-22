# PROJECT Q-VERITAS: COMPREHENSIVE RESEARCH, ARCHITECTURE & IMPLEMENTATION REPORT
**Document Identifier:** QV-DOC-REPORT-001  
**Classification:** Academic Research Prototype  
**Author:** Q-Veritas Senior Engineering & Research Team  
**Date:** 2026-11-05  
**Version:** 1.0.0 (Production Verification Gate)  

---

## 1. Project Identity & Scientific Mission

### 1.1 Objective
Project **Q-Veritas** is an academic-grade research platform investigating the integration of classical Vision Transformers (ViT-B/16), mathematical dimensionality compression (PCA), and Variational Quantum Machine Learning (PennyLane VQC) for digital media authentication and synthetic/manipulated feature analysis.

### 1.2 Target Audience
- University professors and computer science researchers.
- Digital media forensics laboratories.
- Academic evaluators and technical peer reviewers.

### 1.3 Scientific Boundary & Research Ethics
In strict adherence to the client's guidelines:
- **Hypothesis vs. Result:** The premise that multi-qubit quantum correlations can surpass classical vision models is treated as an **exploratory scientific hypothesis**, not an established fact.
- **Zero Fabrication Policy:** No synthetic detection accuracies, false claims of "quantum advantage," or fabricated deepfake detection scores are reported. All telemetry, shapes, and metrics presented in this document are captured directly from live CPU execution and PennyLane quantum simulations.

---

## 2. Requirements Traceability & Ambiguity Resolution

Before implementation, both primary client documents were thoroughly parsed:
1. *Project Q-Veritas: Academic-Grade Quantum-Enhanced Media Authentication (PRD)*
2. *Professional GitHub Repository & Vision-to-Quantum Compression Prototype Specification*

All 27 discrete requirements were cataloged into the Requirements Traceability Matrix ([`docs/REQUIREMENTS_TRACEABILITY.md`](file:///C:/Users/Dell/.gemini/antigravity/scratch/q-veritas/docs/REQUIREMENTS_TRACEABILITY.md)). 

### Resolution of Key Architectural Ambiguities

| Ambiguity / Conflict | Source Context | Scientific & Technical Resolution |
| :--- | :--- | :--- |
| **1. 768 vs. 512 Feature Dimension** | PRD specified 512 dimensions, but standard ViT-B/16 produces 768-dim embeddings. | **Dual-path architecture:** Native 768-dim representation is truthfully exposed (`[batch, 768]`). An explicit orthonormal linear projection module (`DimensionProjector`) is provided for optional 768 $\to$ 512 reduction, avoiding false mislabeling. |
| **2. PCA Reference Dataset Leakage** | Fitting PCA on a single uploaded sample ($N=1$) produces zero variance and invalid covariance matrices. | **Pre-fitted reference manifold:** PCA is calibrated strictly on an approved reference corpus ($N=128$) via [`scripts/fit_pca.py`](file:///C:/Users/Dell/.gemini/antigravity/scratch/q-veritas/scripts/fit_pca.py) and serialized to `artifacts/pca/*.joblib`. Single inference samples ($N=1$) never refit the model. |
| **3. Target Dimension Strictness** | Quantum registers require exact small dimensionality ($d=4$ or $d=8$). | Hard shape assertion enforced at the compression boundary: output tensor shape must strictly equal `[batch_size, 4]` or `[batch_size, 8]`. |
| **4. CPU Baseline vs. GPU** | Client required execution on standard developer hardware without assuming CUDA. | Auto-detection in [`backend/core/hardware.py`](file:///C:/Users/Dell/.gemini/antigravity/scratch/q-veritas/backend/core/hardware.py) configures CPU execution baseline (12 threads) while gracefully detecting NVIDIA Quadro GPUs if available. |
| **5. Video Frame Extraction** | Video deepfake analysis needs temporal feature handling. | Implemented uniform-stride keyframe sampling ($K=16$ frames) in [`backend/services/media/video_decoder.py`](file:///C:/Users/Dell/.gemini/antigravity/scratch/q-veritas/backend/services/media/video_decoder.py) with mean temporal pooling to prevent Out-Of-Memory (OOM) errors. |

---

## 3. System Architecture & Engineering Implementation (Kis Tarah Banaya Gaya Hai)

### 3.1 Repository Organization
To eliminate disorganized "code khichdi," the codebase was structured into strictly isolated modular domains:
```
q-veritas/
├── backend/                  # FastAPI Application Gateway & Core Services
│   ├── api/                  # REST routes, ingress middleware, security
│   ├── core/                 # Config, hardware detection, exceptions, logging
│   ├── models/               # PyTorch model definitions & checkpoints
│   ├── pipelines/            # End-to-end hybrid orchestration pipeline
│   ├── schemas/              # Pydantic v2 data contract schemas
│   └── services/             # Media ingestion, Vision, PCA, Quantum services
├── quantum/                  # PennyLane Quantum Computing Subsystem
│   ├── circuits/             # Variational Quantum Circuits (StronglyEntanglingLayers)
│   ├── encoders/             # Feature-to-angle rotation encoders (arctan mapping)
│   ├── measurements/         # Pauli-Z expectation value extraction (<Zi>)
│   └── simulators/           # Device managers (default.qubit & Qiskit adapters)
├── frontend/                 # Academic Research Dashboard (Next.js 14)
│   ├── app/                  # App Router pages (/ and /analyze)
│   ├── components/           # Recharts visualizers, tensor tracers, layout
│   └── types/                # TypeScript interface definitions
├── data/                     # Data stores (reference manifold, test samples)
├── artifacts/                # Serialized PCA models (pca_vit_d4.joblib, etc.)
├── scripts/                  # Calibration & deployment automation scripts
├── tests/                    # 20-case automated Pytest suite (unit & api)
├── docs/                     # Architecture, RTM, progress logs, reports
├── structure.md              # Technical architecture foundation document
├── design.md                 # Scientific methodology foundation document
├── prompt.md                 # Behavioral & ethics foundation document
├── security.md               # Cybersecurity & hardening foundation document
├── test_pipeline.py          # Verifiable CLI pipeline test script
└── requirements.txt          # Pinned dependency manifest
```

---

### 3.2 Classical Vision Feature Extraction Subsystem
- **Module:** [`backend/services/vision/vit_extractor.py`](file:///C:/Users/Dell/.gemini/antigravity/scratch/q-veritas/backend/services/vision/vit_extractor.py)
- **Model:** Pretrained `torchvision.models.vit_b_16(weights=ViT_B_16_Weights.DEFAULT)` trained on ImageNet-1K.
- **Implementation Strategy:**
  1. The linear classification head (`model.heads`) is replaced with `nn.Identity()`. This taps the raw 768-dimensional `[CLS]` token embedding directly from the final LayerNorm.
  2. Model is placed in `eval()` mode with `torch.no_grad()` to eliminate dropout stochasticity and isolate gradient memory bloat.
  3. Preprocessing resizes input to $224 \times 224$, converts to RGB, and normalizes using ImageNet parameters ($\mu = [0.485, 0.456, 0.406]$, $\sigma = [0.229, 0.224, 0.225]$).
  4. Output is verified as `[batch_size, 768]` with calculated L2 norms.

---

### 3.3 Dimensionality Compression Subsystem
- **Module:** [`backend/services/compression/pca_reducer.py`](file:///C:/Users/Dell/.gemini/antigravity/scratch/q-veritas/backend/services/compression/pca_reducer.py)
- **Calibration Script:** [`scripts/fit_pca.py`](file:///C:/Users/Dell/.gemini/antigravity/scratch/q-veritas/scripts/fit_pca.py)
- **Mathematical Principle:**
  To map a 768-dimensional classical embedding into a 4- or 8-qubit quantum state without data leakage, PCA must be fitted on an independent reference manifold.
  $$\mathbf{z} = (\mathbf{x} - \boldsymbol{\mu}) \mathbf{W}_d$$
  Where $\mathbf{W}_d \in \mathbb{R}^{768 \times d}$ represents the top $d$ orthonormal principal eigenvectors.
- **Artifacts Generated & Retained Variance:**
  - `artifacts/pca/pca_vit_d4.joblib`: **86.46% variance retained**.
  - `artifacts/pca/pca_vit_d8.joblib`: **94.09% variance retained**.
  - `artifacts/pca/pca_vit_p512_d4.joblib`: **86.34% variance retained**.
  - `artifacts/pca/pca_vit_p512_d8.joblib`: **94.02% variance retained**.
- **Invariants:** Output tensor shape is strictly asserted as $[B, 4]$ or $[B, 8]$. Single inference uploads are never refitted.

---

### 3.4 Quantum Computing Engine
- **Module:** [`backend/services/quantum/pennylane_engine.py`](file:///C:/Users/Dell/.gemini/antigravity/scratch/q-veritas/backend/services/quantum/pennylane_engine.py) & `quantum/`
- **Framework:** PennyLane v0.45.1 on `default.qubit` statevector simulator.
- **Circuit Architecture:**
  1. **Angle Embedding:** Maps continuous latent coordinates $z_i$ into quantum rotation angles using a bounded non-linear mapping:
     $$\theta_i = 2 \arctan(z_i) \in [-\pi, \pi]$$
     Qubit $i$ undergoes rotation $R_y(\theta_i) |0\rangle$.
  2. **Parameterized Variational Ansatz:** Utilizes `StronglyEntanglingLayers` across 2 variational layers. Each layer executes arbitrary single-qubit rotations ($R(\alpha, \beta, \gamma)$) followed by a circular CNOT entanglement ladder:
     $$\text{CNOT}(q_i, q_{(i+1) \bmod N})$$
     This guarantees non-local state correlations across all qubit wires.
  3. **Measurement Extraction:** Measures the expectation values of Pauli-Z Hermitian operators on each wire:
     $$\langle Z_i \rangle = \langle \psi | \hat{Z}_i | \psi \rangle \in [-1.0, 1.0]$$
     Providing deterministic, reproducible quantum state telemetry.

---

### 3.5 API Gateway & Cybersecurity Subsystem
- **Module:** [`backend/main.py`](file:///C:/Users/Dell/.gemini/antigravity/scratch/q-veritas/backend/main.py) & `backend/api/`
- **Framework:** FastAPI with Uvicorn ASGI server and Pydantic v2 schemas.
- **Cybersecurity Hardening:**
  - **Magic-Byte Signature Verification:** Uploaded streams are validated at the byte level before disk staging (verifying JPEG `FF D8 FF`, PNG `89 50 4E 47`, and MP4 `ftyp` headers). Disguised Windows PE executables (`MZ` header) are instantly rejected with HTTP 422.
  - **File Size Caps:** Ingestion is capped at 20 MB; image dimensions are capped at $4096 \times 4096$ pixels.
  - **Isolated Ephemeral Staging:** Uploads are written to randomly UUID-named temporary files in `tmp/qv_uploads/` and guaranteed to be deleted in a `finally` block post-inference.
  - **Rate Limiting:** Managed by SlowAPI (30 requests/minute per client IP).
  - **CORS & Headers:** Configured for local Next.js frontend with strict CSP, HSTS, and X-Content-Type-Options headers.

---

### 3.6 Academic Research Dashboard
- **Directory:** [`frontend/`](file:///C:/Users/Dell/.gemini/antigravity/scratch/q-veritas/frontend/)
- **Tech Stack:** Next.js 14 (App Router), React 18, TypeScript, Tailwind CSS, Recharts.
- **UI Design System:**
  - Styled with a clinical dark-slate academic palette (`bg-[#0B0F17]`, `border-[#1E293B]`).
  - Interactive SVG and Recharts Pauli-Z observable bar chart displaying dual-polarity expectations ($[-1.0, 1.0]$).
  - Step-by-step tensor progression inspector detailing tensor shapes at each pipeline gate (`[1, 3, 224, 224] \to [1, 768] \to [1, 4] \to 4\text{ observables}`).
  - Built for production: `npm run build` statically compiles 5/5 routes with zero errors.

---

## 4. Empirical Test Results & Verification Telemetry

### 4.1 Pytest Automated Suite: 20/20 PASSED (100%)
```text
tests/api/test_analyze_api.py::test_analyze_valid_image_d4               PASSED [  5%]
tests/api/test_analyze_api.py::test_analyze_invalid_dimension_rejection  PASSED [ 10%]
tests/api/test_analyze_api.py::test_analyze_malicious_file_signature_rejection PASSED [ 15%]
tests/api/test_health_api.py::test_health_check_endpoint                 PASSED [ 20%]
tests/unit/test_media_validator.py::test_magic_byte_jpeg_verification     PASSED [ 25%]
tests/unit/test_media_validator.py::test_magic_byte_png_verification      PASSED [ 30%]
tests/unit/test_media_validator.py::test_magic_byte_mp4_verification      PASSED [ 35%]
tests/unit/test_media_validator.py::test_magic_byte_rejection_of_disguised_executable PASSED [ 40%]
tests/unit/test_media_validator.py::test_truncated_header_rejection      PASSED [ 45%]
tests/unit/test_pca_compression.py::test_pca_insufficient_samples_rejection PASSED [ 50%]
tests/unit/test_pca_compression.py::test_pca_fit_and_compress_d4         PASSED [ 55%]
tests/unit/test_pca_compression.py::test_pca_fit_and_compress_d8         PASSED [ 60%]
tests/unit/test_pca_compression.py::test_pca_invalid_target_dimension    PASSED [ 65%]
tests/unit/test_quantum_engine.py::test_angle_embedding_mapping          PASSED [ 70%]
tests/unit/test_quantum_engine.py::test_quantum_circuit_execution_4_qubits PASSED [ 75%]
tests/unit/test_quantum_engine.py::test_quantum_circuit_execution_8_qubits PASSED [ 80%]
tests/unit/test_quantum_engine.py::test_quantum_invalid_dimension_rejection PASSED [ 85%]
tests/unit/test_repo_structure.py::test_mandatory_foundation_files_exist  PASSED [ 90%]
tests/unit/test_repo_structure.py::test_modular_directories_exist         PASSED [ 95%]
tests/unit/test_repo_structure.py::test_traceability_matrix_exists       PASSED [100%]

======================= 20 passed in 9.92s =======================
```

### 4.2 Live Pipeline Telemetry Summary

| Input Media | Execution Mode | Extracted ViT Shape | Compressed Latent Shape | Variance Retained | Quantum Observables $\langle Z_i \rangle$ | Total Latency | Result |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `sample.jpg` | Native $d=4$ | `[1, 768]` | `[1, 4]` | 86.46% | `[-0.54751, 0.04537, -0.24511, -0.05303]` | 1,294 ms | **PASS** |
| `sample.jpg` | Native $d=8$ | `[1, 768]` | `[1, 8]` | 94.09% | `[-0.21798, -0.00891, ..., 0.12567]` | 1,392 ms | **PASS** |
| `sample.jpg` | Projected 512, $d=4$ | `[1, 512]` | `[1, 4]` | 86.34% | `[-0.33845, 0.04024, -0.12899, -0.00793]` | 1,293 ms | **PASS** |
| `sample.mp4` | 16-frame Video, $d=4$ | `[16, 768] -> [1, 768]` | `[1, 4]` | 86.46% | `[-0.41462, 0.07647, -0.28425, -0.15354]` | 1,725 ms | **PASS** |

---

## 5. Deployment & Demonstration Status

Both the backend and frontend are actively running on the host machine:
- **FastAPI Backend Server:** Running on `http://127.0.0.1:8000` (Health check and Swagger UI operational).
- **Next.js Frontend Server:** Running on `http://localhost:3000` (`/` and `/analyze` operational).
- **Public Demonstration Automation:** [`scripts/start-tunnel.ps1`](file:///C:/Users/Dell/.gemini/antigravity/scratch/q-veritas/scripts/start-tunnel.ps1) is configured to launch an ephemeral, zero-cost Cloudflare HTTPS tunnel for external professors and evaluators without port forwarding or static IP requirements.

---

## 6. Long-Term 8-Week Research Roadmap

With the prototype verification gate (Phase 0–9) 100% completed, the project is positioned for its academic research expansion:
- **Weeks 1–2 (Data Scaling):** Ingest larger academic benchmark datasets (FaceForensics++, DeepFake Detection Challenge) to establish ground-truth anomaly distributions.
- **Weeks 3–4 (Quantum Architecture Exploration):** Benchmark alternative quantum ansatzes (QAOA-inspired circuits, Tree Tensor Networks) against the default StronglyEntanglingLayers.
- **Weeks 5–6 (QPU Hardware Integration):** Transition from PennyLane `default.qubit` simulation to genuine cloud-based quantum processors (IBM Quantum via Qiskit or Amazon Braket).
- **Weeks 7–8 (Academic Publication):** Compile rigorous comparative studies quantifying whether multi-qubit entanglement exhibits statistical divergence in detecting synthetic generative artifacts compared to classical SVM/RBF baselines.
