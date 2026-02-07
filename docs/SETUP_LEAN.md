# Lean 4 and Lake setup

The project uses **elan** to manage the Lean 4 toolchain and **lake** for builds. Proof verification and the Riemann session script need `lake` and `lean` on your PATH.

## Quick start (already installed)

If elan was installed into `~/.elan` (default), add to your shell profile:

```bash
export PATH="$HOME/.elan/bin:$PATH"
```

The Python services (e.g. `run_riemann_session.py`, proof attempt API) will also look for `~/.elan/bin` automatically when running Lean, so you may not need to set PATH if that directory exists.

## Install elan and Lean 4 from scratch

1. **Install elan** (one-time):

   ```bash
   curl https://elan.lean-lang.org/elan-init.sh -sSf | sh -s -- -y --default-toolchain stable
   ```

   Then add to your PATH (e.g. in `~/.zshrc` or `~/.bash_profile`):

   ```bash
   export PATH="$HOME/.elan/bin:$PATH"
   ```

2. **Install the toolchain used by Mathlib** (this repo’s `lean/lean-toolchain` is set to match Mathlib):

   ```bash
   elan toolchain install leanprover/lean4:v4.28.0-rc1
   ```

   Or copy the toolchain from Mathlib and run cache + build:

   ```bash
   cd lean
   cp .lake/packages/mathlib/lean-toolchain ./lean-toolchain   # if needed
   lake update
   lake exe cache get
   lake build
   ```

## Optional: custom elan location

Set `ELAN_BIN` to the directory containing the `elan`, `lake`, and `lean` binaries if they are not under `~/.elan/bin`:

```bash
export ELAN_BIN=/path/to/elan/bin
```

## Verify

```bash
which lake lean elan
lake --version
cd lean && lake build
```

Then run the Riemann session:

```bash
uv run python scripts/run_riemann_session.py --demo --artifact-dir .
```

You should see `Lean success: True` for the demo goals.
