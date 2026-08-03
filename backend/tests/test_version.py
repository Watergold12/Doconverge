"""Tests for the version endpoint."""

import pytest


@pytest.mark.anyio
async def test_version_returns_200(client):
    """GET /api/v1/version should return 200 with version info."""
    response = await client.get("/api/v1/version")
    assert response.status_code == 200

    data = response.json()
    assert data["success"] is True
    assert "version" in data["data"]
    assert data["data"]["version"] == "3.0.0"


@pytest.mark.anyio
async def test_version_includes_app_name(client):
    """Version response should include the app name."""
    response = await client.get("/api/v1/version")
    data = response.json()
    assert data["data"]["app_name"] == "journal-converter"


@pytest.mark.anyio
async def test_version_includes_python_version(client):
    """Version response should include the Python version."""
    response = await client.get("/api/v1/version")
    data = response.json()
    assert "python_version" in data["data"]
