#!/usr/bin/env python3
"""Run the verification harness: lake build on the lean project. Exit 0 iff build passes."""

import argparse
import sys
from pathlib import Path

# Add project src to path when run as script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from frontier_conjecture.utils.harness import run_verification_harness


def main() -> int:
    parser = argparse.ArgumentParser(description="Run verification harness (lake build).")
    parser.add_argument(
        "--lean-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "lean",
        help="Path to Lean 4 project root",
    )
    parser.add_argument("--timeout", type=int, default=300, help="Timeout in seconds")
    args = parser.parse_args()

    out = run_verification_harness(lean_workdir=args.lean_dir, timeout_seconds=args.timeout)
    if out["passed"]:
        print(f"Verification passed in {out['duration_seconds']}s")
        return 0
    print("Verification failed:", out["verification"].get("stderr", "")[:500])
    return 1


if __name__ == "__main__":
    sys.exit(main())
