"""Proof search and lemma discovery against frontier conjectures."""

import json
import os
from pathlib import Path
from typing import Any

import structlog

from frontier_conjecture.services.proof_client import ProofClient
from frontier_conjecture.services.proof_worker import attempt_proof
from frontier_conjecture.services.retrieval import retrieve_premises

logger = structlog.get_logger(__name__)


def run_proof_search(
    goal: str,
    proof_client: ProofClient,
    lean_workdir: str,
    *,
    retrieval_top_k: int = 10,
    timeout_seconds: int = 60,
    artifact_dir: str | Path | None = None,
) -> dict[str, Any]:
    """
    Run one proof attempt for a frontier goal; optionally store script and result in artifact_dir.
    """
    context = retrieve_premises(goal, top_k=retrieval_top_k) if retrieval_top_k else None
    result = attempt_proof(
        goal=goal,
        proof_client=proof_client,
        lean_workdir=lean_workdir,
        context=context,
        timeout_seconds=timeout_seconds,
    )
    if artifact_dir:
        artifact_path = Path(artifact_dir) / "frontier_attempts"
        artifact_path.mkdir(parents=True, exist_ok=True)
        # Append to a manifest or write per-run file
        run_file = artifact_path / "last_run.json"
        with open(run_file, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "goal_preview": goal[:200],
                    "success": result["success"],
                    "tactic_script": result["tactic_script"],
                    "lean_success": result["lean_result"]["success"],
                },
                f,
                indent=2,
            )
        logger.info("wrote frontier attempt", path=str(run_file))
    return result


def suggest_lemma_candidates(
    goal: str,
    *,
    model_client: Any = None,
    top_k: int = 5,
) -> list[str]:
    """
    Lemma discovery stub: suggest candidate lemmas (e.g. via prompted model or Lemmanaid-style).
    Returns list of informal or formal lemma statements to be formalized and verified in Lean.
    """
    if model_client is None:
        return []
    prompt = f"Given the following formal math goal, suggest {top_k} candidate lemmas that might help prove it. One per line, short.\n\nGoal: {goal[:500]}"
    response = model_client.complete(prompt, max_tokens=256)
    if not response:
        return []
    return [line.strip() for line in response.split("\n") if line.strip()][:top_k]
