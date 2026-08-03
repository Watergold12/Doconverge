"""
Validation service.

Runs document validators and returns aggregated results.

Extension Points:
    - Register domain-specific validators.
    - Support validation profiles (strict, lenient, etc.).
"""

from app.core.config import Settings
from app.core.exceptions import NotImplementedError_
from app.services.base import BaseService


class ValidationService(BaseService):
    """Service for running document validation."""

    def __init__(self, settings: Settings) -> None:
        super().__init__(settings)

    async def validate(self, document_id: str) -> dict:
        """
        Validate a document against all registered validators.

        Future implementation will:
            1. Load the document.
            2. Run all applicable validators.
            3. Aggregate and return results.

        Args:
            document_id: ID of the document to validate.

        Returns:
            Validation result with issues.
        """
        self.logger.info(f"Validation requested for document: {document_id}")
        raise NotImplementedError_(
            "Document validation is not yet implemented.",
            details={"document_id": document_id},
        )
