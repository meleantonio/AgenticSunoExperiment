"""Demo API: run Riemann demo and return friendly results."""

import os
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from frontier_conjecture.cli import messages as msg
from frontier_conjecture.services.demo import run_demo
from frontier_conjecture.utils.diagnostics import check_lean_available

router = APIRouter()

# Explainer text for each demo theorem (for UI after run).
DEMO_EXPLANATIONS: dict[str, str] = {
    "riemann_toy": msg.EXPLAIN_RIEMANN_TOY,
    "rh_implies_trivial": msg.EXPLAIN_RH_IMPLIES_TRIVIAL,
}

LEAN_WORKDIR = os.environ.get(
    "LEAN_WORKDIR",
    str(Path(__file__).resolve().parent.parent.parent.parent / "lean"),
)


class DemoResultItem(BaseModel):
    """Single theorem result."""

    id: str
    name: str
    verified: bool
    detail: str | None = None
    explanation: str | None = None


class DemoRunResponse(BaseModel):
    """Response from running the demo."""

    done: bool
    results: list[DemoResultItem]
    summary: str
    error: str | None = None


class DiagnosticsResponse(BaseModel):
    """Diagnostics for UI (Lean available, message)."""

    lean_available: bool
    message: str
    system_status: str  # "ready" | "limited"


class LastRunResponse(BaseModel):
    """Last successful demo run (for UI history)."""

    at: str
    summary: str
    results: list[DemoResultItem]
    n_verified: int


# In-memory last run (per process); cleared on restart.
_last_demo_run: LastRunResponse | None = None


@router.get("/demo/last-run", response_model=LastRunResponse | None)
def get_demo_last_run() -> LastRunResponse | None:
    """Return the last successful demo run, if any."""
    return _last_demo_run


@router.post("/demo/run", response_model=DemoRunResponse)
def post_demo_run() -> DemoRunResponse:
    """Run the Riemann demo: verify 2 toy theorems in Lean. Blocking; may take 1–2 min."""
    diag = check_lean_available(LEAN_WORKDIR)
    if not diag["lean_available"]:
        return DemoRunResponse(
            done=False,
            results=[],
            summary="Lean is not available. Run in Docker or install elan (see docs/SETUP_LEAN.md).",
            error="lean_not_available",
        )
    try:
        raw = run_demo(lean_workdir=LEAN_WORKDIR, timeout_seconds=90)
        results = [
            DemoResultItem(
                id=r["id"],
                name=r["name"],
                verified=r["verified"],
                detail=r.get("detail"),
                explanation=DEMO_EXPLANATIONS.get(r["id"]),
            )
            for r in raw
        ]
        n = sum(1 for r in results if r.verified)
        if n:
            summary = f"We verified {n} theorem(s)! 1) ζ(0) = -1/2  2) If the Riemann Hypothesis is true, then 0=0 (a trivial check)."
        else:
            summary = "No theorems were verified this run. Check that Lean and Mathlib are built (e.g. cd lean && lake build)."
        resp = DemoRunResponse(done=True, results=results, summary=summary)
        if n:
            global _last_demo_run
            _last_demo_run = LastRunResponse(
                at=datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                summary=summary,
                results=results,
                n_verified=n,
            )
        return resp
    except Exception as e:
        return DemoRunResponse(
            done=False,
            results=[],
            summary="Something went wrong.",
            error=str(e),
        )


@router.get("/demo/diagnostics", response_model=DiagnosticsResponse)
def get_demo_diagnostics() -> DiagnosticsResponse:
    """Return whether Lean is available for the demo (for UI status indicator)."""
    diag = check_lean_available(LEAN_WORKDIR)
    return DiagnosticsResponse(
        lean_available=diag["lean_available"],
        message=diag["message"],
        system_status="ready" if diag["lean_available"] else "limited",
    )
