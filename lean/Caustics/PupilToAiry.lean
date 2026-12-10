import Caustics.ScaleLaw

/-!
# The finite-pupil reduction to the Airy integral

Paper: Proposition `prop:foldnormal`, the change of variables from the pupil
`ρ ∈ [-1,1]` to the Airy variable `t = pupilScale · ρ`.

The exact identity proved here is
`∫_{-1}^{1} cos(k (c ρ³/6 + x ρ)) dρ
  = (1/pupilScale) ∫_{-pupilScale}^{pupilScale} cos(t³/3 + canonicalX t) dt`,
with `pupilScale = (kc/2)^{1/3}` and `canonicalX` as in `ScaleLaw.lean`. The
plan's original statement had the substitution inverted (the variable
`t = ρ/pupilScale` does not produce the Airy phase); the corrected statement
and the reason are recorded in the plan, addendum 5.
-/

namespace Caustics

open Real

/-- The pupil rescaling is positive. -/
lemma pupilScale_pos {k c : ℝ} (hk : 0 < k) (hc : 0 < c) : 0 < pupilScale k c := by
  unfold pupilScale
  exact Real.rpow_pos_of_pos (by positivity) _

/-- **The finite-pupil reduction identity.** The pupil integral with phase
`k (c ρ³/6 + x ρ)` on `[-1,1]` equals `1/pupilScale` times the Airy integral
over the scaled pupil `[-pupilScale, pupilScale]`, in the canonical coordinate
`X = canonicalX k c x`. -/
theorem pupil_eq_truncated_airy {k c x : ℝ} (hk : 0 < k) (hc : 0 < c) :
    ∫ ρ in (-1 : ℝ)..1, cos (k * (c * ρ ^ 3 / 6 + x * ρ))
      = (pupilScale k c)⁻¹ * ∫ t in -(pupilScale k c)..pupilScale k c,
          cos (t ^ 3 / 3 + canonicalX k c x * t) := by
  have hα : pupilScale k c ≠ 0 := (pupilScale_pos hk hc).ne'
  have hcongr : Set.EqOn (fun ρ : ℝ => cos (k * (c * ρ ^ 3 / 6 + x * ρ)))
      (fun ρ : ℝ => cos ((pupilScale k c * ρ) ^ 3 / 3
        + canonicalX k c x * (pupilScale k c * ρ))) (Set.uIcc (-1) 1) := by
    intro ρ _
    show cos (k * (c * ρ ^ 3 / 6 + x * ρ))
      = cos ((pupilScale k c * ρ) ^ 3 / 3 + canonicalX k c x * (pupilScale k c * ρ))
    rw [canonical_phase hk hc ρ]
  rw [intervalIntegral.integral_congr hcongr]
  rw [intervalIntegral.integral_comp_mul_left
    (fun t : ℝ => cos (t ^ 3 / 3 + canonicalX k c x * t)) hα]
  simp only [smul_eq_mul, mul_neg, mul_one]

end Caustics
