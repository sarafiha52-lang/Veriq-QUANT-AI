# PROJECT Q-VERITAS — DETAILED SCREEN SPECIFICATIONS

**Document Identifier:** QV-SPEC-SCREENS-001  
**Target Platform:** Next.js 14 Responsive Research Workspace  
**Theme Support:** Dual-mode (Light / Dark)  
**Engineering Directive:** Every screen reflects verified backend APIs and realistic scientific capabilities. No fabricated dummy charts or ungrounded claims.

---

## Screen 1: Overview Dashboard (`/`)

### 1.1 Purpose & Role
Provides the operational mission control for the forensics laboratory. Displays real-time hardware status, active pipeline throughput, recent analysis executions, and verified dataset/model readiness.

### 1.2 Layout & Key Components
1. **Hardware & Pipeline Telemetry Bar (Top):**
   - Live hardware status card: Compute Device (`CPU (12 Threads)`), RAM Utilization (`18.2 GB Available / 31.8 GB Total`), PyTorch Version (`2.4.1+cpu`), PennyLane Simulator (`default.qubit`).
   - Active Security Status: BFF Proxy Enabled (`port 3000 -> 8000`), Constant-Time Auth (`Active`), Rate Limiting (`30 req/min`).
2. **Operational Capability Grid (4 Cards):**
   - *ViT-B/16 Feature Extractor:* Status Operational (`[1, 768]` native feature extraction).
   - *PCA Compression Manifolds:* Status Operational (Loaded: `pca_vit_d4.joblib`, `pca_vit_d8.joblib`).
   - *Quantum VQC Ansatz:* Status Operational (2-Layer `StronglyEntanglingLayers`).
   - *Video Decoder:* Status Operational (Frame extraction up to 16 frames; temporal modeling in Phase 4).
3. **Recent Analysis Ledger (Table):**
   - Columns: `Job ID`, `Timestamp`, `Media Name`, `Format`, `Target Dim`, `Mahalanobis Dist`, `Verdict`, `Actions`.
   - Populated from local session storage / server jobs. Provides a 1-click action to open full report.
4. **Quick Launch Workspace Launcher:**
   - Dual action cards routing to `Image Forensics Lab` or `Video Forensics Studio`.

---

## Screen 2: Image Forensics Laboratory (`/analyze/image`)

### 2.1 Purpose & Role
Interactive laboratory for single-image media authentication, spatial artifact inspection, high-dimensional feature extraction, and quantum expectation measurement.

### 2.2 Layout & Key Components
1. **Left Panel (Ingestion & Controls — 38% width):**
   - *Drag-and-Drop Zone:* Accepts `.png`, `.jpg`, `.jpeg` (Max 20 MB). Displays file size, native pixel dimensions ($W \times H$), and color depth.
   - *Image Viewport:* High-resolution viewport supporting pan and zoom (100% to 800%) to inspect pixel grid micro-artifacts.
   - *Execution Configuration:*
     - Quantum Target Dimension: Segmented toggle `[ d=4 Qubits ]` | `[ d=8 Qubits ]`.
     - Intermediate Projection: Toggle `[ Direct 768-Dim ]` | `[ PRD 512-Dim ]`.
   - *Action Trigger:* `Run Quantum Forensics` button with inline spinner and execution duration counter.
2. **Right Panel (Forensic Evidence Dossier — 62% width):**
   - *Executive Verdict Card:*
     - Scientific Status: `EXPLORATORY_RESEARCH_RECORD` (or `AUTHENTIC` / `SYNTHETIC_ANOMALY` based on validated threshold).
     - Normalized Anomaly Score: Dial gauge ($0.00$ to $1.00$).
     - Mahalanobis Distance: Quantitative divergence from reference centroid.
     - Academic Integrity Disclaimer Banner.
   - *Quantum Expectation Spectrum $\langle Z_i \rangle$ (Bar Chart):*
     - Recharts component displaying Pauli-$Z$ observables on statevector.
     - Toggle between Chart View and Accessible Data Table.
     - Displays simulation runtime (e.g. `4.99 ms`).
   - *Latent Feature Coordinates (Table/Badge Array):*
     - Exact values of reduced coordinates $z_0, \dots, z_{d-1}$ with variance explained percentage.
   - *Pipeline Telemetry Waterfall:*
     - Step-by-step breakdown: Image Ingestion $\rightarrow$ ViT-B/16 extraction $\rightarrow$ PCA compression $\rightarrow$ VQC simulation with exact execution timings.
   - *Export Toolbar:* `Export JSON Dossier`, `Print Research PDF`.

---

## Screen 3: Video Forensics Studio (`/analyze/video`)

### 3.1 Purpose & Role
Comprehensive temporal forensics workstation for analyzing deepfake videos, frame-by-frame anomalies, inter-frame flickering, and aggregate video integrity.

