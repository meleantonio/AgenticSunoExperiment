# Roadmap: Make the Frontier Conjecture Tool Awesome & Super Easy to Use

**Goal:** Make the tool so simple and guided that even a non-technical user (or a 5-year-old with supervision) could run a proof search, see results, and understand what happened—**without** knowing Lean, Python, Docker, or APIs.

---

## 1. Vision: “One click, one outcome”

- **Today:** You need to install elan/Lean, set PATH, run `uv run python scripts/run_riemann_session.py --demo --artifact-dir .` and interpret terminal output.
- **Target:** You open an app (web or desktop), pick “Try the Riemann demo,” click **Go**, and get a clear message: “We proved 2 toy theorems! Here’s what that means.”

Every step should have:
- **One obvious action** (e.g. “Run demo,” “See my results”).
- **Plain-language feedback** (no raw Lean stderr unless the user asks).
- **Sensible defaults** so no configuration is required for the first run.

---

## 2. Principles

| Principle | Meaning |
|-----------|--------|
| **Zero config for first run** | Defaults work out of the box; no .env or API keys for the demo. |
| **Progressive disclosure** | Simple mode first; “advanced” options (timeouts, model choice, Lean dir) only when requested. |
| **Human words first** | UI and messages use “Try a proof” / “It worked!” instead of “Proof attempt” / “lean_result.success”. |
| **One primary path** | One main flow: “I want to try proving something” → choose problem → run → see result. |
| **Fail friendly** | If something breaks, show “What went wrong” and “What you can do next” (e.g. “Install Docker” or “Open an issue”). |
| **Delight** | Small rewards: “You just verified a real theorem in Lean!” with a short, readable explanation. |

---

## 3. Roadmap Phases

### Phase A — “One-command happy path” (foundation)

**Objective:** A single command or one script that works everywhere (native or Docker) and prints a clear, friendly summary.

- [ ] **A.1 Single entry script**
  - Add `scripts/try_demo.py` (or `make demo` / `uv run frontier demo`) that:
    - Detects environment (Docker vs local, elan present or not).
    - If Docker available: `docker compose run app uv run python -m frontier_conjecture.cli demo`.
    - If local: runs demo with `LEAN_WORKDIR` defaulting to project `lean/`.
  - Output: plain-language lines only, e.g.  
    `Running Riemann toy demo...` → `✓ Proved: ζ(0) = -1/2` → `✓ Proved: If RH then 0=0` → `Done! 2 theorems verified in Lean.`

- [ ] **A.2 Friendly CLI**
  - `frontier demo` — run Riemann demo (no args).
  - `frontier status` — “Lean: ok, App: ok” or “Lean: not found (install with …)”.
  - All user-facing text in one place (e.g. `src/frontier_conjecture/cli/messages.py`) so copy can be tuned for “5-yo level” or “expert.”

- [ ] **A.3 Install / run from README**
  - README section “Try it in 30 seconds”:
    - Option 1: `docker compose run app frontier demo`
    - Option 2: `uv sync && uv run frontier demo` (with one-line elan install link).
  - No jargon in that section; “Run this, you’ll see proofs verified” is enough.

**Exit criterion:** A new user can copy one command from the README and see a clear “success” story without opening code or config.

---

### Phase B — “No terminal required” (web UI)

**Objective:** A minimal web UI so users can run the demo and see results in the browser.

- [ ] **B.1 Landing page**
  - `GET /` serves a simple page with:
    - One sentence: “Try AI-assisted proof search on the Riemann Hypothesis.”
    - Single big button: **“Run Riemann demo”** (or “Try it”).
    - Short “What is this?” expandable section in plain language.

- [ ] **B.2 Demo flow**
  - Click “Run Riemann demo” → `POST /api/demo/run` (or similar).
  - Backend runs the same logic as `frontier demo` (sync or async with polling).
  - Response: `{ "done": true, "results": [ { "name": "ζ(0) = -1/2", "verified": true }, ... ] }`.
  - Page shows: “We verified 2 theorems! 1) ζ(0) = -1/2 2) If the Riemann Hypothesis is true, then 0=0 (a trivial check).”

- [ ] **B.3 Status on the page**
  - Small indicator: “System: Ready” or “System: Lean not available (run in Docker for full experience).”
  - Link to “How it works” (2–3 sentences + link to SPECS.md for the curious).

- [ ] **B.4 Error states**
  - If demo fails: show “Something went wrong” + short reason + “You can try running in Docker: …” or “Check the logs: ….”
  - No raw stack traces unless user clicks “Show details.”

**Exit criterion:** User can open the app in a browser, click one button, and see “We verified N theorems” with human-readable names.

---

### Phase C — “I know what I just did” (explanation & discovery)

**Objective:** Users understand what “proof verified” means and can explore a bit without reading Lean.

