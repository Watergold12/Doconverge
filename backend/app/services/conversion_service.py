"""
Conversion service.

Orchestrates the document conversion pipeline:
parser → processor → template → converter → export.

Extension Points:
    - Configure pipeline stages for different conversion profiles.
    - Add pre/post-processing hooks.
"""

from app.core.config import Settings
from app.core.exceptions import NotImplementedError_
from app.services.base import BaseService


class ConversionService(BaseService):
    """Service for orchestrating document conversion."""

    def __init__(self, settings: Settings) -> None:
        super().__init__(settings)

    async def convert(
        self,
        document_id: str,
        target_template: str | None = None,
        output_format: str | None = None,
    ) -> dict:
        """
        Convert a document using the processing pipeline.

        Future implementation will:
            1. Load the document from storage.
            2. Parse it into the internal representation.
            3. Run it through the processing pipeline.
            4. Apply the target template.
            5. Convert to the output format.
            6. Return the result.

        Args:
            document_id: ID of the document to convert.
            target_template: Template slug to apply.
            output_format: Desired output format (docx, pdf, latex, etc.).

        Returns:
            Conversion result with output location.
        """
        self.logger.info(
            f"Conversion requested: doc={document_id}, "
            f"template={target_template}, format={output_format}"
        )
        raise NotImplementedError_(
            "Document conversion is not yet implemented.",
            details={
                "document_id": document_id,
                "target_template": target_template,
                "output_format": output_format,
            },
        )
