"""Harness: load benchmark manifest and run verification."""

import json
from pathlib import Path
from typing import Any

from frontier_conjecture.services.verification import run_lake_build


def load_manifest(manifest_path: str | Path) -> dict[str, Any]:
    """Load a benchmark manifest JSON."""
    with open(manifest_path, encoding="utf-8") as f:
        return json.load(f)


def run_verification_harness(
    lean_workdir: str | Path,
    timeout_seconds: int = 300,
) -> dict[str, Any]:
    """
    Run verification (lake build) on the Lean project.
    Returns aggregate result and duration; one build verifies all problems in the project.
    """
    result = run_lake_build(lean_workdir=lean_workdir, timeout_seconds=timeout_seconds)
    return {
        "verification": result,
        "passed": result["success"],
        "duration_seconds": result["duration_seconds"],
    }
