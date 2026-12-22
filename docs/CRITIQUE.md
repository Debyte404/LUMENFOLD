# CRITIQUE — an adversarial audit of this project's claims

Written as an attack on our own work, because a claim that has not been attacked
is a claim that has not been tested. Every verdict below is tied to a measurement
in `docs/EVIDENCE.md` or to a verification in `tools/`.

## Verdict in one paragraph

The explicit ray trace checks geometry and coarse field structure. The
canonical fold integral and lookup checks establish how the Airy profile
behaves. The shipped raster also uses reciprocal Jacobian splat weights,
unsigned distance and clipping, so its agreement with the geometric reference
describes the whole display pipeline. The saturated core limits fine detail.
Counting all cutoff ties gives masks of unequal area. The equal-area diagnostic
reduces the bake's coverage to 44.1% (Cycles 13.4%, EVIDENCE §88). The
"17–18x less noise", equal clipped peaks, exact physical conservation and
"1.65x more accurate" claims remain withdrawn. The current measurements and
provenance are in EVIDENCE §§83, 86–88.

## Claim by claim

The paper's glass-dragon figure and table pair the two bake depths with the
same 64-interface reference (EVIDENCE §§59, 91). The perspective renders
illustrate the scene. The registered receiver fields support the comparison
of power and band correlations.

The figure audit in EVIDENCE §90 corrects two descriptions in the media
figures. The factorial swatches come from geometric ray traces with absorption
and source weighting. The tinted-media panel uses a different frame selection
from the three-method ripple comparison.

**Final dragon figure and scope (2026-12-22, EVIDENCE §92).** The receiver
panels now have receiver-plane coordinates, a shared false-colour square-root
legend, and an explicit zero-power interpretation. The perspective panels are
labelled as achromatic scene illustrations, not colour or photorealism
evidence. The body also includes the exact-sphere bake's pre-registered core
miss and measured noise scale. The mesh result is scoped to one closed glass
dragon at one sun angle; it does not establish support for all Blender
materials, lights or animated surfaces.

**RGB dragon update (2026-12-22, EVIDENCE §§93, 95).** The source glass asset
has no volume absorption node. Figure 13 now includes a separate illustrative
teal-absorption medium, with the same declared Beer-Lambert coefficients in the
bake, independent reference, and Cycles volume shader. Those values are not
measurements of the source asset. K=2 and K=15 are compared to a matched,
converged K=64 RGB reference; the receiver maps use a shared display scale.
The scene render is an injected illustration, not an independent
wavelength-dependent Cycles transport solve or apparatus validation.

**Literature positioning (2026-12-22, EVIDENCE §94).** The earlier draft's
claim that global wave solvers have a prohibitive cost was too broad in light
of the 2024 generalized-ray wave-transport framework. Recent edge-diffraction
and 2025 specular-manifold caustic methods are also now cited. The paper states
its contribution as a local Airy fold correction on geometric photon splats
and does not claim a cost or quality advantage over those unevaluated methods.

### C1. "17-18x less caustic noise than Cycles" — INFLATED. Downgrade.

(Note: the *accuracy* half of this story is now independently supported — see C6.
It is specifically the noise ratio that remains unproven.)

Each method is scored against **its own** 4096-sample render. Cycles' reference is
not clean: with indirect clamping disabled — which is *required* to let caustics
through at all — its residual is firefly-dominated, so part of the "error" we
charge Cycles is its own reference's noise. Ours has no such floor: a
deterministic caustic plus a converged base.

That asymmetry flatters us by an unmeasured amount. A fair test needs a **common
ground truth** (an analytic caustic, or a converged render produced by a third
method), not two self-references. Until that exists the defensible statement is
"our caustic contributes no variance at any sample count, while Cycles' caustic
error does not fall between 256 and 1024 spp" — which is what the data actually
shows — not "17x better".

### C2. "Both converged renders agree on the caustic peak (+46.7 over median)" — VACUOUS.

