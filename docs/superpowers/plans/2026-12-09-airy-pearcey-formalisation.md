# Airy + Pearcey Formalisation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Prove the well-definedness backbone of the paper's cited analysis in Lean (Airy cosine-integral convergence and ODE, the exact finite-pupil Airy identity with tail bound, Pearcey convergence), and record what stays cited (Airy asymptotics/zeros/location, Pearcey closed form, Whitney) with reasons.

**Architecture:** Three new Lean modules under `lean/Caustics/` following the existing file-per-topic pattern (`Flux.lean`, `FoldIntegrals.lean`, …). Each proves statements about explicit integrals with Mathlib's `intervalIntegral` theory already used in this package. No new dependencies (Mathlib `v4.37.0-rc2` pinned). Whitney stays cited: no singularity theory exists in Mathlib and its proof is a separate research programme, recorded in the appendix.

**Tech Stack:** Lean `4.37.0-rc2`, Mathlib `v4.37.0-rc2`, `lake build`, `tools/check_lean.py` (gate), pdfLaTeX builds + `tools/check_dual_format.py`.

**Spec:** `docs/paper/sections/kinematics.tex` Prop. `prop:foldnormal` (phase eq. `eq:phase`, canonical eq. `eq:canonical`, scale law `eq:scalelaw`), cusp/Pearcey subsection (Pe(0,0) closed form), Assumption `as:fold` (Whitney). Prior plan: `docs/superpowers/plans/2026-12-07-lean-formalisation.md` (out-of-scope list this plan shrinks).

## Global Constraints

- Toolchain `leanprover/lean4:v4.37.0-rc2`, Mathlib `v4.37.0-rc2`; no new dependencies or revisions.
- Every new theorem: no `sorry`/`admit`/`axiom`; only standard axioms (`propext`, `Classical.choice`, `Quot.sound`) — enforced by `tools/check_lean.py`.
- Dual-format rule: paper edits go in shared `docs/paper/sections/*.tex` only, so both editions inherit them; no frontmatter/abstract/figure/caption changes.
- Claim rules: every quantitative claim names its EVIDENCE section; withdrawn claims stay withdrawn; no new paper numbers without a rebuilt measurement.
- One change per commit; imperative one-line commit messages; update `docs/EVIDENCE.md` (append, never rewrite) and every summary that repeats the claim (`README.md`, `docs/README.md`, `tools/README.md`, `docs/CRITIQUE.md` if a criticism is answered).
- `lean/.lake/` is gitignored build output; never commit it.

## Review Focus

- Sign conventions: the paper uses `Ai(-X)` with `X` from eq. `eq:canonical`; a flipped sign in the cosine argument proves a true theorem about the wrong function. Each integral theorem names the paper equation it implements.
- The `1/π` normalization: the paper defines `Ai(-X) = (1/π)∫₀^∞ cos(t³/3 − Xt) dt`; a missing factor compiles fine and is mathematically wrong. Pinned by test.
- Improper-integral statements must be convergence claims (`IntegrableOn` + tendsto), not formal manipulations of divergent integrals.
- New theorem names must appear in `tools/check_lean.py` `THEOREMS`, or the paper's `\leanref{}` points at nothing the gate checks.
- Constants already enclosed in `Constants.lean` (`dScene_bounds`, etc.) must not be restated with different bounds elsewhere.

---

### Task 1: Airy definition and convergence

**Files:**
- Create: `lean/Caustics/AiryDef.lean`
- Modify: `lean/Caustics.lean` (add `import Caustics.AiryDef`)
- Test: `lake build` in `lean/` + `grep -rn "sorry\|admit" lean/Caustics/AiryDef.lean` (empty)

**Interfaces:**
- Consumes: nothing new (Mathlib `intervalIntegral`, `Real.cos` bounds already used in package).
- Produces: `Caustics.airyAi : ℝ → ℝ` (def, `airyAi x = (1/π) * ∫ t in 0..∞, cos (t³/3 − x*t)` as an improper integral via `tendsto` limit of `∫ t in 0..R`); `Caustics.airyAi_converges (x : ℝ) : ∃ v, Tendsto (fun R => ∫ t in 0..R, cos (t^3/3 − x*t)) atTop (𝓝 v)`; `Caustics.airyAi_real (x : ℝ) : airyAi x ∈ Set.range ((·) : ℝ → ℝ)` — i.e. stated real-valued (trivially true by typing; instead prove `airyAi` agrees with its real-part decomposition: `Caustics.airyAi_eq_cos_integral`).

- [ ] **Step 1: Write the definition plus the two theorem statements with `sorry` bodies**
- [ ] **Step 2: Run `lake build`; expected: builds (sorry is a warning-free placeholder only if the gate is not run)**
- [ ] **Step 3: Prove `airyAi_converges` via integration by parts against the cubic phase (bounded primitive `sin/(t²−x)` split at `R₀ = 1 + |x|`; near-field absolute bound, far-field Dirichlet-type estimate with Mathlib `intervalIntegral` parts)**
- [ ] **Step 4: Prove `airyAi_eq_cos_integral` (definitional unfolding + `tendsto` congruence)**
- [ ] **Step 5: Run `lake build` and the `sorry` grep; expected: build OK, grep empty**
- [ ] **Step 6: Commit** (`git add lean/Caustics/AiryDef.lean lean/Caustics.lean; git commit -m "Define the Airy cosine integral and prove its convergence"`)

### Task 2: Airy ODE

**Files:**
- Create: `lean/Caustics/AiryODE.lean`
- Modify: `lean/Caustics.lean` (add import)
- Test: `lake build` + `sorry` grep empty

**Interfaces:**
- Consumes: `Caustics.airyAi`, `Caustics.airyAi_converges` from Task 1.
- Produces: `Caustics.airyAi_hasDeriv (x : ℝ) : HasDerivAt airyAi (airyAi_deriv x) x` with helper `Caustics.airyAi_deriv (x : ℝ) : ℝ`; `Caustics.airyAi_ode (x : ℝ) : HasDerivAt airyAi_deriv (x * airyAi x) x`.

- [ ] **Step 1: Write the helper signature plus both theorem statements with `sorry` bodies**
- [ ] **Step 2: Run `lake build`; expected: builds**
- [ ] **Step 3: Prove differentiation under the integral sign on each `[0, R]` (Mathlib `HasDerivAt` integral rules as used in package) then pass `R → ∞` with the uniform tail bound from Task 1**
- [ ] **Step 4: Derive the ODE `y'' = x·y` from the differentiated cosine (`-t²·cos` split into `x·cos` plus a total derivative that vanishes at both limits)**
- [ ] **Step 5: Run `lake build` and the `sorry` grep; expected: build OK, grep empty**
- [ ] **Step 6: Commit** (`git commit -m "Prove the Airy function satisfies y'' = x y"`)

### Task 3: Finite-pupil reduction identity and tail bound

**Files:**
- Create: `lean/Caustics/PupilToAiry.lean`
- Modify: `lean/Caustics.lean` (add import)
- Test: `lake build` + `sorry` grep empty

