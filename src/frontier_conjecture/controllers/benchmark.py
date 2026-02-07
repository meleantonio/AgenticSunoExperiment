"""Benchmark API: run miniF2F subset (lake build) and return friendly summary."""

import os
from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from frontier_conjecture.cli import messages as msg
from frontier_conjecture.utils.diagnostics import check_lean_available
from frontier_conjecture.utils.harness import load_manifest, run_verification_harness

router = APIRouter()

LEAN_WORKDIR = os.environ.get(
    "LEAN_WORKDIR",
    str(Path(__file__).resolve().parent.parent.parent.parent / "lean"),
)
MINIF2F_MANIFEST = Path(__file__).resolve().parent.parent.parent.parent / "benchmarks" / "miniF2F" / "manifest.json"


class MiniF2FRunResponse(BaseModel):
    """Response from running the miniF2F subset benchmark."""

    done: bool
    passed: bool
    total: int
    verified: int  # same as total if passed, else 0
    duration_seconds: float
    summary: str
    error: str | None = None


@router.post("/benchmark/mini-f2f", response_model=MiniF2FRunResponse)
def post_benchmark_mini_f2f() -> MiniF2FRunResponse:
    """Run lake build to verify the miniF2F subset. Blocking; may take 1–5 min."""
    diag = check_lean_available(LEAN_WORKDIR)
    if not diag["lean_available"]:
        return MiniF2FRunResponse(
            done=False,
            passed=False,
            total=0,
            verified=0,
            duration_seconds=0,
            summary="Lean is not available. Run locally with elan or use Docker.",
            error="lean_not_available",
        )
    try:
        total = 0
        if MINIF2F_MANIFEST.exists():
            data = load_manifest(MINIF2F_MANIFEST)
            total = len(data.get("problems", []))
        out = run_verification_harness(lean_workdir=LEAN_WORKDIR, timeout_seconds=300)
        passed = out["passed"]
        verified = total if passed else 0
        sec = out.get("duration_seconds", 0)
        if passed:
            summary = msg.MINIF2F_OK.format(n=verified, total=total or 3, sec=sec)
        else:
            reason = (out.get("verification", {}).get("stderr") or "unknown")[:200]
            summary = msg.MINIF2F_FAIL.format(reason=reason)
        return MiniF2FRunResponse(
            done=True,
            passed=passed,
            total=total or 3,
            verified=verified,
            duration_seconds=sec,
            summary=summary,
        )
    except Exception as e:
        return MiniF2FRunResponse(
            done=False,
            passed=False,
            total=0,
            verified=0,
            duration_seconds=0,
            summary="Something went wrong.",
            error=str(e),
        )
