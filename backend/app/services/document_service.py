"""
Document service.

Handles document upload, storage, and lifecycle management.

Extension Points:
    - Integrate with object storage (S3, GCS).
    - Add document status tracking via the database.
    - Add file virus scanning before storage.
"""

from app.core.config import Settings
from app.core.exceptions import NotImplementedError_
from app.services.base import BaseService


class DocumentService(BaseService):
    """Service for document upload and lifecycle management."""

    def __init__(self, settings: Settings) -> None:
        super().__init__(settings)

    async def upload(self, filename: str, content: bytes, content_type: str) -> dict:
        """
        Handle a document upload.

        Future implementation will:
            1. Validate file type and size.
            2. Store the file (local or cloud).
            3. Create a database record.
            4. Return the document ID and status.

        Args:
            filename: Original filename.
            content: Raw file bytes.
            content_type: MIME type.

        Returns:
            Upload result with document ID and status.
        """
        self.logger.info(
            f"Document upload requested: {filename} ({content_type}, {len(content)} bytes)"
        )
        raise NotImplementedError_(
            "Document upload is not yet implemented.",
            details={"filename": filename, "content_type": content_type},
        )

    async def get_status(self, document_id: str) -> dict:
        """
        Get the processing status of a document.

        Args:
            document_id: The document's unique identifier.

        Returns:
            Status information dict.
        """
        self.logger.info(f"Status requested for document: {document_id}")
        raise NotImplementedError_("Document status lookup is not yet implemented.")
