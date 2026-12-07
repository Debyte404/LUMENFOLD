# Flux-per-sample splat weight

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans
> and superpowers:test-driven-development.

**Why (EVIDENCE 61-62):** the 1/|J| splat is 0.71x the truth's half-power area
(too sharp), and the unit-weight splat is 2.80x (too broad). Removing the band
plateau then over-concentrates the field (62). The wall is sampled uniformly in
(phi, z), so each sample stands for a constant wall area dA. The flux it
carries is E * cos(theta_in) * dA, with cos(theta_in) = -d . n_out at the entry
point (back faces are already rejected by `snell`). Where it lands is set by
the ray map, so the magnification is in the sample *positions*. Weighting by
1/|J| on top of that counts magnification twice. This plan tests the textbook
estimator.

**Pre-registered 2026-12-07, before any run. Evaluation only: the shipped
default does not change.** A default switch would need the evidence chain
re-measured and would be a separate plan.

## Change

`showcase --splat-weight flux`: wgt = cos(theta_in) per sample. The dA and E
constants cancel in the mean normalisation. Beer-Lambert stays as shipped.
`--splat-weight jac` (default) and `count` are unchanged.

## Tests first (`tools/test_band_norm.py`, extended)

* The default is still byte-identical to the pre-change bake.
* `flux` differs from `jac` (the flag is wired): a different SHA-256.

## Criteria (1024^2, airy 0.0015, phase 0, the section-61 truth, `--dump-gain 8`)

**P1, estimator (raw splat, `--ablate raw`):**
A50 AND A80 ratio within [0.85, 1.18], AND tiled r at 8/16/32/64 tiles each
>= the jac raw splat's r - 0.02 (the jac raw splat is re-run with the same
storage headroom).

**P2, pipeline:** flux + shipped band, and flux + U band (EVIDENCE 62), each
scored by the section-62 criteria: A50/A80 in [0.85, 1.18], plateau < 0.5%,
tiled r >= shipped's - 0.02 at every tile, no storage-max pixels. P2 passes if
either passes. U is preferred if both do.

Every number is reported, whichever way it falls. No other weight, kernel or
threshold is tried in this plan.

- [ ] tests red/green; runs; EVIDENCE 63; CRITIQUE; tools/README
