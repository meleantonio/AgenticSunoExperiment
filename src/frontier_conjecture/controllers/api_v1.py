"""
Public API v1: stable, versioned endpoints for external tools.

Submit goal -> job_id; poll for result. Optional API key via env API_KEY or FRONTIER_API_KEY
(X-API-Key header). When set, requests without the key receive 401.
"""

import os

from fastapi import APIRouter, Depends, HTTPException, Request

from frontier_conjecture.controllers import jobs, proof


def require_optional_api_key(request: Request) -> None:
    """If API_KEY or FRONTIER_API_KEY is set, require X-API-Key header to match."""
    key = os.environ.get("FRONTIER_API_KEY") or os.environ.get("API_KEY")
    if not key:
        return
    if request.headers.get("X-API-Key") != key:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


router = APIRouter(
    prefix="/v1",
    tags=["public-api-v1"],
    dependencies=[Depends(require_optional_api_key)],
)
router.include_router(proof.router, prefix="/proof")
router.include_router(jobs.router)
