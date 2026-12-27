"""
Project Q-Veritas: Experiments & Classical vs Quantum Benchmarks API Endpoints
Provides authenticated endpoints to run comparative evaluations and export research reports.
"""

from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status

from backend.core.security import require_api_key
from backend.core.auth import get_current_user
from backend.schemas.benchmark import BenchmarkComparisonReport
from backend.schemas.report import ResearchExperimentReport
from backend.schemas.classifier import CrossDatasetEvaluationReport
from backend.services.dataset.dataset_manager import DatasetManager

router = APIRouter(prefix="/experiments", tags=["Experiments"])
dataset_manager = DatasetManager()


@router.get("/benchmark", response_model=BenchmarkComparisonReport)
async def run_classical_quantum_benchmark(
    dataset_name: str = Query(default="qv_synthetic_benchmark"),
    dataset_version: str = Query(default="1.0.0"),
    target_dim: int = Query(default=4, ge=4, le=8),
    include_trainable_vqc: bool = Query(default=False, description="Include parameter-shift end-to-end trained VQC"),
    _: str = Depends(require_api_key),
    current_user=Depends(get_current_user),
):
    """
    Executes a head-to-head empirical comparison across classical and quantum models on strictly identical splits:
    1. Linear Logistic Regression (Classical)
    2. Support Vector Classifier (RBF Kernel Classical)
    3. Multi-Layer Perceptron (Neural Classical)
    4. PennyLane Quantum Reservoir / Feature Map (Quantum)
    5. Qiskit Aer Quantum Reservoir Simulation (Quantum)
    6. (Optional) PennyLane Trainable VQC with Parameter-Shift Optimization
    """
    try:
        manifest = dataset_manager.get_dataset(dataset_name, dataset_version)
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dataset '{dataset_name}' (v{dataset_version}) not found.",
        )

    dataset_root = dataset_manager.base_dir / dataset_name / dataset_version
    from backend.services.benchmarks.quantum_classical_benchmark import QuantumClassicalBenchmark

    bench = QuantumClassicalBenchmark(target_dim=target_dim)
    return bench.run_comparative_benchmark(
        manifest,
        dataset_root,
        include_trainable_vqc=include_trainable_vqc,
    )


@router.post("/evaluate", response_model=ResearchExperimentReport)
async def train_and_generate_report(
    dataset_name: str = Query(default="qv_synthetic_benchmark"),
    dataset_version: str = Query(default="1.0.0"),
    title: str = Query(default="Supervised Media Forensics Experiment"),
    export_markdown: bool = Query(default=True),
    _: str = Depends(require_api_key),
    current_user=Depends(get_current_user),
):
    """
    Trains a supervised classifier on the specified dataset and produces a complete
    reproducible research report with confusion matrix, empirical ROC coordinates, and error analysis.
    """
    try:
        manifest = dataset_manager.get_dataset(dataset_name, dataset_version)
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dataset '{dataset_name}' (v{dataset_version}) not found.",
        )

    dataset_root = dataset_manager.base_dir / dataset_name / dataset_version
    from backend.services.classifiers.image_classifier import ImageForensicsClassifier
    from backend.services.reporting.experiment_reporter import ExperimentReporter

    classifier = ImageForensicsClassifier()
    classifier.train(manifest, dataset_root)
    reporter = ExperimentReporter()

    report = reporter.generate_report(
        classifier=classifier,
        manifest=manifest,
        dataset_root=dataset_root,
        title=title,
    )

    if export_markdown:
        reporter.export_markdown(report)
        reporter.export_json(report)

    return report


@router.post("/cross-dataset-evaluate", response_model=CrossDatasetEvaluationReport)
async def evaluate_cross_dataset_generalization(
    source_dataset_name: str = Query(default="qv_synthetic_benchmark"),
    source_dataset_version: str = Query(default="1.0.0"),
    target_dataset_name: str = Query(..., description="Target dataset to test generalization on"),
    target_dataset_version: str = Query(default="1.0.0"),
    _: str = Depends(require_api_key),
    current_user=Depends(get_current_user),
):
    """
    Trains on a source dataset (or uses active model) and evaluates on a different target benchmark
    to measure empirical domain shift degradation, out-of-distribution robustness, and multi-class generalization.
    """
    try:
        source_manifest = dataset_manager.get_dataset(source_dataset_name, source_dataset_version)
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Source dataset '{source_dataset_name}' (v{source_dataset_version}) not found.",
        )

    try:
        target_manifest = dataset_manager.get_dataset(target_dataset_name, target_dataset_version)
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target dataset '{target_dataset_name}' (v{target_dataset_version}) not found.",
        )

    source_root = dataset_manager.base_dir / source_dataset_name / source_dataset_version
    target_root = dataset_manager.base_dir / target_dataset_name / target_dataset_version

    from backend.services.classifiers.image_classifier import ImageForensicsClassifier

    classifier = ImageForensicsClassifier()
    classifier.train(source_manifest, source_root)

    return classifier.cross_dataset_evaluate(target_manifest, target_root)
