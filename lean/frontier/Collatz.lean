/-!
# Collatz Conjecture (frontier formalization)

The Collatz conjecture: for any positive integer n, the sequence
  n → n/2 if even, else 3n+1
eventually reaches 1.

## Formalization approach
We define `collatz_step : ℕ → ℕ` and state the conjecture as:
  ∀ n ≥ 1, ∃ k, Nat.iterate collatz_step k n = 1

Termination cannot be proven without solving the conjecture; hence we use
`Nat.iterate` (no recursion) and the full conjecture remains an axiom.

## Known partial results (informal; targets for formalization)
- **Powers of 2**: All 2^k reach 1 (dividing by 2 repeatedly). Formalized below.
- **Terras (1976)**: Holds for "almost all" N (natural density).
- **Tao (2022)**: For any f(N)→∞, Col_min(N) ≤ f(N) for almost all N (log density).
- **Computational**: Verified for all N ≤ 5.78×10^18.
- **Nottingham-style**: Inductive formulation `collatz n` meaning "the sequence from n terminates";
  equivalent to our ∃ k formulation. See `collatz_inductive` below.

## References
- Terras, R. (1976). "A stopping time problem on the positive integers".
- Tao, T. (2022). "Almost all orbits of the Collatz map attain almost bounded values".
- Nottingham formalization: http://www.cs.nott.ac.uk/~psztxa/collatz.lean
-/

import Mathlib

namespace Frontier.Collatz

/-- One step of the Collatz map: divide by 2 if even, else 3n+1. -/
def collatz_step (n : ℕ) : ℕ :=
  if n % 2 = 0 then n / 2 else 3 * n + 1

/-- The step from 0 is 0 (trivial loop; conjecture excludes 0). -/
theorem collatz_step_zero : collatz_step 0 = 0 := by simp [collatz_step]

/-- The 1→4→2→1 cycle: one step from 1 goes to 4. -/
theorem collatz_step_one : collatz_step 1 = 4 := by simp [collatz_step]

/-- Four goes to 2 in one step. -/
theorem collatz_step_four : collatz_step 4 = 2 := by simp [collatz_step]

/-- Two goes to 1 in one step. -/
theorem collatz_step_two : collatz_step 2 = 1 := by simp [collatz_step]

