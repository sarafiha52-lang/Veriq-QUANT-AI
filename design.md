# PROJECT Q-VERITAS: SCIENTIFIC METHODOLOGY, SYSTEM DESIGN & USER EXPERIENCE
**Document Identifier:** QV-DESIGN-001  
**Version:** 1.0.0 (Foundation Milestone)  
**Status:** Approved for Implementation  
**Audience:** Research Engineers, CV/QML Specialists, Frontend/API Architects  

---

## 1. Scientific Research Methodology & Theoretical Framework

### 1.1 The Core Scientific Hypothesis
The fundamental premise of Project Q-Veritas is to investigate whether non-linear Hilbert space mappings via parameterized quantum circuits (Variational Quantum Circuits, or VQCs) can expose subtle microstructural anomalies and feature correlations in synthetic media that linear or classical non-linear manifolds fail to isolate efficiently.

```
+----------------------------------------------------------------------------------------------------+
|                                    SCIENTIFIC CAUTION NOTICE                                       |
| The client's ambition to observe multi-qubit quantum correlations superior to classical vision is   |
| a formal RESEARCH HYPOTHESIS, not an established scientific fact. Q-Veritas provides an empirical   |
| testbed to validate or refute this hypothesis under controlled, reproducible conditions.           |
| Claims of quantum advantage or definitive deepfake detection superiority must never be made        |
| without peer-reviewed empirical evidence and fair classical baseline comparisons.                  |
+----------------------------------------------------------------------------------------------------+
```

### 1.2 Mathematical Formulation of the Hybrid Pipeline

The end-to-end transformation is formalized as a composite mapping $\mathcal{M}: \mathcal{X} \to \mathbb{R}^N$:

$$\mathcal{M} = \mathcal{E}_{\text{quantum}} \circ \mathcal{U}_{\text{VQC}} \circ \mathcal{C}_{\text{compress}} \circ \mathcal{F}_{\text{ViT}} \circ \mathcal{P}_{\text{media}}$$

1. **Media Ingestion & Pixel Tensorization ($\mathcal{P}_{\text{media}}$):**
   Raw media $X \in \mathbb{R}^{H \times W \times C}$ is transformed to a normalized RGB image tensor $x \in \mathbb{R}^{3 \times 224 \times 224}$ matching ImageNet channel statistics ($\mu = [0.485, 0.456, 0.406]$, $\sigma = [0.229, 0.224, 0.225]$).

2. **Vision Transformer Feature Extraction ($\mathcal{F}_{\text{ViT}}$):**
   The image tensor is partitioned into non-overlapping patches of dimension $P \times P$ ($16 \times 16$). For a $224 \times 224$ input, the number of patches is:
   $$M = \frac{H \times W}{P^2} = \frac{224 \times 224}{16 \times 16} = 196$$
   Each patch is linearly projected into a $D=768$ dimensional embedding space, prepended with a learnable class token $[\text{CLS}]$, and augmented with 1D learned position embeddings $E_{\text{pos}} \in \mathbb{R}^{(M+1) \times D}$:
   $$z_0 = [x_{\text{class}}; x_p^1 E; x_p^2 E; \dots; x_p^M E] + E_{\text{pos}}$$
   After traversal through $L=12$ Transformer encoder blocks (each comprising Multi-Head Self-Attention and MLP blocks with LayerNorm), the output feature vector $f \in \mathbb{R}^{768}$ is extracted directly from the $[\text{CLS}]$ position at layer $L$:
   $$f = \text{LayerNorm}(z_L^0) \in \mathbb{R}^{768}$$

3. **Feature Dimensionality Compression ($\mathcal{C}_{\text{compress}}$):**
   Because physical and simulated quantum registers are constrained in qubit count ($N \in \{4, 8\}$), the 768-dimensional feature vector must be compressed without losing salient variance:
   $$z = \mathcal{C}(f) \in \mathbb{R}^d, \quad d \in \{4, 8\}$$
   Using Principal Component Analysis (PCA) parameterized by an orthonormal projection matrix $W_d \in \mathbb{R}^{768 \times d}$ and reference mean $\mu_{\text{ref}} \in \mathbb{R}^{768}$:
   $$z = (f - \mu_{\text{ref}}) W_d$$

