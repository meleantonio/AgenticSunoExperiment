"""API for video summary: narration script and slides."""

from fastapi import APIRouter
from fastapi.responses import PlainTextResponse

from frontier_conjecture.services.video_summary import (
    build_narration_script,
    generate_slides_markdown,
    get_project_summary,
)

router = APIRouter()


@router.get("/video-summary/script", response_class=PlainTextResponse)
def get_video_summary_script() -> str:
    """Return the narration script (plain text) for the project video summary."""
    return build_narration_script()


@router.get("/video-summary/slides")
def get_video_summary_slides() -> dict:
    """Return structured summary and markdown slides for the project."""
    summary = get_project_summary()
    slides_md = generate_slides_markdown(summary)
    return {"summary": summary, "slides_markdown": slides_md}
