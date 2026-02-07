"""Proof worker: orchestrate model + Lean to attempt a proof."""

import concurrent.futures
from typing import Any

import structlog

from frontier_conjecture.services.lean_runner import run_lean_script
from frontier_conjecture.services.proof_client import ProofClient

logger = structlog.get_logger(__name__)


def attempt_proof(
    goal: str,
    proof_client: ProofClient,
    lean_workdir: str,
    context: list[str] | None = None,
    *,
    timeout_seconds: int = 60,
    max_depth: int = 1,
    header: str = "import Mathlib",
) -> dict[str, Any]:
    """
    Request a proof script from the model and verify it with Lean.

    Args:
        goal: Lean 4 goal or statement (e.g. theorem statement).
        proof_client: Client for model (DeepSeek-Prover, Goedel, or stub).
        lean_workdir: Path to Lean 4 project root.
        context: Optional premises/retrieval results.
        timeout_seconds: Timeout for Lean run.
        max_depth: Max number of attempts (future: expand for search).
        header: Lean imports to prepend.

    Returns:
        Dict with success (bool), tactic_script (str), lean_result (dict), attempt (int).
    """
    script = proof_client.get_proof_script(goal, context=context)
    # Script is expected to be a full Lean snippet (e.g. theorem ... := by ...)
    lean_result = run_lean_script(
        script,
        lean_workdir=lean_workdir,
        timeout_seconds=timeout_seconds,
        header=header,
    )
    return {
        "success": lean_result["success"],
        "tactic_script": script,
        "lean_result": lean_result,
        "attempt": 1,
    }


def attempt_proofs_batch(
    goals: list[dict[str, Any]],
    proof_client: ProofClient,
    lean_workdir: str,
    *,
    timeout_seconds: int = 60,
    max_depth: int = 1,
    header: str = "import Mathlib",
    max_workers: int | None = None,
) -> list[dict[str, Any]]:
    """
    Run proof attempts for multiple theorems in parallel.

    Args:
        goals: List of items with "goal" (str) and optional "context" (list[str] | None).
        proof_client: Client for model (shared across attempts).
        lean_workdir: Path to Lean 4 project root.
        timeout_seconds: Timeout per Lean run.
        max_depth: Max number of attempts per goal (future use).
        header: Lean imports to prepend.
        max_workers: Max concurrent proof attempts (default: min(4, len(goals))).

    Returns:
        List of result dicts in the same order as goals (success, tactic_script, lean_result, attempt).
    """
    n = len(goals)
    workers = max_workers if max_workers is not None else min(4, max(1, n))
    if n == 0:
        return []

    def run_one(item: dict[str, Any]) -> dict[str, Any]:
        goal = item.get("goal", "")
        context = item.get("context")
        return attempt_proof(
            goal=goal,
            proof_client=proof_client,
            lean_workdir=lean_workdir,
            context=context,
            timeout_seconds=timeout_seconds,
            max_depth=max_depth,
            header=header,
        )

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(run_one, g) for g in goals]
        results = []
        for fut in futures:
            try:
                results.append(fut.result())
            except Exception as e:
                logger.exception("proof attempt failed in batch")
                results.append({
                    "success": False,
                    "tactic_script": "",
                    "lean_result": {"success": False, "stderr": str(e), "return_code": -1},
                    "attempt": 1,
                })
    return results
