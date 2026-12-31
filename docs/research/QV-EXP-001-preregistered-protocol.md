# QV-EXP-001 — Preregistered Experimental Protocol

**Protocol version:** 1.0-draft  
**Protocol date:** 2026-12-31  
**Status:** Design specification; not preregistered externally and not an empirical result  
**Implementation branch:** `research/phase-01-methodology-audit`

## 1. Research question

Under a controlled, source-disjoint evaluation, how do classical machine-learning baselines compare with simulator-based quantum feature models on a low-dimensional representation of face media, when all models receive the same ViT-B/16-derived features and the same train/validation/test examples?

**Null position:** no quantum computational advantage is assumed. A simulator running on a classical computer is not evidence of a hardware quantum speedup.

## 2. Scope and task definition

### Primary task — binary face-manipulation detection

The primary task is **authentic vs manipulated**. It is the common task intended for the FaceForensics++ development benchmark and the separate Celeb-DF v2 external validation.

- `authentic` maps to binary label 0.
- `manipulated` maps to binary label 1.
- `ai_generated` and `unknown` are excluded from the primary task and must not be silently remapped to manipulated.
- Samples without an unambiguous binary label are excluded with a recorded reason and count.

The three-class `authentic / manipulated / ai_generated` capability is a separate exploratory task. It must have its own dataset manifest, class definitions, splits, metrics, and report. Its results must not be pooled with or substituted for the primary binary experiment.

### Dataset roles

- **FaceForensics++:** primary development/source benchmark, subject to approved access and the exact compression/manipulation protocol being recorded.
- **Celeb-DF v2:** external validation dataset. It is not to be used for model fitting, feature/PCA fitting, hyperparameter selection, threshold tuning, or repeated model selection.

The final manuscript must state exact dataset versions, subsets, compression settings, manipulation types, access dates, licenses/terms, and exclusions actually used. If access or terms prevent any intended operation, report that limitation rather than bypassing it.

## 3. Unit of partition and leakage prevention

1. Build the source/video-level manifest before frame extraction or sampling.
2. Assign each original source video (and any paired manipulated derivative that could reveal the same underlying source) to exactly one partition.
3. No frames, crops, identities, source videos, or paired derivatives from the same leakage group may cross train, validation, and test.
4. Persist the exact item IDs, group IDs, labels, split assignments, relative paths, file sizes, and SHA-256 hashes in the manifest.
5. Verify disjoint source-group sets across partitions. A failed or unverifiable leakage check blocks the run.
6. Report per-split counts by class, source group, manipulation method, and compression setting. Do not silently rebalance or drop classes after inspecting test performance.

## 4. Feature extraction and PCA

- Backbone: ViT-B/16, using the pinned torchvision pretrained-weight identifier recorded in the run manifest.
- Input preprocessing: RGB conversion, resize to 224×224, and the exact pretrained-weight normalization transform. Record the code revision and transform configuration.
- Feature vector: 768 dimensions unless a separately preregistered projection is evaluated.
- PCA targets: d=4 and d=8, evaluated as separate conditions.
- Fit PCA exclusively on the primary training/reference partition. Validation and test data must never be included in PCA fitting.
- Any centering, scaling, feature selection, or learned preprocessing must be fitted on training data only.
- The empirical PCA artifact must declare `empirical_natural_media`, dataset provenance, manifest hash, train sample/source counts, seed, explained variance, component scales, and artifact SHA-256.
- Synthetic PCA artifacts may be used only for synthetic calibration/smoke tests. They cannot support empirical FaceForensics++ or Celeb-DF claims.
- Preserve each artifact and its metadata. Use a new versioned output directory for every new fit; never overwrite a previous run.

## 5. Models and fair comparison

Every model in a comparison receives the same compressed training, validation, and test matrices and identical labels.

### Classical baselines
- Logistic Regression.
- RBF Support Vector Classifier.
- Multi-layer Perceptron.

### Quantum/simulator conditions
- Fixed PennyLane quantum reservoir with a classical readout. The circuit parameters are fixed; this is not a trainable VQC.
- Qiskit Aer simulator reservoir/readout, with per-qubit marginal features computed from the full statevector distribution and bit ordering covered by tests.
- Trainable PennyLane VQC, reported separately from the fixed reservoir.

For each condition, report circuit qubits, layers/depth, parameter count (separate circuit and classical readout counts where applicable), simulator/backend, shots or statevector mode, optimizer, epochs, initialization, and seed. Do not compare a trainable quantum model with a fixed classical baseline without clearly identifying the optimization-budget difference.