Both images are clipped at 255 in that region (p75 = 255 for ours, p99 = 208.7
for Cycles' background). "Both peak at 255" says both exceed the display range
after AgX. It carries no information about matching brightness. To compare
brightness we would need linear, unclipped values or a deliberately
under-exposed pair. §12's earlier claim that the config fix "settled" brightness
agreement is withdrawn.

### C3. "The caustic centroid agrees within 5 mm" — HOLDS.

Robust, threshold-relative, reproduced by three independent renders (Cycles
native, Cycles via the caustics-on/off differential, and the brute-force tracer:
brute (+50.4, +26.5) mm, ours (+47.7, +25.0) mm, offset **3.0 mm** on a 320 mm
patch). This is one of the few claims that survives everything we threw at it.
(EVIDENCE 83 for the current 3.0 mm centroid.)

### C4. "The field is validated at r = 0.911" — HOLDS, and stronger than before.

Originally this rested on one comparison (Cycles, caustics-on minus caustics-off,
r = +0.906 at 40 mm tiles). It now has a second, methodologically unrelated
witness: `tools/verify_ray_map.py` launches 810 000 rays, intersects them
explicitly with the wall, the cavity wall, the rippling surface and the table,
and simply counts where they land — no parametrisation, no Jacobian, no flux
renormalisation. Re-run 2026-10-11 with measured indices on both sides
(Daimon & Masumura / Rubin). Correlation with our re-baked field:

| tiles | tile size | brute force | Cycles (from §11, legacy indices) |
|---|---|---|---|
| 8 | 40 mm | **+0.911** | **+0.906** |
| 16 | 20 mm | +0.866 | +0.734 |
| 32 | 10 mm | +0.793 | +0.634 |
| 64 | 5 mm | +0.719 | +0.581 |

Two independent implementations agreeing with us at the same strength is real
evidence about the ray map. Caveat: agreement is coarse-scale; at 5 mm our field
correlates with the brute force at +0.72, so fine structure is only partly
confirmed. (The Cycles column is the legacy measurement, kept for the record.)

### C5. "Flux conserved to 1.0000" — CIRCULAR.

The band-local step *renormalises* the flux to the target by construction
(`kk = want/got`). Measuring 1.0000 afterwards tests that the division worked,
not that the physics conserves energy. It should never have been listed beside
independent results. The non-circular version — internal transport after entry —
is the interface audit: **98.17%** throughput, a 1.83% internal deficit
(1.3 points Fresnel, 0.5 points escape; the below-table term is zero after
counting early receiver-plane crossings; EVIDENCE §14.5b, §83).
The four-interface normal-incidence transmission from the source is **90.7%**
(9.3% loss; EVIDENCE §78-83). That is a transport measurement, not a
field-energy measurement.

### C6. Accuracy — NOW INDEPENDENTLY GROUNDED (upgraded after the audit).

The original "1.65x more accurate than Monte Carlo" scored agreement with the
pipeline's own high-resolution synthetic result. The finite-budget results
remain a consistency check (EVIDENCE §88, tail_study.py). The table below
compares the shipped bake with Cycles on the independent geometric trace
(EVIDENCE §87, spmm_vs_groundtruth.py):

| tiles | tile | OUR FIELD | CYCLES |
|---|---|---|---|
| 8 | 40 mm | **0.912** | 0.842 |
| 16 | 20 mm | **0.866** | 0.696 |
| 32 | 10 mm | 0.793 | 0.580 |
| 64 | 5 mm | 0.719 | 0.480 |

Of the ground truth's caustic core (its brightest 1%), our field's brightest 1%
covers **44.1%** and Cycles' **13.4%** after dividing the cutoff tie weights to
retain equal area (EVIDENCE §88). Counting all ties gives coverage of 71.5%
for the bake with 1.62% of the receiver selected (EVIDENCE §87). The earlier 99.9% / 54.7%
used a top-5% mask against a 1% core, which rewards a broad field, and is
withdrawn. Our field is closer to the
independent reference than Cycles at every scale; SPPM edges it by 0.006 on
unrounded values at
5 mm, inside the 0.01 tie tolerance. That is a real accuracy result and it supersedes the self-referenced
one.

**Arbitrary mesh (2026-12-05).** The C6 result above covers the cylinder family.
On the glass dragon, a separately written two-interface tracer now agrees with
the addon's bake at r = 0.960 / 0.994 / 0.998 (11.5 / 23.1 / 46.1 mm) with an
energy ratio of 1.001 (EVIDENCE 53). The addon's default sun model passes too,
more weakly at 11.5 mm (0.836, EVIDENCE 54). On a glass sphere, both agree with
an exact mesh-free tracer in total and placed power (0.03 mm) and at 15/30 mm.
The 7.4 mm criterion missed at the shot-noise floor (EVIDENCE 55). On the
noise-referenced re-test the referee passes, and the bake misses only a 1-texel
core test whose own noise is 1.14 texels (EVIDENCE 56).

**Answered 2026-12-06 (EVIDENCE 59):** the bake now samples the full Fresnel
tree (default 15 interfaces). Against a converged 64-interface referee it scores
r = 0.958 / 0.993 / 0.997 with an energy ratio of 0.994, where the old
two-interface bake missed (0.775 / 0.849 / 0.788, energy 0.810). The audit now
refuses a two-interface verdict. The qualification below is kept as the record
of what was found.

**The dragon agreement was within a truncated model (historical).** Both
tracers stopped after two interfaces. A multi-bounce referee
shows that at least 28.3% of the dragon's in-frame caustic power travels 3-16
interfaces, and that the two-interface pattern correlates with the fuller one
at only 0.858 at 23.1 mm (EVIDENCE 58). The truncation also ignores occlusion
after the exit. On the sphere the same test is negligible (0.43%). So
"independently verified on an arbitrary mesh" means verified *as a two-interface
model*. It does not mean verified as the full light transport. A fix is planned
(`docs/superpowers/plans/2026-12-05-bake-internal-bounces.md`). The wave
correction is not exercised at these texel sizes, and none of this is a
photograph (C13).

### C7. Canonical wave profile and renderer controls

Previously asserted from theory. Now checked three ways
(`tools/verify_wave_correction.py`):

* two tables are measured separately: the shipped `kAiryLUT` intensity table
  matches $|\Ai(-u)|^2$ to **7.7e-08** of peak (first local minimum 1.8e-6 at
  u = 2.3371), while the showcase runtime amplitude formula matches $\Ai(-u)$
  to **8.1e-03** and its square to **1.6e-2**; the amplitude's first sign
  change is at u = 2.2915 in both;
* the fold diffraction integral, computed from scratch (a cubic-phase wavefront
  integrated over the pupil), peaks at **X = +1.00** where Ai² peaks at
  **+1.0188** (the tool's coordinate is `Xc = x/d = −X`, so `Xc = −1.00`
  against `−1.0188`);
* the fringe scale's wavelength dependence, fitted from the same integral at 450,
  550 and 650 nm with `c = 0.01 m` (`T_p ≈ 39`), is **0.652** on a fixed
  physical grid (2.2% below 2/3); the analytic Ai² control is 0.669 (0.4%
  above), a grid scaled by `d(λ)` returns 0.6667 by construction (a
  coordinate-scaling check), and at `c = 0.001 m` (`T_p ≈ 18`) the fixed-grid
  estimator gives 0.611 (0.618 at 3200) because the finite pupil shifts the
  broad peak. The
  earlier 0.698 is withdrawn as a window-edge search on the dark side
  (EVIDENCE 71-76).

The fixed-grid exponent checks the canonical diffraction calculation. In
the renderer, the flat-to-Airy control changed the half-power area toward the
geometric reference and the 80%-power area away from it. Both variants retain
a plateau (breadth_study.py --bake --cycles, EVIDENCE §88). The existing Gaussian
comparison is a signed one-dimensional profile calculation.

### C8. "Dispersion is correct" — VERIFIED (ordering, not just magnitude).

We previously reported only that the channels *differ* (|R-B| = 32.2% of field
mean on the re-baked field with measured indices; 37.6% under the legacy
Cauchy). Differing is not correct — the ordering must match the physics. The
brightest-1% mean-radius estimator previously quoted here (R 54.4 / G 53.4 /
B 52.9 mm) is RETIRED: on measured indices it reads flat (54.4/54.5/54.5 mm)
because the mask is dominated by the capped core. The comparable feature is
the caustic edge (EVIDENCE 20.3): our solver R 107 / G 105 / B 102 mm against
PBRT SPPM R 56 / G 54 / B 51 mm. Water's index falls with wavelength (measured:
R 1.33167, G 1.33468, B 1.33961; the STALE Cauchy values R 1.33311 / G 1.33799
/ B 1.34648 are kept in EVIDENCE 14.5 for the record), so red refracts least
and must land farthest. It does.
The ordering is right.

