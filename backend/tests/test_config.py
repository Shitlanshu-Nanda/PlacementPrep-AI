"""Configuration and utility tests."""

from app.core.config import settings
from app.utils.file_validator import validate_file_extension, validate_file_size


def test_settings_loaded():
    """Verify application settings are properly loaded with defaults."""
    assert settings.APP_NAME == "PlacementPrep AI"
    assert settings.API_V1_PREFIX == "/api/v1"
    assert settings.RAG_CHUNK_SIZE > 0
    assert settings.RAG_TOP_K > 0


def test_file_validation_extension():
    """Verify file extension validator permits allowed types and rejects disallowed."""
    valid_pdf, ext_pdf = validate_file_extension("resume.pdf")
    assert valid_pdf is True
    assert ext_pdf == ".pdf"

    valid_docx, ext_docx = validate_file_extension("notes.docx")
    assert valid_docx is True
    assert ext_docx == ".docx"

    valid_txt, ext_txt = validate_file_extension("cheatsheet.txt")
    assert valid_txt is True
    assert ext_txt == ".txt"

    invalid_exe, _ = validate_file_extension("virus.exe")
    assert invalid_exe is False


def test_file_validation_size():
    """Verify file size validator."""
    valid, _ = validate_file_size(1024 * 1024)  # 1MB
    assert valid is True

    too_large, msg = validate_file_size(20 * 1024 * 1024)  # 20MB
    assert too_large is False
    assert "exceeds" in msg

    empty, msg = validate_file_size(0)
    assert empty is False
