"""Health and status endpoints."""

import os
from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from frontier_conjecture import __version__
from frontier_conjecture.utils.diagnostics import check_lean_available

router = APIRouter()

LEAN_WORKDIR = os.environ.get(
    "LEAN_WORKDIR",
    str(Path(__file__).resolve().parent.parent.parent.parent / "lean"),
)


class StatusResponse(BaseModel):
    """Status payload for GET /api/status."""

    status: str = "ok"
    version: str = __version__


class DiagnosticsApiResponse(BaseModel):
    """Full diagnostics for GET /api/diagnostics (Lean, Mathlib, user message)."""

    lean_available: bool
    mathlib_built: bool | None
    message: str
    system_status: str  # "ready" | "limited"
    docker_suggestion: str = ""


@router.get("/status", response_model=StatusResponse)
def get_status() -> StatusResponse:
    """Internal status check; verifies Docker + Python app is up."""
    return StatusResponse(status="ok", version=__version__)


@router.get("/diagnostics", response_model=DiagnosticsApiResponse)
def get_diagnostics() -> DiagnosticsApiResponse:
    """Diagnostics for reliability: Lean available, Mathlib built, and short user message."""
    diag = check_lean_available(LEAN_WORKDIR)
    return DiagnosticsApiResponse(
        lean_available=diag["lean_available"],
        mathlib_built=diag.get("mathlib_built"),
        message=diag["message"],
        system_status="ready" if diag["lean_available"] else "limited",
        docker_suggestion=diag.get("docker_suggestion", ""),
    )
