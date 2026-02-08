# Frontier Mathematical Conjecture Solver — Specification

**Goal:** An application that targets the hardest open mathematical conjectures (e.g. P=NP, Riemann Hypothesis, Goldbach, Collatz) using AI-assisted formal mathematics and proof assistants.

**Reality check:** These problems are unsolved by humanity for decades/centuries. The app should be designed as a **research platform** that maximizes the chance of progress (formalization, lemma discovery, proof search, verification) rather than promising to “solve” them. All claims must be **formally verified**.

---

## 1. Framework & proof ecosystem

### 1.1 Primary proof assistant: **Lean 4**

- **Why Lean 4:** Best ecosystem for ML + formal math: Mathlib (huge formal library), LeanDojo/ReProver, Lean Copilot, AlphaProof, DeepSeek-Prover-V2 all target Lean 4. Strong tactic language and native automation.
- **Role:** Source of truth. Every “solution” or lemma must type-check in Lean 4; no trust in raw LLM output.
- **Integration:** Interact via Lean 4 server (LSP) or LeanDojo-style API for state, tactics, and proof scripts.

### 1.2 Optional secondary: **Isabelle** or **Coq**

- For cross-verification or domains where libraries are richer (e.g. analysis in Isabelle).
- Not in v1; consider if we formalize the same statement in multiple systems later.

### 1.3 Application framework: **Python + FastAPI**

- **Orchestration:** Python for agent loops, tool calls, and harness orchestration.
- **API:** FastAPI for internal services (proof search jobs, benchmark runs, model routing).
- **Why:** Fits your stack (FastAPI, pytest, Ruff), easy to call Lean (subprocess/LeanDojo), and to integrate Hugging Face / OpenAI / local inference.

### 1.4 Symbolic / numerical math

- **SageMath** or **SymPy** for heavy symbolic/numerical computation (e.g. number-theoretic experiments, counterexample search).
- **Output:** Conjectures or proof ideas that are then formalized and verified in Lean.

---

## 2. AI models

### 2.1 Formal theorem proving (Lean 4)

| Model / system        | Role                          | Access / infra        |
|-----------------------|-------------------------------|------------------------|
| **DeepSeek-Prover-V2**| Primary prover (88.9% MiniF2F)| Open weights (HF); GPU |
| **Goedel-Prover**     | Alternative; statement formalization + proofs | Open; GPU        |
| **ReProver (LeanDojo)**| Retrieval-augmented proving  | Open; 1 GPU-week train|
| **Lean Copilot**      | Tactic suggestion, premise selection | Integrate with Lean workflow |

- **Strategy:** Use DeepSeek-Prover-V2 (or Goedel-Prover) for proof search and tactic generation; use retrieval (ReProver/LeanDojo) to feed relevant lemmas from Mathlib/our own library.

### 2.2 General reasoning / decomposition

- **o1 / o3 (OpenAI), Claude Opus, Gemini:** For informal reasoning, subgoal decomposition, and “proof sketches” that are then formalized.
- **Role:** Break conjectures into subgoals; suggest high-level proof strategies; generate natural-language steps that a formal-model or human translates to Lean.

### 2.3 Conjecture and lemma discovery

- **Lemmanaid-style:** Neuro-symbolic lemma conjecturing (analogies across theories).
- **Custom:** Fine-tune or prompt with Mathlib + our formalized frontier statements to suggest candidate lemmas; verify each in Lean.

### 2.4 Model routing (recommended)

- **Formal proofs:** DeepSeek-Prover-V2 or Goedel-Prover (local or dedicated GPU).
- **Decomposition / strategy:** API models (OpenAI, Anthropic, Google) with strict budgets.
- **Retrieval:** LeanDojo/ReProver for premise selection from Mathlib and project-specific libs.

---

## 3. Infrastructure

### 3.1 Compute

- **GPU:** At least one strong GPU (e.g. A100 40GB or equivalent) for DeepSeek-Prover-V2 7B locally; 671B or large APIs if using hosted.
  - **Minimal for local prover:** 1x GPU with ≥24GB VRAM (e.g. RTX 3090/4090, A10) for 7B-scale models; A100 40GB+ recommended for stability and batch.
  - **Parallelism:** Proof attempts can be parallelized across problems or Pass@k samples via the job queue (`POST /api/jobs`, poll `GET /api/jobs/{id}`); run multiple workers or batch requests for throughput.
- **CPU/RAM:** Adequate for Lean 4 compilation and parallel proof attempts (Mathlib builds are heavy).
- **Orchestration:** Docker for Lean 4 + Mathlib + Python app; optional Kubernetes or Slurm for large-scale proof search.

### 3.2 Services

- **Proof worker:** Runs Lean 4, receives goals, returns tactic scripts and success/failure (sync or async queue).
- **Model server:** Local vLLM or TGI for DeepSeek-Prover-V2 / Goedel; or HTTP client to hosted APIs.
- **Retrieval:** LeanDojo index over Mathlib + project repo; query by goal embedding or statement.

