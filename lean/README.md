# lean/ : machine-checked mathematics

Lean 4 + Mathlib proofs of the paper's algebraic, combinatorial and integral
steps. The paper's Appendix "Machine-checked results" lists which theorem backs
which item; `tools/check_lean.py` is the gate (it also fails on any `sorry`).

## Build

```bat
cd lean
lake exe cache get      :: fetch prebuilt Mathlib (first time only)
lake build
cd ..
python tools/check_lean.py
```

Toolchain `leanprover/lean4:v4.37.0-rc2`, Mathlib `v4.37.0-rc2`, both pinned in
`lean-toolchain` and `lake-manifest.json`. `.lake/` is build output and is
gitignored. `lake` comes from [elan](https://github.com/leanprover/elan).

## Scope

* `Caustics/Flux.lean` — band flux conservation, and the clip that breaks it.
* `Caustics/Quantile.lean` — a fixed-quantile detector cannot converge.
* `Caustics/FoldIntegrals.lean` — fold density, its integral, the Airy-tail
  correspondence, and the kernel-smoothing scaling at the fold.
* `Caustics/ScaleLaw.lean` — canonical coordinate, the fringe scale law, and the
  fold/cusp exponents.
* `Caustics/Constants.lean` — rigorous enclosures for the paper's numbers
  (`d`, first Airy zero, pixel ratio, solar blur and its ratio), from Mathlib's
  rigorous `π` bounds.
* `Caustics/AiryDef.lean` — the Airy cosine integral: far-range bounds,
  integration by parts, the one-sided tail bound `6/T²`, the symmetric bound
  `12/T²`, Cauchy convergence, and `Ai` as `(1/π)` times the limit.
* `Caustics/AirySeries.lean` — the **even** solution of `y'' = x y`
  (`y(0)=1`, `y'(0)=0`; not `Ai` itself): coefficient recursion, absolute
  convergence, termwise first and second derivatives, and the packaged ODE.
* `Caustics/PupilToAiry.lean` — the finite-pupil reduction of
  Prop. `prop:foldnormal` to the Airy integral over the scaled pupil, and the
  vanishing of the imaginary part.

Not formalised, and stated as cited in the paper: Whitney's normal form; the
identification of `Ai` with the linear combination of the even and odd series
solutions and the constants `Ai(0)`, `Ai'(0)`; the cosine-integral ODE and its
identification with the classical `Ai`; the Airy asymptotics and its zeros; the
Pearcey closed form and values; and every renderer or measurement number.
