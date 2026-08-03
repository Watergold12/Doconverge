"""
File utility helpers.

Common file operations used across parsers, services, and processors.

Extension Points:
    - Add cloud storage helpers (S3, GCS).
    - Add file hashing for deduplication.
"""

import mimetypes
import os
import re
import tempfile
from pathlib import Path


def detect_content_type(filename: str) -> str:
    """
    Detect the MIME type of a file based on its extension.

    Args:
        filename: The filename (with extension).

    Returns:
        The detected MIME type, or ``application/octet-stream`` if unknown.
    """
    content_type, _ = mimetypes.guess_type(filename)
    return content_type or "application/octet-stream"


def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename by removing unsafe characters.

    Preserves the extension and replaces unsafe characters with underscores.
    Prevents directory traversal attacks.

    Args:
        filename: The original filename.

    Returns:
        A sanitized, safe filename.
    """
    # Remove directory components.
    name = os.path.basename(filename)
    # Replace unsafe characters.
    name = re.sub(r'[^\w\s\-.]', '_', name)
    # Collapse multiple underscores/spaces.
    name = re.sub(r'[\s_]+', '_', name)
    return name.strip("_") or "unnamed_file"


def get_file_extension(filename: str) -> str:
    """
    Get the lowercase file extension (with dot).

    Args:
        filename: The filename.

    Returns:
        The extension (e.g., ``.pdf``), or empty string if none.
    """
    return Path(filename).suffix.lower()


def ensure_directory(path: str | Path) -> Path:
    """
    Ensure a directory exists, creating it if necessary.

    Args:
        path: Directory path.

    Returns:
        The resolved Path object.
    """
    p = Path(path).resolve()
    p.mkdir(parents=True, exist_ok=True)
    return p


def create_temp_directory(prefix: str = "jc_") -> Path:
    """
    Create a temporary directory.

    Args:
        prefix: Directory name prefix.

    Returns:
        Path to the created temporary directory.
    """
    return Path(tempfile.mkdtemp(prefix=prefix))
