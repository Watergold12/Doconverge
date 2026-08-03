"""
AI service.

Dispatches AI model interactions and document analysis.

Extension Points:
    - Integrate specific AI providers.
    - Add caching for repeated analyses.
    - Add batch processing.
"""

from app.core.config import Settings
from app.core.exceptions import NotImplementedError_
from app.services.base import BaseService


class AIService(BaseService):
    """Service for AI-powered document analysis."""

    def __init__(self, settings: Settings) -> None:
        super().__init__(settings)

    async def analyze(self, document_id: str, analysis_type: str | None = None) -> dict:
        """
        Run AI analysis on a document.

        Future implementation will:
            1. Load the document.
            2. Select the appropriate AI model.
            3. Run the analysis.
            4. Return structured results.

        Args:
            document_id: ID of the document to analyze.
            analysis_type: Type of analysis to perform.

        Returns:
            Analysis results dict.
        """
        self.logger.info(
            f"AI analysis requested: doc={document_id}, type={analysis_type}"
        )
        raise NotImplementedError_(
            "AI analysis is not yet implemented.",
            details={
                "document_id": document_id,
                "analysis_type": analysis_type,
                "ai_provider": self.settings.ai_provider,
            },
        )
