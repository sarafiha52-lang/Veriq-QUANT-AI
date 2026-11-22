# Q-Veritas — Netlify Deployment & Production Architecture Guide

**Document Identifier:** QV-NETLIFY-DEPLOY-001  
**Date:** November 16, 2026  
**Status:** Pre-Deployment Verification Complete — Netlify Ready  
**Application Architecture:** Hybrid Decoupled (Next.js 14 App Router on Netlify + FastAPI Compute Engine + MongoDB Atlas)

---

## 1. Architectural Overview & Hosting Boundaries

Q-Veritas utilizes a decoupled research architecture:

```
┌─────────────────────────────────────────────────────────────┐
│                      BROWSER CLIENT                         │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTPS / SameSite HttpOnly Cookie
                               ▼
┌─────────────────────────────────────────────────────────────┐
│               NETLIFY (Next.js 14 App Router)               │
│  - Static Asset Delivery via Netlify Global CDN             │
│  - SSR Pages & Dynamic Route Handlers (@netlify/plugin-nextjs)
│  - BFF Proxy Layer (CSRF Protection & Master Secret Isolation)
└──────────────────────────────┬──────────────────────────────┘
                               │ Server-to-Server Private HTTPS
                               │ Headers: X-API-Key + X-User-Token
                               ▼
┌─────────────────────────────────────────────────────────────┐
│             FASTAPI SCIENTIFIC ENGINE (Separate Host)       │
│  - PyTorch ViT-B/16 Feature Extraction                      │
│  - PCA Manifold Compression (d=4/8)                         │
│  - PennyLane VQC & Qiskit Aer Simulators                    │
│  - BiGRU Temporal Video Forensic Sequence Classifier        │
└──────────────────────────────┬──────────────────────────────┘
                               │ TLS (Port 27017)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                MONGODB ATLAS PERSISTENCE                     │
│  - vertesisdb1.atbxs4p.mongodb.net (Database: qveritas)     │
│  - 8 Beanie ODM Collections & TTL Audit Logs                │
└─────────────────────────────────────────────────────────────┘
```

> [!IMPORTANT]
> **Hosting Boundary Separation:**
> - Next.js 14 is deployed on **Netlify**.
> - The FastAPI backend with PyTorch, OpenCV, and PennyLane is deployed on a Python compute host (e.g., Render, Railway, AWS ECS, or a dedicated Ubuntu/Debian server).
> - MongoDB Atlas credentials (`MONGODB_URI`) belong **exclusively** on the FastAPI backend. They must **never** be added to Netlify.

---

## 2. Netlify Build & Project Configuration

The project root contains `netlify.toml` configured for monorepo directory resolution:

```toml
[build]
  base = "frontend"
  publish = ".next"
  command = "npm run build"

[build.environment]
  NODE_VERSION = "20"

[[plugins]]
  package = "@netlify/plugin-nextjs"

[[headers]]
  for = "/*"
  [headers.values]
    X-Frame-Options = "DENY"
    X-Content-Type-Options = "nosniff"
    Referrer-Policy = "strict-origin-when-cross-origin"
    Permissions-Policy = "camera=(), microphone=(), geolocation=()"
```

### Netlify Dashboard Settings:
- **Base directory:** `frontend` (or left blank if using root `netlify.toml`)
- **Build command:** `npm run build`
- **Publish directory:** `.next` (or `frontend/.next` if base is root)
- **Node.js Version:** `20.x`

---

## 3. Required Environment Variables

### A. Netlify (Frontend Hosting)
Configure these in **Netlify Dashboard > Site configuration > Environment variables**:

| Variable Name | Required | Scope | Description / Example |
|---|---|---|---|
| `INTERNAL_BACKEND_URL` *(or `BACKEND_API_URL`)* | **Yes** | Server-Only | Upstream FastAPI backend URL (e.g. `https://api.qveritas.edu` or `https://qveritas-api.onrender.com`). |
| `QVERITAS_BACKEND_API_KEY` *(or `BACKEND_API_KEY`)* | **Yes** | Server-Only | Master API key matching `API_KEY` on the backend. Used by BFF proxy to authenticate requests server-side. |
| `NODE_ENV` | **Yes** | Server-Only | Set to `"production"`. Enforces `Secure` flag on authentication cookies. |

> [!CAUTION]
> **Zero Browser Secret Exposure:**
> - None of the above variables should be prefixed with `NEXT_PUBLIC_`.
> - Automated test suite (`test_bundle_secrets.py`) verifies that no API key or backend secret is compiled into client JavaScript bundles.

---

