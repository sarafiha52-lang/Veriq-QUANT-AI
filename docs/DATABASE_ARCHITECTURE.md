# Q-Veritas — Database Architecture & MongoDB Integration Plan

**Document Identifier:** QV-DB-ARCH-001  
**Date:** November 12, 2026  
**Baseline Commit:** `42771f3`

---

## 1. Current Persistence State (Audit Findings)

**Q-Veritas currently has ZERO database integration.**

- **Installed Packages (`requirements.txt`):** No `motor`, `pymongo`, `beanie`, `sqlalchemy`, `aiosqlite`, or `redis` packages are installed.
- **Configuration (`backend/core/config.py`):** No `MONGODB_URI`, database name, or connection pool settings exist.
- **Data Models (`backend/models/`):** Directory is empty.
- **Current Storage Reality:**
  - **Analysis Results:** Returned to the HTTP client in `AnalysisResult` / `TemporalVideoAnalysisResult` JSON and **not stored server-side**.
  - **Frontend History:** Stored only in browser `localStorage` (`qv-analysis-history` in `frontend/context/HistoryContext.tsx`). Clearing browser data or switching devices erases all history.
  - **Experiment Reports:** Written as JSON and Markdown files to `docs/reports/exp-*.json` and `.md` (`backend/services/reporting/experiment_reporter.py`).
  - **Dataset Manifests:** Written as JSON files to `data/datasets/<name>/<version>/manifest.json` (`backend/services/dataset/dataset_manager.py`).
  - **Model Artifacts:** Stored on local filesystem under `artifacts/pca/` and `artifacts/classifiers/`.
  - **Media Uploads:** Staged ephemerally in `tmp/qv_scratch/` and deleted immediately after inference (`cleanup_staged_file()`).

---

## 2. Proposed MongoDB Integration Architecture

### 2.1 Driver, ODM & Security Boundaries
- **Driver & ODM:** `motor>=3.3.0` (async MongoDB driver) + `beanie>=1.23.0` (Pydantic-native async ODM), matching FastAPI's async architecture.
- **Environment Configuration:**
  - `MONGODB_URI` (e.g., `mongodb://localhost:27017` for local dev or Atlas URI in staging/prod — **never hardcoded**).
  - `MONGODB_DB_NAME` defaulting to `qveritas_db`.
- **Lifecycle Management:** Initialize Motor `AsyncIOMotorClient` and Beanie `init_beanie()` inside `backend/main.py` `lifespan()` startup, and close `client.close()` cleanly on shutdown.
- **Access Isolation:** The Next.js frontend **never** connects to MongoDB directly. All persistence flows through authenticated FastAPI endpoints behind Next.js BFF routes.
- **Binary Media Policy:** Raw images/videos are **never** stored as BSON/GridFS blobs inside MongoDB documents; MongoDB stores SHA-256 hashes, metadata, and optional filesystem/object-storage references.

---

## 3. Proposed Collections & Schemas

### 3.1 `users`
- **Purpose:** Authenticated researcher accounts and role-based access control.
- **Fields:** `user_id` (UUID/ObjectId), `email` (str, unique), `hashed_password` (str, bcrypt/argon2), `role` (`"researcher" | "admin"`), `is_active` (bool), `created_at` (datetime), `last_login` (datetime | None).
- **Indexes:** Unique index on `email`; unique index on `user_id`.
- **Retention & Access:** Retained until account deletion; users may read/update own profile; admins manage roles.

### 3.2 `analyses`
- **Purpose:** Persistent record of every image and video authenticity analysis request.
- **Fields:** `analysis_id` (UUID, unique), `user_id` (ref → `users`), `timestamp` (datetime), `media_type` (`"image" | "video"`), `media_metadata` (`filename`, `mime_type`, `file_size_bytes`, `sha256_hash`, `dimensions`), `pipeline_results` (ViT/PCA summary, temporal summary if video), `quantum_metadata` (backend, qubit count, execution time), `status` (`"COMPLETED" | "FAILED"`).
- **Indexes:** Unique on `analysis_id`; compound index `(user_id, timestamp desc)` for user history queries; index on `media_metadata.sha256_hash` for deduplication lookup.
- **Retention & Access:** Retained per research policy; scoped strictly to owning `user_id` (or `admin`).