4. **Quantum Angle Encoding ($\mathcal{E}_{\text{quantum}}$):**
   The compressed coordinates $z = [z_1, z_2, \dots, z_d]^T$ are mapped to physical rotation angles $\theta \in [-\pi, \pi]^d$:
   $$\theta_i = 2 \cdot \arctan(z_i) \quad \text{or} \quad \theta_i = \pi \cdot \tanh(z_i)$$
   The quantum state $|0\rangle^{\otimes d}$ is initialized and transformed via single-qubit rotations:
   $$|\psi_0\rangle = \bigotimes_{i=1}^d R_Y(\theta_i) |0\rangle_i$$

5. **Variational Quantum Circuit Evolution ($\mathcal{U}_{\text{VQC}}$):**
   The parameterized unitary operator $U(\boldsymbol{\phi})$ acts on $|\psi_0\rangle$ across $L_Q$ variational layers, alternating parameterized rotation gates $R(\alpha, \beta, \gamma) = R_Z(\gamma) R_Y(\beta) R_Z(\alpha)$ with entangling CNOT operations:
   $$|\psi_{\text{final}}\rangle = U(\boldsymbol{\phi}) |\psi_0\rangle = \left( \prod_{l=1}^{L_Q} U_{\text{ent}} U_{\text{rot}}(\boldsymbol{\phi}_l) \right) |\psi_0\rangle$$

6. **Quantum Measurement Extraction:**
   Expectation values of the Pauli-Z operator are evaluated for each individual qubit $i$:
   $$\langle Z_i \rangle = \langle \psi_{\text{final}} | Z_i | \psi_{\text{final}} \rangle \in [-1.0, +1.0]$$
   Generating the scientific quantum measurement vector $\mathbf{m} = [\langle Z_0 \rangle, \langle Z_1 \rangle, \dots, \langle Z_{d-1} \rangle]^T \in [-1.0, +1.0]^d$.

---

## 2. Classical Vision Layer Specification

### 2.1 Model Architecture & Weight Lineage
- **Selected Architecture:** `torchvision.models.vit_b_16` (Pretrained on ImageNet-1K with `ViT_B_16_Weights.IMAGENET1K_V1` or `DEFAULT`).
- **Feature Extraction Invariant:** The feature vector is tapped directly from the output of the final encoder LayerNorm, immediately prior to the classification head (`heads.head`).
- **True Dimensionality:** $D_{\text{native}} = 768$.

### 2.2 Reconciliation of the 512-Dimensional Ambiguity
Source Document 1 (PRD) references "compress 512-dimension vectors", whereas standard ViT-B/16 exposes 768 dimensions. Source Document 2 mandates that 768 dimensions must never be falsely relabeled as 512.

**Architectural Reconciliation Protocol:**
1. **Primary Research Path (Direct Compression):**
   The native 768-dimensional representation is passed directly into the fitted PCA layer configured to reduce from 768 to $d=4$ or $d=8$. This preserves maximal variance and eliminates arbitrary intermediate bottlenecks.
2. **Documented Projection Path (PRD Compliance Mode):**
   For explicit validation against legacy 512-dimensional requirements, an optional deterministic linear projection module (`backend/services/vision/projection.py`) is implemented:
   $$f_{512} = W_{\text{proj}} f_{768} + b_{\text{proj}} \in \mathbb{R}^{512}$$
   where $W_{\text{proj}}$ is either an orthogonal projection matrix or an intermediate PCA transform ($768 \to 512$).