**Interfaces:**
- Consumes: `Caustics.canonical_phase`, `Caustics.pupilScale` from `ScaleLaw.lean`; `Caustics.airyAi` from Task 1.
- Produces: `Caustics.pupil_eq_truncated_airy (k c x : ℝ) (hk : 0 < k) (hc : 0 < c) : ∫ ρ in -1..1, cos (k*(c*ρ^3/6 + x*ρ)) = pupilScale k c * ∫ t in -(1/pupilScale k c)..(1/pupilScale k c), cos (t^3/3 + canonicalX k c x * t)`; `Caustics.truncated_airy_tail (X T : ℝ) (hX : 0 < X) (hT : 0 < T) : ‖∫ t in T..∞, cos (t^3/3 + X*t)‖ ≤ 4/(X*T)` (if the provable constant differs, use it and note it in the commit message and EVIDENCE; the 4 is a target, not a claim).

> **SUPERSEDED — see addenda 5 and 7.** The substitution above is inverted
> relative to the committed `pupilScale`; the proved identity is
> `∫_{-1}^{1} cos(kΦ) = (1/pupilScale) ∫_{±pupilScale} cos(t³/3+canonicalX·t)`.
> The tail theorem actually landed as
> `Caustics.airyIntegral_sub_airyLimit_abs_le` (`6/T²`, one-sided) plus
> `Caustics.airySymmetricIntegral_error_le` (`12/T²`, symmetric); no
> `truncated_airy_tail` exists.

- [ ] **Step 1: Write both theorem statements with `sorry` bodies**
- [ ] **Step 2: Run `lake build`; expected: builds**
- [ ] **Step 3: Prove the identity by `intervalIntegral.integral_comp_mul_left` with `canonical_phase` rewriting the integrand (mirror the `kernel_at_fold` substitution pattern in `FoldIntegrals.lean`)**
- [ ] **Step 4: Prove the tail bound by one integration by parts in `t` (derivative of `t³/3 + Xt` is `t² + X ≥ X`, boundary term `≤ 1/(X·T)` each end, remainder absorbed; record final constant)**
- [ ] **Step 5: Run `lake build` and the `sorry` grep; expected: build OK, grep empty**
- [ ] **Step 6: Commit** (`git commit -m "Prove the finite-pupil Airy identity with an explicit tail bound"`)

### Task 4: Pearcey integral definition and convergence

**Files:**
- Create: `lean/Caustics/Pearcey.lean`
- Modify: `lean/Caustics.lean` (add import)
- Test: `lake build` + `sorry` grep empty

