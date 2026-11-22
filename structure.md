# PROJECT Q-VERITAS: SYSTEM ARCHITECTURE & REPOSITORY STRUCTURE
**Document Identifier:** QV-ARCH-001  
**Version:** 1.0.0 (Foundation Milestone)  
**Status:** Approved for Implementation  
**Audience:** Principal Architects, Research Engineers, Core Developers  

---

## 1. Executive Summary & Architectural Scope

**Project Q-Veritas** is an academic-grade research platform investigating the use of hybrid classical and quantum machine learning (QML) techniques for detecting synthetic, manipulated, and microstructural anomalies in digital media. The platform bridges classical deep computer vision (Vision Transformers) with parameterized quantum circuits simulated on classical hardware, providing an empirical testbed for evaluating quantum-enhanced feature representations.

This document establishes the authoritative system architecture, module boundaries, data contracts, technology stack, hardware abstraction layers, and directory layout for the Q-Veritas codebase.

---

## 2. End-to-End Media Processing Architecture

The core Q-Veritas processing engine operates as a deterministic, strictly validated sequential pipeline:

```
Media Upload (.png, .jpg, .jpeg, .mp4)
  │
  ▼
[1] Input Validation & Sanitization Layer
  │  ├── Magic byte signature verification
  │  ├── File size & dimensional constraint checks
  │  └── Secure UUID-based ephemeral storage allocation
  │
  ▼
[2] Media Ingestion & Decoding Subsystem
  │  ├── Image: PIL / Torchvision RGB normalization (224x224)
  │  └── Video: OpenCV / PyAV uniform keyframe extraction & stride selection
  │
  ▼
[3] Classical Vision Feature Extractor (PyTorch)
  │  ├── Model: Pretrained Vision Transformer (ViT-B/16)
  │  ├── Patch Extraction: 16x16 patch resolution
  │  ├── Feature Representation: 768-dimensional native [CLS] embedding
  │  ├── Architectural Reconciliation: Optional explicit linear projection (768 -> 512)
  │  └── Evaluation mode (torch.no_grad, deterministic weights)
  │
  ▼
[4] Feature Normalization & Conditioning
  │  └── L2 normalization & LayerNorm conditioning to prevent numerical instability
  │
  ▼
[5] Dimensionality Compression Engine (Scikit-Learn / PyTorch)
  │  ├── Primary: Pre-fitted reference Principal Component Analysis (PCA)
  │  ├── Compression Targets: Exactly d = 4 or d = 8 dimensions
  │  ├── Output Invariant: Tensor shape [batch_size, 4] or [batch_size, 8]
  │  └── Alternative: Trainable symmetric bottleneck Autoencoder (768 -> 64 -> d)
  │
  ▼
[6] Quantum Feature Encoding (PennyLane)
  │  ├── Mapping: Scaled Angle Embedding (θ_i = 2 * arctan(z_i) or min-max mapping to [-π, π])
  │  └── Superposition state preparation across N qubits (N = 4 or 8)
  │
  ▼
[7] Parameterized Variational Quantum Circuit (VQC)
  │  ├── Layer Structure: StronglyEntanglingLayers / BasicEntanglerLayers
  │  ├── Rotation Gates: Arbitrary single-qubit rotations R_X(θ), R_Y(θ), R_Z(θ)
  │  ├── Entanglement Strategy: Circular/linear CNOT ladder generating multi-qubit entanglement
  │  └── Variational Parameters: Reproducible pseudorandom initialization or trained weights
  │
  ▼
[8] Quantum Measurement & State Extraction
  │  ├── Observables: Pauli-Z expectation values ⟨Z_i⟩ for each qubit i ∈ {0, ..., N-1}
  │  ├── Measurement Output: Vector of expectation values in [-1.0, +1.0]^N
  │  └── Correlation Metrics: Multi-qubit joint expectations ⟨Z_i Z_j⟩
  │
  ▼
[9] Classical Scientific Interpretation & Analysis
  │  ├── Mahalanobis / Cosine distance relative to authenticated reference manifold
  │  ├── Microstructural anomaly score derivation
  │  └── Feature reconstruction residual quantification
  │
  ▼
[10] Academic Research Dashboard & Enterprise API Response
     ├── JSON response with full scientific metadata, execution timings, tensor shapes
     └── High-density visualization (Recharts) of expectation values, PCA projections & embeddings
```

