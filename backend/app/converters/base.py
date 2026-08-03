"""
Base converter interface.

Converters take a ``Document`` and a target template/format, and produce
output bytes (e.g., a formatted DOCX, LaTeX, or PDF).

Extension Points:
    - Subclass ``BaseConverter`` for each output format.
    - Converters are the final stage before export.
"""

import abc
import logging
from typing import Any

from app.document import Document

logger = logging.getLogger(__name__)


class BaseConverter(abc.ABC):
    """
    Abstract base class for document converters.

    Converters transform the internal ``Document`` representation into a
    specific output format, optionally applying a journal template.

    Example::

        class DocxConverter(BaseConverter):
            output_format = "docx"

            async def convert(self, document: Document, template: dict | None) -> bytes:
                # ... generate DOCX bytes ...
                return docx_bytes
    """

    output_format: str = "unknown"

    @abc.abstractmethod
    async def convert(
        self,
        document: Document,
        template: dict[str, Any] | None = None,
    ) -> bytes:
        """
        Convert a document to the target format.

        Args:
            document: The document to convert.
            template: Optional template configuration to apply.

        Returns:
            The converted document as raw bytes.

        Raises:
            ExportError: If conversion fails.
        """
        ...

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(format={self.output_format!r})>"
