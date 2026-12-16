import Caustics.ScaleLaw

/-!
# The paper's heuristic fringe-reference constants, with rigorous arithmetic bounds

Every bound below is proved from Mathlib's rigorous enclosure of `π`
(`3.141592 < π < 3.141593`) and elementary bounds on `sin`, `cos` and `tan`.
No floating point is involved.

Inputs: `λ = 550 nm`, the old cubic-projection value `c = 0.08115 m` (a
heuristic reference input, not a derived 2-D fold strength; EVIDENCE 86.1),
pixel `312.5 µm` (`320 mm / 1024`), solar angular diameter `0.53°`. The Airy
first-zero position `2.3381` is a cited constant, not derived here. The solar
blur is the radius at `0.2 m`, equivalently the diameter at `0.1 m`. These
theorems check the arithmetic conditional on `c`; they do not validate the
geometric identification of `c`.
-/

namespace Caustics

open Real

/-- `d³ = λ² c / (8 π²)`. -/
theorem fringeScale_cube {lam c : ℝ} (hl : 0 < lam) (hc : 0 < c) :
    fringeScale lam c ^ 3 = lam ^ 2 * c / (8 * π ^ 2) := by
  rw [fringeScale_eq (c := c) hl, div_pow, mul_pow, mul_pow]
  have e1 : (lam ^ (2 / 3 : ℝ)) ^ 3 = lam ^ 2 := by
    rw [← Real.rpow_natCast, ← Real.rpow_mul hl.le]; norm_num
  have e2 : (c ^ (1 / 3 : ℝ)) ^ 3 = c := by
    rw [← Real.rpow_natCast, ← Real.rpow_mul hc.le]; norm_num
  have e3 : (π ^ (2 / 3 : ℝ)) ^ 3 = π ^ 2 := by
    rw [← Real.rpow_natCast, ← Real.rpow_mul Real.pi_pos.le]; norm_num
  rw [e1, e2, e3]
  ring

/-- The scene's heuristic reference width (conditional on the old `c` input). -/
noncomputable def dScene : ℝ := fringeScale 550e-9 0.08115

lemma dScene_pos : 0 < dScene := by
  rw [dScene, fringeScale_eq (c := (0.08115 : ℝ)) (by norm_num)]
  have : (0 : ℝ) < π ^ (2 / 3 : ℝ) := by positivity
  positivity

lemma dScene_cube : dScene ^ 3 = (550e-9 : ℝ) ^ 2 * 0.08115 / (8 * π ^ 2) :=
  fringeScale_cube (by norm_num) (by norm_num)

/-- **Heuristic reference width: `6.7744 µm < d < 6.7745 µm`.** It rounds to
6.77 µm given the old input `c = 0.08115 m`; it is not a derived physical
fringe prediction (EVIDENCE 86.1). -/
theorem dScene_bounds : (6.7744e-6 : ℝ) < dScene ∧ dScene < 6.7745e-6 := by
  have hπ1 := Real.pi_gt_d6
  have hπ2 := Real.pi_lt_d6
  have hd := dScene_pos
  have hc := dScene_cube
  have hπsq_lo : (3.141592 : ℝ) ^ 2 < π ^ 2 := by nlinarith
  have hπsq_hi : π ^ 2 < (3.141593 : ℝ) ^ 2 := by nlinarith
  have hπ2pos : (0 : ℝ) < π ^ 2 := by positivity
  constructor
  · -- (6.7744e-6)^3 < d^3
    have h : (6.7744e-6 : ℝ) ^ 3 < dScene ^ 3 := by
      rw [hc, lt_div_iff₀ (by positivity)]
      calc (6.7744e-6 : ℝ) ^ 3 * (8 * π ^ 2)
          < (6.7744e-6 : ℝ) ^ 3 * (8 * 3.141593 ^ 2) := by
            have : (0 : ℝ) < (6.7744e-6 : ℝ) ^ 3 := by norm_num
            nlinarith
        _ < (550e-9 : ℝ) ^ 2 * 0.08115 := by norm_num
    exact lt_of_pow_lt_pow_left₀ 3 hd.le h
  · have h : dScene ^ 3 < (6.7745e-6 : ℝ) ^ 3 := by
      rw [hc, div_lt_iff₀ (by positivity)]
      calc (550e-9 : ℝ) ^ 2 * 0.08115
          < (6.7745e-6 : ℝ) ^ 3 * (8 * 3.141592 ^ 2) := by norm_num
        _ < (6.7745e-6 : ℝ) ^ 3 * (8 * π ^ 2) := by
            have : (0 : ℝ) < (6.7745e-6 : ℝ) ^ 3 := by norm_num
            nlinarith
    exact lt_of_pow_lt_pow_left₀ 3 (by norm_num) h

/-- **First Airy zero on the receiver: `15.83 µm < 2.3381 d < 15.84 µm`**
(paper: 15.84 µm; `2.3381` is the cited first zero of `Ai(-u)`). -/
theorem first_zero_bounds : (15.83e-6 : ℝ) < 2.3381 * dScene ∧ 2.3381 * dScene < 15.84e-6 := by
  obtain ⟨h1, h2⟩ := dScene_bounds
  constructor <;> nlinarith

