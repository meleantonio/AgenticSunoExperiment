"""Abstract client for proof/tactic generation (DeepSeek-Prover, Goedel, etc.)."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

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
        prompt_parts = ["Goal:\n", goal]
        if context:
            prompt_parts.append("\nRelevant premises:\n")
            prompt_parts.append("\n".join(context))
        prompt_parts.append("\n\nProvide a Lean 4 proof script (by tactics or term).")
        prompt = "".join(prompt_parts)
        return self.model_client.complete(prompt, max_tokens=max_tokens, stop=["```", "\n\n\n"])
