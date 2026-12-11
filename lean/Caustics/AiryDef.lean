import Mathlib

/-!
# The Airy cosine integral: definition and convergence

Paper: Prop. `prop:foldnormal` and the definition of `Ai` used there,
`Ai(-X) = (1/π) ∫₀^∞ cos(t³/3 − X t) dt`.

The integral is conditionally convergent, so it is defined as the limit of
`∫₀^R` as `R → ∞`. Proved here:

* the phase derivatives and the bounds `|1/φ'| ≤ 2/t²`, `|φ''/(φ')²| ≤ 8/t³`
  and `|sin φ| ≤ 1` on the far range `t ≥ 1 + |x|`,
* `airyTail_ibp`: one integration by parts against the cubic phase,
* `airyInvCube_integral`: `∫_T^R 8/t³ = 4/T² − 4/R²`,
* `airyTail_abs_le`: the tail bound `|∫_T^R cos φ| ≤ 6/T²`,
* `airyIntegral_cauchy` and `airyIntegral_tendsto`: the Cauchy property and
  convergence of the truncated integral as `R → ∞`,
* `airyIntegral_sub_airyLimit_abs_le`: the improper tail beyond `T` is at most
  `6/T²` for `T ≥ 1 + |x|`,
* `airySymmetricIntegral_error_le`: the symmetric truncated integral is within
  `12/T²` of twice the limit,
* `airyLimit` and `airyAi` with their defining limits. `airyAi x` is the
  standard `Ai(x) = (1/π) ∫₀^∞ cos(t³/3 + x t) dt`, so the paper's `Ai(-X)`
  is `airyAi (-X)`.

Still open: the ODE `Ai'' = x Ai` for the cosine integral (differentiation
under the limit) and its identification with the series solution.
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