---

## 3. Technology Stack & Pinned Dependency Strategy

Every dependency is vetted for compatibility with both modern Python 3.10/3.11 runtimes on Windows and standard modern web runtimes (Node.js 20+).

### 3.1 Backend & Scientific Computing Stack

| Subsystem | Technology | Version Constraint | Justification & Role |
| :--- | :--- | :--- | :--- |
| **Language** | Python | `>=3.10, <3.12` | Optimum compatibility with PyTorch, PennyLane, SciPy, and Qiskit on Windows x64. |
| **API Framework** | FastAPI | `~=0.115.0` | High-throughput asynchronous REST API with automatic OpenAPI/Swagger generation. |
| **Data Validation** | Pydantic | `~=2.9.0` | Strict type enforcement, schema definitions, and request serialization. |
| **ASGI Server** | Uvicorn | `~=0.31.0` | Production-grade ASGI server with standard worker configurations. |
| **Deep Learning** | PyTorch & Torchvision | `~=2.4.0` | Core tensor engine; torchvision provides audited, pre-trained `vit_b_16`. |
| **Classical Vision** | Pillow & OpenCV | `Pillow~=10.4.0`, `opencv-python-headless~=4.10.0` | Safe image decoding, EXIF handling, and video frame extraction without GUI dependencies. |
| **Dimensionality Reduction** | Scikit-Learn | `~=1.5.0` | Robust, mathematically verified PCA implementation with serialization support. |
| **Numerical Computing** | NumPy & SciPy | `numpy~=1.26.4`, `scipy~=1.13.0` | Matrix manipulation, linear algebra, covariance analysis, and statistical tests. |
| **Artifact Persistence** | Joblib | `~=1.4.0` | High-performance serialization of fitted PCA models and reference feature vectors. |
| **Quantum Machine Learning** | PennyLane | `~=0.38.0` | Leading differentiable QML framework supporting hybrid PyTorch autograd integration. |
| **Quantum Simulation** | Qiskit & Qiskit Aer | `qiskit~=1.2.0`, `qiskit-aer~=0.15.0` | Circuit-level simulation and statevector verification (optional execution provider). |
| **Rate Limiting & Security** | SlowAPI & Python-Multipart | `slowapi~=0.1.9`, `python-multipart~=0.0.12` | Token-bucket rate limiting and robust multipart form parsing. |
| **Testing** | Pytest & HTTPX | `pytest~=8.3.0`, `httpx~=0.27.0` | Unit, integration, and asynchronous API testing. |

### 3.2 Frontend & Presentation Stack

| Subsystem | Technology | Version Constraint | Justification & Role |
| :--- | :--- | :--- | :--- |
| **Framework** | Next.js (App Router) | `~=14.2.0` | Modern React framework with server/client component boundaries and SSR. |
| **UI Library** | React & React DOM | `~=18.3.0` | Declarative UI rendering engine. |
| **Type System** | TypeScript | `~=5.5.0` | Strict static typing and interface alignment with backend schemas. |
| **Styling** | Tailwind CSS | `~=3.4.0` | Utility-first CSS supporting clinical academic color palettes (slate/zinc). |
| **Component Kit** | Radix UI / Shadcn UI | Latest compatible | Accessible, unstyled primitives for modals, tabs, dropdowns, and cards. |
| **Visualizations** | Recharts | `~=2.12.0` | High-performance SVG-based charts for quantum expectation values and distributions. |
| **Icons** | Lucide React | `~=0.440.0` | Crisp, consistent iconography for scientific instrumentation. |
| **HTTP Client** | Axios / Native Fetch | Standard | Typed API client with request/response interceptors and progress tracking. |

---

## 4. Repository Structure & Module Architecture

The repository adheres strictly to separation of concerns. Unstructured scripts or mixed-purpose files ("code khichdi") are categorically prohibited.

