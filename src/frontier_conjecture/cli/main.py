"""Entry point for `frontier` CLI (frontier demo | frontier status | frontier run-mini-f2f)."""

import sys
from pathlib import Path

from frontier_conjecture.cli import messages as msg
from frontier_conjecture.services.demo import run_demo
from frontier_conjecture.services.video_summary import (
    build_narration_script,
    generate_audio,
    write_script_to_file,
)
from frontier_conjecture.utils.diagnostics import check_lean_available
from frontier_conjecture.utils.harness import load_manifest, run_verification_harness


def _default_lean_dir() -> Path:
    """Default Lean project root (repo/lean)."""
    # When installed, we're in site-packages; look for lean relative to cwd or this file.
    for base in [Path.cwd(), Path(__file__).resolve().parent.parent.parent.parent]:
        lean = base / "lean"
        if (lean / "lakefile.toml").exists():
            return lean
    return Path.cwd() / "lean"


def cmd_demo(lean_dir: Path, timeout: int) -> int:
    """Run Riemann demo and print friendly output."""
    print(msg.DEMO_START)
    diag = check_lean_available(lean_dir)
    if not diag["lean_available"]:
        print(msg.DEMO_LEAN_MISSING.format(hint=msg.DEMO_LEAN_HINT_LOCAL))
        print("  Or with Docker: " + msg.DEMO_LEAN_HINT_DOCKER)
        return 1
    results = run_demo(lean_workdir=lean_dir, timeout_seconds=timeout)
    for r in results:
        if r["verified"]:
            print(msg.DEMO_OK.format(name=r["name"]))
        else:
            print(msg.DEMO_FAIL.format(name=r["name"]))
    n = sum(1 for r in results if r["verified"])
    if n:
        print(msg.DEMO_DONE.format(n=n))
    else:
        print(msg.DEMO_DONE_NONE)
    return 0


def cmd_status(lean_dir: Path) -> int:
    """Print Lean and app status."""
    print(msg.STATUS_HEADER)
    print("-" * 40)
    diag = check_lean_available(lean_dir)
    if diag["lean_available"]:
        print(msg.STATUS_LEAN_OK)
    else:
        print(msg.STATUS_LEAN_MISSING)
    print(msg.STATUS_APP_OK)
    return 0


def cmd_video_summary(
    script_path: Path | None,
    audio_path: Path | None,
    print_script: bool,
) -> int:
    """Generate video summary script and optionally TTS audio."""
    script = build_narration_script()
    if script_path:
        write_script_to_file(script_path, script)
        print(msg.VIDEO_SUMMARY_SCRIPT_OUTPUT.format(path=script_path))
    if audio_path:
        out = generate_audio(script, audio_path)
        if out:
            print(msg.VIDEO_SUMMARY_AUDIO_OK.format(path=out))
        else:
            print(msg.VIDEO_SUMMARY_AUDIO_SKIP)
    if print_script or (not script_path and not audio_path):
        if script_path or audio_path:
            print(msg.VIDEO_SUMMARY_SCRIPT_ONLY)
        print(script)
    return 0


def cmd_run_mini_f2f(lean_dir: Path, timeout: int) -> int:
    """Run miniF2F subset verification (lake build) and print friendly summary."""
    print(msg.MINIF2F_START)
    diag = check_lean_available(lean_dir)
    if not diag["lean_available"]:
        print(msg.DEMO_LEAN_MISSING.format(hint=msg.DEMO_LEAN_HINT_LOCAL))
        return 1
    manifest_path = lean_dir.parent / "benchmarks" / "miniF2F" / "manifest.json"
    total = 0
    if manifest_path.exists():
        data = load_manifest(manifest_path)
        total = len(data.get("problems", []))
    total = total or 3
    out = run_verification_harness(lean_workdir=lean_dir, timeout_seconds=timeout)
    if out["passed"]:
        print(msg.MINIF2F_OK.format(n=total, total=total, sec=out["duration_seconds"]))
        return 0
    reason = (out.get("verification", {}).get("stderr") or "unknown")[:300]
    print(msg.MINIF2F_FAIL.format(reason=reason))
    return 1


def main() -> int:
    """Dispatch to demo or status subcommand."""
    import argparse
    parser = argparse.ArgumentParser(
        prog="frontier",
        description="Frontier Conjecture — try proof search and check status.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    # demo
    p_demo = sub.add_parser("demo", help="Run the Riemann demo (verify 2 toy theorems)")
    p_demo.add_argument(
        "--lean-dir",
        type=Path,
        default=None,
        help="Lean 4 project root (default: auto-detect)",
    )
    p_demo.add_argument("--timeout", type=int, default=90, help="Timeout per proof (seconds)")
    # status
    p_status = sub.add_parser("status", help="Check if Lean and the app are ready")
    p_status.add_argument(
        "--lean-dir",
        type=Path,
        default=None,
        help="Lean 4 project root (default: auto-detect)",
    )
    # run-mini-f2f
    p_m2f = sub.add_parser("run-mini-f2f", help="Run miniF2F subset (lake build)")
    p_m2f.add_argument("--lean-dir", type=Path, default=None, help="Lean 4 project root")
    p_m2f.add_argument("--timeout", type=int, default=300, help="Timeout in seconds")
    # video-summary
    p_video = sub.add_parser("video-summary", help=msg.VIDEO_SUMMARY_DESCRIPTION)
    p_video.add_argument("--script", type=Path, default=None, help="Write narration script to FILE")
    p_video.add_argument("--audio", type=Path, default=None, help="Generate TTS audio (requires gtts) to FILE")
    p_video.add_argument("--no-print", action="store_true", help="Do not print script to stdout")
    args = parser.parse_args()
    lean_dir = getattr(args, "lean_dir", None) or _default_lean_dir()
    if args.command == "demo":
        timeout = getattr(args, "timeout", 90)
        return cmd_demo(lean_dir, timeout)
    if args.command == "status":
        return cmd_status(lean_dir)
    if args.command == "run-mini-f2f":
        return cmd_run_mini_f2f(lean_dir, getattr(args, "timeout", 300))
    if args.command == "video-summary":
        return cmd_video_summary(
            script_path=getattr(args, "script", None),
            audio_path=getattr(args, "audio", None),
            print_script=not getattr(args, "no_print", False),
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
