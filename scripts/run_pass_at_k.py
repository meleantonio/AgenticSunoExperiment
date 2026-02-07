#!/usr/bin/env python3
"""Run Pass@k harness on a benchmark manifest. Writes results to artifact dir."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from frontier_conjecture.utils.pass_at_k import run_pass_at_k


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Pass@k benchmark harness.")
    repo_root = Path(__file__).resolve().parent.parent
    parser.add_argument("--manifest", type=Path, default=repo_root / "benchmarks/miniF2F/manifest.json")
    parser.add_argument("--lean-dir", type=Path, default=repo_root / "lean")
    parser.add_argument("--k", type=int, default=1)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--artifact-dir", type=Path, default=repo_root / "artifacts/pass_at_k")
    parser.add_argument("--retrieval-top-k", type=int, default=0)
    args = parser.parse_args()

    if not args.manifest.resolve().exists():
        print(f"Manifest not found: {args.manifest}", file=sys.stderr)
        return 1
    if not args.lean_dir.resolve().is_dir():
        print(f"Lean dir not found: {args.lean_dir}", file=sys.stderr)
        return 1

    out = run_pass_at_k(
        manifest_path=args.manifest,
        lean_workdir=args.lean_dir,
        k=args.k,
        seed=args.seed,
        timeout_seconds=args.timeout,
        retrieval_top_k=args.retrieval_top_k,
        artifact_dir=args.artifact_dir,
    )
    print(f"Benchmark: {out['benchmark']}, Pass@1: {out['pass_at_1']:.2%}, n={out['n_problems']}, time={out['duration_seconds']}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
