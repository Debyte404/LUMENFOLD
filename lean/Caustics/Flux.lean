import Mathlib

/-!
# Band-local flux conservation (paper: Lemma `lem:flux`)

In the band `B` each pixel's corrected value is `I i = m i * b i * k*`, where
`m i = min(Ḡ i, κ)` is the capped smoothed base, `b i` the profile, and
`k* = (∑ G) / (∑ m b)` (paper eq. `eq:kstar`). Without the outer `1.35 κ` clip,
the band's total equals the geometric band's total. With the clip it need
not: `clip_breaks_flux` is a one-pixel instance at the shipped `κ = 6`.
-/

namespace Caustics

open Finset

/-- **Lemma `lem:flux`.** Band-local flux is conserved when no ceiling is
applied. -/
theorem band_flux_conserved {ι : Type*} (B : Finset ι) (G m b : ι → ℝ)
    (h : ∑ i ∈ B, m i * b i ≠ 0) :
    ∑ i ∈ B, m i * b i * ((∑ j ∈ B, G j) / ∑ j ∈ B, m j * b j) = ∑ i ∈ B, G i := by
  rw [← Finset.sum_mul]
  field_simp

/-- The shipped construction clips at `1.35 κ`. One pixel with geometric flux
`10`, base·profile `1` and `κ = 6` comes out as `8.1`, not `10`: the clip
breaks the equality of `band_flux_conserved` (paper text after Lemma
`lem:flux`; EVIDENCE 61 measures how often this happens). -/
theorem clip_breaks_flux :
    ∃ G mb κ : ℝ, 0 < κ ∧ mb ≠ 0 ∧ min (mb * (G / mb)) (1.35 * κ) ≠ G :=
  ⟨10, 1, 6, by norm_num, by norm_num, by norm_num⟩

end Caustics