Hyperparameters are selected using training/validation data only. Freeze the final configuration before evaluating the held-out test split. No test-set-driven tuning is allowed.

## 6. Repeated runs and randomness

- Use a fixed, published seed list for model initialization and stochastic training. The current project default seed is 42; the final seed list must be committed before empirical runs.
- Use the exact same split IDs for all model families and both PCA dimensions.
- If repeated training seeds are used, report every seed and aggregate mean and standard deviation. Do not report only the best seed.
- The data split is fixed and is not regenerated per model.
- Record deterministic settings and note any nondeterministic GPU, library, or simulator behavior.

## 7. Outcomes and statistical reporting

### Primary outcome
- Test macro-F1 for binary manipulated-vs-authentic classification.

### Secondary outcomes
- Accuracy, balanced accuracy, precision, recall, ROC-AUC (when class support permits), confusion matrix, and per-class support.
- Inference latency per sample and total wall-clock runtime.
- Training time, peak memory where measurable, model/circuit parameter counts, and simulator overhead.
- Performance at a fixed operating threshold selected on validation data only, if thresholded operating characteristics are reported.

Report sample and source-group counts with every metric. Provide uncertainty intervals (preferably source-group-aware bootstrap intervals) and paired comparisons on identical test examples. If a metric is undefined due to class support, report it as undefined and explain why. Avoid claims of statistical significance unless a suitable prespecified test and assumptions are documented.

## 8. Compute and runtime record

Each run must record:
- CPU model and logical cores; GPU model and memory if used.
- RAM, accelerator availability, operating system, Python version.
- Exact dependency lock/requirements and package versions.
- Git commit SHA, dirty/clean working tree state, command line, environment configuration excluding secrets.
- Dataset manifest SHA-256 and data access/provenance record.
- Model configuration, seeds, timestamps, per-stage runtime, peak memory where available.
- Whether execution used a classical simulator or actual quantum hardware. Hardware claims require independently verifiable device/provider/job metadata.

Never place API keys, credentials, restricted dataset files, or private access tokens in the manifest or public repository.

## 9. Run status and result integrity

Use only these status values:

- `planned`: protocol exists; no run started.
- `blocked_access`: dataset permission or data availability is missing.
- `blocked_compute`: approved data exists but adequate compute is unavailable.
- `running`: execution started and is not complete.
- `completed`: all required outputs and integrity checks exist.
- `failed`: execution failed; preserve logs and partial outputs.
- `excluded`: run excluded with a documented reason.

A run is not `completed` unless it contains a manifest, configuration, logs, metrics, predictions, model/artifact hashes, and a reproducible command. Synthetic smoke tests must be labelled `synthetic` and must never be presented as primary empirical evidence.

## 10. Results table template

Populate only from saved run outputs. Do not fill placeholders with estimates.

| Dataset / split | PCA d | Model | Test N | Macro-F1 | Accuracy | ROC-AUC | Runtime | Seed(s) |
|---|---:|---|---:|---:|---:|---:|---:|---|
| FaceForensics++ / test | 4 | Logistic Regression | — | — | — | — | — | — |
| FaceForensics++ / test | 4 | RBF SVC | — | — | — | — | — | — |
| FaceForensics++ / test | 4 | MLP | — | — | — | — | — | — |
| FaceForensics++ / test | 4 | PennyLane fixed reservoir | — | — | — | — | — | — |
| FaceForensics++ / test | 4 | Qiskit Aer reservoir | — | — | — | — | — | — |
| FaceForensics++ / test | 4 | Trainable VQC | — | — | — | — | — | — |
| Celeb-DF v2 / external | 4 | Same frozen model set | — | — | — | — | — | — |

Repeat for d=8. External validation must use the frozen model and preprocessing pipeline from the primary dataset. Do not retrain on Celeb-DF v2.

## 11. Publication and claim boundaries

The manuscript may claim only what the saved experiment outputs support. A higher score on a small dataset or simulator does not establish quantum advantage. A simulator-based implementation may support a comparison of model behavior and computational overhead, but not a claim of quantum speedup.

The following remain required before a publication-grade empirical claim:
- approved dataset access and documented terms;
- verified source-disjoint manifests;
- adequate compute and complete runs;
- external validation without tuning leakage;
- uncertainty/statistical analysis;
- independent review of protocol, code, and result integrity.

## 12. Current status

This document defines the intended protocol; it is not evidence that the protocol has been externally preregistered or executed. As of this document's creation, no FaceForensics++ or Celeb-DF v2 empirical results are asserted. The experiment remains `planned` until dataset access and compute gates are satisfied.
