import Mathlib

/-!
# The fringe scale law, the canonical coordinate, and the divergence exponents

Paper: Proposition `prop:foldnormal` (the change of variables only), eq.
`eq:scalelaw`, Corollary `cor:scaling`, and the fold/cusp exponents of the cusp
subsection.

The exact finite-pupil change of variables is proved in `PupilToAiry.lean`;
what remains cited is the standard Airy function's ODE, asymptotics and zeros,
the odd solution and the constants that identify `Ai` with the even/odd series
combination, and the ODE for the cosine integral. This
file proves the algebra that produced (and later corrected) the paper's numbers:
the canonical substitution turns `k Φ(ρ)` into
`t³/3 + X t` exactly when `X = x k^{2/3} 2^{1/3} c^{-1/3}` (the paper's `X`
carries the opposite sign). The resulting scale is
`d = k^{-2/3} 2^{-1/3} c^{1/3} = λ^{2/3} c^{1/3} / (2 π^{2/3})`.
-/

namespace Caustics

open Real

/-- Wavenumber. -/
noncomputable def wavenumber (lam : ℝ) : ℝ := 2 * π / lam

/-- The canonical transverse coordinate of Prop. `prop:foldnormal`. -/
noncomputable def canonicalX (k c x : ℝ) : ℝ :=
  x * k ^ (2 / 3 : ℝ) * 2 ^ (1 / 3 : ℝ) * c ^ (-(1 / 3 : ℝ))

/-- The pupil rescaling `α = (k c / 2)^{1/3}`, so that `t = α ρ`. -/
noncomputable def pupilScale (k c : ℝ) : ℝ := (k * c / 2) ^ (1 / 3 : ℝ)

lemma pupilScale_cube {k c : ℝ} (hk : 0 < k) (hc : 0 < c) :
    pupilScale k c ^ 3 = k * c / 2 := by
  unfold pupilScale
  rw [← Real.rpow_natCast, ← Real.rpow_mul (by positivity)]
  norm_num

lemma canonicalX_mul_pupilScale {k c x : ℝ} (hk : 0 < k) (hc : 0 < c) :
    canonicalX k c x * pupilScale k c = k * x := by
  unfold canonicalX pupilScale
  rw [Real.div_rpow (by positivity) (by norm_num), Real.mul_rpow hk.le hc.le]
  have h2 : (2 : ℝ) ^ (1 / 3 : ℝ) ≠ 0 := by positivity
  have hc3 : c ^ (-(1 / 3 : ℝ)) * c ^ (1 / 3 : ℝ) = 1 := by
    rw [← Real.rpow_add hc]; norm_num
  have hk3 : k ^ (2 / 3 : ℝ) * k ^ (1 / 3 : ℝ) = k := by
    rw [← Real.rpow_add hk]; norm_num
  calc x * k ^ (2 / 3 : ℝ) * 2 ^ (1 / 3 : ℝ) * c ^ (-(1 / 3 : ℝ))
        * (k ^ (1 / 3 : ℝ) * c ^ (1 / 3 : ℝ) / 2 ^ (1 / 3 : ℝ))
      = x * (k ^ (2 / 3 : ℝ) * k ^ (1 / 3 : ℝ)) * (c ^ (-(1 / 3 : ℝ)) * c ^ (1 / 3 : ℝ))
          * (2 ^ (1 / 3 : ℝ) / 2 ^ (1 / 3 : ℝ)) := by ring
    _ = k * x := by rw [hk3, hc3, div_self h2]; ring

