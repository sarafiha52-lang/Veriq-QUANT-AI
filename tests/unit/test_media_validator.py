"""
Project Q-Veritas: Media Ingestion Validator Unit Tests
Verifies magic-byte verification, file size enforcement, and safe ephemeral staging.
"""

import pytest
from backend.services.media.validator import verify_file_signature
from backend.core.exceptions import MediaValidationError


def test_magic_byte_jpeg_verification():
    valid_jpeg_header = b"\xFF\xD8\xFF\xE0\x00\x10JFIF\x00\x01\x01"
    mime = verify_file_signature(valid_jpeg_header)
    assert mime == "image/jpeg"


def test_magic_byte_png_verification():
    valid_png_header = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
    mime = verify_file_signature(valid_png_header)
    assert mime == "image/png"


def test_magic_byte_mp4_verification():
    valid_mp4_header = b"\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00"
    mime = verify_file_signature(valid_mp4_header)
    assert mime == "video/mp4"


def test_magic_byte_rejection_of_disguised_executable():
    # Windows PE executable (MZ header) disguised as media
    pe_executable_header = b"MZ\x90\x00\x03\x00\x00\x00\x04\x00\x00\x00\xFF\xFF"
    with pytest.raises(MediaValidationError) as exc_info:
        verify_file_signature(pe_executable_header)
    assert "Unsupported or unrecognized file signature" in str(exc_info.value)


def test_truncated_header_rejection():
    short_header = b"\xFF\xD8"
    with pytest.raises(MediaValidationError) as exc_info:
        verify_file_signature(short_header)
    assert "insufficient header bytes" in str(exc_info.value)
