# Q-Veritas — Milestone 1: Architecture, Database & Quantum Integration Audit Report

**Document Identifier:** QV-M1-AUDIT-001  
**Audit Date:** November 12, 2026  
**Baseline Commit:** `42771f3` (Security hardening & BFF sanitization)  
**Status Taxonomy:** `VERIFIED` | `FAILED` | `BLOCKED` | `NOT TESTED`  
**Scope:** Independent source-level architecture, database persistence, and quantum integration audit. No implementation changes were performed in this milestone.

---

## 1. Executive Summary

Project Q-Veritas has a functioning, tested FastAPI + Next.js hybrid classical-quantum media forensics pipeline running locally with **79/79 passing tests** (last verified November 9, 2026). However, the Milestone 1 audit confirms three critical architectural gaps relative to production-grade research platform requirements:

1. **Zero Database Persistence:** No database driver, ODM/ORM, connection manager, or persistence layer exists anywhere in the backend or frontend. Analysis history is stored only in browser `localStorage` (`frontend/context/HistoryContext.tsx`), and experiment reports/manifests are written as flat JSON/Markdown files on disk.
2. **Simulator-Only Quantum Execution:** PennyLane (`default.qubit`) and Qiskit Aer (`AerSimulator`) run exclusively as CPU statevector simulators. Zero real quantum hardware (QPU) integration exists (no IBM Quantum, IonQ, Rigetti, or AWS Braket clients or credentials).
3. **API-Key-Only Authentication:** The backend enforces `X-API-Key` / `Authorization: Bearer` header checks (`backend/core/security.py`) with a single shared master key (`[REDACTED]`). There are no user accounts, passwords, JWTs, sessions, or role-based access control.

---

## 2. Component-by-Component Audit Matrix

| Component | Audit Status | Implementation & Verification Evidence | Gaps / Notes |
|---|---|---|---|
| **ViT-B/16 Feature Extraction** | `VERIFIED` | `backend/services/vision/vit_extractor.py` — PyTorch Vision Transformer B/16 singleton extracting 768-dim `[CLS]` embeddings (with optional 512-dim projection). | Operational on CPU/GPU via `detect_hardware()`. |
| **PCA & Feature Normalization** | `VERIFIED` | `backend/services/compression/pca_reducer.py` — Fitted artifacts in `artifacts/pca/pca_vit_d4.joblib`, `d8.joblib`, and `p512` variants; `tests/unit/test_pca_compression.py` (4 passed). | Fitted on synthetic/reference embeddings; awaits real corpus refitting. |
| **Supervised Image Classifier** | `VERIFIED` | `backend/services/classifiers/image_classifier.py`, `artifacts/classifiers/vit_b16_supervised_head_1.0.0.joblib`; `tests/unit/test_image_classifier.py` (3 passed). | Logistic regression head on ViT features; scientifically evaluated on $N=6$ synthetic test samples only. |
| **Uncertainty Calibrator** | `VERIFIED` | `backend/services/classifiers/uncertainty_calibrator.py`; `tests/unit/test_uncertainty_calibrator.py` (2 passed). | Validation-based threshold optimization; emits `INSUFFICIENT_VALIDATION_EVIDENCE` when $N_{\text{val}} < 15$. |
| **BiGRU Temporal Video Model** | `VERIFIED` | `backend/services/video_forensics/temporal_model.py`, `temporal_analyzer.py`, `artifacts/classifiers/bigru_temporal_sequence_v1.pt`; `tests/unit/test_temporal_model.py` (4 passed). | Architecture and masking verified; checkpoint initialized from untrained/random weights (no real video deepfake training corpus on disk). |
| **PennyLane Quantum Engine** | `VERIFIED` | `backend/services/quantum/pennylane_engine.py`, `quantum/circuits/vqc.py`, `quantum/encoders/angle_encoder.py`, `quantum/measurements/pauli_z.py`; `tests/unit/test_quantum_engine.py` (4 passed). | CPU `default.qubit` statevector simulator; VQC weights fixed at initialization (`seed=42`, reservoir/feature-map mode for inference). |
| **Qiskit Aer Integration** | `VERIFIED` | `backend/services/benchmarks/quantum_classical_benchmark.py`; `tests/unit/test_quantum_classical_benchmark.py` (4 passed). Installed: `qiskit 2.6.2`, `qiskit-aer 0.18.2`. | Used in comparative benchmark suite only, not in primary `/api/v1/analyze` inference path. |
| **Real Quantum Hardware (QPU)** | `BLOCKED` | No QPU client packages (`qiskit-ibm-runtime`, `amazon-braket-sdk`, etc.) in `requirements.txt`; no QPU credentials or runtime adapters in `backend/`. | Blocked on external cloud QPU account/credentials and potential paid compute access. |
| **FastAPI Gateway & Routes** | `VERIFIED` | `backend/main.py`, `backend/api/routes/{health,analyze,datasets,experiments}.py`; API tests passing. | Bounded `ThreadPoolExecutor` (`max_workers=2`), `asyncio.Semaphore`, SlowAPI rate limiting, and global sanitized exception handlers. |
| **Next.js BFF Proxy Routes** | `VERIFIED` | 10 route handlers under `frontend/app/api/` (`analyze`, `analyze/video`, `datasets/*`, `experiments/*`, `health`). | Hardened in commit `42771f3`: server-side API key injection, Content-Type enforcement (`415`), query param validation, sanitized error responses. |
| **Authentication & Users** | `VERIFIED` (API Key) / `NOT TESTED` (Users) | `backend/core/security.py` implements `verify_api_key_constant_time()` and `require_api_key()`. `backend/models/` is empty. | No user registration, login, JWT/session management, or per-user ownership. |
| **Database & Persistence** | `FAILED` (Missing) | `requirements.txt` contains zero database drivers (`motor`, `pymongo`, `beanie`, `sqlalchemy`, `redis`). `backend/core/config.py` has no `MONGODB_URI`. `frontend/context/HistoryContext.tsx` uses `localStorage`. | Critical gap: all analysis results are ephemeral to the browser session. |

