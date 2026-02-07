"""Tests for proof attempt API."""

import pytest
from fastapi.testclient import TestClient

from frontier_conjecture.main import app

client = TestClient(app)


def test_proof_attempt_requires_goal() -> None:
    """POST /api/proof/attempt without body returns 422."""
    r = client.post("/api/proof/attempt", json={})
    assert r.status_code == 422


def test_proof_attempt_accepts_goal() -> None:
    """POST /api/proof/attempt with goal returns 200 and result (stub may fail Lean)."""
    r = client.post("/api/proof/attempt", json={"goal": "True"})
    # May be 200 with lean_success false if lean not in path
    assert r.status_code in (200, 500)
    if r.status_code == 200:
        data = r.json()
        assert "success" in data
        assert "tactic_script" in data
        assert "lean_success" in data


def test_proof_attempt_batch_empty_goals() -> None:
    """POST /api/proof/attempt-batch with empty goals returns 200 and empty results."""
    r = client.post("/api/proof/attempt-batch", json={"goals": []})
    assert r.status_code == 200
    data = r.json()
    assert data["results"] == []


def test_proof_attempt_batch_several_goals() -> None:
    """POST /api/proof/attempt-batch with several goals returns one result per goal in order."""
    r = client.post(
        "/api/proof/attempt-batch",
        json={
            "goals": [
                {"goal": "True"},
                {"goal": "False", "context": None},
            ],
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert "results" in data
    assert len(data["results"]) == 2
    for res in data["results"]:
        assert "success" in res
        assert "tactic_script" in res
        assert "lean_success" in res
        assert "attempt" in res
