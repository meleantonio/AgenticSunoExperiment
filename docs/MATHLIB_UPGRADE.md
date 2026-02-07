# Mathlib upgrade process

The Lean 4 project in `lean/` depends on Mathlib. The version is determined by the **Lake manifest** after the first `lake update` (see `lean/lake-manifest.json` when present).

## Steps to upgrade Mathlib

1. **Change the Lean toolchain** (if required by the new Mathlib):
   - Edit `lean/lean-toolchain` to the version required by [mathlib4](https://github.com/leanprover-community/mathlib4) (check their `lean-toolchain` file).

2. **Refresh the dependency:**
   - From `lean/`: run `lake update` to pull the latest Mathlib revision allowed by the manifest, or adjust `lakefile.toml` if you need a different scope/version.

3. **Rebuild and run full regression:**
   - Run `lake exe cache get` then `lake build`.
   - Run the full proof harness (miniF2F subset and regression suite) and ensure all previously passing problems still pass.

4. **Update CI and docs:**
   - Commit updated `lean/lake-manifest.json` (and optionally `lean-toolchain`) so CI and Docker use the new versions.
   - Document the Mathlib version in release notes or `docs/SPECS.md` if relevant.

## Pinning a specific Mathlib revision

To pin Mathlib to a specific revision, you can add a git dependency in `lakefile.toml` with a revision, or rely on the lockfile (`lake-manifest.json`) produced by `lake update` and commit it. Always run the regression suite after any dependency change.
