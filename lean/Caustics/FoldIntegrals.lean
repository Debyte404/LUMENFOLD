import Mathlib

/-!
# The fold's density, its integral, and kernel smoothing at the fold

Paper: Lemma `lem:diverge` (the density step), Corollary `cor:integrable`,
Lemma `lem:notl1` (its averaged-tail integral), Corollary `cor:norm`, and Lemma
`lem:kdebias` (the scaling step).

The normal form `H(u, v) = (u, v²)` itself (Whitney) is cited, not proved here.
What is proved is everything the paper derives from it: the density
`1 / (2 √b)` is what the substitution `b = v²` produces, it is unbounded at
`b = 0⁺`, it nevertheless has finite integral `√W` over `(0, W)`, and the
averaged Airy tail grows exactly as the geometric tail does.
-/

namespace Caustics

open Real intervalIntegral Filter Topology Set MeasureTheory

/-- The fold density in normal coordinates (paper eq. `eq:folddensity`). -/
noncomputable def foldDensity (b : ℝ) : ℝ := 1 / (2 * √b)

lemma foldDensity_eq_rpow {b : ℝ} (hb : 0 ≤ b) :
    foldDensity b = (1 / 2) * b ^ (-(1 / 2 : ℝ)) := by
  unfold foldDensity
  rw [Real.rpow_neg hb, ← Real.sqrt_eq_rpow]
  rcases hb.eq_or_lt with h | h
  · subst h; simp
  · field_simp

/-- **Lemma `lem:diverge`, density step.** The fold density is unbounded at the
fold: it tends to `+∞` as `b → 0⁺`. -/
theorem foldDensity_tendsto_atTop :
    Tendsto foldDensity (𝓝[>] 0) atTop := by
  have h2 : Tendsto (fun b : ℝ => 2 * √b) (𝓝[>] 0) (𝓝[>] 0) := by
    refine tendsto_nhdsWithin_iff.2 ⟨?_, ?_⟩
    · have : Tendsto (fun b : ℝ => 2 * √b) (𝓝 0) (𝓝 (2 * √0)) :=
        (continuous_const.mul Real.continuous_sqrt).tendsto 0
      simpa using this.mono_left nhdsWithin_le_nhds
    · filter_upwards [self_mem_nhdsWithin] with b hb
      have : 0 < √b := Real.sqrt_pos.2 hb
      show 0 < 2 * √b
      linarith
  have := tendsto_inv_nhdsGT_zero.comp h2
  refine this.congr' ?_
  filter_upwards with b
  simp [foldDensity, Function.comp]

/-- **Lemma `lem:diverge`, push-forward step.** Under the fold normal form
`v ↦ b = v²`, integrating a continuous test function against length in `v`
equals integrating it against the density `1/(2√b)` in `b`. This is the
substitution that yields eq. `eq:folddensity`, stated on `[ε, s]` with `ε > 0`
(the density is read off for `b > 0`). -/
theorem pushforward_density {φ : ℝ → ℝ} (hφ : Continuous φ) {ε s : ℝ} (hε : 0 < ε)
    (hεs : ε ≤ s) :
    ∫ v in ε..s, φ (v ^ 2) = ∫ b in ε ^ 2..s ^ 2, φ b * foldDensity b := by
  have hderiv : ∀ x ∈ Set.uIcc ε s, HasDerivAt (fun v : ℝ => v ^ 2) (2 * x) x := by
    intro x _
    simpa using hasDerivAt_pow 2 x
  have hcont' : ContinuousOn (fun x : ℝ => 2 * x) (Set.uIcc ε s) :=
    (continuous_const.mul continuous_id).continuousOn
  have himage : (fun v : ℝ => v ^ 2) '' Set.uIcc ε s ⊆ Set.Ioi 0 := by
    rintro _ ⟨x, hx, rfl⟩
    rw [Set.uIcc_of_le hεs] at hx
    exact pow_pos (hε.trans_le hx.1) 2
  have hg : ContinuousOn (fun b => φ b * foldDensity b) ((fun v : ℝ => v ^ 2) '' Set.uIcc ε s) := by
    refine (hφ.continuousOn.mul ?_).mono himage
    refine ContinuousOn.div continuousOn_const
      ((continuous_const.mul Real.continuous_sqrt).continuousOn) ?_
    intro b hb
    have : 0 < √b := Real.sqrt_pos.2 hb
    show 2 * √b ≠ 0
    exact mul_ne_zero two_ne_zero this.ne'
  rw [← intervalIntegral.integral_comp_mul_deriv' hderiv hcont' hg]
  refine intervalIntegral.integral_congr fun v hv => ?_
  rw [Set.uIcc_of_le hεs] at hv
  have hv0 : 0 < v := hε.trans_le hv.1
  simp only [Function.comp, foldDensity]
  rw [Real.sqrt_sq hv0.le]
  field_simp

/-- `∫ₐᵇ 1/(2√x) dx = √b - √a` for `0 ≤ a ≤ b`. -/
theorem integral_foldDensity {a b : ℝ} (ha : 0 ≤ a) (hab : a ≤ b) :
    ∫ x in a..b, foldDensity x = √b - √a := by
  have hb : 0 ≤ b := ha.trans hab
  have hcongr : ∫ x in a..b, foldDensity x = ∫ x in a..b, (1 / 2) * x ^ (-(1 / 2 : ℝ)) := by
    refine intervalIntegral.integral_congr fun x hx => ?_
    have hx0 : 0 ≤ x := by
      rw [Set.uIcc_of_le hab] at hx
      exact ha.trans hx.1
    exact foldDensity_eq_rpow hx0
  rw [hcongr, intervalIntegral.integral_const_mul,
    integral_rpow (Or.inl (by norm_num : (-1 : ℝ) < -(1 / 2)))]
  rw [Real.sqrt_eq_rpow, Real.sqrt_eq_rpow]
  norm_num
  ring