### C12. "Wave-corrected fringes" — THE FRINGES WE DRAW ARE NOT PHYSICAL. Major correction.

Prompted by the question "how do we verify this is what an actual caustic will
look like". The answer exposed a claim we have been implying for the whole
project without ever testing it.

`tools/fringe_scale.py` computes the canonical fold diffraction width from
Eq. 14 of the paper (the wavefront's cubic term, dimensionally normalised):

| quantity | value |
|---|---|
| heuristic reference width at the fold (not a derived physical width; EVIDENCE 86.1) | **6.8 um** (first zero 15.8 um) |
| width the renderer uses (`airy_scale`) | 1500 um |
| ratio | **220x heuristic reference (not a physical prediction)** |
| width used by the shipped ripple clips | 123 um (18x) |

An earlier draft derived 123 um from a dimensionally mismatched expression
`(lambda^2 / 2 c3)^(1/3)`; that value is withdrawn (see paper, Section 4).

And then the reason it does not matter, which is worse:

| quantity | value |
|---|---|
| sun's angular size | 0.53 deg |
| blur that imposes at ~100 mm to the fold | **925 um** |
| ratio to the heuristic reference width | **136x** |

**Under a real sun this caustic has no visible fringes at all.** The source's
angular size washes them out. That matches everyday experience — nobody sees
fringes in a glass of water's caustic in sunlight; they see a smooth bright ridge
with colour fringing from dispersion.

So the fringe structure in every render we have produced is a **visibility
choice**, not a depiction of reality — 220x for the 1.5 mm stills and 18x for the
0.123 mm ripple clips — and no photograph can confirm it. Any statement implying
the fringe pattern has been or could be experimentally validated must be removed.

**What survives is boundedness.** The physical content of the wave model is not
"there are fringes", it is "the intensity stays finite at the fold instead of
diverging". That is testable with an HDR photograph of a real caustic, and it is
the claim to take to an experiment. The protocol and the falsifiable numbers are
in `docs/PHYSICAL_TEST.md`; `tools/verify_against_photo.py` measures them.

### C13. Nothing in this project has touched reality.

Every check is simulation against simulation — Cycles, the brute-force tracer,
the closed-form cylinder. They establish that the maths is implemented correctly
and that the ray map is right for the modelled geometry. None of them can say
whether a real glass of water produces the pattern we draw. The existing reference
photograph cannot close that gap either: four parameters are unknown (glass
dimensions, water level, light direction, camera scale) and its caustic core is
clipped across 2,919 pixels. Two measurable features fitted with four free
parameters is not a test.

As a weak consistency check the photograph does carry one real signal, and it is
the one that survives a bad calibration: measured per-colour radii on the real
caustic give **red 4.969, green 4.959, blue 4.892** glass radii — red lands
farthest, blue closest, matching the index ordering, with an R-B separation of
1.6% against our predicted 2.1% (edge-based, R-B = 5 mm on a 102 mm radius;
previously 2.9% under the legacy Cauchy). The ordering is a genuine physical consistency
check; the absolute radii are worthless because the calibration was guessed.

### C9. "The method is more efficient" — TRUE ONLY INSIDE A NARROW SCOPE.

The 0.27 s bake is for **one fixed geometry** the solver was written for: a
cylinder of radius 0.035 m and height 0.090 m with a specific ripple field. Change
the glass and the solver needs new work. Cycles has no such contract. Any
efficiency statement must carry that scope, and it does not survive comparison
against "a general renderer on an arbitrary scene".

### C10. "The Blender plug-in is a deliverable" — TRUE, WITH A CONTRACT.

`tools/test_addon.py` passes 7/7 headless. But it requires the Blender scene to
match the solver's geometry to the millimetre (table at z = 0, patch exactly
0.32 m, glass radius and height fixed, sun direction fixed). It is a demonstrator
for one scene family, not a general caustic solver. That is a legitimate
deliverable; it is not what "plug-in" usually implies.

