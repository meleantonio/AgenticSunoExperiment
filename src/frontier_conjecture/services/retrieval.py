"""Retrieval: LeanDojo-style premise selection (wrapper)."""

import os
from pathlib import Path

import structlog

logger = structlog.get_logger(__name__)


def _retrieve_via_lean_dojo(
    goal: str,
    index_path: str,
    top_k: int,
) -> list[str]:
    """
    Use LeanDojo/ReProver when available: load index, embed goal, return top-k premises.
    Returns [] if lean_dojo is not installed or API is unavailable.
    """
    try:
        # LeanDojo 2.x may expose a retriever; ReProver uses trained retrievers.
        # Try common patterns: lean_dojo.Retriever or similar.
        import lean_dojo  # type: ignore[import-untyped]

        if hasattr(lean_dojo, "Retriever"):
            retriever = lean_dojo.Retriever(index_path)
            results = retriever.retrieve(goal, top_k=top_k)
            if isinstance(results, list):
                return [r if isinstance(r, str) else getattr(r, "name", str(r)) for r in results][:top_k]
            return []
        # Optional: lean_dojo.reprover or lean_dojo.premise_selection
        if hasattr(lean_dojo, "retrieve_premises"):
            return lean_dojo.retrieve_premises(goal, index_path=index_path, top_k=top_k)[:top_k]
    except ImportError:
        logger.debug("lean_dojo not installed; retrieval disabled")
    except Exception as e:
        logger.warning("LeanDojo retrieval failed", error=str(e), index_path=index_path)
    return []


def retrieve_premises(
    goal: str,
    *,
    top_k: int = 10,
    index_path: str | None = None,
) -> list[str]:
    """
    Return top-k relevant premises/lemmas for the goal (LeanDojo/ReProver style).

    Set LEANDOJO_INDEX or pass index_path to use a real index (requires lean-dojo
    and an existing index). When LeanDojo is not installed or index is missing,
    returns an empty list.
    """
    index_path = index_path or os.environ.get("LEANDOJO_INDEX")
    if not index_path or not Path(index_path).exists():
        logger.debug("retrieval: no index path or path missing, returning []", goal_preview=goal[:80])
        return []
    premises = _retrieve_via_lean_dojo(goal, index_path, top_k)
    if premises:
        logger.debug("retrieval returned n premises", n=len(premises), goal_preview=goal[:80])
    return premises


def retrieve_premises_with_scores(
    goal: str,
    *,
    top_k: int = 10,
    index_path: str | None = None,
) -> list[tuple[str, float]]:
    """Return top-k (premise, score) pairs. Uses retrieve_premises; scores set to 1.0 when unknown."""
    premises = retrieve_premises(goal, top_k=top_k, index_path=index_path)
    return [(p, 1.0) for p in premises]