```
q-veritas/
│
├── frontend/                               # Next.js Academic Research Portal
│   ├── app/                                # App router pages & layouts
│   │   ├── layout.tsx                      # Global layout & scientific shell
│   │   ├── page.tsx                        # Overview & research dashboard
│   │   ├── analyze/page.tsx                # Media upload & interactive analysis
│   │   ├── feature-extraction/page.tsx     # ViT feature tensor inspection
│   │   ├── compression/page.tsx            # PCA d=4 / d=8 comparison views
│   │   ├── quantum-analytics/page.tsx      # VQC expectation values & Bloch sphere
│   │   ├── reports/page.tsx                # Academic audit report generator
│   │   └── system-status/page.tsx          # Real-time backend & simulator health
│   ├── components/                         # Modular React components
│   │   ├── ui/                             # Shadcn primitive components (Card, Button, Tabs, etc.)
│   │   ├── layout/                         # Header, Sidebar, AcademicFooter
│   │   ├── media/                          # MediaUploader, MediaPreview, FrameViewer
│   │   ├── visualizers/                    # QuantumBarChart, PCAScatterPlot, TensorViewer
│   │   └── common/                         # LoadingState, ErrorBoundary, MetricBadge
│   ├── features/                           # Domain-specific client logic
│   ├── hooks/                              # Custom React hooks (useAnalysis, useSystemStatus)
│   ├── lib/                                # Utility functions & API client configuration
│   ├── types/                              # TypeScript types mirrored from backend schemas
│   ├── public/                             # Static assets, reference schemas, branding
│   ├── package.json                        # Frontend dependency declarations
│   └── tsconfig.json                       # Strict TypeScript compiler options
│
├── backend/                                # FastAPI High-Throughput Core
│   ├── api/                                # REST routing layer
│   │   ├── routes/
│   │   │   ├── health.py                   # GET /api/v1/health & system diagnostic
│   │   │   ├── analyze.py                  # POST /api/v1/analyze & async polling
│   │   │   ├── features.py                 # GET /api/v1/features/reference
│   │   │   └── quantum.py                  # POST /api/v1/quantum/simulate
│   │   ├── middleware/
│   │   │   ├── security_headers.py         # OWASP defense headers injection
│   │   │   └── rate_limiter.py             # SlowAPI token-bucket IP rate limiter
│   │   └── dependencies/                   # Dependency injection (auth via require_api_key)
│   ├── core/                               # Central configuration & runtime logging
│   │   ├── config.py                       # Pydantic Settings & environment variables
│   │   ├── security.py                     # API key authentication & constant-time validation
│   │   ├── logging.py                      # Structured logging configuration
│   │   ├── hardware.py                     # Dynamic CPU/GPU hardware detector
│   │   └── exceptions.py                   # Unified exception hierarchy
│   ├── schemas/                            # Pydantic request & response contracts
│   │   ├── media.py                        # MediaMetadata, FrameInfo
│   │   ├── vision.py                       # ViTFeatureResponse, TensorStats
│   │   ├── compression.py                  # PCAResponse, CompressionConfig
│   │   ├── quantum.py                      # QuantumCircuitConfig, ExpectationValues
│   │   └── analysis.py                     # Comprehensive AnalysisResult
│   ├── services/                           # Pure business and scientific logic
│   │   ├── media/
│   │   │   ├── validator.py                # Magic byte & dimension verification
│   │   │   ├── image_loader.py             # PIL preprocessing & normalization
│   │   │   └── video_decoder.py            # OpenCV uniform keyframe extraction
│   │   ├── vision/
│   │   │   ├── vit_extractor.py            # ViT-B/16 inference & feature extraction
│   │   │   └── projection.py               # Explicit 768->512 linear projection
│   │   ├── compression/
│   │   │   ├── pca_reducer.py              # Scikit-learn PCA transformer (d=4, d=8)
│   │   │   └── autoencoder.py              # Trainable PyTorch compression network
│   │   ├── quantum/
│   │   │   ├── pennylane_engine.py         # PennyLane device management & circuits
│   │   │   ├── circuits.py                 # Parameterized ansatzes & entanglers
│   │   │   └── observables.py              # Pauli measurement extraction
│   │   └── reporting/
│   │       └── report_generator.py         # Academic summary & markdown export
│   ├── pipelines/                          # Orchestration workflows
│   │   └── hybrid_pipeline.py              # End-to-end media -> quantum orchestrator
│   └── main.py                             # FastAPI application entrypoint
│
├── quantum/                                # Standalone Research & Circuit Definitions
│   ├── circuits/                           # Parametric variational circuit definitions
│   ├── encoders/                           # Angle, amplitude, and calibrated embeddings
│   ├── measurements/                       # Pauli expectation and correlation utilities
│   ├── simulators/                         # Device backend adapters (default.qubit, qiskit extension)
│   └── experiments/                        # Reproducible QML benchmark scripts
│
├── data/                                   # Managed Reference Data & Sample Assets
│   ├── raw/                                # Untracked local raw media files (gitignored)
│   ├── samples/                            # Documented benign and synthetic test samples
│   ├── reference/                          # Approved reference corpus for PCA fitting (128 synthetic calibration patterns)
│   └── splits/                             # Reproducible train/val/test split manifests
│
├── artifacts/                              # Serialized Scientific Weights & Models
│   ├── pca/                                # Fitted PCA joblib files & companion .meta.json provenance records
│   ├── checkpoints/                        # Model weights & projections
│   ├── experiment_results/                 # Recorded execution logs and JSON metrics
│   └── reports/                            # Generated research analysis summaries
│
├── docs/                                   # Complete Technical & Research Documentation
│   ├── architecture/                       # System design specifications
│   ├── research/                           # PRD source documents & QML hypothesis papers
│   ├── deployment/                         # Live deployment and tunnel configuration
│   ├── REQUIREMENTS_TRACEABILITY.md        # Requirement-to-test matrix
│   ├── INDEPENDENT_VERIFICATION_REPORT.md  # Formal independent verification report
│   ├── POST_AUDIT_CORRECTION_REPORT.md     # Post-audit hardening and remediation report
│   ├── KNOWN_LIMITATIONS.md                # Research boundaries and computational limits
│   └── OPEN_QUESTIONS.md                   # Documented ambiguities and decisions
│
├── scripts/                                # Operational & Automation Scripts
│   ├── fit_pca.py                          # Script to fit PCA on synthetic calibration reference dataset
│   ├── fit_pca_natural.py                  # Script to fit PCA on natural media reference datasets
│   ├── start-backend.ps1                   # Local FastAPI launch script
│   ├── start-tunnel.ps1                    # Cloudflare Quick Tunnel initialization
│   └── stop-demo.ps1                       # Safe teardown of background services
│
├── tests/                                  # Comprehensive Automated Test Suites (38/38 passing)
│   ├── unit/                               # Isolated unit tests for each module
│   │   ├── test_media_validator.py
│   │   ├── test_pca_compression.py
│   │   ├── test_pca_provenance.py
│   │   ├── test_quantum_engine.py
│   │   ├── test_quantum_calibrated_encoder.py
│   │   └── test_repo_structure.py
│   ├── integration/                        # Pipeline integration tests
│   │   ├── test_hybrid_pipeline.py
│   │   └── test_video_workflow.py
│   └── api/                                # Backend HTTP endpoint tests
│       ├── test_health_api.py
│       ├── test_analyze_api.py
│       └── test_security_api.py
│
├── structure.md                            # Technical architecture (this document)
├── design.md                               # Scientific methodology & user experience
├── prompt.md                               # Master development instructions & rules
├── security.md                             # Security threat model & controls
├── requirements.txt                        # Pinned backend Python dependencies
├── .gitignore                              # Comprehensive Git exclusions
├── .env.example                            # Template configuration environment
└── README.md                               # Project onboarding & reproduction guide
```

