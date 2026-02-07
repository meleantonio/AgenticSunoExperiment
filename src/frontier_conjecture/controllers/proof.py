"""Proof worker API: submit goal(s), get proof attempt result(s)."""

import os
from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from frontier_conjecture.services.proof_client import StubProofClient
from frontier_conjecture.services.proof_worker import attempt_proof, attempt_proofs_batch

router = APIRouter()

LEAN_WORKDIR = os.environ.get("LEAN_WORKDIR", str(Path(__file__).resolve().parent.parent.parent.parent / "lean"))


class ProofAttemptRequest(BaseModel):
    """Request body for proof attempt."""

    goal: str
    context: list[str] | None = None


class ProofAttemptResponse(BaseModel):
    """Response with attempt result."""

    success: bool
    tactic_script: str
    lean_success: bool
    attempt: int


class BatchProofGoalItem(BaseModel):
    """Single goal in a batch proof request."""

    goal: str
    context: list[str] | None = None


class BatchProofAttemptRequest(BaseModel):
    """Request body for batch proof attempt."""

    goals: list[BatchProofGoalItem]
    timeout_seconds: int = 60
    max_workers: int | None = None


class BatchProofAttemptResponse(BaseModel):
    """Response with one result per goal, in the same order."""

    results: list[ProofAttemptResponse]


@router.post("/proof/attempt", response_model=ProofAttemptResponse)
def post_proof_attempt(req: ProofAttemptRequest) -> ProofAttemptResponse:
    """Run one proof attempt: model generates script, Lean verifies."""
    client = StubProofClient()
    result = attempt_proof(
        goal=req.goal,
        proof_client=client,
        lean_workdir=LEAN_WORKDIR,
        context=req.context,
        timeout_seconds=60,
    )
    return ProofAttemptResponse(
        success=result["success"],
        tactic_script=result["tactic_script"],
        lean_success=result["lean_result"]["success"],
        attempt=result["attempt"],
    )


@router.post("/proof/attempt-batch", response_model=BatchProofAttemptResponse)
def post_proof_attempt_batch(req: BatchProofAttemptRequest) -> BatchProofAttemptResponse:
    """Run proof attempts for several theorems in parallel."""
    client = StubProofClient()
    goals = [{"goal": g.goal, "context": g.context} for g in req.goals]
    raw = attempt_proofs_batch(
        goals=goals,
        proof_client=client,
        lean_workdir=LEAN_WORKDIR,
        timeout_seconds=req.timeout_seconds,
        max_workers=req.max_workers,
    )
    results = [
        ProofAttemptResponse(
            success=r["success"],
            tactic_script=r["tactic_script"],
            lean_success=r["lean_result"]["success"],
            attempt=r["attempt"],
        )
        for r in raw
    ]
    return BatchProofAttemptResponse(results=results)
