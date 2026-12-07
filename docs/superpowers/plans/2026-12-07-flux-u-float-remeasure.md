# Re-measure flux + U without storage clipping

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans.

**Why (EVIDENCE 63):** flux + U missed on A50 = 0.846 (floor 0.85), and on
0.01% of pixels clipped by 16-bit storage. The storage clip is a measurement
limit, not a method property.

**Pre-registered 2026-12-07, before the run.** The measurement changes; the
method, seed and criteria do not.

* New `showcase --dump-float <path.npy>`: the field as float32 `.npy`, shape
  (N, N, 3), row 0 = +Y, no scaling and no clipping.
* Score flux + U and the shipped field from float dumps with the section-63 P2
  criteria: A50 and A80 ratio within [0.85, 1.18], plateau < 0.5%, tiled r >=
  shipped's - 0.02 at 8/16/32/64 tiles. The storage criterion is now trivially
  met and is reported as such.
* **Stated prediction:** clipping flattens peaks, so the unclipped field is at
  least as concentrated. A50 should be <= 0.846 and the verdict MISS. If the
  verdict is PASS, the default-switch plan is opened. If MISS, the flux + U
  candidate is closed as recorded, and any further estimator work needs a new
  hypothesis, not a re-measure.
* Test: a float dump of the shipped field, scaled by 1/16 and quantised, must
  equal the 16-bit PNG dump pixel-for-pixel (checks the writer's convention).

- [x] writer + test; run; EVIDENCE 64
