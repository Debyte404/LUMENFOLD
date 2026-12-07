# Machine-checked mathematics (Lean 4 + Mathlib)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans.

**Goal:** every algebraic, combinatorial and integral step in the paper's
lemmas and constants that Mathlib can express is proved in Lean. The paper
reports exactly what is machine-checked and what rests on cited literature.
"Bullet-proof" means no unproved step is presented as proved. It does not mean
everything is formalised.

**Setup:** `lean/` package in this repo. Toolchain `leanprover/lean4:v4.37.0-rc2`
and Mathlib `v4.37.0-rc2`, the versions already built in `D:\contris\warp-lean`.
Its `.lake/packages` is copied locally (gitignored); elsewhere,
`lake exe cache get` fetches the same build.

## In scope (proved, no `sorry`, standard axioms only)

| paper item | Lean statement |
|---|---|
| Lemma `lem:flux` | finite-sum identity: with I_i = m_i b_i k*, k* = sum G / sum m b, sum I = sum G (when sum m b != 0); plus a concrete instance showing the 1.35-kappa clip breaks it |
| Lemma `lem:quantiledetector` (discrete form) | flagging the ceil(p n) smallest of n values flags a fraction >= p at every resolution n, so the flagged fraction cannot tend to 0 |
| Corollary `cor:integrable` | integral over (0, W) of 1/(2 sqrt b) = sqrt W |
| Lemma `lem:diverge` (normal-form step) | 1/(2 sqrt b) -> +infinity as b -> 0+; the change of variables b = v^2 for the push-forward density on (0, sqrt W) |
| Lemma `lem:kdebias` (scaling step) | integral over (0, h) of C b^(-1/2) (1/h) K(-b/h) = C h^(-1/2) * integral over (0, 1) of s^(-1/2) K(-s), for integrable K |
| Prop. `prop:foldnormal` (canonical coordinate) | with t = (kc/2)^(1/3) rho: k(c rho^3/6 + x rho) = t^3/3 + X t, where X = x k^(2/3) 2^(1/3) c^(-1/3) |
| Eq. `eq:scalelaw` | k^(-2/3) 2^(-1/3) c^(1/3) = lambda^(2/3) c^(1/3) / (2 pi^(2/3)), with k = 2 pi / lambda |
| Corollary `cor:scaling` | d(lambda1) / d(lambda2) = (lambda1 / lambda2)^(2/3) |
| constants | 6.77 um < d(550 nm, 0.08115 m) < 6.78 um; first zero 2.3381 d in (15.83, 15.86) um (2.3381 taken as given); pixel / d in (46, 47); solar blur tan(0.265 deg) * 0.2 m in (920, 930) um and its ratio to d in (135, 138) |
| Lemma `lem:notl1` (averaged part) | integral over (1, L) of 1/(2 pi sqrt u) = (sqrt L - 1)/pi, unbounded in L; correspondence with sqrt L from `cor:integrable` |
| cusp/fold exponents | at the stationary point, (phi'')^(-1/2) = 12^(-1/2) 4^(1/3) y^(-1/3) (cusp) and is proportional to delta^(-1/4) (fold) |

## Out of scope (stated in the paper as cited, not machine-checked)

Whitney's normal form; the Airy function itself, its asymptotic expansion and
zeros (2.3381); the reduction of the pupil integral to Ai (only its change of
variables is checked); Pearcey values; anything numerical about the renderer.

## Gates

* `lake build` in `lean/` exits 0. `tools/check_lean.py` builds, fails on any
  `sorry` / `admit` / `axiom` in the sources, and prints `#print axioms` for
  every listed theorem (allowed: propext, Classical.choice, Quot.sound).
* Audit check C13 runs `tools/check_lean.py`.
* Paper: a shared appendix section "Machine-checked results" with the table
  above (theorem names), a pointer from each lemma, and the out-of-scope list.
  Both editions, all AGENTS gates.

- [ ] package + proofs
- [ ] check_lean + C13
- [ ] paper appendix, both editions; EVIDENCE; README; AGENTS command list
