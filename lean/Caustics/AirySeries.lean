import Mathlib

/-!
# The Airy solution by power series

Paper: Prop. `prop:foldnormal` uses `Ai`. Its cosine-integral definition is
conditionally convergent (the improper-integral route is in progress in
`AiryDef.lean`). This file builds the *series* route: the solution of
`y'' = x·y` with `y(0) = 1`, `y'(0) = 0` is an entire function given by
`∑' j, c_j x^{3j}` with `c₀ = 1` and `c_{j+1} = c_j / ((3j+3)(3j+2))`. The
paper's `Ai` is a fixed positive scalar multiple of this function
(`Ai(0) = 3^{-2/3}/Γ(2/3)`; the band-local flux normalization fixes scale, so
the shape is what the analysis needs). That scalar, the ODE `y'' = x·y`, and
the equality with the cosine integral are the remaining steps, recorded in the
plan.

Proved here:
* the coefficient recursion (`airyCoeff_succ`) and positivity,
* `airyCoeff_le_inv_factorial_sq`: `c_j ≤ 1/(j!)²`,
* `airySeries_summable`: absolute convergence at every `x`, by comparison with
  Mathlib's `Real.summable_pow_div_factorial`.
-/

namespace Caustics

open scoped Nat

/-- Coefficients of the even Airy-type solution of `y'' = x·y`, `y(0) = 1`. -/
noncomputable def airyCoeff : ℕ → ℝ
  | 0 => 1
  | (j + 1) => airyCoeff j / ((3 * j + 3) * (3 * j + 2))

/-- The even Airy-type solution as an everywhere-convergent series. -/
noncomputable def airyFun (x : ℝ) : ℝ := ∑' j : ℕ, airyCoeff j * x ^ (3 * j)

lemma airyCoeff_nonneg (j : ℕ) : 0 ≤ airyCoeff j := by
  induction j with
  | zero => simp [airyCoeff]
  | succ n ih => rw [airyCoeff]; positivity

lemma airyCoeff_pos (j : ℕ) : 0 < airyCoeff j := by
  induction j with
  | zero => simp [airyCoeff]
  | succ n ih => rw [airyCoeff]; positivity

/-- The recursion, as a rewrite lemma. -/
lemma airyCoeff_succ (j : ℕ) :
    airyCoeff (j + 1) = airyCoeff j / ((3 * j + 3) * (3 * j + 2)) := rfl

/-- `c_j ≤ 1/(j!)²` by induction. -/
theorem airyCoeff_le_inv_factorial_sq (j : ℕ) :
    airyCoeff j ≤ 1 / (j ! : ℝ) ^ 2 := by
  induction j with
  | zero =>
      rw [airyCoeff, Nat.factorial_zero]
      norm_num
  | succ n ih =>
      have hfac : (((n + 1)! : ℝ)) = (n ! : ℝ) * ((n + 1) : ℝ) := by
        rw [Nat.factorial_succ, Nat.cast_mul, Nat.cast_add, Nat.cast_one]
        ring
      have hge : ((n + 1) : ℝ) ^ 2 ≤ (3 * n + 3) * (3 * n + 2) := by
        nlinarith [sq_nonneg n, sq_nonneg ((n + 1) : ℝ)]
      have hpos : (0 : ℝ) < (3 * n + 3) * (3 * n + 2) := by positivity
      have h1 : airyCoeff n / ((3 * n + 3) * (3 * n + 2))
          ≤ (1 / (n ! : ℝ) ^ 2) / ((3 * n + 3) * (3 * n + 2)) :=
        div_le_div_of_nonneg_right ih (by positivity)
      have h2 : (1 / (n ! : ℝ) ^ 2) / ((3 * n + 3) * (3 * n + 2))
          ≤ 1 / (((n + 1)! : ℝ) ^ 2) := by
        rw [hfac]
        field_simp
        nlinarith [hge, sq_nonneg (n ! : ℝ)]
      exact le_trans h1 h2

/-- Absolute convergence at every `x`, by comparison with the exponential
series (`Real.summable_pow_div_factorial`). -/
theorem airySeries_summable (x : ℝ) :
    Summable (fun j : ℕ => |airyCoeff j * x ^ (3 * j)|) := by
  have hex : Summable (fun j : ℕ => (|x| ^ 3) ^ j / (j ! : ℝ)) :=
    Real.summable_pow_div_factorial (|x| ^ 3)
  refine Summable.of_nonneg_of_le (fun j => abs_nonneg _) ?_ hex
  intro j
  have h1 : |airyCoeff j * x ^ (3 * j)| ≤ airyCoeff j * |x| ^ (3 * j) := by
    rw [abs_mul, abs_pow, abs_of_nonneg (airyCoeff_nonneg j)]
  have h2 : airyCoeff j * |x| ^ (3 * j) ≤ (|x| ^ 3) ^ j / (j ! : ℝ) := by
    have h3 := airyCoeff_le_inv_factorial_sq j
    have h4 : (|x| ^ 3) ^ j = |x| ^ (3 * j) := by rw [pow_mul]
    have h6 : (0 : ℝ) < (j ! : ℝ) := by positivity
    have hj1 : (1 : ℝ) ≤ (j ! : ℝ) := by
      exact_mod_cast Nat.one_le_of_lt (Nat.factorial_pos j)
    have h7 : (j ! : ℝ) ≤ (j ! : ℝ) ^ 2 := by
      nlinarith [hj1]
    have h8 : 1 / (j ! : ℝ) ^ 2 ≤ 1 / (j ! : ℝ) :=
      one_div_le_one_div_of_le h6 h7
    have h9 : (0 : ℝ) ≤ |x| ^ (3 * j) := by positivity
    rw [h4, div_eq_mul_inv]
    have h10 : airyCoeff j ≤ (j ! : ℝ)⁻¹ := by rw [inv_eq_one_div]; exact le_trans h3 h8
    have h11 : (j ! : ℝ)⁻¹ * |x| ^ (3 * j) = |x| ^ (3 * j) * (j ! : ℝ)⁻¹ := mul_comm _ _
    calc airyCoeff j * |x| ^ (3 * j)
        ≤ (j ! : ℝ)⁻¹ * |x| ^ (3 * j) := mul_le_mul_of_nonneg_right h10 h9
      _ = |x| ^ (3 * j) * (j ! : ℝ)⁻¹ := h11
  calc |airyCoeff j * x ^ (3 * j)| ≤ airyCoeff j * |x| ^ (3 * j) := h1
    _ ≤ (|x| ^ 3) ^ j / (j ! : ℝ) := h2

end Caustics
