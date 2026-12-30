import sys
from pathlib import Path

# Ensure project root is at the head of sys.path during test execution
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


import asyncio
import pytest


@pytest.fixture
def fake_analysis_worker(monkeypatch):
    """Replace expensive ViT/VQC inference with a schema-faithful worker for API tests."""
    from backend.api.routes import analyze as analyze_module
    from backend.core.config import settings
    from backend.schemas.analysis import AnalysisResult, AnalysisExecutionTimings, ScientificEvaluation
    from backend.schemas.media import MediaMetadata
    from backend.schemas.vision import ViTFeatureResponse, TensorStats
    from backend.schemas.compression import CompressionResponse
    from backend.schemas.quantum import QuantumAnalyticsResponse

    monkeypatch.setattr(
        analyze_module,
        "inference_semaphore",
        asyncio.Semaphore(settings.MAX_CONCURRENT_ANALYSIS_REQUESTS),
    )

    async def noop_persist(**kwargs):
        return None

    monkeypatch.setattr(analyze_module, "persist_image_analysis", noop_persist)

    def fake_worker(file_path, mime_type, media_type, target_dim, apply_512_projection):
        frame_count = 16 if media_type == "video" else 1
        try:
            return AnalysisResult(
                analysis_id="qv-api-test-analysis",
                timestamp="2026-12-29T00:00:00+00:00",
                media_metadata=MediaMetadata(
                    filename=file_path.name,
                    mime_type=mime_type,
                    file_size_bytes=file_path.stat().st_size,
                    media_type=media_type,
                    dimensions=(32, 32),
                    frame_count=frame_count,
                ),
                classical_vision=ViTFeatureResponse(
                    model="vit_b_16",
                    native_feature_dim=768,
                    extracted_shape=[frame_count, 768],
                    l2_norm=1.0,
                    projection_applied=apply_512_projection,
                    intermediate_dim=512 if apply_512_projection else None,
                    feature_summary=TensorStats(mean=0.0, std=1.0, min_val=-1.0, max_val=1.0),
                ),
                compression=CompressionResponse(
                    method="PCA",
                    target_dim=target_dim,
                    compressed_shape=[1, target_dim],
                    latent_vector=[0.1] * target_dim,
                    cumulative_variance=0.9,
                ),
                quantum_analytics=QuantumAnalyticsResponse(
                    simulator_backend="default.qubit",
                    qubit_count=target_dim,
                    ansatz="StronglyEntanglingLayers",
                    layers=2,
                    measurement_observables=[f"Z{i}" for i in range(target_dim)],
                    expectation_values=[0.1] * target_dim,
                    execution_time_ms=1.0,
                ),
                scientific_evaluation=ScientificEvaluation(
                    classification_label="EXPLORATORY_RESEARCH_RECORD",
                    reference_distance_mahalanobis=0.1,
                    anomaly_score_normalized=0.2,
                    baseline_comparison={"confidence": 0.8, "entropy": 0.2},
                ),
                execution_timings=AnalysisExecutionTimings(
                    validation_ms=1.0,
                    ingestion_ms=1.0,
                    vit_extraction_ms=1.0,
                    compression_ms=1.0,
                    quantum_circuit_ms=1.0,
                    total_ms=5.0,
                ),
            )
        finally:
            analyze_module.cleanup_staged_file(file_path)

    monkeypatch.setattr(analyze_module, "_execute_pipeline_worker", fake_worker)
    return fake_worker