**Interfaces:**
- Consumes: Mathlib `Complex.exp`, `intervalIntegral` only.
- Produces: `Caustics.pearcery (x y : ℝ) : ℂ` (def, improper integral `∫ t, exp(i*(t^4 + x*t^2 + y*t))` over `ℝ` as a `tendsto` limit of symmetric `∫ t in -R..R`); `Caustics.pearcery_converges (x y : ℝ) : ∃ v, Tendsto (fun R => ∫ t in -R..R, Complex.exp (i*(t^4 + x*t^2 + y*t))) atTop (𝓝 v)`; `Caustics.pearcery_origin_even : ∀ t : ℝ, (fun t => Complex.exp (t^4)) t = (fun t => Complex.exp (t^4)) (-t)` — i.e. the origin integrand is even (supports the paper's real/imaginary split; the closed form `½Γ(1/4)e^{iπ/8}` stays cited: it needs sector-contour rotation absent from this plan).

- [ ] **Step 1: Write the definition plus both theorem statements with `sorry` bodies**
- [ ] **Step 2: Run `lake build`; expected: builds**
- [ ] **Step 3: Prove convergence (quartic phase: two integrations by parts give an absolutely convergent transformed integral; near-field by continuity on compacts)**
- [ ] **Step 4: Prove the evenness by `Complex.exp` of an even real argument**
- [ ] **Step 5: Run `lake build` and the `sorry` grep; expected: build OK, grep empty**
- [ ] **Step 6: Commit** (`git commit -m "Define the Pearcey integral and prove its convergence"`)

### Task 5: Gate, paper, and records

**Files:**
- Modify: `tools/check_lean.py` (`THEOREMS` dict: add the 8 new theorems with their paper items)
- Modify: `docs/paper/sections/kinematics.tex` (Prop. `prop:foldnormal` proof: replace the "finite pupil is immaterial" sentence with the exact identity + tail reference `\leanref{pupil_eq_truncated_airy}`, `\leanref{truncated_airy_tail}`; Ai-first-use sentence cites `\leanref{airyAi_converges}`; asymptotics paragraph cites `\leanref{airyAi_ode}`)
- Modify: `docs/paper/sections/appendix.tex` (extend Table `tab:lean` with the 8 rows; extend the out-of-scope paragraph: Airy zeros/location, stationary-phase reduction to `Ai`, Pearcey closed form, Whitney — each with one-line reason)

> **SUPERSEDED — see addendum 7.** The actual integration adds Airy rows for
> the Ai integral definition, the finite-pupil change of variables and its
> error bound; the series row was removed (the even series is not Ai). The
> signed/unnormalised details differ from the text above.
- Modify: `docs/paper/sections/verification.tex` (cusp exponent paragraph: add `\leanref` to the Pearcey convergence theorem for the integral's well-definedness)
- Modify: `docs/EVIDENCE.md` (append §66: what was proved, the tail constant actually obtained, what stays cited and why)
- Modify: `tools/README.md` (one line on the three new modules), `docs/README.md` (extend the Lean bullet), `README.md` (extend the Lean paragraph: Airy ODE + pupil identity + Pearcey convergence)
- Test: `python tools/check_lean.py` (LEAN OK, "cited in paper" count rises), `python tools/check_paper.py`, both pdfLaTeX builds (0 overfull), `tools/check_dual_format.py`, `python audit/run_audit.py`

**Interfaces:**
- Consumes: all theorems from Tasks 1–4.
- Produces: nothing downstream (terminal task).

- [ ] **Step 1: Extend `THEOREMS` and run `python tools/check_lean.py`; expected: LEAN OK with the new theorems listed**
- [ ] **Step 2: Edit the three paper sections plus appendix table; keep edits to shared body files only**
- [ ] **Step 3: Append EVIDENCE §66; update the three READMEs**
- [ ] **Step 4: Run the full gate suite (`check_paper`, both builds, `check_dual_format`, `run_audit`); expected: all exit 0, 0 overfull boxes, audit ACCEPT**
- [ ] **Step 5: Commit** (`git commit -m "Report the Airy and Pearcey formalisation in the paper"`)

### Status addendum (2026-12-09, after the first execution pass)

- [ ] Task 1 (Airy cosine integral): **PARTIAL.** Landed (d776fe9): the phase
      and derivative lemmas, `airyTail_ibp` (the exact IBP identity), the
      far-range bounds on `1/φ'` and `sin φ`, and `∫_T^R 8/t³ = 4/T² − 4/R²`.
      Blocked: the tail-bound assembly and the Cauchy/limit argument. The
      blocker is elaboration, not mathematics: `ContinuousOn.div` for the IBP
      factors drives Lean into unfolding `ℝ` to its Cauchy-completion
      representation (`{ cauchy := ... }` goals), producing normed-field
      instance mismatches and unbounded `whnf` timeouts. Five formulations
      tried; each fix spawned a new instance-unification failure. The
      unfinished proofs were reverted (nothing half-finished is committed).
- [ ] Task 1 (series route): **ATTEMPTED, NOT LANDED.** Defined `airyCoeff`
      (recursion), the zero classes, and drafted `c_j ≤ 1/(j!)²` and absolute
      convergence by comparison with `Real.summable_pow_div_factorial`
      (`xⁿ/n!` is summable) plus `Summable.of_nonneg_of_le`. Blocked on
      factorial *notation* (`j!` vs `j !` parse differently from Mathlib
      source) and cast-lemma names (`Nat.factorial_succ`; no
      `Nat.cast_factorial_succ`); each fix broke other lines, so the module
      was removed from the build rather than committed broken. Re-attempt in
      a fresh session with the file pre-seeded from a working Mathlib idiom
      (`sum Fac` style) and with `set_option maxHeartbeats` raised.
### Status addendum 2 (2026-12-10, second execution pass)

- [x] Task 1 (series route): **LANDED.** `lean/Caustics/AirySeries.lean`
      compiles; audit LEAN OK, 27 theorems. The root cause of the previous
      failure was factorial *notation*: Mathlib's docstring states `n!`
      (no space) cannot be parsed - the correct forms are `(n)!` or `n !`,
      and the notation is `scoped` (`open scoped Nat`). With that fixed,
      plus `Nat.factorial_succ` for the cast, everything went through:
      `airyCoeff_succ` (recursion), `airyCoeff_le_inv_factorial_sq`
      (`c_j <= 1/(j!)^2`), and `airySeries_summable` (absolute convergence at
      every `x`, via `Summable.of_nonneg_of_le` against
      `Real.summable_pow_div_factorial (|x|^3)`).
      `airyFun` (the series sum) is defined; still open: the ODE `y'' = x*y`
      (termwise differentiation, mirroring Mathlib's exp-series pattern),
      the normalization scalar, and the equality with the cosine integral.
- [ ] Task 1 (cosine-integral route): PARTIAL as recorded in addendum 1
      (IBP identity landed; tail-bound assembly and limit blocked on
      R-unfolding elaboration). The two routes are complementary: the series
      route is now the primary one.
- [ ] Tasks 2-5: not started (dependent on Task 1 completion).
### Status addendum 3 (2026-12-10, third execution pass)

- [x] Task 1 (series route), first derivative: **LANDED.** `airyFun_hasDeriv`
  proves the power series differentiates termwise on every bounded interval,
  via Mathlib's `hasDerivAt_tsum_of_isPreconnected` with an explicit
  summable majorant (`airyDerivMaj`). This session's friction was manual
  `mul_le_mul` chains (unification picks the wrong split) plus one
  mis-indented block; fixed by stating every intermediate with explicit
  association and adding `linear_combination` for the final assembly step.
- [ ] Task 1 (series route), remaining: the ODE `y'' = x*y` (second
  termwise derivative + reindexing with `tsum_eq_zero_add`), the
  normalization scalar, and the equality with the cosine integral.
- [ ] Task 1 (cosine-integral route): PARTIAL as recorded in addendum 1.
- [ ] Tasks 2-5: not started (dependent on Task 1).
### Status addendum 4 (2026-12-11, fourth execution pass)

- [x] Task 1 (series route), ODE: **LANDED.** `airyFun_ode` proves
  `sum_j g''_j(x) = x * airyFun x` where `g''_j` is the second-derivative
  series term; with `airyFun_hasDeriv` this is the ODE `y'' = x*y` in
  second-derivative form. Supporting lemmas: `airyDerivTerm_hasDerivAt`
  (per-term), `airySecondTerm_abs_le` (majorant
  `(9 max(B^3,1))^j/j!` on `|y| <= B`), `airySecondTerm_summable`,
  `airyFunDeriv_hasDerivAt` (termwise second derivative via
  `hasDerivAt_tsum_of_isPreconnected`), `airyFunDeriv` (the derivative
  series). Gate: 33 theorems, LEAN OK, standard axioms only; EVIDENCE §66.
  Elaboration notes recorded there (`mul_le_mul` argument order,
  `Nat.two_mul`, `le_div_iff₀`, `rw [hcongr]` for function equalities).
- [ ] Task 1 (series route), remaining: the normalization scalar
  (`Ai(0) = 3^{-2/3}/Gamma(2/3)` and the ODE's second solution/scalar
  relation) and the equality with the cosine integral.
- [ ] Task 1 (cosine-integral route): PARTIAL as recorded in addendum 1.
- [ ] Tasks 2-5: not started (dependent on Task 1).
### Status addendum 5 (2026-12-11, fifth execution pass)

- [x] Task 1 (cosine-integral route), convergence: **LANDED.** The original
  Task 1 deliverable `airyAi_converges` is now proved on the cosine-integral
  route: `airyTail_abs_le` (`|∫_T^R cos φ| ≤ 6/T²` for `T ≥ 1+|x|`),
  `airyIntegral_cauchy` (explicit ε-N via `Metric.cauchySeq_iff`),
  `airyIntegral_tendsto`, `airyLimit`, and `airyAi` with
  `airyAi_tendsto` (`Ai(-X) = (1/π)∫₀^∞ cos(t³/3 − Xt)dt` as a limit). Gate:
  38 theorems, LEAN OK, audit ACCEPT; EVIDENCE §67.
  The previous "blocked on R-unfolding" note did not reproduce: the IBP
  identity had already isolated the quotient differentiability, and the
  remaining assembly only needed `abs_sub`, `integral_mono_on`,
  `abs_integral_le_integral_abs`, and an explicit Cauchy ε-N argument.
  The only quotient-differentiability work was the `ContinuousOn.div` in
  `airyTail_ibp` and again for `airyU` and `airyU'` in `airyTail_abs_le`; no
  new R-unfolding goal appeared beyond those.
- [ ] Task 1 (cosine-integral route), ODE `Ai'' = x Ai`: **OPEN, hard.**
  Differentiating the truncated integral twice does not converge (the
  boundary term `sin φ(R)` has no limit). The route must rewrite
  `F(x) = ∫₀^∞ sin φ · 2t/(φ')² dt` (one IBP, absolutely convergent) and
  differentiate that twice under the integral; this is a larger formalisation
  and is the next Task 1 step.
- [ ] Task 1 (series route), remaining: normalisation scalar and equality
  with the cosine integral (needs the cosine-integral ODE above).
- [ ] Tasks 3, 4, 5 can proceed independently of the cosine-integral ODE
  (finite-pupil identity; Pearcey convergence; gate/paper); Task 3's tail
  bound can reuse `airyTail_abs_le`'s machinery.

**Task 3 statement correction (recorded 2026-12-11; see addendum 7 on the
commit-order caveat).**
The original plan statement
`∫_{-1}^{1} cos(k(cρ³/6+xρ)) = pupilScale · ∫_{±1/pupilScale} cos(t³/3+Xt)`
inverts the substitution relative to the committed `pupilScale = (kc/2)^{1/3}`.
The consistent change of variables is `t = pupilScale · ρ` (the same variable
that `canonical_phase` uses): the phase becomes `t³/3 + canonicalX·t` and the
Jacobian contributes `1/pupilScale`, with `t` ranging over
`[-pupilScale, pupilScale]`. The original version corresponds to
`t = ρ/pupilScale`, under which the phase is `k²c²t³/12 + ...`, not
`t³/3 + Xt`. The corrected identity is therefore
`∫_{-1}^{1} cos(k(cρ³/6+xρ)) dρ
  = (1/pupilScale) ∫_{-pupilScale}^{pupilScale} cos(t³/3 + canonicalX·t) dt`.
The Task 3 tail bound is also restated: this formalisation proves the
improper-tail bound `|airyLimit x − ∫₀^T cos φ| ≤ 6/T²` under the far-range
hypothesis `T ≥ 1 + |x|` (the regime the paper uses: `|X|` not large,
`T = pupilScale` large), rather than the plan's `4/(XT)` under `X > 0`, `T > 0`.
The constant and hypothesis change are recorded here; the commit-order caveat
is in addendum 7.

### Status addendum 6 (2026-12-11, sixth execution pass)

- [x] Task 3, finite-pupil identity: **LANDED.**
  `lean/Caustics/PupilToAiry.lean` proves `pupil_eq_truncated_airy` in the
  corrected form (see the pre-registration above): with
  `t = pupilScale·ρ`, the pupil integral equals `1/pupilScale` times the Airy
  integral over `[-pupilScale, pupilScale]`, via
  `intervalIntegral.integral_comp_mul_left` and `canonical_phase`.
  `pupilScale_pos` is added. Module imported in `Caustics.lean`.
- [x] Task 3, tail bound: **LANDED (restated).**
  `airyIntegral_sub_airyLimit_abs_le` in `AiryDef.lean`:
  `|∫₀^T cos φ − airyLimit x| ≤ 6/T²` for `T ≥ 1+|x|`. With the identity, the
  finite symmetric pupil differs from the infinite Airy integral by at most
  `12/T²` in the far range. No improper-limit definitions beyond `airyLimit`.
- [ ] Task 3, remainder: the plan's original `4/(XT)` form is superseded and
  not attempted; any stronger near-range bound would need a different estimate.
- [ ] Task 1 (cosine-integral ODE `Ai'' = x Ai`): OPEN as recorded in
  addendum 5 (the route is the once-integrated absolutely convergent form).
- [ ] Task 4 (Pearcey convergence) and Task 5 (gate/paper) not started at the
  time of this addendum; see addendum 7, which records the paper integration
  that followed.
### Status addendum 7 (2026-12-11, seventh execution pass: paper integration)

- [x] Task 5 (paper integration): **LANDED (committed in 59a18b3).** The shared
  body files now cite the Airy work:
  * `kinematics.tex`, Prop. `prop:foldnormal`: Eq. `eq:canonical` has the
    proof's sign `X = -x k^{2/3}2^{1/3}c^{-1/3}`; the proposition defines
    `T_p = (kc/2)^{1/3}` and states the regime `|X| <= T_p - 1`; the proof
    cites `pupilSinIntegral_zero` (imaginary part vanishes),
    `pupil_eq_truncated_airy` (exact change of variables),
    `airyIntegral_sub_airyLimit_abs_le` (one-sided `6/T_p²`) and
    `airySymmetricIntegral_error_le` (symmetric `12/T_p²`), giving
    `U = (2π/T_p) Ai(-X) + ε`, `|ε| <= 12/T_p³`; the peak is `X = +1.0188`
    and the oscillation period shrinks away from the fold.
  * `appendix.tex`, Table `tab:lean`: rows for the Ai integral definition and
    for Prop. `prop:foldnormal` (change of variables; finite-pupil error).
    The series row in the uncommitted draft was dropped before 59a18b3
    because the even series is not Ai. The "What is not machine-checked"
    paragraph now lists the series/Ai
    identification (even solution checked, Ai is the combination with the odd
    solution and cited constants), the cosine-integral ODE, the asymptotics
    and zeros, the stationary-phase step, the Pearcey values, and the
    renderer/measurement numbers. The stale "exponential decay" and
    "`|X|=1` is the first zero" claims were replaced by the IBP tail and
    `2.3381`; the appendix's "Why the pupil truncation does not matter"
    paragraph now carries the exact identity and the `12/T_p²` bound.
- [x] Task 5, gate and records: **LANDED.** `tools/check_lean.py` now checks
  44 theorems (31 cited in the paper), including the four new ones
  (`airyFun_hasDeriv_eq`, `airyFun_second_deriv`, `airySymmetricIntegral_error_le`,
  `pupilSinIntegral_zero`). (44/31 is the state at 59a18b3; superseded by
  addenda 8 and 9: 45/33 then 45/34.) EVIDENCE §69 records the integration and
  §70 the corrections to §66-67. README, `lean/README.md` and
  `tools/README.md` are updated in the same commit.
- **Pre-registration caveat.** The Task 3 statement correction, the proof and
  the EVIDENCE record landed in one commit; the textual order (correction
  before proof) is author-asserted, not git-timestamped. Future
  pre-registrations should be committed before the proof.
- [ ] Task 4 (Pearcey convergence): not started.
- [ ] Task 1 (cosine-integral ODE `Ai'' = x Ai`): OPEN as in addendum 5.
- [ ] Task 1 (series route), remaining: the odd solution, the constants
  `Ai(0)`, `Ai'(0)`, and the identification with the cosine integral. The
  even solution alone is not Ai.

### Status addendum 8 (2026-12-11, eighth execution pass: round-1 corrections)

- [x] Eq. 14 restored: the two new Airy displays in Prop. `prop:foldnormal`
  are unnumbered; both editions' aux files report `eq:scalelaw = 14`.
- [x] Shadow-side qualification: the paper states `I ∝ |Ai(-X)|²` on the
  illuminated side only; the appendix says the endpoint term dominates on the
  shadow side (superseded by addendum 10: quantified relative bound); the
  "normal form, not the pupil truncation" sentence is
  qualified to the checked regime `T_p ≥ 1+|X|`.
- [x] Verification measurements corrected: the tool's mirrored reference
  (`Ai(-Xc)`) now uses `Ai(Xc)` (0.1847 -> 0.0162, 0.0016 unaligned), and the
  peak-to-first-minimum search uses the lit side (0.6977 -> 0.6210 on 400
  points). EVIDENCE §71; README/CRITIQUE/verification.tex updated; historical
  §14.2/§14.3 left intact. (Addendum 9 corrects the record: the aligned
  0.0162 is a circular roll artefact, raw is 0.0016/0.0067; the 0.621 is
  finite-pupil-limited, and c=0.01 gives 0.6667.)
- [x] `airyLimit_eq_pi_mul_airyAi` bridge theorem added and cited; the gate
  now checks 45 theorems, 33 cited (superseded by addendum 10: 34 cited).
  `check_lean` descriptions relabelled; the
  axiom-regex tightening is documented in the source.
- [x] Precision: appendix `\texttt{canonicalX}`, `π Ai` wording, table caption
  (combinatorial), first-zero row, `s/w = X` convention, `\cite{airy1838}`,
  and Lean docstrings (AirySeries, PupilToAiry, AiryDef, ScaleLaw). (The
  `s/w = X` sentence was wrong and is replaced in addendum 9; the
  stationary-phase item was removed from the appendix.)
- [x] Addenda 2-5's "normalization scalar" framing is superseded: the series
  is the even solution, not Ai; see addendum 7 and EVIDENCE §70.
- [ ] Task 4 (Pearcey convergence): not started.
- [ ] Task 1 (cosine-integral ODE `Ai'' = x Ai`): OPEN as in addendum 5.
- [ ] Task 1 (series route), remaining: the odd solution, the constants
  `Ai(0)`, `Ai'(0)`, and the identification with the cosine integral.

### Status addendum 9 (2026-12-11, ninth execution pass: round-2 corrections)

- [x] Append-only record restored: EVIDENCE §69/§70 are back to their
  59a18b3 text; the edits made in 9f12157 are restated in EVIDENCE §72.
- [x] Measurement record corrected: tool A reports the raw shape error
  (0.0016 mean, 0.0067 max); the 0.0162 was a circular 2-sample roll. Tool B
  now runs at c=0.01 (T_p~39) and reports widths 3.902/4.461/4.987 um and
  exponent 0.6667; at c=1e-3 the same estimator gives 0.62098, limited by the
  finite-pupil shift of the broad peak (the lit-side minimum is stable), not
  by "discrete sampling of the first minimum". The 0.6977 window-edge value
  is withdrawn. §0.2 rows added.
- [x] Shadow side: the paper now states the relative error
  `6/(π T_p² |Ai(-X)|)`, small where `T_p²|Ai| >> 1`, lit side away from zeros
  and shadow until the exponential tail falls below the endpoint term
  (`|X| ≳ 5` for the scene). The blanket "endpoint term is the whole field"
  is removed. (Addendum 10 quantifies: <0.1 for |X|≲3.4, order unity at
  |X|≈4.5, uncontrolled for |X|≳5.)
- [x] Implementation coordinate: `u = s/w ≥ 0` is the unsigned band distance
  in the C++ path (`[0,8]`, lit branch); the Blender add-on uses a signed
  distance and a `[-4,8]` table. `u = X` only on the lit side at `w=d`; the
  wrong unconditional claim is removed. (Addendum 10 corrects the Blender
  part: the shipped `ridge_distance` is unsigned; both paths evaluate u≥0.)
- [x] Paper precision: appendix `π Ai` factor (symmetric = 2× one-sided),
  "constant standard", intro scope, oddness row label; verification.tex uses
  c=0.01/T_p~39 and 0.6667; results.tex says "the profile's exponential tail".
  (Addendum 10 adds the fixed-grid 0.652 and the self-similarity caveat.)
- [x] Lean: both `airyFun_hasDeriv_eq` and `airyFun_second_deriv` cited
  (gate 45 theorems, 34 cited); bridge proof discharges `π ≠ 0` explicitly;
  AirySeries retitled "The even Airy-type series"; ScaleLaw cited list adds
  the odd solution and the cosine-integral ODE; gate label clarified.
- [x] Summaries: README page counts 28/29, exponent 0.6667 at c=0.01 with the
  finite-pupil 0.621 at c=1e-3, counts 45/34; CRITIQUE window-edge wording;
  tools/README 45/34 and EVIDENCE 65-72.

### Status addendum 10 (2026-12-11, tenth execution pass: round-3 corrections)

- [x] Method text matches the code: `s` is the EDT of the detected band `B`
  (zero on `B`, increasing outward); the correction domain is
  `B_w = {s < 5 w_c}`; `eq:kstar`, Lemma `lem:flux` and Algorithm `alg:bake`
  sum/correct over `B_w`; outside `B_w` the geometric field is untouched.
  Removed "inwards from the non-band boundary" and "signed distance" from
  `ourway.tex`, `kinematics.tex`, `current.tex`, `discussion.tex`, and the
  notation table.
- [x] Blender: the shipped `ridge_distance` is unsigned, so the default add-on
  samples only `u>=0`; the LUT is defined on `[-4,8]` and the operator accepts
  a signed distance, but both shipped paths evaluate the illuminated branch.
  The false "Blender evaluates the shadow branch" claim is removed.
- [x] Shadow range quantified: `6/(πT_p²|Ai(-X)|)` is below 0.1 for
  `|X|≲3.4`, order unity at `|X|≈4.5`, uncontrolled for `|X|≳5`.
  (Addendum 11 adds "on the shadow side" and the reference `T_p≈77`.)
- [x] Verification: the tool now also runs a fixed physical grid (1600 points),
  giving exponent 0.652 (2.2% below 2/3), and the weak fold c=1e-3, giving
  0.621; the d-scaled grid gives 0.6667 by construction (self-similarity).
  Paper/README/CRITIQUE/§0.1 updated; `verification.tex` no longer claims
  "to printed precision" as an independent measurement. (Addendum 11: the
  0.6667 is a coordinate-scaling check; the weak fixed-grid value is 0.611;
  the 0.652 residual is the finite-pupil peak shift.)
- [x] Records: appendix `π Ai` factor wording (one-sided `πAi`, symmetric
  `2πAi`), heading "controlled in the band", caption grammar; `CLAIMS.md`
  C08/C13 updated to the current 71.3/33.9 and 1.50/0.71, 0.89/0.73 (the
  99.9/54.7 and 2.30/1.87 were withdrawn in EVIDENCE §61); tool ablation
  label; AirySeries "Proved here" lists the ODE pair; EVIDENCE §73.
- [ ] Task 4 (Pearcey convergence): not started.
- [ ] Task 1 (cosine-integral ODE `Ai'' = x Ai`): OPEN as in addendum 5.
- [ ] Task 1 (series route), remaining: the odd solution, the constants
  `Ai(0)`, `Ai'(0)`, and the identification with the cosine integral.

### Status addendum 11 (2026-12-11, eleventh execution pass: round-4 corrections)

- [x] Scale labels: the ripple clips are 0.123 mm (18x canonical), the
  shipped/colour panels 1.5 mm (220x), the sensitivity 0.02 m; 6.8 um is the
  physical scale law only. Fig. 10/12 captions, conclusion, and the appendix
  parameter table corrected; Fig. 10 footer regenerated; 12/12 figures pass.
- [x] Method/code: `verification.tex` uses `B_w`, not `B`; outside `B_w` the
  field is untouched; the ceiling paragraph is scoped (256² sensitivity
  non-binding, shipped 1024² 2.2% clipped); the 100.000% energy statement is
  "before the display ceiling"; the cost text says full-grid O(N²), with only
  the corrected area band-dependent; the add-on is removed from the method
  paragraph.
- [x] Exponent: fixed grid 1600 -> 0.652 (2.2% below), analytic Ai² control
  0.669 (0.4% above; addendum 12 corrects the sign), d-scaled 400 -> 0.6667
  (coordinate check), weak fixed 1600 -> 0.611; the analytic control is +0.4%,
  the finite-pupil shift about -2.6%, net -2.2%. Tool reordered so the fixed
  grid is primary.
- [x] Shadow: "on the shadow side" and reference `T_p≈77` added in the proof
  and appendix; `≈3.4/4.5/5`; heading "controlled away from the Airy zeros".
- [x] Records: §0.2 rows for the withdrawn shadow/Blender/0.6667 claims; C08
  top-1% masks (ours 1.62% after ties); C13 metric-major; CRITIQUE 99.9/54.7;
  tools/README EVIDENCE 65-74; `B_w` in the notation table; ablation labelled
  signed-profile control; EVIDENCE §74.
- [ ] Task 4 (Pearcey convergence): not started.
- [ ] Task 1 (cosine-integral ODE `Ai'' = x Ai`): OPEN as in addendum 5.
- [ ] Task 1 (series route), remaining: the odd solution, the constants
  `Ai(0)`, `Ai'(0)`, and the identification with the cosine integral.

### Status addendum 12 (2026-12-11, twelfth execution pass: round-5 corrections)

- [x] Fig. 10: the 0.123 mm operational width is scoped to our row; Cycles/SPPM
  are geometric references with no Airy width; footer regenerated; 12/12
  figures pass.
- [x] Analytic control: 0.669 is +0.4% above 2/3, not below; the tool prints
  signed deviations; the correction is recorded in §75; decomposition grid
  +0.4%, finite-pupil about -2.6%, net -2.2%.
- [x] 5w floor: the profile at u=5 is 0.43 (b~0.52); the floor is at the Airy
  zeros (first 2.338); 5w_c is a support choice. Kinematics/appendix corrected.
- [x] Outside B_w: wave term not applied; the global ceiling can cap geometric
  outliers (0.64% at 1024²); 2.2% native green = 0.64% ceiling + ~1.6 band;
  the energy/audit sentence is scoped to the unclipped field.
- [x] Propagation: README/CRITIQUE use 0.611 (0.617 at 3200; addendum 13
  corrects this to 0.618) and
  "coordinate-scaling"; appendix lists Fig. 11(a,b) at 1.565 um and (c,d) at
  1.5 mm; 6.8 um is the physical scene scale.
- [x] Records/tools: §73 restored; §0.2 pipes escaped/rows added; EVIDENCE §75;
  `airy_honesty_sweep` distinguishes 6.8 um physical from 0.123 mm operational;
  verify_against_photo/frame_test2/tools.README corrected; README no longer
  says the paper uses 6.8 um; CRITIQUE 1.62%; cusp caption; amplitude bound;
  "physical scene scale" wording.
- [ ] Task 4 (Pearcey convergence): not started.
- [ ] Task 1 (cosine-integral ODE `Ai'' = x Ai`): OPEN as in addendum 5.
- [ ] Task 1 (series route), remaining: the odd solution, the constants
  `Ai(0)`, `Ai'(0)`, and the identification with the cosine integral.

### Status addendum 13 (2026-12-11, thirteenth execution pass: round-6 corrections)

- [x] Global display ceiling: Algorithm 1 has a final Pass 4
  `I_i <- min(I_i, 1.35 kappa)` over all receiver pixels; the construction says
  the cap is global; outside `B_w` the wave term is not applied but the ceiling
  may cap geometric outliers (0.64% at 1024²). `showcase` is the described
  path; `caustic.cpp`'s band-only cap is not.
- [x] Bookkeeping vs audit: 100.000% is the circular band-local ratio
  (`rem:circular`); the non-circular transport audit (96.41%) is cited
  separately; the clipped field's only energy removal is the display ceiling.
- [x] 2.2% attribution: 0.64% geometric + ~1.6 pp band, not "the band rescale
  drives 2.2%".
- [x] 0.618 at 3200: the tool prints weak 1600/3200 = 0.6108/0.6179; all
  summaries use 0.611/0.618.
- [x] Profile table vs amplitude LUT: verification distinguishes the amplitude
  formula (8.118e-3 vs scipy Ai) from the squared runtime table (1.6e-2); the
  header table is 7.699e-8 and the earlier 1.6e-6 is withdrawn (addendum 14).
- [x] Scoping: README 2 px -> 0.1 px physical/2 px clip; conclusion and
  docs/README/tools README scope 0.123 mm to our row; insert_paper_figures and
  make_red_media docstrings corrected; results "three kinds of scale"; §14.5b
  supersession noted in §76.
- [ ] Task 4 (Pearcey convergence): not started.
- [ ] Task 1 (cosine-integral ODE `Ai'' = x Ai`): OPEN as in addendum 5.
- [ ] Task 1 (series route), remaining: the odd solution, the constants
  `Ai(0)`, `Ai'(0)`, and the identification with the cosine integral.

### Status addendum 14 (2026-12-11, fourteenth execution pass: round-7 corrections)

- [x] Sensitivity table: `parameter_sensitivity_study.py` now applies Pass 4
  globally (`ch = min(ch, cap*1.35)`) after the band step. Rerun: 4x peak
  5.400, RMSE 0.03445 (was 7.549/0.0000); 6x/8x unchanged. Table 6, results,
  limitations, verification, CRITIQUE corrected: 6x-8x unaltered; kappa>=6
  non-binding; at 4x band flux unchanged but the geometric core clips.
- [x] Two Airy tables: new `tools/check_airy_lut.py` parses `kAiryLUT`
  (7.699e-8 max, first min 1.800e-6 at 2.3371, interpolation 1.199e-5) and
  measures the showcase runtime amplitude (8.118e-3 amplitude, 1.576e-2
  squared; runtime first min 5.699e-8 at 2.3410). The 1.6e-6 claim is
  withdrawn; verification, CRITIQUE, README, EVIDENCE 0.1 updated.
- [x] Decimal grouping: both preambles now set `group-digits=integer`; the PDFs
  render 1.000000 and 6.7744 instead of 1.000,000 and 6.774,4.
- [x] Algorithm 1: `I <- G` added before Pass 3; the per-channel line leaves
  the cap to Pass 4; the construction names `showcase_main.cpp` as the
  benchmark bake and `caustic.cpp`/`correct_bandlocal` as the band-only parity
  path.
- [x] Bookkeeping/Fresnel/wording: receiver heading renamed bookkeeping;
  1.000000 is a ratio; 0.64% is the ceiling-alone, band-disabled green
  ablation; 65% is the green channel's power; 8.5%/91.5% are the two air-glass
  interfaces, four-interface 90.7% (9.3% loss); rem:circular reworded;
  CRITIQUE C5 points to 96.41%.
- [x] Minors: README 5w band 2 px (w_c 0.39 px); tool docstrings say showcase
  runtime formula; tools/README lists check_airy_lut and the 1600/3200 weak
  runs; EVIDENCE §0.2 rows for the 1.6e-6 and 4x-8x withdrawals.
- [x] Gates: 45/34 LEAN OK; CGF 29 pages, IEEE 30, both 0 overfull; 12/12
  figures; eq:scalelaw=14; DUAL-FORMAT OK; audit ACCEPT 14/14.
- [ ] Task 4 (Pearcey convergence): not started.
- [ ] Task 1 (cosine-integral ODE `Ai'' = x Ai`): OPEN as in addendum 5.
- [ ] Task 1 (series route), remaining: the odd solution, the constants
  `Ai(0)`, `Ai'(0)`, and the identification with the cosine integral.

### Status addendum 15 (2026-12-11, fifteenth execution pass: round-8 corrections)

Addendum 14 is superseded on three points: "kappa>=6" is a sufficient tested
setting, not the threshold (crossing 5.59); its update list omitted the 8.5%
Fresnel register row; and it said CRITIQUE was corrected when the sensitivity
sentence had not been.

- [x] 96.41% audit scope: it is internal (post-entry), 3.59% internal loss;
  abstract both editions, CRITIQUE C5, rem:circular, and verification now say
  so; two air-glass 91.5%, four-interface 90.7% (9.3% loss); EVIDENCE 0.1/0.2.
- [x] Threshold: exact crossing 5.59161; results says 5.59 exact / 6 smallest
  tested; Table 6 rows labelled kappa.
- [x] 65% green in README and CRITIQUE.
- [x] Table 4: 6x is a tail threshold; display bound 8.1x. Table 6 caption:
  256^2 fold test scene.
- [x] Provenance: 1024^2 production fields use showcase; tail/parity use the
  band-only path; sensitivity is a Python model of the same two-stage cap; the
  code caps inside the channel loop while Algorithm 1 shows Pass 4.
- [x] Removed the per-channel red/blue parenthetical (no committed tool prints
  it); green 0.64% remains.
- [x] Records/tools: check_airy_lut in the reproduction table/README; tools
  README pipes/65-77/"gain" fixed; sensitivity tool prints band flux (1.000000
  at 4x/6x/8x); parity 0.3% mean/0.48% worst; section title "against the true
  Airy function"; coarse sign check notes fine zero 2.3518; cost paragraph
  separates scipy header and Simpson runtime; EVIDENCE 78 supersedes the §77
  provenance/grid/update-list/count and the §76 path status.
- [x] Gates: 45/34 LEAN OK; CGF 29, IEEE 30, 0 overfull; 12/12; eq 14;
  DUAL-FORMAT OK; audit ACCEPT 14/14 (095756Z).
- [ ] Task 4 (Pearcey convergence): not started.
- [ ] Task 1 (cosine-integral ODE `Ai'' = x Ai`): OPEN as in addendum 5.
- [ ] Task 1 (series route), remaining: the odd solution, the constants
  `Ai(0)`, `Ai'(0)`, and the identification with the cosine integral.

### Status addendum 16 (2026-12-11, sixteenth execution pass: round-9 corrections)

Addendum 15's fine zero 2.3518 is corrected here: it was the nearest 200-point
sample, not a root. The fine-grid sign change is 2.3412.

- [x] Audit ledger: energy_audit.py now prints Fresnel / escaped / below-table /
  off-patch. At 550 nm: 1.31 + 0.54 + 1.75 = 3.59% deficit; geometric 2.3 >
  Fresnel 1.3. Abstract/verification/CRITIQUE/CLAIMS now say post-entry 96.41%
  with 1.3 Fresnel + 2.3 geometric; "dominated by Fresnel exit" withdrawn;
  §14.5b Fresnel-only superseded.
- [x] Fine zero: verify_wave_correction.py prints nearest coarse sample 2.3518
  and fine-root 2.3412; verification uses 2.3412; runtime table first min
  2.3410 (check_airy_lut).
- [x] Table labels: Table 4 header/prose "6x threshold"; caption/text call 8.1x
  the band-local display bound; kappa exact crossing 5.5916; Table 6
  "synthetic fold-test surface"; tail_study CAP comment.
- [x] Records: §79 append; §78's Table 4/6 -> tab:tail/tab:sensitivity (paper
  Tables 7/11), propagation sentence, 62.63 retraction, 65-79 range; CLAIMS
  C12; ourway fold-test/band-only labels; kinematics full four-interface path;
  removed unsourced 2.94x.
- [x] Gates: 45/34 LEAN OK; CGF 29, IEEE 30, 0 overfull; 12/12; eq 14;
  DUAL-FORMAT OK; audit ACCEPT 14/14 (103333Z).
- [ ] Task 4 (Pearcey convergence): not started.
- [ ] Task 1 (cosine-integral ODE `Ai'' = x Ai`): OPEN as in addendum 5.
- [ ] Task 1 (series route), remaining: the odd solution, the constants
  `Ai(0)`, `Ai'(0)`, and the identification with the cosine integral.

### Status addendum 17 (2026-12-11, seventeenth execution pass: round-10 corrections)

Addendum 16's audit ledger (96.41/3.59, 1.3 Fresnel + 2.3 below-table) is
wrong: the "below-table" rays cross the receiver plane before the inner wall and
land on the table. Corrected ledger 98.17% (98.16% at 450 nm), 1.83% deficit =
1.3 Fresnel + 0.5 escape, below-table 0. Addendum 15's 5.59 and 65-77 are also
superseded (5.59161; 65-79).

- [x] energy_audit.py: for P2.z<0, count the receiver-plane crossing with T1;
  subtract its T2 from Fresnel. Output 98.17/98.17/98.16, 1.30/1.29/1.31
  Fresnel + 0.54/0.54/0.53 escape.
- [x] Paper: abstracts 98.17 (1.3 Fresnel, 0.5 escape); verification 98.17/98.16,
  1.83 deficit; CRITIQUE C5, CLAIMS C12, EVIDENCE 0.1/0.2, §80; §14.5b pointer.
- [x] C9 blocker: abstract 98.2 not in EVIDENCE; changed to 98.17; audit ACCEPT.
- [x] Kinematics: render walks interfaces, audit follows post-entry path, 90.7 is
  a separate normal-incidence budget; no "used by the audit".
- [x] Labels: 5.59161; 5.10 band peak vs 7.55 global; Table 4 6x threshold /
  8.1x band-local bound; tail_study docstring/prints, tools README, §4 pointer;
  §10.1 2-3 interfaces; fine zero 2.3412; 65.4%.
- [x] Gates: 45/34 LEAN OK; CGF 29, IEEE 30, 0 overfull; 12/12; eq 14;
  DUAL-FORMAT OK; audit ACCEPT 14/14 (110753Z).
- [ ] Task 4 (Pearcey convergence): not started.
- [ ] Task 1 (cosine-integral ODE `Ai'' = x Ai`): OPEN as in addendum 5.
- [ ] Task 1 (series route), remaining: the odd solution, the constants
  `Ai(0)`, `Ai'(0)`, and the identification with the cosine integral.

### Status addendum 18 (2026-12-11, eighteenth execution pass: ground-truth truth fix)

- [x] verify_ray_map.py now counts rays crossing z=0 before the inner wall:
  395349 hits (was 388287; +1.82%); 1400^2 truth 956204 hits, A50/A80
  1.195%/3.839%.
- [x] Re-ran: accuracy 0.912/0.866/0.793/0.720 (Cycles 0.819/0.601/0.475/0.399);
  side-by-side 0.912/0.867/0.794/0.720, SPPM 0.853/0.814/0.796/0.726, Cycles
  0.823/0.607/0.481/0.404; breadth 1024 1.43/0.85, 4096 jac/full 0.68/0.70.
- [x] Propagated to both abstracts, results, conclusion, current, limitations,
  README, CRITIQUE, CLAIMS C06/C07/C13, EVIDENCE 0.1/0.2/0.3/81.
- [x] Gates: 45/34; CGF 29, IEEE 30, 0 overfull; 12/12; eq 14; DUAL-FORMAT OK;
  audit ACCEPT 14/14 (111944Z).
- [ ] Task 4 (Pearcey convergence): not started.
- [ ] Task 1 (cosine-integral ODE `Ai'' = x Ai`): OPEN as in addendum 5.
- [ ] Task 1 (series route), remaining: the odd solution, the constants
  `Ai(0)`, `Ai'(0)`, and the identification with the cosine integral.

### Status addendum 19 (2026-12-12, nineteenth execution pass: closed glass)

The open-bottom audit/truth (98.17%, 395349 hits) was reverted: a closed glass
TIRs the early rays at the bottom (73.6 deg vs 41.0 deg critical), so they are
base TIR, not table flux. This supersedes the open-bottom attempts.

- [x] Audit: 96.41% = 1.30 Fresnel + 1.76 base TIR + 0.54 escape; off-patch 0.
  `energy_audit.py` prints the closed ledger; §82.
- [x] Truth: `verify_ray_map.py` restored to `ttab > 0`; 388287 hits; accuracy
  0.917/0.721; side-by-side 0.917/0.853/0.828, 0.721/0.722; breadth 1.50/0.89,
  0.71/0.73; figures/data/colour/ensemble restored to the closed set.
- [x] Paper: abstracts/verification/results/conclusion/current/limitations/
  discussion/README/CRITIQUE/CLAIMS use 96.41/1.3/1.8/0.5 and
  0.917/0.721/1.50/0.89/0.71/0.73. Retained: kinematics path separation,
  5.59161, 6x threshold, 2.3412, tie tolerance.
- [x] Gates: 45/34; CGF 29, IEEE 30, 0 overfull; 12/12; eq 14; DUAL-FORMAT OK;
  audit ACCEPT 14/14 (125602Z).
- [ ] Task 4 (Pearcey convergence): not started.
- [ ] Task 1 (cosine-integral ODE `Ai'' = x Ai`): OPEN as in addendum 5.
- [ ] Task 1 (series route), remaining: the odd solution, the constants
  `Ai(0)`, `Ai'(0)`, and the identification with the cosine integral.

### Status addendum 20 (2026-12-12, twentieth execution pass: bottom in contact)

Final model: the glass bottom is in contact with the receiver (no air gap). The
closed-air-gap 96.41 model (addendum 19) is withdrawn; the early rays are table
flux. This restores the bottom-in-contact 98.17 numbers.

- [x] Audit: 98.17% = 1.30 Fresnel + 0.54 escape; below/off 0.
- [x] C++ trace_wavy: early rays go outer wall -> table through glass (Lg=t0,
  Lw=0); showcase rebuilt and 1024^2 field re-baked.
- [x] Truth: verify_ray_map early rays (395349); accuracy 0.911/0.866/0.793/
  0.719; side-by-side 0.912/0.853/0.823, 0.719/0.726; breadth 1.43/0.84,
  0.68/0.70; coverage 71.5; ensemble 0.910/0.688; Cycles 33.9 via
  breadth_study --cycles.
- [x] Paper/figures/data/colour regenerated; EVIDENCE 83 supersedes 82; ties/
  5.59161/kinematics retained.
- [x] Gates: 45/34; CGF 29, IEEE 30, 0 overfull; 12/12; eq 14; DUAL OK; audit
  ACCEPT 14/14 (181447Z).
- [ ] Task 4 (Pearcey convergence): not started.
- [ ] Task 1 (cosine-integral ODE Ai'' = x Ai): OPEN as in addendum 5.
- [ ] Task 1 (series route), remaining: the odd solution, the constants
  Ai(0), Ai'(0), and the identification with the cosine integral.

### Status addendum 21 (2026-12-13, style pass)

Ten sentence splits (intro/results/conclusion/appendix/verification); no
number, leanref, equation, citation, or cross-reference changed.

- [x] Corpus: words 17612->17609; sentences 786->801; mean 22.41->21.98;
  SD 12.55->11.77; >35 words 14.1%->13.4%; <10 13.6%; we 4.4/1000.
- [x] Intro mean 25.1->23.0, >35 18.2->15.0; conclusion 26.3->24.3,
  >35 24.0->18.5; results >35 17.6->16.3; verification 21.4->20.7.
- [x] Gates: 45/34; CGF 29, IEEE 30, 0 overfull; 12/12; eq 14; DUAL OK;
  audit ACCEPT 14/14 (182812Z).
- [ ] Task 4 (Pearcey convergence): not started.
- [ ] Task 1 (cosine-integral ODE Ai'' = x Ai): OPEN as in addendum 5.
- [ ] Task 1 (series route), remaining: the odd solution, the constants
  Ai(0), Ai'(0), and the identification with the cosine integral.

### Status addendum 22 (2026-12-13, style pass 2)

Three paragraph splits (verification receiver, appendix pupil truncation,
conclusion ripple media) and five sentence splits (Gaussian, hue, colour
sequence, coarse sign check, legacy baker); no number/leanref/ref changed.

- [x] Corpus: 17609->17606 words; 801->807 sentences; mean 21.98->21.82;
  SD 11.77->11.53; >35 13.4%->12.6%; <10 13.6%; we 4.4/1000.
- [x] Gates: 45/34; CGF 29, IEEE 30, 0 overfull; 12/12; eq 14; DUAL OK;
  audit ACCEPT 14/14 (191123Z).
- [ ] Task 4 (Pearcey convergence): not started.
- [ ] Task 1 (cosine-integral ODE Ai'' = x Ai): OPEN as in addendum 5.
- [ ] Task 1 (series route), remaining: the odd solution, the constants
  Ai(0), Ai'(0), and the identification with the cosine integral.
