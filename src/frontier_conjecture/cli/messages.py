"""User-facing messages for CLI and UI (plain language, minimal jargon)."""

DEMO_START = "Running Riemann demo..."
DEMO_PROBLEM = "  {name}..."
DEMO_OK = "  ✓ Proved: {name}"
DEMO_FAIL = "  ✗ Could not verify: {name}"
DEMO_DONE = "Done! {n} theorem(s) verified in Lean."
DEMO_DONE_NONE = "Done. No theorems were verified this run."
DEMO_LEAN_MISSING = "Lean is not available. Install it to verify proofs:\n  {hint}"
DEMO_LEAN_HINT_DOCKER = "docker compose run app frontier demo"
DEMO_LEAN_HINT_LOCAL = "See docs/SETUP_LEAN.md or run: docker compose run app frontier demo"

STATUS_HEADER = "Frontier Conjecture — status"
STATUS_LEAN_OK = "Lean: ok (proofs can be verified)"
STATUS_LEAN_MISSING = "Lean: not available (run in Docker or install elan — see docs/SETUP_LEAN.md)"
STATUS_APP_OK = "App: ok"

WHAT_IS_THIS = (
    "This app uses AI and a proof checker (Lean) to try to prove mathematical statements. "
    "The Riemann Hypothesis is one of the hardest open problems in math; we start with small "
    "examples that we can already prove."
)
RIEMANN_ONE_LINER = "The Riemann Hypothesis says all special zeros of the zeta function lie on one line. It's still unproven!"

# What's the Riemann Hypothesis? (for in-app explainer / about)
WHAT_IS_RIEMANN_HYPOTHESIS = (
    "The Riemann Hypothesis is one of the most famous open problems in mathematics. "
    "It states that all non-trivial zeros of the Riemann zeta function ζ(s) have real part 1/2. "
    "It was proposed by Bernhard Riemann in 1859 and remains unproven; a proof is worth a million dollars (Clay Millennium Prize). "
    "In this app we start with small facts (like ζ(0) = -1/2) that we can already prove in Lean, and run proof search against the full conjecture."
)

EXPLAIN_RIEMANN_TOY = "ζ(0) = -1/2: The Riemann zeta function at zero equals -1/2. This is a known fact we verified in Lean."
EXPLAIN_RH_IMPLIES_TRIVIAL = "If the Riemann Hypothesis is true, then 0 = 0. A tiny check that the system can chain proofs."

RUN_DEMO_BUTTON = "Run Riemann demo"
SYSTEM_READY = "System: Ready"
SYSTEM_LEAN_MISSING = "System: Lean not available (use Docker for full experience)"
WE_VERIFIED = "We verified {n} theorem(s)!"
SOMETHING_WENT_WRONG = "Something went wrong"
SHOW_DETAILS = "Show details"
TRY_DOCKER = "Try running in Docker: docker compose run app frontier demo"
CHECK_LOGS = "Check the logs for details."
ERROR_NEXT_STEPS_LEAN = "Run in Docker for full verification: docker compose run app frontier demo. Or install Lean (see docs/SETUP_LEAN.md)."
DEMO_PROGRESS = "Running… Problem {current}/{total}"

# Phase E: miniF2F, last run, export
MINIF2F_START = "Running miniF2F subset (lake build)..."
MINIF2F_OK = "Verified {n}/{total} theorems in the miniF2F subset (build passed in {sec}s)."
MINIF2F_FAIL = "Build failed: {reason}"
LAST_RUN_LABEL = "Last run: {summary} at {time}"
COPY_SUMMARY = "Copy summary"
DOWNLOAD_JSON = "Download results (JSON)"

# Voice input
VOICE_SECTION_TITLE = "Explain by voice"
VOICE_PROMPT = "Describe what you need (e.g. a theorem, a proof goal, or some math in natural language). You can type or use the microphone."
VOICE_MIC_BUTTON = "Start voice input"
VOICE_MIC_STOP = "Stop"
VOICE_LISTENING = "Listening…"
VOICE_UNSUPPORTED = "Voice input is not supported in this browser. Try Chrome or Edge."
VOICE_ERROR = "Voice input failed. Check microphone permission."
VOICE_PLACEHOLDER = "Your text will appear here. Click the microphone to speak, or type."

# Video summary
VIDEO_SUMMARY_DESCRIPTION = "Generate a video summary that explains this project (script, optional audio)."
VIDEO_SUMMARY_SCRIPT_OUTPUT = "Script written to: {path}"
VIDEO_SUMMARY_AUDIO_OK = "Audio written to: {path}"
VIDEO_SUMMARY_AUDIO_SKIP = "Audio skipped (install gTTS: pip install gtts)"
VIDEO_SUMMARY_SCRIPT_ONLY = "Narration script (use --script FILE to save, --audio FILE for TTS):"

# Video summary (landing)
VIDEO_SUMMARY_SECTION_TITLE = "Video summary"
VIDEO_SUMMARY_SECTION_DESC = "Get a narration script that explains this project. Use it for a voice-over or generate audio with the CLI."
VIDEO_SUMMARY_DOWNLOAD_SCRIPT = "Download script"
VIDEO_SUMMARY_CLI_HINT = "For audio: run frontier video-summary --script script.txt --audio narration.mp3 (requires: pip install gtts)"
