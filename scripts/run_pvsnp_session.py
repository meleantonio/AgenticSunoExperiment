#!/usr/bin/env python3
"""
Run a proof-search session targeting P = NP.

Uses the frontier formalization in lean/frontier/PvsNP.lean. Loads P vs NP
problems from the frontier manifest, runs proof attempts (stub or demo client),
and writes results to artifacts. With --demo, the toy theorem pvsnp_toy
(and p_equals_np_implies_trivial) are proved so Lean verification succeeds.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from frontier_conjecture.services.proof_client import ProofClient, StubProofClient
from frontier_conjecture.services.demo import PVSNP_HEADER, PvsNPDemoProofClient
from frontier_conjecture.services.proof_worker import attempt_proof


def load_frontier_pvsnp_problems(manifest_path: Path) -> list[dict]:
    """Load frontier manifest and return only P vs NP problems."""
    with open(manifest_path, encoding="utf-8") as f:
        data = json.load(f)
    return [p for p in data["problems"] if p["id"] in ("pvsnp_toy", "p_equals_np")]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run P=NP proof-search session using the frontier pipeline.",
    )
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
        help="Use demo client that proves pvsnp_toy and p_equals_np_implies_trivial in Lean",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=90,
        help="Lean timeout per attempt (seconds)",
    )
    args = parser.parse_args()

    problems = load_frontier_pvsnp_problems(args.manifest)
    if not problems:
        print("No P vs NP problems in manifest.")
        return 1

    client: ProofClient = PvsNPDemoProofClient() if args.demo else StubProofClient()
    lean_dir = str(args.lean_dir)
    artifact_dir = Path(args.artifact_dir) if args.artifact_dir else None
    header = PVSNP_HEADER

    print("P = NP proof-search session")
    print("=" * 60)
    print(f"Problems: {[p['id'] for p in problems]}")
    print(
        f"Client: {'PvsNPDemoProofClient (proves toy consequences)' if args.demo else 'StubProofClient'}"
    )
    print(f"Lean dir: {lean_dir}")
    print()

    for i, prob in enumerate(problems, 1):
        pid = prob["id"]
        statement = prob["statement"]
        if pid == "pvsnp_toy":
            goal = "theorem pvsnp_toy : Frontier.PvsNP.P_equals_NP → 0 = (0 : ℕ) :="
        elif pid == "p_equals_np":
            goal = "P_equals_NP (open): Frontier.PvsNP.P_equals_NP"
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
            out_dir = artifact_dir / "frontier_attempts"
            out_dir.mkdir(parents=True, exist_ok=True)
            out_file = out_dir / f"pvsnp_{pid}.json"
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
