# Q-Veritas — MongoDB Setup & Live Verification Guide

**Document Identifier:** QV-MONGODB-SETUP-001  
**Date:** November 12, 2026

---

## 1. Option A: MongoDB Atlas Free Tier (M0 — Zero Cost)

1. Create a free M0 cluster in MongoDB Atlas (no billing required).
2. Create a database user with read/write access to `qveritas_db`.
3. Add your local IP (or `0.0.0.0/0` for temporary dev testing) to Atlas Network Access.
4. Copy the SRV connection string (`mongodb+srv://<user>:<password>@<cluster>.mongodb.net/?retryWrites=true&w=majority`).

---

## 2. Option B: Local MongoDB Community Server (Windows)

1. Install MongoDB Community Server and start the `MongoDB` Windows service (`net start MongoDB`).
2. Default local URI: `mongodb://127.0.0.1:27017`.

---

## 3. Environment Configuration (Never Commit `.env`)

Copy `.env.example` to `.env` in the repository root and set:

```dotenv
ENVIRONMENT="development"
MONGODB_URI="mongodb://127.0.0.1:27017"
MONGODB_DB_NAME="qveritas_db"
JWT_SECRET_KEY="<generate-random-64-char-hex-secret>"
API_KEY="<generate-random-64-char-hex-secret>"
```

In `production`, `backend/core/config.py` enforces that `API_KEY`, `JWT_SECRET_KEY`, and `MONGODB_URI` are non-default and non-empty; otherwise FastAPI refuses to start.

---

## 4. Run Live MongoDB Integration Tests

```powershell
Set-Location "C:\Users\Dell\.gemini\antigravity\scratch\q-veritas"
$env:PYTHONPATH = "C:\Users\Dell\.gemini\antigravity\scratch\q-veritas"
$env:MONGODB_URI = "mongodb://127.0.0.1:27017"
& .venv\Scripts\python.exe -m pytest tests\integration\test_live_mongodb.py -v
```
