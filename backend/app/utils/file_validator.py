"""File validation utilities for security and type verification."""

import os
from typing import Tuple

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024  # 15 MB limit


def validate_file_extension(filename: str) -> Tuple[bool, str]:
    """Validate file extension against allowed whitelist."""
    if not filename:
        return False, "File must have a name."
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return (
            False,
            f"Unsupported file format '{ext}'. Allowed formats: {', '.join(ALLOWED_EXTENSIONS)}",
        )
    return True, ext


def validate_file_size(file_size: int) -> Tuple[bool, str]:
    """Validate file size against max size limit."""
    if file_size > MAX_FILE_SIZE_BYTES:
        max_mb = MAX_FILE_SIZE_BYTES // (1024 * 1024)
        return False, f"File exceeds maximum allowed size of {max_mb} MB."
    if file_size <= 0:
        return False, "File is empty."
    return True, ""
