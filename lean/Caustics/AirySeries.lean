import Mathlib

/-!
# The Airy solution by power series

Paper: Prop. `prop:foldnormal` uses `Ai`. This file builds the *even* solution
of `y'' = x·y` as a power series: `∑' j, c_j x^{3j}` with `c₀ = 1` and
`c_{j+1} = c_j / ((3j+3)(3j+2))`, the solution with `y(0) = 1`, `y'(0) = 0`,
convergent for every real `x`.

**This series is not `Ai`.** The Airy function is the linear combination
`Ai = Ai(0)·y_even + Ai'(0)·y_odd` of this solution and the odd solution
(`y(0) = 0`, `y'(0) = 1`), with the standard constants
`Ai(0) = 3^{-2/3}/Γ(2/3)` and `Ai'(0) = -3^{-1/3}/Γ(1/3)` cited from the
literature. The odd solution and those constants are not formalised here, and
the identification of `Ai` with the cosine integral in `AiryDef.lean` is open.
The differential equation for this even solution is proved here; identifying
it with `Ai` (via the odd solution and the constants) and transferring the ODE
to `Ai` remain open.

Proved here:
* the coefficient recursion (`airyCoeff_succ`) and positivity,
* `airyCoeff_le_inv_factorial_sq`: `c_j ≤ 1/(j!)²`,
* `airySeries_summable`: absolute convergence at every real `x`, by comparison
  with Mathlib's `Real.summable_pow_div_factorial`,
* termwise differentiation once (`airyFun_hasDeriv`) and twice
  (`airyFunDeriv_hasDerivAt`) on every bounded interval, with explicit
  summable majorants,
* `airyFun_ode`: the second-derivative series identity
  `∑ g''_j(x) = x·airyFun x`, and the packaged ODE
  `airyFun_second_deriv : HasDerivAt airyFunDeriv (x·airyFun x) x`.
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

/-- `3 * j ≤ 3 ^ j` over `ℝ`. -/
lemma three_mul_le_pow (j : ℕ) : 3 * (j : ℝ) ≤ 3 ^ j := by
  have h : ∀ n : ℕ, (n : ℝ) + 1 ≤ 3 ^ n := by
    intro n
    induction n with
    | zero => norm_num
    | succ n ih =>
      have h1 : (1 : ℝ) ≤ 3 ^ n := one_le_pow₀ (by norm_num)
      have hP : (0 : ℝ) ≤ 3 ^ n := by positivity
      rw [Nat.cast_succ, pow_succ]
      linarith [ih, h1, hP]
  cases j with
  | zero => norm_num
  | succ n =>
    have hle := h n
    rw [Nat.cast_succ, pow_succ]
    calc 3 * ((n : ℝ) + 1) = ((n : ℝ) + 1) * 3 := by ring
      _ ≤ 3 ^ n * 3 := mul_le_mul_of_nonneg_right hle (by norm_num)

/-- `R ^ (3j-1) ≤ (max (R³) 1) ^ j`. -/
lemma Rpow_three_mul_sub_one_le (R : ℝ) (hR : 0 ≤ R) (j : ℕ) :
    R ^ (3 * j - 1) ≤ (max (R ^ 3) 1) ^ j := by
  rcases Nat.eq_zero_or_pos j with rfl | hj
  · simp
  · rcases le_total R 1 with hle | hle
    · calc R ^ (3 * j - 1) ≤ 1 := pow_le_one₀ hR hle
        _ ≤ (max (R ^ 3) 1) ^ j := one_le_pow₀ (le_max_right _ _)
    · calc R ^ (3 * j - 1) ≤ R ^ (3 * j) :=
          pow_le_pow_right₀ hle (Nat.sub_le _ _)
        _ = (R ^ 3) ^ j := by rw [pow_mul]
        _ ≤ (max (R ^ 3) 1) ^ j :=
          pow_le_pow_left₀ (by positivity) (le_max_left _ _) j

/-- The derivative series term. -/
noncomputable def airyDerivTerm (j : ℕ) (y : ℝ) : ℝ :=
  airyCoeff j * (((3 * j : ℕ) : ℝ) * y ^ (3 * j - 1))

/-- The summable majorant on `|y| ≤ R`. -/
noncomputable def airyDerivMaj (R : ℝ) (j : ℕ) : ℝ :=
  (3 * max (R ^ 3) 1) ^ j / (j ! : ℝ)

