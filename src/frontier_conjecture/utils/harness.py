"""Harness: load benchmark manifest and run verification."""

import json
from pathlib import Path
from typing import Any

from frontier_conjecture.services.verification import run_lake_build

# Benchmark names aligned with SPECS (miniF2F, ProofNet, PutnamBench, ProverBench, frontier).
BENCHMARK_NAMES = ("miniF2F", "proofnet", "putnambench", "proverbench", "frontier")


def load_manifest(manifest_path: str | Path) -> dict[str, Any]:
    """Load a benchmark manifest JSON."""
    with open(manifest_path, encoding="utf-8") as f:
        return json.load(f)


def get_manifest_path(benchmarks_dir: str | Path, benchmark_name: str) -> Path:
    """Return path to manifest.json for a given benchmark name."""
    return Path(benchmarks_dir) / benchmark_name.lower() / "manifest.json"


def load_benchmark_manifest(benchmarks_dir: str | Path, benchmark_name: str) -> dict[str, Any] | None:
    """Load manifest for a benchmark by name; returns None if not found."""
    path = get_manifest_path(benchmarks_dir, benchmark_name)
    if not path.exists():
        return None
    return load_manifest(path)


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
