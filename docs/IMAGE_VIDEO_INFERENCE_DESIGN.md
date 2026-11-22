# Q-Veritas — Image & Video Inference Design

**Document Identifier:** QV-INFERENCE-DESIGN-001  
**Date:** November 12, 2026  
**Baseline Commit:** `42771f3`

---

## 1. Image Inference Pipeline (`/api/v1/analyze`)

**Entrypoint:** `backend/api/routes/analyze.py` → `HybridAnalysisPipeline.process_media()` (`backend/pipelines/hybrid_pipeline.py`).

### Step-by-Step Flow
1. **BFF & Ingress Guardrails:**
   - Next.js BFF (`frontend/app/api/analyze/route.ts`) enforces `multipart/form-data` (`415` otherwise), validates `target_dim` $\in \{4, 8\}$, and injects `X-API-Key` server-side.
   - FastAPI enforces SlowAPI rate limiting (`30/minute`), `asyncio.Semaphore(2)`, and a bounded `ThreadPoolExecutor(max_workers=2)` with `ANALYSIS_TIMEOUT_SECONDS = 30.0`.
2. **Magic-Byte Validation & Staging:**
   - `validate_and_stage_upload()` (`backend/services/media/validator.py`) checks file size ($\le 20\text{ MB}$), verifies magic bytes (PNG/JPEG), and writes to a UUID-named file in `tmp/qv_scratch/`.
3. **Classical Vision Feature Extraction:**
   - `vit_extractor.py` extracts a 768-dim `[CLS]` embedding using PyTorch ViT-B/16 (with optional 512-dim projection).
4. **PCA Dimensionality Reduction:**
   - `pca_reducer.py` loads `artifacts/pca/pca_vit_d4.joblib` or `d8.joblib` (or `p512` variants) to compress features to `target_dim` $\in \{4, 8\}$.
5. **Quantum Circuit Execution:**
   - `quantum/encoders/angle_encoder.py` applies calibrated `arctan` angle encoding.
   - `backend/services/quantum/pennylane_engine.py` executes `StronglyEntanglingLayers` on `default.qubit` (`seed=42`) and measures Pauli-Z expectations $\langle Z_i \rangle$.
6. **Scientific Evaluation & Calibration:**
   - `compute_scientific_evaluation()` combines Mahalanobis reference distance, normalized anomaly score, and the supervised head (`artifacts/classifiers/vit_b16_supervised_head_1.0.0.joblib`) with `uncertainty_calibrator.py` rejection thresholds.
7. **Cleanup:**
   - `_execute_pipeline_worker()` runs `cleanup_staged_file(file_path)` in a `finally:` block (with Windows NTFS lock retry) after all PIL/PyTorch handles close.

---

## 2. Video Temporal Inference Pipeline (`/api/v1/analyze/video`)

**Entrypoint:** `backend/api/routes/analyze.py` → `TemporalVideoAnalyzer.analyze_video()` (`backend/services/video_forensics/temporal_analyzer.py`).

### Step-by-Step Flow
1. **Validation & Staging:**
   - Enforces MP4 magic-byte validation and upload ceiling; stages ephemerally to `tmp/qv_scratch/`.
2. **Frame Sampling (OpenCV):**
   - Extracts up to `MAX_VIDEO_FRAMES_EXTRACT = 16` uniformly spaced frames from the video stream.
3. **Per-Frame ViT Embeddings:**
   - Extracts `[CLS]` 768-dim embeddings per frame, forming a sequence tensor of shape `[K, 768]` ($K \le 16$).
4. **Inter-Frame Cosine Divergence:**
   - Computes temporal frame-to-frame feature drift $\Delta(t) = 1 - \cos(f_t, f_{t-1})$ across consecutive frames.
5. **BiGRU Temporal Sequence Model:**
   - `backend/services/video_forensics/temporal_model.py` runs a 2-layer Bidirectional GRU with attention pooling and variable-length padding masks, loading `artifacts/classifiers/bigru_temporal_sequence_v1.pt`.
6. **Result & Cleanup:**
   - Returns `TemporalVideoAnalysisResult` with per-frame timeline, temporal stability metrics, and sequence classification; cleans up temporary video file in `finally:`.

---

## 3. Known Limitations & Transparency

- **BiGRU Training Status:** Although `artifacts/classifiers/bigru_temporal_sequence_v1.pt` exists on disk and passes architectural/masking tests (`tests/unit/test_temporal_model.py`), the checkpoint was initialized without training on real deepfake video corpora (FaceForensics++, Celeb-DF v2, DFDC are not on disk). Video sequence predictions must be treated as architectural demonstrations until real video training is completed.
- **Image Classifier Sample Size:** The supervised head was calibrated and evaluated on the 36-sample synthetic benchmark (`N_test = 6`, `N_val = 6 < 15`), triggering `INSUFFICIENT_VALIDATION_EVIDENCE` warnings as designed.
- **Ephemeral Persistence:** Neither image nor video analysis results are stored in a database today; results exist only in the HTTP response and client `localStorage`.
