"""
Base validator interface.

Validators check a ``Document`` against rules (formatting, citations,
references, completeness) and produce structured validation results.

Extension Points:
    - Subclass ``BaseValidator`` for each validation concern.
    - Use ``ValidatorRegistry`` to run multiple validators and aggregate results.
"""

import abc
import logging
from enum import Enum

from pydantic import BaseModel, Field

from app.document import Document

logger = logging.getLogger(__name__)


class IssueSeverity(str, Enum):
    """Severity level for a validation issue."""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ValidationIssue(BaseModel):
    """A single validation issue found in a document."""

    severity: IssueSeverity = Field(..., description="Issue severity level.")
    message: str = Field(..., description="Human-readable description of the issue.")
    field: str | None = Field(default=None, description="Document field the issue relates to.")
    location: str | None = Field(default=None, description="Location in the document (e.g., section, page).")
    rule: str | None = Field(default=None, description="Rule or check that triggered this issue.")


class ValidationResult(BaseModel):
    """Aggregated result from one or more validators."""

    is_valid: bool = Field(..., description="Whether the document passed all checks.")
    issues: list[ValidationIssue] = Field(default_factory=list, description="List of issues found.")
    validator_name: str = Field(default="", description="Name of the validator that produced this result.")

    @property
    def error_count(self) -> int:
        """Count of ERROR-severity issues."""
        return sum(1 for i in self.issues if i.severity == IssueSeverity.ERROR)

    @property
    def warning_count(self) -> int:
        """Count of WARNING-severity issues."""
        return sum(1 for i in self.issues if i.severity == IssueSeverity.WARNING)


class BaseValidator(abc.ABC):
    """
    Abstract base class for document validators.

    Each validator focuses on a specific validation concern (formatting,
    citations, references, etc.). Validators are stateless and produce
    a ``ValidationResult``.

    Example::

        class FormattingValidator(BaseValidator):
            name = "formatting"

            async def validate(self, document: Document) -> ValidationResult:
                issues = []
                if not document.title:
                    issues.append(ValidationIssue(
                        severity=IssueSeverity.ERROR,
                        message="Document title is missing.",
                        field="title",
                    ))
                return ValidationResult(
                    is_valid=len(issues) == 0,
                    issues=issues,
                    validator_name=self.name,
                )
    """

    name: str = "unnamed_validator"

    @abc.abstractmethod
    async def validate(self, document: Document) -> ValidationResult:
        """
        Validate a document.

        Args:
            document: The document to validate.

        Returns:
            A ``ValidationResult`` with any issues found.
        """
        ...

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name={self.name!r})>"
