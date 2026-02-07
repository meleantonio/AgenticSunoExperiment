"""Tests for Lean verification service."""

import pytest
from pathlib import Path

from frontier_conjecture.services.verification import run_lake_build


def test_run_lake_build_nonexistent_dir() -> None:
    """run_lake_build on non-directory returns failure."""
    result = run_lake_build(lean_workdir="/nonexistent/path/lean", timeout_seconds=1)
    assert result["success"] is False
    assert result["return_code"] == -1
    assert "Not a directory" in result["stderr"] or "nonexistent" in result["stderr"]


def test_run_lake_build_empty_dir_fails() -> None:
    """run_lake_build in a directory without lakefile fails (no lake project)."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        result = run_lake_build(lean_workdir=d, timeout_seconds=5)
    assert result["success"] is False
    assert "duration_seconds" in result
