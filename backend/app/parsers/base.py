"""
Base parser interface.

Parsers extract structured ``Document`` data from raw file bytes.

Extension Points:
    - Subclass ``BaseParser`` to support new file formats (PDF, DOCX, etc.).
    - Register parsers with the ``ParserRegistry`` to enable automatic dispatch.
    - Each parser declares which MIME types it handles.
"""

import abc
import logging

from app.document import Document

logger = logging.getLogger(__name__)


class BaseParser(abc.ABC):
    """
    Abstract base class for document parsers.

    Each parser is responsible for converting raw file bytes of a specific
    format into the internal ``Document`` representation.

    To implement a new parser:
        1. Subclass ``BaseParser``.
        2. Set ``supported_types`` to a list of MIME types.
        3. Implement ``parse()``.
        4. Register with ``ParserRegistry``.

    Example::

        class PDFParser(BaseParser):
            supported_types = ["application/pdf"]

            async def parse(self, file_bytes: bytes, content_type: str) -> Document:
                # ... extract content from PDF ...
                return Document(title="...", ...)
    """

    supported_types: list[str] = []

    @abc.abstractmethod
    async def parse(self, file_bytes: bytes, content_type: str) -> Document:
        """
        Parse raw file bytes into a Document.

        Args:
            file_bytes: Raw content of the uploaded file.
            content_type: MIME type of the file.

        Returns:
            A populated ``Document`` instance.

        Raises:
            ParsingError: If the file cannot be parsed.
        """
        ...

    def can_handle(self, content_type: str) -> bool:
        """Check if this parser supports the given MIME type."""
        return content_type in self.supported_types

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(types={self.supported_types})>"
