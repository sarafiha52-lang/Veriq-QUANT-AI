"""
Project Q-Veritas: Unified Exception Hierarchy
"""

from typing import Any, Dict, Optional


class QVeritasException(Exception):
    """Base exception for all domain-specific errors in Q-Veritas."""

    def __init__(
        self,
        message: str,
        code: str = "INTERNAL_ERROR",
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}


class MediaValidationError(QVeritasException):
    """Raised when an uploaded file violates signature, size, or dimensional constraints."""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            code="MEDIA_VALIDATION_ERROR",
            status_code=422,
            details=details,
        )


class MediaDecodingError(QVeritasException):
    """Raised when an image or video codec fails to decode a corrupt media payload."""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            code="MEDIA_DECODING_ERROR",
            status_code=400,
            details=details,
        )


class CompressionError(QVeritasException):
    """Raised when PCA or Autoencoder encounters invalid tensor dimensions or missing artifacts."""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            code="COMPRESSION_ERROR",
            status_code=500,
            details=details,
        )


class QuantumCircuitError(QVeritasException):
    """Raised when PennyLane or Qiskit encounters execution, state, or wire allocation failures."""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            code="QUANTUM_CIRCUIT_ERROR",
            status_code=500,
            details=details,
        )
