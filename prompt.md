# PROJECT Q-VERITAS: MASTER DEVELOPMENT CONTRACT & PHASE EXECUTION SPECIFICATION
**Document Identifier:** QV-PROMPT-001  
**Version:** 1.0.0 (Foundation Milestone)  
**Status:** Mandatory Engineering Contract  
**Authority:** Principal Software Architect & Lead Systems Engineer  

---

## 1. Project Mission & Scientific Guardrails

### 1.1 Objective
Project Q-Veritas develops an academic-grade research prototype to investigate the efficacy of hybrid classical-quantum machine learning (QML) in detecting synthetic media, deepfakes, and microstructural anomalies. The platform integrates PyTorch Vision Transformers (ViT-B/16), dimensionality compression (PCA), and parameterized Variational Quantum Circuits (PennyLane/Qiskit) into an end-to-end reproducible research system.

### 1.2 Target Audience
- University Computer Science faculty and researchers (Stanford, MIT, Harvard, etc.).
- Quantum Machine Learning laboratories.
- Peer reviewers and technical evaluators.

### 1.3 Scientific Non-Negotiables
1. **Hypothesis vs Proven Fact:** The extraction of multi-qubit correlations to outperform classical deep learning is a scientific research hypothesis, NOT an established truth. No claims of quantum supremacy or guaranteed deepfake detection may be published without empirical, peer-reviewed, reproducible experimental proof.
2. **No Data Fabrication:** Under no circumstances shall mock expectation values, simulated accuracy percentages, or fake benchmark charts be generated. All metrics displayed in logs, APIs, or the UI must originate from actual deterministic calculations and quantum simulations.
3. **Transparent Dimensionality:** The native feature vector width from torchvision `vit_b_16` is 768 dimensions. It must NEVER be reported as 512 without executing an explicit, documented projection layer.
4. **Calibrated Quantum Encoding:** Continuous feature angles must be standardized against reference PCA eigenvalues ($\theta_i = 2\arctan(z_i / \sigma_i)$) to prevent edge saturation.
5. **Provenance Transparency:** Synthetic calibration datasets must be explicitly labeled as calibration data and never used to assert natural media classification accuracy.
6. **Video Aggregation Boundary:** Video processing must be accurately disclosed as frame-level mean feature pooling rather than temporal deepfake sequence modeling.

---

## 2. Universal Engineering Rules & Operating Policies

1. **Analyze Before Modifying:** Never alter an existing file without inspecting its complete context and dependencies.
2. **Preserve Working Implementations:** Refactoring must maintain backwards compatibility and documented interfaces. Never delete working logic without an architect-approved justification.
3. **Strict Separation of Concerns:**
   - Frontend: Presentation, data visualization, client-side validation.
   - Backend: API routing, schema enforcement, orchestration, security controls.
   - Scientific Services: Pure mathematical algorithms, tensor processing, quantum simulation.
4. **Typed Contracts Everywhere:**
   - Python: Strict Pydantic v2 schemas and type annotations throughout.
   - TypeScript: Strict interfaces mirrored directly from backend schemas. Zero use of `any` without architectural waiver.
5. **No Blind Dependency Invocations:** Dependencies must be tested and pinned with exact minor versions.
6. **Zero-Secret Commitment:** Never commit passwords, tokens, API keys, or private tunnels to Git.
7. **Empirical Verification Required:** Never claim a test has passed or a phase is complete without providing genuine captured terminal execution logs.

---

## 3. Comprehensive Phase-by-Phase Roadmap & Acceptance Gates

