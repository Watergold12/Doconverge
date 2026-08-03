"""
Custom exception hierarchy.

All application exceptions inherit from ``AppException``. Each subsystem has
its own exception class for targeted error handling.

Extension Points:
    - Add new exception types for new modules (e.g., ``AuthError``).
    - All exceptions carry a ``status_code`` for automatic HTTP mapping.
"""

from typing import Any


class AppException(Exception):
    """
    Base application exception.

    All custom exceptions should inherit from this class to enable
    centralized error handling in the global exception handler.
    """

    status_code: int = 500
    error_type: str = "internal_error"

    def __init__(
        self,
        message: str = "An unexpected error occurred.",
        *,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class DocumentError(AppException):
    """Raised for errors related to document handling."""

    status_code: int = 400
    error_type: str = "document_error"

    def __init__(
        self,
        message: str = "Document processing error.",
        *,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, details=details)


class ParsingError(DocumentError):
    """Raised when a document cannot be parsed."""

    error_type: str = "parsing_error"

    def __init__(
        self,
        message: str = "Failed to parse document.",
        *,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, details=details)


class PipelineError(AppException):
    """Raised for errors within the processing pipeline."""

    status_code: int = 500
    error_type: str = "pipeline_error"

    def __init__(
        self,
        message: str = "Pipeline processing error.",
        *,
        stage: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.stage = stage
        _details = details or {}
        if stage:
            _details["stage"] = stage
        super().__init__(message, details=_details)


class ValidationError(AppException):
    """Raised when document validation fails."""

    status_code: int = 422
    error_type: str = "validation_error"

    def __init__(
        self,
        message: str = "Document validation failed.",
        *,
        issues: list[dict[str, Any]] | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        _details = details or {}
        if issues:
            _details["issues"] = issues
        super().__init__(message, details=_details)


class AIError(AppException):
    """Raised for errors in the AI module."""

    status_code: int = 503
    error_type: str = "ai_error"

    def __init__(
        self,
        message: str = "AI processing error.",
        *,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, details=details)


class TemplateError(AppException):
    """Raised for errors in the template system."""

    status_code: int = 400
    error_type: str = "template_error"

    def __init__(
        self,
        message: str = "Template processing error.",
        *,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, details=details)


class ExportError(AppException):
    """Raised for errors during document export."""

    status_code: int = 500
    error_type: str = "export_error"

    def __init__(
        self,
        message: str = "Document export error.",
        *,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, details=details)


class NotImplementedError_(AppException):
    """Raised for features that are not yet implemented."""

    status_code: int = 501
    error_type: str = "not_implemented"

    def __init__(
        self,
        message: str = "This feature is not yet implemented.",
        *,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, details=details)