---

## 5. Hardware Abstraction & Execution Modes

The platform must operate seamlessly across resource-constrained developer hardware and high-performance research clusters.

### 5.1 Hardware Detection & Device Selection
The core backend automatically inspects local compute capabilities at startup via `backend/core/hardware.py`:

```python
import torch

def detect_execution_environment():
    has_cuda = torch.cuda.is_available()
    device_name = torch.cuda.get_device_name(0) if has_cuda else "CPU"
    total_memory_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3) if has_cuda else None
    
    # Invariant: PyTorch must default to CPU unless CUDA is explicitly valid and requested
    device = torch.device("cuda" if has_cuda else "cpu")
    
    return {
        "device": str(device),
        "device_name": device_name,
        "cuda_available": has_cuda,
        "vram_gb": total_memory_gb,
        "torch_threads": torch.get_num_threads()
    }
```

### 5.2 Computational Budgets & Memory Limits
- **CPU Execution (Default Prototype Mode):**
  - ViT-B/16 inference on CPU: ~150ms to 400ms per image.
  - PennyLane `default.qubit` statevector simulation:
    - 4 qubits: $2^4 = 16$ state amplitudes (negligible CPU cost, <5ms).
    - 8 qubits: $2^8 = 256$ state amplitudes (lightweight, ~15ms).
  - Maximum Resident Set Size (RSS): < 1.8 GB RAM.
