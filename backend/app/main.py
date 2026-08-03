"""
Journal Converter 3.0 — Application Entry Point.

Creates and configures the FastAPI application with all middleware,
exception handlers, and routers. Run with:

    uvicorn app.main:app --reload

Or programmatically:

    from app.main import app
"""

from fastapi import FastAPI

from app.core.config import get_settings
from app.core.events import lifespan
from app.api.router import api_router
from app.api.middleware import register_middleware, register_exception_handlers


def create_app() -> FastAPI:
    """
    Application factory.

    Creates a fully configured FastAPI instance with:
        - Lifespan manager (startup/shutdown)
        - Middleware (request ID, timing)
        - Global exception handlers
        - API routers

    Returns:
        A configured ``FastAPI`` application.
    """
    settings = get_settings()

    application = FastAPI(
        title="Journal Converter 3.0",
        description=(
            "Scalable backend for academic journal document processing, "
            "conversion, and AI-powered analysis."
        ),
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan,
        docs_url="/docs" if settings.is_development else None,
        redoc_url="/redoc" if settings.is_development else None,
    )

    # Register middleware.
    register_middleware(application)

    # Register global exception handlers.
    register_exception_handlers(application)

    # Include API routers.
    application.include_router(api_router)

    return application


# Create the application instance.
app = create_app()
