"""Diagnostics: check if Lean (lake) is available on PATH and Mathlib built."""

import os
import subprocess
from pathlib import Path
from typing import Any


def _lean_env() -> dict[str, str]:
    """Ensure elan bin is on PATH for lake/lean."""
    env = os.environ.copy()
    elan_bin = os.environ.get("ELAN_BIN") or str(Path.home() / ".elan" / "bin")
    if Path(elan_bin).exists():
        env["PATH"] = f"{elan_bin}{os.pathsep}{env.get('PATH', '')}"
    return env


def check_lean_available(lean_workdir: str | Path | None = None) -> dict[str, Any]:
    """
    Check if lake/lean are on PATH (quick check; does not run full build).
    Optionally checks for Mathlib build (presence of .lake in lean dir).

    Returns:
        Dict with lean_available (bool), mathlib_built (bool|None), message (str),
        docker_suggestion (str) when Lean is missing.
    """
    env = _lean_env()
    try:
        r = subprocess.run(
            ["lake", "--version"],
            capture_output=True,
            text=True,
            timeout=5,
            env=env,
        )
        lean_available = r.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        lean_available = False

    mathlib_built: bool | None = None
    if lean_available and lean_workdir:
        workdir = Path(lean_workdir)
        if (workdir / ".lake").exists():
            mathlib_built = True
        elif (workdir / "lake-manifest.json").exists():
            mathlib_built = False  # project exists but build may not have run

    if lean_available:
        message = "ok"
        docker_suggestion = ""
    else:
        message = "Lean not found (install elan or use Docker for full experience)."
        docker_suggestion = "docker compose run app frontier demo"

    return {
        "lean_available": lean_available,
        "mathlib_built": mathlib_built,
        "message": message,
        "docker_suggestion": docker_suggestion,
    }
