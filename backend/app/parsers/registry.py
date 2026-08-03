"""
Parser registry.

Maps MIME types to parser implementations for automatic dispatch.

Extension Points:
    - Register new parsers at startup.
    - The registry resolves the correct parser based on upload content type.
"""

import logging

from app.parsers.base import BaseParser
from app.core.exceptions import ParsingError

logger = logging.getLogger(__name__)


class ParserRegistry:
    """
    Registry that maps MIME types to parser implementations.

    Usage::

        registry = ParserRegistry()
        registry.register(PDFParser())
        parser = registry.get_parser("application/pdf")
        document = await parser.parse(file_bytes, "application/pdf")
    """

    def __init__(self) -> None:
        self._parsers: dict[str, BaseParser] = {}

    def register(self, parser: BaseParser) -> None:
        """
        Register a parser for its supported MIME types.

        Args:
            parser: A ``BaseParser`` instance.
        """
        for mime_type in parser.supported_types:
            if mime_type in self._parsers:
                logger.warning(
                    f"ParserRegistry: overwriting parser for '{mime_type}' "
                    f"(was {self._parsers[mime_type]!r}, now {parser!r})"
                )
            self._parsers[mime_type] = parser
            logger.info(f"ParserRegistry: registered {parser!r} for '{mime_type}'")

    def get_parser(self, content_type: str) -> BaseParser:
        """
        Get the parser for a given MIME type.

        Args:
            content_type: MIME type of the file to parse.

        Returns:
            The registered parser.

        Raises:
            ParsingError: If no parser is registered for the MIME type.
        """
        parser = self._parsers.get(content_type)
        if parser is None:
            supported = ", ".join(sorted(self._parsers.keys())) or "(none)"
            raise ParsingError(
                f"No parser registered for content type '{content_type}'.",
                details={"content_type": content_type, "supported_types": supported},
            )
        return parser

    @property
    def supported_types(self) -> list[str]:
        """List all supported MIME types."""
        return sorted(self._parsers.keys())

    def __contains__(self, content_type: str) -> bool:
        return content_type in self._parsers