3. **Transparency Rule:** The system logs and API responses must explicitly state the active dimensionality pathway:
   `{"native_dim": 768, "intermediate_dim": 512, "compressed_dim": 4, "projection_applied": true/false}`.

### 2.3 Evaluation Mode & Gradient Isolation
During feature extraction, the model must execute under strict inference constraints:
```python
model.eval()
with torch.no_grad():
    features = model._process_seeds(images) # Extraction prior to linear classifier
```
This guarantees that no backward computation graph is retained in RAM, preventing memory leaks during long-running server sessions.

---

## 3. Dimensionality Compression Layer (PCA / Autoencoder)

### 3.1 Strict Anti-Leakage & Deterministic Fitting Protocol
A common flaw in rudimentary prototypes is calling `PCA.fit_transform()` on a single uploaded sample ($N=1$). In linear algebra, covariance matrices computed on a single sample have zero variance, yielding undefined or trivial zero eigenvectors.

**Q-Veritas Invariant & Dataset Provenance:**
- **Baseline Calibration Corpus:** Baseline PCA models are fitted on an approved 128-sample algorithmic calibration corpus (`data/reference/`, generated via `scripts/fit_pca.py`). Each serialized artifact is accompanied by a companion `.meta.json` documenting exact parameters, sample counts, and an explicit disclaimer that baseline variance ($86.46\%$ for $d=4$, $94.09\%$ for $d=8$) represents synthetic manifold calibration rather than empirical natural media distribution bounds.
- **Natural Media Fitting Script (`scripts/fit_pca_natural.py`):** For legitimate external natural-image reference datasets (e.g., FaceForensics++ or Celeb-DF splits), a dedicated fitting pipeline isolates the training split, computes component standard deviations, and serializes artifacts with full provenance metadata.
- Pre-fitted artifacts:
  1. `artifacts/pca/pca_vit_d4.joblib` (Target dimension $d=4$, native 768)
  2. `artifacts/pca/pca_vit_d8.joblib` (Target dimension $d=8$, native 768)
  3. `artifacts/pca/pca_vit_p512_d4.joblib` (Target dimension $d=4$, 512-projected)
  4. `artifacts/pca/pca_vit_p512_d8.joblib` (Target dimension $d=8$, 512-projected)
- At inference time, the backend loads the pre-fitted artifact and calls strictly `transform(X)`:
  ```python
  # CORRECT: Deterministic inference projection
  compressed_features = fitted_pca.transform(features_768)
  # Assert tensor shape invariants
  assert compressed_features.shape == (batch_size, target_dim)
  ```

### 3.2 Dimensionality Reduction Target Verification
The output tensor dimensions must evaluate exactly to:
- When $d=4$: `torch.Size([batch_size, 4])` or `numpy.ndarray` shape `(batch_size, 4)`.
- When $d=8$: `torch.Size([batch_size, 8])` or `numpy.ndarray` shape `(batch_size, 8)`.

### 3.3 Optional Trainable Autoencoder Network
For non-linear manifold research, an optional symmetric bottleneck Autoencoder is specified:
- **Encoder:** `Linear(768, 256) -> LeakyReLU(0.2) -> Linear(256, 64) -> LeakyReLU(0.2) -> Linear(64, d)`
- **Decoder:** `Linear(d, 64) -> LeakyReLU(0.2) -> Linear(64, 256) -> LeakyReLU(0.2) -> Linear(256, 768)`
- **Loss:** $\mathcal{L}_{\text{recon}} = \| f - \hat{f} \|_2^2 + \lambda \| f - \hat{f} \|_1$
- The reconstruction error $\| f - \hat{f} \|_2$ provides an auxiliary quantitative metric for microstructural anomaly detection.

---

## 4. Quantum Computing Engine Specification

### 4.1 Quantum Machine Learning Framework
Q-Veritas utilizes **PennyLane** as the primary quantum simulation engine, with simulator backends managed through clean abstraction interfaces:
- Default: `pennylane.device("default.qubit", wires=qubits)` (Exact statevector simulation).
- Integration Backend: `pennylane.device("qiskit.aer", wires=qubits)` (Configured when Qiskit Aer is available and compatible).

