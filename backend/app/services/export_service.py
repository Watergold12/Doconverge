"""
Export service.

Handles final document export in various formats.

Extension Points:
    - Add format-specific exporters (PDF, DOCX, LaTeX).
    - Add cloud storage upload.
    - Add email delivery.
"""

from app.core.config import Settings
from app.core.exceptions import NotImplementedError_
from app.services.base import BaseService


class ExportService(BaseService):
    """Service for exporting processed documents."""

    def __init__(self, settings: Settings) -> None:
        super().__init__(settings)

    async def export(
        self,
        document_id: str,
        output_format: str = "docx",
    ) -> dict:
        """
        Export a processed document.

        Future implementation will:
            1. Load the processed document.
            2. Apply the requested format converter.
            3. Save or stream the output.
            4. Return the output location.

        Args:
            document_id: ID of the document to export.
            output_format: Desired output format.

        Returns:
            Export result with output location.
        """
        self.logger.info(
            f"Export requested: doc={document_id}, format={output_format}"
        )
        raise NotImplementedError_(
            "Document export is not yet implemented.",
            details={
                "document_id": document_id,
                "output_format": output_format,
            },
        )
