# Q-Veritas — Database Architecture & Persistence Verification Report

**Document Identifier:** QV-DB-VERIFY-001  
**Date:** November 16, 2026  
**Status:** Schema & Model Verification: PASS | Live Atlas Verification: BLOCKED (Awaiting Environment Secret)  
**Database Name:** `qveritas`

---

## 1. Verified Document Models & Collection Schemas

All 8 collections are defined in `backend/models/documents.py` using Beanie (Pydantic v2 + Motor):

### 1. `users` (Collection: `UserDocument`)
- **Fields:** `user_id` (UUID4 str, PK), `email` (EmailStr, unique), `hashed_password` (bcrypt str), `full_name` (str), `role` (`"researcher"` | `"admin"`), `is_active` (bool), `token_version` (int), `created_at` (UTC datetime), `last_login` (Optional UTC datetime).
- **Indexes:**
  - `user_id` (Unique, ASC)
  - `email` (Unique, ASC)
- **Security:** Plaintext passwords are never stored. Bcrypt with salt is enforced. `token_version` increments on logout to immediately invalidate outstanding JWTs.

### 2. `analyses` (Collection: `AnalysisDocument`)
- **Fields:** `analysis_id` (str, PK), `user_id` (Optional str), `timestamp` (UTC datetime), `media_type` (`"image"` | `"video"`), `media_metadata` (Dict), `pipeline_results` (Dict), `quantum_metadata` (Dict), `full_payload` (Optional Dict), `status` (`"COMPLETED"` | `"FAILED"`).
- **Indexes:**
  - `analysis_id` (Unique, ASC)
  - `(user_id, timestamp desc)` (Compound index for fast user history queries)
  - `media_metadata.sha256_hash` (ASC index for media deduplication and duplicate detection)

### 3. `predictions` (Collection: `PredictionDocument`)
- **Fields:** `prediction_id` (UUID4 str, PK), `analysis_id` (str, FK to analyses), `classification_label` (str), `confidence_score` (float), `entropy` (float), `mahalanobis_distance` (float), `anomaly_score` (float), `quantum_expvals` (List[float]), `is_inconclusive` (bool), `model_version` (str), `created_at` (UTC datetime).
- **Indexes:**
  - `prediction_id` (Unique, ASC)
  - `analysis_id` (ASC)
  - `classification_label` (ASC)

### 4. `quantum_jobs` (Collection: `QuantumJobDocument`)
- **Fields:** `job_id` (UUID4 str, PK), `analysis_id` (Optional str, FK), `experiment_id` (Optional str, FK), `backend_type` (`"simulator"` | `"hardware"`), `backend_name` (str), `provider_job_id` (Optional str), `qubit_count` (int), `shots` (Optional int), `circuit_depth` (int), `execution_time_ms` (float), `status` (`"QUEUED"` | `"RUNNING"` | `"COMPLETED"` | `"FAILED"`), `created_at` (UTC datetime).
- **Indexes:**
  - `job_id` (Unique, ASC)
  - `analysis_id` (ASC)
  - `(backend_type, status)` (Compound index for hardware queue monitoring)

### 5. `experiments` (Collection: `ExperimentDocument`)
- **Fields:** `experiment_id` (str, PK), `user_id` (Optional str), `dataset_name` (str), `dataset_version` (str), `model_names` (List[str]), `metrics` (Dict[str, Any]), `report_path` (Optional str), `created_at` (UTC datetime).
- **Indexes:**
  - `experiment_id` (Unique, ASC)
  - `(user_id, created_at desc)` (Compound)
  - `dataset_name` (ASC)

### 6. `datasets` (Collection: `DatasetDocument`)
- **Fields:** `dataset_id` (UUID4 str, PK), `name` (str), `version` (str), `source_type` (`"synthetic"` | `"academic"`), `manifest_path` (str), `sha256_hash` (str), `total_samples` (int), `unique_sources` (int), `split_counts` (Dict[str, int]), `created_at` (UTC datetime).
- **Indexes:**
  - `dataset_id` (Unique, ASC)
  - `(name, version)` (Compound Unique index)

### 7. `model_registry` (Collection: `ModelRegistryDocument`)
- **Fields:** `model_id` (UUID4 str, PK), `model_type` (`"pca"` | `"image_classifier"` | `"temporal_bigru"` | `"vqc"`), `version` (str), `artifact_path` (str), `artifact_sha256` (str), `dataset_version` (str), `training_date` (UTC datetime), `accuracy_metrics` (Dict[str, Any]), `is_active` (bool).
- **Indexes:**
  - `model_id` (Unique, ASC)
  - `(model_type, version)` (Compound Unique index)
  - `(model_type, is_active)` (Compound)

### 8. `audit_logs` (Collection: `AuditLogDocument`)
- **Fields:** `event_id` (UUID4 str, PK), `user_id` (Optional str), `action` (str), `endpoint` (str), `ip_address` (str), `timestamp` (UTC datetime), `outcome` (`"SUCCESS"` | `"DENIED"` | `"ERROR"`), `details` (Dict[str, Any]).
- **Indexes:**
  - `event_id` (Unique, ASC)
  - `(user_id, timestamp desc)` (Compound)
  - `timestamp` (TTL index with `expireAfterSeconds=7776000` / 90 days automatic cleanup)

---

## 2. Multi-User Isolation Verification Evidence

The test `test_analysis_persistence_and_history_isolation` verified the following in `tests/api/test_database_and_auth_api.py`:

1. **User Registration & Token Generation:**
   - User A (`u1@qveritas.edu`) registered and obtained Token A.
   - User B (`u2@qveritas.edu`) registered and obtained Token B.
2. **Persistence Scoping:**
   - User A created Analysis `ana-test-uuid-001`. The record was inserted with `user_id = user_a.user_id`.
   - Associated `PredictionDocument` and `QuantumJobDocument` were persisted.
3. **Ledger Scoping (`GET /api/v1/history`):**
   - User A requested `/api/v1/history` with Token A -> returned 1 record (`ana-test-uuid-001`).
   - User B requested `/api/v1/history` with Token B -> returned 0 records. User A's record was completely invisible.
4. **Direct Detail Access (`GET /api/v1/history/ana-test-uuid-001`):**
   - User B attempted to fetch User A's record by known ID -> rejected with **HTTP 403 Forbidden**.
5. **Unauthorized Deletion (`DELETE /api/v1/history/ana-test-uuid-001`):**
   - User B attempted to delete User A's record -> rejected with **HTTP 403 Forbidden**.
6. **Authorized Deletion & Cascading Cleanup:**
   - User A sent delete request with Token A -> succeeded with **HTTP 200 OK** (`{"deleted": true}`).
   - Verified that `AnalysisDocument`, `PredictionDocument`, and `QuantumJobDocument` were all deleted from the database.

---

## 3. Storage Mode Reporting

Q-Veritas strictly distinguishes three persistence modes across both the API and the UI:
- **MongoDB Atlas (`connected`):** Records are written to Motor/Beanie collections, synced across sessions, and scoped by researcher ID.
- **Stateless Research (`disconnected`):** `MONGODB_URI` is not set. Analyses execute in memory and are preserved in local browser ledger without false server persistence claims.
- **Database Unavailable (`unavailable`):** MongoDB is configured but unreachable. State is reported as `degraded` on `/health`, and database-dependent endpoints return `HTTP 503 Service Unavailable`.