### B. FastAPI Backend (Compute Provider)
Configure these on the FastAPI backend hosting environment:

| Variable Name | Required | Description / Example |
|---|---|---|
| `ENVIRONMENT` | **Yes** | Set to `"production"`. Enforces production fail-closed security. |
| `API_KEY` | **Yes** | Cryptographically strong 64-character hex secret matching `QVERITAS_BACKEND_API_KEY`. |
| `JWT_SECRET_KEY` | **Yes** | Cryptographically strong 64-character hex secret for signing researcher tokens. |
| `MONGODB_URI` | **Yes** | Authenticated Atlas connection URI (`mongodb+srv://...`). |
| `MONGODB_DB_NAME` | **Yes** | Set to `"qveritas"`. |
| `CORS_ORIGINS` | **Yes** | Exact Netlify production URL (e.g. `https://qveritas.netlify.app,https://qveritas.edu`). **NO wildcards (`*`).** |

---

## 4. Image & Video Upload Considerations on Netlify

### Netlify Serverless Constraints
Netlify synchronous functions have architectural limits:
1. **Execution Window:** Maximum 60 seconds (default 26 seconds).
2. **Payload Ceiling:** Maximum 6 MB buffered request body limit. Due to base64/multipart overhead, binary uploads have an effective ceiling of **approximately 4.5 MB**.

### Q-Veritas Upload Flow Architecture:
1. **Standard Ingestion (Files $\le$ 4.5 MB):**
   - Transmitted via existing Next.js BFF proxy (`/api/analyze` and `/api/analyze/video`).
   - BFF validates same-origin CSRF, injects `X-API-Key`, forwards client IP, and proxies to FastAPI.
   - Fully supported by Netlify functions with zero additional client configuration.
2. **Large Asset Ingestion (Files > 4.5 MB, e.g., 20–50 MB Video Sequences):**
   - Direct proxying through Netlify functions for files $> 4.5$ MB will fail with Netlify `413 Payload Too Large`.
   - **Direct Browser Ingestion Support:** The FastAPI backend has been updated to accept authenticated researcher JWTs (`Authorization: Bearer <user_jwt>`) directly on `/api/v1/analyze` and `/api/v1/analyze/video/temporal`.
   - When a logged-in researcher uploads a large file directly to the backend URL, the backend validates their session JWT without exposing the master `API_KEY`.
   - Backend CORS must allow the Netlify origin to permit direct multipart uploads.

---

## 5. Security & Cookie Policy

1. **Authentication Cookie (`qv_user_token`):**
   - `HttpOnly`: `true` (Inaccessible to browser scripts, protecting against XSS).
   - `SameSite`: `lax` (Guards against third-party cross-site request forgery).
   - `Secure`: `true` in production (Transmitted only over HTTPS).
   - `Path`: `/`
   - `Max-Age`: 86,400 seconds (24 hours).
2. **CSRF & Origin Verification:**
   - All mutating BFF endpoints (`POST`, `DELETE`) call `verifySameOrigin(request)`.
   - Validates that incoming `Origin` or `Referer` headers match the Netlify `Host` header.
3. **CORS Allowlist Security:**
   - The FastAPI backend validates `CORS_ORIGINS`.
   - Wildcards (`*`) with credentials are explicitly prohibited and cause application startup to fail closed.

---

## 6. Step-by-Step Deployment Instructions for the User

When you are ready to deploy to Netlify:

### Step 1: Connect GitHub Repository to Netlify
1. Log in to [Netlify](https://app.netlify.com/).
2. Click **Add new site > Import an existing project**.
3. Select your GitHub provider and choose the `q-veritas` repository.

### Step 2: Verify Build Settings
Netlify will automatically detect `netlify.toml`:
- **Base directory:** `frontend`
- **Build command:** `npm run build`
- **Publish directory:** `frontend/.next` (or `.next`)
- **Plugin:** `@netlify/plugin-nextjs` will be applied automatically.

### Step 3: Configure Environment Variables in Netlify Dashboard
Navigate to **Site configuration > Environment variables** and add:
- `INTERNAL_BACKEND_URL`: Your live FastAPI backend URL (e.g. `https://qveritas-api.onrender.com`).
- `QVERITAS_BACKEND_API_KEY`: Your generated production API key.
- `NODE_ENV`: `production`.

### Step 4: Configure Backend CORS
On your FastAPI hosting provider (Render/Railway/etc.), set:
```bash
CORS_ORIGINS="https://<your-site-name>.netlify.app"
```

### Step 5: Deploy
Click **Deploy site**. Netlify will build the Next.js 14 App Router application, deploy edge headers, and serve the application live.
