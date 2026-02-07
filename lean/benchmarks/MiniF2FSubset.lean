/-!
# miniF2F subset — trivial theorems for Phase 0 verification harness.
# All must type-check; verification runs `lake build`.
-/

import Mathlib

namespace Benchmarks.MiniF2FSubset

theorem trivial_1 : True := trivial

theorem one_add_one : (1 : ℕ) + 1 = 2 := rfl

theorem zero_le_one : (0 : ℕ) ≤ 1 := Nat.zero_le 1

end Benchmarks.MiniF2FSubset
