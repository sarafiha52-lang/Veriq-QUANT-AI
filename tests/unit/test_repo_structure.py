"""
Project Q-Veritas: Automated Test for Repository Structure & Organization
Verifies REQ-001: Clean modular structure without 'code khichdi'.
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def test_mandatory_foundation_files_exist():
    mandatory_files = [
        "structure.md",
        "design.md",
        "prompt.md",
        "security.md",
        "requirements.txt",
        ".gitignore",
        ".env.example",
    ]
    for filename in mandatory_files:
        p = PROJECT_ROOT / filename
        assert p.exists(), f"Mandatory foundation file missing: {filename}"
        assert p.stat().st_size > 0, f"Mandatory file is empty: {filename}"


def test_modular_directories_exist():
    mandatory_dirs = [
        "frontend",
        "backend/api/routes",
        "backend/core",
        "backend/schemas",
        "backend/services/media",
        "backend/services/vision",
        "backend/services/compression",
        "backend/services/quantum",
        "backend/pipelines",
        "quantum/circuits",
        "quantum/encoders",
        "quantum/measurements",
        "data/reference",
        "data/samples",
        "artifacts/pca",
        "docs",
        "scripts",
        "tests/unit",
    ]
    for d in mandatory_dirs:
        p = PROJECT_ROOT / d
        assert p.exists() and p.is_dir(), f"Mandatory directory missing: {d}"


def test_traceability_matrix_exists():
    rtm = PROJECT_ROOT / "docs" / "REQUIREMENTS_TRACEABILITY.md"
    assert rtm.exists(), "Requirements Traceability Matrix is missing"
    content = rtm.read_text(encoding="utf-8")
    assert "REQ-001" in content
    assert "REQ-025" in content
