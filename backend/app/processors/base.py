"""
Base processor interface.

Processors transform a ``Document`` object — enriching, cleaning, or
restructuring its content without changing its format.

Extension Points:
    - Subclass ``BaseProcessor`` for tasks like text cleaning, section
      normalization, metadata extraction, or content enrichment.
    - Processors can be used as pipeline stages or invoked standalone.
"""

import abc
import logging

from app.document import Document

logger = logging.getLogger(__name__)


class BaseProcessor(abc.ABC):
    """
    Abstract base class for document processors.

    Processors operate on an already-parsed ``Document`` and return a
    transformed version. They do not change the document format — they
    modify content, add derived fields, or normalize structure.

    Example::

        class TextCleanerProcessor(BaseProcessor):
            name = "text_cleaner"

            async def process(self, document: Document) -> Document:
                doc = document.model_copy(deep=True)
                doc.abstract = doc.abstract.strip()
                return doc
    """

    name: str = "unnamed_processor"

    @abc.abstractmethod
    async def process(self, document: Document) -> Document:
        """
        Process a document.

        Args:
            document: The document to process.

        Returns:
            The processed document (may be a new instance or modified in-place).
        """
        ...

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name={self.name!r})>"