---

## 3. Detailed Findings

### 3.1 Database & Persistence Audit
- **Backend Configuration:** `backend/core/config.py` defines `Settings` with server binding, CORS allowlists, `API_KEY`, rate limits, upload constraints, and `FORCE_CPU`. There are no database URIs, connection pools, or repository modules.
- **Data Models:** `backend/models/` is completely empty.
- **Current Storage Locations:**
  - **Analysis History:** Stored exclusively in client-side `localStorage` under key `qv-analysis-history` (`frontend/context/HistoryContext.tsx`). Clearing browser storage or switching devices permanently erases history.
  - **Experiment Reports:** Exported as JSON and Markdown files to `docs/reports/exp-*.json` and `.md` via `backend/services/reporting/experiment_reporter.py`.
  - **Datasets:** Manifests stored as JSON files under `data/datasets/<name>/<version>/manifest.json` (`backend/services/dataset/dataset_manager.py`).
  - **Model Artifacts:** Stored on local disk under `artifacts/pca/` and `artifacts/classifiers/`.
  - **Uploaded Media:** Staged ephemerally in `tmp/qv_scratch/` via `backend/services/media/validator.py` and deleted in `finally:` blocks via `cleanup_staged_file()`.

### 3.2 Security & Secrets Audit
- **API Key Handling:** `backend/core/config.py` specifies a default development key (`[REDACTED]`) and explicitly rejects it in `validate_production_security()` when `ENVIRONMENT == "production"`.
- **Constant-Time Verification:** `backend/core/security.py` uses `secrets.compare_digest` for `X-API-Key` and `Authorization: Bearer` headers.
- **BFF Isolation:** All 10 Next.js BFF routes inject the API key server-side; client bundles contain zero privileged keys (`tests/security/test_bundle_secrets.py`).

### 3.3 Quantum & Scientific Transparency Audit
- **Simulator Determinism:** PennyLane `default.qubit` and Qiskit `AerSimulator(statevector)` run deterministically on CPU.
- **No Fabricated Quantum Advantage:** The codebase and documentation explicitly classify inference-time VQC execution as a fixed-weight quantum reservoir/feature-map (`seed=42`) alongside classical baselines. Trainable parameter-shift VQC (`backend/services/benchmarks/` / quantum modules) is isolated to controlled experiments.

---

## 4. Recommended Next Milestone

1. **Implement MongoDB Persistence Layer:** Add `motor` and `beanie` to `requirements.txt`, configure `MONGODB_URI` and database lifecycle in `backend/main.py`, and implement the 8-collection schema defined in `docs/DATABASE_ARCHITECTURE.md`.
2. **Implement User Authentication & Ownership:** Add user accounts, password hashing, and JWT/session management so `analyses`, `experiments`, and `audit_logs` are scoped to authenticated researchers.
3. **Defer Paid QPU Hardware Integration:** Keep quantum execution on local simulators unless institutional IBM Quantum / IonQ credentials are explicitly provisioned and approved.
