"""Artifact storage: versioned proof scripts and benchmark runs (local or S3)."""

import json
import os
from pathlib import Path
from typing import Any
from uuid import uuid4

import structlog

logger = structlog.get_logger(__name__)


def get_artifact_root() -> Path:
    """Root directory for artifacts (env ARTIFACT_DIR or default repo/artifacts)."""
    root = os.environ.get("ARTIFACT_DIR")
    if root:
        return Path(root)
    # Default: repo root (where pyproject.toml or lean/ lives) / artifacts
    repo = Path(__file__).resolve().parent.parent.parent.parent
    if (repo / "pyproject.toml").exists() or (repo / "lean" / "lakefile.toml").exists():
        return repo / "artifacts"
    return Path.cwd() / "artifacts"


def store_proof_attempt(
    run_id: str,
    goal_preview: str,
    tactic_script: str,
    success: bool,
    lean_result: dict[str, Any],
    *,
    config_version: str | None = None,
) -> Path:
    """
    Store one proof attempt under artifacts/frontier_attempts/ keyed by run_id (and optional config_version).
    Returns path to written file.
    """
    root = get_artifact_root()
    subdir = "frontier_attempts"
    if config_version:
        subdir = f"{subdir}/{config_version}"
    path = root / subdir / f"{run_id}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "run_id": run_id,
        "goal_preview": goal_preview[:500],
        "tactic_script": tactic_script,
        "success": success,
        "lean_result": lean_result,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    logger.debug("stored proof attempt", path=str(path), run_id=run_id)
    return path


def store_benchmark_run(
    run_id: str,
    benchmark: str,
    results: list[dict[str, Any]],
    duration_seconds: float,
    *,
    config_version: str | None = None,
) -> Path:
    """Store benchmark run results keyed by run_id/config_version."""
    root = get_artifact_root()
    subdir = "benchmark_runs"
    if config_version:
        subdir = f"{subdir}/{config_version}"
    path = root / subdir / f"{benchmark}_{run_id}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "run_id": run_id,
        "benchmark": benchmark,
        "results": results,
        "duration_seconds": duration_seconds,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    logger.debug("stored benchmark run", path=str(path), benchmark=benchmark)
    return path


def generate_run_id() -> str:
    """Generate a unique run id for artifact keying."""
    return str(uuid4())
