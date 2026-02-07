#!/usr/bin/env python3
"""
Run a proof-search session targeting the Riemann Hypothesis.

Loads frontier Riemann problems, runs proof attempts (stub or model-backed client),
and writes results to artifacts. Use this to test-drive the platform on RH.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from frontier_conjecture.services.proof_client import ProofClient, StubProofClient
from frontier_conjecture.services.demo import RH_HEADER, RiemannDemoProofClient
from frontier_conjecture.services.proof_worker import attempt_proof


def load_frontier_riemann_problems(manifest_path: Path) -> list[dict]:
    """Load frontier manifest and return only Riemann-related problems."""
    with open(manifest_path, encoding="utf-8") as f:
        data = json.load(f)
    return [p for p in data["problems"] if "riemann" in p["id"].lower()]


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Riemann-focused proof search session.")
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "benchmarks" / "frontier" / "manifest.json",
        help="Frontier manifest path",
    )
    parser.add_argument(
        "--lean-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "lean",
        help="Lean 4 project root",
    )
    parser.add_argument(
        "--artifact-dir",
        type=Path,
        default=None,
        help="Write attempt results here",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Use demo client that proves riemann_toy (and rh_implies_trivial) in Lean",
    )
    parser.add_argument("--timeout", type=int, default=90, help="Lean timeout per attempt (seconds)")
    args = parser.parse_args()

    problems = load_frontier_riemann_problems(args.manifest)
    if not problems:
        print("No Riemann problems in manifest.")
        return 1

    client: ProofClient = RiemannDemoProofClient() if args.demo else StubProofClient()
    lean_dir = str(args.lean_dir)
    artifact_dir = str(args.artifact_dir) if args.artifact_dir else None
    header = RH_HEADER  # from frontier_conjecture.services.demo

    print("Riemann Hypothesis proof-search session")
    print("=" * 60)
    print(f"Problems: {[p['id'] for p in problems]}")
    print(f"Client: {'RiemannDemoProofClient (proves toy + trivial consequence)' if args.demo else 'StubProofClient (sorry)'}")
    print(f"Lean dir: {lean_dir}")
    print()

    for i, prob in enumerate(problems, 1):
        pid = prob["id"]
        statement = prob["statement"]
        # Build a goal string: theorem name and type (for model to complete)
        if pid == "riemann_toy":
            goal = "theorem riemann_toy : riemannZeta 0 = -1/2 :="
        elif pid == "riemann_hypothesis":
            goal = "Riemann Hypothesis (open): RiemannHypothesis"
        else:
            goal = statement

        print(f"[{i}/{len(problems)}] {pid}")
        print(f"  Goal: {goal[:80]}...")
        result = attempt_proof(
            goal=goal,
            proof_client=client,
            lean_workdir=lean_dir,
            context=None,
            timeout_seconds=args.timeout,
            header=header,
        )
        success = result["lean_result"]["success"]
        print(f"  Lean success: {success}")
        if not success and result["lean_result"].get("stderr"):
            print(f"  Stderr: {result['lean_result']['stderr'][:300]}")
        print()

        if artifact_dir:
            out_dir = Path(artifact_dir) / "frontier_attempts"
            out_dir.mkdir(parents=True, exist_ok=True)
            out_file = out_dir / f"riemann_{pid}.json"
            with open(out_file, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "problem_id": pid,
                        "statement": statement,
                        "success": success,
                        "tactic_script_preview": result["tactic_script"][:500],
                        "lean_result": {
                            "success": result["lean_result"]["success"],
                            "return_code": result["lean_result"].get("return_code"),
                            "duration_seconds": result["lean_result"].get("duration_seconds"),
                        },
                    },
                    f,
                    indent=2,
                )
            print(f"  Wrote {out_file}")

    print("Session done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
