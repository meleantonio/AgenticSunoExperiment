# Lean 4 + Mathlib — pinned toolchain and dependency.
# Build: docker build -f docker/lean.Dockerfile -t frontier-lean .
# Run lake build: docker run --rm frontier-lean lake build
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install elan (Lean toolchain manager)
ENV PATH="/root/.elan/bin:${PATH}"
RUN curl https://elan.lean-lang.org/elan-init.sh -sSf | sh -s -- -y

WORKDIR /app

# Copy Lean project (lean-toolchain pins Lean version; lakefile.toml pins Mathlib)
COPY lean/lean-toolchain lean/
COPY lean/lakefile.toml lean/
COPY lean/FrontierConjecture.lean lean/

WORKDIR /app/lean

# Install toolchain and fetch Mathlib; then build project
RUN elan toolchain install lean4 && \
    lake update && \
    lake exe cache get || true && \
    lake build

WORKDIR /app/lean