### 4.2 Circuit Architecture (Variational Quantum Circuit)

```
        ┌──────────────┐ ┌───────────────────────────┐      ┌───┐
|0⟩ ────┤ RY(arctan z0)├─┤ R(α0, β0, γ0) ├──■────────┼───■──┤ Z ├─── ⟨Z0⟩
        └──────────────┘ └───────────────┘  │        │   │  └───┘
        ┌──────────────┐ ┌──────────────────┼────────┼───┼──┌───┐
|0⟩ ────┤ RY(arctan z1)├─┤ R(α1, β1, γ1) ├──┼──■─────┼───■──┤ Z ├─── ⟨Z1⟩
        └──────────────┘ └───────────────┘  │  │     │      └───┘
        ┌──────────────┐ ┌──────────────────┼──┼─────┼──────┌───┐
|0⟩ ────┤ RY(arctan z2)├─┤ R(α2, β2, γ2) ──■──┼──■──┼──────┤ Z ├─── ⟨Z2⟩
        └──────────────┘ └───────────────┘     │  │  │      └───┘
        ┌──────────────┐ ┌─────────────────────┼──┼──┼──────┌───┐
|0⟩ ────┤ RY(arctan z3)├─┤ R(α3, β3, γ3) ──────■──┼──■──────┤ Z ├─── ⟨Z3⟩
        └──────────────┘ └───────────────┘        │         └───┘
```

1. **State Preparation (Angle Embedding & Saturation Mitigation):**
   Raw PCA features $z_i$ exhibit substantial eigenvalue dispersion ($\lambda_0 \gg 1$), resulting in coordinate magnitudes $|z| > 5$. Under uncalibrated arctan encoding $\theta_i = 2 \arctan(z_i)$, the gradient $\frac{d\theta}{dz} = \frac{2}{1 + z^2}$ decays rapidly below $0.013$, causing extreme coordinates ($z \approx 12$) to compress against the flat asymptotic boundary $|\theta| \approx \pi$.
   
   **Calibrated Standardized Encoding:**
   Q-Veritas implements reference manifold standardization using component standard deviations $\sigma_i = \sqrt{\lambda_i}$:
   $$\tilde{z}_i = \frac{z_i}{\sigma_i}, \quad \theta_i = 2 \arctan(\tilde{z}_i) = 2 \arctan\left(\frac{z_i}{\sigma_i}\right) \in [-\pi, \pi]$$
   This standardization distributes coordinates into standard normal dynamic ranges ($\tilde{z} \in [-3, 3]$), preventing angle saturation near $\pm \pi$. Evaluated with respect to the identical raw input variable $z$, the sensitivity ratio $R(z) = \frac{\sigma(1+z^2)}{\sigma^2+z^2}$ yields genuine sensitivity gains of up to **$3.85\times$** for outlier components (e.g., from $0.0262$ to $0.1009$ at $z=-8.67, \sigma=5.12$) while maintaining quantum rotation angles within the responsive interior $[-0.87\pi, 0.87\pi]$. (Note: Earlier unnormalized comparisons between $d\theta/d\tilde{z}$ and $d\theta/dz$ omitted the $1/\sigma$ chain-rule factor, erroneously reporting 19.7x; rigorous single-variable calculus confirms the true gain is $3.85\times$).
2. **Entangling Block:**
   To explore multi-qubit correlations, entangling CNOT gates are applied in a circular or linear ladder topology:
   $$\text{CNOT}(q_i, q_{(i+1) \pmod N}) \quad \forall i \in \{0, \dots, N-1\}$$
3. **Variational Rotation Layers:**
   Each wire undergoes parameterizable rotations $R_X, R_Y, R_Z$ parameterized by trainable weight tensors $\mathbf{W} \in \mathbb{R}^{L \times N \times 3}$.
