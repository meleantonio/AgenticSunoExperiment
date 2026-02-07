"""Retrieval: LeanDojo-style premise selection (wrapper)."""

import os
from pathlib import Path
from typing import Any

import structlog

logger = structlog.get_logger(__name__)


def retrieve_premises(
    goal: str,
    *,
    top_k: int = 10,
    index_path: str | None = None,
) -> list[str]:
    """
    Return top-k relevant premises/lemmas for the goal (LeanDojo/ReProver style).

    This is a stub: when LeanDojo is not installed, returns an empty list.
    Set LEANDOJO_INDEX or pass index_path to use a real index.
    """
    index_path = index_path or os.environ.get("LEANDOJO_INDEX")
    if not index_path or not Path(index_path).exists():
        logger.debug("retrieval stub: no index, returning []", goal_preview=goal[:80])
        return []
    # Placeholder for LeanDojo API: load index, embed goal, return top-k
    # try:
    #     from lean_dojo import LeanDojo  # type: ignore
    #     ...
    # except ImportError:
    return []


def retrieve_premises_with_scores(
    goal: str,
    *,
    top_k: int = 10,
    index_path: str | None = None,
) -> list[tuple[str, float]]:
    """Return top-k (premise, score) pairs. Stub returns empty list."""
    premises = retrieve_premises(goal, top_k=top_k, index_path=index_path)
    return [(p, 1.0) for p in premises]
