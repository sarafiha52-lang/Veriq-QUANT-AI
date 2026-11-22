# PROJECT Q-VERITAS: RESEARCH BOUNDARIES & KNOWN LIMITATIONS
**Document Identifier:** QV-LIMIT-001  
**Version:** 1.0.0 (Foundation Milestone)  
**Status:** Living Scientific Disclosure  

---

## 1. Scientific & Machine Learning Limitations

1. **Research Hypothesis Status (Quantum Advantage):**
   - The extraction of multi-qubit correlations to exceed classical deep learning performance is a **formal research hypothesis**, not an established scientific result.
   - In the initial prototype, quantum circuits operate on classical statevector simulators (`default.qubit` / `qiskit.aer`). Simulated quantum circuits on classical hardware do not provide computational speedup ($O(2^N)$ state vector cost). Their purpose is exclusively to evaluate the mathematical representation properties of parameterized Hilbert space embeddings.
2. **Unlabelled Exploratory Phase vs Certified Deepfake Detection:**
   - Without a vast, balanced, cross-generator synthetic dataset (e.g., FaceForensics++, Celeb-DF, DiffusionFace), the system operates strictly as an **exploratory feature and quantum expectation extractor**.
   - Output scores reflect statistical divergence and manifold distance from the reference corpus, not certified legal or journalistic proof of media manipulation.
3. **Vision Transformer Feature Dimensionality:**
   - The native `vit_b_16` feature dimension is 768. Compressing 768 dimensions down to $d=4$ or $d=8$ via PCA retains a fraction of total variance (typically ~60–85% depending on reference diversity). Minor microstructural signals present in lower-variance principal components may be discarded during compression.

---

## 2. Media Processing & Computational Limitations

1. **Video Ingestion & Temporal Dynamics:**
   - For the 3-day prototype, video processing extracts up to a maximum of 16 keyframes uniformly sampled across the video stream.
   - Frame features are aggregated via temporal mean and variance vectors. Full spatiotemporal attention modeling (such as 3D-CNNs or TimeSformer architectures) is scheduled for subsequent research phases (Weeks 7–8).
2. **Hardware & Execution Constraints:**
   - The primary execution target is CPU-based inference to guarantee maximum reproducibility across diverse academic environments.
   - On CPU, ViT-B/16 extraction requires ~150–400ms per image. PennyLane 4-qubit simulation requires <10ms, and 8-qubit simulation requires ~20ms.

---

## 3. Public Demonstration Deployment Constraints

1. **Zero-Cost Architecture Caveats:**
   - The demonstration uses Cloudflare Quick Tunnel forwarding traffic to the developer's local workstation.
   - Uptime is dependent on the workstation remaining active and connected to the Internet.
   - Tunnel URLs are ephemeral and change whenever the `cloudflared` daemon restarts.
   - This architecture is designed for live evaluation and client review, not commercial 24/7 production SLA.
