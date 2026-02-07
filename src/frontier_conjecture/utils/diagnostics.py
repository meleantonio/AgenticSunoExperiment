"""Diagnostics: check if Lean (lake) is available on PATH."""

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

    Returns:
        Dict with lean_available (bool), message (str) for user display.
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
    message = "ok" if lean_available else "Lean not found (install elan or use Docker)"
    return {
        "lean_available": lean_available,
        "message": message,
    }
