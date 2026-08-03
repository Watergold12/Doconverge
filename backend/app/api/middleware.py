"""
API middleware.

Request ID injection, timing, and global exception handling.
"""

import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import AppException
from app.core.logging import correlation_id_var

logger = logging.getLogger(__name__)


def register_middleware(app: FastAPI) -> None:
    """
    Register all middleware on the FastAPI application.

    Args:
        app: The FastAPI application instance.
    """

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        """Inject a unique correlation ID into each request."""
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        correlation_id_var.set(request_id)
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

    @app.middleware("http")
    async def timing_middleware(request: Request, call_next):
        """Measure and log request processing time."""
        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000
        response.headers["X-Process-Time-Ms"] = f"{duration_ms:.2f}"
        logger.info(
            f"{request.method} {request.url.path} → {response.status_code}",
            extra={
                "duration_ms": round(duration_ms, 2),
                "status_code": response.status_code,
            },
        )
        return response


def register_exception_handlers(app: FastAPI) -> None:
    """
    Register global exception handlers on the FastAPI application.

    Args:
        app: The FastAPI application instance.
    """

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        """Handle all custom application exceptions."""
        logger.warning(
            f"AppException: {exc.error_type} — {exc.message}",
            extra={"status_code": exc.status_code},
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "message": exc.message,
                "data": None,
                "error": {
                    "error_type": exc.error_type,
                    "message": exc.message,
                    "details": exc.details,
                },
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        """Catch-all for unhandled exceptions — returns a safe 500."""
        logger.error(
            f"Unhandled exception: {exc}",
            exc_info=True,
            extra={"status_code": 500},
        )
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "An unexpected internal error occurred.",
                "data": None,
                "error": {
                    "error_type": "internal_error",
                    "message": "An unexpected internal error occurred.",
                    "details": {},
                },
            },
        )