- **GPU Acceleration (When Available):**
  - Utilizes CUDA for ViT tensor forward pass (`half-precision` or `float32`).
  - Quantum circuits remain on CPU-accelerated statevector engines (PennyLane `default.qubit` or Qiskit Aer CPU) to avoid unnecessary PCIe context switching for small qubit counts ($N \le 8$).

---

## 6. Architecture Diagrams

### 6.1 High-Level System Architecture

```mermaid
flowchart TD
    subgraph ClientLayer ["Academic User Interface (Next.js 14 / TypeScript)"]
        UI_Dash["Research Dashboard"]
        UI_Upload["Media Uploader & Drag-Drop"]
        UI_Charts["Quantum & Feature Visualizers (Recharts)"]
        UI_Status["System Health & Diagnostic Monitor"]
    end

    subgraph GatewayLayer ["API & Ingress Layer (FastAPI)"]
        API_Router["FastAPI Application Gateway (/api/v1)"]
        MW_RateLimit["Rate Limiter (SlowAPI)"]
        MW_Sec["Security Middleware & CORS Filter"]
        Doc_Swagger["OpenAPI Swagger UI (/docs)"]
    end

    subgraph ServiceLayer ["Core Scientific Services"]
        SVC_Media["Media Validator & Frame Ingestion"]
        SVC_Vision["ViT-B/16 Classical Vision Service"]
        SVC_Compress["PCA & Autoencoder Compression"]
        SVC_Quantum["PennyLane Quantum Engine"]
        SVC_Report["Academic Audit Report Generator"]
    end

    subgraph StorageLayer ["Artifacts & Data Stores"]
        ART_PCA["Fitted PCA Models (.joblib)"]
        ART_Ref["Reference Feature Corpus"]
        DIR_Temp["Isolated Ephemeral Storage (UUID)"]
    end

    UI_Upload -->|POST multipart/form-data| API_Router
    UI_Dash -->|GET /api/v1/analyze/{id}| API_Router
    UI_Status -->|GET /api/v1/health| API_Router

    API_Router --> MW_Sec
    MW_Sec --> MW_RateLimit
    MW_RateLimit --> SVC_Media

    SVC_Media --> DIR_Temp
    DIR_Temp --> SVC_Vision
    SVC_Vision --> SVC_Compress
    ART_PCA --> SVC_Compress
    SVC_Compress --> SVC_Quantum
    SVC_Quantum --> SVC_Report
    SVC_Report --> API_Router
```

### 6.2 Classical-to-Quantum Processing Pipeline

```mermaid
sequenceDiagram
    autonumber
    actor Researcher as Academic Researcher
    participant Frontend as Next.js Dashboard
    participant API as FastAPI Ingress
    participant Validator as Media Validator
    participant Vision as ViT-B/16 Extractor
    participant PCA as PCA Compression Engine
    participant Quantum as PennyLane Engine
    participant Analyzer as Statistical Analyzer

    Researcher->>Frontend: Select & Upload Media (Image/Video)
    Frontend->>API: POST /api/v1/analyze (multipart file, target_d=4)
    API->>Validator: Validate Magic Bytes & Constraints
    Validator-->>API: Validated (image/jpeg, 1024x1024)
    
    API->>Vision: Ingest & Preprocess (Resize 224x224, Normalize)
    Note over Vision: PyTorch Eval Mode (vit_b_16)
    Vision-->>API: Native Feature Tensor [1, 768]
    
    API->>PCA: Apply Pre-fitted Reference PCA
    Note over PCA: Transform: z = (x - μ) * W (target_d=4)
    PCA-->>API: Compressed Latent Vector [1, 4]
    
    API->>Quantum: Encode & Execute VQC
    Note over Quantum: Angle Embedding: θ = 2 * arctan(z)<br/>StronglyEntanglingLayers(weights)<br/>Measure Pauli-Z: <Z0>, <Z1>, <Z2>, <Z3>
    Quantum-->>API: Expectation Values [-0.42, +0.81, -0.15, +0.94]
    
    API->>Analyzer: Compute Anomaly & Reference Divergence
    Analyzer-->>API: Full Analysis Artifact & Timings
    API-->>Frontend: HTTP 200 OK (JSON AnalysisResult)
    Frontend-->>Researcher: Render High-Density Academic Visualizations
```