/-- **Pixel to fringe ratio at `1024²` over `320 mm`: `46 < 312.5 µm / d < 47`**
(paper: about 46×). -/
theorem pixel_ratio_bounds : (46 : ℝ) < 312.5e-6 / dScene ∧ 312.5e-6 / dScene < 47 := by
  obtain ⟨h1, h2⟩ := dScene_bounds
  have hd := dScene_pos
  constructor
  · rw [lt_div_iff₀ hd]; nlinarith
  · rw [div_lt_iff₀ hd]; nlinarith

/-- Half the solar angular diameter, `0.265°`, in radians. -/
noncomputable def sunHalfAngle : ℝ := 0.265 * π / 180

lemma sunHalfAngle_bounds : (0.0046251 : ℝ) < sunHalfAngle ∧ sunHalfAngle < 0.0046252 := by
  have hπ1 := Real.pi_gt_d6
  have hπ2 := Real.pi_lt_d6
  unfold sunHalfAngle
  constructor <;> nlinarith

/-- Solar blur radius at `0.2 m` (equivalently diameter at `0.1 m`). -/
noncomputable def sunBlur : ℝ := 0.2 * tan sunHalfAngle

/-- **Solar blur: `925.0 µm < blur < 925.1 µm`** (paper: about 925 µm). -/
theorem sunBlur_bounds : (925.0e-6 : ℝ) < sunBlur ∧ sunBlur < 925.1e-6 := by
  obtain ⟨hx1, hx2⟩ := sunHalfAngle_bounds
  set x := sunHalfAngle with hx
  have hx0 : 0 < x := by linarith
  have hxpi : x < π / 2 := by have := Real.pi_gt_d6; linarith
  unfold sunBlur
  rw [← hx]
  constructor
  · have := Real.lt_tan hx0 hxpi
    nlinarith
  · -- tan x = sin x / cos x ≤ x / (1 - x²/2)
    have hs : sin x ≤ x := Real.sin_le hx0.le
    have hc : 1 - x ^ 2 / 2 ≤ cos x := Real.one_sub_sq_div_two_le_cos
    have hcpos : 0 < 1 - x ^ 2 / 2 := by nlinarith
    have hcos : 0 < cos x := lt_of_lt_of_le hcpos hc
    rw [Real.tan_eq_sin_div_cos]
    have htan : sin x / cos x ≤ x / (1 - x ^ 2 / 2) := by
      rw [div_le_div_iff₀ hcos hcpos]
      have : 0 ≤ sin x := Real.sin_nonneg_of_nonneg_of_le_pi hx0.le (by linarith)
      nlinarith
    have hub : x / (1 - x ^ 2 / 2) < 0.0046253 := by
      rw [div_lt_iff₀ hcpos]; nlinarith
    nlinarith

/-- **Solar blur over heuristic reference width: `136 < blur / d < 137`**
(paper: about 136× the heuristic reference width). -/
theorem sunBlur_ratio_bounds : (136 : ℝ) < sunBlur / dScene ∧ sunBlur / dScene < 137 := by
  obtain ⟨b1, b2⟩ := sunBlur_bounds
  obtain ⟨d1, d2⟩ := dScene_bounds
  have hd := dScene_pos
  constructor
  · rw [lt_div_iff₀ hd]; nlinarith
  · rw [div_lt_iff₀ hd]; nlinarith

/-- The value an earlier draft reported, `(λ² / (2c))^{1/3}`, is about
`123.1 µm`, and is **not** the reference width: it exceeds `d` by more than 18×
(the dimensional error the paper withdraws). -/
theorem withdrawn_value_not_fringeScale :
    18 * dScene < ((550e-9 : ℝ) ^ 2 / (2 * 0.08115)) ^ (1 / 3 : ℝ) := by
  obtain ⟨_, d2⟩ := dScene_bounds
  have hpos : (0 : ℝ) < (550e-9 : ℝ) ^ 2 / (2 * 0.08115) := by norm_num
  have hw : (123e-6 : ℝ) < ((550e-9 : ℝ) ^ 2 / (2 * 0.08115)) ^ (1 / 3 : ℝ) := by
    have h3 : ((((550e-9 : ℝ) ^ 2 / (2 * 0.08115)) ^ (1 / 3 : ℝ)) ^ 3)
        = (550e-9 : ℝ) ^ 2 / (2 * 0.08115) := by
      rw [← Real.rpow_natCast, ← Real.rpow_mul hpos.le]; norm_num
    have hlt : (123e-6 : ℝ) ^ 3 < (((550e-9 : ℝ) ^ 2 / (2 * 0.08115)) ^ (1 / 3 : ℝ)) ^ 3 := by
      rw [h3]; norm_num
    exact lt_of_pow_lt_pow_left₀ 3 (by positivity) hlt
  nlinarith

end Caustics