theorem airyDerivMaj_summable (R : ℝ) :
    Summable (fun j => airyDerivMaj R j) :=
  Real.summable_pow_div_factorial _

/-- Per-term bound: `|g'_j(y)| ≤ M^j/j!` on `|y| ≤ R`. -/
lemma airyDerivTerm_abs_le (R y : ℝ) (hR : 0 ≤ R) (hy : |y| ≤ R) (j : ℕ) :
    |airyDerivTerm j y| ≤ airyDerivMaj R j := by
  have hcast : ((3 * j : ℕ) : ℝ) = 3 * (j : ℝ) := by
    rw [Nat.cast_mul, Nat.cast_ofNat]
  have hpos : (0 : ℝ) < (j ! : ℝ) := by
    exact_mod_cast Nat.factorial_pos j
  have hcore : (3 : ℝ) * j * R ^ (3 * j - 1) ≤ (3 * max (R ^ 3) 1) ^ j := by
    have ha := three_mul_le_pow j
    have hb := Rpow_three_mul_sub_one_le R hR j
    have hnn1 : (0 : ℝ) ≤ 3 ^ j := by positivity
    have hnn2 : (0 : ℝ) ≤ (max (R ^ 3) 1) ^ j := by positivity
    calc (3 : ℝ) * j * R ^ (3 * j - 1)
        = (3 * j) * R ^ (3 * j - 1) := by ring
      _ ≤ 3 ^ j * (max (R ^ 3) 1) ^ j := mul_le_mul ha hb (by positivity) (by positivity)
      _ = (3 * max (R ^ 3) 1) ^ j := by rw [mul_pow]
  have hRj : |y| ^ (3 * j - 1) ≤ R ^ (3 * j - 1) :=
    pow_le_pow_left₀ (abs_nonneg _) hy _
  have hbound : airyCoeff j * ((3 * j : ℕ) : ℝ) * |y| ^ (3 * j - 1)
      ≤ ((3 * max (R ^ 3) 1) ^ j) / (j ! : ℝ) := by
    have hcast : ((3 * j : ℕ) : ℝ) = 3 * (j : ℝ) := by
      rw [Nat.cast_mul, Nat.cast_ofNat]
    rw [hcast]
    have h3 := airyCoeff_le_inv_factorial_sq j
    have hRj : |y| ^ (3 * j - 1) ≤ R ^ (3 * j - 1) :=
      pow_le_pow_left₀ (abs_nonneg _) hy _
    have hX0 : (0 : ℝ) ≤ 3 * (j : ℝ) := by positivity
    have h1 : airyCoeff j * (3 * (j : ℝ))
        ≤ (1 / (j ! : ℝ) ^ 2) * (3 * (j : ℝ)) :=
      mul_le_mul_of_nonneg_right h3 hX0
    have hJ : (1 : ℝ) ≤ (j ! : ℝ) := by
      exact_mod_cast Nat.one_le_iff_ne_zero.mpr (Nat.factorial_ne_zero j)
    have hYnn : (0 : ℝ) ≤ |y| ^ (3 * j - 1) := pow_nonneg (abs_nonneg _) _
    have hBnn : (0 : ℝ) ≤ (1 / (j ! : ℝ) ^ 2) * (3 * (j : ℝ)) := by
      apply mul_nonneg _ hX0
      exact div_nonneg zero_le_one (pow_nonneg (Nat.cast_nonneg _) 2)
    have m1 : airyCoeff j * (3 * (j : ℝ)) * |y| ^ (3 * j - 1)
        ≤ ((1 / (j ! : ℝ) ^ 2) * (3 * (j : ℝ))) * |y| ^ (3 * j - 1) :=
      mul_le_mul_of_nonneg_right h1 hYnn
    have m2 : ((1 / (j ! : ℝ) ^ 2) * (3 * (j : ℝ))) * |y| ^ (3 * j - 1)
        ≤ ((1 / (j ! : ℝ) ^ 2) * (3 * (j : ℝ))) * R ^ (3 * j - 1) :=
      mul_le_mul_of_nonneg_left hRj hBnn
    have h6 : ((1 / (j ! : ℝ) ^ 2) * (3 * (j : ℝ))) * R ^ (3 * j - 1)
        ≤ ((3 * max (R ^ 3) 1) ^ j) / (j ! : ℝ) := by
      have hstep : (3 : ℝ) * (j : ℝ) * R ^ (3 * j - 1) * (j ! : ℝ)
          ≤ ((3 * max (R ^ 3) 1) ^ j) * (j ! : ℝ) :=
        mul_le_mul_of_nonneg_right hcore (Nat.cast_nonneg _)
      have hJ2 : (j ! : ℝ) ≤ ((j ! : ℝ)) ^ 2 := by
        nlinarith [hJ, sq_nonneg ((j ! : ℝ) - 1)]
      have hstep2 : ((3 * max (R ^ 3) 1) ^ j) * (j ! : ℝ)
          ≤ ((3 * max (R ^ 3) 1) ^ j) * ((j ! : ℝ) ^ 2) := by
        apply mul_le_mul_of_nonneg_left hJ2 _
        have hM0 : (0 : ℝ) ≤ (3 * max (R ^ 3) 1) ^ j :=
          pow_nonneg (mul_nonneg (by norm_num) (le_trans zero_le_one (le_max_right _ _))) _
        exact hM0
      have hfin : (3 : ℝ) * (j : ℝ) * R ^ (3 * j - 1) * (j ! : ℝ)
          ≤ ((3 * max (R ^ 3) 1) ^ j) * ((j ! : ℝ) ^ 2) :=
        le_trans hstep hstep2
      have hpos2 : (0 : ℝ) < (j ! : ℝ) ^ 2 := pow_pos hpos 2
      rw [show (1 / (j ! : ℝ) ^ 2) * ((3 : ℝ) * (j : ℝ)) * R ^ (3 * j - 1)
          = ((3 : ℝ) * (j : ℝ) * R ^ (3 * j - 1)) / ((j ! : ℝ) ^ 2) by ring,
        div_le_div_iff₀ hpos2 hpos]
      exact hfin
    calc airyCoeff j * (3 * (j : ℝ)) * |y| ^ (3 * j - 1)
        ≤ ((1 / (j ! : ℝ) ^ 2) * (3 * (j : ℝ))) * |y| ^ (3 * j - 1) := m1
      _ ≤ ((1 / (j ! : ℝ) ^ 2) * (3 * (j : ℝ))) * R ^ (3 * j - 1) := m2
      _ ≤ ((3 * max (R ^ 3) 1) ^ j) / (j ! : ℝ) := h6
  unfold airyDerivTerm airyDerivMaj
  rw [abs_mul, abs_mul, abs_of_nonneg (airyCoeff_nonneg j),
    abs_of_nonneg (Nat.cast_nonneg _), abs_pow]
  linear_combination hbound

