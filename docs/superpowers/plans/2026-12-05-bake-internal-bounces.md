# Bake: occlusion, re-entry and internal bounces

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans.
> Status: OPENED, not started. Triggered by EVIDENCE 58.

**Why:** on the dragon, at least 28.3% of the in-frame caustic power travels
more than two interfaces, and r(K16, K2) = 0.858 at 23.1 mm. The bake and the
referee share the two-interface truncation, so the section-53 agreement does
not cover the full transport.

**Scope to decide before coding:**
1. The cheapest correct step: after the exit, cast once more and treat a
   re-hit as re-entry instead of projecting through the mesh (it fixes the 15%
   of K=2 power that is occluded).
2. Full Fresnel tree with Russian roulette in `tools/mesh_caustic/trace.py`
   and `_make_bvh_shooter`, K configurable, default chosen by a pre-registered
   cost/accuracy rule like EVIDENCE 57.

**Pass criterion (to be pre-registered here before any run):** bake vs the
K = 16 referee (`out/referee/dragon512k16`), same thresholds as EVIDENCE 53
(energy 0.85-1.18; r >= 0.80 / 0.85 / 0.85 at 11.5 / 23.1 / 46.1 mm). Also
raise the referee's K until the >K tail is < 1% of the power, and record that K.

**Paper impact:** any claim about the dragon caustic's accuracy must state the
two-interface model until this lands (both editions).
