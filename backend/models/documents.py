"""
Project Q-Veritas: MongoDB Beanie Document Models
Implements the 8-collection persistence schema documented in docs/DATABASE_ARCHITECTURE.md.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Literal, Optional
from uuid import uuid4

from beanie import Document
from pydantic import EmailStr, Field
from pymongo import ASCENDING, DESCENDING, IndexModel


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class UserDocument(Document):
    """Authenticated researcher or administrator account."""

    user_id: str = Field(default_factory=lambda: str(uuid4()))
    email: EmailStr
    hashed_password: str
    full_name: str = ""
    role: Literal["researcher", "admin"] = "researcher"
    is_active: bool = True
    token_version: int = 0
    created_at: datetime = Field(default_factory=_utc_now)
    last_login: Optional[datetime] = None

    class Settings:
        name = "users"
        indexes = [
            IndexModel([("user_id", ASCENDING)], unique=True),
            IndexModel([("email", ASCENDING)], unique=True),
        ]


class AnalysisDocument(Document):
    """Persistent record of an image or video authenticity analysis run."""

    analysis_id: str
    user_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=_utc_now)
    media_type: Literal["image", "video"]
    media_metadata: Dict[str, Any] = Field(default_factory=dict)
    pipeline_results: Dict[str, Any] = Field(default_factory=dict)
    quantum_metadata: Dict[str, Any] = Field(default_factory=dict)
    full_payload: Optional[Dict[str, Any]] = None
    status: Literal["COMPLETED", "FAILED"] = "COMPLETED"

    class Settings:
        name = "analyses"
        indexes = [
            IndexModel([("analysis_id", ASCENDING)], unique=True),
            IndexModel([("user_id", ASCENDING), ("timestamp", DESCENDING)]),
            IndexModel([("media_metadata.sha256_hash", ASCENDING)]),
        ]


class PredictionDocument(Document):
    """Structured classification output and quantum expectation values linked to an analysis."""

    prediction_id: str = Field(default_factory=lambda: str(uuid4()))
    analysis_id: str
    classification_label: str
    confidence_score: float = 0.0
    entropy: float = 0.0
    mahalanobis_distance: float = 0.0
    anomaly_score: float = 0.0
    quantum_expvals: List[float] = Field(default_factory=list)
    is_inconclusive: bool = True
    model_version: str = "1.0.0"
    created_at: datetime = Field(default_factory=_utc_now)

    class Settings:
        name = "predictions"
        indexes = [
            IndexModel([("prediction_id", ASCENDING)], unique=True),
            IndexModel([("analysis_id", ASCENDING)]),
            IndexModel([("classification_label", ASCENDING)]),
        ]


class QuantumJobDocument(Document):
    """Execution provenance for quantum simulator and future QPU runs."""

    job_id: str = Field(default_factory=lambda: str(uuid4()))
    analysis_id: Optional[str] = None
    experiment_id: Optional[str] = None
    backend_type: Literal["simulator", "hardware"] = "simulator"
    backend_name: str = "default.qubit"
    provider_job_id: Optional[str] = None
    qubit_count: int = 4
    shots: Optional[int] = None
    circuit_depth: int = 0
    execution_time_ms: float = 0.0
    status: Literal["QUEUED", "RUNNING", "COMPLETED", "FAILED"] = "COMPLETED"
    created_at: datetime = Field(default_factory=_utc_now)

    class Settings:
        name = "quantum_jobs"
        indexes = [
            IndexModel([("job_id", ASCENDING)], unique=True),
            IndexModel([("analysis_id", ASCENDING)]),
            IndexModel([("backend_type", ASCENDING), ("status", ASCENDING)]),
        ]


class ExperimentDocument(Document):
    """Persistent record of comparative benchmarks and evaluation experiments."""

    experiment_id: str
    user_id: Optional[str] = None
    dataset_name: str
    dataset_version: str = "1.0.0"
    model_names: List[str] = Field(default_factory=list)
    metrics: Dict[str, Any] = Field(default_factory=dict)
    report_path: Optional[str] = None
    created_at: datetime = Field(default_factory=_utc_now)

    class Settings:
        name = "experiments"
        indexes = [
            IndexModel([("experiment_id", ASCENDING)], unique=True),
            IndexModel([("user_id", ASCENDING), ("created_at", DESCENDING)]),
            IndexModel([("dataset_name", ASCENDING)]),
        ]


class DatasetDocument(Document):
    """Registry and provenance metadata for imported benchmark datasets."""

    dataset_id: str = Field(default_factory=lambda: str(uuid4()))
    name: str
    version: str
    source_type: Literal["synthetic", "academic"] = "academic"
    manifest_path: str
    sha256_hash: str
    total_samples: int = 0
    unique_sources: int = 0
    split_counts: Dict[str, int] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=_utc_now)

    class Settings:
        name = "datasets"
        indexes = [
            IndexModel([("dataset_id", ASCENDING)], unique=True),
            IndexModel([("name", ASCENDING), ("version", ASCENDING)], unique=True),
        ]


class ModelRegistryDocument(Document):
    """Versioned tracking of PCA, image classifier, BiGRU, and VQC artifacts."""

    model_id: str = Field(default_factory=lambda: str(uuid4()))
    model_type: Literal["pca", "image_classifier", "temporal_bigru", "vqc"]
    version: str
    artifact_path: str
    artifact_sha256: str
    dataset_version: str = "1.0.0"
    training_date: datetime = Field(default_factory=_utc_now)
    accuracy_metrics: Dict[str, Any] = Field(default_factory=dict)
    is_active: bool = True

    class Settings:
        name = "model_registry"
        indexes = [
            IndexModel([("model_id", ASCENDING)], unique=True),
            IndexModel([("model_type", ASCENDING), ("version", ASCENDING)], unique=True),
            IndexModel([("model_type", ASCENDING), ("is_active", ASCENDING)]),
        ]


class AuditLogDocument(Document):
    """Append-only security and compliance event trail with 90-day TTL."""

    event_id: str = Field(default_factory=lambda: str(uuid4()))
    user_id: Optional[str] = None
    action: str
    endpoint: str
    ip_address: str = "unknown"
    timestamp: datetime = Field(default_factory=_utc_now)
    outcome: Literal["SUCCESS", "DENIED", "ERROR"] = "SUCCESS"
    details: Dict[str, Any] = Field(default_factory=dict)

    class Settings:
        name = "audit_logs"
        indexes = [
            IndexModel([("event_id", ASCENDING)], unique=True),
            IndexModel([("user_id", ASCENDING), ("timestamp", DESCENDING)]),
            IndexModel([("timestamp", ASCENDING)], expireAfterSeconds=90 * 86400),
        ]


ALL_DOCUMENT_MODELS = [
    UserDocument,
    AnalysisDocument,
    PredictionDocument,
    QuantumJobDocument,
    ExperimentDocument,
    DatasetDocument,
    ModelRegistryDocument,
    AuditLogDocument,
]
