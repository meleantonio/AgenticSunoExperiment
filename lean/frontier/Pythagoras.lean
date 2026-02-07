/-!
# Pythagorean Theorem (frontier example)

In a right triangle, the square of the hypotenuse equals the sum of squares of the legs:
  a² + b² = c²

Mathlib provides this in several forms (Euclidean geometry, inner product spaces).
Here we give a minimal wrapper and a concrete integer triple (3,4,5).
-/

import Mathlib
import Mathlib.NumberTheory.PythagoreanTriples

namespace Frontier.Pythagoras

/-- The classic (3, 4, 5) Pythagorean triple: 3² + 4² = 5². -/
theorem triple_345 : PythagoreanTriple 3 4 5 := by
  delta PythagoreanTriple
  norm_num

/-- (6, 8, 10) is a Pythagorean triple (2·(3,4,5)). -/
theorem triple_6810 : PythagoreanTriple 6 8 10 :=
  PythagoreanTriple.mul triple_345 2

/-- Re-export Mathlib's Pythagorean theorem: in a right triangle (angle at p₂ = π/2),
  dist p₁ p₃ * dist p₁ p₃ = dist p₁ p₂ * dist p₁ p₂ + dist p₃ p₂ * dist p₃ p₂. -/
theorem dist_sq_eq_dist_sq_add_dist_sq_iff_right_angle {V P : Type*} [NormedAddCommGroup V]
    [InnerProductSpace ℝ V] [MetricSpace P] [NormedAddTorsor V P] (p₁ p₂ p₃ : P) :
    dist p₁ p₃ * dist p₁ p₃ = dist p₁ p₂ * dist p₁ p₂ + dist p₃ p₂ * dist p₃ p₂ ↔ ∠ p₁ p₂ p₃ = π / 2 :=
  EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two p₁ p₂ p₃

end Frontier.Pythagoras
