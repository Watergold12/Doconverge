"""
System endpoints — health check and version info.

These endpoints are always operational and do not depend on any services.
"""

import platform
from datetime import datetime, timezone

from fastapi import APIRouter

from app.core.config import get_settings
from app.schemas.common import APIResponse

router = APIRouter(tags=["System"])


@router.get(
    "/health",
    response_model=APIResponse[dict],
    summary="Health check",
    description="Returns the application health status.",
)
async def health_check() -> APIResponse[dict]:
    """
    Health check endpoint.

    Returns 200 if the application is running. Future implementations
    can add checks for database connectivity, AI model availability, etc.
    """
    return APIResponse(
        success=True,
        message="Application is healthy.",
        data={
            "status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )


@router.get(
    "/version",
    response_model=APIResponse[dict],
    summary="Version info",
    description="Returns the application version and environment details.",
)
async def version_info() -> APIResponse[dict]:
    """Return application version and environment metadata."""
    settings = get_settings()
    return APIResponse(
        success=True,
        message="Version information retrieved.",
        data={
            "app_name": settings.app_name,
            "version": settings.app_version,
            "environment": settings.app_env,
            "python_version": platform.python_version(),
        },
    )
