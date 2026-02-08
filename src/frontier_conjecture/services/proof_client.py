"""Abstract client for proof/tactic generation (DeepSeek-Prover, Goedel, etc.)."""

import os
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from frontier_conjecture.services.model_client import ModelClient


class ProofClient(ABC):
    """Abstract interface for getting tactic scripts or proof scripts from a model."""

    @abstractmethod
    def get_proof_script(
        self,
        goal: str,
        context: list[str] | None = None,
        *,
        max_tokens: int = 1024,
    ) -> str:
        """
        Request a proof script (or next tactic) for the given goal.

        Args:
            goal: Lean 4 goal state or statement.
            context: Optional list of premise/lemma statements.
            max_tokens: Max tokens to generate.

        Returns:
            Raw proof script (tactics or full proof) as string.
        """
        ...


def _build_tactic_prompt(goal: str, context: list[str] | None, *, prefix: str = "Goal:") -> str:
    """Build a standard tactic-generation prompt."""
    parts = [prefix, "\n", goal]
    if context:
        parts.append("\nRelevant premises:\n")
        parts.append("\n".join(context))
    parts.append("\n\nProvide a Lean 4 proof script (by tactics or term).")
    return "".join(parts)


class StubProofClient(ProofClient):
    """Stub that returns a placeholder script (for testing without a model)."""

    def get_proof_script(
        self,
        goal: str,
        context: list[str] | None = None,
        *,
        max_tokens: int = 1024,
    ) -> str:
        """Return a trivial tactic that may not prove the goal."""
        return "sorry"


class ModelBackedProofClient(ProofClient):
    """Proof client that uses a ModelClient (e.g. OpenAI, vLLM) for proof script generation."""

    def __init__(self, model_client: "ModelClient") -> None:
        self.model_client = model_client

    def get_proof_script(
        self,
        goal: str,
        context: list[str] | None = None,
        *,
        max_tokens: int = 1024,
    ) -> str:
        """Build prompt and return model completion as proof script."""
        prompt = _build_tactic_prompt(goal, context)
        return self.model_client.complete(prompt, max_tokens=max_tokens, stop=["```", "\n\n\n"])


class DeepSeekProverClient(ProofClient):
    """
    Adapter for DeepSeek-Prover-V2 (vLLM/TGI or OpenAI-compatible endpoint).
    Uses tactic-generation prompt format; calls FORMAL_PROOF_ENDPOINT when set.
    """

    def __init__(self, model_client: Optional["ModelClient"] = None) -> None:
        if model_client is None:
            from frontier_conjecture.services.model_client import (
                ModelRole,
                get_model_client,
            )
            self.model_client = get_model_client(ModelRole.FORMAL_PROOF)
        else:
            self.model_client = model_client

    def get_proof_script(
        self,
        goal: str,
        context: list[str] | None = None,
        *,
        max_tokens: int = 1024,
    ) -> str:
        """Generate Lean 4 tactic script via DeepSeek-Prover-V2 style API."""
        prompt = _build_tactic_prompt(
            goal, context, prefix="Generate a Lean 4 proof for the following goal:"
        )
        return self.model_client.complete(prompt, max_tokens=max_tokens, stop=["```", "\n\n\n"])


class GoedelProverClient(ProofClient):
    """
    Adapter for Goedel-Prover (statement formalization + proof generation).
    Uses OpenAI-compatible or dedicated endpoint when configured.
    """

    def __init__(self, model_client: Optional["ModelClient"] = None) -> None:
        if model_client is None:
            from frontier_conjecture.services.model_client import (
                ModelRole,
                get_model_client,
            )
            self.model_client = get_model_client(ModelRole.FORMAL_PROOF)
        else:
            self.model_client = model_client

    def get_proof_script(
        self,
        goal: str,
        context: list[str] | None = None,
        *,
        max_tokens: int = 1024,
    ) -> str:
        """Generate Lean 4 proof (formalize statement if needed, then prove)."""
        prompt = _build_tactic_prompt(
            goal, context,
            prefix="Formalize and prove the following in Lean 4 (goal or informal statement):"
        )
        return self.model_client.complete(prompt, max_tokens=max_tokens, stop=["```", "\n\n\n"])


def get_proof_client_for_model(
    formal_proof_model: str | None = None,
    *,
    formal_proof_endpoint: str | None = None,
) -> ProofClient:
    """
    Return a ProofClient for the given config (ablations: formal_proof_model).
    formal_proof_model: "deepseek", "deepseek-prover", "goedel", "goedel-prover" -> dedicated adapter;
    "stub" or missing -> StubProofClient. When endpoint is set, uses it for formal proof.
    """
    model = (formal_proof_model or os.environ.get("FORMAL_PROOF_MODEL", "stub")).lower()
    if model in ("stub", ""):
        return StubProofClient()
    if model in ("deepseek", "deepseek-prover"):
        return DeepSeekProverClient()
    if model in ("goedel", "goedel-prover"):
        return GoedelProverClient()
    # Generic model-backed (e.g. OpenAI) when endpoint is set
    from frontier_conjecture.services.model_client import (
        ModelRole,
        get_model_client,
    )
    client = get_model_client(
        ModelRole.FORMAL_PROOF,
        formal_proof_endpoint=formal_proof_endpoint or os.environ.get("FORMAL_PROOF_ENDPOINT"),
    )
    return ModelBackedProofClient(client)
