# Q-VERITAS — Railway 1 GB CPU Deployment

This guide is for the FastAPI backend service. It does not authorize or perform a
production deployment. Apply these settings to a staging environment first.

## Why the ViT checkpoint is preloaded

The analysis pipeline initializes torchvision's pretrained ViT-B/16 lazily.
Without a cached checkpoint, the first image request can trigger a network
download while the request timeout is already running. The deployment helper
`scripts/preload_vit_weights.py` downloads the official torchvision checkpoint
before Uvicorn accepts requests and verifies its SHA-256 prefix. The request
path then uses the local Torch Hub cache.

The download is streamed to disk; it does not instantiate the ViT model or keep
the full checkpoint in application memory.

## Railway service settings

Set the backend service's **Start Command** to:

```bash
python scripts/preload_vit_weights.py && uvicorn backend.main:app --host 0.0.0.0 --port $PORT
```

Railpack executes the start command in a shell, so Railway's injected `$PORT`
is expanded. Do not replace it with a fixed port.

Set these non-secret service variables:

| Variable | Value | Purpose |
|---|---:|---|
| `MAX_CONCURRENT_ANALYSIS_REQUESTS` | `1` | One inference job at a time on the 1 GB service |
| `FORCE_CPU` | `true` | Keep inference on CPU |
| `ANALYSIS_TIMEOUT_SECONDS` | `50` | Preserve the backend/BFF timeout budget |

Keep the existing secret variables (`API_KEY`, `JWT_SECRET_KEY`, and
`MONGODB_URI`) in Railway's secret manager; never paste them into chat or
commit them. Do not switch `ENVIRONMENT=production` until strong secrets,
the database URI, and the exact frontend origin in `CORS_ORIGINS` are set.

## Health check

Configure the Railway HTTP health check:

- Path: `/api/v1/health`
- Timeout: `300` seconds

The preloader runs before Uvicorn starts, so the health-check timeout must allow
for the initial checkpoint download. Once the checkpoint is cached, restarts
can reuse it if the cache directory is on persistent storage.

Optional: attach a Railway volume at `/data` and set
`TORCH_HOME=/data/torch` to retain the verified checkpoint across deployments.
Without a persistent volume, the helper downloads the checkpoint again on a
fresh deployment, but still completes that download before accepting uploads.

## Verification after deployment

1. Confirm Railway logs show the checkpoint as verified before the Uvicorn
   startup message.
2. Confirm `GET /api/v1/health` returns HTTP 200 and reports CPU execution.
3. Upload a small valid JPEG/PNG and record response status and
   `execution_timings.total_ms`.
4. Repeat the upload to distinguish cold-start from warm inference behavior.
5. Check Railway memory telemetry during both requests; do not infer container
   memory from host RAM alone.

A successful GitHub CI run does not substitute for this live 1 GB deployment
test. Keep the current production service unchanged until staging passes.
