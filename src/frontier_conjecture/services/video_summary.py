"""Video summary: narration script and optional audio/video generation for the project."""

from pathlib import Path
from typing import Any

# Structured summary of the project for narration (avoids reading files at runtime).
PROJECT_SUMMARY = {
    "title": "Frontier Mathematical Conjecture Solver",
    "tagline": "Research platform for AI-assisted formal mathematics targeting frontier conjectures.",
    "sections": [
        {
            "heading": "What this project does",
            "points": [
                "This app uses AI and the Lean 4 proof assistant to work on some of the hardest "
                "open problems in mathematics: the Riemann Hypothesis, P equals NP, the Collatz "
                "conjecture, and others.",
                "Every proposed proof or lemma is verified in Lean 4. Nothing is trusted until "
                "the proof checker says it's correct.",
            ],
        },
        {
            "heading": "How it works",
            "points": [
                "We formalize conjectures and theorems in Lean 4, using the Mathlib library. "
                "AI models suggest proof steps or tactics, and Lean verifies them.",
                "You can run a quick Riemann demo that proves two small theorems, or run the "
                "miniF2F benchmark. The same pipeline supports proof search on frontier problems.",
            ],
        },
        {
            "heading": "What you can try",
            "points": [
                "Run the Riemann demo in 30 seconds with Docker or locally: one command verifies "
                "that the zeta function at zero equals minus one half, and a trivial consequence "
                "of the Riemann Hypothesis.",
                "Use the web UI to run the demo, upload Lean or LaTeX, or describe what you need "
                "by voice. Deploy on Vercel with one click for the API and landing page.",
            ],
        },
        {
            "heading": "Bottom line",
            "points": [
                "This is a research platform: we maximize the chance of progress on formalization, "
                "lemma discovery, and proof search, with full verification. No result counts until "
                "Lean says so.",
            ],
        },
    ],
}


def get_project_summary() -> dict[str, Any]:
    """Return the structured project summary (title, tagline, sections)."""
    return PROJECT_SUMMARY.copy()


def build_narration_script(summary: dict[str, Any] | None = None) -> str:
    """Build a plain-text narration script suitable for TTS or voice-over."""
    data = summary or get_project_summary()
    parts = [
        f"Welcome. This video explains the {data['title']}.",
        data["tagline"],
        "",
    ]
    for section in data["sections"]:
        parts.append(section["heading"] + ".")
        for point in section["points"]:
            parts.append(point)
        parts.append("")
    parts.append("Thanks for watching.")
    return "\n".join(parts).strip()


def write_script_to_file(output_path: Path, script: str | None = None) -> Path:
    """Write the narration script to a file. Returns the path."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    text = script if script is not None else build_narration_script()
    output_path.write_text(text, encoding="utf-8")
    return output_path


def generate_audio(script: str, output_path: Path, lang: str = "en") -> Path | None:
    """
    Generate an audio file from the narration script using gTTS (optional dependency).
    Returns the output path on success, None if gTTS is not installed.
    """
    try:
        from gtts import gTTS
    except ImportError:
        return None
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    tts = gTTS(text=script, lang=lang, slow=False)
    tts.save(str(output_path))
    return output_path


def generate_slides_markdown(summary: dict[str, Any] | None = None) -> str:
    """Generate a markdown document that can be used as slides (one heading + bullets per section)."""
    data = summary or get_project_summary()
    lines = [
        f"# {data['title']}",
        "",
        data["tagline"],
        "---",
        "",
    ]
    for section in data["sections"]:
        lines.append(f"## {section['heading']}")
        lines.append("")
        for point in section["points"]:
            lines.append(f"- {point}")
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("*Thanks for watching.*")
    return "\n".join(lines)


def video_summary_script() -> str:
    """Convenience: return the full narration script (for API/CLI)."""
    return build_narration_script()
