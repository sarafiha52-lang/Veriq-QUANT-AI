"""
Project Q-Veritas: Central Application Configuration
Authoritative settings powered by Pydantic v2 Settings.
"""

from pathlib import Path
from typing import List, Literal, Union
from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Base project directory root (3 levels up from backend/core/config.py)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    # Project Paths
    PROJECT_ROOT: Path = PROJECT_ROOT

    # Application Info
    PROJECT_NAME: str = "Q-Veritas"
    VERSION: str = "1.0.0"
    ENVIRONMENT: Literal["development", "staging", "production", "test"] = "development"
    DEBUG: bool = True

    # Server Binding
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    API_V1_STR: str = "/api/v1"

    # CORS Allowlist
    CORS_ORIGINS: Union[List[str], str] = Field(
        default=["http://localhost:3000", "http://127.0.0.1:3000"]
    )

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            if not v.strip():
                return []
            if not v.startswith("["):
                origins = [i.strip() for i in v.split(",") if i.strip()]
            else:
                import json
                origins = json.loads(v)
        elif isinstance(v, list):
            origins = [str(i).strip() for i in v if str(i).strip()]
        else:
            raise ValueError(f"Invalid CORS_ORIGINS format: {v}")

        # Invariant: Never allow wildcard '*'
        if "*" in origins:
            raise ValueError("Wildcard '*' CORS origin is strictly prohibited for security.")

        return origins

    @model_validator(mode="after")
    def validate_production_security(self) -> "Settings":
        if self.ENVIRONMENT == "production":
            # If CORS_ORIGINS was left as the development localhost default, isolate production to empty allowlist
            dev_defaults = {"http://localhost:3000", "http://127.0.0.1:3000"}
            if set(self.CORS_ORIGINS) == dev_defaults:
                self.CORS_ORIGINS = []

            # Enforce zero wildcard patterns in production
            if any("*" in origin for origin in self.CORS_ORIGINS):
                raise ValueError("Wildcard CORS origins are strictly prohibited in production.")

            # Enforce key rotation: reject known development/default key
            if self.API_KEY == "qv-academic-research-key-2026":
                raise ValueError(
                    "Default development API key is strictly prohibited in production. "
                    "A cryptographically strong secret must be supplied via API_KEY environment variable."
                )
            if self.JWT_SECRET_KEY == "qv-dev-jwt-secret-change-in-production":
                raise ValueError(
                    "Default development JWT secret is strictly prohibited in production. "
                    "A cryptographically strong secret must be supplied via JWT_SECRET_KEY environment variable."
                )
            if not self.MONGODB_URI.strip():
                raise ValueError(
                    "MONGODB_URI is required in production so persistence cannot silently fail open."
                )
        return self

    # Security & Authentication Settings
    API_KEY: str = Field(
        default="qv-academic-research-key-2026",
        description="Master API authentication key for protected research endpoints.",
    )
    API_KEY_HEADER_NAME: str = "X-API-Key"
    JWT_SECRET_KEY: str = Field(
        default="qv-dev-jwt-secret-change-in-production",
        description="HMAC secret used to sign researcher JWT access tokens.",
    )
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440

    # Database Settings (MongoDB)
    MONGODB_URI: str = Field(
        default="",
        description="MongoDB connection URI. Leave empty to run without database persistence.",
    )
    MONGODB_DB_NAME: str = Field(
        default="qveritas_db",
        description="Target MongoDB database name.",
    )

    # Rate Limiting & Concurrency Guardrails
    RATE_LIMIT_PER_MINUTE: int = 30
    # Conservative default for the 1 GB CPU deployment; larger hosts may override via env.
    MAX_CONCURRENT_ANALYSIS_REQUESTS: int = 1
    ANALYSIS_TIMEOUT_SECONDS: float = 50.0

    # Ingestion Constraints
    UPLOAD_MAX_FILE_SIZE_BYTES: int = 20 * 1024 * 1024  # 20 MB
    MAX_IMAGE_DIMENSION: int = 4096
    MAX_VIDEO_FRAMES_EXTRACT: int = 16
    ALLOWED_MIME_TYPES: List[str] = [
        "image/png",
        "image/jpeg",
        "video/mp4",
    ]

    # Hardware & Simulation Settings
    FORCE_CPU: bool = False
    QUANTUM_DEVICE: str = "default.qubit"
    QUANTUM_SEED: int = 42

    # Storage Paths
    PCA_MODEL_DIR: Path = PROJECT_ROOT / "artifacts" / "pca"
    REFERENCE_DATA_DIR: Path = PROJECT_ROOT / "data" / "reference"
    TEMP_DIR: Path = PROJECT_ROOT / "tmp" / "qv_uploads"

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
