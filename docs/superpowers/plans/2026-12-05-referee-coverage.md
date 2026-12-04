# Referee coverage: default bake path, Snell audit, sphere ground truth

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans
> (inline execution). Steps use checkbox (`- [ ]`) syntax.

**Goal:** close the three gaps EVIDENCE §53 left open. This plan was written and
committed (2026-12-05) BEFORE any of the runs below. A miss is recorded as a
finding, not tuned away. No threshold below may be changed after a run.

---

### Task 1: The addon's DEFAULT bake path against the referee

The §53 PASS covers `sun_jitter=True` (per-ray sun-disk sampling, no post blur).
The addon default is `mesh_sun_jitter=False`: parallel rays, then a separable
Gaussian of sigma = R/2, where R = tan(angle/2) * |z_recv - mean z_mesh|.

**Run:** `audit/compare_referee.py --refdir dragon512fix --ray-mult 8
--no-sun-jitter --out-name compare_default.json`. Same referee field, frame,
mesh, budget and seed as §53. Only the bake's sun model changes.

**Pass criterion (identical to the 2026-11-17 dragon plan):** energy ratio in
[0.85, 1.18]; band r >= 0.80 at 11.5 mm, >= 0.85 at 23.1 mm and 46.1 mm.

**Reading, fixed in advance:** PASS means the default is an adequate
approximation at these scales. MISS means the default is a weaker method than
the per-ray mode at the scales that failed. That gets recorded and the addon
default is reconsidered in a separate change. The per-ray result is reported
side by side.

- [ ] add `--no-sun-jitter` and `--out-name` to `audit/compare_referee.py`
- [ ] run and record in EVIDENCE §54

### Task 4: A permanent Snell check in the audit

**Files:** `audit/run_audit.py`, new checker `C12`. It loads `refract_vec` from
`audit/referee_dragon.py` and `_refract` from `tools/mesh_caustic/trace.py` by
AST (no Blender, no project import side effects), fires 20,000 seeded random
entry and exit rays, and checks transmitted angle, coplanarity, side, and TIR
set against closed-form Snell. **Pass:** max error < 1e-9 for both, and TIR
counts equal to the analytic count. A red check against the 1915c25 referee
must FAIL (recorded once, here and in EVIDENCE).

- [ ] add C12; verify red on the old referee, green on the current one

### Task 3: Sphere, against a mesh-free exact ground truth

§49 compared the sphere against a paraxial focus, which is not ground truth for
a 0.15 m ball, and its referee had the exit-refraction bug. The new truth is an
**analytic-sphere tracer**: exact ray-sphere intersection (centre and radius
from the exported mesh: centre (0,0,0), R = 0.15 m), exact Snell, exact
Fresnel. It uses no mesh, no BVH and no project code. The sun-disk sampling is
the same per-ray model the other two use.

Three estimators on the same frame (`frame_rect` in `sphere_referee.npz`), the
same 512^2 grid, and the same sun:
* **T** = analytic-sphere truth (`audit/sphere_truth.py`, numpy only);
* **R** = mesh referee (`audit/referee_dragon.py --npz sphere_referee.npz`);
* **B** = our bake (`audit/compare_referee.py --blend sphere_glass.blend`).

**Pass criteria, per pair (R vs T and B vs T):** energy ratio in [0.85, 1.18];
band r >= 0.80 at 4 texels, >= 0.85 at 8 and 16 texels (the dragon thresholds,
at the same texel multiples); brightest-texel centroid within 4 texels.
The 4,608-quad (9,024-tri) mesh is faceted, so a mesh-vs-sphere difference is a
geometry-approximation finding and is reported as such. It does not count
against the transport unless R and B disagree with each other.

- [ ] write `audit/sphere_truth.py`
- [ ] run R and B; compare all three; record in EVIDENCE §55

### Task 5: Remaining gaps

These are not closable in software: there is no apparatus photograph
(`docs/PHYSICAL_TEST.md` is a protocol), the work covers one scene family, and
the solver field is too smooth (§0.3). Task 5 is to update `docs/CRITIQUE.md` with
the C6/referee status after Tasks 1-3 and leave the rest explicitly open.