### C11. "Photorealistic" — NOT SUPPORTED as a claim.

There is no image-understanding model in this environment, so photorealism has
never been *seen* by the author of these renders, only measured as eight summary
statistics against one stock photograph. 5/6 of those statistics match. That is
a necessary-not-sufficient test. Calling the output photoreal is a claim about
perception made by something that cannot perceive. It should be called "matches
the reference on 5 of 6 measured statistics".

## The limit that actually matters

**Re-measured 2026-12-12 (EVIDENCE 83), and the diagnosis changed.** The
"2.3x broader" figure came from an unrecorded threshold and does not reproduce.
By the smallest area holding half the power, the shipped 1024^2 field is 1.43x
the brute-force trace; by the area holding 80% it is 0.84x. A pipeline ablation
locates the cause. The raw splat is *sharper* than the truth (0.21x with storage headroom;
first reported as 0.71x from a storage-clipped dump, EVIDENCE 63). The
display ceiling (+44%) and the band rescale (+58%) then build a plateau: 2.2% of
the receiver at the 1.35-kappa clip, holding 65% of the green channel's power. The Airy profile
slightly narrows the field. At 4096^2 there is no plateau and the field is
narrower than the truth.

So the honest characterisation is now: **correctly placed, correctly ordered,
noise-free, with a saturated core at the production grid.** It is not a blur
from the Airy treatment, as previously written. The plateau is a symptom, not the root
defect. Removing it (two pre-registered candidates, EVIDENCE 62) overshoots to
2-5x more concentrated than the truth and costs ~0.05 in coarse correlation. The
ceiling was compensating for a splat estimator that is itself too sharp. A flux-per-sample splat weight then
raised the correlation with the truth at every scale (raw splat 0.972 / 0.924 at
40 / 5 mm vs 0.896 / 0.820), but missed its pre-registered breadth window by
small margins (EVIDENCE 63). An unclipped re-measure confirmed the miss
(half-power area 0.843x against a 0.85 floor, EVIDENCE 64), and that candidate is
closed. The shipped default is unchanged.
The paper's claim that the ceiling only safeguards was true at the base $\kappa=6$
in its 256^2 sensitivity configuration; at $\kappa=4$ the global cap clips the
geometric core (RMSE 0.0344), and it is false for the shipped field. It is now
scoped.

