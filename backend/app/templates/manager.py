"""
Template manager.

Discovers, loads, and manages journal templates. Templates can be registered
programmatically or discovered from a configurable directory.

Extension Points:
    - Implement directory-based template discovery (scan for config files).
    - Support template hot-reloading in development.
"""

import logging

from app.templates.base import BaseTemplate, TemplateInfo

logger = logging.getLogger(__name__)


class TemplateManager:
    """
    Manages journal templates.

    Provides registration, discovery, and lookup of templates. Future
    implementations can scan the template directory for config-driven
    templates.

    Usage::

        manager = TemplateManager(template_dir="/path/to/templates")
        manager.register(IEEETemplate())

        template = manager.get("ieee-transactions")
        output = await template.apply(document)
    """

    def __init__(self, template_dir: str | None = None) -> None:
        self._templates: dict[str, BaseTemplate] = {}
        self._template_dir = template_dir

    def register(self, template: BaseTemplate) -> None:
        """
        Register a template.

        Args:
            template: A ``BaseTemplate`` instance.
        """
        slug = template.info.slug
        if slug in self._templates:
            logger.warning(f"TemplateManager: overwriting template '{slug}'")
        self._templates[slug] = template
        logger.info(f"TemplateManager: registered template '{slug}'")

    def unregister(self, slug: str) -> None:
        """Remove a template by slug."""
        self._templates.pop(slug, None)

    def get(self, slug: str) -> BaseTemplate:
        """
        Get a template by slug.

        Args:
            slug: The template's URL-safe identifier.

        Returns:
            The registered template.

        Raises:
            KeyError: If the template is not found.
        """
        if slug not in self._templates:
            available = ", ".join(sorted(self._templates.keys())) or "(none)"
            msg = f"Template '{slug}' not found. Available: {available}"
            raise KeyError(msg)
        return self._templates[slug]

    def list_templates(self) -> list[TemplateInfo]:
        """
        List all registered templates.

        Returns:
            A list of ``TemplateInfo`` objects for all registered templates.
        """
        return [t.info for t in self._templates.values()]

    async def discover(self) -> None:
        """
        Discover and load templates from the template directory.

        This is a placeholder for future implementation. It will scan the
        configured template directory for config files (JSON/YAML) and
        automatically register templates.

        Extension Point:
            Implement scanning logic to find template definitions in files
            and instantiate template objects dynamically.
        """
        if self._template_dir:
            logger.info(
                f"TemplateManager: template discovery not yet implemented "
                f"(dir={self._template_dir})"
            )
        # Future: scan directory, parse config files, register templates.

    @property
    def registered_templates(self) -> list[str]:
        """List all registered template slugs."""
        return sorted(self._templates.keys())

    def __contains__(self, slug: str) -> bool:
        return slug in self._templates
