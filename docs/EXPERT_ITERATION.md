# Optional: Expert iteration / RL (Phase 3)

The spec mentions **AlphaProof-style** reinforcement or expert iteration: using verified proofs (and failed attempts) as data for fine-tuning or reward-based training.

## Current state

- **Verified proofs** and **failed attempts** can be stored in artifact storage (`frontier_attempts/`, `artifacts/frontier_attempts/`, `artifacts/pass_at_k/`) with manifest JSON.
- The proof worker and Pass@k harness record tactic scripts and success/failure.

## Data export (implemented)

Script **`scripts/export_proof_artifacts.py`** exports (goal, proof_script, success) triples from artifact manifests into JSONL for fine-tuning (LeanDojo-style).

Usage:
```bash
uv run python scripts/export_proof_artifacts.py --frontier-attempts-dir frontier_attempts --pass-at-k-dir artifacts/pass_at_k -o proof_data.jsonl
```

Output: one JSON object per line, e.g. `{"goal": "...", "proof_script": "...", "success": true}`. Use for training or reward data; no RL/reward model in this tier.

## Possible extensions

1. **Reward model and RL:** Use Lean verification outcome (pass/fail) as reward; train a policy or value model (AlphaProof-style). Requires Tier 2 data export (JSONL) and Tier 3 scale (job queue, artifact storage). Document reward design and training setup here or in SPECS when implemented.
2. **Curriculum:** Prioritize frontier problems or subgoals by difficulty or progress (e.g. problems that got close to a proof). Stub: `frontier_conjecture.services.frontier_search.curriculum_ordering`.
3. **Community and benchmarks:** Share formalizations and benchmark results; optional public leaderboard or paper-ready runs (ProofNet, PutnamBench, frontier). Keep regression suite and CI green on every library/model change.
4. **More frontier formalizations:** Add conjectures and dependencies in Lean; keep Mathlib upgrades and regression suite in CI (see SPECS §4.3).

This is a **research component** beyond data export. Document any experiments and config in this file or in SPECS.
