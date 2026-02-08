"""Job queue API: enqueue proof-search/benchmark jobs, poll for completion."""

import os
import threading
from pathlib import Path
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from frontier_conjecture.services.proof_client import get_proof_client_for_model
from frontier_conjecture.services.proof_worker import attempt_proof

router = APIRouter()

LEAN_WORKDIR = os.environ.get(
    "LEAN_WORKDIR",
    str(Path(__file__).resolve().parent.parent.parent.parent / "lean"),
)

# In-memory job store: job_id -> { status, result?, error? }
_jobs: dict[str, dict[str, Any]] = {}
_jobs_lock = threading.Lock()


def _run_proof_job(job_id: str, goal: str, context: list[str] | None, timeout_seconds: int) -> None:
    """Background: run one proof attempt and store result in _jobs."""
    try:
        client = get_proof_client_for_model(os.environ.get("FORMAL_PROOF_MODEL"))
        result = attempt_proof(
            goal=goal,
            proof_client=client,
            lean_workdir=LEAN_WORKDIR,
            context=context,
            timeout_seconds=timeout_seconds,
        )
        with _jobs_lock:
            _jobs[job_id]["status"] = "completed"
            _jobs[job_id]["result"] = {
                "tactic_script": result["tactic_script"],
                "lean_result": result["lean_result"],
                "success": result["success"],
            }
    except Exception as e:
        with _jobs_lock:
            _jobs[job_id]["status"] = "failed"
            _jobs[job_id]["error"] = str(e)


class JobEnqueueRequest(BaseModel):
    """Request to enqueue a proof-search job."""

    goal: str
    context: list[str] | None = None
    timeout_seconds: int = 60


class JobEnqueueResponse(BaseModel):
    """Response with job_id for polling."""

    job_id: str
    status: str = "pending"


class JobStatusResponse(BaseModel):
    """Job status and result when completed."""

    job_id: str
    status: str  # pending | running | completed | failed
    result: dict[str, Any] | None = None
    error: str | None = None


@router.post("/jobs", response_model=JobEnqueueResponse)
def post_job(req: JobEnqueueRequest) -> JobEnqueueResponse:
    """Enqueue a proof-search job; returns job_id. Poll GET /jobs/{job_id} for completion."""
    job_id = str(uuid4())
    with _jobs_lock:
        _jobs[job_id] = {"status": "pending", "result": None, "error": None}
    thread = threading.Thread(
        target=_run_proof_job,
        args=(job_id, req.goal, req.context, req.timeout_seconds),
    )
    with _jobs_lock:
        _jobs[job_id]["status"] = "running"
    thread.start()
    return JobEnqueueResponse(job_id=job_id, status="running")


@router.get("/jobs/{job_id}", response_model=JobStatusResponse)
def get_job_status(job_id: str) -> JobStatusResponse:
    """Poll for job status and result."""
    with _jobs_lock:
        if job_id not in _jobs:
            raise HTTPException(status_code=404, detail="Job not found")
        j = _jobs[job_id].copy()
    return JobStatusResponse(
        job_id=job_id,
        status=j["status"],
        result=j.get("result"),
        error=j.get("error"),
    )
