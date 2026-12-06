# Paper: report the independent arbitrary-mesh check

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans.

**Goal:** report EVIDENCE 53 and 59 in the paper without overstating them.

**Where:** one new subsection in `docs/paper/sections/verification.tex`, placed
before the cusp subsection. The body is shared, so both editions get it (the
IEEE `main.tex` inputs `../paper/sections/verification`). No frontmatter,
abstract, figure or table change. No new number goes in a caption.

**Content (every number from EVIDENCE 59, cited in the text):**
* The Blender add-on's arbitrary-mesh bake was compared against a separately
  written tracer that shares only Blender's BVH library: the glass dragon,
  16.8 M rays each, matched frame.
* The full Fresnel tree to 64 interfaces is the reference (converged: 0.016%
  beyond 32). The bake at its default 15 interfaces: energy ratio 0.994; band
  r = 0.958 / 0.993 / 0.997 at 11.5 / 23.1 / 46.1 mm, against pre-registered
  thresholds of 0.80 / 0.85 / 0.85 and an energy window of [0.85, 1.18].
* The negative result: the earlier two-interface bake missed (energy 0.810,
  r 0.775 / 0.849 / 0.788), because about 29% of the caustic power crosses more
  than two interfaces.
* Scope sentence: simulation against simulation; one mesh, one sun angle;
  geometric transport only, since at a 2.9 mm texel the 6.77 um fringe is
  unresolved and the wave correction is not exercised. It is independent of the
  water-surface results in the rest of the paper.

**Gates:** `python tools/check_paper.py`, both builds with 0 overfull boxes,
`tools/check_dual_format.py` DUAL-FORMAT OK, `audit/run_audit.py` (C9
traceability). Update `README.md` / `docs/README.md` only if they list the
verification results; record the paper change in EVIDENCE.