```
+---------+     +---------+     +---------+     +---------+     +---------+
| Phase 0 | --> | Phase 1 | --> | Phase 2 | --> | Phase 3 | --> | Phase 4 |
| Found'n |     | Environ |     | Ingest  |     | Vision  |     | Compress|
+---------+     +---------+     +---------+     +---------+     +---------+
                                                                     │
+---------+     +---------+     +---------+     +---------+          │
| Phase 8 | <-- | Phase 7 | <-- | Phase 6 | <-- | Phase 5 | <────────┘
| UI Dash |     | FastAPI |     | Hybrid  |     | Quantum |
+---------+     +---------+     +---------+     +---------+
     │
     ▼
+---------+     +---------+     +---------+
| Phase 9 | --> | Phase 10| --> | Phase 11|
| Testing |     | $0 Demo |     | 8-Wk Rdm|
+---------+     +---------+     +---------+
```

### PHASE 0: Repository Audit & Foundation Architecture (Immediate)
- **Scope:** Inspect source documents, audit system environment, document contradictions, create four foundation files (`structure.md`, `design.md`, `prompt.md`, `security.md`), and build `REQUIREMENTS_TRACEABILITY.md`.
- **Exit Criteria:** All 4 foundation files exist; requirements matrix covers 100% of client requirements; architectural contradictions resolved and approved.

### PHASE 1: Reproducible Environment & Repository Structure
- **Scope:** Establish Python 3.10/3.11 virtual environment, initialize Node.js frontend workspace, configure `.gitignore`, `.env.example`, and pin exact `requirements.txt`.
- **Exit Criteria:** Clean environment builds; `import torch`, `import pennylane`, and `import fastapi` execute with zero errors; hardware detector identifies CPU/GPU accurately.

### PHASE 2: Media Ingestion & Validation Subsystem
- **Scope:** Image loader (.png, .jpg, .jpeg) with Pillow; video decoder (.mp4) with OpenCV keyframe stride; file signature validation; ephemeral UUID storage.
- **Exit Criteria:** Malformed/oversized files fail gracefully with HTTP 422/400; valid images produce tensor shape `[1, 3, 224, 224]`; video keyframes extracted reliably.

### PHASE 3: Classical Vision Feature Extraction
- **Scope:** Integrate pre-trained `torchvision.models.vit_b_16`; implement `eval()` mode with `torch.no_grad()`; extract 768-dim `[CLS]` embedding; provide optional explicit 768->512 linear projection.
- **Exit Criteria:** Real sample image extracts verified tensor shape `torch.Size([1, 768])`; true dimension documented and confirmed via terminal logs.

### PHASE 4: Dimensionality Compression Layer (PCA / Autoencoder)
- **Scope:** Scikit-learn PCA pipeline; pre-fit PCA models on reference dataset ($N \ge 100$); serialize `pca_vit_d4.joblib` and `pca_vit_d8.joblib`; implement inference `.transform()`; implement optional symmetric Autoencoder.
- **Exit Criteria:** Output shapes verified as exactly `[batch_size, 4]` and `[batch_size, 8]`; no PCA fitting on single inference samples; dimension checks enforced.

### PHASE 5: Quantum Computing Engine (PennyLane & Qiskit)
- **Scope:** Feature angle embedding ($\theta_i = 2 \arctan z_i$); Parameterized VQC ansatz (`StronglyEntanglingLayers`); Pauli-Z expectation measurements $\langle Z_i \rangle$; deterministic seed management.
- **Exit Criteria:** Circuit executes on PennyLane `default.qubit` simulator; produces genuine expectation values within $[-1.0, +1.0]^d$; verified via Pytest.

### PHASE 6: End-to-End Hybrid Orchestration Pipeline
- **Scope:** Interconnect Ingestion -> Vision -> Compression -> Quantum -> Measurement -> Scientific Statistical Analysis.
- **Exit Criteria:** Single image traverses complete pipeline; end-to-end execution completes with genuine metrics and captured execution trace; zero mock fallbacks.

### PHASE 7: FastAPI Backend & Schema Gateway
- **Scope:** REST endpoints (`GET /api/v1/health`, `POST /api/v1/analyze`, `GET /api/v1/analyze/{id}`); Pydantic v2 schemas; SlowAPI rate limiting; CORS middleware; Swagger `/docs`.
- **Exit Criteria:** FastAPI server boots locally; Swagger UI serves valid OpenAPI specs; POST `/api/v1/analyze` accepts media and returns validated `AnalysisResult`.

