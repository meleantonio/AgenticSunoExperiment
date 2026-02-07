# Python app — FastAPI service.
# Build: docker build -f docker/python.Dockerfile -t frontier-python .
FROM python:3.12-slim

WORKDIR /app

# Install dependencies via pip (Rye not required in container; use frozen deps)
COPY pyproject.toml ./
RUN pip install --no-cache-dir -e .

COPY src/ src/
COPY config/ config/

ENV PYTHONPATH=/app/src
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

CMD ["uvicorn", "frontier_conjecture.main:app", "--host", "0.0.0.0", "--port", "8000"]
