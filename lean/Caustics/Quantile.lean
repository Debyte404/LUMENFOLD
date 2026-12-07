import Mathlib

/-!
# Fixed-quantile detectors cannot converge (paper: Lemma `lem:quantiledetector`)

Discrete form. A detector that flags the `⌈p n⌉` smallest values of a field
sampled at `n` points flags a fraction at least `p` of the receiver at every
resolution `n`. A neighbourhood of a curve must have area tending to `0` under
refinement, so the flagged set cannot converge to the fold curve.
-/

namespace Caustics

open Filter Topology

/-- The fraction of `n` samples flagged by a fixed-quantile detector at level `p`. -/
noncomputable def flaggedFraction (p : ℝ) (n : ℕ) : ℝ := (⌈p * n⌉₊ : ℝ) / n

/-- At every resolution, the flagged fraction is at least `p`. -/
theorem flaggedFraction_ge (p : ℝ) {n : ℕ} (hn : 0 < n) : p ≤ flaggedFraction p n := by
  unfold flaggedFraction
  have hn' : (0 : ℝ) < n := by exact_mod_cast hn
  rw [le_div_iff₀ hn']
  exact Nat.le_ceil _

/-- **Lemma `lem:quantiledetector`.** The flagged fraction does not tend to `0`,
so the flagged set cannot contract to a measure-zero curve. -/
theorem flaggedFraction_not_tendsto_zero {p : ℝ} (hp : 0 < p) :
    ¬ Tendsto (flaggedFraction p) atTop (𝓝 0) := by
  intro h
  have hev : ∀ᶠ n in atTop, flaggedFraction p n < p :=
    h.eventually (gt_mem_nhds hp)
  obtain ⟨N, hN⟩ := eventually_atTop.1 hev
  have h1 := hN (N + 1) (Nat.le_succ N)
  have h2 := flaggedFraction_ge p (Nat.succ_pos N)
  linarith

end Caustics
