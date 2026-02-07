"""Health and status endpoints."""

from fastapi import APIRouter
from pydantic import BaseModel

from frontier_conjecture import __version__

router = APIRouter()


class StatusResponse(BaseModel):
    """Status payload for GET /api/status."""

    status: str = "ok"
    version: str = __version__


@router.get("/status", response_model=StatusResponse)
def get_status() -> StatusResponse:
    """Internal status check; verifies Docker + Python app is up."""
    return StatusResponse(status="ok", version=__version__)
