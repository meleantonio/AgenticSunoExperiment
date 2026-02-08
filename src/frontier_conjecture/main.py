"""FastAPI application entrypoint."""

from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from frontier_conjecture import __version__
from frontier_conjecture.controllers import api_v1, benchmark, demo, jobs, proof, status, upload, video_summary
from frontier_conjecture.controllers.landing import get_landing_html


def _configure_logging() -> None:
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.dev.ConsoleRenderer() if __debug__ else structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown."""
    _configure_logging()
    yield
    # Shutdown: close connections, etc. if needed


app = FastAPI(
    title="Frontier Conjecture",
    description="Research platform for AI-assisted formal mathematics targeting frontier conjectures.",
    version=__version__,
    lifespan=lifespan,
)

app.include_router(status.router, prefix="/api", tags=["internal"])
app.include_router(proof.router, prefix="/api", tags=["proof"])
app.include_router(demo.router, prefix="/api", tags=["demo"])
app.include_router(benchmark.router, prefix="/api", tags=["benchmark"])
app.include_router(jobs.router, prefix="/api", tags=["jobs"])
app.include_router(api_v1.router, prefix="/api", tags=["public-api"])
app.include_router(upload.router, prefix="/api", tags=["upload"])
app.include_router(video_summary.router, prefix="/api", tags=["video-summary"])


@app.get("/", response_class=HTMLResponse)
def landing() -> HTMLResponse:
    """Landing page: one button to run the Riemann demo."""
    return HTMLResponse(get_landing_html())


@app.get("/health")
def health() -> dict[str, str]:
    """Health check for Docker and load balancers."""
    return {"status": "ok"}


def run() -> None:
    """Run uvicorn server (used by frontier-serve script)."""
    import uvicorn
    uvicorn.run(
        "frontier_conjecture.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )


if __name__ == "__main__":
    run()