- [ ] **C.1 Explainer snippets**
  - For each built-in problem (e.g. `riemann_toy`, `rh_implies_trivial`), store a 1–2 sentence explanation:
    - “ζ(0) = -1/2: The Riemann zeta function at 0 equals -1/2; this is a known fact we proved in Lean.”
    - “If RH then 0=0: A trivial consequence used to check that the system can chain proofs.”
  - Show these in the UI after a successful run (and in CLI with `--explain`).

- [ ] **C.2 “What’s the Riemann Hypothesis?”**
  - One short paragraph + optional link to Mathlib/Riemann doc.
  - Kept in the app (e.g. `/about` or expandable on landing) so the “5-yo” audience gets a simple story.

- [ ] **C.3 List of “things you can try”**
  - Simple menu: “Riemann toy demo” (default), “Full Riemann Hypothesis (open problem),” “Custom goal (advanced).”
  - First two are one-click; third can be a text box with “Paste a Lean goal” and a warning that this is for experts.

**Exit criterion:** After running the demo, the user can read in-app what was proved and why it’s cool, without opening external docs.

---

### Phase D — “It always works” (reliability & polish)

**Objective:** Robust defaults, clear errors, and a path for every environment.

- [ ] **D.1 Default to Docker when possible**
  - If `docker compose` is available, document and prefer “run everything in Docker” so Lean + app versions match and elan is not required on the host.
  - Optional: `frontier demo` could detect Docker and suggest `docker compose run app frontier demo` if local Lean is missing.

- [ ] **D.2 Health and diagnostics**
  - `GET /api/status` (or `/api/diagnostics`) returns:
    - `lean_available: true/false`, `mathlib_built: true/false`, optional `message` for user.
  - UI shows “Ready” / “Limited (no Lean)” with one line of explanation.

- [ ] **D.3 Timeouts and progress**
  - For long-running demos, show “Running… (this may take up to 2 minutes)” and optional progress (e.g. “Problem 1/3 done”).
  - Timeout errors: “The proof search took too long. You can try again or use a smaller demo.”

- [ ] **D.4 Accessibility and i18n (stretch)**
  - Semantic HTML and ARIA so the one-button flow is keyboard- and screen-reader friendly.
  - Optional: prepare strings for translation (e.g. one JSON or Python dict of copy) so “5-yo level” can be localized later.

**Exit criterion:** In “supported” environments (Docker or local with elan), the demo almost always runs; when it doesn’t, the user sees a clear next step.

---

### Phase E — “Beyond the demo” (optional, still simple)

**Objective:** Slightly more power without overwhelming: run a custom benchmark or see past results.

- [ ] **E.1 “Run miniF2F subset” (one click)**
  - Same pattern as demo: one button or `frontier run-mini-f2f` with progress and a summary (e.g. “Verified 12/20 theorems”).

- [ ] **E.2 History of my runs**
  - Optional: store last run (e.g. in a local file or DB) and show “Last run: 2 theorems verified at 14:32” with a “See details” link.

- [ ] **E.3 Export**
  - “Download results as JSON” or “Copy summary” so teachers or parents can keep a record without touching the repo.

**Exit criterion:** A motivated non-expert can run a small benchmark and re-run or share results without reading the codebase.

---

## 4. What we’re *not* changing (by default)

- **Lean as source of truth:** All “verified” results still require a real Lean 4 build; we only simplify how that is invoked and how results are presented.
- **Research use:** Power users and researchers keep access to scripts, APIs, and config (Harness, Pass@k, model routing) via existing interfaces and env vars.
- **Security:** No relaxation of API-key handling or budget caps; “easy” applies to UX, not to skipping verification or safety.

---

## 5. Success Metrics (informal)

- **Time to first success:** New user goes from “cloned repo” to “saw verified theorem(s)” in &lt; 2 minutes (with Docker) or &lt; 5 minutes (local + elan).
- **Jargon-free path:** The main flow can be completed without reading SPECS.md or knowing what “Lean,” “tactic,” or “proof worker” means.
- **Recoverable failures:** When something fails, the message suggests exactly one or two next steps (e.g. “Use Docker” or “Run `lake build` in `lean/`”).

---

## 6. Suggested order of work

1. **Phase A** — Single-command demo + friendly CLI and README. Unblocks “try it in 30 seconds” without a UI.
2. **Phase B** — Minimal web UI and demo endpoint. Delivers “one button in the browser.”
3. **Phase C** — Explainers and “what you can try.” Makes the outcome meaningful.
4. **Phase D** — Docker-first, diagnostics, timeouts, errors. Makes it reliable.
5. **Phase E** — Optional benchmark run and history. Keeps advanced use still simple.

This order gets you to “awesome and super easy” for the main use case (run demo, see result, understand a bit) before adding more features.

---

*This roadmap is a living document. Prioritize Phases A and B for maximum impact on “5-yo easy” UX.*
