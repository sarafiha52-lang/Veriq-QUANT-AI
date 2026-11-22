# Q-Veritas: Academic Benchmark Ingestion & Research Usage Guide

**Document Identifier:** QV-DATA-INGEST-001  
**Status:** ACTIVE  
**Last Updated:** November 9, 2026  

---

## 1. Ethical & Legal Access Policy

Q-Veritas is designed for academic, non-commercial media forensics research. In strict adherence to scientific ethics and licensing terms:
- **Zero Automated Scraping:** Q-Veritas does not automatically download copyright-protected or human-subject facial media from external repositories.
- **Access Verification:** Researchers must legitimately obtain access from the original dataset curators according to their institutional Terms of Use.
- **Zero Fabrication:** Datasets must never be simulated or claimed as real unless legitimately mounted and verified by SHA-256 manifest.

---

## 2. Supported Academic Benchmarks & Access Requirements

### 2.1. FaceForensics++ (TUM Visual Computing)
- **Official Repository:** [https://github.com/ondyari/FaceForensics](https://github.com/ondyari/FaceForensics)
- **Citation:** Rössler et al., *"FaceForensics++: Learning to Detect Manipulated Facial Images"*, ICCV 2019.
- **Terms:** Fill out the TUM academic request form; access is granted via official download scripts.
- **Expected Q-Veritas Directory:**
  ```text
  data/datasets/faceforensics_pp/1.0.0/
  ├── authentic/
  │   └── original_sequences/c23/
  └── manipulated/
      ├── Deepfakes/c23/
      ├── Face2Face/c23/
      ├── FaceSwap/c23/
      └── NeuralTextures/c23/
  ```

### 2.2. Celeb-DF v2 (University at Buffalo)
- **Official Repository:** [https://github.com/yuezunli/celeb-deepfakeforensics](https://github.com/yuezunli/celeb-deepfakeforensics)
- **Citation:** Li et al., *"Celeb-DF: A Large-scale Challenging Dataset for DeepFake Forensics"*, CVPR 2020.
- **Terms:** Request formal research access from University at Buffalo Media Forensic Lab.
- **Expected Q-Veritas Directory:**
  ```text
  data/datasets/celeb_df_v2/2.0.0/
  ├── authentic/
  │   ├── Celeb-real/
  │   └── YouTube-real/
  └── manipulated/
      └── Celeb-synthesis/
  ```

### 2.3. GenImage (NeurIPS 2023)
- **Official Repository:** [https://github.com/GenImage-Dataset/GenImage](https://github.com/GenImage-Dataset/GenImage)
- **Citation:** Zhu et al., *"GenImage: A Million-Scale Dataset for Detecting AI-Generated Images"*, NeurIPS 2023.
- **Terms:** Public academic research access via OpenDataLab.
- **Expected Q-Veritas Directory:**
  ```text
  data/datasets/genimage/1.0.0/
  ├── authentic/
  │   └── nature/ (ImageNet validation subset)
  └── ai_generated/
      ├── midjourney/
      ├── stable_diffusion_v1_4/
      ├── stable_diffusion_v1_5/
      └── biggan/
  ```

---

## 3. Ingestion Procedure via Q-Veritas API / Python

Once the files are placed in `data/datasets/<benchmark_name>/<version>/`, run the ingestion command:

```python
from pathlib import Path
from backend.services.dataset.ingestion import DatasetIngestionManager

manager = DatasetIngestionManager()
manifest = manager.import_local_benchmark_directory(
    source_dir=Path("data/datasets/faceforensics_pp/1.0.0"),
    benchmark_key="faceforensics_pp",
    dataset_name="faceforensics_pp",
    version="1.0.0",
    train_ratio=0.70,
    val_ratio=0.15,
    test_ratio=0.15,
    seed=42,
)

print(f"Manifest created: {manifest.total_items} items")
print(f"Leakage check passed: {manifest.splits.leakage_check_passed}")
```

The system automatically performs:
1. **SHA-256 Hashing:** Creates cryptographic fingerprint for every file.
2. **Duplicate Isolation:** Flags byte-level duplicates.
3. **Source-Level Anti-Leakage Partitioning:** Ensures all video clips or frames belonging to the same subject identity remain in the same split (zero test cross-contamination).