/-- **Prop. `prop:foldnormal`, change of variables.** With `t = α ρ`,
`α = (kc/2)^{1/3}`, the scaled phase `k (c ρ³/6 + x ρ)` equals `t³/3 + X t`
for the canonical `X`. -/
theorem canonical_phase {k c x : ℝ} (hk : 0 < k) (hc : 0 < c) (ρ : ℝ) :
    k * (c * ρ ^ 3 / 6 + x * ρ)
      = (pupilScale k c * ρ) ^ 3 / 3 + canonicalX k c x * (pupilScale k c * ρ) := by
  have h3 := pupilScale_cube hk hc
  have hX := canonicalX_mul_pupilScale (x := x) hk hc
  calc k * (c * ρ ^ 3 / 6 + x * ρ)
      = (k * c / 2) * ρ ^ 3 / 3 + (k * x) * ρ := by ring
    _ = pupilScale k c ^ 3 * ρ ^ 3 / 3 + (canonicalX k c x * pupilScale k c) * ρ := by
        rw [h3, hX]
    _ = (pupilScale k c * ρ) ^ 3 / 3 + canonicalX k c x * (pupilScale k c * ρ) := by ring

/-- The fringe scale, where `|X|` reaches 1: `d = k^{-2/3} 2^{-1/3} c^{1/3}`. -/
noncomputable def fringeScale (lam c : ℝ) : ℝ :=
  wavenumber lam ^ (-(2 / 3 : ℝ)) * 2 ^ (-(1 / 3 : ℝ)) * c ^ (1 / 3 : ℝ)

/-- At `x = d` the canonical coordinate is exactly 1. -/
theorem canonicalX_at_fringeScale {lam c : ℝ} (hl : 0 < lam) (hc : 0 < c) :
    canonicalX (wavenumber lam) c (fringeScale lam c) = 1 := by
  have hk : 0 < wavenumber lam := by unfold wavenumber; positivity
  unfold canonicalX fringeScale
  set k := wavenumber lam
  have e1 : k ^ (-(2 / 3 : ℝ)) * k ^ (2 / 3 : ℝ) = 1 := by
    rw [← Real.rpow_add hk]; norm_num
  have e2 : (2 : ℝ) ^ (-(1 / 3 : ℝ)) * 2 ^ (1 / 3 : ℝ) = 1 := by
    rw [← Real.rpow_add (by norm_num)]; norm_num
  have e3 : c ^ (1 / 3 : ℝ) * c ^ (-(1 / 3 : ℝ)) = 1 := by
    rw [← Real.rpow_add hc]; norm_num
  calc k ^ (-(2 / 3 : ℝ)) * 2 ^ (-(1 / 3 : ℝ)) * c ^ (1 / 3 : ℝ) * k ^ (2 / 3 : ℝ)
        * 2 ^ (1 / 3 : ℝ) * c ^ (-(1 / 3 : ℝ))
      = (k ^ (-(2 / 3 : ℝ)) * k ^ (2 / 3 : ℝ)) * ((2 : ℝ) ^ (-(1 / 3 : ℝ)) * 2 ^ (1 / 3 : ℝ))
          * (c ^ (1 / 3 : ℝ) * c ^ (-(1 / 3 : ℝ))) := by ring
    _ = 1 := by rw [e1, e2, e3]; ring

/-- **Eq. `eq:scalelaw`.** `d = λ^{2/3} c^{1/3} / (2 π^{2/3})`. -/
theorem fringeScale_eq {lam c : ℝ} (hl : 0 < lam) :
    fringeScale lam c = lam ^ (2 / 3 : ℝ) * c ^ (1 / 3 : ℝ) / (2 * π ^ (2 / 3 : ℝ)) := by
  unfold fringeScale wavenumber
  have hπ : 0 < π := Real.pi_pos
  rw [Real.rpow_neg (by positivity), Real.div_rpow (by positivity) hl.le,
    Real.mul_rpow (by norm_num) hπ.le, Real.rpow_neg (by norm_num)]
  have h2 : (2 : ℝ) ^ (2 / 3 : ℝ) * 2 ^ (1 / 3 : ℝ) = 2 := by
    rw [← Real.rpow_add (by norm_num)]; norm_num
  have hp : (0 : ℝ) < π ^ (2 / 3 : ℝ) := by positivity
  have hl' : (0 : ℝ) < lam ^ (2 / 3 : ℝ) := by positivity
  have h2a : (0 : ℝ) < 2 ^ (2 / 3 : ℝ) := by positivity
  have h2b : (0 : ℝ) < 2 ^ (1 / 3 : ℝ) := by positivity
  set A := (2 : ℝ) ^ (2 / 3 : ℝ)
  set B := (2 : ℝ) ^ (1 / 3 : ℝ)
  set P := π ^ (2 / 3 : ℝ)
  set L := lam ^ (2 / 3 : ℝ)
  set C := c ^ (1 / 3 : ℝ)
  rw [inv_div, ← h2]
  field_simp

