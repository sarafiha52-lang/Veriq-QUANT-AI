# PROJECT Q-VERITAS: SECURITY ARCHITECTURE, THREAT MODEL & HARDENING SPECIFICATION
**Document Identifier:** QV-SEC-001  
**Version:** 1.0.0 (Foundation Milestone)  
**Status:** Mandatory Security Baseline  
**Audience:** Cybersecurity Engineers, Backend Engineers, DevOps, System Administrators  

---

## 1. Security Architecture Principles

Security in Project Q-Veritas is designed natively into the software architecture from day zero, not appended retrospectively. The platform adheres to zero-trust principles:
1. **Never Trust Client Inputs:** Client-provided filenames, extensions, and declared MIME headers are treated as untrusted and potentially hostile.
2. **Principle of Least Privilege:** Services run with the minimal filesystem and network permissions necessary to execute.
3. **Defense in Depth:** Multi-tiered defenses span ingress validation, memory-constrained sandboxing, cryptographic file isolation, and strict egress policies.
4. **Fail-Safe Defaults:** System errors default to safe rejection (HTTP 400/422/500) without exposing internal stack traces, system paths, or model memory addresses.

---

## 2. Threat Modeling & Vulnerability Matrix

The system threat model has been compiled in accordance with OWASP Top 10, CWE/SANS Top 25, and ML-specific attack vectors (MITRE ATLAS).

| Threat Vector | Severity | Attack Mechanism | Implemented Mitigation & Countermeasure |
| :--- | :--- | :--- | :--- |
| **Arbitrary File Upload** | Critical | Attacker uploads executable (.exe, .php, .py, .sh) disguised as an image. | Magic byte signature verification (`python-magic`/pure byte checks); whitelisting strictly to JPEG, PNG, MP4; forced re-encoding. |
| **Path Traversal / LFI** | High | Uploaded filename contains `../../etc/passwd` or `..\Windows\System32`. | Filenames discarded immediately upon receipt; files renamed to cryptographically secure UUIDv4 (`uuid.uuid4()`) in isolated directories. |
| **Pixel Flood / Decompression Bomb** | High | Specially crafted 1 KB image decompressing into 20 GB raw bitmap in RAM, causing OOM crash. | Strict image dimension limits (max $4096 \times 4096$ pixels); decompression bombs blocked via `Image.MAX_IMAGE_PIXELS = 16_000_000`. |
| **Video Resource Exhaustion (DoS)** | High | Attacker uploads 5-hour 4K MP4 video exhausting CPU during frame decoding. | File size capped at 20 MB; video duration capped at 30 seconds; frame extraction capped at $K \le 16$ keyframes; execution timeouts (15s). |
| **Unsafe Deserialization** | Critical | Malicious pickle payload embedded inside serialized `.pkl` or `.joblib` model artifact executing arbitrary shell code. | All pre-fitted PCA models signed via SHA-256 hashes; only load artifacts from immutable, local `artifacts/pca` directory; zero user-supplied model uploads allowed. |
| **Denial of Service (API Flood)** | Medium | Rapid automated requests to `/api/v1/analyze` saturating PyTorch/PennyLane CPU threads. | Token-bucket rate limiting via `SlowAPI` (max 30 requests/minute per IP); client request queuing. |
| **Cross-Origin Abuse (CORS Bypass)** | Medium | Unauthorized external websites querying the backend or capturing analysis telemetry. | Strict CORS middleware allowlisting explicit domains (local frontend `http://localhost:3000` and audited Netlify production domain). |
| **Cross-Site Scripting (XSS)** | Medium | Reflected filename or metadata containing `<script>` payload rendered in researcher browser. | React/Next.js native JSX escaping; sanitized metadata outputs; Content Security Policy (CSP) headers disallowing unsafe-inline scripts. |
| **Server-Side Request Forgery (SSRF)** | Low | Providing external URL to media ingestion service to probe internal network. | No remote media URL ingestion permitted; uploads accepted exclusively via multipart form data. |
| **Information Disclosure / Leaks** | Low | Python traceback exposing local directory structure `C:\Users\Dell\...` to the public client. | Global FastAPI exception handlers intercepting unhandled errors and returning structured generic JSON error bodies (`{"error": "InternalProcessingError", "code": 500}`). |

---

## 3. Media Ingestion & Upload Security Protocol

Uploaded digital media is the primary attack surface of the Q-Veritas platform. The ingestion workflow enforces a multi-stage validation gauntlet before passing byte streams to downstream machine learning services:

