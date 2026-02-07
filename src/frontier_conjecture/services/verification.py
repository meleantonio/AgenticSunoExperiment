"""Lean 4 verification: run lake build and record pass/fail and time."""

import os
import subprocess
import time
from pathlib import Path
from typing import Any

import structlog

from frontier_conjecture.services.lean_runner import _lean_env

logger = structlog.get_logger(__name__)


def run_lake_build(
    lean_workdir: str | Path,
    timeout_seconds: int = 300,
) -> dict[str, Any]:
    """
    Run `lake build` in the given Lean project directory.

    Returns a dict with keys: success (bool), duration_seconds (float),
    return_code (int), stderr (str), stdout (str).
    """
    lean_workdir = Path(lean_workdir).resolve()
    if not lean_workdir.is_dir():
        return {
            "success": False,
            "duration_seconds": 0.0,
            "return_code": -1,
            "stderr": f"Not a directory: {lean_workdir}",
            "stdout": "",
        }
    start = time.perf_counter()
    try:
        result = subprocess.run(
            ["lake", "build"],
            cwd=lean_workdir,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            env=_lean_env(),
        )
        duration = time.perf_counter() - start
        return {
            "success": result.returncode == 0,
            "duration_seconds": round(duration, 2),
            "return_code": result.returncode,
            "stderr": result.stderr or "",
            "stdout": result.stdout or "",
        }
    except subprocess.TimeoutExpired as e:
        duration = time.perf_counter() - start
        logger.warning("lake build timed out", workdir=str(lean_workdir), timeout=timeout_seconds)
        return {
            "success": False,
            "duration_seconds": round(duration, 2),
            "return_code": -1,
            "stderr": str(e) if e.stderr is None else (e.stderr.decode() if isinstance(e.stderr, bytes) else e.stderr),
            "stdout": str(e.stdout) if e.stdout else "",
        }
    except FileNotFoundError:
        duration = time.perf_counter() - start
        return {
            "success": False,
            "duration_seconds": round(duration, 2),
            "return_code": -1,
            "stderr": "lake: command not found",
            "stdout": "",
        }
