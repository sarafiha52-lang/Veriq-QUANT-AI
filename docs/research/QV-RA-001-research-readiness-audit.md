# Q-VERITAS Research Readiness Audit

**Document ID:** QV-RA-001  
**Status:** Initial static-code audit; not an empirical validation  
**Scope:** Repository source review only  
**Date:** 2026-12-31

## Purpose

This audit records methodology and implementation issues that must be resolved before Q-VERITAS results are presented as publication-grade evidence. No dataset was downloaded, no experiment was run, and no existing artifact was modified during this audit.

## Verified findings

### 1. Natural-media PCA fitting is not group-aware

File: `scripts/fit_pca_natural.py`

The script discovers only files directly under `--data-dir` using `glob("*")`, then randomly partitions individual image files. It does not recurse through nested dataset folders and does not group samples by source video, subject, or identity. If multiple frames or related images from the same source are present, related samples can be split across fitting and holdout partitions.

**Required correction:** accept a provenance manifest with stable group/source identifiers; split groups rather than individual images; verify disjoint group sets; record exact included/excluded sample IDs and hashes. Do not fit empirical PCA on evaluation/test groups.

### 2. Comparative benchmark defaults to synthetic PCA

File: `backend/services/benchmarks/quantum_classical_benchmark.py`

`prepare_split_latents()` calls `PCAReducer.compress()` without a `corpus_type`, so it uses the default `synthetic_calibration` artifact. This means the comparative benchmark does not automatically use the empirical natural-media PCA artifacts even if they exist.

**Required correction:** make PCA corpus/artifact selection explicit in the benchmark configuration and report metadata. For an empirical experiment, require the empirical artifact and fail closed if it is missing; never silently fall back to synthetic calibration.

### 3. Qiskit Aer readout appears to use basis-state probabilities, not qubit marginals

File: `backend/services/benchmarks/quantum_classical_benchmark.py`

The Qiskit feature extraction uses `probs[:n_qubits]`. These are probabilities for the first computational-basis states, not the per-qubit marginal probabilities. The intended marginal for qubit (q) must sum probabilities of all basis states whose bit (q) is 1, with bit ordering explicitly tested against Qiskit's convention.

**Required correction:** compute and unit-test true per-qubit marginals; document endianness and compare against known small circuits.

### 4. The fixed PennyLane circuit is a quantum reservoir, not a trained VQC

File: `backend/services/benchmarks/quantum_classical_benchmark.py`

The method named `benchmark_pennylane_vqc()` initializes StronglyEntanglingLayers weights from a fixed seeded random distribution and does not optimize them. Only a classical logistic-regression readout is fitted.

**Required correction:** use unambiguous naming such as fixed quantum reservoir / random fixed ansatz; reserve “trainable VQC” for the separately optimized circuit. Report quantum circuit parameters as fixed, and readout parameters separately.

### 5. Trainable VQC assumes exactly three classes

File: `backend/services/benchmarks/quantum_classical_benchmark.py`

The trainable model creates a linear head with three outputs. A binary dataset will not match this fixed output dimension, and the benchmark does not currently establish a shared label protocol across datasets.

**Required correction:** derive output size from training labels, validate class coverage in train/validation/test, and explicitly define the primary task and cross-dataset label mapping before running experiments.

### 6. Existing source-group split utility needs dataset-specific validation

File: `backend/services/dataset/split_generator.py`

The split utility groups by `source_id`, which is a useful safeguard, but it assigns a source to one “primary label” selected alphabetically when a source has multiple labels. This is not necessarily a valid stratification strategy for mixed-label source groups and can produce class imbalance or missing classes in partitions.

**Required correction:** validate group/class composition and report per-split class counts; use a documented group-aware stratification strategy suitable for the dataset structure. Fail clearly if a required class is absent from a split.

## Experiment protocol decisions required