/-- **Tail bound.** On the far range `T ≥ 1 + |x|`, the tail of the Airy
integral is `O(1/T²)`: `|∫_T^R cos φ| ≤ 6/T²`. -/
theorem airyTail_abs_le {x T R : ℝ} (hT : 1 + |x| ≤ T) (hTR : T ≤ R) :
    |airyTail x T R| ≤ 6 / T ^ 2 := by
  have hTpos : (0 : ℝ) < T := by
    have h1 : (0 : ℝ) < 1 + |x| := by positivity
    exact lt_of_lt_of_le h1 hT
  have hR : 1 + |x| ≤ R := le_trans hT hTR
  have hRpos : (0 : ℝ) < R := lt_of_lt_of_le hTpos hTR
  have hcontPhase : Continuous (fun t : ℝ => airyPhase x t) := by
    unfold airyPhase
    exact ((continuous_id.pow 3).div_const 3).add (continuous_const.mul continuous_id)
  have hcontV : Continuous (fun t : ℝ => airyV x t) := by
    unfold airyV
    exact Real.continuous_sin.comp hcontPhase
  have hcontU' : ContinuousOn (fun t => airyU' x t) (Set.uIcc T R) := by
    have hd : ContinuousOn (fun t : ℝ => airyPhaseDeriv x t) (Set.uIcc T R) := by
      unfold airyPhaseDeriv
      exact ((continuous_id.pow 2).add continuous_const).continuousOn
    have hnz : ∀ t ∈ Set.uIcc T R, (airyPhaseDeriv x t) ^ 2 ≠ 0 := by
      intro t ht
      rw [Set.uIcc_of_le hTR] at ht
      exact pow_ne_zero 2 (airyPhaseDeriv_pos (le_trans hT ht.1)).ne'
    have hnum : Continuous (fun t : ℝ => -((2 : ℝ) * t)) := by continuity
    simp only [airyU']
    exact ContinuousOn.div hnum.continuousOn (hd.pow 2) hnz
  have hintAbs : IntervalIntegrable (fun t => |airyU' x t * airyV x t|) volume T R := by
    apply ContinuousOn.intervalIntegrable
    exact (hcontU'.mul hcontV.continuousOn).abs
  have hintInv : IntervalIntegrable (fun t : ℝ => 8 / t ^ 3) volume T R := by
    apply ContinuousOn.intervalIntegrable
    have hd : ContinuousOn (fun t : ℝ => t ^ 3) (Set.uIcc T R) :=
      (continuous_id.pow 3).continuousOn
    have hnz : ∀ t ∈ Set.uIcc T R, t ^ 3 ≠ 0 := by
      intro t ht
      rw [Set.uIcc_of_le hTR] at ht
      exact pow_ne_zero 3 (ne_of_gt (lt_of_lt_of_le hTpos ht.1))
    exact ContinuousOn.div continuousOn_const hd hnz
  have hle : ∀ t ∈ Set.Icc T R, |airyU' x t * airyV x t| ≤ 8 / t ^ 3 := by
    intro t ht
    have ht1 : 1 + |x| ≤ t := le_trans hT ht.1
    have htpos : (0 : ℝ) < t := lt_of_lt_of_le hTpos ht.1
    rw [abs_mul]
    calc |airyU' x t| * |airyV x t| ≤ (8 / t ^ 3) * 1 := by
          apply mul_le_mul (airyU'_abs_le ht1) (airyV_abs_le x t) (abs_nonneg _)
          exact div_nonneg (by norm_num) (pow_nonneg (le_of_lt htpos) 3)
      _ = 8 / t ^ 3 := mul_one _
  have hIntLe : ∫ t in T..R, |airyU' x t * airyV x t| ≤ ∫ t in T..R, 8 / t ^ 3 :=
    intervalIntegral.integral_mono_on hTR hintAbs hintInv hle
  have hC : |∫ t in T..R, airyU' x t * airyV x t| ≤ 4 / T ^ 2 - 4 / R ^ 2 := by
    calc |∫ t in T..R, airyU' x t * airyV x t|
        ≤ ∫ t in T..R, |airyU' x t * airyV x t| :=
          intervalIntegral.abs_integral_le_integral_abs hTR
      _ ≤ ∫ t in T..R, 8 / t ^ 3 := hIntLe
      _ = 4 / T ^ 2 - 4 / R ^ 2 := airyInvCube_integral hTpos hTR
  have hA : |airyU x R * airyV x R| ≤ 2 / R ^ 2 := by
    rw [abs_mul]
    calc |airyU x R| * |airyV x R| ≤ (2 / R ^ 2) * 1 := by
          apply mul_le_mul (airyU_abs_le hR) (airyV_abs_le x R) (abs_nonneg _)
          exact div_nonneg (by norm_num) (pow_nonneg (le_of_lt hRpos) 2)
      _ = 2 / R ^ 2 := mul_one _
  have hB : |airyU x T * airyV x T| ≤ 2 / T ^ 2 := by
    rw [abs_mul]
    calc |airyU x T| * |airyV x T| ≤ (2 / T ^ 2) * 1 := by
          apply mul_le_mul (airyU_abs_le hT) (airyV_abs_le x T) (abs_nonneg _)
          exact div_nonneg (by norm_num) (pow_nonneg (le_of_lt hTpos) 2)
      _ = 2 / T ^ 2 := mul_one _
  rw [airyTail_ibp hT hTR]
  have h1 : |airyU x R * airyV x R - airyU x T * airyV x T
        - ∫ t in T..R, airyU' x t * airyV x t|
      ≤ |airyU x R * airyV x R - airyU x T * airyV x T|
        + |∫ t in T..R, airyU' x t * airyV x t| := by
    simpa using abs_sub (airyU x R * airyV x R - airyU x T * airyV x T)
      (∫ t in T..R, airyU' x t * airyV x t)
  have h2 : |airyU x R * airyV x R - airyU x T * airyV x T|
      ≤ |airyU x R * airyV x R| + |airyU x T * airyV x T| :=
    abs_sub _ _
  calc |airyU x R * airyV x R - airyU x T * airyV x T
        - ∫ t in T..R, airyU' x t * airyV x t|
      ≤ |airyU x R * airyV x R - airyU x T * airyV x T|
        + |∫ t in T..R, airyU' x t * airyV x t| := h1
    _ ≤ (|airyU x R * airyV x R| + |airyU x T * airyV x T|)
        + |∫ t in T..R, airyU' x t * airyV x t| := by linarith
    _ ≤ (2 / R ^ 2 + 2 / T ^ 2) + (4 / T ^ 2 - 4 / R ^ 2) := by linarith
    _ ≤ 6 / T ^ 2 := by
        have h2R : (0 : ℝ) ≤ 2 / R ^ 2 := by positivity
        have hsplit : (2 : ℝ) / R ^ 2 - 4 / R ^ 2 = -(2 / R ^ 2) := by ring
        have hsum : (2 : ℝ) / T ^ 2 + 4 / T ^ 2 = 6 / T ^ 2 := by ring
        linarith

/-- **Cauchy property.** The truncated Airy integral is Cauchy as `R → ∞`. -/
theorem airyIntegral_cauchy (x : ℝ) :
    CauchySeq (fun R : ℝ => airyIntegral x R) := by
  rw [Metric.cauchySeq_iff]
  intro ε hε
  have hε0 : (0 : ℝ) < ε := hε
  have h6ε : (0 : ℝ) < 6 / ε := by positivity
  obtain ⟨N, hN⟩ := exists_nat_gt (max (1 + |x|) (Real.sqrt (6 / ε)))
  have hN1 : 1 + |x| ≤ (N : ℝ) := le_of_lt (lt_of_le_of_lt (le_max_left _ _) hN)
  have hNs : Real.sqrt (6 / ε) < (N : ℝ) := lt_of_le_of_lt (le_max_right _ _) hN
  have hNpos : (0 : ℝ) < (N : ℝ) :=
    lt_of_lt_of_le (by positivity : (0 : ℝ) < 1 + |x|) hN1
  have hsq : 6 / ε < (N : ℝ) ^ 2 := by
    have h1 := Real.sq_sqrt (le_of_lt h6ε)
    have h2 : (0 : ℝ) ≤ Real.sqrt (6 / ε) := Real.sqrt_nonneg _
    nlinarith [hNs, h1, h2, hNpos]
  have hsmall : 6 / (N : ℝ) ^ 2 < ε := by
    rw [div_lt_iff₀ (by positivity : (0 : ℝ) < (N : ℝ) ^ 2)]
    have h := mul_lt_mul_of_pos_left hsq hε0
    have h6 : ε * (6 / ε) = 6 := by field_simp
    rwa [h6] at h
  have hcontPhase : Continuous (fun t : ℝ => Real.cos (airyPhase x t)) := by
    unfold airyPhase
    exact Real.continuous_cos.comp
      (((continuous_id.pow 3).div_const 3).add (continuous_const.mul continuous_id))
  refine ⟨(N : ℝ), fun m hm n hn => ?_⟩
  have hm1 : 1 + |x| ≤ m := le_trans hN1 hm
  have hn1 : 1 + |x| ≤ n := le_trans hN1 hn
  have hm2 : 6 / m ^ 2 ≤ 6 / (N : ℝ) ^ 2 := by
    have hsq' : (N : ℝ) ^ 2 ≤ m ^ 2 := by nlinarith [hNpos, hm]
    exact div_le_div_of_nonneg_left (by norm_num) (by positivity) hsq'
  have hn2 : 6 / n ^ 2 ≤ 6 / (N : ℝ) ^ 2 := by
    have hsq' : (N : ℝ) ^ 2 ≤ n ^ 2 := by nlinarith [hNpos, hn]
    exact div_le_div_of_nonneg_left (by norm_num) (by positivity) hsq'
  rcases le_total m n with hmn | hnm
  · have hΔ : airyIntegral x n - airyIntegral x m = airyTail x m n := by
      unfold airyIntegral airyTail
      exact intervalIntegral.integral_interval_sub_left (b := n) (c := m)
        (hcontPhase.intervalIntegrable 0 n) (hcontPhase.intervalIntegrable 0 m)
    have hd : dist (airyIntegral x m) (airyIntegral x n) = |airyTail x m n| := by
      rw [Real.dist_eq]
      have hneg : airyIntegral x m - airyIntegral x n = -airyTail x m n := by linarith
      rw [hneg, abs_neg]
    calc dist (airyIntegral x m) (airyIntegral x n) = |airyTail x m n| := hd
      _ ≤ 6 / m ^ 2 := airyTail_abs_le hm1 hmn
      _ ≤ 6 / (N : ℝ) ^ 2 := hm2
      _ < ε := hsmall
  · have hΔ : airyIntegral x m - airyIntegral x n = airyTail x n m := by
      unfold airyIntegral airyTail
      exact intervalIntegral.integral_interval_sub_left (b := m) (c := n)
        (hcontPhase.intervalIntegrable 0 m) (hcontPhase.intervalIntegrable 0 n)
    calc dist (airyIntegral x m) (airyIntegral x n) = |airyTail x n m| := by
          rw [Real.dist_eq, hΔ]
      _ ≤ 6 / n ^ 2 := airyTail_abs_le hn1 hnm
      _ ≤ 6 / (N : ℝ) ^ 2 := hn2
      _ < ε := hsmall

/-- The truncated Airy integral converges as `R → ∞`. -/
theorem airyIntegral_tendsto (x : ℝ) :
    ∃ v : ℝ, Tendsto (fun R : ℝ => airyIntegral x R) atTop (𝓝 v) :=
  cauchySeq_tendsto_of_complete (airyIntegral_cauchy x)

/-- The limit of the truncated Airy integral. -/
noncomputable def airyLimit (x : ℝ) : ℝ :=
  Classical.choose (airyIntegral_tendsto x)

/-- The defining limit of `airyLimit`. -/
theorem airyLimit_tendsto (x : ℝ) :
    Tendsto (fun R : ℝ => airyIntegral x R) atTop (𝓝 (airyLimit x)) :=
  Classical.choose_spec (airyIntegral_tendsto x)

/-- The Airy function: `airyAi x = (1/π) ∫₀^∞ cos(t³/3 + x t) dt`, the
standard `Ai(x)`. The paper writes `Ai(-X) = (1/π) ∫₀^∞ cos(t³/3 − X t) dt`,
which is `airyAi (-X)`. -/
noncomputable def airyAi (x : ℝ) : ℝ :=
  (1 / π) * airyLimit x

/-- `airyAi` is the limit of the normalised truncated integral. -/
theorem airyAi_tendsto (x : ℝ) :
    Tendsto (fun R : ℝ => (1 / π) * airyIntegral x R) atTop (𝓝 (airyAi x)) := by
  unfold airyAi
  exact tendsto_const_nhds.mul (airyLimit_tendsto x)

/-- `airyLimit` is `π` times `airyAi`: the form in which the paper's proof uses
the one-sided tail bound. -/
theorem airyLimit_eq_pi_mul_airyAi (x : ℝ) : airyLimit x = π * airyAi x := by
  unfold airyAi
  field_simp [Real.pi_ne_zero]

/-- **Improper tail bound.** For `T ≥ 1 + |x|`, the truncated integral is
within `6/T²` of the limit: `|∫₀^T cos φ − airyLimit x| ≤ 6/T²`. -/
theorem airyIntegral_sub_airyLimit_abs_le {x T : ℝ} (hT : 1 + |x| ≤ T) :
    |airyIntegral x T - airyLimit x| ≤ 6 / T ^ 2 := by
  have hTend : Tendsto (fun R : ℝ => |airyIntegral x T - airyIntegral x R|)
      atTop (𝓝 (|airyIntegral x T - airyLimit x|)) := by
    have h : Tendsto (fun R : ℝ => airyIntegral x T - airyIntegral x R)
        atTop (𝓝 (airyIntegral x T - airyLimit x)) :=
      tendsto_const_nhds.sub (airyLimit_tendsto x)
    exact (continuous_abs.tendsto _).comp h
  have hev : ∀ᶠ R in atTop, |airyIntegral x T - airyIntegral x R| ≤ 6 / T ^ 2 := by
    filter_upwards [eventually_ge_atTop T] with R hR
    have hcontPhase : Continuous (fun t : ℝ => Real.cos (airyPhase x t)) := by
      unfold airyPhase
      exact Real.continuous_cos.comp
        (((continuous_id.pow 3).div_const 3).add (continuous_const.mul continuous_id))
    have hΔ : airyIntegral x R - airyIntegral x T = airyTail x T R := by
      unfold airyIntegral airyTail
      exact intervalIntegral.integral_interval_sub_left (b := R) (c := T)
        (hcontPhase.intervalIntegrable 0 R) (hcontPhase.intervalIntegrable 0 T)
    have hneg : airyIntegral x T - airyIntegral x R = -airyTail x T R := by linarith
    rw [hneg, abs_neg]
    exact airyTail_abs_le hT hR
  exact le_of_tendsto hTend hev

/-- **Symmetric tail bound.** For `T ≥ 1 + |x|`, the symmetric truncated
integral is within `12/T²` of `2 * airyLimit x`; the bound is twice the
one-sided `6/T²` because the interval has two tails. -/
theorem airySymmetricIntegral_error_le {x T : ℝ} (hT : 1 + |x| ≤ T) :
    |(∫ t in -T..T, cos (airyPhase x t)) - 2 * airyLimit x| ≤ 12 / T ^ 2 := by
  have hcont : Continuous (fun t : ℝ => cos (airyPhase x t)) := by
    unfold airyPhase
    exact Real.continuous_cos.comp
      (((continuous_id.pow 3).div_const 3).add (continuous_const.mul continuous_id))
  have heven : ∀ t : ℝ, cos (airyPhase x (-t)) = cos (airyPhase x t) := by
    intro t
    have h : airyPhase x (-t) = -airyPhase x t := by
      unfold airyPhase
      ring
    rw [h, Real.cos_neg]
  have hcomp0 : ∫ t in -T..0, cos (airyPhase x (-t)) = ∫ t in 0..T, cos (airyPhase x t) := by
    have h := intervalIntegral.integral_comp_neg (a := (-T : ℝ)) (b := (0 : ℝ))
      (f := fun t => cos (airyPhase x t))
    simpa using h
  have hcongr : ∫ t in -T..0, cos (airyPhase x (-t))
      = ∫ t in -T..0, cos (airyPhase x t) := by
    apply intervalIntegral.integral_congr
    intro t _
    exact heven t
  have hhalf : ∫ t in -T..0, cos (airyPhase x t) = ∫ t in 0..T, cos (airyPhase x t) := by
    rw [← hcongr]
    exact hcomp0
  have htwo : ∫ t in -T..T, cos (airyPhase x t)
      = 2 * ∫ t in 0..T, cos (airyPhase x t) := by
    rw [← intervalIntegral.integral_add_adjacent_intervals (μ := volume)
      (a := -T) (b := 0) (c := T) (f := fun t => cos (airyPhase x t))
      (hcont.intervalIntegrable (-T) 0) (hcont.intervalIntegrable 0 T)]
    rw [hhalf]
    ring
  rw [htwo]
  have h1' : |(∫ t in 0..T, cos (airyPhase x t)) - airyLimit x| ≤ 6 / T ^ 2 :=
    airyIntegral_sub_airyLimit_abs_le (x := x) (T := T) hT
  have hmul : 2 * (∫ t in 0..T, cos (airyPhase x t)) - 2 * airyLimit x
      = 2 * ((∫ t in 0..T, cos (airyPhase x t)) - airyLimit x) := by ring
  rw [hmul, abs_mul]
  have h2 : |(2 : ℝ)| = 2 := by norm_num
  rw [h2]
  have h12 : (12 : ℝ) / T ^ 2 = 2 * (6 / T ^ 2) := by ring
  rw [h12]
  linarith [h1']

end Caustics