### 3.3 Data & versioning

- **Mathlib:** Pinned version; periodic upgrades with regression tests.
- **Project library:** Our formalizations of frontier conjectures and supporting lemmas (Lean 4 project).
- **Artifacts:** Store proof scripts, failed attempts, and benchmarks in versioned storage. Use `ARTIFACT_DIR` (default: `artifacts/`); key by `run_id` and optional `config_version` (see `frontier_conjecture.services.artifact_storage`). Optional: S3 or DVC for remote, reproducible runs.

### 3.4 Security & cost

- **API keys:** Env vars / secrets manager; no keys in code.
- **Rate and budget:** Caps on OpenAI/Anthropic/Google to avoid runaway cost when running many decomposition or strategy calls.

---

## 4. Harnesses & evaluation

### 4.1 Formal verification (mandatory)

- **Every** proposed proof or lemma must be checked by Lean 4 (and optionally another prover later).
- **No “solved” without a passing Lean build.** Integrate into CI: on each commit, run `lake build` and proof scripts.

### 4.2 Benchmarks (for capability measurement)

| Harness      | Content                    | Use case                    |
|-------------|----------------------------|-----------------------------|
| **miniF2F** | 488 Olympiad-level (Lean, etc.) | Baseline prover strength   |
| **ProofNet**| Formalized theorems        | Evaluation and ablations    |
| **PutnamBench** | 658 problems            | Harder benchmark            |
| **ProverBench (DeepSeek)** | 325 formalized       | Align with DeepSeek-Prover  |
| **Custom**  | Our formalized conjectures | Primary target (P=NP, RH, etc.) |

- **Metrics:** Pass@k, time-to-proof, proof length; by benchmark and by “frontier” problem.

### 4.3 Regression & stability

- **Regression suite:** All previously solved miniF2F / ProofNet / in-house problems must still pass after library or model changes. See `benchmarks/regression_suite.json` and harness `BENCHMARK_NAMES`.
- **CI:** On every PR: build Lean project, run proof harness on a fixed subset, run Python tests (pytest).
- **More frontier formalizations:** Add new conjectures and supporting lemmas in `lean/frontier/`; keep Mathlib upgrades and regression suite in CI.

### 4.4 Reproducibility

- **Seeds:** Fixed RNG seeds for sampling and search.
- **Config:** Hydra or YAML for model choice, search depth, timeout, retrieval top-k.
- **Containers:** Docker images with Lean + Mathlib + Python deps for identical runs.

---

## 5. High-level architecture (v0)

```
┌─────────────────────────────────────────────────────────────────┐
│                     Frontier Conjecture App                       │
├─────────────────────────────────────────────────────────────────┤
│  Conjecture DB (formal statements)  │  Benchmarks (miniF2F, etc.) │
├─────────────────────────────────────────────────────────────────┤
│  Orchestrator (Python/FastAPI)                                   │
│  - Job queue (proof search, benchmark runs)                      │
│  - Model router (formal vs reasoning APIs)                       │
├──────────────┬──────────────┬──────────────┬────────────────────┤
│  Proof       │  Retrieval   │  Reasoning   │  Verification       │
│  (DeepSeek-  │  (LeanDojo/  │  (o1/Claude/ │  (Lean 4 server /   │
│   Prover-V2, │   ReProver)  │   Gemini)    │   lake build)       │
│   Goedel)    │              │              │                     │
└──────────────┴──────────────┴──────────────┴────────────────────┘
```

---

## 6. Phased plan (suggested)

1. **Phase 0 — Setup:** Lean 4 + Mathlib in Docker; Python project with FastAPI; one benchmark (e.g. miniF2F subset) running and verified by Lean.
2. **Phase 1 — Prover integration:** Integrate DeepSeek-Prover-V2 (or Goedel) + LeanDojo retrieval; measure Pass@k on miniF2F/ProofNet.
3. **Phase 2 — Frontier formalization:** Formally state one or two “frontier” conjectures (or simplified versions) in Lean; run proof search and lemma discovery against them.
4. **Phase 3 — Scaling & research:** Add more conjectures, ablation over models/retrieval, and optional reinforcement or expert iteration (AlphaProof-style).

---

## 7. References (short)

- AlphaProof / AlphaGeometry (DeepMind): formal math and IMO-level performance.
- LeanDojo, ReProver, Lean Copilot: Lean 4 + LLM tooling and retrieval.
- DeepSeek-Prover-V2: open-source SOTA on MiniF2F and PutnamBench.
- Goedel-Prover: open formal proof generation and statement formalization.
- miniF2F, ProofNet, PutnamBench, ProverBench: benchmarks.
- Lemmanaid: neuro-symbolic lemma conjecturing.

---

*This spec is a living document. Prefer formal verification and reproducibility over speed of “results”.*
