#!/usr/bin/env python3
"""
Export (goal, proof_script, success) triples from artifact manifests to JSONL for fine-tuning.

Reads frontier_attempts/*.json and artifacts/pass_at_k/pass_at_k_results.json (or similar),
outputs one JSON object per line: {"goal": str, "proof_script": str, "success": bool}.
Suitable for LeanDojo-style fine-tuning or expert iteration data.
"""

import argparse
import json
import sys
from pathlib import Path


def _collect_from_frontier_attempts(dir_path: Path) -> list[dict]:
    """Collect goal, proof_script, success from frontier_attempts JSON files."""
    records = []
    if not dir_path.is_dir():
        return records
    for f in dir_path.glob("*.json"):
        try:
            with open(f, encoding="utf-8") as fp:
                data = json.load(fp)
        except (json.JSONDecodeError, OSError):
            continue
        goal = data.get("statement") or data.get("goal_preview") or data.get("goal", "")
        script = data.get("tactic_script") or data.get("tactic_script_preview") or ""
        success = data.get("success", False)
        if goal or script:
            records.append({"goal": goal, "proof_script": script, "success": success})
    return records


def _collect_from_pass_at_k(artifact_dir: Path) -> list[dict]:
    """Collect from pass_at_k_results.json (by_problem and results with attempts)."""
    records = []
    results_file = artifact_dir / "pass_at_k_results.json"
    if not results_file.exists():
        return records
    try:
        with open(results_file, encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return records
    problems = data.get("results", [])
    for prob in problems:
        goal = prob.get("statement") or prob.get("goal") or prob.get("id", "")
        for attempt in prob.get("attempts", []):
            script = attempt.get("tactic_script", "")
            success = attempt.get("success", False)
            records.append({"goal": goal, "proof_script": script, "success": success})
    return records


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export proof artifacts to JSONL for fine-tuning (LeanDojo-style)."
    )
    repo_root = Path(__file__).resolve().parent.parent
    parser.add_argument(
        "--frontier-attempts-dir",
        type=Path,
        default=repo_root / "frontier_attempts",
        help="Directory containing frontier_attempts JSON files",
    )
    parser.add_argument(
        "--pass-at-k-dir",
        type=Path,
        default=repo_root / "artifacts" / "pass_at_k",
        help="Directory containing pass_at_k_results.json",
    )
    parser.add_argument(
        "-o", "--output",
        type=Path,
        default=None,
        help="Output JSONL file (default: stdout)",
    )
    args = parser.parse_args()

    records = []
    records.extend(_collect_from_frontier_attempts(args.frontier_attempts_dir))
    records.extend(_collect_from_pass_at_k(args.pass_at_k_dir))

    out = args.output
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        f = open(out, "w", encoding="utf-8")
    else:
        f = sys.stdout

    for r in records:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

    if out:
        f.close()
    if args.output:
        print(f"Wrote {len(records)} records to {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
