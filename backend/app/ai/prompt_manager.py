"""
Prompt manager.

Loads, stores, and renders prompt templates for AI model interactions.
Prompts can be loaded from files or registered programmatically.

Extension Points:
    - Load prompts from a directory of template files.
    - Support Jinja2 or string.Template rendering.
    - Version prompts for A/B testing.
"""

import logging
from string import Template

logger = logging.getLogger(__name__)


class PromptManager:
    """
    Manages prompt templates for AI models.

    Prompts are stored as Python ``string.Template`` instances and can be
    rendered with variable substitution.

    Usage::

        pm = PromptManager()
        pm.register("summarize", "Summarize the following: $text")
        prompt = pm.render("summarize", text="Lorem ipsum...")
    """

    def __init__(self) -> None:
        self._prompts: dict[str, str] = {}

    def register(self, name: str, template: str) -> None:
        """
        Register a prompt template.

        Args:
            name: Unique prompt name.
            template: Prompt text with ``$variable`` placeholders.
        """
        if name in self._prompts:
            logger.warning(f"PromptManager: overwriting prompt '{name}'")
        self._prompts[name] = template
        logger.info(f"PromptManager: registered prompt '{name}'")

    def get_template(self, name: str) -> str:
        """
        Get the raw template string.

        Args:
            name: Prompt name.

        Returns:
            The raw template string.

        Raises:
            KeyError: If the prompt is not found.
        """
        if name not in self._prompts:
            available = ", ".join(sorted(self._prompts.keys())) or "(none)"
            msg = f"Prompt '{name}' not found. Available: {available}"
            raise KeyError(msg)
        return self._prompts[name]

    def render(self, name: str, **variables: str) -> str:
        """
        Render a prompt template with variable substitution.

        Uses ``string.Template.safe_substitute`` so missing variables
        are left as-is rather than raising errors.

        Args:
            name: Prompt name.
            **variables: Template variables to substitute.

        Returns:
            The rendered prompt string.
        """
        raw = self.get_template(name)
        return Template(raw).safe_substitute(**variables)

    @property
    def registered_prompts(self) -> list[str]:
        """List all registered prompt names."""
        return sorted(self._prompts.keys())

    async def load_from_directory(self, directory: str) -> None:
        """
        Load prompt templates from a directory of text files.

        Placeholder for future implementation. Each ``.txt`` file in the
        directory would be registered with its filename (sans extension) as
        the prompt name.

        Args:
            directory: Path to the prompts directory.
        """
        logger.info(
            f"PromptManager: directory loading not yet implemented (dir={directory})"
        )
