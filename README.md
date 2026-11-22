# Project Q-Veritas: Academic-Grade Quantum-Enhanced Media Authentication

[![Architecture: Classical-Quantum Hybrid](https://img.shields.io/badge/Architecture-Classical--Quantum%20Hybrid-blue.svg)](file:///./structure.md)
[![License: Academic Research](https://img.shields.io/badge/License-Academic%20Research-lightgrey.svg)](file:///./README.md)
[![Status: Phase 1 Active](https://img.shields.io/badge/Status-Phase%201%20Verified-brightgreen.svg)](file:///./docs/PROJECT_PROGRESS.md)

**Project Q-Veritas** is an academic-grade research prototype designed to investigate the use of hybrid classical and quantum machine learning (QML) techniques for analyzing digital media and detecting synthetic variations, deepfakes, and microstructural anomalies.

The platform bridges deep computer vision (Vision Transformers / ViT-B/16), reference-calibrated dimensionality reduction (PCA), and parameterized Variational Quantum Circuits (PennyLane) into an end-to-end, mathematically defensible analysis engine.

---

## 1. System Pipeline Overview

```
Media Upload (.png, .jpg, .mp4)
  │
  ▼
[1] Ingestion & Magic Byte Validation  ───> Rejects disguised executables & malformed payloads
  │
  ▼
[2] ViT-B/16 Classical Feature Extraction ──> Extracts verified [batch_size, 768] native tensor
  │
  ▼
[3] Pre-Fitted Reference PCA Layer     ───> Compresses manifold strictly to [batch_size, 4] or [batch_size, 8]
  │
  ▼
[4] Quantum Angle Embedding            ───> Maps coordinates to rotation angles θ = 2 * arctan(z)
  │
  ▼
[5] Parameterized Quantum Circuit (VQC) ───> Multi-qubit CNOT entanglement & variational rotations
  │
  ▼
[6] Pauli-Z Measurements ⟨Zᵢ⟩           ───> Extracts expectation spectrum in [-1.0, +1.0]^d
  │
  ▼
[7] Academic Dashboard & API Response   ───> High-density visualizations & classical baseline comparison
```

---

## 2. Mandatory Foundation Documents

Before development or deployment, review the four authoritative foundation documents:

1. **[Technical Architecture & Stack (`structure.md`)](file:///./structure.md):**  
   Detailed module boundaries, pinned dependency matrices, CPU/GPU hardware abstraction, and 5 Mermaid diagrams.
2. **[Scientific Methodology & UX (`design.md`)](file:///./design.md):**  
   Mathematical derivations for ViT patch embeddings, 768 vs 512 dimension reconciliation, PCA reference fitting, VQC statevectors, and academic UI specifications.
3. **[Master Development Contract (`prompt.md`)](file:///./prompt.md):**  
   Non-negotiable engineering policies, 11-phase roadmap with entrance/exit gates, multi-agent coordination protocol, and Definition of Done.
4. **[Security Threat Model (`security.md`)](file:///./security.md):**  
   Threat matrix (OWASP Top 10 / MITRE ATLAS), magic byte verification, decompression bomb prevention, rate limiting, and Cloudflare Quick Tunnel exposure controls.

---

## 3. Project Directory Structure

```
q-veritas/
├── frontend/                 # Next.js 14 Academic Research Dashboard (TypeScript, Tailwind, Recharts)
├── backend/                  # FastAPI High-Throughput Core
│   ├── api/                  # REST endpoints (/health, /analyze) & middleware
│   ├── core/                 # Settings, hardware detection, structured logging
│   ├── schemas/              # Strongly-typed Pydantic v2 schemas
│   ├── services/             # Media validator, ViT-B/16 extractor, PCA reducer, PennyLane engine
│   └── pipelines/            # End-to-end hybrid analysis orchestrator
├── quantum/                  # Standalone QML circuits, encoders, and Pauli measurements
├── data/                     # Reference calibration data and sample evaluation media
├── artifacts/                # Serialized models (pca_vit_d4.joblib, pca_vit_d8.joblib)
├── docs/                     # Requirements Traceability, Progress Logs, and Live Deployment Guides
├── scripts/                  # start-backend.ps1, start-tunnel.ps1, stop-demo.ps1, fit_pca.py
├── test_pipeline.py          # Automated verification script with terminal acceptance criteria
├── requirements.txt          # Pinned backend Python dependencies
├── structure.md              # Technical architecture specification
├── design.md                 # Scientific methodology specification
├── prompt.md                 # Development contract and roadmap
└── security.md               # Threat model and security controls
```

---

## 4. Quickstart & Installation Guide

### Prerequisites
- Python 3.10 or 3.11 x64 (Windows or Linux)
- Node.js 18+ and npm
- Git

### Backend Setup
```powershell
# 1. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install pinned dependencies
pip install --upgrade pip
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt

# 3. Calibrate reference PCA models (d=4 and d=8)
python scripts/fit_pca.py
```

### Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```

---

## 5. Automated Pipeline Verification

To verify the end-to-end hybrid pipeline and print genuine execution logs:

```powershell
# Run verification with 4-qubit target register
python test_pipeline.py --dim 4

# Run verification with 8-qubit target register
python test_pipeline.py --dim 8

# Run with explicit 768->512 linear projection
python test_pipeline.py --dim 4 --project512
```

Expected terminal verification output:
```
======================================================================
PROJECT Q-VERITAS: VERIFIABLE HYBRID PIPELINE TEST
======================================================================
Input file: data\samples\sample.jpg
Target quantum register dimension: d=4
Ingested tensor shape: [1, 3, 224, 224] (dtype: torch.float32)
ViT native feature dimension: 768
ViT extracted tensor shape: [1, 768] (dtype: torch.float32)
Compressed features (d=4): [1, 4]
Quantum simulator backend: default.qubit
Pauli-Z expectation values ⟨Zi⟩: [-0.421, +0.812, -0.150, +0.941]
Quantum execution duration: 7.4 ms
----------------------------------------------------------------------
Status: PIPELINE TEST PASSED
======================================================================
```

---

## 6. Zero-Cost Live Public Demonstration

The project includes pre-configured automation scripts to host a public demonstration at **$0 cloud cost**:

1. Start backend: `.\scripts\start-backend.ps1`
2. Start tunnel: `.\scripts\start-tunnel.ps1` (Prints temporary HTTPS URL)
3. Deploy frontend on Netlify Free with `NEXT_PUBLIC_API_URL` pointing to the tunnel URL.
4. Teardown: `.\scripts\stop-demo.ps1`

For complete details, see **[Live Demo Deployment Guide](file:///./docs/LIVE_DEMO_DEPLOYMENT.md)**.

---

## 7. Academic Research Caution & Integrity Notice

> [!WARNING]
> The proposition that multi-qubit Hilbert space correlations offer superior discriminative capability for synthetic media detection is an active **research hypothesis**, not an established scientific fact. Project Q-Veritas provides an empirical research testbed. All outputs must be treated as exploratory scientific measurements. Claims of quantum advantage or definitive deepfake classification must always be accompanied by peer-reviewed empirical evidence.