```mermaid
flowchart TD
    UploadReq["Incoming Request (POST /api/v1/analyze)"] --> CheckSize{"Content-Length <= 20 MB?"}
    CheckSize -- "No (> 20 MB)" --> Reject413["HTTP 413 Payload Too Large"]
    CheckSize -- "Yes" --> CheckHeader{"Header Content-Type in Whitelist?"}
    
    CheckHeader -- "No" --> Reject415["HTTP 415 Unsupported Media Type"]
    CheckHeader -- "Yes" --> ReadMagicBytes["Read Initial 512 Bytes (Magic Numbers)"]
    
    ReadMagicBytes --> VerifyMagic{"Signature Matches Valid Image/Video?"}
    VerifyMagic -- "No (Disguised File)" --> Reject422["HTTP 422 Unprocessable Entity (Invalid Signature)"]
    VerifyMagic -- "Yes" --> GenUUID["Generate Cryptographic UUIDv4"]
    
    GenUUID --> WriteIsolated["Write to Isolated Temp Directory (/tmp/qv_uploads/{uuid})"]
    WriteIsolated --> DecodeSafe{"Safe Ingestion Probe (PIL / OpenCV Dimensions)"}
    
    DecodeSafe -- "Exceeds 4096px or Corrupt" --> PurgeReject["Purge Temp File & Return HTTP 422"]
    DecodeSafe -- "Passes Constraints" --> PassToPipeline["Pass Sanitized Tensor to ViT-B/16 Extractor"]
    
    PassToPipeline --> PostExecCleanup["Pipeline Complete: Ephemeral File Deleted Immediately"]
```

### 3.1 Strict Magic Byte Verification Implementation
The backend inspects file headers using deterministic magic byte patterns:
- **JPEG:** Starts with `\xFF\xD8\xFF`
- **PNG:** Starts with `\x89\x50\x4E\x47\x0D\x0A\x1A\x0A`
- **MP4:** Starts with `\x00\x00\x00` followed by `\x18\x66\x74\x79\x70` or `\x20\x66\x74\x79\x70` (ftyp box)

Any mismatch between the declared header and the byte signature results in instant rejection and security log emission.

### 3.2 Ephemeral Storage Isolation & Auto-Cleanup
- Files are saved to an isolated temporary directory outside the webroot: `os.path.join(tempfile.gettempdir(), "qv_scratch", uuid_str)`.
- A custom Python context manager guarantees deletion in `finally` blocks, ensuring that even if an unhandled runtime exception occurs during ViT extraction, the uploaded file is purged from disk.

---

## 4. Backend Hardening & API Gateway Defenses

### 4.1 Input Validation via Pydantic v2
All query parameters, path variables, and JSON payloads are enforced through immutable Pydantic models with strict type boundaries and regex patterns:
```python
class AnalysisRequestConfig(BaseModel):
    target_dimension: Literal[4, 8] = Field(default=4, description="Quantum target register dimension")
    apply_512_projection: bool = Field(default=False, description="Explicit PRD 512-dim intermediate projection")
    
    model_config = ConfigDict(extra="forbid") # Reject unexpected injection fields
```

### 4.2 Security Headers Middleware
All HTTP responses emitted by FastAPI incorporate industry-standard defense headers:
- `X-Content-Type-Options: nosniff` (Prevents MIME-confusion attacks).
- `X-Frame-Options: DENY` (Mitigates clickjacking).
- `X-XSS-Protection: 1; mode=block` (Browser reflection filter).
- `Referrer-Policy: strict-origin-when-cross-origin`.
- `Permissions-Policy: camera=(), microphone=(), geolocation=()`.

### 4.3 API Key Authentication & Constant-Time Verification
Protected endpoints (`/api/v1/analyze`) require valid API key credentials:
- Transport: `X-API-Key` header or `Authorization: Bearer <token>`.
- Comparison: Constant-time byte-level comparison (`secrets.compare_digest`) via `backend/core/security.py` to prevent timing side-channel attacks.
- Missing or invalid keys are rejected with `HTTP 401 Unauthorized` and `WWW-Authenticate: ApiKey`.

