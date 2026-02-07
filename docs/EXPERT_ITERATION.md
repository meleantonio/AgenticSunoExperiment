# Optional: Expert iteration / RL (Phase 3)

The spec mentions **AlphaProof-style** reinforcement or expert iteration: using verified proofs (and failed attempts) as data for fine-tuning or reward-based training.

## Current state

- **Verified proofs** and **failed attempts** can be stored in artifact storage (`artifacts/frontier_attempts/`, `artifacts/pass_at_k/`) with manifest JSON.
- The proof worker and Pass@k harness record tactic scripts and success/failure.

## Possible extensions

1. **Data export**: Script to export (goal, proof_script, success) triples from artifact manifests into a format suitable for fine-tuning (e.g. JSONL for LeanDojo or similar).
2. **Reward model**: Use Lean verification outcome (pass/fail) as reward; train a policy or value model (research component; out of scope for v1).
3. **Curriculum**: Prioritize frontier problems or subgoals by difficulty or progress (e.g. problems that got close to a proof).

This is a **research component** and is not implemented in the initial phases. Document any experiments and config in this file or in SPECS.
