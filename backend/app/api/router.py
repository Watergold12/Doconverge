"""
Main API router.

Assembles all sub-routers under the versioned API prefix.
"""

from fastapi import APIRouter

from app.api.v1 import system, documents

# Top-level versioned router.
api_router = APIRouter(prefix="/api/v1")

# Include sub-routers.
api_router.include_router(system.router)
api_router.include_router(documents.router)