4. **Observables & Measurements:**
   Individual expectation values:
   $$\mathcal{O} = [\langle Z_0 \rangle, \langle Z_1 \rangle, \dots, \langle Z_{N-1} \rangle]$$
   Joint correlation observables:
   $$\mathcal{O}_{ij} = \langle Z_i \otimes Z_j \rangle - \langle Z_i \rangle \langle Z_j \rangle$$

### 4.3 Reproducibility & Determinism
To satisfy academic scrutiny, quantum parameter initialization seeds must be strictly configurable via `config.QUANTUM_SEED` (default: `42`). Running the identical input media through the pipeline twice must produce identical expectation values up to floating-point machine precision ($10^{-7}$).

---

## 5. Experimental Methodology & Classical Baselines

### 5.1 Fair Scientific Comparison Framework
To evaluate whether quantum representations offer meaningful discriminative power, the system implements a strict parallel classical baseline:

| Feature Representation | Dimension | Classifier / Metric Head | Evaluation Space |
| :--- | :--- | :--- | :--- |
| **Classical Raw ViT** | 768 | Linear SVM / Logistic Regression | Classical Euclidean $\mathbb{R}^{768}$ |
| **Classical PCA Baseline** | 4 or 8 | Classical RBF-Kernel SVM | Classical Latent $\mathbb{R}^d$ |
| **Classical Autoencoder** | 4 or 8 | Classical MLP Classifier | Classical Bottleneck $\mathbb{R}^d$ |
| **Hybrid Quantum (Q-Veritas)** | 4 or 8 | VQC Pauli-Z Expectation Mapping | Quantum Hilbert Space $\mathbb{C}^{2^N}$ |

### 5.2 Research Status Labeling
In accordance with academic integrity guidelines:
- If labelled datasets are present: Accuracy, Precision, Recall, F1-score, and ROC-AUC are evaluated strictly on held-out test splits.
- If labelled datasets are absent (exploratory prototype phase): Outputs are labeled strictly as:
  `"EXPLORATORY RESEARCH MEASUREMENT - HYPOTHESIS UNDER INVESTIGATION"`.
- Fabricated accuracy metrics or artificial "99.8% Fake" badges are strictly forbidden.

---

## 6. Video Ingestion & Temporal Analysis Methodology

### 6.1 MP4 Decoding & Keyframe Extraction Protocol
1. **Container Demuxing:** The video file (`.mp4`) is parsed using OpenCV (`cv2.VideoCapture`).
2. **Video Metadata Extraction:** Frame rate (FPS), total frame count, duration, and resolution are verified.
3. **Sampling Strategy (Uniform Temporal Stride):**
   To balance computational complexity with temporal coverage:
   $$K = \min(\text{MAX\_FRAMES}, \text{total\_frames}), \quad \text{stride} = \left\lfloor \frac{\text{total\_frames}}{K} \right\rfloor$$
   where `MAX_FRAMES = 16` for prototype execution.
4. **Per-Frame Processing:**
   Each sampled frame is preprocessed and passed through the classical ViT extractor:
   $$\mathbf{F}_{\text{video}} = [f_1, f_2, \dots, f_K]^T \in \mathbb{R}^{K \times 768}$$
5. **Frame-Level Aggregation Reality & Limitations:**
   - **Mean Feature Pooling:** $\bar{f} = \frac{1}{K} \sum_{k=1}^K f_k \in \mathbb{R}^{768}$
   - **Explicit Limitation Disclosure:** The current implementation performs **frame-level mean feature pooling**. It evaluates static feature alignment with the reference manifold and does **NOT** incorporate temporal recurrent networks (LSTM/GRU), 3D spatiotemporal convolutions, optical flow vectors, or temporal attention transformers. It must not be presented as inter-frame deepfake flicker detection.

---

## 7. Frontend User Experience & Scientific Interface Design

