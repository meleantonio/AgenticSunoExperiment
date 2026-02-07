"""Pytest fixtures and configuration."""

import pytest
from fastapi.testclient import TestClient

from frontier_conjecture.main import app


@pytest.fixture
def client() -> TestClient:
    """FastAPI test client (sync)."""
    return TestClient(app)
