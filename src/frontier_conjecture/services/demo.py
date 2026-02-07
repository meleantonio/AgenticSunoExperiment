"""Demo runner: fixed list of provable Riemann goals with friendly results."""

from pathlib import Path
from typing import Any

from frontier_conjecture.services.proof_client import ProofClient
from frontier_conjecture.services.proof_worker import attempt_proofs_batch

RH_HEADER = "import Mathlib.NumberTheory.LSeries.RiemannZeta"

# Demo goals that the RiemannDemoProofClient can actually prove (verified in Lean).
DEMO_GOALS = [
    {"id": "riemann_toy", "name": "ζ(0) = -1/2", "goal": "theorem riemann_toy : riemannZeta 0 = -1/2 :="},
    {
        "id": "rh_implies_trivial",
        "name": "If RH then 0 = 0",
        "goal": "theorem rh_implies_trivial : RiemannHypothesis → 0 = (0 : ℝ) :=",
    },
]


class RiemannDemoProofClient(ProofClient):
    """
    Demo client: returns full Lean proofs for riemann_toy and rh_implies_trivial
    so that both verify. Other goals get an axiom placeholder.
    """

    def get_proof_script(
        self,
        goal: str,
        context: list[str] | None = None,
        *,
        max_tokens: int = 1024,
    ) -> str:
        if "riemannZeta 0 = -1/2" in goal or "riemann_toy" in goal:
            return "theorem riemann_toy : riemannZeta 0 = -1/2 := riemannZeta_zero"
        if "RiemannHypothesis → 0 = " in goal or "rh_implies_trivial" in goal:
            return "theorem rh_implies_trivial : RiemannHypothesis → 0 = (0 : ℝ) := fun _ => rfl"
        return "axiom riemann_hypothesis : RiemannHypothesis"


# P vs NP demo: self-contained snippet (local axiom) so temp file compiles without project import.
# The real formalization is in lean/frontier/PvsNP.lean; this verifies the proof script shape.
PVSNP_HEADER = """import Mathlib
axiom P_equals_NP : Prop"""

PVSNP_DEMO_GOALS = [
    {
        "id": "pvsnp_toy",
        "name": "If P=NP then 0 = 0",
        "goal": "theorem pvsnp_toy : P_equals_NP → 0 = (0 : ℕ) :=",
    },
    {
        "id": "p_equals_np_implies_trivial",
        "name": "If P=NP then True",
        "goal": "theorem p_equals_np_implies_trivial : P_equals_NP → True :=",
    },
]


class PvsNPDemoProofClient(ProofClient):
    """
    Demo client for P vs NP: returns proofs for toy consequences so they verify in Lean.
    Uses a local axiom P_equals_NP so the temp file compiles without importing the project.
    """

    def get_proof_script(
        self,
        goal: str,
        context: list[str] | None = None,
        *,
        max_tokens: int = 1024,
    ) -> str:
        if "0 = (0 : ℕ)" in goal and "P_equals_NP" in goal:
            return "theorem pvsnp_toy : P_equals_NP → 0 = (0 : ℕ) := fun _ => rfl"
        if "P_equals_NP → True" in goal or "p_equals_np_implies_trivial" in goal:
            return "theorem p_equals_np_implies_trivial : P_equals_NP → True := fun _ => trivial"
        # Open problem: no proof; placeholder that will not verify (sorry not allowed in strict build).
        return "theorem p_equals_np_open : P_equals_NP := sorry"


def run_demo(
    lean_workdir: str | Path,
    timeout_seconds: int = 90,
) -> list[dict[str, Any]]:
    """
    Run the Riemann demo: attempt to prove all demo goals in parallel and return results.

    Returns:
        List of dicts: id, name (str), verified (bool), detail (str, optional), in goal order.
    """
    client = RiemannDemoProofClient()
    goals = [{"goal": item["goal"], "context": None} for item in DEMO_GOALS]
    raw = attempt_proofs_batch(
        goals=goals,
        proof_client=client,
        lean_workdir=str(lean_workdir),
        timeout_seconds=timeout_seconds,
        header=RH_HEADER,
    )
    return [
        {
            "id": item["id"],
            "name": item["name"],
            "verified": r["lean_result"]["success"],
            "detail": (r["lean_result"].get("stderr", "")[:200] if not r["lean_result"]["success"] else None),
        }
        for item, r in zip(DEMO_GOALS, raw, strict=True)
    ]
