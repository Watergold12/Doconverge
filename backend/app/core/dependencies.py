"""
FastAPI dependency injection providers.

All service and resource dependencies are wired here, keeping endpoint code
clean and testable. Override these in tests with ``app.dependency_overrides``.

Extension Points:
    - Add new service providers as the service layer grows.
    - Add database session providers when DB is integrated.
"""

from functools import lru_cache

from app.core.config import Settings, get_settings
from app.services.document_service import DocumentService
from app.services.conversion_service import ConversionService
from app.services.validation_service import ValidationService
from app.services.template_service import TemplateService
from app.services.ai_service import AIService
from app.services.export_service import ExportService


def get_app_settings() -> Settings:
    """Provide application settings as a FastAPI dependency."""
    return get_settings()


# ---------------------------------------------------------------------------
# Service factories
#
# Each service is instantiated with the settings it needs. In a full
# implementation, these would also receive DB sessions, caches, etc.
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def _document_service() -> DocumentService:
    return DocumentService(settings=get_settings())


@lru_cache(maxsize=1)
def _conversion_service() -> ConversionService:
    return ConversionService(settings=get_settings())


@lru_cache(maxsize=1)
def _validation_service() -> ValidationService:
    return ValidationService(settings=get_settings())


@lru_cache(maxsize=1)
def _template_service() -> TemplateService:
    return TemplateService(settings=get_settings())


@lru_cache(maxsize=1)
def _ai_service() -> AIService:
    return AIService(settings=get_settings())


@lru_cache(maxsize=1)
def _export_service() -> ExportService:
    return ExportService(settings=get_settings())


def get_document_service() -> DocumentService:
    """Provide DocumentService as a FastAPI dependency."""
    return _document_service()


def get_conversion_service() -> ConversionService:
    """Provide ConversionService as a FastAPI dependency."""
    return _conversion_service()


def get_validation_service() -> ValidationService:
    """Provide ValidationService as a FastAPI dependency."""
    return _validation_service()


def get_template_service() -> TemplateService:
    """Provide TemplateService as a FastAPI dependency."""
    return _template_service()


def get_ai_service() -> AIService:
    """Provide AIService as a FastAPI dependency."""
    return _ai_service()


def get_export_service() -> ExportService:
    """Provide ExportService as a FastAPI dependency."""
    return _export_service()
