"""Tests for status and health endpoints."""

import pytest
from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    """GET /health returns 200 and status ok."""
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_api_status(client: TestClient) -> None:
    """GET /api/status returns version and status."""
    r = client.get("/api/status")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert "version" in data
    assert data["version"] == "0.1.0"