/-- **Corollary `cor:integrable`.** The band's flux is finite:
`∫₀ᵂ 1/(2√b) db = √W`. -/
theorem band_flux_finite {W : ℝ} (hW : 0 ≤ W) : ∫ b in (0 : ℝ)..W, foldDensity b = √W := by
  rw [integral_foldDensity le_rfl hW]
  simp

/-- **Lemma `lem:notl1`, averaged part.** With the mean tail intensity
`1/(2π√u)` (the average of the cited Airy asymptotic over its phase), the
integral over `(1, L)` is `(√L - 1)/π`. -/
theorem averaged_airy_tail {L : ℝ} (hL : 1 ≤ L) :
    ∫ u in (1 : ℝ)..L, 1 / (2 * π * √u) = (√L - 1) / π := by
  have h : ∫ u in (1 : ℝ)..L, 1 / (2 * π * √u) = ∫ u in (1 : ℝ)..L, π⁻¹ * foldDensity u := by
    refine intervalIntegral.integral_congr fun u _ => ?_
    simp only [foldDensity]
    field_simp
  rw [h, intervalIntegral.integral_const_mul, integral_foldDensity zero_le_one hL]
  simp
  ring

/-- The averaged tail is unbounded: no global normalisation constant exists. -/
theorem averaged_airy_tail_unbounded (M : ℝ) :
    ∃ L : ℝ, 1 ≤ L ∧ M < ∫ u in (1 : ℝ)..L, 1 / (2 * π * √u) := by
  set L := (π * (|M| + 1) + 1) ^ 2 with hLdef
  have hπ : 0 < π := Real.pi_pos
  have hbase : 1 ≤ π * (|M| + 1) + 1 := by
    have : 0 ≤ π * (|M| + 1) := by positivity
    linarith
  have hL1 : 1 ≤ L := by nlinarith
  refine ⟨L, hL1, ?_⟩
  rw [averaged_airy_tail hL1, hLdef, Real.sqrt_sq (by linarith)]
  rw [show (π * (|M| + 1) + 1 - 1) / π = |M| + 1 by rw [add_sub_cancel_right]; field_simp]
  linarith [le_abs_self M]

/-- **Corollary `cor:norm`, correspondence.** The averaged wave tail and the
geometric tail grow by the same `√L` law: the wave tail is `1/π` times the
geometric band flux, up to the constant from the lower limit. -/
theorem tail_correspondence {L : ℝ} (hL : 1 ≤ L) :
    ∫ u in (1 : ℝ)..L, 1 / (2 * π * √u) = ((∫ b in (0 : ℝ)..L, foldDensity b) - 1) / π := by
  rw [averaged_airy_tail hL, band_flux_finite (by linarith)]

/-- **Lemma `lem:kdebias`, scaling step.** At the fold, the kernel-smoothed
density with bandwidth `h` equals `C h^{-1/2}` times a kernel constant. Every
integral here is a Bochner integral; the identity needs no integrability
assumption on `K`. -/
theorem kernel_at_fold (C h : ℝ) (hh : 0 < h) (K : ℝ → ℝ) :
    ∫ b in (0 : ℝ)..h, C * b ^ (-(1 / 2 : ℝ)) * (1 / h) * K (-(b / h))
      = C * h ^ (-(1 / 2 : ℝ)) * ∫ s in (0 : ℝ)..1, s ^ (-(1 / 2 : ℝ)) * K (-s) := by
  set f : ℝ → ℝ := fun b => C * b ^ (-(1 / 2 : ℝ)) * (1 / h) * K (-(b / h)) with hf
  have hsub : ∫ s in (0 : ℝ)..1, f (h * s) = h⁻¹ * ∫ b in (0 : ℝ)..h, f b := by
    rw [intervalIntegral.integral_comp_mul_left f hh.ne']
    simp [smul_eq_mul]
  have hpt : ∫ s in (0 : ℝ)..1, f (h * s)
      = ∫ s in (0 : ℝ)..1, h⁻¹ * (C * h ^ (-(1 / 2 : ℝ)) * (s ^ (-(1 / 2 : ℝ)) * K (-s))) := by
    refine intervalIntegral.integral_congr fun s hs => ?_
    have hs0 : 0 ≤ s := by
      rw [Set.uIcc_of_le zero_le_one] at hs
      exact hs.1
    simp only [hf]
    rw [Real.mul_rpow hh.le hs0, show h * s / h = s by field_simp]
    ring
  have key : ∫ b in (0 : ℝ)..h, f b
      = h * ∫ s in (0 : ℝ)..1, h⁻¹ * (C * h ^ (-(1 / 2 : ℝ)) * (s ^ (-(1 / 2 : ℝ)) * K (-s))) := by
    rw [← hpt, hsub]
    field_simp
  rw [key, intervalIntegral.integral_const_mul, intervalIntegral.integral_const_mul]
  field_simp

end Caustics
