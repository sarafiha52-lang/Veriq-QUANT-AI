# Q-Veritas — Route Design Specification

**Document Identifier:** QV-ROUTE-SPEC-001  
**Date:** November 12, 2026  

---

## 1. Overview Dashboard (`/`)
- **Structure (Executed strictly in 5 parts):**
  - **A. Welcome Hero:** Restrained liquid hero with headline, research description, direct analysis CTA, and `QuantumHeroVisual`.
  - **B. KPI Row:** 5 compact metric cards (Total Analyses, Images, Videos, Experiments, Registered Datasets) wired to real backend records.
  - **C. Research Pipeline:** Horizontal 5-stage interactive flow (`Media Input` → `ViT Feature Extraction` → `PCA` → `VQC Simulator` → `Result`).
  - **D. Activity & Analytics:** Balanced two-column grid pairing the recent analysis activity table with the media type breakdown bar.
  - **E. System Status:** 5 distinct cards explicitly separating FastAPI Gateway, MongoDB Persistence, PennyLane Simulator, Qiskit Aer Simulator, and Physical QPU (`NOT CONFIGURED`).

## 2. Image Forensics Workspace (`/analyze`)
- **Main Column (7 cols):** Drag-and-drop dropzone supporting JPEG/PNG (up to 20 MB), file preview, dimensions, SHA-256 hash, $d=4 / d=8$ register selector, and optional $768 \to 512$ projection bypass.
- **Secondary Column (5 cols):** Execution timeline tracking real pipeline stages, verdict badge (`REAL`, `FAKE`, `EXPLORATORY`), confidence, Mahalanobis distance, and PennyLane expectation bar chart.

## 3. Video Forensics Workspace (`/analyze/video`)
- **Main Workspace:** MP4 sequence upload (up to 50 MB), video preview player, inter-frame cosine divergence timeline $\Delta(t) = 1 - \cos(f_t, f_{t-1})$, and extracted keyframe sequence grid.
- **Diagnostics:** BiGRU sequence classifier metrics with clear disclosure that checkpoint weights are architecturally verified but untrained on real video deepfakes.

## 4. Analysis History (`/history`)
- **Ledger:** Comprehensive research audit table with filename, UUID, media type, register dimension, Mahalanobis distance, anomaly score, and verdict.
- **Truthful Indicators:** Prominent `LOCAL BROWSER FALLBACK (UNPERSISTED)` badge displayed when MongoDB is disconnected.
- **Interactions:** Real-time search, media filter, sorting, pagination, and deletion dialog.

## 5. Quantum Workstation (`/quantum`)
- **Visual Design:** Dark technical workstation with 4/8-qubit circuit topology wire diagram.
- **Execution Separation:** PennyLane `default.qubit` (Active), Qiskit Aer (Benchmark), and Real QPU Hardware (`UNAVAILABLE / NOT CONFIGURED`).
- **Live Action:** Direct live simulator benchmark runner executing against `/api/experiments/benchmark`.

## 6. Model Comparison (`/comparison`)
- **Comparison Matrix:** Head-to-head empirical evaluation across identical latent partitions comparing Logistic Regression, SVC, MLP, Random Forest, PennyLane VQC, and Qiskit Aer.

## 7. Experiments Lab (`/experiments`)
- **Capabilities:** Supervised vision head training, validation uncertainty calibration, and cross-dataset domain shift evaluation.

## 8. Datasets Explorer (`/datasets`)
- **Corpus Registry:** Academic benchmark registry (FaceForensics++, Celeb-DF v2, DFDC, GenImage) with anti-leakage partition splits and cryptographic SHA-256 manifests.

## 9. Model Registry (`/models`)
- **Artifact Tracking:** Specifications for ViT-B/16, PCA reducers ($d=4, d=8$), Supervised Head v1.0.0, PennyLane VQC, and BiGRU temporal sequence model.

## 10. Forensic Research Reports (`/report/[id]`)
- **Certificate of Analysis:** Standardized `QV-EVIDENCE-V1` research dossier layout with raw verified JSON payload export and print stylesheet.

## 11. Settings & Researcher Profile (`/settings`)
- **Configuration & Security:** Researcher profile inspection, HttpOnly cookie session management, theme toggle, and BFF API key security status.