### 6.3 Zero-Cost Public Demonstration Deployment Architecture

```mermaid
flowchart LR
    subgraph PublicInternet ["Public Internet"]
        ClientBrowser["Evaluator / Academic Browser"]
    end

    subgraph NetlifyCloud ["Netlify Free Tier"]
        NetlifyEdge["Netlify CDN Edge"]
        NextApp["Exported Next.js Application"]
    end

    subgraph CloudflareNetwork ["Cloudflare Network"]
        CF_Tunnel["Cloudflare Quick Tunnel (Encrypted HTTPS)"]
    end

    subgraph LocalMachine ["Developer Workstation (Windows 11)"]
        CloudflaredAgent["cloudflared.exe (Tunnel Daemon)"]
        FastAPIServer["FastAPI Backend (0.0.0.0:8000)"]
        TorchEngine["PyTorch ViT-B/16 (CPU/CUDA)"]
        PennyLaneSim["PennyLane default.qubit Engine"]
        PCAStore["Fitted PCA Models & Reference Manifold"]
    end

    ClientBrowser -->|HTTPS Request| NetlifyEdge
    NetlifyEdge --> NextApp
    NextApp -->|API Calls (NEXT_PUBLIC_API_URL)| CF_Tunnel
    CF_Tunnel -->|Encrypted WebSocket / gRPC| CloudflaredAgent
    CloudflaredAgent -->|Forward HTTP to localhost:8000| FastAPIServer
    FastAPIServer --> TorchEngine
    FastAPIServer --> PCAStore
    FastAPIServer --> PennyLaneSim
```

---

## 7. Configuration & Environment Management

Configuration is strictly centralized via Pydantic Settings in `backend/core/config.py`. All configuration parameters are strictly typed, validated, and overrideable via environment variables.

| Variable Name | Default Value | Description |
| :--- | :--- | :--- |
| `PROJECT_NAME` | `"Q-Veritas"` | Application identifier. |
| `API_V1_STR` | `"/api/v1"` | Base API routing prefix. |
| `ENVIRONMENT` | `"development"` | Runtime stage (`development`, `staging`, `production`). |
| `LOG_LEVEL` | `"INFO"` | Logging verbosity (`DEBUG`, `INFO`, `WARNING`, `ERROR`). |
| `CORS_ORIGINS` | `["http://localhost:3000"]` | Allowed CORS origins (must include Netlify demo URL). |
| `UPLOAD_MAX_FILE_SIZE_BYTES` | `20971520` (20 MB) | Absolute upper bound for single file uploads. |
| `ALLOWED_MIME_TYPES` | `image/png,image/jpeg,video/mp4` | Whitelisted media MIME types. |
| `MAX_VIDEO_FRAMES_EXTRACT` | `16` | Maximum keyframes extracted per video to prevent memory exhaustion. |
| `PCA_MODEL_DIR` | `"artifacts/pca"` | Path to serialized reference PCA models. |
| `REFERENCE_DATA_DIR` | `"data/reference"` | Directory containing reference imagery for manifold calibration. |
| `DEFAULT_QUANTUM_DEVICE` | `"default.qubit"` | PennyLane simulation backend. |
| `RATE_LIMIT_PER_MINUTE` | `30` | Max client requests per minute to prevent DoS on public demo. |

---

## 8. Architectural Invariants & Non-Negotiable Contracts

1. **Dimensional Integrity:**
   - Pre-trained torchvision `vit_b_16` produces feature tensors of shape `[batch_size, 768]`. Under no circumstances shall 768 dimensions be reported as 512 without an explicit, documented projection module.
   - The output of the compression subsystem must evaluate to exactly `[batch_size, 4]` or `[batch_size, 8]`.
2. **Deterministic PCA Fitting:**
   - PCA shall NEVER be fitted on an individual inference sample or test image. PCA transforms must strictly apply pre-calculated projection matrices derived from the verified reference corpus.
3. **No Scientific Fabrication:**
   - Expectation values $\langle Z_i \rangle$ must be derived from genuine statevector inner products $\langle \psi | Z_i | \psi \rangle$. Fabricated or random numbers masquerading as quantum measurements are an academic breach and forbidden.
4. **Isolated Ephemeral Execution:**
   - Any uploaded media stored temporarily during processing must be assigned a unique UUID and purged immediately upon pipeline completion or error exit.
