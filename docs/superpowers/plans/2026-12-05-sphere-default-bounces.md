# Sphere re-test, addon sun default, internal reflections

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans
> (inline execution). Steps use checkbox (`- [ ]`) syntax.

Written and committed 2026-12-05 BEFORE any run below. Criteria are fixed
here. A miss is recorded, not tuned. Fresh seeds are used throughout, so no
run below reuses data that informed this plan (EVIDENCE 55 did).

---

### Task 2: Sphere re-test with a noise-referenced criterion

EVIDENCE 55 showed that a fixed r threshold at 7.4 mm cannot be met even by
truth against truth. The new criterion compares each estimator against what an
exact tracer achieves at the SAME hit budget.

**Runs (fresh seeds):** T = `audit/sphere_truth.py --seed 101` (n_side 4096).
R = referee `--seed 202`. B = bake, compare `--seed 303`. For each X in {R, B},
T'_X = truth at an independent seed (102 for R, 103 for B) with n_side chosen so
its in-frame hits are within 10% of X's in-frame hits.

**Pass, per X vs T:**
* energy ratio in [0.85, 1.18];
* at every band k in {4, 8, 16} texels: r(X, T) >= 0.9 * r(T'_X, T);
* bright-core centroid (power-weighted over texels >= 50% of peak) within
  1 texel of T's.

Both R and B must pass for the sphere verdict to be PASS.

- [ ] add `--seed` to `audit/referee_dragon.py` and `audit/compare_referee.py`
      (defaults unchanged: 20261117)
- [ ] add the ceiling and criterion to `audit/compare_sphere.py` (`--truth`,
      `--ceiling-R`, `--ceiling-B`)
- [ ] run; record in EVIDENCE 56

### Task 3: Addon sun-disk sampling as the default

EVIDENCE 54: per-ray disk sampling is the more faithful mode (r 0.960 vs 0.836
at 11.5 mm). The remaining question is cost.

**Measure:** `_bake_field` on `out/dragon_clean.blend` at the addon's DEFAULT
resolution and ray multiplier, the bake's own AUTO frame, BVHTREE. Three runs
per mode, alternating order; report the median wall time.

**Switch the default iff:** median(per-ray) <= 1.25 x median(default), AND
`tools/test_addon_mesh.py` still reports 0 failures after the switch (50/50 PASS
before it). Otherwise the default stays, and the cost is recorded.

- [ ] `audit/time_sun_modes.py`; run; decide by the rule above
- [ ] if switching: `mesh_sun_jitter` default True; tests; EVIDENCE 57

### Task 4: How much do internal reflections matter?

Both tracers stop after two interfaces (entry, exit; TIR dropped; reflected
power lost). This task MEASURES what that omits. It does not change the
product.

**Method:** a `--max-interfaces K` option, default 2 (unchanged behaviour and
RNG stream), in `audit/sphere_truth.py` and `audit/referee_dragon.py`. At each
interface the path reflects with probability R_Fresnel and otherwise transmits
(TIR always reflects), with the weight unchanged (an unbiased estimator of the
full Fresnel tree). A path is binned when it reaches the receiver plane from
air, and is dropped after K interfaces. Compare K = 2 vs K = 16 at the same seed
and budget, on the sphere (truth) and the dragon (referee, 512^2, sub 8).

**Material iff** (either scene): power landing in-frame via paths with more
than 2 interfaces is >= 5% of the K=16 in-frame power, OR
r(K=16, K=2) < 0.95 at the middle band (8 texels). Material means a separate
plan is opened to add bounces to the bake. Not material means the
two-interface limit is recorded as bounded by the measured numbers.

Accounting note, fixed in advance: under K=2 with Fresnel weights, the
reflected fraction is discarded. Under the stochastic K=16 estimator a
2-interface path carries full weight with probability T1*T2. So the expected
2-interface in-frame power is identical in both, and "extra" power is exactly
the >2-interface paths.

- [ ] implement; verify K=2 reproduces the previous field exactly (sphere truth
      bit-identical at the same seed)
- [ ] run sphere and dragon; record in EVIDENCE 58; update CRITIQUE
