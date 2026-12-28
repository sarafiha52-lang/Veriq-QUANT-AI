> **Legacy deployment reference — do not use as the current production runbook.**  
> This document describes an older Cloudflare Quick Tunnel / direct-Netlify flow. The current Railway 1 GB backend start-up, ViT checkpoint cache, and health-check instructions are in [RAILWAY_1GB_DEPLOYMENT.md](RAILWAY_1GB_DEPLOYMENT.md). For the server-side BFF architecture and frontend secrets, see [NETLIFY_DEPLOYMENT_GUIDE.md](NETLIFY_DEPLOYMENT_GUIDE.md). Do not configure browser-visible `NEXT_PUBLIC_*` backend secrets or follow the old `NEXT_PUBLIC_API_URL` instruction below.

# PROJECT Q-VERITAS: LIVE DEMO DEPLOYMENT GUIDE ($0 ZERO-COST ARCHITECTURE)
**Document Identifier:** QV-DEP-001  
**Version:** 1.0.0  
**Target:** Client Evaluation & Public Review Demonstration  

---

## 1. Zero-Cost Architecture Overview

To achieve an immediate, fully functional public demonstration without requiring Google Cloud Platform (GCP) billing accounts or paid cloud VPS instances, Project Q-Veritas uses a hybrid edge-and-local deployment model:

```
[ Evaluator Web Browser ] 
        │
        ├── (HTTPS: Web Portal) ──────> [ Netlify Free CDN: Next.js Frontend ]
        │
        └── (HTTPS API Requests) ────> [ Cloudflare Quick Tunnel (Ephemeral URL) ]
                                                    │
                                             (Secure gRPC)
                                                    │
                                                    ▼
                                      [ Developer Workstation (Windows 11) ]
                                         ├── Local FastAPI Server (Port 8000)
                                         ├── PyTorch ViT-B/16 Extractor
                                         ├── Fitted PCA Models (d=4, d=8)
                                         └── PennyLane Quantum Simulator
```

---

## 2. Step-by-Step Deployment Instructions

### Step 1: Initialize the Local Backend
1. Open PowerShell on the developer workstation.
2. Navigate to the repository root:
   ```powershell
   cd C:\Users\Dell\.gemini\antigravity\scratch\q-veritas
   ```
3. Run the automated backend startup script:
   ```powershell
   .\scripts\start-backend.ps1
   ```
4. Verify that the terminal reports:
   ```
   Health check PASSED: Status = healthy, Device = cpu
   Interactive Swagger UI: http://127.0.0.1:8000/docs
   ```

### Step 2: Launch Cloudflare Quick Tunnel
1. In PowerShell, launch the tunnel script:
   ```powershell
   .\scripts\start-tunnel.ps1
   ```
2. The script will output the assigned ephemeral HTTPS URL, for example:
   ```
   ==========================================================
   PUBLIC LIVE DEMO ENDPOINT ASSIGNED:
   https://random-assigned-name.trycloudflare.com
   ==========================================================
   ```
3. Test public connectivity in any browser:
   `https://random-assigned-name.trycloudflare.com/docs`

### Step 3: Deploy Frontend to Netlify Free
1. Push repository changes to your private Git provider (GitHub / GitLab) or run `netlify deploy --dir=frontend/.next`.
2. In the Netlify dashboard:
   - **Site Settings > Environment Variables**:
     - Set `NEXT_PUBLIC_API_URL` = `https://random-assigned-name.trycloudflare.com`
3. Trigger a redeploy. The public Netlify web portal will now communicate directly with the local inference server.

### Step 4: Conduct the Public Demonstration
1. Open the Netlify URL in an evaluation browser.
2. Navigate to `/analyze`.
3. Drag and drop a test image (`sample.jpg`) or video (`sample.mp4`).
4. Select target qubit dimension ($d=4$ or $d=8$).
5. Click **Run Analysis**.
6. Observe live telemetry:
   - ViT tensor extraction shape `[1, 768]`
   - PCA compression to `[1, 4]` or `[1, 8]`
   - PennyLane VQC Pauli-Z expectation values $\langle Z_i \rangle$ mapped onto the interactive Recharts visualization.

### Step 5: Safe Teardown
When the evaluation session concludes, shut down all external access:
```powershell
.\scripts\stop-demo.ps1
```
This guarantees that all background processes are terminated and no public ports remain open.
