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

Not formalised, and stated as cited in the paper: Whitney's normal form, the
Airy/Pearcey analysis itself, and every renderer or measurement number.
