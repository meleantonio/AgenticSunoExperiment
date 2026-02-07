# Frontier Mathematical Conjecture Solver

Research platform for AI-assisted formal mathematics targeting frontier conjectures (e.g. P=NP, Riemann Hypothesis).

**All proposed proofs and lemmas are verified in Lean 4;** no result is trusted without formal verification.

> **Repository:** This project lives in the [AgenticSunoExperiment](https://github.com/antoniomele/AgenticSunoExperiment) repo. The codebase is the Frontier Mathematical Conjecture Solver (Python package `frontier-conjecture`).

## Try it in 30 seconds

Run the Riemann demo to see two small theorems verified by Lean. No config needed.

**Option 1 — Docker (easiest):**
```bash
docker compose run app frontier demo
```

**Option 2 — Local (requires [Lean 4 + elan](docs/SETUP_LEAN.md)):**
```bash
uv sync
uv run frontier demo
```

You should see: `✓ Proved: ζ(0) = -1/2`, `✓ Proved: If RH then 0 = 0`, then **Done! 2 theorem(s) verified in Lean.**

Check system status: `uv run frontier status` (or `docker compose run app frontier status`).

**Run the miniF2F subset** (verifies 3 theorems via one `lake build`):  
`uv run frontier run-mini-f2f`

**Video summary** (narration script that explains the project; optional TTS audio):  
`uv run frontier video-summary` — prints script; use `--script FILE` and `--audio FILE` (requires `pip install gtts`) to generate files.

## Deploy on Vercel (one click)

Get the web UI and API live in under a minute. No config required.

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/antoniomele/AgenticSunoExperiment)

> If your repo is under a different GitHub user or org, change the button link to your repo URL.

1. Click **Deploy with Vercel** (or [import the repo](https://vercel.com/new) and select this project).
2. Leave defaults and click **Deploy**.
3. Open the generated URL: you get the landing page, health check, and API. Demo and benchmark buttons will show *"Lean is not available"* on Vercel — that’s expected; full verification runs in [Docker](#try-it-in-30-seconds) or [locally](#try-it-in-30-seconds).

Optional: run locally with Vercel’s dev server: `pip install -r requirements.txt && pip install -e . && vercel dev` (requires [Vercel CLI](https://vercel.com/docs/cli)).

## Specs

See **[docs/SPECS.md](docs/SPECS.md)** for:

- Framework (Lean 4, Python/FastAPI, optional SageMath)
- AI models (DeepSeek-Prover-V2, Goedel-Prover, LeanDojo, API reasoning models)
- Infrastructure (GPU, Docker, proof workers, retrieval)
- Harnesses and evaluation (miniF2F, ProofNet, PutnamBench, regression, CI)

## Project status

- [x] Initial specification
- [x] Lean 4 + Mathlib + Docker setup (Phase 0)
- [x] Prover and benchmark integration (Phase 1)
- [x] Frontier conjecture formalization and proof search (Phase 2)
- [x] Scaling, ablations, security/cost (Phase 3)

**Security:** API keys only via env or secrets manager. Rate and budget caps in `config/security.yaml` and the model client.

## Project structure

| Path | Purpose |
|------|---------|
| `src/frontier_conjecture/` | Main package: CLI (`frontier`), FastAPI app, controllers, services, utils |
| `tests/` | Pytest tests (controllers, services, utils) |
| `config/` | YAML config (app, harness, ablations, security) |
| `docs/` | Specs, setup (Lean), roadmap, expert iteration |
| `lean/` | Lean 4 project (Mathlib, frontier formalizations, miniF2F subset) |
| `benchmarks/` | Manifest and regression suite (miniF2F, frontier) |
| `scripts/` | Verification harness, pass@k, Riemann/PvsNP sessions |

## Development

- **Install:** `uv sync` (or `pip install -e ".[dev]"`).
- **Lint:** `ruff check src tests`
- **Test:** `pytest tests -v` (set `PYTHONPATH=src` if needed).
- **Serve API locally:** `uv run frontier-serve` or `uv run uvicorn frontier_conjecture.main:app --reload`.

See [docs/SETUP_LEAN.md](docs/SETUP_LEAN.md) for Lean 4 + elan setup.

## License

TBD.
