import Mathlib

/-!
# The Airy cosine integral: definition and convergence

Paper: Prop. `prop:foldnormal` and the definition of `Ai` used there,
`Ai(-X) = (1/π) ∫₀^∞ cos(t³/3 − X t) dt`.

The integral is conditionally convergent, so it is defined as the limit of
`∫₀^R` as `R → ∞`; the convergence proof (one integration by parts against the
cubic phase, then a Cauchy argument) is in progress. This file currently holds
the definitions, the derivative lemmas, the integration-by-parts identity for
the tail, and the power integral it needs.
-/

namespace Caustics

open Real Filter Topology MeasureTheory

/-- The cubic phase of the Airy integral, `t³/3 + x t` (the paper's `t³/3 − X t`
with `x = -X`). -/
noncomputable def airyPhase (x t : ℝ) : ℝ := t ^ 3 / 3 + x * t

/-- Its derivative in `t`: `t² + x`. -/
noncomputable def airyPhaseDeriv (x t : ℝ) : ℝ := t ^ 2 + x

lemma airyPhase_hasDerivAt (x t : ℝ) :
    HasDerivAt (fun s => airyPhase x s) (airyPhaseDeriv x t) t := by
  have h1 : HasDerivAt (fun s : ℝ => s ^ 3 / 3) (t ^ 2) t := by
    simpa using (hasDerivAt_pow 3 t).div_const 3
  have h2 : HasDerivAt (fun s : ℝ => x * s) x t := by
    simpa using (hasDerivAt_id t).const_mul x
  have h := h1.add h2
  have hfun : (fun s => airyPhase x s)
      = (fun s : ℝ => s ^ 3 / 3) + fun s => x * s := by
    funext s
    simp [airyPhase]
  have hder : airyPhaseDeriv x t = t ^ 2 + x := by
    simp [airyPhaseDeriv]
  rw [hfun, hder]
  exact h

lemma airyPhaseDeriv_hasDerivAt (x t : ℝ) :
    HasDerivAt (fun s => airyPhaseDeriv x s) (2 * t) t := by
  unfold airyPhaseDeriv
  have h1 : HasDerivAt (fun s : ℝ => s ^ 2) (2 * t) t := by
    simpa using hasDerivAt_pow 2 t
  simpa using h1.add_const x

/-- The truncated Airy integral. -/
noncomputable def airyIntegral (x R : ℝ) : ℝ :=
  ∫ t in (0 : ℝ)..R, cos (airyPhase x t)

/-- The tail of the Airy integral, `∫_T^R cos(t³/3 + x t)`. -/
noncomputable def airyTail (x T R : ℝ) : ℝ :=
  ∫ t in T..R, cos (airyPhase x t)

/-- `1 / φ'`, the integration-by-parts factor. -/
noncomputable def airyU (x t : ℝ) : ℝ := 1 / airyPhaseDeriv x t

/-- Its derivative, `-φ''/(φ')² = -2t/(φ')²`. -/
noncomputable def airyU' (x t : ℝ) : ℝ := -(2 * t) / (airyPhaseDeriv x t) ^ 2

/-- `sin φ`, the other integration-by-parts factor. -/
noncomputable def airyV (x t : ℝ) : ℝ := sin (airyPhase x t)

/-- Its derivative, `φ' cos φ`. -/
noncomputable def airyV' (x t : ℝ) : ℝ := airyPhaseDeriv x t * cos (airyPhase x t)

/-- On the far range, the phase derivative is at least half the square. -/
lemma half_sq_le_airyPhaseDeriv {x t : ℝ} (h : 1 + |x| ≤ t) :
    t ^ 2 / 2 ≤ airyPhaseDeriv x t := by
  unfold airyPhaseDeriv
  have ht1 : (1 : ℝ) ≤ t := by linarith [abs_nonneg x]
  have hx : |x| ≤ t - 1 := by linarith
  have hsq : t - 1 ≤ t ^ 2 / 2 := by nlinarith [sq_nonneg (t - 1)]
  have hx' : |x| ≤ t ^ 2 / 2 := le_trans hx hsq
  have : x ≥ -|x| := neg_abs_le x
  nlinarith

lemma airyPhaseDeriv_pos {x t : ℝ} (h : 1 + |x| ≤ t) : 0 < airyPhaseDeriv x t := by
  have h1 := half_sq_le_airyPhaseDeriv h
  have ht : (0 : ℝ) < t := by
    have : (1 : ℝ) ≤ t := by linarith [abs_nonneg x]
    linarith
  nlinarith