### PHASE 8: Academic Research Dashboard (Next.js & Shadcn/UI)
- **Scope:** Clinical, high-density scientific UI; Overview, Media Analysis, Feature Extraction, Compression, Quantum Analytics, System Status; Recharts expectation value charts.
- **Exit Criteria:** Fully responsive, accessible frontend; live integration with backend API; zero mock metrics or fake counters.

### PHASE 9: Rigorous Testing, Benchmarking & Limitations Documentation
- **Scope:** Unit test suite (Pytest); API integration tests; classical baseline comparisons; documentation of research boundaries in `KNOWN_LIMITATIONS.md`.
- **Exit Criteria:** Test suite passes 100%; test execution logs recorded in `TEST_REPORT.md`.

### PHASE 10: Zero-Cost Public Demonstration Deployment
- **Scope:** Frontend deployed to Netlify Free Tier; Backend hosted locally on Windows workstation; Cloudflare Quick Tunnel exposes backend via HTTPS; startup/teardown PowerShell automation scripts.
- **Exit Criteria:** Public evaluator can access Netlify URL, upload an image, and receive genuine quantum analytics via the Cloudflare tunnel with $0 expenditure.

### PHASE 11: Long-Term Eight-Week Research Roadmap
- **Scope:** Roadmap continuity following the 3-day demonstration prototype; dataset acquisition; multi-qubit entanglement optimization; investigating Solidity/blockchain requirements.
- **Exit Criteria:** Comprehensive research transition documentation delivered.

---

## 4. Multi-Agent Coordination Protocol

To ensure parallel development proceeds without code collisions or architectural drift:

| Agent Role | Subsystem Domain | Primary Responsibilities | Strict File Ownership Boundaries |
| :--- | :--- | :--- | :--- |
| **Lead Architect** | Overall System | Architecture, Foundation Files, Traceability, Coordination | `structure.md`, `design.md`, `prompt.md`, `security.md`, `docs/*` |
| **Agent 1: Vision & Compression** | CV & ML Core | Ingestion, ViT-B/16, PCA reduction, Autoencoder | `backend/services/media/*`, `backend/services/vision/*`, `backend/services/compression/*`, `artifacts/pca/*` |
| **Agent 2: Quantum Engineer** | QML & Simulation | PennyLane circuits, angle embeddings, VQC ansatz, observables | `quantum/*`, `backend/services/quantum/*` |
| **Agent 3: Backend Engineer** | API & Gateway | FastAPI routes, schemas, middleware, security, rate limiting | `backend/api/*`, `backend/core/*`, `backend/schemas/*`, `backend/main.py` |
| **Agent 4: Frontend Engineer** | Academic UI | Next.js App router, Tailwind styling, Recharts visualizers | `frontend/*` |

### 4.1 Integration Invariants
1. **Interface First:** No agent may write implementation code without first conforming to shared Pydantic schemas (`backend/schemas/`) and TypeScript definitions (`frontend/types/`).
2. **Merge Verification:** After merging cross-subsystem contributions, the Lead Architect must execute `pytest` across all test suites to verify end-to-end regression integrity.

---

## 5. Definition of Done (DoD)

A milestone or phase is strictly defined as **COMPLETE** if and only if:
1. **Working Code:** Functional code exists in the designated directory and adheres to linting and style standards.
2. **Automated Tests:** Comprehensive unit and integration tests exist and execute with 100% pass rate.
3. **Traceability:** The requirement is mapped in `docs/REQUIREMENTS_TRACEABILITY.md` with status updated to `Tested`.
4. **Terminal Evidence:** Verifiable terminal output logs are captured and committed to `docs/TEST_REPORT.md` or `docs/PROJECT_PROGRESS.md`.
5. **No Regressions:** Full system integration executes without breaking pre-existing modules.
6. **Documentation Updated:** Technical documentation, API schemas, and known limitations reflect current implementation state.
