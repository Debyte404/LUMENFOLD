# Remove the ceiling plateau from the band (evaluation behind a flag)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans
> and superpowers:test-driven-development.

**Why (EVIDENCE 61):** in the shipped 1024^2 field, 2.2% of the receiver sits
at the 1.35-kappa clip and holds 65% of the power. The band rescale kk drives
`min(sm, kappa) * profile * kk` onto the clip. Half-power area is 1.50x the
brute-force truth's.

**Pre-registered 2026-12-07, before any candidate is run.** This plan
EVALUATES fixes behind a flag. It does not change the shipped default. Every
paper figure and headline number (r = 0.917, the fringe GIFs, the peak values)
is made with the current band. A default switch would mean re-measuring that
chain and is a separate plan, opened only if a candidate passes here.

## Candidates (`showcase --band-norm shipped|U|N`; shipped = default)

* **U, uncapped band:** in the band, v = sm * profile * kk, where sm is the 5x5
  mean (no inner cap) and kk = sum(flux) / sum(sm * profile). There is no clip
  in the band, so band flux is conserved exactly. The 1.35-kappa ceiling stays
  outside the band, where it guards geometric splat outliers.
* **N, no band clip:** base = min(sm, kappa) as shipped, kk as shipped, but
  the 1.35-kappa clip is removed inside the band.

`--dump-gain g` divides the dumped field by g, so 16-bit storage (max 16)
cannot clip a candidate. The breadth metric normalises power, so g does not
affect the score.

## Tests first

* Default bit-identical: `--band-norm shipped` and no flag both produce the
  SHA-256 of the pre-change bake.
* U conserves band flux: the solver prints sum(band out) / sum(band flux in)
  per channel. It must be 1 to 1e-9 (relative) under U.

## Pass criteria (each candidate; 1024^2, airy 0.0015, phase 0, same truth)

1. A50 ratio AND A80 ratio within [0.85, 1.18] (`tools/breadth_study.py`).
2. Plateau (pixels >= max * (1 - 1e-6) on the truth grid) < 0.5% of the
   receiver.
3. Tiled correlation with the truth (the metric of
   `tools/accuracy_vs_ground_truth.py`, 8/16/32/64 tiles) >= the shipped
   field's minus 0.02 at every tile size.
4. No pixel at the storage maximum in the dump.

Both candidates are reported in full. If both pass, U is preferred (exact flux
conservation), unless N's 64-tile r is higher by more than 0.02. The 4096^2 run
(airy 0.000375) is reported as context and is not scored.

- [x] tests (red), flags, tests (green)
- [x] runs; EVIDENCE 62; CRITIQUE; tools/README
