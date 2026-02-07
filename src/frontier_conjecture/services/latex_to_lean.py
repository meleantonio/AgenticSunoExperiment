"""LaTeX to Lean 4 conversion using an LLM."""

from __future__ import annotations

from typing import TYPE_CHECKING

import structlog

if TYPE_CHECKING:
    from frontier_conjecture.services.model_client import ModelClient

logger = structlog.get_logger(__name__)

LATEX_TO_LEAN_SYSTEM = """You are a formalization assistant. Given a LaTeX document (or fragment) containing mathematical definitions, statements, or proofs, produce valid Lean 4 code that formalizes the same mathematics.

Rules:
- Output only Lean 4 code. Use Mathlib conventions and imports (e.g. Mathlib for analysis, algebra, number theory).
- Do not wrap the code in markdown code fences unless the user asks.
- If the LaTeX is a theorem or lemma, output a theorem/lemma statement and a proof (use sorry if the proof is non-trivial).
- Use standard Lean 4 syntax; prefer tactic proofs when readable.
- If the input is ambiguous or not mathematical, respond with a short comment and a minimal Lean snippet.
"""


def convert_latex_to_lean(
    latex_content: str,
    model_client: ModelClient,
    *,
    max_tokens: int = 4096,
) -> str:
    """
    Convert LaTeX content to Lean 4 code using the given model client.

    Args:
        latex_content: Raw LaTeX string (e.g. from an uploaded .tex file).
        model_client: LLM client used for completion (any provider).
        max_tokens: Maximum tokens for the model response.

    Returns:
        Generated Lean 4 code as a string. May be empty or a stub on failure.
    """
    if not latex_content or not latex_content.strip():
        return "-- Empty or missing LaTeX input."

    prompt = f"""Convert the following LaTeX to Lean 4 (use Mathlib, output only Lean code):

```latex
{latex_content.strip()}
```
"""
    out = model_client.complete(
        prompt,
        max_tokens=max_tokens,
        stop=["```latex", "``` Lean", "```lean"],
    )
    # Strip markdown code fences if present
    if out.startswith("```"):
        lines = out.split("\n")
        if lines[0].strip().startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        out = "\n".join(lines)
    return out.strip() if out else "-- Conversion produced no output."
