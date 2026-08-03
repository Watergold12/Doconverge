"""
Shared test fixtures.

Provides a configured test client and settings overrides for all tests.
"""

import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app


@pytest.fixture
def anyio_backend():
    """Use asyncio as the async backend for tests."""
    return "asyncio"


@pytest.fixture
async def client():
    """
    Async test client for the FastAPI application.

    Uses httpx.AsyncClient with ASGITransport to make requests
    directly against the app without starting a server.
    """
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