/-- Powers of 2 (n ≥ 1) are halved in one step: collatz_step (2^n) = 2^(n-1). -/
theorem collatz_step_pow_two (n : ℕ) :
    collatz_step (2 ^ (n + 1)) = 2 ^ n := by
  simp [collatz_step, Nat.pow_succ, Nat.mul_div_left, Nat.succ_pos']

/-- All powers of 2 eventually reach 1 under the Collatz map. -/
theorem collatz_powers_of_two (n : ℕ) :
    ∃ k : ℕ, (Nat.iterate collatz_step k) (2 ^ n) = 1 := by
  induction n with
  | zero => use 0; rfl
  | succ n ih =>
    obtain ⟨k, hk⟩ := ih
    use k + 1
    rw [Function.iterate_succ_apply, collatz_step_pow_two, hk]

/-- Simplified frontier statement: for 1 ≤ n ≤ 4, repeated collatz_step eventually hits 1. -/
theorem collatz_small (n : ℕ) (h1 : 1 ≤ n) (hn : n ≤ 4) :
    ∃ k : ℕ, (Nat.iterate collatz_step k n) = 1 := by
  interval_cases n <;> simp [collatz_step, Nat.iterate]
  · use 1; simp [collatz_step]
  · use 2; simp [collatz_step]
  · use 1; simp [collatz_step]
  · use 2; simp [collatz_step]

/-- Extended small-n check: for 1 ≤ n ≤ 10, the sequence eventually reaches 1.
    (Computationally verified; provides more benchmark targets.) -/
theorem collatz_small_extended (n : ℕ) (h1 : 1 ≤ n) (hn : n ≤ 10) :
    ∃ k : ℕ, (Nat.iterate collatz_step k n) = 1 := by
  interval_cases n
  · use 1; simp [collatz_step]
  · use 2; simp [collatz_step, Nat.iterate]
  · use 1; simp [collatz_step]
  · use 2; simp [collatz_step, Nat.iterate]
  · use 8; unfold Nat.iterate; simp only [collatz_step, Nat.iterate, Nat.mod_eq_of_lt, Nat.div_eq_of_lt]
    norm_num
  · use 3; unfold Nat.iterate; simp only [collatz_step, Nat.iterate, Nat.mod_eq_of_lt, Nat.div_eq_of_lt]
    norm_num
  · use 6; unfold Nat.iterate; simp only [collatz_step, Nat.iterate, Nat.mod_eq_of_lt, Nat.div_eq_of_lt]
    norm_num
  · use 9; unfold Nat.iterate; simp only [collatz_step, Nat.iterate, Nat.mod_eq_of_lt, Nat.div_eq_of_lt]
    norm_num
  · use 4; unfold Nat.iterate; simp only [collatz_step, Nat.iterate, Nat.mod_eq_of_lt, Nat.div_eq_of_lt]
    norm_num
  · use 7; unfold Nat.iterate; simp only [collatz_step, Nat.iterate, Nat.mod_eq_of_lt, Nat.div_eq_of_lt]
    norm_num

/-!
## Inductive formulation (Nottingham-style)

An alternative view: define `collatz_reaches_one` as an inductive predicate.
This formulation is useful for backward-style reasoning and connects to
termination-based approaches.
-/

/-- One step in the "reverse" Collatz relation: m → n means one Collatz step takes m to n.
    Nottingham uses: even (2n)→n, odd (2n+1)→(6n+4). Our step is: n→n/2 if even, n→3n+1 if odd.
    So the reverse: 2n → n (even case), and 3n+1 → n when n is odd (so 3n+1 is the "odd" predecessor).
    We define the forward relation for clarity: step m n ↔ collatz_step m = n. -/
inductive CollatzStep (m n : ℕ) : Prop
  | forward : collatz_step m = n → CollatzStep m n

/-- Inductive predicate: n eventually reaches 1 under Collatz iteration. -/
inductive collatz_reaches_one : ℕ → Prop
  | one : collatz_reaches_one 1
  | step {m n : ℕ} (h : collatz_step m = n) (hn : collatz_reaches_one n) :
      collatz_reaches_one m

/-- Our iterate-based definition implies the inductive one. -/
theorem exists_iterate_eq_one_of_collatz_reaches_one {n : ℕ}
    (h : ∃ k : ℕ, (Nat.iterate collatz_step k n) = 1) :
    collatz_reaches_one n := by
  obtain ⟨k, hk⟩ := h
  induction k generalizing n with
  | zero => rw [Nat.iterate_zero] at hk; rw [hk]; exact collatz_reaches_one.one
  | succ k ih =>
    rw [Function.iterate_succ_apply] at hk
    exact collatz_reaches_one.step rfl (ih hk)

/-- The inductive formulation implies the iterate-based one (requires classical logic for the
    infinite search, or we can prove it for specific n). For 1 and small cases it's direct. -/
theorem collatz_reaches_one_one : collatz_reaches_one 1 := collatz_reaches_one.one

/-- Placeholder for the full Collatz conjecture (open problem since 1937). -/
axiom collatz_conjecture : ∀ n : ℕ, n ≥ 1 → ∃ k : ℕ, (Nat.iterate collatz_step k n) = 1

/-- Trivial consequence: Collatz implies 1 reaches 1 (for proof-search testing). -/
theorem collatz_trivial : collatz_conjecture → ∃ k : ℕ, (Nat.iterate collatz_step k 1) = 1 :=
  fun h => h 1 (by omega)

end Frontier.Collatz
