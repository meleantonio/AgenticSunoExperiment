/-!
# P vs NP (frontier formalization)

The P = NP problem: every decision problem whose solutions can be **verified** in polynomial
time can also be **solved** in polynomial time.

Mathlib has polynomial-time Turing computation in `Mathlib.Computability.TMComputable`
(`TM2ComputableInPolyTime`). Full complexity classes P and NP (as sets of languages)
are not yet defined in Mathlib, so we state the conjecture as a proposition and provide
toy theorems for proof search and lemma discovery.

## Formalization approach

- **P**: languages decidable by a deterministic Turing machine in polynomial time.
- **NP**: languages that have a polynomial-time verifier (equivalently, decidable by a
  nondeterministic TM in polynomial time).
- **P = NP**: the statement that these two classes coincide (open since the 1970s;
  Clay Millennium Prize problem).

We use an axiom for the full statement and a trivial consequence for the proof pipeline.
-/

import Mathlib

namespace Frontier.PvsNP

/-- The statement "P = NP": the class of polynomial-time decidable languages equals
    the class of polynomial-time verifiable languages. (Open problem; Clay Millennium.) -/
axiom P_equals_NP : Prop

/-- Toy theorem: if P = NP then True (for proof-search and verification harness). -/
theorem p_equals_np_implies_trivial : P_equals_NP → True := fun _ => trivial

/-- Alternative name for the same trivial consequence (benchmark target). -/
theorem pvsnp_toy : P_equals_NP → 0 = (0 : ℕ) := fun _ => rfl

end Frontier.PvsNP
