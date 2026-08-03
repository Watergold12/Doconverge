"""
Application lifecycle events.

Manages startup and shutdown hooks for resource initialization and cleanup.

Extension Points:
    - Add database connection pool setup in ``_startup``.
    - Add AI model preloading in ``_startup``.
    - Add graceful shutdown logic in ``_shutdown``.
"""

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI

from app.core.config import get_settings
from app.core.logging import setup_logging

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan manager.

    Handles startup and shutdown events for the FastAPI application.
    Uses the modern ``lifespan`` context manager pattern (replaces
    deprecated ``on_event`` decorators).
    """
    await _startup(app)
    yield
    await _shutdown(app)


async def _startup(app: FastAPI) -> None:
    """
    Run startup tasks.

    Called once when the application starts. Use this for:
        - Logging configuration
        - Directory creation
        - Database connection pool initialization (future)
        - AI model preloading (future)
        - Template discovery (future)
    """
    settings = get_settings()

    # Configure logging.
    setup_logging(
        level=settings.log_level,
        log_format=settings.log_format,
        log_file=settings.log_file,
    )

    # Ensure required directories exist.
    for dir_path in (settings.upload_path, settings.template_path):
        Path(dir_path).mkdir(parents=True, exist_ok=True)

    logger.info(
        "Application started",
        extra={
            "app_name": settings.app_name,
            "app_version": settings.app_version,
            "app_env": settings.app_env,
            "debug": settings.debug,
        },
    )


async def _shutdown(app: FastAPI) -> None:
    """
    Run shutdown tasks.

    Called once when the application is shutting down. Use this for:
        - Closing database connections
        - Flushing log buffers
        - Releasing AI model resources
    """
    logger.info("Application shutting down")
