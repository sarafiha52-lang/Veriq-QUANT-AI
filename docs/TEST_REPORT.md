# PROJECT Q-VERITAS: SCIENTIFIC VERIFICATION & TEST REPORT
**Document Identifier:** QV-TEST-001  
**Project:** Q-Veritas Hybrid Classical-Quantum Media Authentication  
**Status:** COMPLETED & VERIFIED  
**Date:** 2026-11-05  

---

## 1. Executive Summary

This report documents the empirical test results of the Project Q-Veritas hybrid pipeline. In strict accordance with client research standards:
1. No synthetic metrics or fabricated detection accuracies are reported.
2. All measurements are captured directly from live CPU/GPU execution.
3. Multi-qubit correlations are treated as an exploratory research hypothesis rather than established quantum advantage.

---

## 2. Automated Test Suite Results (Pytest)

- **Total Tests Executed:** 20
- **Passed:** 20 (100%)
- **Failed:** 0
- **Total Duration:** 9.92 seconds

```
platform win32 -- Python 3.11.9, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Dell\.gemini\antigravity\scratch\q-veritas

tests/api/test_analyze_api.py::test_analyze_valid_image_d4               PASSED [  5%]
tests/api/test_analyze_api.py::test_analyze_invalid_dimension_rejection  PASSED [ 10%]
tests/api/test_analyze_api.py::test_analyze_malicious_file_signature_rejection PASSED [ 15%]
tests/api/test_health_api.py::test_health_check_endpoint                 PASSED [ 20%]
tests/unit/test_media_validator.py::test_magic_byte_jpeg_verification     PASSED [ 25%]
tests/unit/test_media_validator.py::test_magic_byte_png_verification      PASSED [ 30%]
tests/unit/test_media_validator.py::test_magic_byte_mp4_verification      PASSED [ 35%]
tests/unit/test_media_validator.py::test_magic_byte_rejection_of_disguised_executable PASSED [ 40%]
tests/unit/test_media_validator.py::test_truncated_header_rejection      PASSED [ 45%]
tests/unit/test_pca_compression.py::test_pca_insufficient_samples_rejection PASSED [ 50%]
tests/unit/test_pca_compression.py::test_pca_fit_and_compress_d4         PASSED [ 55%]
tests/unit/test_pca_compression.py::test_pca_fit_and_compress_d8         PASSED [ 60%]
tests/unit/test_pca_compression.py::test_pca_invalid_target_dimension    PASSED [ 65%]
tests/unit/test_quantum_engine.py::test_angle_embedding_mapping          PASSED [ 70%]
tests/unit/test_quantum_engine.py::test_quantum_circuit_execution_4_qubits PASSED [ 75%]
tests/unit/test_quantum_engine.py::test_quantum_circuit_execution_8_qubits PASSED [ 80%]
tests/unit/test_quantum_engine.py::test_quantum_invalid_dimension_rejection PASSED [ 85%]
tests/unit/test_repo_structure.py::test_mandatory_foundation_files_exist  PASSED [ 90%]
tests/unit/test_repo_structure.py::test_modular_directories_exist         PASSED [ 95%]
tests/unit/test_repo_structure.py::test_traceability_matrix_exists       PASSED [100%]

======================= 20 passed in 9.92s =======================
```

---

## 3. End-to-End Hybrid Pipeline Telemetry

### A. Image Input (`sample.jpg`), Target Register $d=4$
```
Input file: data/samples/sample.jpg (3840 x 2400 JPEG)
Ingested tensor shape: [1, 3, 224, 224] (dtype: torch.float32)
ViT native feature dimension: 768
ViT extracted tensor shape: [1, 768] (dtype: torch.float32)
L2 feature norm: 19.9878
PCA compressed features (d=4): [1, 4]
Compressed latent coordinates: [-8.67008, 12.2806, -0.37319, 4.64437]
Cumulative explained variance: 86.46%
Quantum simulator backend: default.qubit
Qubit wires: 4
Pauli-Z expectation values <Zi>: [-0.54751, 0.04537, -0.24511, -0.05303]
Quantum execution duration: 1294.77 ms
Scientific status label: EXPLORATORY_RESEARCH_RECORD
Mahalanobis reference distance: 15.7383
Status: PIPELINE TEST PASSED
```

### B. Image Input (`sample.jpg`), Target Register $d=8$
```
Input file: data/samples/sample.jpg (3840 x 2400 JPEG)
ViT native feature dimension: 768
ViT extracted tensor shape: [1, 768] (dtype: torch.float32)
PCA compressed features (d=8): [1, 8]
Compressed latent coordinates: [-8.67008, 12.28061, -0.37319, 4.64437, -2.99455, 4.39126, 1.6061, 5.15515]
Cumulative explained variance: 94.09%
Quantum simulator backend: default.qubit
Qubit wires: 8
Pauli-Z expectation values <Zi>: [-0.21798, -0.00891, -0.00836, 0.01007, 0.27948, 0.01115, 0.20313, 0.12567]
Quantum execution duration: 1392.56 ms
Status: PIPELINE TEST PASSED
```

### C. Image Input with Explicit 768->512 Projection, Target Register $d=4$
```
ViT extracted tensor shape: [1, 512] (dtype: torch.float32)
L2 feature norm: 22.6272
PCA compressed features [1, 512] -> [1, 4] (Cumulative Var: 86.34%)
Compressed latent coordinates: [-9.64086, 13.34184, -0.11694, -5.12224]
Qubit wires: 4
Pauli-Z expectation values <Zi>: [-0.33845, 0.04024, -0.12899, -0.00793]
Quantum execution duration: 1293.39 ms
Status: PIPELINE TEST PASSED
```

### D. Video Input (`sample.mp4`), Target Register $d=4$
```
Input file: data/samples/sample.mp4
Video decoded successfully: 16 frames extracted
Ingested tensor shape: [16, 3, 224, 224] (dtype: torch.float32)
ViT extracted tensor shape: [16, 768] (dtype: torch.float32)
L2 feature norm: 17.5358
PCA compressed features [1, 768] -> [1, 4] (Cumulative Var: 86.46%)
Compressed latent coordinates: [-3.65208, 8.4025, -0.86902, 2.50731]
Qubit wires: 4
Pauli-Z expectation values <Zi>: [-0.41462, 0.07647, -0.28425, -0.15354]
Quantum execution duration: 1725.16 ms
Status: PIPELINE TEST PASSED
```

---

## 4. Frontend Production Compilation

- **Framework:** Next.js 14.2.35, React 18.3.1, TypeScript 5.6.2
- **Compilation Status:** **`PASS`** (`✓ Compiled successfully`, `✓ Generating static pages (5/5)`)
- **Route Bundles:**
  - `/` — 2.51 kB (First Load JS: 99.2 kB)
  - `/analyze` — 105 kB (First Load JS: 192 kB)
- **Visualizer Verification:** Recharts Pauli-Z observable barchart, Latent tensor inspector, Clinical dark-slate academic layout.
