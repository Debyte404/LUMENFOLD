# Bake: occlusion, re-entry and internal bounces

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans
> (inline execution). Steps use checkbox (`- [ ]`) syntax.

**Why (EVIDENCE 58):** on the dragon, at least 28.3% of the in-frame caustic
power travels more than two interfaces, r(K16, K2) = 0.858 at 23.1 mm, and the
two-interface bake projects exit rays through the dragon's own body. The bake
and the referee share that truncation, so the section-53 agreement does not
cover the full transport.

**Pre-registered 2026-12-06, before any code or run below.** Thresholds are
fixed and a miss is recorded.

---

### Task 1: A converged reference

Run the referee at K = 64 (`--max-interfaces 64`, 512^2, sub 8, seed 20261117,
same frame). **Converged iff** the in-frame power landing with 33-64
interfaces is < 1% of the total. If it is not converged, report it and use
K = 64 anyway, stating the residual.

**K_conv** = the smallest K such that the power with <= K interfaces is >= 99%
of the K = 64 in-frame power, read from the referee's per-interface weights.

- [ ] run; record K_conv

### Task 2: Multi-interface transport in the bake (BVH path)

**Files:** `blender_addon/caustic_injector.py` (`_make_bvh_shooter`,
`_bake_field`, new property `mesh_max_interfaces`).
* K = 2 keeps the existing code path exactly. **Regression:** the bake field at
  K = 2 is bit-identical to the pre-change bake, same seed.
* K > 2: at each interface, transmit with probability T_Fresnel (always
  reflect on TIR), else reflect; unit weight; after an exit, cast again, and a
  re-hit re-enters. External reflections (1 interface) are binned. Inside path
  length accumulates for Beer-Lambert. Path choices use their own RNG seeded
  from `jitter_seed`.
* The NUMPY accel stays two-interface. K > 2 with NUMPY is refused with a named
  error instead of silently ignored.

- [ ] implement; regression bit-identity; `tools/test_addon_mesh.py` 0 failures

### Task 3: Bake vs the converged reference

`audit/compare_referee.py --refdir dragon512k64 --ray-mult 8
--max-interfaces K_conv` (per-ray sun, seed 20261117).

**Pass (same thresholds as EVIDENCE 53):** energy ratio in [0.85, 1.18]; band
r >= 0.80 / 0.85 / 0.85 at 11.5 / 23.1 / 46.1 mm. Also report the K = 2 bake
against the same reference: the expected failure that this work exists to fix.

- [ ] add `--max-interfaces` to `audit/compare_referee.py`; run both

### Task 4: Default and audit

* **Default:** `mesh_max_interfaces` = K_conv if the bake at K_conv takes
  <= 2.0x the K = 2 time (median of 3 alternating runs at the addon defaults,
  `audit/time_sun_modes.py`-style). Otherwise the default stays 2, and the
  property is exposed and documented as the accuracy option.
* **C11:** require the verdict's referee run to have `max_interfaces >= 16`
  in `referee_stats.json`. A two-interface verdict can no longer satisfy the
  audit.

- [ ] timing rule; set default; C11 change; EVIDENCE 59; CRITIQUE; tools/README
