"""
Base template interface.

Templates define how a document should be formatted for a specific journal.

Extension Points:
    - Subclass ``BaseTemplate`` for each journal format.
    - Templates can be loaded from JSON/YAML config files by the ``TemplateManager``.
    - Each template declares its formatting rules and applies them to a ``Document``.
"""

import abc
import logging
from typing import Any

from pydantic import BaseModel, Field

from app.document import Document

logger = logging.getLogger(__name__)


class TemplateInfo(BaseModel):
    """Metadata about a journal template."""

    name: str = Field(..., description="Template display name.")
    slug: str = Field(..., description="URL-safe unique identifier.")
    version: str = Field(default="1.0.0", description="Template version.")
    journal: str = Field(default="", description="Target journal name.")
    description: str = Field(default="", description="Template description.")
    config_schema: dict[str, Any] = Field(
        default_factory=dict,
        description="Template configuration schema (future).",
    )


class BaseTemplate(abc.ABC):
    """
    Abstract base class for journal templates.

    A template encapsulates the formatting rules for a specific journal.
    It knows how to take a ``Document`` and produce formatted output bytes.

    To add a new journal template:
        1. Subclass ``BaseTemplate``.
        2. Implement ``info`` property and ``apply()`` method.
        3. Register with ``TemplateManager``.

    Example::

        class IEEETemplate(BaseTemplate):
            @property
            def info(self) -> TemplateInfo:
                return TemplateInfo(
                    name="IEEE Transactions",
                    slug="ieee-transactions",
                    journal="IEEE",
                )

            async def apply(self, document: Document) -> bytes:
                # ... format document to IEEE style ...
                return formatted_bytes
    """

    @property
    @abc.abstractmethod
    def info(self) -> TemplateInfo:
        """Return template metadata."""
        ...

    @abc.abstractmethod
    async def apply(self, document: Document) -> bytes:
        """
        Apply the template to a document.

        Args:
            document: The document to format.

        Returns:
            The formatted document as raw bytes.
        """
        ...

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name={self.info.name!r})>"