### 7.1 Visual Design Philosophy
The user interface is designed for university faculty, CS researchers, and peer reviewers. It adopts an ultra-clean, data-dense, minimalist aesthetic reminiscent of modern academic journals and scientific instrumentation (e.g., CERN, NASA, arXiv).

- **Color Palette:** Clinical Monochromatic & Slate
  - Primary Background: `#0B0F17` (Deep Obsidian Slate)
  - Surface Card Background: `#111827` (Muted Charcoal)
  - Border Lines: `#1F2937` (Subtle Gridlines)
  - Text Primary: `#F9FAFB` (High Contrast White)
  - Text Secondary: `#9CA3AF` (Muted Technical Gray)
  - Accent Color: `#38BDF8` (Precision Cyan for quantum expectation values)
- **Typography:**
  - Monospace: `JetBrains Mono` / `Fira Code` for tensor shapes, dimension tags, and vectors.
  - Sans-Serif: `Inter` for clean reading hierarchy.
- **Prohibited UI Elements:**
  - Neon gradients, generic "glowing AI brain" icons, decorative spinning spheres, and fake live counters.

### 7.2 Primary Dashboard Views

```
+---------------------------------------------------------------------------------------------------------+
| [Q-VERITAS]  Academic Quantum Media Authentication Platform               [Status: CONNECTED (CPU)]     |
+---------------------------------------------------------------------------------------------------------+
| [Overview]  [Media Analysis]  [Feature Extraction]  [Compression]  [Quantum Analytics]  [System]        |
+---------------------------------------------------------------------------------------------------------+
|                                                                                                         |
|  +---------------------------------------+  +--------------------------------------------------------+  |
|  | RESEARCH INGESTION ZONE               |  | ACTIVE PIPELINE TELEMETRY                              |  |
|  | Drag & Drop Media (.png, .jpg, .mp4)  |  | Target Qubit Count: 4 wires (d = 4)                    |  |
|  | Max Size: 20 MB | Target: [ d=4 | d=8 ]|  | Classical Extractor: ViT-B/16 (768 native dim)         |  |
|  | [ Select File ]  [ Run Analysis ]     |  | PCA Manifold: pre-fitted (Ref Corpus v1.0, N=128)      |  |
|  +---------------------------------------+  | VQC Ansatz: StronglyEntanglingLayers (L=2)             |  |
|                                             +--------------------------------------------------------+  |
|                                                                                                         |
|  +---------------------------------------------------------------------------------------------------+  |
|  | QUANTUM EXPECTATION SPECTRUM ⟨Z_i⟩                                                                |  |
|  |                                                                                                   |  |
|  |  +1.0 |      [+0.74]                                                  [+0.82]                     |  |
|  |       |      |#####|                                                  |#####|                     |  |
|  |   0.0 |------|-----|-------------------|-----|------------------------|-----|-------------------  |  |
|  |       |                        |#####|                                                            |  |
|  |  -1.0 |                        [-0.38]                                                            |  |
|  |          Wire 0 (⟨Z0⟩)        Wire 1 (⟨Z1⟩)        Wire 2 (⟨Z2⟩)        Wire 3 (⟨Z3⟩)             |  |
|  +---------------------------------------------------------------------------------------------------+  |
|                                                                                                         |
|  +-------------------------------------------+  +----------------------------------------------------+  |
|  | COMPRESSED LATENT MANIFOLD (d = 4)         |  | TENSOR EXECUTION TRACE                             |  |
|  | z0: +1.2842                               |  | Ingestion: 224x224x3 (Validated JPEG)              |  |
|  | z1: -0.4912                               |  | ViT Native: torch.Size([1, 768]) in 184ms          |  |
|  | z2: +0.0381                               |  | PCA Reduction: torch.Size([1, 4]) in 2ms           |  |
|  | z3: -0.9120                               |  | Quantum Simulation: 4 expectation values in 8ms    |  |
|  +-------------------------------------------+  +----------------------------------------------------+  |
+---------------------------------------------------------------------------------------------------------+
```

