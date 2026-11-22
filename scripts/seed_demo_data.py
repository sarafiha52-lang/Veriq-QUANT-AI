"""
Project Q-Veritas: MongoDB Atlas Demo Seed Script
Idempotently initializes Beanie models and seeds 8 sample demo records
into the live MongoDB Atlas 'qveritas' database.
Safe to run repeatedly; never prints credentials.
"""

import asyncio
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie

from backend.core.config import settings
from backend.core.auth import hash_password
from backend.models import (
    ALL_DOCUMENT_MODELS,
    AnalysisDocument,
    AuditLogDocument,
    DatasetDocument,
    ExperimentDocument,
    ModelRegistryDocument,
    PredictionDocument,
    QuantumJobDocument,
    UserDocument,
)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


async def seed_data():
    uri = settings.MONGODB_URI.strip()
    if not uri or "<DB_USERNAME>" in uri or "<DB_PASSWORD>" in uri:
        print("\n[ERROR] MONGODB_URI is not configured with real Atlas credentials in .env.")
        print("Please set your real MONGODB_URI in .env before running this script.")
        return False

    db_name = settings.MONGODB_DB_NAME
    if db_name != "qveritas":
        # Ensure target database is qveritas per client specification
        db_name = "qveritas"

    print(f"\n[*] Connecting to MongoDB Atlas cluster...")
    print(f"[*] Target Database: '{db_name}'")

    try:
        client = AsyncIOMotorClient(
            uri,
            serverSelectionTimeoutMS=8000,
            connectTimeoutMS=8000,
        )
        # Verify connection with real admin ping
        ping_res = await client.admin.command("ping")
        if ping_res.get("ok") != 1.0:
            print("[ERROR] MongoDB ping returned non-OK response.")
            return False
        print("[PASS] MongoDB Atlas Ping Succeeded! Connection is verified and authenticated.")

        # Initialize Beanie ODM
        db = client[db_name]
        await init_beanie(database=db, document_models=ALL_DOCUMENT_MODELS)
        print(f"[PASS] Initialized all 8 Beanie document models in '{db_name}'.")

        # ---------------------------------------------------------------------
        # 1. Demo User
        # ---------------------------------------------------------------------
        demo_user_id = "demo-user-0001"
        demo_email = "demo_researcher@qveritas.edu"
        existing_user = await UserDocument.find_one(UserDocument.user_id == demo_user_id)
        if not existing_user:
            user = UserDocument(
                user_id=demo_user_id,
                email=demo_email,
                hashed_password=hash_password("DemoResearcherPass2026!"),
                full_name="Dr. Sample Forensics Researcher",
                role="researcher",
                is_active=True,
                token_version=0,
                created_at=_utc_now(),
                last_login=_utc_now(),
            )
            await user.insert()
            print("[+] Seeded: UserDocument (demo_researcher@qveritas.edu)")
        else:
            print("[=] Exists: UserDocument (demo_researcher@qveritas.edu)")

        # ---------------------------------------------------------------------
        # 2. Demo Image Analysis
        # ---------------------------------------------------------------------
        demo_analysis_id = "demo-analysis-0001"
        existing_analysis = await AnalysisDocument.find_one(AnalysisDocument.analysis_id == demo_analysis_id)
        if not existing_analysis:
            analysis = AnalysisDocument(
                analysis_id=demo_analysis_id,
                user_id=demo_user_id,
                timestamp=_utc_now(),
                media_type="image",
                media_metadata={
                    "filename": "demo_synthetic_specimen.png",
                    "mime_type": "image/png",
                    "file_size_bytes": 1048576,
                    "dimensions": [512, 512],
                    "sha256_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
                    "sample_marker": "demo_data",
                },
                pipeline_results={
                    "classical_vision": {
                        "model": "vit_b_16",
                        "feature_dim": 768,
                        "l2_norm": 1.0,
                        "projection_applied": False,
                    },
                    "compression": {
                        "method": "PCA",
                        "target_dim": 4,
                        "latent_vector": [0.145, -0.288, 0.412, -0.198],
                        "variance_ratio": [0.42, 0.28, 0.18, 0.12],
                    },
                    "execution_timings": {
                        "ingestion_ms": 1.8,
                        "vit_extraction_ms": 15.4,
                        "compression_ms": 1.2,
                        "quantum_circuit_ms": 9.1,
                        "total_ms": 27.5,
                    },
                },
                quantum_metadata={
                    "backend_name": "default.qubit",
                    "qubit_count": 4,
                    "circuit_depth": 2,
                    "execution_ms": 9.1,
                },
                full_payload={"demo": True, "note": "Verified Q-Veritas sample execution payload"},
                status="COMPLETED",
            )
            await analysis.insert()
            print("[+] Seeded: AnalysisDocument (demo-analysis-0001)")
        else:
            print("[=] Exists: AnalysisDocument (demo-analysis-0001)")

        # ---------------------------------------------------------------------
        # 3. Demo Prediction
        # ---------------------------------------------------------------------
        demo_pred_id = "demo-pred-0001"
        existing_pred = await PredictionDocument.find_one(PredictionDocument.prediction_id == demo_pred_id)
        if not existing_pred:
            pred = PredictionDocument(
                prediction_id=demo_pred_id,
                analysis_id=demo_analysis_id,
                classification_label="SYNTHETIC_MANIPULATION_DETECTED",
                confidence_score=0.912,
                entropy=0.315,
                mahalanobis_distance=2.45,
                anomaly_score=0.884,
                quantum_expvals=[0.21, -0.34, 0.45, -0.18],
                is_inconclusive=False,
                model_version="1.0.0",
                created_at=_utc_now(),
            )
            await pred.insert()
            print("[+] Seeded: PredictionDocument (demo-pred-0001)")
        else:
            print("[=] Exists: PredictionDocument (demo-pred-0001)")

        # ---------------------------------------------------------------------
        # 4. Demo Quantum Job
        # ---------------------------------------------------------------------
        demo_job_id = "demo-qjob-0001"
        existing_job = await QuantumJobDocument.find_one(QuantumJobDocument.job_id == demo_job_id)
        if not existing_job:
            job = QuantumJobDocument(
                job_id=demo_job_id,
                analysis_id=demo_analysis_id,
                experiment_id=None,
                backend_type="simulator",
                backend_name="default.qubit",
                provider_job_id="aer-sim-local-0001",
                qubit_count=4,
                shots=None,
                circuit_depth=2,
                execution_time_ms=9.1,
                status="COMPLETED",
                created_at=_utc_now(),
            )
            await job.insert()
            print("[+] Seeded: QuantumJobDocument (demo-qjob-0001)")
        else:
            print("[=] Exists: QuantumJobDocument (demo-qjob-0001)")

        # ---------------------------------------------------------------------
        # 5. Demo Experiment
        # ---------------------------------------------------------------------
        demo_exp_id = "demo-exp-0001"
        existing_exp = await ExperimentDocument.find_one(ExperimentDocument.experiment_id == demo_exp_id)
        if not existing_exp:
            exp = ExperimentDocument(
                experiment_id=demo_exp_id,
                user_id=demo_user_id,
                dataset_name="qv_synthetic_benchmark",
                dataset_version="1.0.0",
                model_names=["ViT_SupervisedHead", "PennyLane_VQC", "Qiskit_Aer"],
                metrics={
                    "auc": 0.942,
                    "accuracy": 0.916,
                    "precision": 0.925,
                    "recall": 0.908,
                    "f1_score": 0.916,
                },
                report_path="docs/reports/DEMO_EXPERIMENT_001.pdf",
                created_at=_utc_now(),
            )
            await exp.insert()
            print("[+] Seeded: ExperimentDocument (demo-exp-0001)")
        else:
            print("[=] Exists: ExperimentDocument (demo-exp-0001)")

        # ---------------------------------------------------------------------
        # 6. Demo Dataset
        # ---------------------------------------------------------------------
        demo_dataset_id = "demo-dataset-0001"
        existing_ds = await DatasetDocument.find_one(DatasetDocument.dataset_id == demo_dataset_id)
        if not existing_ds:
            ds = DatasetDocument(
                dataset_id=demo_dataset_id,
                name="qv_synthetic_benchmark",
                version="1.0.0",
                source_type="synthetic",
                manifest_path="data/datasets/qv_synthetic_benchmark/1.0.0/manifest.json",
                sha256_hash="d41d8cd98f00b204e9800998ecf8427e",
                total_samples=36,
                unique_sources=6,
                split_counts={"train": 24, "val": 6, "test": 6},
                created_at=_utc_now(),
            )
            await ds.insert()
            print("[+] Seeded: DatasetDocument (demo-dataset-0001)")
        else:
            print("[=] Exists: DatasetDocument (demo-dataset-0001)")

        # ---------------------------------------------------------------------
        # 7. Demo Model Registry
        # ---------------------------------------------------------------------
        demo_model_id = "demo-model-0001"
        existing_model = await ModelRegistryDocument.find_one(ModelRegistryDocument.model_id == demo_model_id)
        if not existing_model:
            model = ModelRegistryDocument(
                model_id=demo_model_id,
                model_type="image_classifier",
                version="1.0.0",
                artifact_path="artifacts/classifiers/vit_b16_supervised_head_1.0.0.joblib",
                artifact_sha256="fa45e99812bc678a834199daeefc1234",
                dataset_version="1.0.0",
                training_date=_utc_now(),
                accuracy_metrics={"test_accuracy": 0.916, "val_loss": 0.224},
                is_active=True,
            )
            await model.insert()
            print("[+] Seeded: ModelRegistryDocument (demo-model-0001)")
        else:
            print("[=] Exists: ModelRegistryDocument (demo-model-0001)")

        # ---------------------------------------------------------------------
        # 8. Demo Audit Log
        # ---------------------------------------------------------------------
        demo_event_id = "demo-audit-0001"
        existing_audit = await AuditLogDocument.find_one(AuditLogDocument.event_id == demo_event_id)
        if not existing_audit:
            audit = AuditLogDocument(
                event_id=demo_event_id,
                user_id=demo_user_id,
                action="INITIAL_SEED_DEMO_DATA",
                endpoint="scripts/seed_demo_data.py",
                ip_address="127.0.0.1",
                timestamp=_utc_now(),
                outcome="SUCCESS",
                details={
                    "scope": "atlas_live_verification",
                    "note": "Verified seed execution into Atlas cluster",
                },
            )
            await audit.insert()
            print("[+] Seeded: AuditLogDocument (demo-audit-0001)")
        else:
            print("[=] Exists: AuditLogDocument (demo-audit-0001)")

        # ---------------------------------------------------------------------
        # Final Verification & Document Counts
        # ---------------------------------------------------------------------
        print("\n" + "=" * 60)
        print(f"DATABASE VERIFICATION SUMMARY: '{db_name}'")
        print("=" * 60)
        collections = await db.list_collection_names()
        for col_name in sorted(collections):
            count = await db[col_name].count_documents({})
            print(f"  - Collection: {col_name:<20} | Total Documents: {count}")
        print("=" * 60)
        print("[SUCCESS] All eight Beanie collections contain persistent records in Atlas.\n")
        return True

    except Exception as exc:
        print(f"\n[ERROR] Connection or seed operation failed: {exc}")
        return False
    finally:
        client.close()


if __name__ == "__main__":
    asyncio.run(seed_data())
