"""Pass@k and benchmark metrics: load problems, run proof attempts, aggregate results."""

import json
import os
import random
from pathlib import Path
from typing import Any

import structlog

from frontier_conjecture.services.proof_client import StubProofClient
from frontier_conjecture.services.proof_worker import attempt_proof
from frontier_conjecture.services.retrieval import retrieve_premises
from frontier_conjecture.utils.harness import load_manifest

logger = structlog.get_logger(__name__)


def run_pass_at_k(
    manifest_path: str | Path,
    lean_workdir: str | Path,
    *,
    k: int = 1,
    seed: int = 42,
    timeout_seconds: int = 60,
    retrieval_top_k: int = 0,
    proof_client: Any = None,
    artifact_dir: str | Path | None = None,
) -> dict[str, Any]:
    """
    Load benchmark from manifest, run k proof attempts per problem, compute Pass@k and related metrics.

    Returns dict with: pass_at_k (float), results (list per problem), duration_seconds, benchmark name.
    """
    random.seed(seed)
    manifest = load_manifest(manifest_path)
    problems = manifest.get("problems", [])
    if not problems:
        return {
            "benchmark": manifest.get("benchmark", "unknown"),
            "pass_at_k": 0.0,
            "pass_at_1": 0.0,
            "results": [],
            "duration_seconds": 0.0,
            "n_problems": 0,
        }
    client = proof_client or StubProofClient()
    results = []
    passed = 0
    import time
    start = time.perf_counter()
    for prob in problems:
        goal = prob.get("statement", "") or prob.get("formal_statement", "")
        if not goal:
            results.append({"id": prob.get("id", ""), "passed": False, "attempts": []})
            continue
        context = None
        if retrieval_top_k > 0:
            context = retrieve_premises(goal, top_k=retrieval_top_k)
        attempt_results = []
        for _ in range(k):
            out = attempt_proof(
                goal=goal,
                proof_client=client,
                lean_workdir=str(lean_workdir),
                context=context,
                timeout_seconds=timeout_seconds,
            )
            attempt_results.append(
                {
                    "success": out["success"],
                    "tactic_script": out["tactic_script"][:200],
                    "duration_seconds": out["lean_result"].get("duration_seconds", 0),
                }
            )
            if out["success"]:
                passed += 1
                break
        results.append(
            {
                "id": prob.get("id", ""),
                "passed": any(a["success"] for a in attempt_results),
                "attempts": attempt_results,
            }
        )
    duration = time.perf_counter() - start
    n = len(results)
    pass_at_1 = sum(1 for r in results if r["passed"]) / n if n else 0.0
    # Pass@k: for each problem, at least one of k attempts passed
    pass_at_k = pass_at_1  # when k=1 they coincide
    out = {
        "benchmark": manifest.get("benchmark", "unknown"),
        "pass_at_k": pass_at_k,
        "pass_at_1": pass_at_1,
        "results": results,
        "duration_seconds": round(duration, 2),
        "n_problems": n,
        "seed": seed,
        "by_problem": {r["id"]: r["passed"] for r in results},
    }
    if artifact_dir:
        artifact_path = Path(artifact_dir) / "pass_at_k_results.json"
        artifact_path.parent.mkdir(parents=True, exist_ok=True)
        with open(artifact_path, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2)
        logger.info("wrote artifacts", path=str(artifact_path))
    return out
