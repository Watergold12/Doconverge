"""
Template service.

Manages template listing, retrieval, and application.

Extension Points:
    - Add template discovery from directory.
    - Support template preview.
"""

from app.core.config import Settings
from app.services.base import BaseService
from app.templates.manager import TemplateManager


class TemplateService(BaseService):
    """Service for managing journal templates."""

    def __init__(self, settings: Settings) -> None:
        super().__init__(settings)
        self._template_manager = TemplateManager(
            template_dir=settings.template_dir,
        )

    @property
    def manager(self) -> TemplateManager:
        """Access the template manager."""
        return self._template_manager

    async def list_templates(self) -> list[dict]:
        """
        List all available templates.

        Returns:
            A list of template info dicts.
        """
        self.logger.info("Listing available templates")
        templates = self._template_manager.list_templates()
        return [t.model_dump() for t in templates]

    async def get_template_info(self, slug: str) -> dict:
        """
        Get information about a specific template.

        Args:
            slug: The template's URL-safe identifier.

        Returns:
            Template info dict.

        Raises:
            KeyError: If the template is not found.
        """
        template = self._template_manager.get(slug)
        return template.info.model_dump()
