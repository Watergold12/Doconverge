"""
AI module base interfaces.

Abstract classes for AI model integration. No AI logic is implemented —
these are pure interfaces for future developers to fill in.

Extension Points:
    - Subclass ``BaseAIModel`` for specific LLM providers (OpenAI, Gemini, etc.).
    - Subclass ``BaseClassifier`` for document classification tasks.
    - Subclass ``BaseEmbeddingModel`` for embedding generation.
"""

import abc
import logging
from typing import Any

logger = logging.getLogger(__name__)


class BaseAIModel(abc.ABC):
    """
    Abstract base class for AI/LLM models.

    Provides a uniform interface for AI model inference, regardless of
    the underlying provider (OpenAI, Gemini, local models, etc.).

    To implement:
        1. Subclass ``BaseAIModel``.
        2. Set ``model_name`` and ``provider``.
        3. Implement ``predict()`` and optionally ``embed()``.
        4. Register with ``ModelRegistry``.
    """

    model_name: str = "unnamed_model"
    provider: str = "unknown"

    @abc.abstractmethod
    async def predict(
        self,
        prompt: str,
        *,
        max_tokens: int = 4096,
        temperature: float = 0.0,
        **kwargs: Any,
    ) -> str:
        """
        Generate a prediction/completion from the model.

        Args:
            prompt: The input prompt.
            max_tokens: Maximum tokens in the response.
            temperature: Sampling temperature.
            **kwargs: Provider-specific options.

        Returns:
            The model's text response.
        """
        ...

    async def embed(self, text: str) -> list[float]:
        """
        Generate an embedding vector for the given text.

        Default implementation raises NotImplementedError. Override in
        models that support embeddings.

        Args:
            text: The text to embed.

        Returns:
            A list of floats representing the embedding vector.
        """
        raise NotImplementedError(
            f"Model '{self.model_name}' does not support embeddings."
        )

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(model={self.model_name!r}, provider={self.provider!r})>"


class BaseClassifier(abc.ABC):
    """
    Abstract interface for document classifiers.

    Classifiers categorize documents or document sections. For example:
    journal detection, section type classification, or language detection.
    """

    name: str = "unnamed_classifier"

    @abc.abstractmethod
    async def classify(self, text: str) -> dict[str, float]:
        """
        Classify text and return label probabilities.

        Args:
            text: The text to classify.

        Returns:
            A dict mapping label names to confidence scores (0.0 - 1.0).
        """
        ...


class BaseEmbeddingModel(abc.ABC):
    """
    Abstract interface for embedding models.

    Embedding models convert text into dense vector representations for
    similarity search, clustering, or downstream ML tasks.
    """

    name: str = "unnamed_embedding"
    dimensions: int = 0

    @abc.abstractmethod
    async def embed(self, text: str) -> list[float]:
        """
        Generate an embedding vector.

        Args:
            text: The text to embed.

        Returns:
            A list of floats of length ``dimensions``.
        """
        ...

    @abc.abstractmethod
    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """
        Generate embeddings for a batch of texts.

        Args:
            texts: A list of texts to embed.

        Returns:
            A list of embedding vectors.
        """
        ...
