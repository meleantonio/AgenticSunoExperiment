# GitHub automation for Frontier Conjecture Solver

This document describes how GitHub is automated for this repo: CI/CD, dependency updates, security, and release flow. It aligns with [SPECS.md](SPECS.md) (formal verification, regression, reproducibility).

---

## 1. Current automation

### 1.1 CI (`.github/workflows/ci.yml`)

Runs on every push/PR to `main` / `master`:

| Job     | Purpose |
|--------|---------|
| **test** | Python: Ruff lint, pytest (with pip cache). Ensures code style and unit tests pass. |
| **lean** | Lean 4: elan + `lake update`, `lake exe cache get`, `lake build`. Ensures the Lean project and Mathlib build. |

Optional: add a **verification** job that runs `scripts/run_verification_harness.py` after Lean build to enforce regression on a fixed proof subset (see spec: “run proof harness on a fixed subset”).

### 1.2 Docker

- `docker-compose.yml` and `docker/` provide reproducible runs (Lean + Python app).
- CI currently runs native elan/lake and Python (faster for PRs). Docker is used for local and deployment parity.

---

## 2. Recommended additions

### 2.1 Dependabot (`.github/dependabot.yml`)

- **Python**: weekly updates for `pyproject.toml` (and `requirements.txt` if added).
- **GitHub Actions**: weekly updates for workflow versions (`actions/checkout@v4`, etc.).
- **Docker**: optional weekly updates for base images in `docker/*.Dockerfile`.

Reduces drift and security risk; review PRs and re-run CI before merging.

### 2.2 Caching in CI

- **pip**: cache `~/.cache/pip` by `pyproject.toml` (or lockfile hash if you add one).
- **Lean/Mathlib**: `lake exe cache get` already uses Mathlib’s cache; consider caching `~/.lake` or the elan toolchain to speed repeated runs (optional, can increase cache size).

### 2.3 Optional: coverage reporting

- `pyproject.toml` already has `pytest-cov` and `fail_under = 80`.
- In CI, run `pytest --cov` and optionally upload to Codecov/Coverage.io via their GitHub Actions (secrets in repo settings).

### 2.4 Optional: release workflow

When you version releases (e.g. `v0.1.0`):

- **Tag-based**: On push of tag `v*`, build and push Docker images (e.g. GHCR), or attach Python wheel/sdist as release assets.
- **Changelog**: Optionally generate from conventional commits or a `CHANGELOG.md` (e.g. `git-cliff` or manual).

### 2.5 Optional: security scanning

- **CodeQL**: Enable in repo Security tab (CodeQL Analysis workflow) for Python (and Lean if/when supported).
- **Dependabot security updates**: Enabled via `dependabot.yml`; Dependabot will open PRs for known vulnerabilities.

### 2.6 Branch protection (manual in GitHub)

Suggested rules for `main` (or default branch):

- Require status checks: `test`, `lean` (and optionally `verification` / coverage if added).
- Require “branch up to date” before merge.
- Optional: require review, disallow force-push.

---

## 3. Workflow matrix (optional)

If you add support for multiple Python or Lean versions:

- **Python**: e.g. `python-version: ["3.10", "3.12"]` in a matrix (pyproject already has `>=3.10`).
- **Lean**: stick to a single toolchain in `lean/lean-toolchain` for reproducibility; add a second job only if you explicitly support another toolchain.

---

## 4. Summary

| Area            | Status / action |
|-----------------|------------------|
| CI (test + Lean; optional verification job) | Implemented |
| Dependabot      | Add config (recommended) |
| Pip cache       | Add to CI (recommended) |
| Coverage upload | Optional |
| Release (tag → Docker/artifacts) | Optional when you version |
| CodeQL / security | Optional; enable in Security tab |
| Branch protection | Configure in GitHub UI |

Keeping CI fast and deterministic (fixed seeds, pinned Mathlib) supports the spec’s goals: formal verification on every change and a stable regression harness.
