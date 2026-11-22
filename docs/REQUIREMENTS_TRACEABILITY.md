# PROJECT Q-VERITAS: REQUIREMENTS TRACEABILITY MATRIX (RTM)
**Document Identifier:** QV-RTM-001  
**Version:** 3.0.0 (Final Pre-Deployment Verification Milestone)  
**Status:** Independently Verified & Hardened  
**Last Updated:** 2026-11-05 (Pre-Deployment Audit Passed — 50/50 Tests Passing)  

---

## 1. Traceability Methodology & Status Codes

This matrix links every functional, scientific, technical, and operational requirement from the client source documents to its implementation module, development phase, verification test case, and verified status.

**Status Legend:**
- `Not Started`: Requirement cataloged and assigned; implementation not yet begun.
- `In Progress`: Active implementation or configuration underway.
- `Implemented`: Functional code written and committed to designated module.
- `Tested`: Validated via automated test suites with captured terminal logs.
- `Deferred`: Postponed to subsequent research roadmap phases (e.g., Weeks 5–8) with documented rationale.

---

## 2. Requirements Traceability Table

| Req ID | Requirement Description | Source Document | Priority | Implementation Location | Planned Phase | Verification Test Case | Current Status | Notes & Unresolved Item Resolution |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **REQ-001** | Professional private repository organization without "code khichdi". Modular directories. | Doc 1 (PRD Sec 3.3) & Doc 2 (Sec 1) | High | Root repository layout, `frontend/`, `backend/`, `quantum/`, `docs/` | Phase 0–1 | `tests/unit/test_repo_structure.py` | **Tested** | Layout defined in `structure.md`. Verified via `test_repo_structure.py` (3/3 passed). |
| **REQ-002** | Pinned dependencies with exact tested versions (PyTorch, NumPy, SciPy, etc.). | Doc 2 (Sec 1) | High | `requirements.txt`, `frontend/package.json` | Phase 1 | Clean virtualenv installation test | **Tested** | Pinned dependencies installed in `.venv`. All core modules imported. |
| **REQ-003** | Image data ingestion supporting `.png`, `.jpg`, and `.jpeg` formats. | Doc 1 (Sec 3.1) & Doc 2 (Sec 2) | High | `backend/services/media/image_loader.py` | Phase 2 | `tests/unit/test_media_validator.py` | **Tested** | Magic byte validation, RGB normalization, bicubic interpolation verified. |
| **REQ-004** | Video decoding and frame extraction for `.mp4` format. | Doc 1 (Sec 3.1) & Doc 2 (Sec 2) | High | `backend/services/media/video_decoder.py` | Phase 2 | `tests/api/test_security_api.py::test_video_processing_pipeline` | **Tested** | Uniform 16-frame sampling & mean feature pooling verified. Documented limitation: frame-level aggregation only. |
| **REQ-005** | Input validation, MIME verification, dimension checks, and error handling for corrupt files. | Doc 2 (Sec 2) & Master Sec 3 | High | `backend/services/media/validator.py` | Phase 2 | `tests/unit/test_media_validator.py` | **Tested** | Magic byte checks passed (JPEG, PNG, MP4). Executable PE rejection verified. |
| **REQ-006** | Pretrained Vision Transformer (`torchvision.models.vit_b_16`) classical feature extraction. | Doc 1 (Sec 2) & Doc 2 (Sec 2) | High | `backend/services/vision/vit_extractor.py` | Phase 3 | `test_pipeline.py` | **Tested** | Verified `[batch_size, 768]` output on CPU. Model runs in eval() mode. |
| **REQ-007** | Document actual feature-vector width (768 vs 512 reconciliation); never label 768 as 512. | Doc 2 (Sec 2 & 7) & Master Sec 2 | High | `backend/services/vision/vit_extractor.py` & `projection.py` | Phase 3 | `test_pipeline.py --project512` | **Tested** | Native 768 preserved; explicit 768->512 linear projection tested (`[1, 512]`). |
| **REQ-008** | CPU execution required for prototype, with dynamic GPU/CUDA detection. | Master Sec 3.D & 5 (Phase 3) | High | `backend/core/hardware.py` | Phase 1 | `tests/api/test_health_api.py` | **Tested** | Auto-detects Intel UHD / Quadro T2000, runs CPU baseline seamlessly. |
| **REQ-009** | Feature dimensionality reduction to target dimension exactly $d = 4$ or $d = 8$. | Doc 1 (Sec 2) & Doc 2 (Sec 3) | High | `backend/services/compression/pca_reducer.py` | Phase 4 | `tests/unit/test_pca_compression.py` | **Tested** | Output shapes strictly verified as `[1, 4]` and `[1, 8]`. |
| **REQ-010** | Fit PCA ONLY on training/reference dataset; save fitted artifact (`.joblib`); reuse during inference. | Doc 2 (Sec 3) & Master Sec 2 | High | `scripts/fit_pca.py`, `artifacts/pca/*.joblib`, `scripts/fit_pca_natural.py` | Phase 4 | `tests/unit/test_pca_provenance.py` | **Tested** | Pre-fitted on 128 synthetic calibration samples; companion `.meta.json` records generated. Natural fitting script created. |
| **REQ-011** | Handle insufficient sample counts and invalid dimensions explicitly; never fabricate PCA values. | Doc 2 (Sec 3) | High | `backend/services/compression/pca_reducer.py` | Phase 4 | `tests/unit/test_pca_compression.py` | **Tested** | Verified rejection when $N < d$ and target dimension is invalid. |
| **REQ-012** | Optional trainable symmetric Autoencoder network ($768 \to 64 \to d$). | Doc 1 (Sec 2) & Doc 2 (Sec 3) | Medium | `backend/services/compression/autoencoder.py` | Phase 4 | Module implementation | **Implemented** | PyTorch Autoencoder providing reconstruction loss for microstructural anomaly analysis. |
| **REQ-013** | PennyLane Quantum Intelligence Core for parameterized Variational Quantum Circuits (VQC). | Doc 1 (Sec 2) & Master Sec 5 | High | `backend/services/quantum/pennylane_engine.py` | Phase 5 | `tests/unit/test_quantum_engine.py` | **Tested** | Verified on PennyLane `default.qubit` simulator. |
| **REQ-014** | Quantum Angle/Superposition Embedding mapping features to rotation angles $\theta_i$. | Doc 1 (Sec 2) & Master Sec 5 | High | `quantum/encoders/angle_encoder.py` | Phase 5 | `tests/unit/test_quantum_calibrated_encoder.py` | **Tested** | Calibrated standardization ($\theta_i = 2\arctan(z_i/\sigma_i)$) implemented and tested. Rigorous same-variable derivative ratio $R(z) = \sigma(1+z^2)/(\sigma^2+z^2)$ verified. |
| **REQ-015** | Multi-qubit entanglement circuit with parameterized rotation gates (VQC ansatz). | Doc 1 (Sec 2) & Master Sec 5 | High | `quantum/circuits/vqc.py` | Phase 5 | `tests/unit/test_quantum_engine.py` | **Tested** | StronglyEntanglingLayers circular CNOT topology executed for 4 and 8 qubits. |
| **REQ-016** | Quantum expectation value measurements on Pauli-Z observables ($\langle Z_i \rangle$). | Doc 1 (Sec 3.1) & Master Sec 3.D | High | `quantum/measurements/pauli_z.py` | Phase 5 | `tests/unit/test_quantum_engine.py` | **Tested** | Pauli-Z measurements verified strictly within $[-1.0, 1.0]$. |
| **REQ-017** | Qiskit simulator backend integration where compatible. | Doc 1 (Sec 2) & Master Sec 3.B | Medium | `quantum/simulators/qiskit_backend.py` | Phase 5 | Adapter architecture | **Deferred** | Optional fallback active; Qiskit Aer installation planned for Phase 10 post-prototype. |
| **REQ-018** | Complete hybrid orchestration pipeline (Media $\to$ Vision $\to$ PCA $\to$ Quantum $\to$ Result). | Master Sec 5 (Phase 6) | High | `backend/pipelines/hybrid_pipeline.py` | Phase 6 | `test_pipeline.py` | **Tested** | Verified with both image and video files. End-to-end execution in ~1.3s. |
| **REQ-019** | Classical baseline comparison & avoidance of unproven quantum advantage claims. | Master Sec 1 & 2 | High | `backend/services/reporting/report_generator.py` | Phase 6 | `test_pipeline.py` | **Tested** | RBF-SVM distance baseline computed. Disclaimers enforced. |
| **REQ-020** | FastAPI REST API backend with Swagger documentation (`/docs`). | Doc 1 (Sec 3.2) & Master Sec 5 | High | `backend/main.py`, `backend/api/routes/*` | Phase 7 | `tests/api/test_analyze_api.py` | **Tested** | Endpoints `/health` and `/analyze` return valid schema (HTTP 200 OK). |
| **REQ-021** | Security hardening: API Key Auth, Rate limiting (SlowAPI), Concurrency Semaphore, Timeouts, Ephemeral Cleanup, CORS, BFF Proxy. | Master Sec 3 (security.md) | High | `backend/core/security.py`, `backend/api/middleware/*`, `frontend/app/api/*` | Phase 7 | `tests/api/test_security_api.py`, `tests/api/test_cors_production.py`, `tests/api/test_concurrency_timeout_safety.py`, `tests/security/test_bundle_secrets.py` | **Tested** | 20 security & concurrency tests passing. Zero client bundle secret leakage verified. Bounded ThreadPool worker lifecycle enforced. |
| **REQ-022** | Academic Research Dashboard built with Next.js, TypeScript, Tailwind, and Shadcn/UI. | Doc 1 (Sec 3.1) & Master Sec 5 | High | `frontend/app/*`, `frontend/components/*` | Phase 8 | `npm run build` | **Tested** | Production build successful (`✓ Generating static pages (5/5)`). BFF proxy `/api/analyze` routes securely. |
| **REQ-023** | Real-time data visualization of quantum expectation values, PCA manifolds, and tensors. | Doc 1 (Sec 3.1) & Master Sec 5 | High | `frontend/components/visualizers/*` | Phase 8 | Visual inspection | **Tested** | Recharts QuantumBarChart and TensorTraceViewer implemented and verified. |
| **REQ-024** | Automated verification script (`test_pipeline.py`) outputting genuine terminal execution logs. | Doc 2 (Sec 4 & 5) | High | `test_pipeline.py` | Phase 9 | `test_pipeline.py` execution | **Tested** | Verified across d=4, d=8, project512, and video inputs. Logs captured in `docs/TEST_REPORT.md`. |
| **REQ-025** | Zero-Cost Public Demonstration Deployment. | Master Sec 5 (Phase 10) | High | `scripts/start-*.ps1`, `docs/LIVE_DEMO_DEPLOYMENT.md` | Phase 10 | Script verification | **Implemented** | Automation scripts for local backend and Cloudflare tunnel ready; deployment deferred pending explicit approval. |
| **REQ-026** | Comprehensive Research Documentation and Academic Presentation. | Master Sec 5 (Phase 11) | High | `structure.md`, `design.md`, `prompt.md`, `security.md` | Phase 0–11 | Document review | **Implemented** | All 4 foundation files and progress registers populated. |
| **REQ-027** | Long-term 8-week research roadmap execution. | Doc 1 (Sec 4) & Master Sec 5 (Phase 11) | Medium | `docs/research/*` | Weeks 1–8 | Research milestones | **Deferred** | Staged for post-prototype multi-qubit benchmarking and dataset scaling. |
