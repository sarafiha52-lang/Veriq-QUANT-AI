"""
Project Q-Veritas: Unit Tests for Experiment Reporting and Evaluation Engine
"""

from pathlib import Path
import json
import pytest

from backend.services.reporting.experiment_reporter import ExperimentReporter
from backend.services.classifiers.image_classifier import ImageForensicsClassifier
from backend.services.dataset.dataset_manager import DatasetManager
from backend.schemas.report import ResearchExperimentReport


def test_generate_and_export_research_report(tmp_path: Path):
    manager = DatasetManager()
    manifest = manager.get_dataset("qv_synthetic_benchmark", "1.0.0")
    dataset_root = manager.base_dir / "qv_synthetic_benchmark" / "1.0.0"

    # Train classifier
    classifier = ImageForensicsClassifier(checkpoint_dir=tmp_path)
    classifier.train(
        manifest=manifest,
        dataset_root=dataset_root,
        model_name="report_test_head",
        version="1.0.0",
    )

    reporter = ExperimentReporter(output_dir=tmp_path)
    report = reporter.generate_report(
        classifier=classifier,
        manifest=manifest,
        dataset_root=dataset_root,
        title="Unit Test Forensic Experiment",
    )

    assert report.experiment_id.startswith("exp-")
    assert 0.0 <= report.metrics.accuracy <= 1.0
    assert 0.0 <= report.metrics.macro_f1 <= 1.0
    assert report.error_analysis_summary["total_evaluated_samples"] > 0
    assert report.reproducibility["anti_leakage_groups_verified"] is True

    # Export Markdown
    md_file = reporter.export_markdown(report)
    assert md_file.exists()
    md_content = md_file.read_text(encoding="utf-8")
    assert "# Scientific Evaluation Report:" in md_content
    assert "Confusion Matrix" in md_content
    assert "Reproducibility Fingerprint" in md_content

    # Export JSON
    json_file = reporter.export_json(report)
    assert json_file.exists()
    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    loaded_report = ResearchExperimentReport(**data)
    assert loaded_report.experiment_id == report.experiment_id