---

## 8. Backend API Design & Endpoint Contracts

The FastAPI backend exposes a clean, strongly-typed RESTful interface documented via interactive Swagger UI at `/docs`.

### 8.1 API Endpoints Specification

#### 1. System Health & Hardware Diagnostics
- **Method / Path:** `GET /api/v1/health`
- **Description:** Returns real-time service health, hardware compute devices, and active model checkpoints.
- **Response Schema (`HealthResponse`):**
  ```json
  {
    "status": "healthy",
    "timestamp": "2026-11-05T01:50:00Z",
    "version": "1.0.0",
    "environment": "development",
    "hardware": {
      "device": "cpu",
      "cuda_available": false,
      "torch_threads": 8
    },
    "artifacts": {
      "pca_d4_loaded": true,
      "pca_d8_loaded": true,
      "vit_model_cached": true
    }
  }
  ```

#### 2. Media Analysis Orchestrator
- **Method / Path:** `POST /api/v1/analyze`
- **Content-Type:** `multipart/form-data`
- **Request Parameters:**
  - `file`: Media binary (`.png`, `.jpg`, `.jpeg`, `.mp4`).
  - `target_dimension`: Integer enum `4` or `8` (default: `4`).
  - `apply_512_projection`: Boolean flag (default: `false`).
- **Response Schema (`AnalysisResult`):**
  ```json
  {
    "analysis_id": "qv-f7b9c1d2-e3a4-4b5c-8d9e-1f2a3b4c5d6e",
    "media_metadata": {
      "filename": "sample_eval.jpg",
      "mime_type": "image/jpeg",
      "file_size_bytes": 1048576,
      "dimensions": [1024, 1024],
      "media_type": "image"
    },
    "classical_vision": {
      "model": "vit_b_16",
      "native_feature_dim": 768,
      "extracted_shape": [1, 768],
      "l2_norm": 27.712,
      "projection_applied": false,
      "intermediate_dim": null,
      "feature_summary": {
        "mean": 0.0124,
        "std": 0.3812,
        "min": -2.418,
        "max": 3.109
      }
    },
    "compression": {
      "method": "PCA",
      "target_dim": 4,
      "compressed_shape": [1, 4],
      "latent_vector": [1.2842, -0.4912, 0.0381, -0.9120],
      "variance_explained_ratio": [0.342, 0.218, 0.145, 0.098],
      "cumulative_variance": 0.803
    },
    "quantum_analytics": {
      "simulator_backend": "default.qubit",
      "qubit_count": 4,
      "ansatz": "StronglyEntanglingLayers",
      "layers": 2,
      "measurement_observables": ["Z0", "Z1", "Z2", "Z3"],
      "expectation_values": [0.7412, -0.3819, 0.1105, 0.8241],
      "state_purity": 1.0,
      "execution_time_ms": 7.42
    },
    "scientific_evaluation": {
      "classification_label": "EXPLORATORY_RESEARCH_RECORD",
      "reference_distance_mahalanobis": 2.14,
      "anomaly_score_normalized": 0.32,
      "baseline_comparison": {
        "classical_rbf_score": 0.29,
        "quantum_divergence_delta": 0.03
      },
      "disclaimer": "Experimental hypothesis testing. Results do not constitute certified deepfake proof."
    },
    "execution_timings_ms": {
      "validation": 1.2,
      "ingestion": 14.5,
      "vit_extraction": 182.1,
      "pca_compression": 1.8,
      "quantum_circuit": 7.4,
      "total": 207.0
    }
  }
  ```

#### 3. Asynchronous Analysis Status (Polling Support)
- **Method / Path:** `GET /api/v1/analyze/{analysis_id}`
- **Description:** Returns the execution status of long-running video analyses (`QUEUED`, `PROCESSING`, `COMPLETED`, `FAILED`).
