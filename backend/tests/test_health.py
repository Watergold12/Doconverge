"""Tests for the health endpoint."""

import pytest


@pytest.mark.anyio
async def test_health_returns_200(client):
    """GET /api/v1/health should return 200 with healthy status."""
    response = await client.get("/api/v1/health")
    assert response.status_code == 200

    data = response.json()
    assert data["success"] is True
    assert data["data"]["status"] == "healthy"


@pytest.mark.anyio
async def test_health_has_timestamp(client):
    """Health response should include a timestamp."""
    response = await client.get("/api/v1/health")
    data = response.json()
    assert "timestamp" in data["data"]