lemma airyU_hasDerivAt (x t : ℝ) (h : airyPhaseDeriv x t ≠ 0) :
    HasDerivAt (fun s => airyU x s) (airyU' x t) t := by
  have hd := (airyPhaseDeriv_hasDerivAt x t).inv h
  have hfun : (fun s => airyU x s) = fun s => (airyPhaseDeriv x s)⁻¹ := by
    funext s
    simp [airyU, one_div]
  rw [hfun]
  convert hd using 1
  simp [airyU']

lemma airyV_hasDerivAt (x t : ℝ) :
    HasDerivAt (fun s => airyV x s) (airyV' x t) t := by
  have hcomp := (Real.hasDerivAt_sin (airyPhase x t)).comp t (airyPhase_hasDerivAt x t)
  have hder : airyV' x t = cos (airyPhase x t) * airyPhaseDeriv x t :=
    mul_comm _ _
  rw [hder]
  exact hcomp

lemma airyV_abs_le (x t : ℝ) : |airyV x t| ≤ 1 :=
  Real.abs_sin_le_one (airyPhase x t)

/-- On the far range, `|1/φ'| ≤ 2/t²`. -/
lemma airyU_abs_le {x t : ℝ} (h : 1 + |x| ≤ t) : |airyU x t| ≤ 2 / t ^ 2 := by
  have hφ := half_sq_le_airyPhaseDeriv h
  have ht : (0 : ℝ) < t := by
    have h1 : (1 : ℝ) ≤ t := by linarith [abs_nonneg x]
    linarith
  have hφpos := airyPhaseDeriv_pos h
  have h2 : (0 : ℝ) < t ^ 2 / 2 := by positivity
  unfold airyU
  have hpos : (0 : ℝ) < 1 / airyPhaseDeriv x t := one_div_pos.mpr hφpos
  rw [abs_of_pos hpos]
  have hle : 1 / airyPhaseDeriv x t ≤ 1 / (t ^ 2 / 2) :=
    one_div_le_one_div_of_le h2 hφ
  have heq : (1 : ℝ) / (t ^ 2 / 2) = 2 / t ^ 2 := by
    rw [div_eq_div_iff (ne_of_gt h2) (pow_ne_zero 2 (ne_of_gt ht))]
    ring
  exact hle.trans heq.le

/-- On the far range, `|−2t/(φ')²| ≤ 8/t³`. -/
lemma airyU'_abs_le {x t : ℝ} (h : 1 + |x| ≤ t) : |airyU' x t| ≤ 8 / t ^ 3 := by
  have hφ := half_sq_le_airyPhaseDeriv h
  have ht : (0 : ℝ) < t := by
    have h1 : (1 : ℝ) ≤ t := by linarith [abs_nonneg x]
    linarith
  have hφpos := airyPhaseDeriv_pos h
  have h1 : (t ^ 2 / 2) ^ 2 ≤ (airyPhaseDeriv x t) ^ 2 := by
    apply sq_le_sq.mpr
    rw [abs_of_nonneg (by positivity), abs_of_pos hφpos]
    exact hφ
  have h2 : t ^ 4 / 4 ≤ (airyPhaseDeriv x t) ^ 2 := by nlinarith [h1]
  unfold airyU'
  rw [abs_div, abs_neg, abs_of_pos (by nlinarith [ht] : (0 : ℝ) < 2 * t),
    abs_of_nonneg (sq_nonneg (airyPhaseDeriv x t))]
  rw [div_le_div_iff₀ (by positivity) (by positivity)]
  nlinarith [h2, sq_nonneg t, sq_nonneg (airyPhaseDeriv x t)]

/-- **Integration by parts for the Airy tail.** For `T` in the far range,
`∫_T^R cos φ = [sin φ / φ']_T^R - ∫_T^R (sin φ) (-φ''/(φ')²)`. -/
theorem airyTail_ibp {x T R : ℝ} (hT : 1 + |x| ≤ T) (hTR : T ≤ R) :
    airyTail x T R
      = airyU x R * airyV x R - airyU x T * airyV x T
        - ∫ t in T..R, airyU' x t * airyV x t := by
  have hne : ∀ t ∈ Set.uIcc T R, airyPhaseDeriv x t ≠ 0 := by
    intro t ht
    rw [Set.uIcc_of_le hTR] at ht
    exact (airyPhaseDeriv_pos (le_trans hT ht.1)).ne'
  have hu : ∀ t ∈ Set.uIcc T R, HasDerivAt (fun s => airyU x s) (airyU' x t) t :=
    fun t ht => airyU_hasDerivAt x t (hne t ht)
  have hv : ∀ t ∈ Set.uIcc T R, HasDerivAt (fun s => airyV x s) (airyV' x t) t :=
    fun t _ => airyV_hasDerivAt x t
  have hcontφ : Continuous (fun t : ℝ => airyPhaseDeriv x t) := by
    unfold airyPhaseDeriv
    exact (continuous_id.pow 2).add continuous_const
  have hcontPhase : Continuous (fun t : ℝ => airyPhase x t) := by
    unfold airyPhase
    exact ((continuous_id.pow 3).div_const _).add (continuous_const.mul continuous_id)
  have hcosPhase : ContinuousOn (fun t : ℝ => cos (airyPhase x t)) (Set.uIcc T R) :=
    (Real.continuous_cos.comp hcontPhase).continuousOn
  have hsinPhase : ContinuousOn (fun t : ℝ => sin (airyPhase x t)) (Set.uIcc T R) :=
    (Real.continuous_sin.comp hcontPhase).continuousOn
  have hcontU : ContinuousOn (fun t => airyU x t) (Set.uIcc T R) := by
    have hd : ContinuousOn (fun t : ℝ => airyPhaseDeriv x t) (Set.uIcc T R) :=
      hcontφ.continuousOn
    have hnz : ∀ t ∈ Set.uIcc T R, airyPhaseDeriv x t ≠ 0 := fun t ht => hne t ht
    simp only [airyU]
    exact ContinuousOn.div continuousOn_const hd hnz
  have hcontU' : ContinuousOn (fun t => airyU' x t) (Set.uIcc T R) := by
    have hd : ContinuousOn (fun t : ℝ => airyPhaseDeriv x t) (Set.uIcc T R) :=
      hcontφ.continuousOn
    have hnz : ∀ t ∈ Set.uIcc T R, (airyPhaseDeriv x t) ^ 2 ≠ 0 := fun t ht =>
      pow_ne_zero 2 (hne t ht)
    simp only [airyU']
    have hnum : Continuous (fun t : ℝ => -((2 : ℝ) * t)) := by
      continuity
    exact ContinuousOn.div hnum.continuousOn (hd.pow 2) hnz
  have hu' : IntervalIntegrable (fun t => airyU' x t) volume T R :=
    hcontU'.intervalIntegrable
  have hv' : IntervalIntegrable (fun t => airyV' x t) volume T R := by
    apply ContinuousOn.intervalIntegrable
    exact hcontφ.continuousOn.mul hcosPhase
  have hIBP := intervalIntegral.integral_deriv_mul_eq_sub hu hv hu' hv'
  have hcos : ∀ t ∈ Set.uIcc T R, airyU x t * airyV' x t = cos (airyPhase x t) := by
    intro t ht
    have h0 : airyPhaseDeriv x t ≠ 0 := hne t ht
    unfold airyU airyV'
    rw [one_div]
    field_simp
  have hcont1 : IntervalIntegrable (fun t => airyU' x t * airyV x t) volume T R := by
    apply ContinuousOn.intervalIntegrable
    exact hcontU'.mul hsinPhase
  have hcont2 : IntervalIntegrable (fun t => airyU x t * airyV' x t) volume T R := by
    apply ContinuousOn.intervalIntegrable
    exact hcontU.mul (hcontφ.continuousOn.mul hcosPhase)
  have hsplit : ∫ t in T..R, (airyU' x t * airyV x t + airyU x t * airyV' x t)
      = (∫ t in T..R, airyU' x t * airyV x t)
        + ∫ t in T..R, airyU x t * airyV' x t :=
    intervalIntegral.integral_add hcont1 hcont2
  have hcosint : ∫ t in T..R, airyU x t * airyV' x t = airyTail x T R := by
    unfold airyTail
    exact intervalIntegral.integral_congr hcos (μ := volume)
  rw [hsplit, hcosint] at hIBP
  linarith

/-- `∫_T^R 8/t³ = 4/T² − 4/R²`, from Mathlib's `integral_rpow`. -/
theorem airyInvCube_integral {T R : ℝ} (hT : 0 < T) (hTR : T ≤ R) :
    ∫ t in T..R, (8 : ℝ) / t ^ 3 = 4 / T ^ 2 - 4 / R ^ 2 := by
  have hR : (0 : ℝ) < R := lt_of_lt_of_le hT hTR
  have hpt : ∀ t ∈ Set.uIcc T R, (8 : ℝ) / t ^ 3 = 8 * t ^ (((-(3) : ℤ) : ℝ)) := by
    intro t ht
    rw [Set.uIcc_of_le hTR] at ht
    have htpos : 0 < t := lt_of_lt_of_le hT ht.1
    simp [Real.rpow_neg_natCast, div_eq_mul_inv]
  have h := intervalIntegral.integral_congr hpt (μ := volume)
  have hmem : (0 : ℝ) ∉ Set.uIcc T R := by
    rw [Set.uIcc_of_le hTR]
    intro hc
    have h0 : T ≤ (0 : ℝ) ∧ 0 ≤ R := hc
    linarith
  have hne3 : (((-(3) : ℤ) : ℝ)) ≠ -1 := by norm_num
  calc ∫ t in T..R, (8 : ℝ) / t ^ 3
      = ∫ t in T..R, 8 * t ^ (((-(3) : ℤ) : ℝ)) := h
    _ = 8 * ((R ^ (((-(3) : ℤ) : ℝ) + 1) - T ^ (((-(3) : ℤ) : ℝ) + 1))
          / (((-(3) : ℤ) : ℝ) + 1)) := by
        rw [intervalIntegral.integral_const_mul, integral_rpow (Or.inr ⟨hne3, hmem⟩)]
    _ = 4 / T ^ 2 - 4 / R ^ 2 := by
        rw [show (((-(3) : ℤ) : ℝ) + 1) = -2 by norm_num]
        simp only [Real.rpow_neg (le_of_lt hR), Real.rpow_neg (le_of_lt hT),
          inv_eq_one_div, ← Real.rpow_natCast]
        field_simp
        ring

end Caustics
