# Python app — FastAPI service.
# Build: docker build -f docker/python.Dockerfile -t frontier-python .
# Production (AWS): docker build -f docker/python.Dockerfile --target prod -t frontier-python:prod .
FROM python:3.12-slim AS base

WORKDIR /app

# Install dependencies via pip (Rye not required in container; use frozen deps)
COPY pyproject.toml ./
RUN pip install --no-cache-dir -e .

COPY src/ src/
COPY config/ config/

ENV PYTHONPATH=/app/src
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

# Development target (default): reload enabled for local/docker-compose
FROM base AS dev
CMD ["uvicorn", "frontier_conjecture.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# Production target: no reload, non-root user, healthcheck (for ECS/ALB)
FROM base AS prod
RUN adduser --disabled-password --gecos "" appuser && chown -R appuser:appuser /app
USER appuser
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1
CMD ["uvicorn", "frontier_conjecture.main:app", "--host", "0.0.0.0", "--port", "8000"]