### 4.4 Rate Limiting & Concurrency Guardrails
1. **SlowAPI Rate Limiting:** Enforces client IP throttling (`30 requests / minute` on `/api/v1/analyze`). Exceeding requests receive `HTTP 429 Too Many Requests` with structured JSON and `Retry-After` header.
2. **Bounded Thread-Pool Worker Isolation:** Heavy ViT extraction and PennyLane simulation execute inside a dedicated `concurrent.futures.ThreadPoolExecutor(max_workers=settings.MAX_CONCURRENT_ANALYSIS_REQUESTS, thread_name_prefix="qv_inference_worker")`.
3. **True Worker Concurrency Accounting:** An `asyncio.Semaphore(settings.MAX_CONCURRENT_ANALYSIS_REQUESTS)` guards admission. Crucially, the semaphore permit is released strictly via a `future.add_done_callback` when the underlying worker thread completes on CPU. Even if a client request times out or is cancelled, the semaphore slot remains occupied for the actual duration of the CPU work, preventing timed-out requests from leaking capacity or spawning unlimited background tasks. When saturated, incoming requests receive `HTTP 503 Service Unavailable` with `Retry-After: 5`.
4. **Execution Timeout Guard:** Client requests are bound by `asyncio.wait_for(..., timeout=30.0)`. Tasks exceeding the ceiling receive `HTTP 504 Gateway Timeout`.
5. **Thread-Safe Ephemeral File Cleanup:** Uploaded files staged in `%TEMP%/qv_scratch` are cleaned up inside the worker thread's synchronous `finally` block strictly after PyTorch and OpenCV file handles have closed, eliminating Windows NTFS file lock conflicts (`WinError 32`).
6. **Strict Production CORS Isolation:** Ingress traffic is limited strictly to configured origins (`settings.CORS_ORIGINS`). In `production` mode, the allowlist fails closed if unspecified and isolates localhost strictly to development/test environments. Wildcard `*` origins are strictly rejected with startup validation errors.
7. **Zero Traceback Leakage:** Generic unhandled exception handlers intercept uncaught runtime exceptions and emit sanitized JSON (`HTTP 500`) without exposing internal directory structures or stack traces.

### 4.5 Backend-For-Frontend (BFF) Proxy Architecture & Zero Client Secrets
Client-side browsers must never receive or transmit privileged backend API credentials.
- **Server Proxy:** Next.js Route Handler `frontend/app/api/analyze/route.ts` runs on the Node.js server runtime, forwarding multipart requests to the backend with server-side environment variable `QVERITAS_BACKEND_API_KEY` (or `API_KEY`).
- **No Client Secret Exposure:** The browser client calls relative path `/api/analyze`. All `NEXT_PUBLIC_` secrets are forbidden. Automated regression test `tests/security/test_bundle_secrets.py` scans `.next/static/**/*.js` chunks during CI/CD to verify zero secret strings or direct client `X-API-Key` headers exist in production assets.

---

## 5. Artifact & Machine Learning Model Integrity

### 5.1 Deserialization Risk Management & Provenance JSON
Python's `joblib` formats are protected through companion metadata files:
- **Baseline PCA Artifacts:** Accompanied by `.meta.json` files (`pca_vit_d4.meta.json`, `pca_vit_d8.meta.json`, etc.) documenting SHA-256 digests, 128-sample count, random seed (42), and explicit designation as `synthetic_calibration` data.
- **Natural Media Ingestion Pipeline:** Legitimate external reference datasets must be fitted using `scripts/fit_pca_natural.py`, which isolates the training split, computes component standard deviations, and records full provenance metadata.
- **Model Directory Attributes:** Model directories have read-only filesystem attributes during application execution; single uploads never refit or mutate PCA models.

---

## 6. Zero-Cost Public Demonstration Security Architecture

To support the 3-day client demonstration without incurring cloud hosting costs, the local developer workstation acts as the inference backend while Next.js is deployed to Netlify Free. Secure public exposure is mediated through Cloudflare Quick Tunnel (`cloudflared`).

### 6.1 Attack Surface of Public Tunnels & Mitigations

```
[ Public Evaluator ] ──HTTPS──> [ Cloudflare Quick Tunnel ] ──Encrypted gRPC──> [ cloudflared.exe ] ──HTTP──> [ Local FastAPI:8000 ]
```

| Demonstration Risk | Potential Impact | Required Hardening Protocol |
| :--- | :--- | :--- |
| **Ephemeral Public URL** | Cloudflare Quick Tunnel URLs are temporary and change on every daemon restart. | The public frontend must load `NEXT_PUBLIC_API_URL` dynamically or allow configuration via environment variables in Netlify. |
| **Developer Laptop Exposure** | Attacker probes unauthenticated local ports via the reverse tunnel. | Tunnel is bound exclusively to `127.0.0.1:8000` (FastAPI). No host operating system management ports (SSH, RDP, SMB) are forwarded. |
| **Resource Depletion on Host** | Malicious bot sends concurrent image batches, freezing the developer's laptop. | Ingestion thread pool is constrained to 2 concurrent workers; SlowAPI throttles traffic; max upload size is strictly 20 MB. |
| **Administrative Endpoint Abuse** | Unauthorized modification of server state. | No administrative or model-retraining endpoints are exposed via the public API router. `/fit` and `/train` scripts run strictly via CLI. |
| **Process Termination** | Tunnel or backend crashes mid-demonstration. | Automated startup PowerShell scripts monitor daemon status and provide clean health confirmation. |

### 6.2 Cloudflare Tunnel Security Invariants
1. Quick Tunnels must never be left running unattended.
2. The `scripts/stop-demo.ps1` script must be executed immediately following the demonstration to kill the tunnel daemon and terminate external port forwarding.
3. No internal network addresses (e.g., `192.168.x.x`, `10.x.x.x`) may be revealed in API metadata or log streams.