### 3.2 Layout & Key Components
1. **Top Section: Video Player & Frame Scrubbing Engine:**
   - HTML5 video player with synchronized frame-scrubber bar.
   - Video metadata: Duration, Frame Rate (FPS), Resolution, Total Extracted Frames (e.g. 16 frames uniformly sampled).
2. **Middle Section: Temporal Consistency Timeline (Line Chart):**
   - X-Axis: Video timestamp / frame index ($t_0 \dots t_{15}$).
   - Y-Axis: Frame Anomaly Score & ViT Feature Drift ($\Delta L_2$ between consecutive frames).
   - Anomaly Spikes: Highlighted markers identifying frames with abnormal facial or texture discontinuities.
3. **Bottom Left: Frame Inspection Grid:**
   - Horizontal thumbnail reel of all sampled frames.
   - Clicking a frame displays its individual ViT feature summary and anomaly score.
4. **Bottom Right: Video-Level Quantum Classification:**
   - Aggregated video embedding vector.
   - Quantum expectation spectrum for aggregate video state.
   - Temporal consistency metric: Variance of frame scores ($\sigma^2_{\text{temporal}}$).
   - Honest scientific disclaimer regarding current frame-pooling vs temporal sequence models.

---

## Screen 4: Analysis History & Audit Ledger (`/history`)

### 4.1 Purpose & Role
Searchable, filterable audit log of all previous media analyses performed in the current research session or persisted in local index.

### 4.2 Layout & Key Components
1. **Filter & Search Toolbar:**
   - Search input by file name, Analysis UUID, or hash.
   - Media Type filter: `All`, `Image`, `Video`.
   - Dimension filter: `All`, `d=4`, `d=8`.
   - Date range selector.
2. **Dense Audit Table:**
   - Columns: `Date/Time`, `Analysis ID`, `File Name`, `Type`, `Resolution`, `Target Dim`, `Mahalanobis Dist`, `Anomaly Score`, `Status`, `Actions`.
   - Row actions: `View Full Dossier`, `Download JSON`, `Delete Record`.
3. **Empty State:**
   - Clean, honest illustration: "No Analysis History Found. Ingest an image or video in the Analysis Lab to generate an audit record."

---

## Screen 5: Forensic Report Dossier (`/report/[id]`)

### 5.1 Purpose & Role
Formal, exportable, citation-ready research dossier for a single analyzed media asset. Suitable for peer review, forensic casework, or experimental archiving.

### 5.2 Layout & Key Components
1. **Report Header:**
   - Unique Research Dossier ID: `QV-2026-XXXX-XXXX`.
   - Timestamp (ISO 8601 UTC).
   - Platform Verification Hash & Git Commit Hash (`3579733`).
2. **Asset Provenance Card:**
   - SHA-256 Digest of uploaded file.
   - Original filename, format, dimensions, file size.
3. **Classical Vision Section:**
   - Model: Vision Transformer `ViT-B/16` (`torchvision.models.vit_b_16`).
   - Native [CLS] token norm, standard deviation, and feature summary.
4. **Dimensionality Reduction Section:**
   - PCA model artifact used (`pca_vit_d4.joblib` or `pca_vit_d8.joblib`).
   - Cumulative explained variance ratio ($86.46\%$).
   - Latent coordinate vector.
5. **Quantum Analytical Section:**
   - Variational circuit schematic / ansatz details.
   - Pauli-$Z$ observable expectations $\langle Z_i \rangle$.
   - Quantum simulation device backend (`default.qubit`).
6. **Scientific Verdict & Risk Assessment:**
   - Formal classification label.
   - Mahalanobis distance relative to synthetic calibration corpus.
   - Mathematical sensitivity derivative $R(z) = \frac{\sigma(1+z^2)}{\sigma^2+z^2}$.
   - Full academic integrity and disclaimer notice.
7. **Action Bar:** `Export as JSON`, `Print / Save as PDF`, `Share Link`.

---

## Screen 6: Research Experiments Laboratory (`/experiments`)

### 6.1 Purpose & Role
Experimental environment for executing batch parameter sweeps, comparing projection configurations, and evaluating quantum circuit depths.

### 6.2 Layout & Key Components
1. **Experiment Registry Table:**
   - List of planned and executed experiments.
   - Columns: `Exp ID`, `Name`, `Dataset Corpus`, `Model Config`, `Circuit Layers`, `Samples Run`, `Date`, `Status`.
2. **Parameter Sweep Configuration Builder:**
   - Select Corpus: `Synthetic Calibration Corpus (128 samples)` | `Custom Uploaded Corpus`.
   - Dimension Sweep: Test $d=2, 4, 8, 16$.
   - VQC Circuit Ansatz: `StronglyEntanglingLayers` vs `BasicEntanglerLayers`.
   - Variational Layers: 1, 2, 4 layers.
