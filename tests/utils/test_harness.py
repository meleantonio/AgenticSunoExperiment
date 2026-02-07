"""Tests for harness utils."""

import json
import tempfile
from pathlib import Path

import pytest

from frontier_conjecture.utils.harness import load_manifest, run_verification_harness


def test_load_manifest() -> None:
    """load_manifest loads JSON and returns dict with problems."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump({"benchmark": "miniF2F", "problems": [{"id": "p1"}]}, f)
        path = f.name
    try:
        data = load_manifest(path)
        assert data["benchmark"] == "miniF2F"
        assert "problems" in data
        assert len(data["problems"]) >= 1
    finally:
        Path(path).unlink(missing_ok=True)


def test_run_verification_harness_nonexistent_dir() -> None:
    """run_verification_harness on nonexistent dir returns passed=False."""
    out = run_verification_harness(lean_workdir="/nonexistent/lean", timeout_seconds=1)
    assert out["passed"] is False
    assert "duration_seconds" in out
    assert "verification" in out
