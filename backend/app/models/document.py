"""
Placeholder document ORM model.

This is a minimal database representation for tracking uploaded documents.
The rich internal ``Document`` schema lives in ``app/schemas/document.py``.

Extension Points:
    - Add columns for processing status, output path, user association.
    - Add relationships to conversion jobs, validation results, etc.
"""

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDMixin, TimestampMixin


class DocumentRecord(Base, UUIDMixin, TimestampMixin):
    """
    Database record for a tracked document.

    This is intentionally minimal — it tracks the lifecycle of an uploaded
    file, not the parsed content. Parsed content lives in the Pydantic
    ``Document`` schema during processing.
    """

    __tablename__ = "documents"

    filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        doc="Original uploaded filename.",
    )
    content_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        default="application/octet-stream",
        doc="MIME type of the uploaded file.",
    )
    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="uploaded",
        doc="Processing status: uploaded, processing, completed, failed.",
    )
    file_path: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        doc="Storage path of the uploaded file.",
    )
    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Error message if processing failed.",
    )
