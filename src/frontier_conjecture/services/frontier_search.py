"""Proof search and lemma discovery against frontier conjectures."""

import json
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
    Lemma discovery: suggest candidate lemmas (prompted model or Lemmanaid-style).
    Returns list of informal or formal lemma statements to be formalized and verified in Lean.
    """
    if model_client is None:
        return []
    prompt = (
        f"Given the following formal math goal, suggest {top_k} candidate lemmas that might help prove it. "
        "Give one lemma per line, short and precise (Lean 4 style if possible).\n\nGoal: "
        f"{goal[:500]}"
    )
    response = model_client.complete(prompt, max_tokens=512)
    if not response:
        return []
    lines = [line.strip() for line in response.split("\n") if line.strip()]
    # Filter out lines that look like commentary (e.g. starting with # or -)
    candidates = [ln for ln in lines if not ln.startswith("#") and not ln.startswith("-")][:top_k]
    return candidates


def curriculum_ordering(
    problems: list[dict[str, Any]],
    *,
    by_difficulty: bool = False,
    by_progress: bool = False,
) -> list[dict[str, Any]]:
    """
    Order problems for expert iteration (curriculum). By default returns original order.
    When by_difficulty or by_progress is True, can prioritize easier or higher-progress items
    (stub: not yet implemented; returns copy of list).
    """
    result = list(problems)
    if by_difficulty:
        # Placeholder: sort by problem id length (shorter = often simpler) or leave as-is
        result.sort(key=lambda p: (len(str(p.get("id", ""))), str(p.get("id", ""))))
    if by_progress:
        # Placeholder: would use artifact data to rank by "closeness" to proof
        pass
    return result
