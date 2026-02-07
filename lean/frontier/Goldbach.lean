/-!
# Goldbach-like statements (toy fragment)

Goldbach's conjecture: every even integer ≥ 4 is the sum of two primes.
Here we state a bounded version that is provable (for small evens) and a placeholder
for the full conjecture. Used for proof search and lemma discovery.
-/

import Mathlib

namespace Frontier.Goldbach

/-- Even numbers we consider. -/
def evensUpTo (bound : ℕ) : Finset ℕ :=
  (Finset.range (bound + 1)).filter Even

/-- Toy statement: 4 is the sum of two primes (2+2). -/
theorem goldbach_toy : ∃ p q : ℕ, Nat.Prime p ∧ Nat.Prime q ∧ p + q = 4 := by
  use 2, 2
  simp [Nat.prime_two]
  norm_num

/-- 6 = 3 + 3. -/
theorem goldbach_six : ∃ p q : ℕ, Nat.Prime p ∧ Nat.Prime q ∧ p + q = 6 := by
  use 3, 3
  simp [Nat.prime_three]
  norm_num

/-- 8 = 3 + 5. -/
theorem goldbach_eight : ∃ p q : ℕ, Nat.Prime p ∧ Nat.Prime q ∧ p + q = 8 := by
  use 3, 5
  simp [Nat.prime_three, Nat.prime_five]
  norm_num

/-- 10 = 3 + 7. -/
theorem goldbach_ten : ∃ p q : ℕ, Nat.Prime p ∧ Nat.Prime q ∧ p + q = 10 := by
  use 3, 7
  simp [Nat.prime_three, Nat.prime_seven]
  norm_num

/-- 12 = 5 + 7. -/
theorem goldbach_twelve : ∃ p q : ℕ, Nat.Prime p ∧ Nat.Prime q ∧ p + q = 12 := by
  use 5, 7
  simp [Nat.prime_five, Nat.prime_seven]
  norm_num

/-- 14 = 3 + 11. -/
theorem goldbach_fourteen : ∃ p q : ℕ, Nat.Prime p ∧ Nat.Prime q ∧ p + q = 14 := by
  use 3, 11
  simp [Nat.prime_three, Nat.prime_eleven]
  norm_num

/-- 16 = 5 + 11. -/
theorem goldbach_sixteen : ∃ p q : ℕ, Nat.Prime p ∧ Nat.Prime q ∧ p + q = 16 := by
  use 5, 11
  simp [Nat.prime_five, Nat.prime_eleven]
  norm_num

/-- Placeholder for full Goldbach conjecture (open problem; no known proof). -/
axiom goldbach_conjecture : ∀ n : ℕ, 2 * n ≥ 4 → ∃ p q : ℕ, Nat.Prime p ∧ Nat.Prime q ∧ p + q = 2 * n

/-- Trivial consequence under the axiom: Goldbach implies 4 is the sum of two primes. -/
theorem goldbach_implies_toy : (∀ n : ℕ, 2 * n ≥ 4 → ∃ p q : ℕ, Nat.Prime p ∧ Nat.Prime q ∧ p + q = 2 * n) →
    ∃ p q : ℕ, Nat.Prime p ∧ Nat.Prime q ∧ p + q = 4 :=
  fun h => h 2 (by norm_num)

end Frontier.Goldbach
