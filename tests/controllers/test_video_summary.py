"""Tests for video summary API."""

import pytest
from fastapi.testclient import TestClient

from frontier_conjecture.main import app

client = TestClient(app)


def test_video_summary_script_returns_plain_text() -> None:
    """GET /api/video-summary/script returns narration script as plain text."""
    r = client.get("/api/video-summary/script")
    assert r.status_code == 200
    assert "Frontier Mathematical Conjecture Solver" in r.text
    assert "Riemann" in r.text
    assert "Lean" in r.text
    assert r.headers.get("content-type", "").startswith("text/plain")


def test_video_summary_slides_returns_structure() -> None:
    """GET /api/video-summary/slides returns summary and markdown slides."""
    r = client.get("/api/video-summary/slides")
    assert r.status_code == 200
    data = r.json()
    assert "summary" in data
    assert "slides_markdown" in data
    assert data["summary"]["title"] == "Frontier Mathematical Conjecture Solver"
    assert "sections" in data["summary"]
    assert "# " in data["slides_markdown"] and "## " in data["slides_markdown"]