### 3.3 `predictions`
- **Purpose:** Structured classification outputs, uncertainty metrics, and quantum expectation values linked to an analysis.
- **Fields:** `prediction_id` (UUID, unique), `analysis_id` (ref → `analyses`), `classification_label` (str), `confidence_score` (float), `entropy` (float), `mahalanobis_distance` (float), `anomaly_score` (float), `quantum_expvals` (list[float]), `is_inconclusive` (bool), `model_version` (str).
- **Indexes:** Unique on `prediction_id`; index on `analysis_id`; index on `classification_label`.
- **Retention & Access:** Cascade/linked lifecycle with `analyses`; read-only after creation.

### 3.4 `quantum_jobs`
- **Purpose:** Execution provenance for both simulator runs and future real QPU jobs.
- **Fields:** `job_id` (UUID, unique), `analysis_id` (ref → `analyses` | None), `experiment_id` (ref → `experiments` | None), `backend_type` (`"simulator" | "hardware"`), `backend_name` (str, e.g., `"default.qubit"`, `"AerSimulator"`, `"ibm_brisbane"`), `provider_job_id` (str | None), `qubit_count` (int), `shots` (int | None), `circuit_depth` (int), `execution_time_ms` (float), `status` (`"QUEUED" | "RUNNING" | "COMPLETED" | "FAILED"`), `created_at` (datetime).
- **Indexes:** Unique on `job_id`; index on `analysis_id`; index on `(backend_type, status)`.
- **Retention & Access:** Permanent audit trail; prevents misreporting simulator runs as QPU runs.

### 3.5 `experiments`
- **Purpose:** Persistent records of 5-model benchmarks, cross-dataset evaluations, and calibration runs.
- **Fields:** `experiment_id` (str, unique, e.g., `exp-...`), `user_id` (ref → `users`), `dataset_name` (str), `dataset_version` (str), `model_names` (list[str]), `metrics` (dict: accuracy, precision, recall, F1, Brier, ECE), `report_path` (str), `created_at` (datetime).
- **Indexes:** Unique on `experiment_id`; compound index `(user_id, created_at desc)`; index on `dataset_name`.
- **Retention & Access:** Permanent scientific record; readable by authenticated researchers.

### 3.6 `datasets`
- **Purpose:** Registry and provenance metadata for imported benchmark datasets.
- **Fields:** `dataset_id` (UUID, unique), `name` (str), `version` (str), `source_type` (`"synthetic" | "academic"`), `manifest_path` (str), `sha256_hash` (str), `total_samples` (int), `unique_sources` (int), `split_counts` (`train`, `val`, `test`), `created_at` (datetime).
- **Indexes:** Unique compound index `(name, version)`; unique on `dataset_id`.
- **Retention & Access:** Admin/researcher managed; immutable once a version is locked.

### 3.7 `model_registry`
- **Purpose:** Versioned tracking of PCA reducers, supervised image heads, BiGRU checkpoints, and VQC parameter sets.
- **Fields:** `model_id` (UUID, unique), `model_type` (`"pca" | "image_classifier" | "temporal_bigru" | "vqc"`), `version` (str), `artifact_path` (str), `artifact_sha256` (str), `dataset_version` (str), `training_date` (datetime), `accuracy_metrics` (dict), `is_active` (bool).
- **Indexes:** Unique compound index `(model_type, version)`; index on `(model_type, is_active)`.
- **Retention & Access:** Read-only for inference; write-restricted to training/admin workflows.

### 3.8 `audit_logs`
- **Purpose:** Security and compliance event trail (logins, uploads, failed auth, dataset imports).
- **Fields:** `event_id` (UUID, unique), `user_id` (str | None), `action` (str), `endpoint` (str), `ip_address` (str), `timestamp` (datetime), `outcome` (`"SUCCESS" | "DENIED" | "ERROR"`), `details` (dict, sanitized — never secrets).
- **Indexes:** Unique on `event_id`; TTL index on `timestamp` (e.g., 90–180 days retention); index on `(user_id, timestamp desc)`.
- **Retention & Access:** Append-only; admin read access only.