3. **Results Comparison Viewer:**
   - Interactive line chart plotting explained variance vs quantum circuit execution time.
   - Reproducibility checklist guaranteeing fixed seed (`QUANTUM_SEED=42`).

---

## Screen 7: Classical vs Quantum Benchmark Comparison (`/comparison`)

### 7.1 Purpose & Role
Transparent head-to-head empirical comparison between classical baseline detectors and quantum variational circuits.

### 7.2 Layout & Key Components
1. **Honest Scientific Methodology Notice:**
   - Prominently states that quantum simulation on classical hardware incurs a simulation overhead and that claims of quantum advantage require physical QPU benchmarks and error mitigation.
2. **Model Comparison Matrix (Table):**
   - Columns: `Model Paradigm`, `Input Dim`, `Latent Dim`, `Learnable Parameters`, `Inference Latency`, `Anomaly Sensitivity`, `Explainability`.
   - Rows:
     - Classical ViT-B/16 + Direct Linear Classifier.
     - Classical ViT-B/16 + PCA + Mahalanobis Distance.
     - Classical ViT-B/16 + PCA + Classical RBF Kernel SVM.
     - Hybrid ViT-B/16 + Calibrated Angle Encoder + PennyLane VQC (Q-Veritas).
3. **Comparative Metric Radar & Scatter Charts:**
   - Latency vs Sensitivity tradeoff scatter plot.
   - Multi-axis radar chart evaluating Dimensional Compression, Noise Resilience, and Microstructural Artifact Sensitivity.

---

## Screen 8: Dataset Explorer & Corpus Provenance (`/datasets`)

### 8.1 Purpose & Role
Allows researchers to inspect reference calibration data, examine distribution metrics, and review dataset provenance.

### 8.2 Layout & Key Components
1. **Corpus Summary Cards:**
   - *Current Active Corpus:* Synthetic Calibration Reference Corpus (128 samples, algorithmic gradient synthesis, $768$-dimensional ViT baseline).
   - *Pending Benchmark Corpus:* Natural Image Forensics Benchmark (FFHQ / CelebA-HQ / FaceForensics++ placeholder).
2. **Corpus Distribution Visualizer:**
   - 2D PCA projection scatter plot showing the reference cluster in latent space ($z_0$ vs $z_1$).
   - Centroid location and covariance matrix eigenvalues.
3. **Sample Gallery:**
   - Thumbnail grid of the 128 calibration reference images (`ref_sample_000.png` $\dots$ `ref_sample_127.png`).
   - Clicking a sample opens its extracted feature profile.

---

## Screen 9: Model Information & Architecture Registry (`/models`)

### 9.1 Purpose & Role
Detailed technical documentation and architecture inspector for all neural networks, projection weights, and quantum circuits utilized in Q-Veritas.

### 9.2 Layout & Key Components
1. **Vision Transformer Specifications:**
   - Architecture: Vision Transformer Base 16 (`ViT-B/16`).
   - Pretrained Weights: ImageNet-1K (`IMAGENET1K_V1`).
   - Patch Size: $16 \times 16$ pixels (196 patches + 1 [CLS] token).
   - Feature Dimension: $768$.
   - LayerNorm Inspection: Final encoder block tapping point.
2. **PCA Projection Artifact Registry:**
   - `pca_vit_d4.joblib` (d=4, input=768, cumulative variance: 86.46%).
   - `pca_vit_d8.joblib` (d=8, input=768, cumulative variance: 92.10%).
   - `pca_vit_p512_d4.joblib` & `pca_vit_p512_d8.joblib` (Intermediate 512 projection variants).
   - Artifact download and checksum verification.
3. **Quantum Circuit Schematic (Interactive Diagram):**
   - Circuit schematic for $n$ qubits showing Angle Embedding gates $R_y(\theta_i)$, parameterized rotation gates $R(\alpha, \beta, \gamma)$, circular CNOT entanglement ladder, and Pauli-$Z$ measurement observables.

---

## Screen 10: System Status, Settings & API Management (`/settings`)

### 10.1 Purpose & Role
Administrative management of hardware backends, server connections, theme preferences, and security configurations.

### 10.2 Layout & Key Components
1. **Appearance & Workspace Preferences:**
   - Theme Toggle: `Light Mode` | `Dark Mode` | `System Sync`.
   - Information Density: `Standard` | `Compact (Lab Mode)`.
2. **Backend & BFF Connection Settings:**
   - Server Proxy Status: Active (`http://127.0.0.1:8000`).
   - API Key Status: Masked display (`qv-********************2026`).
   - Rate Limit Configuration: 30 requests/minute (read-only view from server).
   - Ingestion Size Ceiling: 20 MB max file size.
3. **Hardware Engine Diagnostics:**
   - Interactive `Ping Subsystems` button to test FastAPI, PyTorch ViT, and PennyLane independently.
   - Memory flush / cache clear action.
