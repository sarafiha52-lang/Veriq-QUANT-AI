# PROJECT Q-VERITAS: ASSUMPTIONS & OPEN QUESTIONS REGISTER
**Document Identifier:** QV-QUEST-001  
**Version:** 1.0.0 (Foundation Milestone)  
**Status:** Active Architectural Decisions  

---

## 1. Resolved Ambiguities & Technical Decisions

| ID | Issue Description | Source Document Ambiguity | Architectural Resolution | Resolution Status |
| :--- | :--- | :--- | :--- | :--- |
| **RES-001** | ViT-B/16 Feature Dimensionality (768 vs 512) | PRD Sec 2 cites 512 dimensions; standard ViT-B/16 outputs 768 before linear head. | **Resolved:** Native 768-dim extracted directly from LayerNorm without distortion. An optional explicit linear projection ($768 \to 512$) is provided to satisfy legacy PRD checks. Shape is explicitly logged. | **RESOLVED** |
| **RES-002** | PCA Fitting on Single Uploaded Sample | Standard PCA requires $N > d$ samples to calculate covariance; single uploaded sample ($N=1$) has zero variance. | **Resolved:** PCA models are pre-fitted on a reference dataset ($N \ge 100$) and saved as `.joblib` artifacts. At inference, only `.transform()` is executed. | **RESOLVED** |
| **RES-003** | Target Compression Dimensions ($d=4, d=8$) | Discrepancy on whether both or either dimension is required. | **Resolved:** Both $d=4$ and $d=8$ are implemented, saved as separate artifacts (`pca_vit_d4.joblib`, `pca_vit_d8.joblib`), and selectable via API parameters. | **RESOLVED** |
| **RES-004** | Quantum Circuit Simulation Backends | PRD cites both PennyLane and Qiskit. | **Resolved:** PennyLane is the primary QML engine with `default.qubit` simulator. A Qiskit simulator adapter is provided when compatible. | **RESOLVED** |
| **RES-005** | Public Demo Hosting Model ($0 Cost) | Requirement for public demonstration without paid cloud infrastructure or GCP billing. | **Resolved:** Next.js deployed on Netlify Free; FastAPI backend running locally on developer Windows workstation, exposed via Cloudflare Quick Tunnel. | **RESOLVED** |

---

## 2. Open Questions & Deferred Scope Register

| ID | Area | Open Question / Ambiguity | Impact on 3-Day Prototype | Recommended Action / Resolution Path | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **OPN-001** | Blockchain | What specific purpose do the "secure Solidity access structures" mentioned in PRD Weeks 5–6 serve? Is it for media hash notarization, API access control, or tokenized evaluation? | Zero impact on 3-Day prototype. | Document interface contract in Phase 11; request formal client clarification before writing any EVM/Solidity code. | **DEFERRED (Phase 11)** |
| **OPN-002** | Datasets | Does the client provide an approved proprietary dataset of authentic vs deepfake videos, or should standard academic reference datasets (e.g. FF++, Celeb-DF) be utilized for Week 5 model training? | Prototype uses reference corpus for PCA fitting and exploratory measurements. | In the 3-day prototype, use an academic reference image set. Request client dataset specification for Week 5 model tuning. | **OPEN** |
| **OPN-003** | Autoencoder vs PCA | Should the 3-day demonstration highlight PCA exclusively, or demonstrate the Autoencoder concurrently? | PCA is primary and mathematically verified. Autoencoder is implemented as an auxiliary model. | Implement PCA as the primary default and expose Autoencoder as an advanced toggle in API and frontend. | **RESOLVED** |