/-- Each series term is differentiable, with the expected derivative. -/
lemma airyTerm_hasDerivAt (j : ℕ) (y : ℝ) :
    HasDerivAt (fun z => airyCoeff j * z ^ (3 * j)) (airyDerivTerm j y) y :=
  (hasDerivAt_pow (3 * j) y).const_mul (airyCoeff j)

/-- The series differentiates termwise on every bounded interval, hence the
sum is differentiable with the termwise derivative. -/
theorem airyFun_hasDeriv (x : ℝ) :
    HasDerivAt airyFun (∑' j, airyDerivTerm j x) x := by
  have hR : (0 : ℝ) ≤ |x| + 1 := by positivity
  have hmem0a : -(|x| + 1) < (0 : ℝ) := by linarith [abs_nonneg x]
  have hmem0b : (0 : ℝ) < |x| + 1 := by linarith [abs_nonneg x]
  have hmem0 : (0 : ℝ) ∈ Set.Ioo (-(|x| + 1)) (|x| + 1) := Set.mem_Ioo.mpr (And.intro hmem0a hmem0b)
  have hmemxa : -(|x| + 1) < x := by linarith [neg_abs_le x]
  have hmemxb : x < |x| + 1 := by linarith [le_abs_self x]
  have hmemx : x ∈ Set.Ioo (-(|x| + 1)) (|x| + 1) := Set.mem_Ioo.mpr (And.intro hmemxa hmemxb)
  have hg0 : Summable (fun n => airyCoeff n * (0 : ℝ) ^ (3 * n)) := by
    refine Summable.of_nonneg_of_le (f := fun j => airyDerivMaj (|x| + 1) j) (fun n => ?_) ?_ (airyDerivMaj_summable (|x| + 1))
    · exact mul_nonneg (airyCoeff_nonneg _) (pow_nonneg (le_refl (0 : ℝ)) _)
    · intro n
      rcases Nat.eq_zero_or_pos n with rfl | hn
      · simp [airyCoeff, airyDerivMaj]
      · have h0 : (0 : ℝ) ^ (3 * n) = 0 := zero_pow (by omega)
        rw [h0, mul_zero]
        exact div_nonneg (pow_nonneg (mul_nonneg (by norm_num) (le_trans zero_le_one (le_max_right _ _))) _) (Nat.cast_nonneg _)
  have key := hasDerivAt_tsum_of_isPreconnected
    (u := fun j => airyDerivMaj (|x| + 1) j)
    (t := Set.Ioo (-(|x| + 1)) (|x| + 1)) (y₀ := (0 : ℝ))
    (g := fun n y => airyCoeff n * y ^ (3 * n))
    (g' := fun n y => airyDerivTerm n y)
    (airyDerivMaj_summable _)
    isOpen_Ioo isPreconnected_Ioo
    (fun n y _ => airyTerm_hasDerivAt n y)
    (fun n y hy => by
      rw [Real.norm_eq_abs]
      have hy' : |y| ≤ |x| + 1 := by
        rw [Set.mem_Ioo] at hy
        exact abs_le.mpr ⟨le_of_lt hy.1, le_of_lt hy.2⟩
      exact airyDerivTerm_abs_le _ _ hR hy' n)
    hmem0
    hg0
    hmemx
  exact key


/-- The second-derivative series term, stated in the exact shape produced by
the `hasDerivAt_pow` + `const_mul` chain so the per-term derivative is
definitional. -/
noncomputable def airySecondTerm (j : ℕ) (y : ℝ) : ℝ :=
  airyCoeff j * (((3 * j : ℕ) : ℝ) *
    (((3 * j - 1 : ℕ) : ℝ) * y ^ (((3 * j - 1 : ℕ) - 1 : ℕ))))

lemma airyDerivTerm_hasDerivAt (j : ℕ) (y : ℝ) :
    HasDerivAt (fun z => airyDerivTerm j z) (airySecondTerm j y) y :=
  ((hasDerivAt_pow ((3 * j - 1 : ℕ)) y).const_mul ((3 * j : ℕ) : ℝ)).const_mul (airyCoeff j)

lemma airySecondTerm_abs_le (B y : ℝ) (hB : 0 ≤ B) (hy : |y| ≤ B) (j : ℕ) :
    |airySecondTerm j y| ≤ ((9 * max (B ^ 3) 1) ^ j) / (j ! : ℝ) := by
  have hJ : (1 : ℝ) ≤ (j ! : ℝ) := by
    exact_mod_cast Nat.one_le_iff_ne_zero.mpr (Nat.factorial_ne_zero j)
  have hpos : (0 : ℝ) < (j ! : ℝ) := by positivity
  have h3j : ((3 * j : ℕ) : ℝ) ≤ (3 : ℝ) ^ j := by
    rw [Nat.cast_mul, Nat.cast_ofNat]
    exact three_mul_le_pow j
  have h31j : ((3 * j - 1 : ℕ) : ℝ) ≤ (3 : ℝ) ^ j := by
    have h4 : ((3 * j - 1 : ℕ) : ℝ) ≤ ((3 * j : ℕ) : ℝ) := Nat.cast_le.2 (Nat.sub_le _ _)
    have h5 : ((3 * j : ℕ) : ℝ) ≤ (3 : ℝ) ^ j := by
      rw [Nat.cast_mul, Nat.cast_ofNat]
      exact three_mul_le_pow j
    exact le_trans h4 h5
  have hRj : |y| ^ (((3 * j - 1 : ℕ) - 1 : ℕ)) ≤ (max (B ^ 3) 1) ^ j := by
    rcases le_total B 1 with hle | hle
    · calc |y| ^ (((3 * j - 1 : ℕ) - 1 : ℕ)) ≤ (B : ℝ) ^ (((3 * j - 1 : ℕ) - 1 : ℕ)) :=
          pow_le_pow_left₀ (abs_nonneg _) hy _
        _ ≤ 1 := pow_le_one₀ hB hle
        _ ≤ (max (B ^ 3) 1) ^ j := one_le_pow₀ (le_max_right _ _)
    · calc |y| ^ (((3 * j - 1 : ℕ) - 1 : ℕ)) ≤ (B : ℝ) ^ (((3 * j - 1 : ℕ) - 1 : ℕ)) :=
          pow_le_pow_left₀ (abs_nonneg _) hy _
        _ ≤ (B : ℝ) ^ (3 * j) := pow_le_pow_right₀ hle (by omega)
        _ = (B ^ 3) ^ j := by rw [pow_mul]
        _ ≤ (max (B ^ 3) 1) ^ j := pow_le_pow_left₀ (by positivity) (le_max_left _ _) j
  have hMpos : (0 : ℝ) ≤ max (B ^ 3) 1 :=
    le_trans (by norm_num : (0 : ℝ) ≤ 1) (le_max_right (B ^ 3) (1 : ℝ))
  have h93 : ((3 * j : ℕ) : ℝ) * (((3 * j - 1 : ℕ) : ℝ) * (max (B ^ 3) 1) ^ j)
      ≤ (9 : ℝ) ^ j * (max (B ^ 3) 1) ^ j := by
    have hpair : ((3 * j : ℕ) : ℝ) * ((3 * j - 1 : ℕ) : ℝ) ≤ (9 : ℝ) ^ j := by
      have h9j : (9 : ℝ) ^ j = (3 : ℝ) ^ j * (3 : ℝ) ^ j := by
        have h9c : (9 : ℝ) = (3 : ℝ) ^ 2 := by norm_num
        calc (9 : ℝ) ^ j = ((3 : ℝ) ^ 2) ^ j := by rw [h9c]
          _ = (3 : ℝ) ^ (2 * j) := by rw [pow_mul]
          _ = (3 : ℝ) ^ (j + j) := by rw [Nat.two_mul]
          _ = (3 : ℝ) ^ j * (3 : ℝ) ^ j := by rw [pow_add]
      have hprod := mul_le_mul h3j h31j (Nat.cast_nonneg _)
        (pow_nonneg (by norm_num : (0 : ℝ) ≤ 3) j)
      exact le_trans hprod (le_of_eq h9j.symm)
    calc ((3 * j : ℕ) : ℝ) * (((3 * j - 1 : ℕ) : ℝ) * (max (B ^ 3) 1) ^ j)
        = ((3 * j : ℕ) : ℝ) * ((3 * j - 1 : ℕ) : ℝ) * (max (B ^ 3) 1) ^ j := by ring
      _ ≤ (9 : ℝ) ^ j * (max (B ^ 3) 1) ^ j :=
          mul_le_mul hpair (le_refl _) (pow_nonneg hMpos j)
            (pow_nonneg (by norm_num : (0 : ℝ) ≤ 9) j)
  have h1 : airyCoeff j ≤ 1 / (j ! : ℝ) ^ 2 := airyCoeff_le_inv_factorial_sq j
  have h2 : 1 / (j ! : ℝ) ^ 2 ≤ 1 / (j ! : ℝ) := by
    have hJ2 : (j ! : ℝ) ≤ (j ! : ℝ) ^ 2 := by nlinarith [hJ]
    exact one_div_le_one_div_of_le hpos hJ2
  have h3 : 1 / (j ! : ℝ) ≤ 1 := by
    field_simp
    linarith [hJ]
  have hKj : airyCoeff j * (j ! : ℝ) ≤ 1 := by
    calc airyCoeff j * (j ! : ℝ)
        ≤ 1 / (j ! : ℝ) * (j ! : ℝ) := mul_le_mul_of_nonneg_right
          (le_trans h1 h2) (Nat.cast_nonneg _)
      _ = 1 := div_mul_cancel₀ (1 : ℝ) hpos.ne'
  have hPr : ((3 * j : ℕ) : ℝ) * (((3 * j - 1 : ℕ) : ℝ) * |y| ^ (((3 * j - 1 : ℕ) - 1 : ℕ)))
      ≤ (9 : ℝ) ^ j * (max (B ^ 3) 1) ^ j := by
    calc ((3 * j : ℕ) : ℝ) * (((3 * j - 1 : ℕ) : ℝ) * |y| ^ (((3 * j - 1 : ℕ) - 1 : ℕ)))
        = ((3 * j : ℕ) : ℝ) * ((3 * j - 1 : ℕ) : ℝ) * |y| ^ (((3 * j - 1 : ℕ) - 1 : ℕ)) := by
          ring
      _ ≤ ((3 * j : ℕ) : ℝ) * ((3 * j - 1 : ℕ) : ℝ) * (max (B ^ 3) 1) ^ j :=
          mul_le_mul_of_nonneg_left hRj (by positivity)
      _ = ((3 * j : ℕ) : ℝ) * (((3 * j - 1 : ℕ) : ℝ) * (max (B ^ 3) 1) ^ j) := by ring
      _ ≤ (9 : ℝ) ^ j * (max (B ^ 3) 1) ^ j := h93
  have hp3 : (0 : ℝ) ≤ ((3 * j : ℕ) : ℝ) *
      (((3 * j - 1 : ℕ) : ℝ) * |y| ^ (((3 * j - 1 : ℕ) - 1 : ℕ))) := by positivity
  have hQ0 : (0 : ℝ) ≤ (9 : ℝ) ^ j * (max (B ^ 3) 1) ^ j :=
    mul_nonneg (pow_nonneg (by norm_num : (0 : ℝ) ≤ 9) j) (pow_nonneg hMpos j)
  unfold airySecondTerm
  rw [abs_mul, abs_mul, abs_mul, abs_of_nonneg (airyCoeff_nonneg j),
    abs_of_nonneg (Nat.cast_nonneg _), abs_of_nonneg (Nat.cast_nonneg _), abs_pow]
  calc airyCoeff j * (((3 * j : ℕ) : ℝ) * (((3 * j - 1 : ℕ) : ℝ) * |y| ^ (((3 * j - 1 : ℕ) - 1 : ℕ))))
      ≤ (1 / (j ! : ℝ)) * (((3 * j : ℕ) : ℝ) * (((3 * j - 1 : ℕ) : ℝ) * |y| ^ (((3 * j - 1 : ℕ) - 1 : ℕ)))) :=
        mul_le_mul_of_nonneg_right (le_trans h1 h2) hp3
    _ ≤ (1 / (j ! : ℝ)) * ((9 : ℝ) ^ j * (max (B ^ 3) 1) ^ j) :=
        mul_le_mul_of_nonneg_left hPr (div_nonneg zero_le_one (le_of_lt hpos))
    _ = ((9 * max (B ^ 3) 1) ^ j) / (j ! : ℝ) := by
        rw [div_mul_eq_mul_div, one_mul, mul_pow]

/-- The derivative of the Airy series, as an everywhere-convergent series. -/
noncomputable def airyFunDeriv (x : ℝ) : ℝ := ∑' j : ℕ, airyDerivTerm j x

theorem airySecondTerm_summable (x : ℝ) :
    Summable (fun j : ℕ => |airySecondTerm j x|) := by
  have hx : |x| ≤ |x| + 1 := by
    have h1 : (1 : ℝ) ≤ |x| + 1 := by linarith [abs_nonneg x]
    linarith
  refine Summable.of_nonneg_of_le (fun j => abs_nonneg _) ?_
    (Real.summable_pow_div_factorial ((9 * max ((|x| + 1) ^ 3) 1)))
  intro j
  exact airySecondTerm_abs_le (|x| + 1) x (by positivity) hx j

theorem airyFunDeriv_hasDerivAt (x : ℝ) :
    HasDerivAt airyFunDeriv (∑' j : ℕ, airySecondTerm j x) x := by
  have hx : |x| ≤ |x| + 1 := by
    have h1 : (1 : ℝ) ≤ |x| + 1 := by linarith [abs_nonneg x]
    linarith
  have hmem0 : (0 : ℝ) ∈ Set.Ioo (-(|x| + 1)) (|x| + 1) := by
    rw [Set.mem_Ioo]
    exact ⟨by linarith [abs_nonneg x], by linarith [abs_nonneg x]⟩
  have hmemx : x ∈ Set.Ioo (-(|x| + 1)) (|x| + 1) := by
    rw [Set.mem_Ioo]
    exact ⟨by linarith [neg_abs_le x], by linarith [le_abs_self x]⟩
  have hg0 : Summable (fun n => airyDerivTerm n (0 : ℝ)) := by
    have hz : ∀ n : ℕ, airyDerivTerm n (0 : ℝ) = 0 := by
      intro n
      by_cases hn : n = 0
      · subst hn
        simp [airyDerivTerm]
      · unfold airyDerivTerm
        have hzp : (0 : ℝ) ^ ((3 * n - 1 : ℕ)) = 0 := zero_pow (by omega)
        rw [hzp, mul_zero, mul_zero]
    rw [funext hz]
    exact summable_zero
  exact hasDerivAt_tsum_of_isPreconnected
    (u := fun j => ((9 * max ((|x| + 1) ^ 3) 1) ^ j) / (j ! : ℝ))
    (t := Set.Ioo (-(|x| + 1)) (|x| + 1)) (y₀ := (0 : ℝ))
    (g := fun n y => airyDerivTerm n y)
    (g' := fun n y => airySecondTerm n y)
    (Real.summable_pow_div_factorial ((9 * max ((|x| + 1) ^ 3) 1)))
    isOpen_Ioo isPreconnected_Ioo
    (fun n y _ => airyDerivTerm_hasDerivAt n y)
    (fun n y hy => by
      rw [Real.norm_eq_abs]
      have hy' : |y| ≤ |x| + 1 := by
        rw [Set.mem_Ioo] at hy
        exact abs_le.mpr ⟨le_of_lt hy.1, le_of_lt hy.2⟩
      exact airySecondTerm_abs_le (|x| + 1) _ (by positivity) hy' n)
    hmem0 hg0 hmemx

/-- **The ODE for the Airy series: `y'' = x·y`**, as the coefficient identity
`∑ g''_j(x) = x·airyFun x`. The reindexing uses the coefficient recursion: the
`(j+1)`-st second-derivative term is `c_{j+1}·(3j+3)(3j+2)·x^{3j+1} = c_j·x^{3j+1}`. -/
theorem airyFun_ode (x : ℝ) : ∑' j : ℕ, airySecondTerm j x = x * airyFun x := by
  have hrec : ∀ i : ℕ, airySecondTerm (i + 1) x = airyCoeff i * x ^ (3 * i + 1) := by
    intro i
    unfold airySecondTerm
    have hc3 : (((3 * (i + 1) : ℕ)) : ℝ) = ((3 * i + 3) : ℝ) := by
      push_cast; ring
    have hc2 : (((3 * (i + 1) - 1 : ℕ)) : ℝ) = ((3 * i + 2) : ℝ) := by
      rw [Nat.cast_sub (by omega), Nat.cast_one]
      push_cast; ring
    have hn1 : (3 * (i + 1) - 1 - 1 : ℕ) = 3 * i + 1 := by omega
    rw [airyCoeff_succ, hc3, hc2, hn1]
    field_simp
  have h0 : airySecondTerm 0 x = 0 := by
    unfold airySecondTerm
    simp
  have habs : Summable (fun j : ℕ => airySecondTerm j x) :=
    (airySecondTerm_summable x).of_abs
  have hsum := habs.tsum_eq_zero_add
  rw [hsum, h0, zero_add]
  have hcongr : (fun n : ℕ => airySecondTerm (n + 1) x)
      = (fun n : ℕ => airyCoeff n * x ^ (3 * n + 1)) := by
    funext n
    exact hrec n
  have habs' : Summable (fun j : ℕ => airyCoeff j * x ^ (3 * j)) :=
    (airySeries_summable x).of_abs
  rw [hcongr]
  rw [airyFun]
  have hpt : (fun n : ℕ => airyCoeff n * x ^ (3 * n + 1))
      = (fun n : ℕ => x * (airyCoeff n * x ^ (3 * n))) := by
    funext n
    rw [pow_succ']
    ring
  rw [hpt]
  rw [Summable.tsum_mul_left x habs']

/-- The derivative series is the derivative of `airyFun`. -/
theorem airyFun_hasDeriv_eq (x : ℝ) : HasDerivAt airyFun (airyFunDeriv x) x := by
  simpa [airyFunDeriv] using airyFun_hasDeriv x

/-- **The ODE `y'' = x·y`, packaged.** The derivative series is differentiable
with derivative `x * airyFun x`; combined with `airyFun_hasDeriv_eq` this is
`airyFun'' = x·airyFun`. -/
theorem airyFun_second_deriv (x : ℝ) : HasDerivAt airyFunDeriv (x * airyFun x) x := by
  simpa [airyFun_ode x] using airyFunDeriv_hasDerivAt x

end Caustics