## What would falsify the remaining claims

1. **A common ground truth** (analytic caustic or a third renderer) to re-score
   noise without self-referencing — this is the only way C1 and C6 become real.
2. **An internal energy audit**: post-entry flux versus landing flux, with no
   renormalisation anywhere. **Done** for interface transport: 98.17% internal
   throughput, 1.83% deficit (1.3 Fresnel, 0.5 escape; below-table zero;
   EVIDENCE §83); the four-interface
   normal-incidence budget is 90.7%. Field-energy neutrality remains open.
3. **A ridge/cusp test**: our method has only ever been validated on one fold
   geometry (a cylinder). A spherical lens, where the caustic has a cusp and a
   focal line, would test whether the Airy machinery generalises or is tuned to
   this case.
4. **A resolution study**: done (EVIDENCE 14.5c, re-measured in 61). At 4096^2
   with a proportionally smaller Airy scale, the field is narrower than the brute
   force (A50 0.68x, A80 0.70x). The 1024^2 excess is the ceiling plateau, not
   the smoothing model's shape.

> NOTICE (2026-10-11, corrected 2026-10-12): C8 (dispersion/chromatic
> separation -- C9 is efficiency, misnumbered in the original notice) stands in
> ORDER with current magnitudes: edges ours R 107 / G 105 / B 102 mm vs PBRT
> SPPM R 56 / G 54 / B 51 mm, both R-B +5.0 mm (EVIDENCE 20.3, reconciled).
> The 1.4x-smaller remark below referred to the legacy Cauchy split and is
> superseded. An intermediate reading of "sign inverted" was an estimator
> artefact, not physics - the ridge argmax is set by the flux ceiling and the
> mean-over-rays radius by unconverged tails; only a threshold-crossing edge
> is comparable. See docs/EVIDENCE.md section 20.
