"""
AI model registry.

Registers and retrieves AI models by name and capability.

Extension Points:
    - Register models at startup (e.g., OpenAI GPT-4, Gemini).
    - Query models by capability (text generation, embeddings, classification).
"""

import logging

from app.ai.base import BaseAIModel

logger = logging.getLogger(__name__)


class ModelRegistry:
    """
    Registry for AI models.

    Models register themselves by name. Services can retrieve models by
    name or list available models.

    Usage::

        registry = ModelRegistry()
        registry.register(OpenAIModel())
        model = registry.get("gpt-4o")
        response = await model.predict("Summarize this...")
    """

    def __init__(self) -> None:
        self._models: dict[str, BaseAIModel] = {}

    def register(self, model: BaseAIModel) -> None:
        """
        Register an AI model.

        Args:
            model: A ``BaseAIModel`` instance.
        """
        name = model.model_name
        if name in self._models:
            logger.warning(f"ModelRegistry: overwriting model '{name}'")
        self._models[name] = model
        logger.info(f"ModelRegistry: registered model '{name}' (provider={model.provider})")

    def unregister(self, name: str) -> None:
        """Remove a model by name."""
        self._models.pop(name, None)

    def get(self, name: str) -> BaseAIModel:
        """
        Get a model by name.

        Args:
            name: The model's registered name.

        Returns:
            The registered AI model.

        Raises:
            KeyError: If the model is not found.
        """
        if name not in self._models:
            available = ", ".join(sorted(self._models.keys())) or "(none)"
            msg = f"Model '{name}' not found. Available: {available}"
            raise KeyError(msg)
        return self._models[name]

    @property
    def registered_models(self) -> list[str]:
        """List all registered model names."""
        return sorted(self._models.keys())

    def __contains__(self, name: str) -> bool:
        return name in self._models
