"""Run Lean 4 on a proof script (file or inline) and return success/failure and state."""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import structlog

logger = structlog.get_logger(__name__)


def _lean_env() -> dict[str, str]:
    """Build environment for Lean/lake: ensure elan bin is on PATH if present."""
    env = os.environ.copy()
    elan_bin = os.environ.get("ELAN_BIN") or str(Path.home() / ".elan" / "bin")
    if Path(elan_bin).exists():
        env["PATH"] = f"{elan_bin}{os.pathsep}{env.get('PATH', '')}"
    return env


def run_lean_script(
    script_content: str,
    lean_workdir: str | Path,
    timeout_seconds: int = 60,
    *,
    header: str = "",
) -> dict[str, Any]:
    """
    Run Lean 4 on a single script (e.g. a theorem + proof).
    The script is written to a temp file in the project and built so that imports (e.g. Mathlib) resolve.

    Args:
        script_content: Lean 4 code (statement + proof).
        lean_workdir: Path to Lean 4 project root (with lakefile.toml).
        timeout_seconds: Timeout for the Lean process.
        header: Optional Lean imports/header to prepend.

    Returns:
        Dict with success (bool), stdout (str), stderr (str), return_code (int), duration_seconds (float).
    """
    import time

    lean_workdir = Path(lean_workdir).resolve()
    full_script = (header + "\n\n" + script_content).strip() if header else script_content
    start = time.perf_counter()
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".lean",
            dir=lean_workdir,
            delete=False,
            encoding="utf-8",
        ) as f:
            f.write(full_script)
            tmp_path = Path(f.name)
        try:
            result = subprocess.run(
                ["lake", "env", "lean", str(tmp_path.name)],
                cwd=lean_workdir,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
                env=_lean_env(),
            )
            duration = time.perf_counter() - start
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout or "",
                "stderr": result.stderr or "",
                "return_code": result.returncode,
                "duration_seconds": round(duration, 2),
            }
        finally:
            tmp_path.unlink(missing_ok=True)
    except subprocess.TimeoutExpired as e:
        duration = time.perf_counter() - start
        stderr = e.stderr.decode() if isinstance(e.stderr, bytes) else (e.stderr or str(e))
        logger.warning("lean script timed out", timeout=timeout_seconds)
        return {
            "success": False,
            "stdout": "",
            "stderr": stderr,
            "return_code": -1,
            "duration_seconds": round(duration, 2),
        }
    except Exception as e:
        duration = time.perf_counter() - start
        return {
            "success": False,
            "stdout": "",
            "stderr": str(e),
            "return_code": -1,
            "duration_seconds": round(time.perf_counter() - start, 2),
        }