/-- **Corollary `cor:scaling`.** For fixed fold strength, `d ∝ λ^{2/3}`. -/
theorem fringeScale_ratio {lam₁ lam₂ c : ℝ} (h1 : 0 < lam₁) (h2 : 0 < lam₂) (hc : 0 < c) :
    fringeScale lam₁ c / fringeScale lam₂ c = (lam₁ / lam₂) ^ (2 / 3 : ℝ) := by
  rw [fringeScale_eq (c := c) h1, fringeScale_eq (c := c) h2, Real.div_rpow h1.le h2.le]
  have : (0 : ℝ) < c ^ (1 / 3 : ℝ) := by positivity
  have : (0 : ℝ) < π ^ (2 / 3 : ℝ) := by positivity
  have : (0 : ℝ) < lam₂ ^ (2 / 3 : ℝ) := by positivity
  field_simp

/-- **Cusp exponent.** For `φ(u) = u⁴ + y u` (Pearcey, `x = 0`) the stationary
point is `u* = (y/4)^{1/3}` in magnitude, `φ'' = 12 u*²`, and the stationary-phase
amplitude `(φ'')^{-1/2}` is `12^{-1/2} 4^{1/3} y^{-1/3}`, i.e. `∝ |y|^{-1/3}`. -/
theorem cusp_amplitude {y : ℝ} (hy : 0 < y) :
    (12 * ((y / 4) ^ (1 / 3 : ℝ)) ^ 2) ^ (-(1 / 2 : ℝ))
      = 12 ^ (-(1 / 2 : ℝ)) * 4 ^ (1 / 3 : ℝ) * y ^ (-(1 / 3 : ℝ)) := by
  have hq : 0 < (y / 4) ^ (1 / 3 : ℝ) := by positivity
  rw [Real.mul_rpow (by norm_num) (by positivity), ← Real.rpow_natCast,
    ← Real.rpow_mul (by positivity), ← Real.rpow_mul (by positivity),
    Real.div_rpow hy.le (by norm_num)]
  norm_num
  rw [Real.rpow_neg (by norm_num : (0 : ℝ) ≤ 4), div_inv_eq_mul]
  ring

/-- **Fold exponent.** For `φ(u) = u³ - δ u` the stationary points are
`u* = ±√(δ/3)`, `|φ''| = 6 √(δ/3)`, and `(φ'')^{-1/2} = 6^{-1/2} 3^{1/4} δ^{-1/4}`,
i.e. `∝ δ^{-1/4}`. -/
theorem fold_amplitude {δ : ℝ} (hδ : 0 < δ) :
    (6 * √(δ / 3)) ^ (-(1 / 2 : ℝ))
      = 6 ^ (-(1 / 2 : ℝ)) * 3 ^ (1 / 4 : ℝ) * δ ^ (-(1 / 4 : ℝ)) := by
  rw [Real.sqrt_eq_rpow, Real.mul_rpow (by norm_num) (by positivity),
    ← Real.rpow_mul (by positivity), Real.div_rpow hδ.le (by norm_num)]
  norm_num
  rw [Real.rpow_neg (by norm_num : (0 : ℝ) ≤ 3), div_inv_eq_mul]
  ring

end Caustics
