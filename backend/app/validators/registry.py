"""
Validator registry.

Manages multiple validators and runs them against a document, aggregating
all results into a single combined result.

Extension Points:
    - Register new validators at startup.
    - Run all validators or a subset by name.
"""

import logging

from app.document import Document
from app.validators.base import BaseValidator, ValidationResult, ValidationIssue

logger = logging.getLogger(__name__)


class ValidatorRegistry:
    """
    Registry for document validators.

    Manages a collection of validators and provides methods to run them
    all against a document, producing a combined validation result.

    Usage::

        registry = ValidatorRegistry()
        registry.register(FormattingValidator())
        registry.register(CitationValidator())

        combined = await registry.validate_all(document)
    """

    def __init__(self) -> None:
        self._validators: dict[str, BaseValidator] = {}

    def register(self, validator: BaseValidator) -> None:
        """Register a validator."""
        if validator.name in self._validators:
            logger.warning(f"ValidatorRegistry: overwriting validator '{validator.name}'")
        self._validators[validator.name] = validator
        logger.info(f"ValidatorRegistry: registered '{validator.name}'")

    def unregister(self, name: str) -> None:
        """Remove a validator by name."""
        self._validators.pop(name, None)

    async def validate_all(self, document: Document) -> ValidationResult:
        """
        Run all registered validators and aggregate results.

        Args:
            document: The document to validate.

        Returns:
            A combined ``ValidationResult`` with issues from all validators.
        """
        all_issues: list[ValidationIssue] = []

        for name, validator in self._validators.items():
            logger.info(f"ValidatorRegistry: running validator '{name}'")
            try:
                result = await validator.validate(document)
                all_issues.extend(result.issues)
            except Exception as exc:
                logger.error(f"Validator '{name}' raised an exception: {exc}", exc_info=True)
                all_issues.append(
                    ValidationIssue(
                        severity="error",
                        message=f"Validator '{name}' failed: {exc}",
                        rule=name,
                    )
                )

        is_valid = all(
            issue.severity != "error"
            for issue in all_issues
        )

        return ValidationResult(
            is_valid=is_valid,
            issues=all_issues,
            validator_name="combined",
        )

    @property
    def registered_validators(self) -> list[str]:
        """List all registered validator names."""
        return sorted(self._validators.keys())
