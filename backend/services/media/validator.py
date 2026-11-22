"""
Project Q-Veritas: Media Ingestion Validator
Enforces magic-byte verification, file size caps, and secure ephemeral file management.
"""

import os
import uuid
import tempfile
from pathlib import Path
from typing import Tuple, Dict, Any, BinaryIO
from fastapi import UploadFile

from backend.core.config import settings
from backend.core.exceptions import MediaValidationError
from backend.core.logging import get_logger

logger = get_logger("media_validator")

# Magic Byte Signatures
JPEG_SIGNATURE = b"\xFF\xD8\xFF"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MP4_FTYP = b"ftyp"


def verify_file_signature(content_header: bytes) -> str:
    """
    Inspects the initial bytes of a payload to determine and verify authentic MIME type.
    Never relies on client-supplied Content-Type or file extension.
    """
    if len(content_header) < 12:
        raise MediaValidationError("File is truncated or empty; insufficient header bytes.")

    if content_header.startswith(JPEG_SIGNATURE):
        return "image/jpeg"
    elif content_header.startswith(PNG_SIGNATURE):
        return "image/png"
    elif MP4_FTYP in content_header[4:12]:
        return "video/mp4"
    else:
        raise MediaValidationError(
            "Unsupported or unrecognized file signature. Only authentic JPEG, PNG, and MP4 media are permitted."
        )


async def validate_and_stage_upload(
    file: UploadFile,
    max_size_bytes: int = settings.UPLOAD_MAX_FILE_SIZE_BYTES,
) -> Tuple[Path, str, str]:
    """
    Performs security validation on an incoming FastAPI UploadFile:
    1. Size limit enforcement
    2. Magic-byte signature verification
    3. Staging to an isolated, temporary UUID-named file outside the web root.

    Returns:
        (staged_file_path, verified_mime_type, media_type ['image' | 'video'])
    """
    # Read initial chunk for magic bytes
    header_chunk = await file.read(512)
    if not header_chunk:
        raise MediaValidationError("Uploaded file is empty (0 bytes).")

    verified_mime = verify_file_signature(header_chunk)

    if verified_mime not in settings.ALLOWED_MIME_TYPES:
        raise MediaValidationError(
            f"MIME type '{verified_mime}' is not permitted by current security policy."
        )

    # Determine media category
    media_type = "video" if verified_mime == "video/mp4" else "image"

    # Prepare isolated ephemeral storage directory
    temp_dir = Path(tempfile.gettempdir()) / "qv_scratch"
    temp_dir.mkdir(parents=True, exist_ok=True)

    file_uuid = uuid.uuid4().hex
    extension = ".mp4" if media_type == "video" else (".png" if verified_mime == "image/png" else ".jpg")
    staged_path = temp_dir / f"qv_{file_uuid}{extension}"

    total_bytes = len(header_chunk)

    # Stream file to staged path with strict size cap
    try:
        with open(staged_path, "wb") as out_f:
            out_f.write(header_chunk)
            while True:
                chunk = await file.read(64 * 1024)  # 64 KB chunks
                if not chunk:
                    break
                total_bytes += len(chunk)
                if total_bytes > max_size_bytes:
                    out_f.close()
                    staged_path.unlink(missing_ok=True)
                    raise MediaValidationError(
                        f"File size exceeds maximum permitted threshold of {max_size_bytes / (1024*1024):.1f} MB."
                    )
                out_f.write(chunk)
    except Exception as e:
        staged_path.unlink(missing_ok=True)
        if isinstance(e, MediaValidationError):
            raise
        raise MediaValidationError(f"Failed to stream and stage uploaded media: {str(e)}")

    logger.info(
        f"Staged validated upload: '{staged_path.name}' ({total_bytes} bytes, verified MIME: {verified_mime})"
    )
    return staged_path, verified_mime, media_type


def cleanup_staged_file(file_path: Path, retries: int = 5, delay: float = 0.05) -> None:
    """Safely removes an ephemeral file from disk with Windows lock retry handling."""
    import time
    if not file_path:
        return
    for attempt in range(retries):
        try:
            if file_path.exists():
                file_path.unlink(missing_ok=True)
                logger.debug(f"Purged ephemeral file: {file_path}")
            return
        except PermissionError:
            # File may still be briefly held by a worker thread in Windows
            if attempt < retries - 1:
                time.sleep(delay)
            else:
                logger.warning(f"Could not purge ephemeral file {file_path} after {retries} retries due to process lock.")
        except Exception as e:
            logger.warning(f"Error purging ephemeral file {file_path}: {e}")
            return