1. Define whether the primary task is binary (authentic vs manipulated) or three-class. The same task definition must be used for each comparison; do not treat “AI-generated” as interchangeable with face manipulation.
2. Keep FaceForensics++ as the development/source benchmark and Celeb-DF v2 as a separate external validation dataset if that is the preregistered design.
3. Split by original video/source identity before frame extraction. Frames from the same source video must not cross train/validation/test boundaries.
4. Fit scaling and any learned preprocessing only on training/reference data. Keep validation for model selection/calibration and test for final evaluation.
5. Compare classical and quantum models on identical samples, features, splits, label mappings, and repeated seeds.
6. Report accuracy, macro precision/recall/F1, suitable ROC-AUC, confusion matrices, sample counts, runtime, simulator/backend, and uncertainty intervals where feasible.
7. State explicitly that simulator-based results are not evidence of quantum computational advantage.

## Data and compute gate

Before downloading or processing datasets:
- verify official access and applicable research-use terms for each dataset;
- inspect available disk capacity and compute resources;
- create a dataset manifest with provenance, hashes, source/group IDs, labels, and split assignments;
- avoid storing restricted datasets in the public Git repository.

## Audit boundary

This document is based on static source inspection. It does not assert that FaceForensics++ or Celeb-DF v2 are present locally, does not report empirical model performance, and does not certify the current prototype as a validated deepfake detector.

## Next implementation phase

Review CI results for the current branch, add direct regression coverage for the manifest-driven natural PCA fitting workflow and PCA corpus selection, then run the tests before considering merge. Empirical FaceForensics++ and Celeb-DF v2 validation remains a separate data-and-compute-gated phase.


## Implementation update — 2026-12-31

The following targeted corrections have been committed to this audit branch:

- Qiskit statevector features now calculate per-qubit P(1) marginals by summing all basis-state probabilities with Qiskit's little-endian bit indexing. Regression tests cover a computational-basis state and a Bell state.
- The comparative benchmark selects synthetic PCA only for the named synthetic calibration dataset; other dataset manifests require the provenance-checked empirical natural-media PCA artifact.
- The trainable PennyLane VQC derives its output dimension from the training labels, encodes arbitrary class labels, rejects test labels absent from training, and fails closed on non-finite gradients.
- Benchmark conclusions report the actual number of evaluated model configurations rather than a fixed count.
- Group stratification now uses each source's complete label signature instead of silently assigning a multi-label source to its alphabetically first label. A regression test verifies mixed-label source isolation.

These are code-level corrections, not empirical validation. The natural PCA fitting script now requires a manifest with verified, disjoint source-group train/validation/test IDs, fits only the training partition, verifies actual source disjointness and path containment, and refuses to silently skip unreadable images. This revised script has not yet been executed against an approved natural-media corpus. No FaceForensics++ or Celeb-DF v2 experiment has been run as part of this update.


## Additional safeguards and protocol — 2026-12-31

- The natural-media PCA fitting script now checks all four expected d=4/d=8 artifact and metadata paths before feature extraction. If any output already exists, it fails closed and instructs the operator to use a new versioned output directory; it does not overwrite prior artifacts.
- Regression coverage was added for explicit synthetic-vs-empirical PCA artifact selection, missing empirical metadata, provenance mismatch, and the natural-PCA output preservation guard.
- The preregistered-protocol draft `QV-EXP-001-preregistered-protocol.md` defines the primary task as binary authentic-vs-manipulated detection. AI-generated media is explicitly a separate exploratory task and is not silently mapped into the primary label space.
- The protocol specifies source-video group isolation, train-only PCA fitting, fixed external validation on Celeb-DF v2, identical model inputs/splits, reproducibility metadata, metrics, uncertainty reporting, and claim boundaries.

These additions remain design/code-level preparation. They do not create empirical results, confer dataset access, or establish quantum advantage.


- Natural-media PCA input files are now checked against the manifest's recorded file size and SHA-256 before feature extraction. Regression tests cover valid files, size/hash mismatches, and path traversal attempts. This strengthens input integrity but does not replace dataset license/access review or source-group validation.
