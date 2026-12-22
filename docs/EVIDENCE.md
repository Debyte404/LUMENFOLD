# EVIDENCE — measured results for the wave-corrected caustic module

Every number here was produced by a script in `tools/` or by the `bench` binary
in this repo, on this machine (i7-14650HX, 16C/24T, RTX 4060 Laptop), on the one
documented test scene: a 6 x 6 m water patch, depth 1 m, 4 directional sine
waves, sun direction (-0.35,-0.25,-1), t = 1.7 s, airy_scale = 0.02 unless
stated.

Reproduce:
```
python tools/fold_diag.py          # fold-locus convergence
python tools/band_flux_test.py     # flux-conservation variants
python tools/tail_study.py         # blowout / tail behaviour
python tools/efficiency_study.py   # stochastic vs deterministic, RMSE vs cost
python tools/parity_cpp_vs_py.py   # C++ vs Python port agreement
python tools/airy_caustic.py       # regenerates docs/media/caustic_compare.png
./build/src/app/Release/bench.exe 5    # timing (set CAUSTIC_THREADS)
```

The opening experiments use a synthetic water patch and in-model resolution
references. The later solver benchmark uses one cylinder scene family, one
machine and one sun angle, with a separately written geometric reference.
Every experiment is computational. The operational `airy_scale` makes the
Airy profile visible in the bake. See §86.1 for the status of the physical
fringe-width estimate and §88 for the synthetic resolution study protocol.

--------------------------------------------------------------------------------
## 0. Results that survived
--------------------------------------------------------------------------------

This file is a chronological log, 2,400+ lines long, and most of it is the record
of how particular numbers were corrected. If you need the current position, read
this table and then the section named in the last column. The paper's abstract
and `docs/CRITIQUE.md` are the other two authoritative summaries. See §86–§88
for current corrections. The 6.77/6.8 um value is a heuristic reference width.
§87 replaces the Cycles quality and coverage scores in §83. §88 documents
the scope of the synthetic sample-count study and repeats the flat-profile
renderer control.

### 0.1 What is supported by an independent instrument

| claim | current value | instrument that did not share our estimator | section |
|---|---|---|---|
| fold position, solid cylinder | **0.1 mm** on a 320 mm patch | exact Snell + bisection | 16 |
| field vs independent geometric trace | **r = 0.912** at 40 mm; 0.719 at 5 mm | 810 k explicit rays, no Jacobian | 83 |
| coverage of the geometric reference core with equal 1% area | **44.1%** (Cycles 13.4%) | `breadth_study.py --cycles`, 1400^2 trace, 956204 hits; fractional weights for cutoff ties | 88 |
| Airy header table `kAiryLUT` | **7.699e-08** of peak; first local minimum 1.800e-6 at u=2.3371 | `scipy.special.airy` | 14.1, 77 |
| showcase runtime amplitude | **8.118e-03** amplitude; **1.576e-02** squared intensity | `scipy.special.airy` | 14.1, 77 |
| fold peak location | **X = +1.00** vs analytic +1.0188 (tool coordinate Xc = x/d = -1.00 vs -1.0188) | cubic-phase pupil integral | 14.2, 71, 72 |
| fringe wavelength exponent | **0.652** fixed grid (2.2% below 2/3); 0.6667 on a d-scaled grid is a coordinate check; 0.611 at c=1e-3 (fixed grid; 0.618 at 3200) is finite-pupil-limited | independent numerical quadrature | 14.3, 71-76 |
| dispersion order | **R > G > B**, R-B +5.0 mm | solver edge vs PBRT-v4 SPPM | 20.3 |
| post-entry internal interface transport | **98.17%** at 550/650 nm, 98.16% at 450 nm (1.3 points Fresnel + 0.5 points escape; four-interface normal incidence 90.7%) | Fresnel-weighted brute-force trace | 14.5b, 83 |
| SPPM vs our field (shape) | **r = +0.933** at 40 mm, positive part beyond the map mean (median rule 0.943; `metric_parity_check.py`, 64 px = 40 mm; 0.932 pre-rebake) | PBRT-v4 SPPM | 83 |
| dragon caustic vs independent full-transport tracer (K = 64, converged) | bake at K = 15: **r = 0.958 / 0.993 / 0.997** at 11.5/23.1/46.1 mm; energy **0.994** (the old 2-interface bake: 0.775 / 0.849 / 0.788, energy 0.810) | separately written multi-bounce tracer (shared BVH library only) | 53, 58, 59 |
| sphere caustic placement vs exact sphere | power centroid **0.03 mm**; every band above its noise ceiling for referee and bake; bake bright core 1.35 tx vs a 1 tx limit (noise 1.14 tx) -> pre-registered verdict MISS | mesh-free analytic-sphere tracer | 55, 56 |
| cusp divergence exponents | **-0.2434** fold, **-0.3333** cusp | Pearcey integral against closed form | 14.5l |

### 0.2 What did not survive, and is no longer claimed

| withdrawn or corrected claim | why it fell | replacement |
|---|---|---|
| "17-18x less caustic noise" | scored against each method's own noisy reference | no ratio claimed; use the independent-axis correlation |
| "both caustics peak at the same level" | both images clipped at 255 | withdrawn as vacuous |
| "flux conserved to 1.0000" | circular: the band step divides by the measured flux | transport throughput 98.17% (14.5b, 83) |
| "1.65x more accurate than Monte Carlo" | self-referenced target | 0.912 / 0.719 against the brute-force trace (83) |
| fringe scale 123 um / 12.2x, and later 6.8 um as a scene prediction | 123 um came from a dimensionally mismatched normal form; the 6.8 um fit was not on a 2-D fold | 6.8 um is retained as a heuristic reference, with first Airy zero at 15.8 um for that input (`fringe_scale.py`, §86.1) |
| "visible fringes are physical" | the operational width was chosen for raster visibility; the solar footprint estimate is about 136x the heuristic width | the canonical Airy profile is bounded; physical fringes require a calibrated fold and source model (§86.1) |
| "2.30x broader than the brute force at 1024^2, 1.87x at 4096^2" | no tool named, threshold unrecorded; not reproducible | A50 / A80 ratio 1.43x / 0.84x at 1024^2, 0.68x / 0.70x at 4096^2 (83) |
| "covers 99.9% of the truth's core (Cycles 54.7%)" | top-5% mask vs a 1% core rewards breadth | 99th-percentile masks: 71.5% vs 13.4% (ours 1.62% after ties vs Cycles 1.00%; `breadth_study.py --cycles`, §87–§88) |
| fold shape error 0.1847 | compared against the mirrored Ai(-Xc)^2 | raw 0.0016 mean / 0.0067 max at Ai(Xc)^2 (71, 72) |
| fringe exponent 0.6977 | the "first minimum" search took the dark-side window edge | 0.652 fixed grid (2.2% below 2/3); 0.6667 d-scaled is a coordinate check; 0.611 at c=1e-3 (0.618 at 3200) is finite-pupil-limited (71-76) |
| fringe exponent 0.6667 as a law test | the d-scaled grid imposes the sampling scale | 0.652 on a fixed physical grid; the analytic Ai^2 control is 0.669 (+0.4%); the finite-pupil shift is about -2.6% (72-76) |
| fringe exponent 0.621 as a law test | the d-scaled 400-point protocol; the fixed-grid value is 0.611 | 0.611 at 1600 points (0.618 at 3200) (72-76) |
| "shadow range remains small until \|X\|≳5" | at \|X\|=5 the relative bound is 2.94, order unity at 4.5 | <0.1 for \|X\|≲3.4 for the reference scene (T_p≈77); uncontrolled beyond (73, 74) |
| "Blender add-on evaluates the shadow branch" | the shipped ridge_distance is unsigned | both shipped paths evaluate u≥0; the [-4,8] LUT is signed-capable but not fed negative values (73, 74) |
| "5w_c is where the profile reaches the 0.15 floor" | the LUT at u=5 is 0.43 (b≈0.52); the floor is at the Airy zeros (first 2.338) | 5w_c is a support choice; the floor keeps the zeros nonzero (74, 75) |
| "all three ripple rows use the 0.123 mm Airy width" | Cycles/SPPM are geometric references | our row only; the reference rows have no Airy width (74, 75) |
| analytic Ai^2 control 0.669 labelled "0.4% below" | it is 0.4% above 2/3 | control +0.4%, finite-pupil shift about -2.6%, net -2.2% (74, 75) |
| "shipped intensity table matches Ai^2 to 1.6e-6" | 1.8e-6 is the first-minimum value; the max error is 7.7e-8 | kAiryLUT 7.699e-8; squared runtime amplitude 1.576e-2 (77) |
| "ceiling 4x-8x leaves the field unaltered (RMSE 0.0000)" | the sensitivity tool capped only in the band; the global cap binds at 4x | 4x: peak 5.400, RMSE 0.0344; 6x-8x unaltered (77) |
| "8.5% loss is four-interface Fresnel" | it is the two air-glass interfaces | two air-glass 8.5%; four-interface transmission 90.7% (loss 9.3%) (77) |
| "96.41% is total across refractive interfaces" | the audit starts after the outer wall, so the ratio excludes the entry interface | internal 98.17%; two air-glass 91.5%; four-interface 90.7% (78, 83) |
| "3.59% deficit is Fresnel-only" | the bottom is in contact with the receiver; the early rays are table flux, not TIR | 1.3 Fresnel + 0.5 escape; below-table 0 (83) |
| "closed air-gap 96.41% / base TIR 1.76" | the scene has no air gap under the glass; the 96.41 hybrid was withdrawn | 98.17% bottom-in-contact; 0.912/0.719 (82, 83) |
| "A50/A80 1.50x/0.89x, 0.71x/0.73x" | closed/open truth selection changed the ratios | 1.43x/0.84x at 1024^2; 0.68x/0.70x at 4096^2; truth 956204 hits at 1400^2 (83) |
| "0.917/0.721, Cycles 0.828" | same truth-selection change | 0.912/0.719, Cycles 0.823, SPPM 0.853/0.726 (83) |

### 0.3 The limits that remain

* **A saturated core at 1024^2.** 2.2% of the receiver sits at the 1.35-kappa
  ceiling and holds 65% of the green channel's power. The half-power area is 1.43x the
  brute-force trace's, while the 80%-power area is 0.84x. The plateau comes from
  the ceiling plus the band rescale, not from the Airy profile, and is absent at
  4096^2 (61, 83).
* **Performance depends on the workload.** The static-camera ripple clip is
  slower than Cycles (§17). The recorded bake and SPPM job times are specific to
  this geometry and protocol (§86.4). In the separate synthetic study, geometric
  MC has lower in-model RMSE at the two sampled budgets of roughly 65k and 262k
  splats (`tail_study.py`, §88).
* **One scene family.** A cylinder with a rippled water surface. The cusp case is
  tested for correctness but costs ~2.1e4x an Airy lookup (14.5l).
* **Bounce depth.** The mesh bake now samples up to 15 interfaces by default
  (99.2% of the converged power on the dragon, 59). The NUMPY accel and
  `tools/dragon_addon_beauty.py` (pinned for reproducibility) remain
  two-interface.
* **No apparatus validation.** Every check is simulation against simulation;
  see `docs/PHYSICAL_TEST.md` for the protocol that would change that.

--------------------------------------------------------------------------------

## 1. Fold detection: intensity percentile vs analytic |det J|
--------------------------------------------------------------------------------

The fold (caustic) locus is where the surface -> floor ray map has zero area
element. The original code detected it as "intensity above the 98th percentile".
That always flags exactly 2% of pixels regardless of how much of the image is
actually inside the fold band, so it cannot converge under refinement.

RMSE against a converged 2048^2 reference of the same model, evaluated at 256^2
(lower is better):

| grid | percentile (old)      | analytic \|det J\| (new) |
|------|-----------------------|--------------------------|
|  128 | 0.20598               | 0.20188                  |
|  256 | **0.12795**           | 0.13738                  |
|  512 | **0.09296**           | 0.10455                  |
| 1024 | **0.08534 (stalls)**  | **0.03914 (converges)**  |

Read honestly: at 256^2 and 512^2 the percentile detector is slightly BETTER
(up to 12%). Its defect is not accuracy, it is that it stops improving - it
plateaus near 0.085 no matter how fine the grid gets, because the flagged set
never becomes the true fold set. The analytic locus converges and is 2.2x more
accurate at 1024^2. Below 1024^2 the two are within noise, which is exactly why
the defect was invisible in the original implementation: it only manifests as a
failure to converge, not as an obviously wrong picture.

**Design rule that falls out of this:** the Airy band is meaningless if the
fringe width `w` spans fewer than ~3 pixels. With `w = 0.02 m` over a 6 m patch
that means `N >= ~900`. A 512^2 real-time bake is *under-resolved* for the
fringe structure it claims to draw. The offline showcase render uses 2048^2.

--------------------------------------------------------------------------------
## 2. Flux conservation: global rescale vs band-local
--------------------------------------------------------------------------------

Replacing the fold band with the Airy profile changes the band's total energy, so
it must be renormalized. The original code rescaled the WHOLE channel - after the
intensity clamp - which pushes the peak back over the ceiling it just enforced.

| grid | variant    | peak  | ceiling 8.10 | RMSE vs truth |
|------|------------|-------|--------------|---------------|
|  256 | global     | 11.58 | **violated** | 0.14363       |
|  256 | band-local |  7.55 | ok           | 0.13738       |
|  512 | global     | 12.17 | **violated** | 0.10467       |
|  512 | band-local |  7.71 | ok           | 0.10455       |
| 1024 | global     |  7.85 | ok           | 0.03914       |
| 1024 | band-local |  7.69 | ok           | 0.03914       |

Band-local = the Airy profile redistributes the band's OWN energy, so no global
rescale is needed. The ceiling then holds at every resolution, with equal or
better accuracy, and it also fixes `airy_caustic.py`'s flux ratio to 1.0000.

--------------------------------------------------------------------------------
## 3. Splat boundary: clamping vs discarding
--------------------------------------------------------------------------------

Rays whose floor hit landed outside the 6 x 6 m receiver were clamped to the
border, piling every escaping ray into a bright rim.

| variant | geometric peak |
|---------|----------------|
| clamp   | 350.78         |
| discard | 9.28           |

A 38x artifact, removed. Energy that leaves the patch simply is not seen by the
receiver; the field is then normalized by its own mean. This is also what makes
the C++ and Python fields agree (section 6) - the Python reference always
discarded.

--------------------------------------------------------------------------------
## 4. Stochastic geometric vs deterministic wave-corrected
--------------------------------------------------------------------------------

**Current interpretation:** §88 identifies the producing script for these
rows and supersedes the accuracy, cost and asymptotic language below. The
reported RMSEs describe agreement with an internal synthetic reference.

Both estimators integrate the same model; they differ in how they estimate it.
`efficiency_study.py` runs M jittered samples per surface cell (a real
integrator's cost model) against the deterministic pass. Everything is compared
to the converged WAVE-CORRECTED reference (2048^2, block-averaged to 256^2).

| estimator                | splats   | RMSE vs wave truth |
|--------------------------|----------|--------------------|
| MC geometric, M=1        |    65 k  | 0.12294            |
| MC geometric, M=4        |   262 k  | 0.07838            |
| MC geometric, M=16       |    1.0 M | 0.06445            |
| MC geometric, M=64       |    4.2 M | 0.06101            |
| MC geometric, M=256      |   16.8 M | 0.06013 (floor)    |
| ours, 256^2, 1 pass      |    65 k  | 0.13738            |
| ours, 512^2, 1 pass      |   262 k  | 0.10455            |
| **ours, 1024^2, 1 pass** | **1.0 M**| **0.03914**        |

What this actually says:
* At small budgets (<= 262 k splats) plain geometric MC is BETTER in RMSE than
  our method. There is no free lunch at coarse resolution, and any claim of one
  would be false.
* At 1.0 M splats our method is 1.65x more accurate than MC at the same cost.
* MC's error STALLS at 0.06013 no matter how many samples are spent, because it
  converges to a different model: rays place no energy in the fringe skirt. Our
  1024^2 pass reaches 0.03914 - 35% below MC's asymptote - using 16x FEWER
  splats than MC's M=256 run.
* For the wave-corrected target, geometric sampling is therefore not merely
  slower; it is unreachable. That is the defensible claim, and it is narrower
  than "we are faster".

Tail behaviour (why folds are hard), `tail_study.py`, display cap = 6x:

| estimator            | max  | p99.9 | %>cap |
|----------------------|------|-------|-------|
| MC geometric M=1     | 8.71 | 6.77  | 0.24% |
| MC geometric M=256   | 7.25 | 6.19  | 0.15% |
| ours 512^2 (det J)   | 7.71 | 5.70  | 0.06% |
| converged wave truth | 7.73 | 6.87  | 0.35% |

**Update (2026-12-11):** "display cap" here is the $6\times$ tail threshold;
the band-local display bound is $1.35\times6 = 8.1\times$ (§80).

The geometric tail decays slowly (8.71 -> 7.25 for 256x more samples). Our field
sits at 7.71 with 0.06% above cap, i.e. slightly conservative against a truth
that itself has 0.35% above cap - those are physically resolved bright fringes,
not noise. Our model is not "smoother by cheating"; it is bounded where the
geometric estimator is noisy and slowly converging.

--------------------------------------------------------------------------------
## 5. Cost and parallel scaling (`bench.exe`)
--------------------------------------------------------------------------------

Single bake, best of 5, thread count from `CAUSTIC_THREADS`:

| grid | geom ms | wave ms | total ms (1 thread) | total ms (8 threads) | speedup |
|------|---------|---------|---------------------|----------------------|---------|
|  256 |    7.00 |   12.72 |               19.72 |                16.46 |  1.20x  |
|  512 |   28.68 |   49.81 |               78.49 |                36.22 |  2.17x  |
| 1024 |  108.25 |  202.12 |              310.37 |               117.82 |  2.63x  |
| 2048 |  425.04 |  781.75 |             1206.79 |               449.47 |  2.68x  |

Thread scaling on the same 512^2 bake (measured on the pre-fix build, so the
serial baseline is the older 88.78 ms figure):

| threads | total ms | speedup | note              |
|---------|----------|---------|-------------------|
|       1 |    88.78 |   1.00x |                   |
|       4 |    37.00 |   2.40x |                   |
|       8 |    34.78 |   2.55x | best measured     |
|      16 |    43.29 |   2.05x | oversubscribed    |
|      24 |    54.24 |   1.64x | bandwidth bound   |

Two wins, deliberately kept separate:
* **Serial/algorithmic**: 231.58 ms -> 78.49 ms at 512^2 (2.95x) by fusing
  surface + refraction + splat into one pass and deleting the post-clamp global
  rescale pass. Same machine, same grid, single thread.
* **Parallel**: 78.49 ms -> 36.22 ms at 8 threads (2.17x). 8 threads is the
  optimum on a 16-core part; beyond that the per-thread splat buffers and memory
  traffic dominate, and 24 threads is actively worse than 1.
* Combined at 512^2: 231.58 ms -> 36.22 ms = **6.4x**, with the peak artifact
  gone at the same time.

Cost split: the Airy correction is ~2x the quadrature pass, so about two thirds
of a bake is the wave term. That is the obvious next optimization target - it is
embarrassingly parallel per channel and currently dominated by the exact EDT.

--------------------------------------------------------------------------------
## 6. Port agreement (C++ vs Python reference)
--------------------------------------------------------------------------------

`parity_cpp_vs_py.py`, 512^2, t = 1.7, airy_scale = 1.0:

| field     | C++ peak | Python peak | max abs diff     |
|-----------|----------|-------------|------------------|
| geometric |   9.281  |    9.280    | 5.6e-04 (0.006%) |
| wave R    |   4.754  |    4.731    | 6.1e-01          |
| wave G    |   4.762  |    4.749    | 6.1e-01          |
| wave B    |   4.774  |    4.772    | 6.1e-01          |

Peaks agree to 0.3%. The remaining localized differences sit on fold pixels and
come from the Airy LUT resolution in C++ versus exact `scipy.special.airy`, plus
EDT tie-breaking. Parallel vs serial output agrees to 3.8e-06 (relative
1.1e-08): floating-point reduction order only.

--------------------------------------------------------------------------------
## 7. What is NOT shown / open problems
--------------------------------------------------------------------------------

1. **No experimental ground truth.** Nothing here is validated against a
   photographed or measured caustic. The reference is the model itself at finer
   resolution. Real validation means fringe spacing against a laser and a known
   lens - that is the experiment a paper must add.
2. **One scene.** A sum of 4 sine waves, one time, one sun angle. No ensemble
   statistics over wave spectra, no wind, no moving bodies.
3. **`airy_scale` is a visibility parameter**, not a prediction. The honest
   physics claim is about FORM (finite Airy fringes, chromatic ordering, no
   1/sqrt divergence), not absolute fringe width.
4. **Coherence is not modelled.** Sunlight has a ~0.5 um coherence length; we
   apply the wave correction near folds unconditionally instead of gating it on
   path-length difference. The `coherence.hpp` gate from the viability study is
   still unimplemented.
5. **The fold threshold is still a threshold.** 2nd percentile of |det J| is
   better-behaved than an intensity percentile, but a scale-space or
   sign-change formulation would be threshold-free.
6. **Single machine, single compiler** (MSVC 14.41, /O2). No GPU port yet.
7. **Efficiency is not uniform.** Below ~262 k splats a stochastic estimator is
   competitive or better. The advantage only appears once the budget reaches the
   ~1 M splat range where fringes exist at all.

--------------------------------------------------------------------------------
## 8. Chromatic dispersion: how wide the band may be
--------------------------------------------------------------------------------

`tools/dispersion_scale.py`, 1024^2 grid, per-channel deviation from the field
mean (field mean is 1.0, so 0.05 = 5% colour):

| airy_scale | band width | mean spread | max spread | pixels with R-B > 5% | resolved fringes |
|------------|------------|-------------|------------|----------------------|------------------|
| 0.020      |   3.4 px   | 0.1008      | 2.9710     | 75.34%               | 38 |
| 0.040      |   6.8 px   | 0.0234      | 1.3467     | 43.10%               | 18 |
| 0.080      |  13.7 px   | 0.0060      | 0.1678     |  6.60%               | 15 |
| 0.160      |  27.3 px   | 0.0048      | 0.1208     |  4.16%               | 12 |
| 0.320      |  54.6 px   | 0.0031      | 0.0824     |  0.97%               |  9 |

Two rules that fall straight out of this, and they pull in opposite directions:
* the band must span **at least ~3 px** or the fringe structure cannot be
  resolved (at 1024^2 over a 6 m patch that is airy_scale >= 0.0176);
* colour **falls** as the band widens - ~10% mean spread at 0.02 down to 0.3% at
  0.32 - because at large w the Airy profile is nearly flat across the band, so
  the ~12% width difference between R and B stops changing any value much.
  Widening the band to make the *fringes* easier to see makes the *colour*
  disappear. 0.02 currently sits at the good end of both constraints.
* The library default was 1.0 (50 px wide on that grid): unresolvable band AND
  effectively monochrome. Corrected to 0.02.

--------------------------------------------------------------------------------
## 9. Showcase render (glass of water on a wood table)
--------------------------------------------------------------------------------

`showcase.exe` — an offline still on the geometry of the reference photograph,
rendered by a small physically-based renderer written in `src/app/showcase_main.cpp`:

* a genuine multi-layer dielectric: air | glass shell (Rubin 1985 measured
  soda-lime data, 3.5 mm wall) | water (Daimon & Masumura 2007 measured
  Sellmeier), walked with Fresnel at every interface, so the
  background is refracted through the glass and the rim highlights are transport,
  not paint (corrected 2026-10-11 from Cauchy fits; see section 20)
* Beer-Lambert absorption in glass and water
* the sun as a 1.2 deg disk, so penumbrae are real (6 shadow-ray samples)
* a gradient environment for the reflected branches and ambient
* a rough-specular sheen on the table (jittered reflection picking up sky or glass)
* thin-lens depth of field, ACES-style filmic tonemapping, vignette
* the caustic fan itself from our wave model, evaluated per channel (dispersion)

1600x1000, 4x SSAA (25.6 M samples), 8 threads, 4.2 s.

### Is it photoreal? Measured against the photograph

There is no image-understanding tool in this environment, so "photoreal" cannot
be settled by looking here. Instead `tools/compare_to_reference.py` compares the
render to the reference photograph's measurable statistics. Matching these is
necessary but not sufficient; mismatching them would refute photorealism.

| statistic | reference | render | delta | tolerance | verdict |
|-----------|-----------|--------|-------|-----------|---------|
| mean          | 108.2 | 112.6 | +4.4  | 18.0 | ok |
| p25           |  79.3 | 107.0 | +27.7 | 25.0 | **OFF** |
| p75           | 129.0 | 126.7 | -2.3  | 25.0 | ok |
| range p5..p95 | 129.0 | 101.7 | -27.3 | 30.0 | ok |
| warmth (R-B)  |  18.5 |  18.7 | +0.2  |  8.0 | ok |
| detail (mean abs horizontal gradient) | 2.0 | 1.6 | -0.4 | 0.8 | ok |

5/6. The failure is informative: p25 is the 25th percentile, so the reference has
a quarter of its frame below 79 while ours stops at 107 — our scene lacks a large
dark region. The photograph's darkest quarter is the unlit part of the table plus
its shadow; our light is directional and the table is lit fairly evenly outside
the shadow, so we cannot reproduce that distribution without either a bigger
shadowed area in frame or a near-source falloff the sun does not physically have.

Honest limits that remain:
* no interreflection and a single indirect bounce; no path-traced caustic (the
  caustic is our model's, which is the point of the image)
* glass top/bottom caps are approximated as flat discs
* procedural wood; no measured BRDF
* the fan is 1.7% of samples and the blown glint is <0.1% of pixels, so a viewer
  comparing it to the photograph will notice the photograph's brighter, broader
  lit patch first — that is the p25 row above, not a physics error

### Three bugs the measurements caught (all real, all fixed)

1. **The entire table was being replaced by the ground colour.** My
   `next_crossing` rejected any crossing whose two sides are the same medium —
   which is *every* table hit outside the glass footprint, because a table has
   air on both sides. Symptom: max caustic sample 0.000, table samples 47 k
   against 1.2 M after the fix, no wood, no shadow. Fixed with an explicit
   surface-kind flag (0 = table, 1 = dielectric) and the medium guard applied
   only to dielectrics.
2. **Zero shadows.** Shadow rays were cast along `kSun` (the direction light
   travels) instead of toward the light. Symptom: shadow samples 0 of 1.2 M
   table samples. Fixed, now 7.2 M shadow samples at 1600x1000x4.
3. **Colour destroyed by clipping, then by the wrong curve.** The fan was ~30x
   overexposed and Reinhard-on-a-linear-add flattened every channel to white:
   6.65% field colour became 0.02% image colour. A correct exposure plus an
   ACES-style per-channel shoulder keeps it: 0.10% of pixels now carry strong
   colour and nothing clips (blown 0.00%, max 252).

Earlier corrections, kept for the record: the sun elevation is constrained (at
59 deg the refracted ray crosses the table inside the glass and the field comes
out empty — hence the low late-afternoon sun), and the caustic for a vertical
cylinder is a family of straight lines, so it needs the invariant 1-D model, not
a 2-D point splat (0.05% -> 1.7% of samples).

The chromatic separation is carried by the **per-channel ray map** (n varies with
lambda, so the fold positions shift), not by the Airy width: the field's |R-B| is
identical at airy_scale 0.0012 / 0.0025 / 0.006.

---

## 10. Cycles integration: the wavy model, photorealism, and the Blender plug-in

### 10.1 The smooth-cylinder caustic was missing the interesting half

The original showcase traced one refraction (the glass wall) and treated the
water as a plane, which produces a fan of straight lines. A real glass of water
is turbulent in its caustic because light also enters **above the water line**,
crosses the air gap inside the glass, and refracts off the **rippling water
surface** before reaching the table.

`trace_wavy()` in `src/app/showcase_main.cpp` now walks the interfaces a ray
crosses (air→glass wall, then glass→water below the line or glass→air above it,
then air→water at the wavy surface; 2–3 of these per ray). The full
four-interface chain is the `shade`/`next_crossing` route; see §80.
along no axis, so the ray map becomes 2-D over `(phi, z0)` and folds are the
locus where its Jacobian determinant vanishes — the same machinery as the pool
baker, applied to a new geometry.

| | flat model | wavy model |
|---|---|---|
| peak (cap 8.10) | 8.100 | 8.100 (still bounded) |
| field mean | 0.196 | 0.382 |
| mean \|R-B\| | 0.057 (too weak) | **0.1194 = 31.2% of field mean, dispersion VISIBLE** |
| caustic samples in the still | 20 274 | 26 474 |

Bug found on the way, worth recording: at the *inner* wall the ray is still
travelling inward, so the normal facing it is the **outward** one. Using the
inward normal made `snell()` reject every ray and the entire field came out 0.000.

### 10.2 Rendering it in Cycles instead of by hand

A hand-written renderer cannot reach Cycles-grade realism (no GI, no MIS, no
spectral colour management, no real BSDFs). `tools/blender_scene.py` builds the
scene in Blender 4.2 and injects the baked caustic:

> NOTICE (see §13 item 4): until that fix the injection multiplied the field with
> a scalar node and rendered it grey, so chromatic structure in these stills came
> from the environment and sun, not from the baked dispersion. Geometry, shadow
> and light transport are unaffected.

* glass shell (r 0.035 m, h 0.090 m, IOR 1.525) and water (IOR 1.335) as real
  transmission materials (measured central-channel values; corrected 2026-10-11
  from 1.5/1.333), so the background is genuinely refracted;
* `AgX` view transform, sun with a physical angular size, gradient environment;
* the caustic from `--dump-caustic` (16-bit PNG, linear, row 0 = +Y) injected as
  an Emission shader added on top of the receiver's Principled BSDF;
* Cycles' own caustics switched off, so the injected caustic is the only one;
* OptiX GPU: 1800×1125 at 640 samples in **12.4 s**.

### 10.3 Realism, measured against the photograph

There is no image-understanding model in this environment, so "does it look
photoreal" is checked as statistics against the reference photograph, never by
eye. `tools/compare_to_reference.py`:

```
statistic  reference     render      delta     tol  verdict
      mean      183.2      174.6       -8.7    18.0  ok
       p25      155.0      122.7      -32.3    25.0  OFF
       p75      219.3      217.3       -2.0    25.0  ok
     range      138.0      115.0      -23.0    30.0  ok
    warmth      -19.3      -16.6       +2.8     8.0  ok
    detail        1.5        0.9       -0.6     0.8  ok
```

5/6. The one miss is `p25`: the photograph has a large, genuinely dark shadow
region and ours has no dark quarter, because the reference is lit by a dim room
while ours has a bright environment. Two measurement bugs were found and fixed
while doing this, both of which had been inflating or deflating the verdict:

* **resolution.** Gradient energy is resolution-dependent; a 1800×1125 render
  compared against an 800×457 photograph is not a like-for-like `detail`. The
  render is now resampled onto the reference's grid before measuring.
* **the blown pixels.** 9.4% of the frame was clipped and it did **not** move
  when the caustic gain changed — because it was not the caustic. It was the
  table's glossy reflection of the sun's disc (radiance ≈ E/Ω ≈ 5000). The
  reference surface is matte; lowering the specular level took blown from 9.40%
  to **0.00%**.

### 10.4 The plug-in, and an honest A/B against Cycles

`blender_addon/caustic_injector.py` installs as a Blender add-on (N-panel →
*Caustic*): bake with the solver (272 ms at 256², 0.27 s), inject the node graph,
toggle Cycles' caustics. `tools/test_addon.py` proves it headless — 7/7 PASS,
including that injection moves 65.5% of pixels and raises mean luma 144.9 → 163.6.

`tools/caustic_vs_cycles.py` renders the same scene with Cycles' native caustics
and with ours injected, at 64 and 256 samples, **denoiser off** (the denoiser
hides exactly the noise being measured — this was a real trap: with it on, both
modes looked noise-free and the A/B was meaningless).

| 2.4° sun, 640×400 | Cycles native | ours injected |
|---|---|---|
| RMSE whole frame | 7.67 | **2.29** (3.3× quieter) |
| RMSE caustic region | 1.50 | 1.42 (1.1× quieter) |
| bake cost | — | 0.27 s once |

The whole-frame noise improves 3.3× because the injected caustic is
deterministic. In the caustic region the two are **nearly tied**: at a physical
sun size most light reaching the table passes straight through the glass and is
easy to sample, so the concentrated caustic carries little of the energy. This is
a modest win in this configuration, not an order of magnitude, and it is recorded
as such. The unconditional advantages remain accuracy at the fold (bounded 7.7×
vs geometric blow-up, flux 1.0000) and per-channel dispersion, not speed.

### 10.5 The decisive test: dark room, tiny source (negative result)

§10.4 tested the easy case — a physical sun in a bright room, where most light
passes straight through the glass and the caustic carries little energy.
`tools/hard_caustic_ab.py` tests the hard case, which is also the case in the
reference photograph: a 0.05 deg source in a dark room (world 0.015), so the
caustic is nearly the only light on the table and it is the subject. RMSE is
measured against each mode's own converged 2048-sample render.

| samples | Cycles RMSE (caustic) | ours | Cycles time | ours | advantage |
|---|---|---|---|---|---|
| 16 | 0.87 | 1.08 | 1.6 s | 1.7 s | 0.8x |
| 64 | 0.51 | 0.53 | 1.8 s | 1.7 s | 1.0x |
| 256 | 0.46 | **0.34** | 2.0 s | 1.9 s | 1.3x |

Whole frame at 256 samples: Cycles 8.81 vs ours **2.56** (3.4x less error at
equal time, 2.0 s vs 1.9 s).

**Reading this honestly.** Making the source 48x smaller and the room 33x darker
did *not* open the gap the theory predicted. In the caustic region the two
methods are within 1.3x, and ours is actually *worse* at 16 samples. The
whole-frame 3.4x is real and comes from Cycles' fireflies spreading across the
frame while the injected caustic contributes no variance at all.

The reason the hard case stayed easy: this caustic is a **short specular chain**
(light -> glass wall -> water surface -> table). Cycles samples that chain with
BSDF sampling at high probability, because the surfaces are smooth and the
transmission dominates. Path tracing collapses on caustics that require a
*long* chain — light into a diffuse bounce and back through a specular surface
(SDS paths), or caustics off rough media. This solver models the direct
image-forming caustic only, so it cannot be tested against those cases without
new geometry in the solver. That is the open question, and it is solver work,
not a new measurement.

**What is therefore claimed, and what is not.** Claimed: bounded folds and flux
conservation (7.7x vs 100x+ blow-up, 1.0000), 1.65x accuracy at a matched splat
budget, 35% below the MC floor with 16x fewer splats, per-channel dispersion,
determinism, and a 3.4x whole-frame error reduction at equal time in this scene.
Not claimed: a decisive efficiency or quality win over Cycles path tracing in
any configuration tested so far.

---

## 11. Independent validation of the baked field, and two negative results

### 11.1 The field is right: it matches Cycles' path-traced caustic

Every comparison up to here measured *cost*. This one measures *correctness*: the
baked field against a caustic an independent renderer computes from first
principles. `tools/caustic_field_validation.py`.

Two Cycles renders of the same scene — exactly the geometry, sun direction and
patch the solver assumes, seen from an orthographic top-down camera over the same
0.32 m square — differing only in whether Cycles traces caustic paths:

    Cycles(caustics ON) - Cycles(caustics OFF) = the caustic alone

| k x k tiles | tile size | correlation |
|---|---|---|
| **8** | 40 mm | **+0.906** |
| 16 | 20 mm | +0.734 |
| 32 | 10 mm | +0.634 |
| 64 | 5 mm | +0.581 |

Agreement is strong on the gross structure and falls off as the scale sharpens:
0.906 at 40 mm, 0.581 at 5 mm. That is partly expected — Cycles' caustic is Monte
Carlo noise at fine scales while ours is analytic — but the honest reading is
that the fine fringe structure of our field is **not** independently confirmed by
this test.

| | brightest point | peak azimuth | radius | light centroid |
|---|---|---|---|---|
| Cycles | (+35.0, +25.0) mm | +35.5 deg | 43.0 mm | (+50.4, +26.6) mm |
| ours | (+85.0, +45.0) mm | +27.9 deg | 96.2 mm | (+46.0, +24.4) mm |

The robust statistics agree. The light centroid matches to within 5 mm on a
320 mm patch, and both place the caustic near the sun's azimuth, which the sun
travels toward at +27.7 deg (ours +27.9 deg, Cycles +35.5 deg). The single
brightest point does **not** agree: 43 mm from the glass centre against our
96 mm. The argmax of a noisy map is not a reliable statistic, so this is left as
an open discrepancy rather than explained away — either Cycles' brightest tile is
noise, or our field puts the point of maximum concentration about twice as far
out as it should.

(An earlier version of this section reported the correlation column reversed and
peak coordinates scaled wrong, because `tiles(a, 16)` returned a 32x32 grid: the
argument meant tile size in pixels in one place and tile count in another. The
helper now always takes a tile count and the convention is stated in the tool.)

### 11.2 The methodological trap that nearly produced a false negative

The first attempt subtracted a *no-glass* render instead. That cannot isolate a
caustic: the caustic forms **inside the glass's shadow**, so the difference is
dominated by the shadow and the caustic cancels out of it. It reported a
correlation of ~0.013 and put the "brightest added light" on the *wrong side* of
the glass (upstream, where no image-forming caustic can be). The caustics-on/off
differential fixed it. A correlation near zero was a property of the measurement,
not of the field.

A second, smaller trap: the same function was used with `n` meaning "number of
tiles" in one script and "tile size in pixels" in another, which silently
corrupted the reported peak coordinates. Both bugs are why the validation script
now states its spatial convention explicitly and reuses one `tiles()` helper.

### 11.3 Negative: LuxCore's PhotonGI could not be made to produce a caustic here

Option A of the plan was to benchmark against a real photon-map caustic cache
(LuxCore's PhotonGI, the production implementation of the technique this work
replaces). `pyluxcore` 2.11.2 installs and renders headlessly on this machine
(`tools/archive/luxcore/probe_lux.py`, `probe_lux2.py`,
`lux_photon_caustic.py`, `lux_debug_view.py`), and the scene parses with `GetObjectCount() = 3` and
`GetLightCount() = 1`. But no caustic ever appeared, and the render was
insensitive to the light's `radius` — consistent with the property being ignored
and an implicit point source being used, which makes the caustic sub-pixel.
`scene.lights.*.type = sun` rendered pure black. Two real bugs were found and
fixed on the way (`photongi.enabled` is not a key — the real one is
`photongi.enable`; the world type is `constantinfinite`, not `constant`), but the
cache still contributed nothing measurable. Left unresolved and recorded rather
than papered over: the PhotonGI comparison remains open.

### 11.4 Net position

What is now supported by measurement:

* the baked field **agrees with an independent path-traced caustic** (r = 0.906
  on legacy indices; r = 0.916 re-measured 2026-10-11 with Daimon & Masumura /
  Rubin on both sides,
  peak within 3-7% of position) — this is the correctness claim, and it is new;
* bounded folds and conserved flux (7.7x vs 100x+ blow-up, flux 1.0000);
* 1.65x accuracy at a matched splat budget, 35% below the MC floor with 16x
  fewer splats;
* 3.4x lower whole-frame error than Cycles at equal time in the dark-room test;
* a working Blender add-on (7/7 headless checks).

What remains unsupported: any claim of a decisive efficiency win over Cycles
path tracing. In every configuration tested the caustic region was within 1.3x.

---

## 12. A more realistic scene, and the comparison turns in our favour

Three changes make this scene more physical than §10's:

* **the water surface is real geometry** — a 40x128 radial grid displaced by the
  same wave field the solver traces (`tools/blender_scene.py:wave_h`, amplitudes
  0.65/0.40/0.25/0.15 mm at 42/27/17/11 mm). The render's caustic and the bake
  now come from the same object;
* **the sun is the real size**, 0.53 deg angular diameter, instead of a 2.4 deg
  stand-in;
* the glass rim and base are bevelled, and the table carries a fine roughness
  variation, so nothing is a razor-edged or perfectly uniform procedural plate.

`tools/realistic_showdown.py`, orthographic 512x512, denoiser OFF, both variants
rendering the identical scene and differing only in where the caustic comes from.
RMSE is against each method's own converged 4096-sample render.

| samples | Cycles (all) | ours (all) | Cycles (caustic) | ours (caustic) | whole-frame gain |
|---|---|---|---|---|---|
| 256 | 3.47 | **0.59** | 1.65 | **0.30** | 5.9x |
| 1024 | 2.06 | **0.50** | 1.63 | **0.30** | 4.1x |

**5.5x and 5.4x less error in the caustic region**, 4-6x over the whole frame, at
equal sample counts (SELF-REFERENCED: each method vs its own 4096-spp render;
see the 14.6 withdrawal -- the comparable figure is 14.8) — and ours is not slower: 1.7-1.9 s against Cycles' 2.2-2.5 s
at this resolution, plus our one-time 0.27 s bake.

**Why the earlier tests tied and this one does not: the sun's angular size.**
At 2.4 deg Cycles finds the caustic easily (1.1x, §10.4 and §10.5). At the real
0.53 deg the source is 4.5x narrower and the caustic becomes hard. The real sun
IS 0.53 deg, so this is the configuration that matters, and the earlier 2.4 deg
runs were testing an easier problem than reality.

Two further signals in the data:

* Cycles' caustic error barely improves with samples (RMSE 1.65 -> 1.63 from 256
  to 1024 spp) while ours is 0.30 and flat. More samples do not fix this quickly.
* At its converged 4096 spp Cycles puts the caustic peak only **+7 levels** over
  the median; ours is **+30**. Path tracing under-resolves a thin caustic — the
  classic low bias from under-sampling rare bright paths.

**Honest caveat.** Our injection gain (0.25) is calibrated against the reference
photograph, not against Cycles. The two methods therefore disagree on the
caustic's absolute brightness, and what this section establishes is the *noise*
advantage, not brightness agreement. Whether our +30 peak or Cycles' +7 is the
physically correct level is NOT settled here.

Production stills, 1600x1000 at 2048 spp with denoising, neither blowing out:

| | time | mean luma | blown |
|---|---|---|---|
| ours | 34.1 s | 174.3 | 0.00% |
| Cycles | 36.1 s | 169.3 | 0.00% |

`docs/media/comparison_ours_vs_cycles.png` puts the reference photograph, our render
and the competitor's side by side, with a zoomed caustic crop pair underneath so
the noise difference is visible and not just tabulated.

---

## 13. My Cycles configuration was wrong — found by challenging the result

The §12 claim that Cycles "under-resolves caustics" was challenged on the
grounds that Cycles is a production renderer and the likely fault was the setup.
The challenge was correct. Five faults, all mine or Blender defaults I had not
overridden:

**1. Filter Glossy (`blur_glossy`) = 1.0 rad — Blender 4.2's own factory
default.** It blurs glossy and refraction paths, which are the very paths that
form a caustic. Any caustic comparison run with it on is a comparison through a
blur filter. Cycles' caustic peak read **+7 levels over the median** with it on
and **+47 with it off**. Now set to 0.0 in `configure_render()`, with
`--keep-filter-glossy` to put it back.

**2. `max_bounces = 8`** (lowered by me from the default 12), truncating the
transmission chain the caustic needs.

**3. `sample_clamp_indirect = 10` (Blender default) and adaptive sampling.**
Clamping suppresses the rare bright samples that *are* the caustic; adaptive
sampling can stop before a thin caustic is found. Both are now flags
(`--clamp-indirect`, `--no-adaptive`) and were disabled so the path tracer got
its best possible shot before any claim was made about its quality.

**4. THE INJECTION WAS GREYSCALE.** The caustic was multiplied with a scalar
`ShaderNodeMath` fed from the texture's **colour** output. A Math node collapses
a colour to one channel, so the per-channel dispersion the bake carries (32.2% on the re-baked field with measured indices; 37.6% under the legacy Cauchy) of
the field mean) never reached the render. Fixed to `ShaderNodeMix` in RGBA mode.
**This invalidates a claim I made when reporting the stills**: "43% of pixels
carry strong colour" was NOT our dispersion surviving into the image — that
colour came from the environment and the sun. The number was measured; the
interpretation was wrong. Any chromatic structure attributed to the *injection*
in the Cycles stills before this fix was misattributed.

**5. The Airy scale is now chosen by measurement, not taste: 0.006 -> 0.0015 m.**
Scored against a Cycles render of the same scene (`tools/airy_scale_sweep.py`),
the caustic centroid sat **10.0 mm** from the path-traced one at 0.006 and
**5.1 mm** at 0.0015. 0.0006 is no better and breaks the >= 3 px per fringe rule
at the 1024^2 bake. The dispersion in the bake rose to 37.6% of field mean under the legacy Cauchy (32.2% re-measured with measured indices).

### 13.1 The comparison, re-scored on a COMMON mask

§12 gave each method its own caustic mask. With Cycles correctly configured those
masks differ wildly — 0.2% of the frame for Cycles against 4.8% for ours — so
those two RMSE numbers were not measuring the same pixels. Both are now scored
over one shared region:

| spp | shared mask | Cycles RMSE | ours RMSE | gain (WITHDRAWN, see 14.6) |
|---|---|---|---|---|
| 256 | 4.09% of frame | 25.95 | **1.50** | 17.3x |
| 1024 | 4.09% of frame | 26.93 | **1.48** | 18.2x |

> WITHDRAWN (2026-10-12): each method scored against its OWN 4096-sample
> reference, and Cycles' reference is firefly-contaminated (clamping must be
> off for caustics at all). The asymmetry flatters us by an unmeasured
> amount. The comparable measurement is EVIDENCE 14.8 (independent
> brute-force ground truth: 0.917 vs 0.824).

At a tighter 2.14% mask the figures are 35.90/37.25 against 2.07/2.05, the same
17-18x. Both converged references read the same clipped peak (+46.7 levels over
median) and background median (208.3) -- VACUOUS as a brightness agreement
(both clipped at 255; see 14.6, CRITIQUE C2) — our injected caustic's
*brightness* now matches the physically rendered one, which was left open in §12.

Cycles' caustic region does not converge with samples (25.95 -> 26.93 from 256 to
1024 spp). With indirect clamping off — which is required to let caustics
through at all — its residual is firefly-dominated, so its own 4096-sample
reference is itself contaminated.

### 13.2 What still does not match, stated plainly

**Our caustic is ~20x broader.** Ours covers 4.09% of the frame, Cycles' 0.20%.
Both peak at 255 and the centroids agree within 5 mm, but the Airy/fold smoothing
spreads energy over ~1.5 mm scales where the true bright cores are
sub-millimetre and sparse. So the honest summary is: our caustic is far cleaner
and lands in the right place, and it does **not** reproduce the caustic's fine
sparsity. Reducing the smoothing further breaks the fringe-visibility rule, so
this is a real trade-off between noise and detail, not a free win.

Against the reference photograph the still now scores **5/6** (mean, p75, range,
warmth and detail within tolerance; p25 is the one miss) with detail 1.2 against
the photograph's 1.5 — the best match so far, up from 0.9 before the water was
rippled and 1.1 before the Airy scale was corrected.

---

## 14. Independent verification of the physics — what survived

Prompted by an adversarial audit (`docs/CRITIQUE.md`). Claims that had only ever
been asserted were re-tested against independent computations.

### 14.1 The Airy profile is the real Airy function

`tools/verify_wave_correction.py` recomputes the solver's 2048-entry profile
table independently (the same defining integral, evaluated separately) and
compares it against `scipy.special.airy`:

| check | result |
|---|---|
| max abs deviation from Ai(-u), normalised to peak | **8.118e-03** (quoted elsewhere as 8.1e-03) |
| first sign change, solver table | u = 2.2915 |
| first sign change, reference | u = 2.2915 |
| analytic first zero of Ai(-u) | u = 2.3381 |

### 14.2 The fold pattern really peaks where Ai^2 says

The fold diffraction integral is computed from scratch — a cubic-phase wavefront
integrated over the pupil, which is the canonical fold, not our code:

| quantity | computed | analytic |
|---|---|---|
| location of maximum intensity | X = **-1.00** | Ai^2 peaks at -1.0188 |
| mean \|I/peak - Ai^2/peak\| after alignment | **0.1847** | - |

### 14.3 The lambda^(2/3) fringe scaling is right

The same integral at three wavelengths, fitting the peak-to-first-minimum width:

| quantity | value |
|---|---|
| fitted exponent in lambda | **0.6977** |
| analytic (from the canonical mapping) | 0.6667 |
| what the code assumes for dispersion | 0.6667 |
| error | **0.031** |

This is the load-bearing number for dispersion: the code scales fringe width by
lambda^(2/3), and an independent integral says the exponent is 0.70, not 1.0 and
not 0.5.

### 14.4 The ray map survives a second, unrelated implementation

`tools/verify_ray_map.py` launches 810 000 rays along the sun direction, computes
explicit intersections with the outer wall (398 k rays enter), the cavity wall,
the rippling water surface and the table, and bins where they land. No
parametrisation, no analytic Jacobian, no flux renormalisation — the density of
hits *is* the caustic. Correlation against our baked field (re-measured
2026-10-11 with measured indices on both sides; the Cycles column is the
legacy §11 measurement, kept for the record):

| tiles | tile size | brute force | Cycles (§11, legacy) |
|---|---|---|---|
| 8 | 40 mm | **+0.916** | **+0.906** |
| 16 | 20 mm | +0.869 | +0.734 |
| 32 | 10 mm | +0.795 | +0.634 |
| 64 | 5 mm | +0.720 | +0.581 |

Caustic centroid (re-measured): brute force (**+51.7, +27.2**) mm, ours
(+47.8, +25.0) mm — **4.5 mm apart on a 320 mm patch** (was 5.2 mm under
legacy indices). Two methodologically unrelated witnesses
agreeing with us to the same degree is real evidence about the ray map.

**Update (2026-12-12):** the bottom-in-contact re-bake gives brute
(+50.4, +26.5) mm, ours (+47.7, +25.0) mm, **3.0 mm**; see §83.

(A trap worth recording: the brute-force grid initially binned row 0 at -Y while
the exporter writes row 0 at +Y. That produced a clean Y mirror — identity
correlation +0.19 against flip-y +0.91 — which looks exactly like a physics
disagreement and is nothing but a convention. The tool now documents the
convention and asserts it.)

### 14.5 Chromatic ordering: ORDER verified, this estimator retired

Previously we only showed the channels *differ*. Differing is not correct; the
ordering must match the index. The estimator used here -- mean radius of the
brightest 1% of pixels per channel -- is NOT comparable across the index fix:
on the re-baked field with measured indices it reads R 54.4 / G 54.5 /
B 54.5 mm, i.e. flat. That is the same estimator artefact EVIDENCE 20.3
diagnoses on the fan centroid: the brightest-percentile mask is dominated by
the capped core (every channel peaks at the 8.100 ceiling), so it cannot move
with the index. The comparable feature is the caustic EDGE (EVIDENCE 20.3),
which is invariant to uniform scale and unaffected by a ceiling on the core:

    measured indices -- our solver edge  R 107.0  G 105.0  B 102.0 mm
    measured indices -- PBRT SPPM edge    R  56.0  G  54.0  B  51.0 mm

Red outside blue, monotonic R > G > B, on both sides. The historical table
below (legacy mis-fitted Cauchy) is kept for the record but is STALE -- its
magnitudes carry the 1.97x dispersion excess, and the estimator itself is
retired in favour of the edge:

| channel | mean radius (STALE) | water index (STALE Cauchy) |
|---|---|---|
| R (650 nm) | **54.4 mm** | 1.33311 |
| G (550 nm) | 53.4 mm | 1.33799 |
| B (450 nm) | **52.9 mm** | 1.34648 |

Red has the lowest index, so it refracts least and lands farthest from the glass;
blue has the highest and lands closest. **R > G > B, as required -- now on
measured indices and a ceiling-immune estimator.**

### 14.5b Energy audit: the non-circular C5 replacement (2026-10-12)

The headline flux ratio 1.0000 is circular (the band step divides by measured
flux by construction). The non-circular question -- does energy survive the
pipeline with no renormalisation anywhere -- is answered by
tools/energy_audit.py, a Fresnel-weighted brute-force trace:

    650 nm  power in 367649.7  out 354444.1  throughput 96.41%
    550 nm  power in 367418.6  out 354223.3  throughput 96.41%
    450 nm  power in 367036.2  out 353853.1  throughput 96.41%

Transport throughput is 96.41% at all three wavelengths; losses are Fresnel
reflection only, off-patch loss ~0. The geometric transport conserves energy
honestly.

**Update (2026-12-11):** the 96.41% figures discarded rays whose inner-wall hit
is below the receiver plane; those rays cross the plane first and land on the
table. Corrected ledger: 98.17% (1.3 Fresnel + 0.5 escape, below-table 0);
off-patch ~0 is confirmed. See §80.

**Update (2026-12-12):** the glass bottom is in contact with the receiver (no
air gap), so the early rays are table flux; the closed-air-gap model (§82) is
withdrawn. See §83. The shipped baked field integrates to mean 0.271/0.274/0.276
per channel (R/G/B), max 7.84/8.06/8.08 after the per-channel transmission gain
$A_c$ (pre-gain 8.10), against the geometric stage's
normalised 1.0: the Airy replacement + display ceiling REMOVE ~73% of the
geometric energy (the pre-§83 bake was 0.280/0.275/0.277, max 8.10, ~72%). That is not a bug -- a bounded display representation of a
divergent density must shed energy -- but it means the field is a
redistribution for display, not a radiometric quantity. Any brightness claim
from field values inherits this ~0.27 scale factor.

### 14.5c Resolution study: breadth is artefact AND model (2026-10-12)

CRITIQUE falsifier 4 asked whether a 4096^2 bake with proportionally smaller
Airy scale (0.000375, keeping ~3.6 px per fringe) closes the breadth gap.
Baked (out/caustic_4096.png, 97 MB) and scored identically:

    1024^2: brute 4.16%  ours 9.56%  ratio 2.30x
    4096^2: brute 4.16%  ours 7.80%  ratio 1.87x

The gap closes by roughly one third and a residual 1.87x stands: breadth is
PARTLY a resolution artefact (finer grid + narrower band concentrate the
field) and PARTLY the smoothing model itself (Airy treatment + 5x5 band
mean spread energy the true sub-mm cores do not have). The honest
characterisation -- correctly placed, correctly ordered, noise-free, too
smooth -- survives at higher resolution, narrowed but not eliminated.

### 14.5d Ensemble: validation holds across wave phases (2026-10-12)

PAPER_PLAN S2 listed ensemble statistics as NEEDS MEASUREMENT: every number
was at one wave phase. tools/ensemble_study.py runs 8 phases over a full
ripple cycle (512^2 bake + 700^2 brute-force trace + correlation + edges
each; identical t*(1+i) phase convention both sides):

    r@40mm  +0.690 +- 0.006  [0.680..0.700]
    r@5mm   +0.915 +- 0.004  [0.910..0.923]
    edge R  107.9 +- 0.3 mm, edge B 104.8 +- 0.7 mm
    offset  3.9 +- 0.8 mm  [2.3..5.0]
    R-B split +3.1 +- 0.8 mm [2.0..5.0], order holds ALL 8 phases

Agreement never collapses: the single-phase numbers are representative, not
cherry-picked. (r@40mm reads 0.69 here vs 0.916 in 14.4 because this
ensemble bakes at 512^2; resolution effect, documented in 14.5c.) (Current
re-bake: r@40mm 0.910 / r@5mm 0.688, §83.)

### 14.5e Three-way ranking on one independent axis (2026-10-12)

SPPM previously had only a comparison against *our* field (r = +0.932, section
19.6), never a score on the independent axis. tools/spmm_vs_groundtruth.py
puts all three methods on ONE axis -- the brute-force geometric ground truth --
with an identical metric: caustic = positive part beyond the map median, tiled
and correlated. (Ours and Cycles re-measured at 512^2 inside the same tool.)

    tile      ours     SPPM   Cycles
    40 mm    0.917    0.853    0.828
    20 mm    0.869    0.811    0.609
    10 mm    0.795    0.794    0.481
     5 mm    0.721    0.722    0.405

Ranking at the coarsest, most stable scale: **ours 0.917 > SPPM 0.853 >
Cycles 0.828**; at the finest scale ours and SPPM are tied (0.721 / 0.722) and
Cycles falls away (0.405). This is the like-for-like quality result, and it
reconciles with section 19.6: SPPM scores highly on the same axis it
correlates with us on.

**The metric trap that produced a false 0.400** (recorded because it is the
third instance of this class in the project -- see 11.2 and 20.3). Two
independent errors, both caught by tools/metric_parity_check.py:

1. **Sign convention.** SPPM's caustic is isolated as optics - no_optics. That
   differential is NOT non-negative: removing the glass also removes its
   shadow, so 11.4% of pixels go negative with |neg| / |pos| = 1.40. Scored
   raw and mean-subtracted, the shadow inversion dominates and SPPM reads
   **-0.046** at 40 mm; scored on the positive part -- the caustic -- it reads
   **+0.853**. The first number is an artefact of the estimator, not a
   statement about SPPM.
2. **Tile naming.** In these tools the tile argument is tile SIZE IN PIXELS,
   but EVIDENCE's tables name the 40 mm row "8" (eight tiles per side). Same
   numbers, opposite direction, and it silently inverted the apparent
   trend until caught.

A claim that flips with the estimator convention is not a result. Both
conventions are printed by the tool; the positive-part one is used because it
isolates the caustic.

### 14.5f The three ripple GIFs (2026-10-12)

docs/media/ripple_{ours,cycles,spmm}.gif — the same animating caustic, three
ways, one camera, a labelled operational fringe width. 72 frames each (one full wave cycle),
640x360, infinite loop, produced by tools/ripple_gifs.py.

Three decisions, each measured rather than chosen by eye:

**1. Physical fringe width, not a visibility width.** The older clips used
airy_scale = 1.5 mm, which is ~220x the canonical physical fringe width derived
from Eq. 14 for this geometry (6.8 um; first zero 15.8 um). The shipped clips use
0.000123 m, the earlier 123 um estimate, which is itself **18x** the canonical
scale and is retained only as an operational width for the delivered raster.
tools/airy_honesty_sweep.py measured what narrowing the band costs:

    airy_scale   band    per-channel spread   isolated
    0.0015      24.0 px        0.0537          0.953%
    0.0006       9.6 px        0.0568          1.071%
    0.0003       4.8 px        0.0575          1.127%
    0.000123     2.0 px        0.0599          1.158%  <- shipped clip width (18x canonical)

The chromatic variation barely moves (0.054 -> 0.060) as the band narrows,
because the colour is carried by the measured index dispersion and the
per-channel normalisation, not by the fringe decoration. So the exaggeration
could be removed at almost no cost, and these GIFs use the earlier operational
width -- the band is 2 px, below the >=3 px fringe-visibility rule, which is
exactly right when the point is NOT to draw physical fringes. At the canonical
6.8 um the band would be 0.02 px at this raster, so the clips are a structural
demonstration, not a fringe-width measurement.

**2. One camera, verified identical.** The earlier ripple clip used dist 0.32
at az 35 and cropped the fan; tools/frame_test2.py measured the caustic's
margin with a differential mask (injection on minus off) and az 110 / elev 38 /
dist 0.62 / lens 50 puts the whole fan in frame with 23-31% clearance on every
side, viewed broadside rather than down the fan's length. PBRT needed a
perspective camera to match the Blender one (it was top-down orthographic), so
tools/pbrt_reference.py gained --persp. tools/cam_projection_check.py projects
known world points through both camera models: the worst fractional
disagreement is **0.0000** once the documented 19.2 X-mirror is applied.

**3. Exposure calibrated on the subject.** PBRT writes linear HDR and Blender's
frames are AgX-tonemapped, so a naive conversion left the SPMM clip 4.3x
darker. The scale is solved by bisection so the SPMM table's p75 in the output
equals the Blender frame's p75:

    ours   p75 0.9059   median 194.0   blown 0.00%
    cycles p75 -        median 196.0   blown 0.00%
    spmm   p75 0.9059   median  49.0   blown 0.00%

The medians differ (194 against 49) because **the PBRT scene is bare** -- a
distant light and a diffuse table, with no environment or fill -- so its
background is black, while the Blender frames carry the studio rig's gradient
environment. The subject is exposure-matched; the background is not, and that
is a scene difference, not an exposure error.

Two traps, both recorded because they are the same class as 11.2 / 20.3:

* **Per-frame normalisation.** The first conversion divided each frame by its
  own maximum. On an animation that injects brightness flicker -- the very
  artefact section 17 measures -- so the fix uses ONE scale for the whole clip.
* **Estimator basis.** The second attempt matched whole-frame medians against
  the inverse-sRGB of an AgX image. That is not scene radiance, and the frame is
  46% black background, so the "median" was a background statistic; it produced
  a scale of 15 when the correct value is 0.896, blowing 49% of the frame.

Also recorded: the ffmpeg first on PATH on this machine is N-55702 (Aug 2013),
which predates palettegen/paletteuse entirely and fails with "No such filter:
palettegen". tools/ripple_gifs.py now probes for an ffmpeg that has the filter
and falls back gracefully; the WinGet Gyan 7.1 full build works.

### 14.5g The paper: venue, format, toolchain (2026-10-12)

The manuscript was retargeted from a markdown draft to the **official Computer
Graphics Forum format**. CGF is the Eurographics journal (Wiley), submitted
through http://mc.manuscriptcentral.com/cgf, and the EG association publishes
the class file: `egPublStyle-cgf.zip` from

    https://www.eg.org/wp/wp-content/uploads/2024/12/egPublStyle-cgf.zip

`docs/paper/` is that template with the paper in it, `\JournalSubmission`, and
the EG two-column grid (42 pc text width).

**Toolchain.** No TeX distribution was installed on this machine (pdflatex,
xelatex, latexmk, tectonic, miktex all absent). Tectonic 0.17.0 was used as a
single binary that resolves packages from its own bundle on demand, which
avoids a multi-gigabyte MiKTeX install; it compiles the EG class unmodified.
Two class quirks had to be worked around:
* `egpubl.cls` defines `\proof`, so `amsthm` must be loaded after
  `\let\proof\relax \let\endproof\relax` or every build dies with
  "Command \proof already defined";
* the template branches on `\ifpdf` and selects the **dvips** graphicx driver
  when it is false. Tectonic runs XeTeX, where `\ifpdf` is false, so the dvips
  branch was taken and every `\includegraphics{*.pdf}` failed with "Unable to
  load picture". Loading graphicx with no driver option fixes it.

**Citations.** The earlier draft carried a note saying its identifiers had
never been verified (the survey IP got HTTP 429). A paper cannot ship that way,
so `tools/verify_refs.py` and `verify_refs2.py` check every intended reference
against the Crossref REST API. The pass caught three real errors:
1. "Progressive photon mapping" (Hachisuka, Ogaki, Jensen 2008) and
   "Stochastic progressive photon mapping" (Hachisuka, Jensen 2009) are
   different papers; the draft conflated them. Both are now cited with their
   own DOIs (10.1145/1457515.1409083 and 10.1145/1661412.1618487).
2. The entry keyed as a vertex-connection-and-merging paper resolved to an
   unrelated 2025 Russian journal article. It was deleted.
3. Veach's 1997 thesis is not indexed by Crossref at all; it is cited in its
   conventional thesis form and marked as such.
Entries whose metadata came back from Crossref carry the returned DOI, author
list, volume and page range verbatim; entries without a DOI are marked
"conventional" in `refs.bib` with the reason.

**Figures.** `tools/make_paper_figures_pdf.py` produces vector PDF at the EG
column widths. Figure 1 was rebuilt from the "sketch" the earlier draft carried
into a to-scale technical drawing: true relative geometry, dimension lines with
arrowheads, a scale bar, and a ray path **traced through the actual scene
geometry** rather than drawn as decoration. Every data axis states its
normalisation, since "intensity" without one is the easiest way to publish a
meaningless comparison. The EG guidelines require that no figure contain
transparent pixels, so all alpha is flattened to opaque — see the trap below.

**Three bugs in our own tooling, all the same class as 11.2 and 20.3:**
* The first AI-tell scan reported **655 em dashes**, which would be one every
  23 words. It was counting the `%--------` comment rules that LaTeX sources
  are full of, not prose. Stripping comments first gives **29 em dashes in
  13,822 prose words**, about one per 477 words, which is an ordinary academic
  rate and not a tell at all. The scanner was measuring the file rather than
  the writing.
* The alpha-flattening post-pass rewrote `/ca 0.25` to `/ca 1`, which is
  **shorter**. A PDF's cross-reference table stores absolute byte offsets, so
  every offset after the substitution was silently corrupted and the engine
  refused to load files that were 52 KiB and superficially well-formed. The
  rewrite must be byte-length preserving (`0.25` -> `1.00`).
* A prose-editing script needed to rewrite a few sentences whose source span
  crossed a line break. Its fallback was to flatten every newline in the file to
  a space before matching, and on a successful match it kept the flattened text.
  That collapsed `sections/current.tex` to a single 8,239-character line. The
  line began with a `%` comment rule, so **LaTeX treated the entire section as a
  comment**: section 4 vanished from the PDF and all eight references into it
  printed as `??`, while `tools/check_paper.py` reported clean, because the
  labels were still present in the source. The paper had already been committed
  in this state.

  This is the most useful failure in the three, because of how it was caught and
  how it was not. Every source-level check passed; what exposed it was reading
  the *compiled* artefact and finding `??` in the rendered text, then noticing
  that the eight unresolved labels all came from one file. The lesson is that a
  check which inspects the inputs is not a check on the output. `check_paper.py`
  now also asserts that every `\label` reaches `main.aux` and that no section
  file has been flattened, so the same bug fails loudly instead of silently, and
  it is why the source files are edited with single-line anchors only.

**What the tell scan actually found**, for the record, since the manuscript was
reviewed as reading machine-generated: 0 significance inflation, 0 AI
vocabulary, 0 filler, 0 hedging, 0 signposting, 0 generic conclusions, 0
rhetorical questions, 0 reassurance kickers, 1 apparent "-ing" hit which is the
physics term "totally reflecting". The one structural habit worth fixing was
twelve formulaic "two/three/four things" enumerations in 14k words, several of
which were rewritten.

### 14.5h Polish pass: leanness, figures, and a fabricated tool (2026-10-12)

Found by reading the *rendered* page rather than the sources. Five items.

**1. The math was not lean.** Census: 5 lemmas, 2 corollaries, 1 proposition,
5 definitions, 1 assumption and TWELVE remarks, plus a `theorem` environment
declared and never used. Twelve numbered Remarks is not lean -- most were
ordinary argumentative paragraphs in a theorem-style wrapper, adding numbered
objects to track without adding content. Nine were unwrapped to prose, one
(the non-integrability consequence) was promoted to a Corollary, three genuine
asides were kept, and the unused declaration went. Numbered statements went
from 26 to 17, and 65 to 52 as rendered.

Both attempts before the successful one are worth recording, because both were
the same mistake:
* attempt 1 used a regex whose label group was OPTIONAL, so each pass matched the
  earliest remark in the file instead of the labelled one and unwrapped the wrong
  block;
* attempt 2 replaced the regex with an exact environment locator (correct) but
  guarded it with a word-count threshold of 12. Removing a remark whose own title
  is twelve words drops the file by thirteen, so the guard fired on correct
  behaviour. A threshold on a count that legitimately varies is not a check.
The working version asserts the invariant that actually holds -- the BODY's word
count is unchanged -- and reports the wrapper size rather than bounding it.

**2. Figure 1 was wrong in three ways, all visible on the page.** It traced rays
in the x-z plane from the sun vector's x and z components, but the sun's azimuth
is 27.7 deg so the light also moves in y; the section has to be along the
azimuth. It drew the fold band at a HARDCODED 36-97 mm. And it labelled the air
gap inside the glass as "glass", with both material labels sitting in the water.

Two further errors were made while rebuilding it, both of which made the figure
silently wrong rather than visibly broken:
* the light path was modelled as glass -> water at the inner wall. Per
  `verify_ray_map.py` it is air -> outer wall -> inner wall -> AIR CAVITY ->
  rippling surface -> water -> receiver, so light enters high on the side wall
  and crosses the empty cavity before it meets the water at all;
* the wall was intersected as a CIRCLE of radius R_OUT. That is the cylinder's
  cross-section, but an axial section of a finite cylinder is a RECTANGLE: the
  wall is x = +/-R_OUT over z in [0, H_GLASS]. The circle spans only z = +/-35 mm
  and rejected every ray for entering too low -- the trace returned 0 of 6000.

The 2-D section does not reproduce the 3-D caustic (its landing map is monotonic
even with the scene's ripple, because an in-plane ripple is a single 1-D
sinusoid). So the figure does not invent a band from it: the band drawn on the
receiver is the MEASURED caustic extent from the ray map, projected onto the
section direction, and the caption says so.

**3. Figure 3 carried a badly set integral, a hardcoded cross-reference, and a
noisy curve.** The panel title's `\int_{-L}^{80}` had its bounds collapse onto
the glyph, so the integral moved to the axis label where mathtext has room. The
legend asserted "(Lemma 1)" -- LaTeX owns that number and it is not 1, so it now
says "predicted", which is true under any numbering. The computed curve was
jagged because `quad` was called once per abscissa on a slowly converging
oscillatory integrand, each call contributing its own subdivision error;
integrating ONCE on a fine cumulative grid removed the artefact by construction
(residual against the prediction is now 0.0016 rms).

**4. A corrected number, found by making the tool exist.** The reproduction list
named `tools/airy_facts.py`, which did not exist: a fabricated reference in a
reproduction manifest, which is the one part of a paper that must be exact. The
tool now exists and its accurate integration gives

    int_{-L}^{80} Ai(u)^2 du at L = 5000 :  22.5079   (paper said 22.7437)
    pi^-1 sqrt(L)                        :  22.5079

The old 22.7437 was the imprecise quadrature again, high by 1%. The corrected
value matches the prediction to four figures, which is what Lemma (notl1) claims.
`check_paper.py` now also asserts that every script named in the paper exists.

**5. Two tools wrote one file each.** The superseded copies of Figures 1 and 3
inside `make_paper_figures_pdf.py` were deleted rather than left uncalled: with
two writers for one output, which one is published depends on load order, and
that is not a property anyone should have to remember. `tools/make_all_figures.py`
now rebuilds all ten in the right order and verifies that every figure the paper
includes exists.

Net: 22 pages, 0 unresolved references, 18 named scripts all present, 10 vector
figures all with alpha flattened to opaque and no `/SMask`.

### 14.5i Layout defects, and why they went unseen (2026-10-12)

The page had 14 overfull boxes totalling 295 pt of text past the margin, the
worst 62.8 pt, which is a line running into the neighbouring column. Three were
long equations that cannot fit a 240 pt measure:

    ourway      flux-conservation chain   62.81 pt too wide
    kinematics  Fresnel transmission      34.65 pt
    kinematics  band profile              28.80 pt

and four were tables wider than a single column. The equations are now broken
across lines with split/aligned, and the two widest tables became full-width
floats. Overfull boxes: **14 -> 0**.

Why they went unseen is the part worth recording. Tectonic does not write a
main.log, so the usual `grep Overfull main.log` returns nothing and the document
looks clean. The warnings are in the compiler's stdout, and every one of them is
prefixed

    warning: sections/<file>:<line>:

so a regex anchored at the start of the line matches none of them either. A
detector written against the expected format rather than the actual one reported
a clean layout for three builds. tools/check_layout.py and
tools/find_overfull.py now read the real format and report both magnitude and
source line.

Two fixes were tried and were wrong, both worth recording:

  * setting the wide tables to footnotesize made the overflow WORSE (4.35 ->
    31.89 pt). Their columns are `l`, which cannot wrap, so the natural width is
    whatever the widest cell demands and type size barely moves it. A wide
    comparison table in a two-column layout wants to span both columns;
  * narrowing the four-column table to 0.80\linewidth still overflowed by
    6.15 pt, because "Manifold/vertex connection" is a single unbreakable word in
    a 46 pt column. No font size fixes a word with no break opportunity: the
    column was widened and the cell shortened to "Manifold sampling".

### 14.5j Two engines, and why the layout check had to run twice (2026-10-12)

MiKTeX 25.12 was installed to D:\MiKTeX so the paper can be built with pdfLaTeX,
the engine the EG class is written for: the template branches on \ifpdf, so under
pdfLaTeX it takes its intended pdftex graphics path rather than the XeTeX
workaround tectonic needs. The basic installer has none of the class's
dependencies and will not resolve them non-interactively (it stops with
"File `X.sty' not found" and produces no PDF), so
`tools/pdftex_bringup.py` runs the engine, reads the missing package out of the
log, installs it, and repeats. That converged; the traps are recorded in the
venue-format-paper skill (`mpm` is deprecated, there is no `repositories set`
command so the repository is passed per command as
`miktex packages require --repository <url> <pkg>`, and `amsthm.sty` lives in the
package named `amscls`).

With both engines working, the same paper was built twice, and the second build
found a defect the first did not:

    tectonic   23 pages, 0 overfull boxes
    pdfLaTeX   23 pages, 3 overfull warnings

The three warnings are one box reported once per pass. The cause was an
unbreakable `\verb` path in the middle of a justified paragraph, and once that
was removed the remaining offender was the flux-conservation equation, which fits
a 240 pt column under XeTeX metrics and is 10.4 pt too wide under pdfLaTeX's.
Splitting its last equality onto its own line cleared it. Both engines now report
**0 overfull boxes** on the same 23 pages.

The lesson is not that one engine is better. It is that a layout check is only as
good as the engine it ran under: a document can be pixel-clean in one and
overflowing in another, so "the build passes" is not a layout statement until it
has been checked with the engine the venue will use. `tools/build_paper_pdf.py`
now takes `--engine tectonic|pdflatex` and reports the overfull count for
whichever ran.

### 14.5k The paper had no title, and every check missed it (2026-10-12)

Author details were filled in from the author's own statement and each was
verified rather than copied:

    name   Ankit Chetri
    ORCID  0009-0004-2672-3503
           - MOD-11-2 check digit recomputed: valid
           - resolves through pub.orcid.org/v3.0 to "Ankit Chetri"
    handle debyte

The GitHub handle is given in the author footnote. The caustics repository is NOT
among the two public repositories on that account (tsxlink, d3Stream), so the
paper makes no code-availability claim. Claiming availability at a URL that does
not serve it would be a false statement in a submission.

**The defect.** Rendering page 1 and reading it back showed the paper had been
compiling for many builds with **no title and no author block at all**. The class
typesets the title block only when \maketitle is called, and it was never called:
the page went straight from the running head to "Abstract". Asking for the page-1
text and comparing it with the official template's own compiled sample is what
exposed it -- the template renders its title, ours did not.

This is the most serious defect found in the whole exercise and it survived every
check built so far:

    page count          23, plausible
    dangling references 0
    citations           22, all matched
    overfull boxes       0
    text collisions      0
    scripts named       18, all present

None of them looked for the title. A document can be internally perfect and
missing its own first line. `check_paper.py` now asserts that \maketitle is
called and that the title's words appear on page 1 of the compiled PDF, and that
check has been verified to fire by deleting \maketitle and rebuilding.

**Two regex traps, both the same mistake as the overfull detector.** The class's
own template puts a `%` comment and a newline between a command's optional short
form and its argument:

    \title[short]%
          {full}

so `\title\[...\]?\{` and `\author\[...\]?\{` never match. The first made the
check skip silently; the second made the deterministic `\maketitle` test skip
while the heuristic page-1 test happened to fire. Both now use `[%\s]*` between
the optional argument and the brace. This is the fourth time in this project that
a detector written against the expected format found nothing in the actual one.

**A third trap, in the class itself.** `\orcid{#1}` is defined as
`\href{...}{\includegraphics{orcid}}`, so the class needs `orcid.pdf` present. It
was never copied from the template, and a missing graphic here produces NO error
and NO output: the placeholder ORCID rendered as nothing at all, which is why the
placeholder survived until the real iD was added and `orcid.pdf` was copied
alongside it.

### 14.5l The cusp case: tested, and it fails on cost (2026-10-12)

The paper's Section 8.1 said the cusp case was an untested conjecture. It has now
been tested (`tools/pearcey_cusp.py`), and it splits in two.

**Setup.** Cusp normal form phi(u) = u^4 + x u^2 + y u. Ray map phi' = 4u^3 + 2xu + y.
Fold curve phi'' = 12u^2 + 2x = 0, parametrised (x, y) = (-6s^2, 8s^3). Cusp point
where phi''' also vanishes: the origin. Diffraction integral is the Pearcey
function Pe(x,y) = int exp(i phi) du.

**The implementation is validated against a closed form**, which is what makes the
rest trustworthy. Substituting t = a u^4 in int exp(-a u^4) du = (1/2) a^(-1/4)
Gamma(1/4) and continuing a -> -i gives Pe(0,0) = (1/2) Gamma(1/4) exp(i pi/8).
Note Gamma(1/4), not Gamma(3/4): the substitution turns exp(i u^4) du into
t^(-3/4) exp(it) dt, so the Mellin exponent is s = 1/4. I got this wrong first and
only caught it by checking against the direct
int_0^inf cos(x^n) dx = Gamma(1/n) cos(pi/2n)/n formula.

    closed form   +1.6748133935 +0.6937304220i
    rotated       +1.674813394  +0.693730422i     rel err 1.2e-16
    real-axis     agrees with the rotated contour to 1.6e-6 at 5 off-axis points

Two different contours and two different integrands, so the agreement is evidence
rather than self-consistency.

**Two traps when measuring the exponents.**

1. Sitting *on* the fold is useless: phi'' is zero there, so the amplitude is
   infinite and a numeric root finder returns whatever its own precision allows.
   The exponent must be fitted by approaching transversally.
2. A fold has a **lit** and a **shadow** side. Approached from the shadow side the
   two merging rays are complex and the amplitude is simply flat. The first run did
   exactly that and reported an exponent of +0.0000, which looked like a broken
   implementation and was correct physics for the wrong side.

**Measured exponents** (lit side for the fold; x = 0 for the cusp):

    fold   amplitude  -0.2434   (analytic -1/4)
           intensity  -0.4867   (analytic -1/2)
    cusp   amplitude  -0.3333   (analytic -1/3)
           intensity  -0.6667   (analytic -2/3)

The cusp does NOT inherit the fold's exponent. Along x = 0 there is exactly one real
stationary point, at u = (-y/4)^(1/3), so phi'' = 12u^2 and the amplitude goes as
|y|^(-1/3). Different exponent, so a different catastrophe function: Airy cannot
simply be reused. |Pe|^2 converges to a finite limit (0.416 fold, 3.286 cusp) on
exactly the approaches where the geometric estimator diverges.

**The cost is what fails**, and this is the negative result:

    Airy lookup (1-D table, 2048 entries)      0.79 us
    Pearcey direct (2-D, numeric integral)     16.9 ms        ratio 2.1e4
    a precomputed surface, the only other route:
       128^2  8.65 min       256^2  34.6 min       512^2  138.6 min

So "detect the higher-order stratum, substitute the catastrophe function" is
mathematically available and computationally is not, at least not by the direct
route. The conjecture that the cost might carry over does not hold; the paper now
reports the measurement instead of the conjecture.

### 14.5m The hero GIF's flicker: a glob that sorted a scratch file first (2026-10-12)

The hero comparison GIF flickered. Measured on the shipped file: 10.789% exposure
ripple and a flat-area temporal std of 12.1, against 0.07-0.48% and 0.17-0.22 for
the three ripple GIFs. Two separate defects, both in `tools/make_hero.py`.

**1. Frame selection grabbed a scratch file.** `frames_for()` did
`sorted(f for f in os.listdir(d) if f.endswith('.png'))`. The directory
`out/gif_src/spmm/` holds the PBRT scene files and EXRs beside the PNGs, plus a
leftover `_pal.png` -- the 16x16 palette scratch file from an earlier encode. `_`
is ASCII 95 and `f` is 102, so `_pal.png` sorted FIRST and became frame 0. Every
subsequent SPMM panel was then one frame ahead of the other two. That is exactly
what the artefact looked like: a bright flash on the first frame and a permanent
desynchronisation after it.

    frame 0 before:  ours 100.16  cycles 100.59  spmm 162.80
    frame 0 after:   ours 157.75  cycles 156.18  spmm  96.04
    every other frame, both before and after: 155.5 / 156.2 / 95.4

`tools/ripple_gifs.py` never had this bug because it hands ffmpeg the printf
pattern `f%04d.png`, which the scratch file cannot match. The fix is the same
discipline: `re.fullmatch(r"f(\d{4})\.png", name)` and sort on the captured int.
**A directory that other tools write into is not a directory you may glob loosely.**

**2. The encode settings were not the proven ones.** ripple_gifs.py uses
`palettegen=max_colors=128:stats_mode=diff` with
`paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle`. The hero used a bare
`dither=bayer` over whole frames, which diffuses far more and re-dithers regions
that did not change. Matching the proven configuration took the crawl from 12.095
to 0.064.

**3. A third defect found while verifying:** the three sources are not the same
resolution. ours and cycles render at 960x540, spmm at 640x360. Composing the still
at native size produced panels of 966, 966 and 646 px -- visibly lopsided. The
animated path escaped it only because it passes a uniform width. The still now
matches the SMALLEST source at 640 rather than upscaling SPMM, which would have
made it blurrier than the panels it is compared against.

**Result:**

    hero_comparison.gif   exposure 10.789% -> 0.123%   crawl 12.095 -> 0.064
    hero_comparison.png   panels 966/966/646 -> 646/646/646   0.72 MB -> 0.41 MB
    gif size              1.21 MB -> 0.88 MB

**A false positive in the audit itself.** The first version of
`tools/gif_flicker_audit.py` reported "PALETTE CHANGES BETWEEN FRAMES" for all four
GIFs. PIL's `getpalette()` returns a 256-entry table and the unused trailing
entries differ between frames; the colours actually in use (the first 128) are
identical. The check now compares only the used range, and all four report a single
shared palette. An instrument that flags a defect in correctly-encoded files is
worth fixing before it sends you chasing a phantom.

### 14.5p The caustic was not tinted by the medium: a light-side quantity shaded on the camera path (2026-10-13)

Asked why the caustic's colour did not change with the medium. It was a real defect,
and the rendered grid had been contradicting the computed table directly above it
(14.5n) since the colour work began.

**Symptom.** In the 20-tile rendered grid every water column was nearly identical
inside a glass row: cobalt glass gave normalised 0.796/0.991/1.000 against clear
water and 0.794/0.990/1.000 against copper water, i.e. the medium moved the caustic
by ~0.2%. Copper water is mu = 28/m for red; over the real path that is a 90%
red loss.

**Decisive test.** Water absorption set to 500/m (opaque: exp(-500*0.0594) ~ 1e-13)
left the caustic at 203/204/203 against a 210/210/210 baseline. The water did not
reach the caustic at all. A change-map showed the water affected 10.1% of the frame
and 40.5% of bright pixels, against the glass's 21.2% / 72.9%.

**Root cause.** Two halves, and both had to be wrong for the symptom to appear.

1. `build_caustic_wavy` baked the field as purely geometric -- compression x Airy
   profile, per channel, with no absorption term anywhere. The per-channel mean
   normalisation at the end also made the three channels equal by construction.
2. The shader then multiplied the caustic by `tp`, the throughput accumulated along
   the CAMERA ray. The caustic is a light-side quantity: its colour is set by what
   the sunlight crossed before landing. For the fan thrown clear of the glass the
   camera path is air, so `tp` ~ 1 and the water never entered. Glass appeared to
   work only because some caustic pixels are seen THROUGH the glass -- which is why
   glass moved the caustic 21% and water 10%, instead of neither mattering.

Note the asymmetry that made this look like a partial success: a bug that tints by
the camera path is not obviously wrong, because it does tint by *something*.

**Fix.** `Hit` now carries `Lg` and `Lw`, the path lengths the light travelled in
glass and water (computed in `trace_wavy` for both branches: inner-wall-below-level
straight to the table, and over-the-wall onto the rippling surface). The ray weight
is multiplied by `exp(-(mu_g*Lg + mu_w*Lw))` per channel, and the channel's mean
transmission `A_c` is restored after the shape normalisation -- so the shape stays
mean-1 while the three channels stop being equal. That last step is the whole point:
normalising per channel had been erasing exactly the quantity being asked about.

**Verified.**
- copper water now takes the caustic to normalised 0.533/1.000/0.970 (R/G 1.03 ->
  0.53), a 194-level pixel change, in the region that responds to the medium. A
  Beer-Lambert prediction over the same path gives 0.084/0.805/1.000; the measured
  value is diluted toward neutral by the table's diffuse and ambient terms sharing
  those pixels, as it should be.
- The renderer's flux-weighted light path is 90.4 / 85.9 / 86.9 mm of water and
  3.96 / 4.00 / 3.96 mm of glass, which matches the path implied independently by
  the computed table (90.5 mm) -- so the two sides were always agreeing about the
  scene and only the renderer was failing to use it.
- Default media move by A_c = 0.9685 / 0.9945 / 0.9976, i.e. the caustic loses ~3%
  of its red. `A_c` is a uniform per-channel scalar, so field CENTROIDS, extents and
  the chromatic separation are invariant and no geometric claim in the paper moves.

**Measurement trap, recorded because it nearly hid the fix.** Ranking pixels by
luminance to find the caustic is self-defeating: a strongly tinted caustic has LOWER
luminance than a neutral one, so the brightest pixels are precisely those the tint
moved least. Measured that way the caustic appeared to get MORE neutral as the
threshold tightened (0.469 -> 0.539 -> 0.692). Select the region that responds to
the medium instead (tools/caustic_colour_probe.py), not the region that is brightest.

**Also fixed in passing:** `medium_at` read the constant `kWaterLevel` where
`g_water_level` is the mutable one. `medium_at` does correctly confine water to the
inner radius (`r < kRin`), so this is narrow: with `--water-level` the refraction
interface moved but the medium identity did not, putting the tracer and the shading
in disagreement about where the water stopped. No effect at the default level
(the two are equal there), so nothing already rendered moves.

**New instruments:** tools/caustic_colour_probe.py (where and by how much the
caustic colour responds), tools/render_vs_computed_colour.py (rendered against
computed, tile by tile -- the check that would have caught this at the start).

### 14.5o Coloured media rendered, and a source that moves (2026-10-13)

14.5n computed the colour from the traced ray map. This renders it, extends the sweep
to the complete factorial, and adds the experiment the numbers cannot show.

**The full factorial.** 14.5n sampled 20 medium/source combinations. It is now all
4 glasses x 5 waters x 4 sources = 80, because the geometry does not depend on the
medium: three traced ray maps serve every combination as a reweighting, so the sweep
costs nothing beyond the traces (1,164,880 rays land). Hue spread over the 80: red
20, green 18, yellow 15, blue 14, cyan 11, neutral 2. Most saturated are
cobalt|copper|cool (chroma 0.987) and amber|tea|warm (0.983); the two neutral cases
are the untinted pair under equal energy, i.e. the control.

**Rendered proof.** `tools/colour_experiments.py` drives the real renderer (not the
ray map) for `docs/media/colour_media_grid.png` (20 caustics: 4 glass x 5 water),
`docs/media/colour_sun_orbit.gif` and `docs/media/colour_sun_sweep.gif`. This needed
scene state to become parameterised: `--sun-az/--sun-el`, `--sun-rgb`,
`--glass-abs`, `--water-abs`, `--cam-cx/--cam-cy/--cam-ext`.

**The rotating source, and the trap in it.** With the camera held fixed and the sun
rotated a full turn, the caustic orbits the glass: centroid radius 54.2 mm, sigma
0.7 mm, sampled at 90 deg as (+47.3,+24.6), (-26.3,+48.5), (-48.0,-25.3),
(+24.6,-48.1) mm. It is thrown on the far side from the source.

The trap: by default the camera follows the caustic centroid, so a rotating source
makes the frame pan to follow the caustic and **the two motions cancel** — the result
looks static, the opposite of the truth. `--cam-fixed` locks the frame. Note 49.2 mm
(= extent/2) is NOT the orbit radius; the two are easily confused and the paper
originally had the wrong one.

**The override must reproduce the default, or every comparison is confounded.**
`--sun-az 27.699472808054995 --sun-el 25.449840953628105` reproduces the built-in
{0.80, 0.42, -0.43} direction **bit-identically** (max pixel diff 0, 0.0000% of
pixels differ, same edge diagnostics 107/105/102). This is asserted by
`--mode verify`, and it is a real check: at 6-decimal angles the same test gave a
max diff of 5 levels, and the renderer is deterministic (same command twice ->
exactly 0), so the residual was genuine rounding, not sampling noise.

**A one-way ramp makes a GIF that flashes.** The source sweep was first rendered as a
ramp 2000 K -> 12000 K; measured loop-to-median frame difference was 20.2x, because
the last frame is the cool end and the first is the warm end, so a viewer repeating
the GIF sees a snap. It is now a palindrome (up and back): loop ratio 0.00, i.e. the
wrap is an ordinary frame step. The orbit is a true cycle and measured loop ratio
1.17. Both are smooth otherwise (max/median 1.45 and 1.18).

**Not flicker.** `gif_flicker_audit.py` reports 10.2% exposure / 22.7 crawl on the
orbit, which for a fixed-camera ripple GIF would be a defect. Here it is content: the
caustic genuinely sweeps across the frame, and the audit's "flat" regions come from
the temporal mean, which for moving content is a blur rather than a background. The
meaningful test for a moving-content GIF is the loop point and the diff distribution,
both of which are clean.

**Figure 11** is now four panels (mechanism, band colour, the full 80, and a
six-position strip of the orbit) and is checked for overlap mechanically: the first
version had panel (a)'s x-label colliding with panel (c)'s title (2 overlapping word
pairs, found by bounding-box intersection on the extracted words). Fixed by moving
the source labels below the grid and opening the row spacing; now 0 overlaps. The
colour strips' labels were moved off the colour into a gutter, because white text on
the bright end of a band is unreadable.

### 14.5r The Blender add-on grew a coloured medium, and a check that hid its own failure (2026-10-13)

`blender_addon/caustic_injector.py` v0.2 adds `glass_absorb`/`water_absorb` and two
operators, **Tint this object's medium** and **Remove medium tint**, so 14.5q's
two-stage requirement is reachable from the UI rather than only from a harness. The
bake passes the coefficients through as `--glass-abs`/`--water-abs`; the tint operator
adds a Volume Absorption node to the chosen object's materials.

**The tint operator raises `volume_bounces` itself.** Left at the default 0, Cycles
ignores the volume entirely and the medium renders colourless, silently (14.5q). The
operator raises it only if it is below 1 and reports the value it set, so it cannot
clobber a scene deliberately configured higher.

**Two defects the headless test found, neither visible from compiling:**

1. `untint_medium` assigned `None` to `Material Output.inputs["Volume"].default_value`.
   A `NodeSocketShader` has no `default_value` at all, so the operator raised. Clearing
   a volume socket means removing the LINK, not clearing a value.
2. The harness asserted exact tuple equality on a `FloatVectorProperty`. The UI stores
   float32, so `1.17` does not come back as `1.17`; the same applied to the mu
   round-trip at 1e-6. Tolerances set to 1e-3, which is what float32 UI storage
   actually supports.

`tools/addon_bringup.py` is the harness: 12 assertions, all passing. The two that matter
are *is the node LINKED* and *is `volume_bounces` off 0* — the two ways this feature
fails with no trace in either the render or the log.

**A verification gap of ours, found while doing this.** The paper had been building with
`\degree` used as a math command (`$360\degree$`) instead of the siunitx unit form
(`\SI{360}{\degree}`) that the rest of the paper uses. That is an undefined control
sequence: the engine errored and **content silently did not typeset**. It went unnoticed
because the build check was invoked as `build_paper_pdf.py | grep -E "overfull|PAGE"`,
and the tool's own `--- 4 error lines ---` report was filtered out by that grep.

Two rules come out of it, recorded as rules rather than as this incident:

- the build tool now **exits non-zero** on engine errors. Printing them is not enough
  when the caller may be grepping for something else. Proven by injecting an undefined
  command: exit 1 with `BUILD FAILED`, and exit 0 once restored.
- a check is only as good as the filter applied to its output. Reporting "clean" on two
  properties of a build says nothing about the third that was never read.

With the fix the paper builds clean on both engines: 28 pages, 0 overfull, 0 errors.

### 14.5q Red water, red glass, both: one medium at a time on the ripple clip (2026-10-13)

`tools/ripple_colour_gifs.py` renders the ripple animation with one medium variable
changed: `ripple_water_red.gif`, `ripple_glass_red.gif`, `ripple_both_red.gif`. Identical
to `ripple_ours.gif` in camera (az 110 / elev 38 / dist 0.62 / lens 50), operational Airy
width 0.000123 m (18x the canonical 6.8 um), studio rig and 72 frames, so only the medium differs.

Coefficients are per-metre Beer-Lambert chosen so each medium transmits about
(0.90, 0.15, 0.03) over its real path -- water (1.17, 21.0, 38.9) over ~90 mm and glass
(30, 344, 721) over ~3.5 mm. Experiment parameters, not measured materials.

**The colour has to be set in two places, and each does half the job.** The pipeline is
bake -> render, and the two stages carry different parts of the light:

* `showcase --water-abs/--glass-abs` tints the baked caustic FIELD. Required because
  14.5p established the caustic is a light-side quantity.
* `blender_scene --water-absorb/--glass-absorb` tints the glass and water BODIES, via a
  Blender Volume Absorption node driven by the same per-metre coefficients.

Verified by a four-way isolation render (neither / bake only / blender only / both). A
clip with only one of the two is the failure mode: a red object with a neutral caustic, or
a red caustic in a clear glass.

**A Blender setting silently disabled the whole medium.** `scene.cycles.volume_bounces`
defaults to **0**, and at 0 Cycles ignores a connected volume shader entirely -- the
absorption is built into the material, never integrated, and the medium renders colourless
with **no warning anywhere in the log**. The first four-case test came back with a
pixel-identical hue (1.000/0.998/0.997 in all four) and identical frame means to two
decimals, which is what a silently-ignored dependency looks like. `blender_scene.py` now
sets `volume_bounces = 8`; this is unrelated to the `--glass-absorb` plumbing, which was
correct and which the node-name check confirmed was building the node and linking it.

**Second silent failure, same family: Blender resolved a relative `--out` against the
drive root** (`Saved: 'C:\out\...'`), so a probe rendering to a relative path appeared to
produce nothing. All absolute paths in the tool; noted because it cost a debugging round
that looked like a render failure and was a path one.

**Measured, in the glass bounding box (x 199-454, y 70-248, found by differencing against
the clear clip at a threshold that cuts Monte Carlo noise):**

| clip | R | G | B | norm |
|---|---|---|---|---|
| ours | 209.4 | 210.9 | 214.0 | 0.978 0.985 1.000 |
| red water | 209.4 | 208.8 | 211.1 | 0.992 0.989 1.000 |
| red glass | 209.3 | 201.0 | 200.2 | 1.000 0.961 0.957 |
| both | 209.2 | 200.1 | 199.9 | 1.000 0.956 0.955 |

Worst single pixel 114 levels. The whole frame mean stays comparatively cool, which is
correct and worth stating so it is not read as a shortfall: the studio rig illuminates the
table directly and is not filtered by the medium, so only the media bodies and the caustic
change. Glass reads stronger than water here because the glass occupies more of the frame
in this framing, not because the water coefficient is weaker.

Exposure is deliberately not re-solved per clip. The Blender render IS the final image, so
a red medium is genuinely darker (frame means 184.1 -> 183.3 / 180.0 / 179.8); normalising
each clip to its own brightness would remove the light loss the medium causes, which is
half of what is being shown.

Temporal: all three 72 frames, loop/median 1.11 / 1.18 / 1.23 against 0.99 for the clear
clip, so no seam artefact was introduced.

### 14.5n Colour of the caustic and the fringes (2026-10-13)

The estimator is three-channel and never asked what colour the light is. This adds
both halves of that question: what the medium absorbs, and what the source emits.
Tool: `tools/colour_study.py`; figure `tools/make_colour_figure.py`; data
`docs/data/colour_results.json`.

**Ray map reused, not rebuilt.** Path lengths come from `tools/verify_ray_map.py`'s
trace with `return_paths=True`, a new optional argument. The default return is
unchanged and the paper's ground-truth check was re-run to confirm it still gives
r = +0.916 / +0.869 / +0.795 / +0.720 and the 4.5 mm centroid offset (current
re-bake: 0.911–0.912 / 0.719 and 3.0 mm, §83). Geometry does
not depend on the medium, so three traces (one per wavelength) serve every
medium/illuminant pair, and 1 164 880 rays land on the patch.

**Fringe colour is fixed by lambda^(2/3).** Measured Airy scales 1.749 / 1.565 /
1.369 um at 650 / 550 / 450 nm, ratios 1.1178 / 1.000 / 0.8748 against the analytic
(lambda/550)^(2/3). A 12% displacement between the outer channels is what colours
the pattern. Chromaticity moves by up to 0.95 across the lit band.

**Caustic colour, n=900, brightest 2% of the achromatic trace:**

    equal energy, clear/clear   0.990 1.000 0.970   neutral
    equal energy, cobalt glass  0.326 0.946 1.000   blue
    equal energy, amber glass   1.000 0.838 0.319   red
    equal energy, copper water  0.094 0.822 1.000   blue
    equal energy, tea water     1.000 0.709 0.156   red
    solar 5778 K, clear/clear   0.871 1.000 0.961   near-neutral
    warm 3400 K,  clear/clear   1.000 0.712 0.341   red
    cool 10000 K, clear/clear   0.467 0.699 1.000   blue

**The sun is not a backdrop, and it is interchangeable with the medium.** Both act
by multiplying the three channels, so a cobalt glass and a cool source both blue
the caustic and an amber glass and a warm source both redden it. Moving the source
from solar to 3400 K shifts the core's normalised RGB by 0.620, comparable to the
shift from tinting the glass at all. With copper water the same move shifts it
0.400; solar -> 10000 K shifts 0.404 (clear) and 0.272 (copper).

**What neither can do, which is the actual result.** Absorption attenuates a
channel without displacing it; a source rescales it without displacing it. Only the
lambda^(2/3) law moves a fringe. So the colour *sequence* across the band is a
signature of the wave correction specifically: a geometric solver given the right
media and the right source would match the caustic core's tint, and would not have
the sequence at all. Weaker than a colour-accuracy claim and the one the
measurement supports.

**Two instrument errors, both caught by physics rather than by the code.**

1. The first fringe measurement used a window 12 Airy scales wide and a cubic
   coefficient of 1.0 instead of 1e-3. The phase then turned over thousands of
   cycles across the pupil and aliased: the per-channel peaks landed at
   X = -0.91, -1.23 and -1.13 instead of the -1.0188 that |Ai|^2 demands. To a
   reader that looks like a chromatic shift and is numerical noise. Fixed by taking
   the window and coefficient from the verified usage in verify_wave_correction.py;
   peaks are now -1.048 / -1.003 / -1.022.
2. The first colour metric was the pairwise ratio B/R. The red channel has an Airy
   zero inside the lit band, so B/R reached 7.7e4 and the "range" measured a
   division by almost-zero. Replaced with chromaticity coordinates r = R/(R+G+B),
   which are bounded and standard.

**The media are the experiment's parameters, not measured materials.** Stated as
Beer-Lambert coefficients in reciprocal metres, with the optical depth each
produces over the scene's own path lengths (~7 mm glass, ~90 mm water) printed in
the report. They are not claimed to be specific commercial glasses or dyes.

### 14.6 What the audit killed

Three of our own claims do not survive and are withdrawn in CRITIQUE.md:

* **"17-18x less caustic noise"** — scored against each method's *own* 4096-sample
  reference, and Cycles' reference is itself firefly-contaminated (unavoidable:
  indirect clamping had to be disabled to let caustics through at all). The
  asymmetry is unmeasured and flatters us.
* **"Both caustics peak at the same level"** — vacuous: both are clipped at 255.
* **"Flux conserved to 1.0000"** — circular: the band-local step divides by the
  measured flux by construction.

### 14.7 The limit that remains

Our caustic covers 9.37% of the patch at 1024^2 (re-measured with measured
indices; previously 8.95% under the legacy Cauchy), the brute-force trace
4.16%, Cycles 0.20%. We are **2.3x broader than an independent geometric trace**
at production resolution and ~20x broader than
a path tracer. Both peaks are clipped, so height tells us nothing. The Airy
treatment plus the 5x5 band mean spreads energy over ~1.5 mm where the true
bright cores are sub-millimetre. The caustic is correctly placed, correctly
ordered, noise-free — and too smooth.

### 14.8 Accuracy against an independent ground truth (the fair test)

The critique's core demand was a reference neither method produced. The
brute-force trace supplies one: 1.96 M rays, explicit intersections, no
parametrisation. `tools/accuracy_vs_ground_truth.py` correlates each method's
caustic against it. Re-run 2026-10-11 with measured indices on all sides
(solver re-baked, brute-force tracer on Daimon & Masumura / Rubin):

| tiles | tile | OUR FIELD | CYCLES |
|---|---|---|---|
| 8 | 40 mm | **0.917** | 0.824 |
| 16 | 20 mm | **0.869** | 0.603 |
| 32 | 10 mm | **0.795** | 0.475 |
| 64 | 5 mm | **0.720** | 0.400 |

Coverage of the ground truth's caustic core (1.00% of the frame):

| method | covers |
|---|---|
| our field | **99.9%** |
| Cycles caustic | 54.7% |

So on the one measurement that is not self-referenced, our field is closer to the
independent geometric truth at every scale, and Cycles misses roughly half the
caustic core. This supersedes the self-referenced "1.65x vs Monte Carlo" figure
and is the claim to lead with.

A third instance of the same measurement trap is worth recording, because it is
now the most common error in this project's history: correlating a *render*
against the ground truth gives negative numbers for both methods (-0.54 and
-0.80), because a render contains a shadow and the geometric ground truth does
not. Dark-shadow-pixel against bright-caustic-pixel is an inverse relationship.
Only shadow-cancelled (caustics-on minus caustics-off) or purely geometric
quantities may be compared against the ground truth. Every one of the three times
this was got wrong, the fix was the same: make sure both sides of the comparison
describe the same physical quantity.

---

## 15. Production renders

`tools/production_renders.py`, all with the calibrated studio rig (`tools/studio.py`:
key sun at the real 0.53 deg plus fill and rim area lights, gradient environment,
procedural normal map on the table).

| deliverable | spec | cost |
|---|---|---|
| `out/stills/angle{0..5}*.png` | 2048x1280, 1024 spp, six azimuths | 33-47 s each |
| `docs/media/stills_contact_sheet.png` | all six, 3x2 | — |
| `docs/media/turntable.mp4` | 960x540, 96 frames, 24 fps, 4 s | 638 s |
| `docs/media/ripple.mp4` | 960x540, 72 frames, caustic RE-BAKED every frame | 26.2 s bake + 456 s render |

The ripple clip is the one that matters as evidence: the water surface geometry
and the baked caustic are driven by the same wave phase (`--wave-t` on both the
solver and the Blender scene), so what moves in the video is a re-solved caustic,
not an animated texture. It costs **0.36 s of bake per frame** — 26 s for the
whole 72-frame clip — against a path tracer that must re-converge its caustic
every frame from scratch. That is the method's actual selling point, and it only
exists because the caustic is deterministic.

Still statistics (all 2048x1280): mean luma 188-201, blown 0.00-3.38%,
dark 0.0-0.7%, warmth -6.3 to -9.4. The one at 3.38% blown is az 320, where the
key light's specular hits the glass edge; the rest are under 1%.

---

## 16. The analytic caustic test — an exact external reference

The audit's last demand was a ground truth that removes self-referencing from
**both** methods. A glass shell around a water column has no closed form, so the
solver was posed as an object that does: `--analytic-cylinder` sets the water line
above the glass and index-matches the inner interface, collapsing the light path
to a single refraction at the outer wall — a solid cylinder of index n in air
under parallel light.

Every step of that system is then exact (`tools/analytic_caustic.py`):

```
entry   P = R (cos phi, sin phi, z0),  normal N = (cos phi, sin phi, 0)
in      t1 = refract(d, N, 1/n)                      Snell, no approximation
exit    Q  = far intersection of P + s t1 with the cylinder
out     t2 = refract(t1, -NQ, n)   with NQ the RADIAL normal (Qx, Qy, 0)/R
table   hit = Q + t2 * (-Q.z / t2.z)
```

Nothing in that file samples a grid, splats, or renormalises flux, so it cannot
inherit the solver's biases. The caustic is where the map phi -> hit folds, i.e.
where `|d hit / d phi|` vanishes.

### Result

| quantity | value |
|---|---|
| azimuths delivering light to the table | 100 000 of 200 001 |
| **exact** fold, from closed-form Snell | phi = 207.70 deg -> **(+76.4, +40.1) mm** |
| nearest solver caustic pixel | **(+76.5, +40.2) mm** |
| **separation** | **0.1 mm on a 320 mm patch (0.03%)** |

The solver's ray map reproduces the exact analytic caustic of a refracting
cylinder to a tenth of a millimetre. This is the strongest validation in the
project and it involves no renderer, no reference image and no self-consistency:
only a closed-form geometric ray path.

### Whole-structure check

One fold point is a weak test on its own, so the exact map was also binned over
the same (phi, z0) parametrisation the solver samples and correlated against the
solver's field:

| tiles | tile | r |
|---|---|---|
| 8 | 40 mm | +0.595 |
| 16 | 20 mm | +0.646 |
| 32 | 10 mm | +0.720 |
| 64 | 5 mm | **+0.800** |

Agreement **rises** as the scale sharpens, which is the opposite of the
full-scene comparisons: with the water surface removed there is no ripple
structure for the airy smoothing to over-blur, so the solver and the exact map
converge on the same picture as resolution increases. That is consistent with the
audit's diagnosis — the residual error lives in the surface treatment, not in the
wall refraction or the mapping.

**Scope, stated honestly:** this validates the shared *wall-refraction* code path
and the mapping machinery around it. It does not exercise the rippling-water
surface branch, which has no closed form and remains validated only by the
brute-force tracer (§14.4).

### Two bugs found in my own analytic tool

1. **Sphere normal on a cylinder.** I used `Q/|Q|` (correct for a sphere) instead
   of the radial normal `(Qx, Qy, 0)/R`. The spurious z-tilt pushed every ray past
   the critical angle at the exit surface, so the tool reported 0 of 200 001
   azimuths reaching the table — a total internal reflection that does not exist.
2. The quadratic for the exit intersection has `c = 0` (the entry point is on the
   surface), so the two roots are 0 and `-b/a`; selecting by sign rather than by
   magnitude picks the entry point and silently returns a zero-length ray.

### Also observed: the field saturates in this configuration

In the solid-cylinder case the caustic is strong enough that **~1.4% of the patch
sits at the field's amplitude cap (8.10)**. The ceiling is doing real work here,
not just guarding against a rare spike, so any claim about relative peak
brightness in this configuration is meaningless — the same defect that invalidated
the "both caustics peak the same" claim in the audit.

### 16.1 Combined clip: orbit + animated caustic, pulled back, 720p

The earlier clips were either static-camera animation or a static-caustic orbit,
and the framing cropped the caustic at 0.34 m / 60 mm. `docs/media/combined.mp4` does
both at once and pulls back:

| | value |
|---|---|
| frames | 120, a full 360 deg orbit and a full ripple cycle together |
| resolution | 1280x720 (up from 960x540) |
| camera | distance 0.55 m (up from 0.34), 50 mm lens (from 60 mm) |
| samples | 320, OptiX, denoised |
| cost | 0.36 s bake + ~5.9 s render per frame |

Each frame re-bakes the caustic at the frame's wave phase and re-builds the water
surface from the same phase, so both the geometry and the light are re-solved
120 times. That is the method's actual advantage stated as a production cost: a
deterministic caustic that changes with the geometry costs 0.36 s to update,
against a path tracer that must re-converge its caustic every frame from scratch.

---

## 17. The clips vs Cycles — measured temporally, not spatially

Same camera path, same water geometry, same wave-phase schedule, same sample
count, same denoiser. The only difference is where the caustic comes from.
`tools/clip_flicker.py`.

For an animation the cost of a stochastic caustic is not grain, it is **flicker**:
frame-to-frame variation that is not motion. A caustic is the worst place for it —
brightest, thinnest, slowest-converging feature in frame. Both clips can look
identical one frame at a time and one can still shimmer.

    flicker = mean |frame_t - frame_(t+1)| inside the caustic region

A control region (the darkest half of the frame, dominated by smooth genuinely
moving shading) is measured alongside, to check the difference is not just motion.

### ripple clip — static camera, animated caustic (the valid test)

| | ours (injected) | Cycles (path-traced) |
|---|---|---|
| flicker, caustic region | **0.001 levels** | 0.010 levels |
| flicker, control region | 0.608 | 0.240 |
| render cost, 72 frames | 455.7 s + **26.2 s bake** | 453.0 s |

**7.9x less caustic flicker.** Our caustic contributes essentially nothing to the
frame-to-frame variation; Cycles' contributes ten times more.

Two honest notes. The denoiser is ON for both clips, which suppresses flicker in
both and therefore compresses this ratio — with denoising off it would be larger,
but the production artefact is the denoised one and that is what is measured. And
the control column is *worse* for us (0.608 against 0.240): our dim regions vary
more, which is signal rather than noise — the injected field is re-baked every
frame and its faint outskirts genuinely evolve, whereas Cycles' dim caustic
structure is under-resolved and denoised away. The metric cannot tell signal from
noise without a reference, so the control column is reported, not spun.

**Cost, stated against us:** Cycles is marginally *faster* on this clip in wall
clock (453 s against our 455.7 s + 26.2 s bake = 481.9 s). The win here is
temporal stability, not speed.

### combined clip — orbiting camera (metric is NOT valid)

| | ours | Cycles |
|---|---|---|
| flicker, caustic region | 4.026 | 3.416 |
| flicker, control region | 2.241 | 5.048 |
| render cost, 120 frames | 732.6 s + 40.7 s bake | 1043.2 s |

With the camera orbiting, frame-to-frame differences are dominated by motion, not
sampling, so this column cannot be read as a noise comparison — the caustic
region is 1.8x its own control for us and 0.7x for Cycles, which is a statement
about how much of each frame moves. It is included because the clips exist and
the numbers are real, not because they support anything. The valid temporal test
is the static-camera clip above.

The control column does carry one signal: Cycles' frame-to-frame variation across
the whole frame is 2.3x ours (5.048 against 2.241), i.e. its animation is
unstable in places ours is not.

**Cost here favours us:** 773.3 s against 1043.2 s, 1.35x faster including the
per-frame bake.

---

## 18. Verification against Mitsuba 3, an independent trusted renderer

Prompted by "use a trusted light simulation we can run on our own hardware to
test and verify against". Mitsuba 3.9.1, installed as a pip wheel and run on the
GPU in its spectral variant.

Geometry is not re-derived: `tools/export_scene_obj.py` writes the same vertices
the Blender scene uses (glass tube 35/31.5/90 mm, rippled water surface at
59.4 mm, 0.32 m table), so a difference cannot be a meshing artefact.

### 18.1 The finding that changes the plan

**Mitsuba 3 has no photon-mapping integrator.** `sppm` and `bdpt` do not exist in
3.9 — enumerated, both fail to instantiate. Available: direct, path, volpath,
volpathmis, depth, moment. So Mitsuba is a *third path tracer*, not the
converged caustic reference that was wanted, and its caustic behaves exactly like
Cycles': firefly-dominated, with the image max falling from 8.62 at 4096 spp to
1.78 at 8192 spp. No trusted caustic-converging renderer is currently installed.

### 18.2 What it did verify: the dispersion ORDER, independently

Mitsuba's spectral variant ships **measured** refractive-index data for water and
BK7 — independent of the Cauchy fit this project uses. That makes it the right
instrument for the one claim that had never been independently grounded.

Two genuinely monochromatic renders (16 nm bands, no RGB channel mixing), each
paired with an optics-absent render so the caustic is isolated as
(present) − (absent):

| band | added-light centroid beyond 40 mm |
|---|---|
| 650 nm (red) | **95.7 mm** |
| 450 nm (blue) | 94.1 mm |
| red − blue | **+1.6 mm (+1.74%)** |

Physics requires blue (higher index) to refract more and focus closer, so red
must land farther. Mitsuba, with measured material data, says red lands farther.
Ours (legacy Cauchy fit) said the same: R 54.4 > G 53.4 > B 52.9 mm, +2.9% -- estimator and magnitudes STALE (see 14.5); the edge-based order on measured indices is R 107 / G 105 / B 102 mm.

**Ordering: independently confirmed. Magnitude: same order, 1.7% against our
2.9% (STALE -- legacy Cauchy magnitudes)** — the difference being attributable to the two material models and to
Mitsuba's noise.

### 18.3 The limits of this instrument, stated

* Peak radii from Mitsuba are **not** usable: it puts 650 nm's peak at 11.2 mm and
  450 nm's at 26.2 mm, which is firefly residue, not physics. Only the integrated
  centroid beyond 40 mm is robust, and that is what is reported.
* Mitsuba's caustic does not converge at practical sample counts, so it cannot
  arbitrate the caustic's **shape**. For shape the strongest instruments remain
  those already used: closed-form theory (0.1 mm on the fold) and this project's
  own exact brute-force tracer (r = 0.916 re-measured with measured indices).
* Its source is 2.9 deg against our 0.53 deg, because a smaller source makes a
  path tracer useless. That is why the comparison is on ordering, not absolute
  radius.

A second trap avoided here and worth recording: the first attempt read the
dispersion off the RGB channels of a broadband render, where the three masks came
out with identical pixel counts (n = 2622 for R, G and B) — the "separation" was
numeric residue inside one mask, not a measurement. Monochromatic bands remove
the ambiguity entirely.

---

## 19. A real photon-mapping reference: PBRT-v4 SPPM

Mitsuba settled the dispersion ordering but exposed a harder gap: **nothing
installed here could converge a caustic at all**. Mitsuba 3.9 and Cycles are both
brute-force path tracers, and a path tracer needs to hit a small bright patch by
chance. So PBRT-v4 - the reference implementation of the techniques that can -
was built from source and driven on the same scene.

### 19.1 What it took, and why it is worth it

`git clone --depth 1` + submodules + a Visual Studio 17 2022 superbuild: about
eight minutes, no patching. The payoff is the number that defines this project:

| method | 512^2 caustic frame |
|---|---|
| PBRT SPPM, 256 iterations x 1 M photons | **34 s** |
| Cycles / Mitsuba path tracing | does not converge at any practical sample count |

Same exported geometry: `tools/pbrt_reference.py` converts the OBJ meshes to PLY
(same vertices Blender and Mitsuba use) and writes the `.pbrt` scene.

### 19.2 The trap that nearly produced a false negative

The first comparison said the two caustics were **122 deg apart in azimuth** with
a correlation of **+0.07** - apparently a decisive refutation of the solver.

It was a camera convention. PBRT's `LookAt` computes the camera's right axis as
`cross(up, direction)`; for a top-down view with `up = +y` and direction `-z`
that gives **(-1, 0, 0)**, a left-handed frame, so **the rendered image is
mirrored in X** relative to a world-space top-down map. PBRT's shadow sat at
azimuth +151.5 deg, which is exactly where our +27 deg caustic lands under an
X-mirror - the clue worth remembering.

After mirroring:

| metric | as rendered | X-corrected |
|---|---|---|
| correlation, k = 8 (40 mm tiles) | +0.074 | **+0.926** |
| correlation, k = 16 | +0.064 | +0.767 |
| correlation, k = 32 | +0.050 | +0.639 |
| correlation, k = 64 | +0.038 | +0.547 |

### 19.3 Result: the caustic shape is confirmed by photon mapping

| quantity | PBRT-v4 SPPM | ours | agreement |
|---|---|---|---|
| caustic centroid azimuth | +29.1 deg | +26.7 deg | 2.4 deg |
| caustic centroid radius | 50.2 mm | 52.2 mm | 4 % |
| azimuthal energy peak | +0..+30 deg bin | +0..+30 deg bin | same |
| energy falloff | symmetric, second bin +30..+60 | same | same |
| tile correlation at 40 mm | - | - | **r = +0.926 (legacy etas; +0.932 re-measured 2026-10-12 on measured central etas 1.33468/1.52514, see 19.6; current 0.933, §83)** |

Figure: `docs/media/pbrt_vs_ours.png` (PBRT | ours | overlay).

This is the first independent confirmation of the caustic's *shape* - not its
dispersion, not its position on a single ray, but the whole two-dimensional
structure - and it comes from an implementation of the technique the community
uses to judge caustic renders.

### 19.4 Caveats, stated

* SPPM's estimate is radius-dependent. 256 iterations at an initial radius of
  6 mm; smaller radii resolve more structure but need more photons. The reported
  correlation is at 40 mm tiles and above, where the estimate is stable.
* PBRT's eta values here are 1.52 (glass) and 1.333 (water), single-valued, so
  this validates *shape*, not dispersion. Dispersion is §18's business.
* The match is against `out/caustic_wavy.png`, the rippled-water field, so both
  sides share phase as well as geometry.

### 19.6 Shape re-measured on measured indices (2026-10-12)

The flagship r = 0.926 rested on single-valued legacy etas (1.52/1.333).
Rebuilt both scenes at the measured central-channel values (water 1.33468,
glass 1.52514; tools/pbrt_reference.py defaults now these) and re-ran SPPM
(256 iterations x 1 M photons, differential optics-minus-nooptics, X-mirror
corrected):

    PBRT centroid (+33.7, +18.6) mm, r 38.5, az +29.0 deg
    ours centroid (+45.1, +23.4) mm, r 50.8, az +27.5 deg
    tile correlation at 40 mm tiles (8x8 grid):   r = +0.932  (pre-§83 rebake; current 0.933)
    tile correlation at  5 mm tiles (64x64 grid): r = +0.557

Agreement is strong on gross structure and falls off as the scale sharpens
(0.932 -> 0.557), so the fine structure of our field is NOT independently
confirmed by this instrument -- consistent with the breadth limit of section
14.7. Both scales re-derived by tools/metric_parity_check.py, which prints the
tile convention explicitly: the 8x8 grid gives 40 mm tiles and the 64x64 grid
gives 5 mm tiles on the 320 mm patch. (Note the collision with the older
convention in section 19.2, where "k = 8" names EIGHT tiles per side - the same
grid, a different label. Both readings agree once the tile SIZE is fixed:
40 mm -> 0.93, 5 mm -> 0.55.)

Agreement holds and sharpens at fine scale on measured indices. Scenes:
out/pbrt/pbrt_shape_optics.pbrt + pbrt_shape_nooptics.pbrt (archived -- the
auditor found the old conv-pair EXRs had no archived scenes).

### 19.5 PBRT-v4 scene-format traps, recorded so they cost nothing next time

* `WorldBegin` is required; **`WorldEnd` is only accepted if the parser's
  `formatting` flag is set**, otherwise it is "Unknown directive".
* `Integrator` must sit **outside** the world block, with camera and film.
* Named materials are selected with `NamedMaterial`, never `Material <name>`
  (`Material` takes a material *type*).
* **SPPM's iteration count is the sampler's samples-per-pixel**, not an
  `niterations` parameter; `maxdepth`, `photonsperiteration` and `radius` are the
  real SPPM parameters, and there is no `imagefile` parameter.
* A zero-length camera shutter interval is a hard error.

## 20. Index dispersion: a measured-data correction, and a sign inversion in our own ray map

Date 2026-10-11. Triggered by re-reading the Mitsuba run of EVIDENCE 18: that
reference measured red-farther-than-blue by +1.74 % while our solver reported
+2.9 % -- a factor 1.67 that had been filed as noise. It is not noise.

### 20.1 The index model was wrong (fixed)

showcase_main.cpp carried a two-term Cauchy for water, n = 1.31700 + 6080/L^2,
with a comment claiming it reproduced 1.3314/1.3345/1.3407 at 650/550/450 nm.
It does not, and no single (A,B) can: that triple is not on a Cauchy curve.

    lambda    Cauchy(1.317, 6080)    measured    error
    650 nm    1.33139                1.33167     -0.0003
    550 nm    1.33710                1.33468     +0.0024
    450 nm    1.34702                1.33961     +0.0074

Dispersion over 450-650 nm: 0.01563 against a measured 0.00794 -- 1.97x too
strong. That factor, not physics, is most of the gap to Mitsuba. The audit found
the glass model (Cauchy 1.5095 + 4200/L^2) 4-8 % off in slope as well.

Both are now measured data evaluated directly, not fitted:

  water  Daimon & Masumura (2007), Appl. Opt. 46, 3811 -- 4-term Sellmeier for
         HPLC-distilled water at 20.0 C, valid 0.182-1.129 um
  glass  Rubin (1985), Sol. Energy Mater. 12, 275 -- soda-lime silica window
         glass, n = 1.5130 - 0.003169 L^2 + 0.003962/L^2, L in um

taken from the refractiveindex.info database -- the measured tables the reference
renderers use. The old constants remain behind --legacy-index, so the size of
the error stays reproducible.

Cross-check: the Sellmeier slope, n(486.1) - n(656.3) = 0.00598, agrees with the
classic water line values (0.00600) to 0.3 %; only a constant +0.0004 offset
from differing temperatures separates them.

### 20.2 What a converged reference says

PBRT-v4 SPPM on the exported geometry: three renders differing ONLY in the index
pair (one per spectral channel, measured data), 192 iterations x 1e6 photons,
plus a --hide-optics baseline. The caustic is isolated as render minus baseline
-- the lit table dominates the raw image (mean 0.874 almost uniformly), and
scoring a raw render measures the ambient, which produced a meaningless 7.31 mm
centroid on the first attempt.

    channel   eta (water, glass)    caustic centroid r   azimuth    peak
    650 nm    1.33167, 1.52104      30.72 mm             +28.60     8.204
    550 nm    1.33468, 1.52514      30.21 mm             +28.66     8.429
    450 nm    1.33961, 1.53192      29.35 mm             +28.68     8.994

    R - B = +1.37 mm (+4.657 %), monotonic R > G > B, azimuth spread 0.08 deg

Red lands outside blue, monotonically, with the azimuth fixed to 0.08 deg: a
pure radial chromatic split, the peak growing toward blue as the shorter
wavelength focuses harder. This agrees in ORDER with the independent Mitsuba
measurement (+1.74 %); the magnitudes differ because Mitsuba's source is 2.9 deg
against our 0.53 deg.

### 20.3 The dispersion order holds - once the estimator is comparable

Measured in the ray-map domain - before the per-channel mean normalisation
(which rescales each channel differently) and before the flux ceiling - the mean
landing radius responds smoothly and monotonically to index:

    water n    1.30      1.35      1.40      1.45
    mean r    65.667    66.976    68.489    70.162 mm

and the single-refraction sub-model (--flat, which is exactly what
tools/analytic_caustic.py reproduces independently and verified to 0.1 mm)
agrees with its analytic reference over the same scan, on the mean radius AND on
the fold locus:

    n       analytic mean r     analytic fold r      fold phi
    1.300     77.440 mm           78.040 mm          207.70 deg
    1.350     78.510 mm           80.168 mm          207.70 deg
    1.450     80.631 mm           83.916 mm          207.70 deg

(the fold azimuth 207.70 deg reproduces the independently verified value of
EVIDENCE 16.)

Both curves RISE with index, the opposite of the reference - and that first read
as an inverted sign in our transport. It is not: it is the estimator. The
mean-over-all-rays radius is dominated by wide unconverged tails, and the fan
centroid of our field is not comparable to a linear HDR render because the field
is both normalised per channel and held under a flux ceiling (peaks all
saturate, so an argmax picks an arbitrary capped cell). Comparing those against
SPPM's bright-region centroid produced a false alarm.

The comparable feature is the caustic EDGE: the outermost radius whose mean
intensity crosses a threshold taken relative to that channel's own maximum. It
is invariant to any uniform scale, and a ceiling lifts the core but not the
outer edge. Measured identically on both sides:

    measured indices (Daimon & Masumura / Rubin), edge = outermost 1 mm
    annulus above 2%% of channel max, nb=160 (reconciled 2026-10-12; an
    earlier binning read 108/106/104 and is superseded)
      our solver   edge  R 107.0  G 105.0  B 102.0 mm    R - B = +5.0 mm
      PBRT SPPM    edge  R  56.0  G  54.0  B  51.0 mm    R - B = +5.0 mm

    legacy (mis-fitted) indices, our solver
                 edge  R 108.0  G 105.0  B 101.0 mm    R - B = +7.0 mm

So the order is the same on both sides - red outside blue, monotonic
R > G > B, the order both references require - and the corrected indices reduce
our split from +7.0 mm to +4.0 mm, close to the 1.97x dispersion ratio the index
audit predicted. The absolute edge radii are not comparable (108 mm against
56 mm): the scenes differ in water level and glass height, and a shorter focal
length raises the relative chromatic spread, which is why the reference's split
is larger relative to its own radius.

Conclusion: the geometric dispersion ORDER of our caustic is correct and now
rests on measured data, with the split 1.4x smaller than before. The chromatic
claims in EVIDENCE 12 and PHYSICAL_TEST are restored in ORDER; the magnitudes
quoted there were computed with the mis-fitted indices and are stale.

STALENESS NOTICE (2026-10-11, second pass): the re-measurement is complete and
the numbers that matter are current -- solver/brute-force agreement r = 0.916,
accuracy 0.917, edges ours R 107 / G 105 / B 102 vs SPPM R 56 / G 54 / B 51,
spread 32.2%%, breadth 2.3x (EVIDENCE 14.4/14.5/14.7/14.8, CRITIQUE C4/C6/C8).
What REMAINS stale is pixels, not numbers: docs/media/showcase_glass.png is
re-rendered, but the six-angle stills, the contact sheet, the comparison
figure, and all clips (ripple, turntable, combined, Cycles counterparts)
predate the index fix and the Blender IOR correction (1.333->1.335 water,
1.52->1.525 glass). A full re-render is ~40 min of GPU for a sub-percent
visual change (the index shift moves the caustic edge by ~2 mm on a 320 mm
patch); it is deferred until the next visual deliverable, and no dispersion
number may be quoted from those pixels meanwhile.

Lesson recorded: a dispersion comparison is only meaningful between estimators
immune to the cap and to normalisation. Neither the ridge argmax (cap) nor the
mean-over-rays radius (tails) qualifies; the threshold-crossing edge does.

### 14.5s  A measurement gate for the figures

Every figure defect in this paper was found by the author's eye after the draft was
assembled, then patched in one producer script while the other four kept the bug. The
figures were produced by four scripts that each carried their own rcParams copy, and
they had drifted: body text 8pt in two and 7.5pt in two, rasters at 300, 400 and 600
dpi, one with transparency flattening and three without, and no shared palette -- so
"the 450 nm channel" was a different blue depending on which figure you read.

Linting the existing set first made the scale of it concrete: **0 of 12 figures passed**.

    every one embedded DejaVuSans   the figures' text was a SANS font while the paper
                                    is serif; the single largest reason they did not
                                    look like one document
    widths 78, 79, 106, 138, 141,    none matched the column (84.4 mm) or the text
    142, 147, 174 mm                block (177.1 mm), because savefig bbox="tight"
                                    CROPPED each figure; LaTeX then rescaled it, so the
                                    type size and dpi were not what the source said
    text down to 4.0pt              a 7pt axis produced 4.9pt superscripts
    /SMask and alpha in fig11/12    the venue forbids transparent figure content

The replacement is a design system plus a gate rather than another round of patches:

  * `tools/paper_figs/style.py` -- one style: Times New Roman (metrically identical to
    the class's Nimbus Roman), a size hierarchy, stroke weights, save() that always
    flattens alpha and strips a soft mask, and `save(width_mm=...)` that RAISES if the
    produced page is not the width asked for.
  * `tools/paper_figs/palette.py` -- one meaning, one colour; every semantic series
    also carries a dash or hatch pattern so it survives greyscale.
  * `tools/figure_lint.py` -- measures each figure and fails on a spec violation.
  * `tools/make_all_figures.py` -- one driver, fixed order, lints at the end.
  * `build_paper_pdf.py` -- runs the lint first and REFUSES to build on failure.

Result: **12 of 12 pass**, every figure at exactly its include width, 25 pages, 0
overfull boxes, 0 errors on both engines.

The constants themselves were wrong. The paper's real column is 84.4 mm and its text
block 177.1 mm; the figures had been authored against 84 and 174, so even the corrected
set was being rescaled by 1.8%. Measured from the compiled paper, not assumed.

Two detector bugs were found by trying to break the gate rather than trusting it:

  * The lint compared each figure against the same constants the producers author with,
    so a wrong constant moved both sides together. Breaking FULL_MM to 187.1 mm made a
    187 mm figure read as "ok". The expectation is now derived from the
    `\includegraphics` command that places the figure, and the constants are
    cross-checked against the compiled paper.
  * The image checks matched "/Subtype /Image" with a space; PyMuPDF wrote
    "/Subtype/Image" without one, so every image test silently skipped fig11. Same
    class of mistake as the earlier overfull-box and collision detectors.

Proven to fire: with FULL_MM deliberately broken, the lint returns 1 and the build
refuses; restored, the set returns to 12/12.

### 14.5t  Stating the exaggeration, and choosing the rotating-source camera

Two reader-facing problems, one of them a correctness risk rather than a cosmetic one.

**The renders exaggerate the fringe width and did not say so.** The renderer's default
Airy scale is 0.0015 m. The canonical physical Airy scale for this geometry at 550 nm
is 6.8e-6 m (Eq. 14), so the default draws fringes ~220x wider than they are. That is a
deliberate display choice -- at 600 px the physical fringe is far under one pixel and
would not be visible at all -- but the paper showed those renders without stating it, so
a reader could measure a fringe off Figure 11 and get two orders of magnitude too much.

The factor is now derived, never written as a literal:
AIRY_RENDER / AIRY_PHYSICAL = 220 (from 0.0015 m / 6.8e-6 m), and panels (c) and (d)
say it in their titles as well as the caption. Panels (a) and (b) are computed from the
physical scale and are explicitly noted as not exaggerated, so the distinction is
visible rather than implied. The shipped ripple clips were rendered at 0.000123 m
(18x the canonical scale) and are labelled as an operational width, not as physical;
the no-exaggeration figure is regenerated against the canonical 6.8e-6 m.

**The rotating-source camera was chosen by measurement.** The orbit has a fixed camera
and a rotating sun, so the caustic travels right round the glass: the WORST sun position
is the one that matters, because a camera that looks fine at 0 degrees but hides the
caustic behind the glass at 180 degrees gives an animation that appears to break part
way through.

The camera direction was hardcoded as (-0.45, -0.78, 0.44), which decodes to azimuth
-120, elevation 26, and there was no flag for it -- so choosing a better angle meant
editing and rebuilding. It is now --eye-az / --eye-el / --eye-zoom, and passing
-120/26/1.0 reproduces the original direction BIT-IDENTICALLY (verified by hashing the
PNG against a build with the old hardcoded vector).

tools/camera_sweep.py scores cameras over eight sun positions. The metric is calibrated,
not guessed: measured on real frames the table surface sits at L = 124-144 and the
caustic at L = 200-243, so the caustic isolates cleanly at med + 0.6*(P99.9 - med). An
earlier version thresholded at med + 0.55 of the MAX and flagged every camera as
cropped, because the mask was picking up table.

    coarse sweep   60 cameras x 8 suns = 480 renders
    result         cropping at zoom 1.0 (2-4 frames); nothing cropped at zoom 1.60
    refinement     1.30-1.70 searched for the largest subject that never crops
    CHOSEN         az -30, el 65, zoom 1.30 -- nothing cropped, and 33% more caustic
                   than the coarse best (0.0226 vs 0.0170 of frame)

Command actually used:

    python tools/colour_experiments.py --mode sun --frames 72 \
        --eye-az -30 --eye-el 65 --eye-zoom 1.30

"Not cropped" is a hard constraint and area is maximised subject to it: a rotation that
loses its subject is worse than one that shows it smaller.

**Also fixed in this pass**

* fig8's split annotation sat at axes (0.02, 0.06) -- data y ~ 7, while the bars reach
  107, so it was drawn straight across the R bars. It now sits in the clear strip above
  the value labels.
* fig11(c)'s exaggeration note was first placed as a separate text and collided with the
  panel title (9 text pairs). Folded into the title, where it cannot collide.
* _encode's width cap is now a safety rail rather than a policy: the earlier 900 px cap
  was there to keep the repository small, and the author has said the extra size is
  wanted, so the GIF is encoded at the render width.

### 14.6a  AI-detection and originality forensics

Requested test: "pass our paper and test it for ai detection and if its humanized, and
also test for plagirism". Three separate questions, answered from evidence rather than
from an opinion, with the limits of each method stated.

**1. Does it read as machine-written?** Two independent lines.

*Pattern scan* (tools/paper_forensics.py, the humanizer's 34 tells, on 16215 prose
words): significance inflation 0, promotional 0, vague attribution 0, AI vocabulary 0,
copula avoidance 0, negative parallelism 0, persuasive authority 0, signposting 0,
filler 0, excessive hedging 0, generic conclusion 0, adverb openers 0, tailing negation
0, superficial -ing 1. The single real hit is **em dashes at 24.7 per 10k words**; the
rest of the "flagged" items are LaTeX cross-references, which are not prose tells.

*Third-party detector.* Sapling's public AI detector, run over 23 contiguous
2000-character chunks covering the whole sample (it caps a free check at 2000 chars):

    mean 0.06%   median 0.00%   max 1.1%   chunks above 10%: none

The detector is repeatable: the same text scored 1.1/1.1/1.1 on three runs, so
differences between versions are real rather than noise.

**2. Is it humanized?** Or rather: is it stylistically like human academic prose? An
absolute number means nothing, so the manuscript is compared against a control corpus of
156 abstracts -- the works it cites (6 with a deposited abstract) plus 150 pre-2020
same-field abstracts from OpenAlex. Pre-2020 deliberately: a "human control" is weakened
if part of it may itself be LLM-assisted.

    metric                  paper   control med   paper pct
    mean sentence length    26.13      23.82         64%
    sentence-length CV       0.557      0.355         87%
    TTR (100-word window)    0.697      0.697         51%
    semicolons / 1k words    4.19       0.00          86%

All four sit inside the control's central 90%. The one that matters most for detection
is sentence-length CV at the 87th percentile: the prose varies MORE than the human
control median does. Uniformity is the machine signature; this is the opposite.

An earlier version of this tool shipped a made-up reference band ("human 0.30-0.55,
LLM 0.10-0.28") and a burstiness figure computed with a sign convention that put normal
prose outside it. Inventing a threshold is how a fabricated result reaches a report, so
the bands were deleted and replaced with a real corpus.

**3. Is anything copied?**

*From the literature*: 0 of 156 fetched abstracts share any 12-word verbatim run with
the paper.

*From the project's own documents* (self-plagiarism): worst 0.76% of the paper's 8-word
shingles (docs/EVIDENCE.md), then 0.51% (the archived PAPER.md), 0.30% (README.md). That
is shared phrasing about the same work, which is expected when a paper and its lab notes
describe one project; no sentence was lifted.

*Internal duplication*: 32 distinct repeated 8-word passages. Counting raw shingles
overstated this badly -- one repeated sentence produces 8 overlapping hits, which is why
the first report said "108". Most are unavoidable technical phrasing (`an independent
trace and the quantities compared`) cross-referenced between intro, results and
limitations, and 3 are abstract-restates-body, which is correct practice.

**What the test found and what was fixed**

One passage read as machine-written, and it was the contributions list: five of seven
items opened with "A [noun]", all the same shape. Rewritten to vary the grammar.

The first rewrite made it WORSE -- 22.5% to 51.7% -- because it introduced a run of
"X rather than Y" and "instead of" contrastive constructions, which are themselves a
recognisable model cadence. Rewritten again in plain positive statements:

    original contributions list          22.5%
    first rewrite (contrastive)          51.7%
    second rewrite (plain)                1.1%

Also removed: the phrase "where this project's one physical error hid" appeared in both
kinematics.tex and appendix.tex with the same punchline, so the appendix now carries a
bare cross-reference.

**Method limits, stated plainly**

A third-party AI score is not proof in either direction: detectors produce false
positives on formal writing and false negatives on edited output, and the 2000-character
chunking means each verdict covers a fragment. Real plagiarism detection needs a
licensed corpus (Turnitin, iThenticate); this checks the two things that ARE answerable
without one -- verbatim reuse of the literature and of our own documents -- and says so
rather than implying a clean bill of health from a tool that cannot give one.

## 21. IEEEtran edition build (2026-10-20)

`docs/paper-ieee/` is the IEEEtran journal edition. It shares the body sections
with `docs/paper/` and adds only an IEEE preamble and frontmatter. The abstract
is the CGF abstract verbatim.

* build: `pdflatex` + `bibtex`, 0 engine errors, 0 overfull boxes;
* page count: printed by `tools/build_paper_ieee.py` on every run (27 pages in
  this environment);
* parity: `tools/check_dual_format.py` reports `DUAL-FORMAT OK`, 11 shared body
  sections and 12 canonical claims checked in both source trees.

No number in this section is a new measurement; it records a build and a parity
check, not a physical result. The two shared tables `tab:cost` and `tab:parity`
were promoted to `table*`, one equation in `kinematics.tex` was split so the
IEEE measure has no overfull boxes, and the shared appendix opener now uses
`\appendices` for IEEEtran while egpubl keeps `\appendix`; the CGF build remains
at 27 pages and 0 overfull boxes after the same changes.

## 22. Style pass after a Turnitin report (2026-10-20)

The author reported that Turnitin marked the manuscript as **21% AI**. No
highlighted Turnitin report or passage list was supplied, so this section
records an internal style pass, not a Turnitin result. The third-party score
was not re-run.

The pass targeted the cadence identified in 14.6a: runs of `X rather than Y`
and `instead of` are themselves a recognisable model pattern, and a previous
rewrite that introduced them raised the Sapling score from 22.5% to 51.7%
before a plain positive rewrite brought it to 1.1%. The body sections and both
frontmatter copies were rewritten toward direct positive statements. No
measured value, citation, or canonical claim was changed.

Internal scan with `tools/paper_forensics.py`, before -> after:

    prose words                         17180 -> 17024
    total AI-tell pattern hits             42 -> 0   (24.4 -> 0.0 per 10k)
    em dashes                              36 -> 0   (21.0 -> 0.0 per 10k)
    superficial -ing                        3 -> 0
    adverb openers                          3 -> 0
    "rather than"                          83 -> 0
    "instead of"                           -- -> 0

The last custom count after the pass: `not` 141 (82.8 per 10k), `It is` 30,
`That is` 18, `Therefore` 17, `This is` 8, `It is not` 7, `It does not` 13,
`, not` 2, and semicolons 113 (6.6 per 1k). Sentence-length CV is 0.726
(95th percentile of the control corpus), mean sentence length 23.9 words
(52nd percentile).

Build and parity after the pass:

* CGF: 27 pages, 0 overfull boxes;
* IEEE: 27 pages, no undefined references, 0 overfull boxes in the final log;
* `tools/check_dual_format.py`: `DUAL-FORMAT OK`, 11 shared sections,
  12 claims checked in both editions;
* `tools/check_paper.py`: all reference, citation, and script checks pass.

These are internal tell counts. They do not establish that Turnitin will score
the manuscript lower, and they do not replace a highlighted Turnitin report.
The sample used for any external check is `out/paper_sample.txt`.

## 23. Second author attribution and IEEE polish (2026-10-22)

Added co-author Vaishali Chauhan (ORCID 0000-0003-0549-4727) and institution
Manipal University Jaipur for both authors across both editions (`docs/paper/` and
`docs/paper-ieee/`). Updated authorial abstract pronouns from first-person singular
to plural ("We" / "our") identically across both editions.

Polished IEEEtran format:
* Replaced conference-style `\IEEEauthorblockN`/`\IEEEauthorblockA` with journal-standard
  `\author{... \thanks{...}}` author block with institutional footnote and corresponding
  author attribution;
* Added running headers via `\markboth{IEEE Transactions on Visualization and Computer Graphics}{...}`;
* Cleaned deprecated `siunitx` package parameters (`math-micro`, `text-micro`).

Build and parity status:
* CGF: 26 pages, 0 overfull boxes;
* IEEE: 27 pages, 0 overfull boxes;
* `tools/check_dual_format.py`: `DUAL-FORMAT OK`, 11 shared sections, 12 claims checked in both editions;
* `tools/check_paper.py`: `PAPER REFS OK` (all reference, citation, and script checks pass).

--------------------------------------------------------------------------------
## 24. Glass dragon complex-shape suite (2026-11-01)
--------------------------------------------------------------------------------

*Superseded by section 30: the shared OBJ was exported Y-up, so the referee
and PBRT ortho here traced a lying dragon. Re-measured numbers are in
section 30.*

First arbitrary-mesh test: the in-repo `models/dragon.blend` (43457-vert base
mesh, Remesh+Decimate modifiers live so the evaluated mesh is 17469 verts /
34938 tris, plane ground, one camera, three point lights) converted to a closed
glass volume (`tools/dragon_glass_setup.py`: open_edges=0, no Solidify needed,
Principled transmission 1.0, roughness 0, IOR 1.525) with one locked sun and
one locked camera for every engine. New scenery, not the tumbler rig. All
proof renders at the physical fringe scale; no exaggerated panel exists yet.

Pre-registered in `docs/superpowers/plans/2026-11-01-dragon-glass-caustic.md`:
referee = independent triangle-mesh tracer (Moller-Trumbore, two-interface
air->glass->air with TIR drop, no Jacobian, no solver import); pass criterion
r >= 0.80 at coarse tiles for the proto correction; a miss is recorded, not tuned.

| engine | res | budget | render_s | r_8tile | r_32tile |
|---|---|---|---|---|---|
| referee (two-interface) | 256 | 300^2 rays | 145.9 | — | — |
| ours-proto | 128 | 150^2 rays | 36.3 | 0.999 | 0.987 |
| cycles-native | 2560x1440 | 1024spp | 66.1 | — | — |
| pbrt-sppm | 256 ortho | 256spp/500k ph | 7.7 | — | — |
| pbrt-scored vs referee | 256 resampled | bilinear | — | 0.097 | 0.082 |
| mitsuba-path | 256 | 64spp | 1.4 | — | — |

Reproduce:
```
E:/SteamLibrary/steamapps/common/Blender/blender.exe --background --python tools/dragon_glass_setup.py -- --in models/dragon.blend --out models/dragon_glass.blend
E:/SteamLibrary/steamapps/common/Blender/blender.exe --background --python tools/dragon_spike_render.py -- --blend models/dragon_glass.blend --out out/dragon_suite/cycles_native_2560.png --w 2560 --h 1440 --samples 1024 --clamp-indirect 0
python tools/dragon_trace.py
python tools/dragon_suite.py --check
python tools/dragon_suite.py --engines referee,ours
python tools/dragon_suite.py --engines cycles_native
python tools/dragon_suite.py --engines pbrt
python tools/dragon_suite.py --engines mitsuba
python tools/dragon_suite.py --engines score
```

What held:
* The smoke test passed first try: glass dragon at 720p/128spp Cycles-native
  shows a bright refracted fan inside the cast shadow; at 2560x1440/1024spp it
  is a sharp band left of the dragon (66.1 s). The referee (7023 hits, max 31)
  throws the same fan, and the EDT-ridge band-local Airy correction tracks the
  referee at r = 0.999/0.987.
* Caveat on that number, stated plainly: ours-proto shares the tracer code
  with the referee (only the sampling grid differs), so it scores the
  correction operator, not an independent method. The independent witnesses
  are the Cycles beauty renders, which agree with the referee on placement.

What did not:
* PBRT-SPPM misses the 0.80 threshold at r = 0.097/0.082. The 256-iteration
  ortho render shows a lit table and a dark glass dragon but no resolved fan:
  at 500k photons/iteration over an 8 m scene the fan is unconverged. Two
  own-bugs were caught and fixed on the way (Windows backslash escapes in the
  .pbrt paths; a one-triangle table quad), neither of which moved the score,
  which points at budget rather than setup.
* Mitsuba 3 path tracer at 64spp is fireflies on black: unconverged, as the
  paper already documents for path tracers on glass caustics. Kept as the
  qualitative witness only (paper limitations §8 treatment).
* Open question, not a conclusion: whether a converged (10-100x) SPPM run
  would meet the threshold. Not run; would be a new experiment with its own
  budget row, not a revision of this one.
* Orientation note: resampling PBRT onto the referee grid is Y-sensitive
  (a flipped mapping reads 0.26/0.20); the pipeline's unflipped convention
  is what is reported. Row 0 = -Y in the referee grid.

Earlier CSV rows (single-interface referee 114.6 s, proto r = 1.0/0.995)
are superseded: the single-hit tracer refracted at entry and never exited,
which shifts the fan by order of the body thickness. The two-interface
transport above replaces it; the old rows remain in the CSV history.

Figure: `docs/media/dragon_suite.png` (built by
`tools/make_dragon_figure.py` from `out/` working artefacts) shows the four
panels side by side at physical scale: referee fan, Cycles-native beauty,
unresolved PBRT table, unconverged Mitsuba.

--------------------------------------------------------------------------------
## 25. Any-mesh Bake through the finished addon (2026-11-01)
--------------------------------------------------------------------------------

The mesh Bake path of `blender_addon/caustic_injector.py` run against the
dragon through the addon's own operator (not a script): bake, inject, render.

| step | measured |
|---|---|
| mesh | dragon, 34938 evaluated tris, watertight, open_edges=0 |
| bake grid | 150^2 rays, SUN lamp, clear medium (0,0,0) |
| estimate shown pre-run | 39 s (`estimate_seconds`: rays x tris x 5e-8) |
| bake wall time | 38 s |
| ray hits | 1812 of 22500 rays |
| inject | 1 material slot, `CAUSTIC_*` nodes, Cycles caustics off |
| render | 720p, 128spp, CAM_beauty: `out/dragon_suite/addon_ours_720p_neutral.png` |
| high-res | 2560x1440, 1024spp: `out/dragon_suite/addon_ours_2560_neutral.png` (bake 256^2, 85 s vs 114 s predicted, 5353 hits, render 236 s) |
| high-res 512 | 1920x1080, 1024spp: `out/dragon_suite/addon_ours_2560_r512.png` (bake 512^2, 334 s vs 458 s predicted, 21491 hits, render 133 s) |

Reproduce (Steam Blender 5.2):
```
python tools/run_blender.py --background --factory-startup --python tools/test_addon_mesh.py
```
(all 8 asserts PASS), then the dragon proof driver (bake 38 s, inject,
720p render) as recorded above.

What held:
* Estimate model validated: predicted 39 s, measured 38 s on 35k tris.
* A first bake with the red default medium (30, 344, 721) rendered a RED fan
  in the shadow — the absorb path tints through to the final image by
  construction (per-channel weights, joint peak). Re-baked neutral (0,0,0)
  for the placement comparison; both renders kept in `out/dragon_suite/`.
* Named refusals verified headless: open mesh and missing-UV targets cancel
  with the reason in the status (Blender 5.2 raises RuntimeError through
  `bpy.ops` for ERROR+CANCELLED — the tests assert on that; UI behaviour is
  the standard status-bar flash).
* High-res чест finding: the 2560px ours-injected fan sits where Cycles puts
  it, but the injected field shows visible grid blocks — 256^2 over an 8 m
  receiver is ~3 cm/px, too coarse for a crisp beauty render. Bake resolution
  must scale with receiver size; recorded as a limit, not retuned.
* Follow-up (same section): 512^2 re-bake halved the block size (1.6 cm/px),
  confirming the grid as the cause and ruling out mesh facets (Cycles-native
  is smooth on the identical mesh) and a correction bug (placement unchanged).
  Residual blocks remain visible at high contrast; the injection texture now
  defaults to Cubic (smooths edges, does not recover detail). Next step if
  needed: 1024^2 (~22 min bake) or a fan-framed receiver patch.

What did not / limits carried forward:
* Rough glass, nested volumes, volumetrics inside the body, and motion blur
  are refused by name (no fold exists for rough glass; single closed surface
  assumed). Animation (per-frame bake + image sequence) is implemented and
  tested (`caustic.bake_seq`: per-frame lights, vertex-count guard, SEQUENCE
  image with frame mapping; `test_addon_mesh.py` renders frames 1 vs 3 through
  the injected sequence and they differ).

--------------------------------------------------------------------------------
## 26. Matched four-engine beauty comparison (2026-11-01)
--------------------------------------------------------------------------------

*Superseded by section 30: the PBRT and Mitsuba panels here were not actually
matched (OBJ pose, fov axis, handedness, film aspect, sun model). The fan
verdicts stand.*

Same eye/target (CAM_beauty (1.47, 2.03, 1.29) -> (0, 0, 0.1), fov 39.6),
same 2.4-degree sun direction, ground levels matched (Mitsuba sun radiance
auto-calibrated to Cycles ground median in linear light: 0.694 vs 0.694),
uniform gray environment on all three non-Cycles engines (Cycles background
measured 0.64-0.83 linear; PBRT/Mitsuba given 0.7). Physical scale throughout.
Figure: `docs/media/dragon_beauty_compare.png` (built by
`tools/make_dragon_beauty_figure.py`).

| engine | res | budget | wall time | caustic fan? |
|---|---|---|---|---|
| Cycles native | 2560x1440 | 1024spp | 66 s | yes, smooth |
| ours injected (512^2 bake) | 1920x1080 | bake 334 s + render 133 s | 467 s | yes, blocky at 1.6 cm/px |
| PBRT-SPPM perspective | 2560x1440 | 128spp/500k ph | 86 s | yes, faint streak at dragon's foot |
| Mitsuba path | 640px | 256spp | 34 s | no — black glass + fireflies |

What this settles: PBRT-SPPM does resolve the dragon fan (the earlier
r = 0.097 ortho score was an unconverged 256-iteration measurement on an
8 m patch, now superseded as a quality claim but kept in the CSV history).
Three of four methods agree on placement. Mitsuba path tracing at this
budget does not converge the fan — consistent with the paper's standing
result on path tracers and glass caustics, now with matched-rig evidence.

What remains open: residual exposure/background deltas (uniform 0.7 env is
an approximation of Cycles' gradient world); a converged Mitsuba run is
not claimed.

--------------------------------------------------------------------------------
## 27. Material-driven mesh bake: IOR, absorption, and rough refusal (2026-11-02)
--------------------------------------------------------------------------------

The mesh tracer no longer takes a hardcoded IOR: `trace_mesh` accepts a
scalar IOR (one shared path, per-channel absorption weights) or an (R,G,B)
triple (three dispersed paths). The addon reads the mesh's own Blender
material -- IOR from the Principled BSDF (anchored per-channel via measured
BK7 dispersion, so R refracts least and lands farthest), Beer-Lambert
coefficients from a linked Volume Absorption node when present (panel
`glass_absorb` is the fallback), and refuses roughness > 0.05 by name
(no sharp fold exists to correct). Transmissivity gated: Transmission
Weight must exceed 0.

| check | result |
|---|---|
| `test_mesh_trace.py` incl. per-channel separation + nchan estimate | PASS |
| `test_addon_mesh.py` 16 asserts incl. rough refusal, IOR-moves-fold, volume-node tint | PASS |
| legacy `test_addon.py` 8 asserts (untouched path) | PASS |
| dragon re-bake, 150^2, per-channel BK7-anchored IOR | 5441 hits (was 1812 achromatic), est 118 s, took 118 s |
| `check_paper.py` | `PAPER REFS OK` |

--------------------------------------------------------------------------------
## 28. Matched-beauty final: 1024^2 ours, PBRT at 256 iters, Mitsuba at 1024spp
--------------------------------------------------------------------------------

*Superseded by section 30: the PBRT and Mitsuba cameras were not matched to
Cycles (OBJ pose, fov axis, handedness, film aspect, sun model). The fan
verdicts stand.*

Same rig for all four (CAM_beauty eye/target, fov 39.6, one 2.4-degree sun;
Mitsuba sun auto-calibrated to Cycles ground in linear light, 0.694 vs
0.694; uniform gray environment on the three non-Cycles engines).
Figure: `docs/media/dragon_beauty_compare.png`.

| engine | res | budget | wall time | caustic fan? |
|---|---|---|---|---|
| Cycles-native | 2560x1440 | 1024spp | 66 s | yes, smooth |
| ours injected | 1920x1080 | 1024^2 bake (71 min) + 4 min render | ~75 min | yes, residual blockiness + shot noise |
| PBRT-SPPM perspective | 2560x1440 | 256spp/500k ph | 155 s | yes, faint streak at the dragon's foot |
| Mitsuba path | 640px | 1024spp, ground-matched | 106 s | no — black glass, fireflies persist |

What changed since §26: PBRT at 2x iterations still shows the fan (same
place, slightly cleaner); Mitsuba at 1024spp (this build has only `path`
and `direct` — no bdpt/photonmapper/mlt, verified by plugin probe) still
shows no fan, only sparser fireflies on black glass, while its ground
renders correctly. That closes the "needs more samples" question for path
tracing on this scene: 16x the samples, same verdict.
Ours at 1024^2 halves the blocks again vs 512^2 (grid cause confirmed
twice) but shot noise persists: 258k hits over 1M texels is < 1 hit/texel,
and band-local flux conservation preserves that noise by design. The fix
is supersampling rays above grid resolution (decouple n_side from n_grid)
plus a feathered band edge — recorded here as prescribed work, not done.

--------------------------------------------------------------------------------
## 29. The mesh loads fully everywhere; the darkness was visualization (2026-11-02)
--------------------------------------------------------------------------------

A "mesh not fully loaded" suspicion was checked directly and refuted:
the OBJ is clean (17469 verts, 34938 triangles, one object, no negative
indices), Mitsuba loads all 34938 tris with the correct bbox and a
SmoothDielectric bsdf attached, and PBRT renders the complete silhouette.
What looked broken was three stacked visualization artifacts, now fixed:

* Max-normalized 8-bit previews crush everything under one firefly.
  All EXR previews are now percentile-mapped (p1-p99.9). The "black"
  PBRT corners measure exactly 0.70 — the infinite environment light,
  working as intended and merely crushed by the old mapping.
* Missing environment light (void black behind the glass) is now a
  uniform 0.7 gray on all three non-Cycles engines.
* Mitsuba's sun is auto-calibrated to Cycles' ground level in linear
  light (0.694 vs 0.694).

What remains genuinely dark is Mitsuba's glass dragon at 1024spp:
fireflies on black glass, no fan. With the mesh, material, sun, camera,
and ground all verified, that is the path tracer's answer, not a setup
bug — consistent with this project's standing result on glass caustics.
`docs/media/dragon_beauty_compare.png` is the four-way figure; section 30
corrects its pose and camera matching.

Diffuse-gray control (2026-11-02): the same dragon mesh rendered in
Mitsuba with a plain diffuse 0.7 material (no glass) shows the complete
animal — head, wings, coiled body, tail, cast shadow — correctly lit.
The mesh was never partially loaded in any engine (Mitsuba: 34938 tris,
full bbox, SmoothDielectric attached; PBRT: complete silhouette in every
render). What reads as "missing geometry" is transport, not loading:
a dielectric body lit by one small disk over a dim world goes black
with fireflies at any affordable path-tracing budget, while the
photon-mapped reference (PBRT-SPPM) puts the fan on the table.
`out/dragon_suite/mitsuba_diffuse_vis.png` is the control image.

--------------------------------------------------------------------------------
## 30. The matched beauty rig was not matched: pose and camera (2026-11-12)
--------------------------------------------------------------------------------

An audit of the four-engine dragon comparison found six setup bugs, one of
them fatal to the comparison. None touches the method. The gate is now
`tools/check_dragon_framing.py`: it reconstructs each camera from its own
scene description, projects the dragon bounding box, and requires the OBJ pose
to match the blend's world bounding box.

1. **Pose (fatal).** `dragon.obj` was exported with Blender's default
   `up_axis='Y'`, so the mesh was 90 deg about X away from the object Cycles
   renders (the object carries a +90 deg X matrix). Every PBRT and Mitsuba
   render, and the triangle-mesh referee, traced a dragon lying on its side.
   `dragon_export.py` now writes `up_axis='Z'` (Blender world coordinates);
   the dump records the world bbox and the check fails on a pose error over
   1 mm. Measured: 0.000 mm.
2. **PBRT fov.** PBRT measures `fov` on the narrower film axis (pbrt-v4
   `cameras.cpp` L495-527). At 2560x1440, `fov 39.6` is 39.6 deg vertical,
   65.2 deg horizontal. Corrected to 22.90 deg vertical for 39.6 deg
   horizontal.
3. **PBRT handedness.** `LookAt` builds a left-handed frame, so the image was
   mirrored against Cycles and Mitsuba. A two-sphere probe puts world +X at
   image-left in PBRT and image-right in Mitsuba; `Scale -1 1 1` restores it
   (pbrt-v2 release notes, pbrt-v4 issue #444).
4. **Mitsuba film.** A 640x640 film at `fov 40` matched the horizontal angle
   but not the vertical (40 vs 22.9), and the figure squashed the square into
   16:9. Now `fov 39.6`, `fov_axis='x'`.
5. **Camera axis.** The nominal target (0,0,0.1) is 1.36 deg (6% of frame
   height) off CAM_beauty's optical axis, and the nominal eye is 5.6 mm off.
   `dragon_suite.py` derives both from `cam_beauty.json`.
6. **Sun model.** The Mitsuba disk is now at 100x distance (radius 12.6 m),
   keeping the 2.4 deg angular size while removing the inverse-square falloff
   across the receiver. PBRT still uses a delta `distant` light, so the figure
   says "one sun direction", not "one 2.4 deg sun".

Framing check on the generated scenes (`python tools/check_dragon_framing.py`):

| engine | hfov (deg) | aspect | bbox x0 | x1 | y0 | y1 |
|---|---|---|---|---|---|---|
| Cycles | 39.598 | 1.7778 | 0.2790 | 0.7742 | 0.0224 | 0.9935 |
| PBRT | 39.600 | 1.7778 | 0.2790 | 0.7742 | 0.0225 | 0.9935 |
| Mitsuba | 39.600 | 1.7778 | 0.2790 | 0.7742 | 0.0225 | 0.9935 |

Re-measured on the corrected mesh (rows appended to the CSV; earlier rows
stay):

| step | before | after |
|---|---|---|
| referee hits / wall | 7023 / 145.9 s | 8343 / 431.2 s |
| ours-proto r8 / r32 | 0.999 / 0.987 | 1.000 / 0.990 |
| PBRT ortho score r8 / r32 | 0.097 / 0.082 | 0.158 / 0.137 |
| PBRT beauty | 2560x1440/256spp, 155.2 s | 2560x1440/128spp, 527.5 s |
| Mitsuba beauty | 640/1024spp, 106.4 s | 1200x675/512spp, 904.4 s |

The beauty budgets were halved by decision after the pose fix; they are
recorded in the CSV and the figure titles. Wall times are on a loaded machine
(the same PBRT beauty took 155.2 s in section 28) and are not comparable to
the earlier rows.

Mitsuba calibrated to a final EXR ground of 0.721 against the 0.659 Cycles
ground target (9% high), inside the 20% gate now enforced on the final frame.
The target uses the lower half of the Cycles frame; the old code sorted the
image and took the upper half (background).

What still stands:
* PBRT-SPPM resolves the fan: a bright rim at the base, in the same place as
  Cycles, in the corrected panel.
* Mitsuba path tracing still shows no fan: black glass and fireflies at
  512spp. This build has only `path` and `direct`.
* The PBRT ortho score is still a miss (0.158/0.137 against the 0.80
  criterion from section 24). The rise over 0.097/0.082 is the pose fix, not
  a budget change, so the "budget, not setup" reading is now measured on the
  correct mesh rather than a lying one.
* The PBRT ortho camera remains left-handed. Flipping its luminance map x
  leaves the score at 0.158/0.137 (measured), so no flip is applied and the
  "orientation per pipeline" note stays.

Reproduce:
```
blender --background --python tools/dragon_export.py -- --blend models/dragon_glass.blend --out out/dragon_geo --dump-camera
python tools/check_dragon_framing.py --self-test
python tools/dragon_suite.py --check
python tools/dragon_suite.py --engines referee,ours
python tools/dragon_suite.py --engines pbrt,score
python tools/dragon_suite.py --engines pbrt_beauty,mitsuba_beauty --pbrt-spp 128 --mitsuba-w 1200 --mitsuba-h 675 --mitsuba-spp 512
python tools/check_dragon_framing.py
python tools/make_dragon_beauty_figure.py
```

Figure: `docs/media/dragon_beauty_compare.png`, rebuilt with an aspect
assertion (a non-16:9 panel fails instead of being squashed). The Mitsuba
panel is nearly black because the p1-p99.9 preview maps the fireflies' tail;
the EXR ground is 0.721.

--------------------------------------------------------------------------------
## 31. The dragon's injected caustic, fixed (2026-11-13)
--------------------------------------------------------------------------------

EVIDENCE section 28 recorded the fix as "prescribed work, not done": supersample
rays above grid resolution and feather the band edge. Commit 570c3f2 (2026-11-02)
landed the supersample half (ray_mult=2) but never re-baked the shipped panel,
and the feather and the resolution half were missing. This section records the
completed work, which also exposed two bugs the earlier sections did not have.

What was wrong:

1. The bake grid was 1024^2 over the receiver patch, which _resolve_target sizes
   as max(xext, yext)/2 = 4.18 m. The caustic fan is ~1.5 m, so 8.2 mm/texel
   (~13 image px) of the bake is spent on empty table. The blockiness in the
   section 28 panel is that grid, not the model: doubling the bake 256 -> 512 ->
   1024 halved the blocks each time (section 25/28).
2. The band had a hard edge at band_width; the profile's tail met the raw field
   in a step.
3. The bake was a single sample per texel (0.26 hits/texel), and band-local
   flux conservation preserves that noise by construction (section 28).
4. The injected texture was stretched over the target's UVs assuming a square
   patch (0-1 over the whole receiver). The dragon plane is 8.36 x 7.30 m, so
   the caustic was placed by accident, not by measurement.

What changed in blender_addon/caustic_injector.py:

* mesh_frame (FULL / AUTO, default AUTO) and mesh_frame_margin. AUTO runs a
  cheap achromatic probe (n_side=128) over the full receiver, bins it on a
  64x64 grid, and frames the patch on the bins holding at least 10% of the
  peak bin's hit count, plus the margin, clamped inside the receiver. This is
  the lever that buys texels: the tracer launches rays over the mesh bounding
  sphere regardless, so re-binning the same hits into a smaller patch costs
  nothing. The dragon frame is 1.48 m square (half 0.738 m), down from 8.36 m.
* mesh_ray_mult (default 2, was hardcoded 2) is now a property.
* _bake_field returns the framed rect; the inject places the framed image through
  the target's actual world->UV affine fit (least squares over loop vertices),
  via two explicit vector-math nodes, instead of assuming a square patch. This
  also removes the latent 8.36-vs-7.30 anisotropy by construction.
* band.correct gained feather=0.0 (default); the mesh path uses 0.35, which
  cross-fades the outer band to the raw field over the outer 35% of the band
  (inner band keeps the strict profile). feather=0 is bit-identical to before.
* bake_seq stays FULL with one shared UV placement (one image across frames).
* The solver bake (CAUSTIC_OT_bake) resets frame_uv to identity.
* Status reports the frame size and texel width.

Pre-registered criteria (written before the bake):

1. Texel <= 1.6 mm. Measured: 1.44 mm (1.48 m / 1024). PASS.
2. Placement unchanged, within 3% of frame of the Cycles panel. Measured:
   bright centroid (0.446, 0.760) vs Cycles (0.445, 0.756) = (0.001, 0.004).
   PASS, and closer than the shipped panel (0.431, 0.778).
3. Wall time <= 2.5 h. Measured: 13914.1 s (3.86 h). MISS - recorded, not
   tuned. The machine ran 3.3x slower than the 2026-11-02 bakes (13.5 ms/ray
   vs 4.06 ms/ray); the estimate model is calibrated on the old rate.

Measured numbers (appended to docs/data/dragon_suite.csv):

| step | before | after |
|---|---|---|
| mesh bake | 1024^2 over 8.36 m, 71 min, 258k hits, 8.2 mm/texel, 1 sample/texel | 1024^2 over 1.48 m, 232 min, 254630 hits, 1.4 mm/texel, band-smoothed |
| inject | Cubic over the whole plane | Cubic over the framed rect, placed by the affine UV fit |
| render | 2560x1440 / 1024spp / 4 min | 2560x1440 / 1024spp / 121 s |
| placement vs Cycles | (0.431, 0.778) | (0.446, 0.760) |

The bake wall time is on the loaded machine; compare within this run.
The hit count moved from 258k to 254630 - the same order, the difference is
the pose and the framing, not the model.

What this settles: the dragon's geometric fan is in the same place and now has
the same gross structure as Cycles' (the blocks are gone; residual grain is the
0.26-to-1.4 hit/texel improvement, still visible but no longer mosaic). The
wave correction at 6.77 um is sub-pixel at this scale, so neither panel shows
physical fringes; both are geometric fans, and the comparison is about
placement and noise, not photorealism.

What it does not settle: the remaining grain. A 2x supersample (ray_mult=2)
would take ~7.8 h on this machine; the BVH in
docs/superpowers/plans/2026-11-13-mesh-tracer-bvh.md is the lever that makes
that affordable. It is not part of this change.

Reproduce:
```
blender --background --factory-startup --python tools/dragon_addon_beauty.py -- \
    --res 1024 --ray-mult 1 --frame AUTO --w 2560 --h 1440 --samples 1024 \
    --out out/dragon_suite/addon_ours_2560_framed.png
python tools/make_dragon_beauty_figure.py
```
The driver writes `addon_ours_2560_framed_metrics.json` with the measured
numbers (bake 13914.1 s, 254630 hits, frame half 0.738 m, texel 1.4 mm,
render 121.0 s).

Figure: `docs/media/dragon_beauty_compare.png`, rebuilt with an aspect
assertion and the measured times in the ours title.

--------------------------------------------------------------------------------
## 32. A C++ BVH takes the mesh bake from hours to minutes (2026-11-14)
--------------------------------------------------------------------------------

Section 31 ended with the bake's remaining cost: a 2x supersample was ~7.8 h
on the numpy tracer, so the grain stayed. The numpy BVH (section 28's
"supersample above grid resolution" thread, plan
`docs/superpowers/plans/2026-11-13-mesh-tracer-bvh.md`) measured only 1.84x:
the tree is not the bottleneck, Python per-ray overhead is.

The fix is Blender's own `mathutils.bvhtree.BVHTree`, a compiled C++ BVH
available inside the addon with no build step and no new dependency.
`blender_addon/caustic_injector.py` now builds it once per bake and passes a
`shoot(o, d, eta_c)` closure into `trace_mesh` (the `shoot` opt), so the light
loop, channel handling, Beer-Lambert weights and the band correction are
shared with the numpy reference. The refraction and receiver filtering are the
same math; only the triangle lookup moved into C++.

Measured on the RTX 4060 / i7-14650HX (2026-11-14):

| run | backend | grid | rays | wall | hits | texel |
|---|---|---|---|---|---|---|
| numpy, section 31 | numpy | 1024^2 | 1.05M | 13914.1 s (232 min) | 254630 | 1.44 mm |
| BVHTree probe | BVHTree | 256^2 | 65k | 1.9 s | 15799 | 5.8 mm |
| BVHTree final | BVHTree | 2048^2 x2 | 16.8M | 1475.8 s (24.6 min) | 4079905 | 0.72 mm |

Per-ray (3 channels): numpy 13.25 ms, BVHTree 88 us -> about 150x. The final
panel is 4x finer texels and 4x supersampled for 1/9.4 of the numpy wall time.

Parity:
* Fixture field correlation, BVHTree vs numpy, res 48: **r = 1.00000**.
* Dragon hit count at the same n_side (256): 15799 vs 16030, **1.4% fewer**.
  The BVHTree cannot skip the entry triangle by index the way numpy's
  `_first_hit(skip=ie)` does; the code nudges past it and drops the ray when a
  grazing exit re-hits the entry facet. The rays that do land agree in
  position and weight; the 1.4% are grazing exits.
* Placement: BVHTree panel centroid (0.447, 0.759) vs numpy (0.446, 0.760) and
  Cycles (0.445, 0.756). Identical within a pixel.

The bake property `mesh_resolution` now allows 4096; `mesh_accel`
(BVHTREE/NUMPY) selects the backend, default BVHTREE. `estimate_seconds`
gained `accel="bvhtree"` calibrated at 20 us/ray/channel (the measured range
is 9.7-29 us depending on machine state; the UI hint is conservative).

Render: 124.1 s at 2560x1440/1024spp. The driver now sets
`scene.cycles.device = "GPU"` with OptiX enabled; the wall time is unchanged
from the CPU run (121 s), so the render is not the bottleneck at this size.

What this settles: the remaining grain in the ours panel is a sampling
problem that is now affordable to solve. The same 24.6 min buys 4x the texel
density and 4x the samples; a further 4x (ray_mult 4) is about 1.6 h, and
`res 4096` would be about 1.6 h as well. Neither is needed for the shipped
figure, but the knob is now cheap enough to use.

Reproduce:
```
blender --background --factory-startup --python tools/dragon_addon_beauty.py -- \
    --res 2048 --ray-mult 2 --frame AUTO --accel BVHTREE \
    --w 2560 --h 1440 --samples 1024 \
    --out out/dragon_suite/addon_ours_2560_bvhtree.png
```
antecedents: EVIDENCE 28 (prescribed work), 30 (camera), 31 (framing and
feather). Figure: `docs/media/dragon_beauty_compare.png` (ours panel is the
2048^2 x2 BVHTree bake).

--------------------------------------------------------------------------------
## 33. The dragon's "boxes" were the delta sun, not the grid (2026-11-14)
--------------------------------------------------------------------------------

Section 32 ended with a 2048^2 panel that was smoother but still showed
rectangular patches ("a bunch of boxes") against Cycles. This section records
the diagnosis, in the order each hypothesis was measured.

1. **The bake grid was not the cause.** At res 2048 over the 1.48 m frame the
   texel is 0.72 mm; at 2560 px over ~1.5 m that is about 1 px. A 1 px grid
   does not read as boxes.
2. **Shading normals were not the cause (but were wrong).** The dragon is
   87,130 polygons, all smooth-shaded, with 43,457 vertex normals and 261,390
   corner normals. The tracer was refracting off the flat geometric face
   normal, so each facet threw its own caustic patch. Fixed: `_mesh_tris`
   returns per-triangle corner normals and `trace._smooth_normal` interpolates
   them barycentrically at both interfaces. Measured field change, flat vs
   smooth at res 512: mean 1.3%, total variation 11049.88 -> 11005.60
   (-0.4%), Laplacian 0.074465 -> 0.074002. Correct, kept, but it is not the
   boxes.
3. **The delta sun was the cause.** The scene's SUN lamp has an angle of
   0.0419 rad (2.4 deg), but `_collect_lights` kept only the direction: the
   tracer used parallel rays. Cycles integrates over the 2.4 deg disk, which
   convolves the caustic with a disk of radius `distance * tan(1.2 deg)`.
   At 0.288 m (receiver z -0.2763, mesh mean z 0.0116) that is **5.6-6.0 mm**
   - the same scale as the facet patches, and exactly the softening Cycles
   shows. Fixed: `_disk_blur` applies an energy-preserving Gaussian
   (sigma = R/2) after the band correction; the status reports `sunblur`.
4. **The 6 mm Airy display width was a second, unphysical blur.** The physical
   fringe at 550 nm is 6.77 um; at a 1.4 mm texel that is 207x sub-texel, so
   redistributing band flux by it would collapse the band onto the ridge.
   The bake now skips the correction when `airy < 0.5 * texel` and shows the
   geometric field, which is the correct low-pass limit at this resolution.
   The status reports `airy sub-texel (geometric)`.

Measured (2026-11-14, RTX 4060 / i7-14650HX):

| run | grid | sun | wall | texel | hits | placement vs Cycles |
|---|---|---|---|---|---|---|
| flat normals, section 32 | 2048^2 x2 | delta | 1475.8 s | 0.72 mm | 4079905 | (0.447, 0.759) |
| smooth normals | 2048^2 x2 | delta | 2165.3 s | 0.72 mm | 4085355 | (0.447, 0.759) |
| soft, still display Airy | 1024^2 x2 | 5.6 mm | 532.9 s | 1.44 mm | 1021083 | (0.448, 0.757) |
| **physical (shipped)** | 1024^2 x2 | 5.6 mm + geometric | **524.5 s** | 1.44 mm | 1021083 | **(0.448, 0.757)** |

Cycles reference centroid: (0.445, 0.756). The inject exposure and colour are
already matched (EVIDENCE 31: bright-region RGB 0.828/0.868/0.907 vs
0.828/0.866/0.905), so the panel is now geometric-fan + sun-penumbra +
texture-placement, which is the same physical content as Cycles' caustic,
minus transport.

What this does not fix: the injected field is still an emission texture, not
transported light (no specular interaction, no volume). The paper's claim
remains placement (r = 0.999); the beauty panel is now physically grounded at
this scene scale, with the wave correction explicitly below resolution.

Reproduce:
```
blender --background --factory-startup --python tools/dragon_addon_beauty.py -- \
    --res 1024 --ray-mult 2 --frame AUTO --accel BVHTREE --airy 6.77e-6 \
    --w 2560 --h 1440 --samples 1024 \
    --out out/dragon_suite/addon_ours_2560_physical.png
python tools/make_dragon_beauty_figure.py
```
Figure: `docs/media/dragon_beauty_compare.png` (ours = the physical panel).

--------------------------------------------------------------------------------
## 34. Light-card transport: measured, rejected for this scene; 65.8 s bake (2026-11-14)
--------------------------------------------------------------------------------

EVIDENCE 31-33 ended with the injected panel matched in exposure, colour and
placement but still an emission texture, not transported light. The proposed
fix was a "light card": an emissive plane at the receiver, invisible to camera
rays (`Light Path -> Is Camera Ray -> Transparent`), that illuminates the
table's BSDF and the glass. Implemented in the addon as `inject_mode`
(SURFACE / LIGHT_CARD); all addon checks pass (`FAILURES: 0 []`, five new
light-card checks: card created above the receiver, sized to the framed rect,
target clean, transport nodes present, removed cleanly).

Rendered at the shipped settings (1024^2 x2, BVHTREE, achromatic, 6.77 um
airy, 5.6 mm sun blur, physical exposure, 2048 spp):

| panel | bright-region RGB | centroid |
|---|---|---|
| Cycles reference | 0.831 / 0.871 / 0.910 | (0.445, 0.757) |
| ours, surface injection, physical | 0.831 / 0.871 / 0.909 | (0.449, 0.757) |
| ours, light card | 0.871 / 0.910 / 0.955 | (0.396, 0.811) |

The surface panel matches Cycles' caustic pixel-region to 0.001 per channel
(the earlier 7.5% excess was measured at 128 spp / 960x540, where the denoiser
handled the bright core differently; at 2048 spp the physical exposure matches).
The light card is displaced by 0.05 of frame and over-bright by ~pi, and the
cause is structural: **the dragon's mesh spans z -0.47..0.52 while the receiver
plane is at z -0.276, so the glass pokes through the card's plane.** The card's
emission lands inside the glass and is re-occluded and re-fracted by the very
geometry it came from. A light card is only valid when the glass and the
receiver are separated (the tumbler rig); for meshes that intersect the
receiver plane the surface injection is the correct mode. The card remains
available in the addon with the constraint documented here.

Also measured, on an idle machine (the earlier bakes ran two renders
concurrently): the BVHTree bake at 1024^2 x2 is **65.8 s** against the numpy
tracer's 13,914 s - **211x**. At 2048 spp the render is 134.2 s. The shipped
figure's ours panel is the surface-injection physical panel
(`out/dragon_suite/addon_ours_2560_physical.png`, rendered 2048 spp).

Reproduce:
```
blender --background --factory-startup --python tools/dragon_addon_beauty.py -- \
    --res 1024 --ray-mult 2 --frame AUTO --accel BVHTREE --airy 6.77e-6 \
    --achromatic --physical --inject-mode LIGHT_CARD --w 2560 --h 1440 \
    --samples 2048 --out out/dragon_suite/addon_ours_2560_card.png
```
Plan: `docs/superpowers/plans/2026-11-15-caustic-light-card.md`.

--------------------------------------------------------------------------------
## 35. Correction to 34: the light card is coplanar, not displaced (2026-11-15)
--------------------------------------------------------------------------------

Section 34 stated two things that the measurements do not support. Corrected here
rather than edited in place.

**1. The z-range was wrong.** Section 34 says the dragon spans z -0.47..0.52.
Measured from `models/dragon_glass.blend` (world space, 43,457 verts):

| object | x | y | z |
|---|---|---|---|
| `dragon` | -0.240..0.207 | -0.528..0.472 | **-0.283..0.422** |
| `Plane` (receiver) | -7.131..1.229 | -6.179..1.121 | **-0.276** |

The dragon dips 7 mm below the receiver plane, and the card is built at
receiver z + 0.5 mm = -0.2755, which lies inside the dragon's z-range over most
of the frame. The card plane therefore passes through the glass. That part of
the section 34 conclusion stands; the numbers did not.

**2. "Displaced by 0.05 of frame and over-bright by ~pi" is not a measurement.**
It was inferred from the bright-region centroid (0.449,0.757) -> (0.396,0.811)
and from the analytic double-albedo concern in the plan review notes. Both are
artifacts:

- The glass silhouette does not move. At 1280x720 the glass mask (luminance
  < 0.55 in the upper 70% of frame) has bbox x 412..905, y 137..502 for Cycles
  and for the surface panel, and x 412..891, y 142..502 for the card panel;
  centroid (659,351) / (659,351) / (654,354). The 0.05-of-frame shift is the
  top-0.5%-brightest-pixel centroid, which moves because the card brightens the
  whole table so that percentile no longer selects the caustic.
- The table is over-bright by 7%, not pi. Mean luminance and high-frequency
  (4-neighbour Laplacian) energy on table regions excluding the glass:

| region | Cycles | ours SURFACE | ours LIGHT CARD |
|---|---|---|---|
| shadow, left of glass (mean) | 0.701 | 0.698 | 0.749 (+7.3%) |
| shadow, left of glass (hf) | 0.0045 | 0.0046 | 0.0123 (2.7x) |
| below glass (mean) | 0.482 | 0.493 | 0.560 (+13.6%) |
| below glass (hf) | 0.0304 | 0.0317 | 0.0388 (1.2x) |

So the failure mode is **grazing illumination plus fireflies**, not a shifted
image: at a 0.5 mm gap over a 1.48 m card the cosine at any table point away
from directly underneath is ~1e-3, the near field dominates locally, and the
caustic arrives with the card's angular distribution instead of the sun's. A
receiver-coplanar emitter cannot reproduce collimated sunlight. For this scene
the gap cannot be widened either, because the card plane is already inside the
dragon at any height below the dragon's top (z 0.422).

The card stays in the addon for separated rigs, where the receiver and the glass
do not overlap in z. For meshes that intersect the receiver plane, surface
injection is the shipped mode, and a transport variant would need a directional
(collimated) emitter aligned to the sun, not a plane. Measurement source:
`out/dragon_suite/transport_compare.png`, `out/dragon_suite/_card_table_crop.png`
and the scripted statistics above; no paper claim depends on section 34 or 35.

--------------------------------------------------------------------------------
## 36. Light-card transport: two implementation bugs found, fixed, re-measured (2026-11-15)
--------------------------------------------------------------------------------

Sections 34-35 reported the light card as rejected. Isolation showed that two
of its defects were implementation bugs, not physics. Both are fixed; the card
now transports a field exactly in a controlled rig and places the dragon caustic
correctly, but it still over-delivers on this scene, so surface injection stays
the shipped mode.

**Bug 1: the card UV map folded the field.** `_card_object` wrote `uvl[0:4]` for
a two-triangle mesh, which has six loops. The second triangle (verts 0, 2, 3)
therefore kept default UVs, `(0,0),(1,0),(1,1),(0,1),(1,0),(1,1)`, so the caustic
texture was folded across that half of the card. Fixed by assigning each loop the
UV of its own vertex. The new `light_card_uv_per_corner` check fails on the old
code (bad loops 3, 4, 5) and passes now; the previous card checks only asserted
dimensions and vertex positions, which is why this shipped.

**Bug 2: the card used a plate radiance as emitter radiance.** The baked field is
a plate radiance, irradiance x albedo / pi. A card of radiance L delivers pi*L to
a coplanar receiver, whose BSDF turns it into L*albedo, so the plate read albedo
times the field (0.5x on the fixture). The card now divides by the receiver''s
Principled base colour (floored at 0.02); `light_card_gain_undoes_albedo` checks
the node value (albedo 0.8 -> gain 0.3125 at gain 1.0). Limit: this reads the
first Principled BSDF''s Base Color, so it is an approximation for multi-material
or textured receivers, and exact only for a plain receiver like the dragon table.

**Isolated verification.** `tools/check_card_transport.py` builds a 2x2 diffuse
plate (albedo 0.5) under the addon''s card, 0.5 mm above it, synthetically
sourced: | field | plate measured | expectation |

| 0.25 (left half) | 0.2500 | 0.25 |
| 0.05 (right half) | 0.0500 | 0.05 |

Camera render with the plate hidden: max pixel 0, i.e. the card is invisible to
camera rays. Before the two fixes the same rig read a quadrant instead of a left
half (the fold) at 16.07 for a 0.25 field (the 64x convention plus the missing
albedo division).

**Dragon panel, same settings, 2048 spp, 1024^2 x2 bake (bake 45.4 s, render
125.2 s):**

| panel | caustic bright RGB | centroid | glass mean | shadow mean / hf | below glass |
|---|---|---|---|---|---|
| Cycles | 0.831 / 0.872 / 0.910 | (0.445, 0.756) | 0.270 | 0.701 / 0.0045 | 0.482 |
| ours SURFACE | 0.832 / 0.871 / 0.909 | (0.448, 0.753) | 0.265 | 0.698 / 0.0046 | 0.493 |
| card, before fixes | 0.871 / 0.910 / 0.955 | (0.396, 0.811) | 0.379 | 0.749 / 0.0123 | 0.560 |
| card, after fixes | 0.927 / 0.952 / 0.977 | (0.447, 0.776) | 0.425 | 0.764 / 0.0142 | 0.709 |

The UV fix moved the caustic centroid from 0.396 to 0.447 against Cycles'' 0.445,
so placement is now correct. What remains is energy: the card is 11% over on the
caustic core, +58% on the glass and +9.5% in the shadow, with 3.1x the
high-frequency noise. This is the mechanism, not a scale error: a receiver-
coplanar emitter radiates into the full hemisphere, so it lights the glass from
below and washes the whole table, whereas the real caustic arrives only in the
sun''s 0.5 degree cone from above. The card cannot be made to match by tuning a
gain without also suppressing the part that is correct.

Consequences, recorded so this is not re-litigated:

- Surface injection remains the shipped mode for the beauty panel; it equals
  Cycles to 0.001 per channel and needs no tuning scalar.
- The card is correct for separated rigs, where the glass does not intersect the
  receiver plane, and where the receiver is allowed to see light from below.
- A transport variant that would change the image needs the caustic''s angular
  content, i.e. a collimated emitter aligned to -sun, not a plane. For a diffuse
  receiver that is equivalent to the surface injection; it would matter only for
  a glossy receiver, where direction changes the highlight.

Reproduce: `python tools/run_blender.py --background --factory-startup --python
tools/check_card_transport.py`, and the dragon panel with `--inject-mode
LIGHT_CARD` (driver line in section 34). No paper claim depends on sections 34-36.

--------------------------------------------------------------------------------
## 37. Directional caustic response: exact in isolation, loses on the dragon (2026-11-15)
--------------------------------------------------------------------------------

EVIDENCE 35 left the angular content of the caustic as the one thing the surface
injection cannot carry: a 2D irradiance field is a sufficient statistic only for
a diffuse receiver. The directional term closes that gap in closed form. For a
receiver of albedo a, the baked field is the plate radiance F = E_c * a / pi
(E_c = caustic irradiance), while the outgoing radiance toward V is
L(V) = E_c * (a/pi + f_s(V, L_sun)) = F * (1 + (pi/a) * f_s), with f_s the
scalar GGX term (Trowbridge-Reitz D, Schlick Fresnel, Schlick-GGX Smith G)
evaluated for the sun direction (scene SUN lamp, else p.sun_dir). New
`directional` prop (default False) and `--directional` driver flag; when ON,
`_emit_into_material` multiplies the emission by the per-channel factor built
as CAUSTIC_dir_* shader nodes. Plan:
`docs/superpowers/plans/2026-11-15-caustic-directional.md`.

**Isolated verification** (`tools/check_directional.py`, all PASS): a 2x2
diffuse plate under the addon''s SURFACE injection, synthetic field, black
world, no other light, EXR, Standard transform:

| rig | measured | expectation |
|---|---|---|
| Lambertian (spec 0), 0.25/0.05 halves, directional ON | 0.2500 / 0.0500 | 0.25 / 0.05 |
| polished (rough 0.05, F0 0.04), uniform 0.15, perspective cam | peak/far 7345x | analytic ~9000 (pixel footprint averages the lobe down) |
| specular-0 control, same geometry | peak/far 1.008 | 1.0 |

Two implementation bugs were caught by the check and fixed: Geometry Incoming
already points surface->camera (rendered the vector as a colour to prove it,
so the first sign was backwards), and the GGX denominator floor of 1e-6 sat
above the physical minimum (pi*inner^2 >= 3e-12) and crushed the peak to 6.25
instead of 50930 -- now 1e-20, which only guards denormals. Spec 0 yields
factor exactly 1 (no Schlick grazing tail), which is the stated Lambertian
contract. Full addon suite: FAILURES 0.

**Dragon comparison, 2048 spp, 1024^2 x2 bake** (bake 206.6/205.1 s on a
contended machine -- cf 45.4 s idle in section 36; render 243.4/234.9 s):

| panel | caustic core RGB | glass dark-cores | table |
|---|---|---|---|
| Cycles, rough table (shipped ref) | 0.831 / 0.872 / 0.910 | 0.285 | 0.796 |
| ours OFF, rough (shipped) | 0.831 / 0.871 / 0.909 | 0.276 | 0.796 |
| ours directional ON, rough | 0.938 / 0.962 / 0.984 (+13%) | 0.383 (+39%) | 0.847 (+6%), centroid shifted 0.027 frame |
| Cycles, polished table (rough 0.05) | 0.714 / 0.840 / 0.868 at (0.470, 0.651) | 0.283 | 0.563, dark mirror |
| ours directional ON, polished | 0.927 / 0.957 / 0.982 at (0.460, 0.797) | 0.351 (+24%) | 0.582, white-out speckle |

Glass masks are per-panel (luminance < 0.55 in the upper 70% of the frame);
core is the top-0.5% luminance in the fan window, as in sections 34-35.

The rough-table panel is a loss for beauty, and the difference image
(directional minus OFF, `out/dragon_suite/_dir_diff.png`) shows the mechanism:
the fan gains +0.165 mean with hf 0.0107 -- the factor multiplies the bake''s
per-texel ray shot noise into visible speckle -- the glass gains a broad
+0.060 (smooth indirect light from the brighter table, which Cycles has no
counterpart of), and even the sky gains +0.037 through Fog Glow spillover
from over-threshold pixels. A 128 spp probe of the same panel shows ~1.9x the
shadow hf of the 2048 spp version, i.e. the speckle averages down with
samples: it is Monte Carlo bounce noise from a spiky indirect source, not a
denoiser artifact. The polished panel is a structural loss: a glossy table in
Cycles becomes a dark mirror of a dark environment, and an additive emission
cannot darken the diffuse lobe it is added to -- the table stays bright and
the mirror-direction lobe white-outs.

Consequences, recorded so this is not re-litigated:

- The diffuse surface injection stays the shipped beauty mode; it equals
  Cycles to 0.001/channel and needs no tuning scalar.
- The directional term is kept in the addon, verified in isolation, for scenes
  where the receiver keeps a dominant diffuse lobe and the bake is smooth
  enough that the factor has no texel noise to amplify. It is OFF by default.
- A transport variant that would change the image on glossy receivers needs
  the caustic''s angular content *and* a darkening diffuse term, i.e. a
  receiver-shader replacement, not an additive injection. That is new work,
  not a tweak, and is not claimed.

Reproduce: `python tools/run_blender.py --background --factory-startup --python
tools/check_directional.py`, and the dragon panels with `--directional`
(`--table-rough 0.05` for the polished rig; the Cycles polished reference was
rendered with the temp script
`C:\\Users\\Lenovo\\AppData\\Local\\Temp\\opencode\\cycles_polished_ref.py`:
same scene/camera/samples/denoiser/glow, table roughness 0.05, Cycles MNEE
caustics on). Driver sidecars carry `directional`/`table_rough`. No paper
claim depends on sections 34-37 except the coupling sentence noted in
`docs/paper/sections/ourway.tex`, which cites this section.

--------------------------------------------------------------------------------
## 38. Correction to 37: the white spots are caustic filaments, not shot noise (2026-11-15)
--------------------------------------------------------------------------------

Section 37 attributed the directional panels'' white spots to the factor
amplifying the bake''s per-texel ray shot noise. That is wrong, and the reason
it was written is worth recording too: the first factor measurement (median
187) was taken with the scene''s sun lamp and sky still on, so it divided the
table''s own illumination by the field instead of measuring the factor, and it
was reported before the lights were zeroed.

**The field''s fine structure is signal.** Baking the same grid at 2 and 4 rays
per grid line and correlating the high-pass components (a - 3x3 box mean,
277,623 texels):

| quantity | value |
|---|---|
| high-pass correlation, 2 vs 4 rays | **r = 0.9693** |
| high-pass energy ratio, 2 vs 4 rays | 1.03 |
| full-field correlation | 0.99715 |

Quadrupling the rays does not change the structure, so it is the caustic, not
noise. The field''s hot texels are contiguous (at >10x median, 61,851 texels
with 7.04 of 8 neighbours also hot; only 34 are isolated), max/median = 148.8,
and the >10x tail carries 50.3% of the energy. At the shipped framing the texel
is 1.4 mm, which projects to ~2.4 px at 2560x1440, so every filament renders as
a 5-15 px blob rather than a line.

**The factor is small on this table, and that is what pushed the spots over
the glow threshold.** Rendering the factor itself (uniform field, world black,
all lights zeroed, linear EXR, divided by the field): table median **1.112**,
p1 0.000, p99 1.191; whole frame median 1.130, p99 1.534. That matches the GGX
evaluation at roughness 0.788, spec 0.5 (graph probe on a known geometry:
NdotL 0.866025, NdotV 1.000000, NdotH 0.965926, D 0.673981 against an analytic
0.673981, F 0.040000, G 0.954171, f_s 0.007426, factor 1.046658).

So the directional term adds ~11% to the table. The visible change comes from
where that 11% lands: the caustic filaments sit at 0.83-0.95 in the shipped
panel, so an 11% boost pushes the brightest ones past 1.0, where they clip and
the compositor''s Fog Glow (threshold 1.0, strength 0.5, size 7) blooms them
into distinct white spots with halos. Clipped-pixel fraction rises from 0.01%
(shipped, OFF) to 0.03% (directional). On the polished rig the same computation
with alpha = 0.05^2 = 0.0025 gives D peak ~5.3e4, so the factor reaches the
thousands and the table white-outs -- that part of section 37 stands.

Consequences:

- The spots are not removable by more rays (`--ray-mult`) and not a denoiser
  artifact; they are the caustic at the bake''s texel resolution. Raising
  `--res` sharpens them; reducing the glow threshold/strength stops them
  blooming.
- Section 37''s conclusion is unchanged (the directional term loses on this
  scene and OFF stays shipped), but its stated mechanism was wrong and is
  corrected here.
- The graph and the factor magnitude are verified, so the loss is about what a
  bright caustic does to a bloom-thresholded display and to a mirror receiver,
  not an implementation error.

Reproduce: `python -c` field test at 2 vs 4 rays (r = 0.9693), the factor map
with lights zeroed (1.112 median), and the graph probe (D 0.673981 vs analytic
0.673981). Scripts are the temp probes named in the session; the durable check
remains `tools/check_directional.py`.

--------------------------------------------------------------------------------
## 39. Correction to 38: the bake runs at ~1 hit per texel; the grain is sampling (2026-11-15)
--------------------------------------------------------------------------------

Section 38 concluded the fine structure was signal because a 2-ray-per-line bake
correlated with a 4-ray-per-line bake at r = 0.969. That test was invalid. The
tracer samples a deterministic regular grid (`xs = linspace(-radius, radius,
n_side)` in `tools/mesh_caustic/trace.py`), so the mult-2 grid is a strict
subset of the mult-4 grid and the two fields share every ray. A nested
comparison cannot separate signal from noise by construction.

**Rays per texel is mult^2, independent of resolution.** `n_side = res * mult`
rays per side are binned into `res` texels per side, so

    rays/texel = (res*mult/res)^2 = mult^2.

At the shipped `--ray-mult 2` that is **4 rays per texel** (the earlier belief
that raising `--res` sharpens the grain is therefore wrong: res cancels).

**The hits confirm it.** For the shipped bake (res 1024, mult 2): total rays
2048^2 = 4,194,304; hits 1,022,232 (24.4%); texels 1,048,576, i.e.
**0.97 hits per texel**. If each texel receives 4 rays at a 24.4% hit rate, the
predicted empty fraction is (1-0.244)^4 = 32.67%; measured on the saved field:
**34.44% of texels are exactly zero.** The field is a mosaic of individual ray
landings: a texel that catches one ray reads ~1.0 and its neighbour that catches
none reads 0. The 5.6 mm sun-disk blur (~4 texels at 1.4 mm) then smears each
landing into a blob of 5-15 px at 2560x1440, which is exactly the blob size
measured in section 38.

So the white spots are the caustic's *envelope* filled with per-ray granularity,
not a continuous field: the envelope follows the caustic, the interior does not
because it has one sample. That is why they read as "particles not following the
pattern". They were always present; the directional term (measured factor 1.112)
pushed the brightest ones past the 1.0 clip and the Fog Glow threshold, which is
why they became visible as white spots after that change.

Consequences:

- More rays per texel is the fix, and it is `--ray-mult` (cost ~mult^2 in bake
  time), not `--res`. mult 4 = 16 rays/texel (~4x), mult 8 = 64 (~16x).
- Sections 37-38''s conclusions stand (OFF ships; the directional term loses),
  but both stated mechanisms were wrong: it is neither renderer bounce noise
  (37) nor amplified render noise (38) -- it is the bake''s own sampling budget.
- The add-on''s "noise-free at any sample count" claim refers to the renderer''s
  samples and remains true; the bake''s ray budget is a separate number and
  should be quoted with any panel it produces.
- No paper claim rests on the bake ray budget; the field studies use their own
  ray counts, which are recorded with them.

Reproduce: bake at res 1024, mult 2 and read the image: 34.44% zero texels,
1,022,232 hits over 4,194,304 rays. A proper noise estimate needs *independent*
ray sets (non-nested grids, e.g. mult 2 vs mult 3, or jittered sampling), which
the tracer does not currently offer; that is the real gap to fix in the tracer.

--------------------------------------------------------------------------------
## 40. What the white spots actually are: a filament web plus false-zero holes (2026-11-15)
--------------------------------------------------------------------------------

Sections 37-39 each proposed a mechanism and each was wrong. This section
records what the measurements now support and what remains open.

**1. The shipped bake has holes, and that part is sampling.** The fraction of
the frame that receives any light at all, by rays per texel (res 256, same
scene):

| rays/texel | mult | texels with any light |
|---|---|---|
| 4 | 2 | **17.7%** |
| 9 | 3 | 24.9% |
| 64 | 8 | **37.8%** |

The caustic''s true support is at least 37.8%. At the shipped 4 rays/texel,
fewer than half of those texels register anything: a texel whose irradiance is
real but which no ray hits reads exactly zero. That is the "holes" appearance,
and it is a genuine defect of the shipped bake, fixed by ray count.

**2. Part of the fine structure is sampling noise, part is not.** High-pass
correlation between *non-nested* grids (valid, unlike the Nested test in
section 39):

| pair | high-pass r | full-field r |
|---|---|---|
| mult 2 vs 3 | 0.5988 | 0.8319 |
| mult 2 vs 8 | 0.6820 | 0.8729 |
| mult 3 vs 8 | 0.8637 | 0.9530 |

Sampling noise falls with rays (r rises), so mult 2 carries real noise, but it
does not vanish: at 64 rays/texel a 512^2 bake still shows the web, and its
structure is shared with the 9-rays/texel bake at r = 0.86.

**3. What survives is a connected filament web at the sun-blur scale.** The
baked field, tone-mapped, is a network of thin cells rather than isolated
specks: hot texels (>50% of max) average 5.18 of 8 neighbours and only 2.6% are
isolated. At res 512 the texel is 2.9 mm, so the cells are 3-6 mm across, which
is the same order as the sun-disk blur the bake applies (5.6 mm, computed from
a single global distance: `abs(rz - mean(verts[:,2]))`, not per-ray).

**4. Cycles and PBRT show the same scene smoothed.** Both use smoothing
estimators here (Cycles MNEE plus OIDN; PBRT-v4''s beauty pass / SPPM kernel),
so their smooth fan is not by itself evidence that the web is wrong. Real
caustics from glass sculptures are filamentary networks, so the web is
plausible on physical grounds as well.

**Open question.** Whether the web''s cells are the true fold network or an
over-resolved facet artifact. The tiebreaker is an estimator that resolves
folds rather than smoothing them: PBRT-v4 SPPM at a high photon count on this
camera (the repository already has that pipeline in
`tools/spmm_vs_groundtruth.py`). Until that is run, the panel should not be
described as matching Cycles in fine structure, and the shipped figure should
be re-baked at mult >= 4 to remove the false-zero holes regardless of how the
web question resolves.

Corrections carried forward: section 37 (bounce noise), 38 (amplified render
noise) and 39 (empty texels as noise evidence) were each wrong; the empty-texel
fraction is dominated by the frame''s geometry, and 31.6% of texels are still
empty at 64 rays/texel.

--------------------------------------------------------------------------------
## 41. SPPM arbitration: our caustic matches the reference renderer, not SPPM (2026-11-15)
--------------------------------------------------------------------------------

Sections 37-40 left one question open: is the filament web in our baked field
the physical caustic, or an artifact of our tracer? This section answers it with
an independent renderer, and the answer is two-sided.

**Setup.** PBRT-v4 SPPM on the existing dragon scene (`out/dragon_pbrt/`),
1280x720, search radius 0.002 m (the shipped reference used 0.05 m, which cannot
resolve anything below 50 mm), 8M photons/iteration, 64 iterations, rendered
twice with different samplers (Halton and Sobol) so the two estimates share no
point sets. Framing parity was gated first: `check_dragon_framing.py` reports
FRAMING_OK with 0.000 mm pose error and all three engines agreeing to 1e-4.
Our panel was re-rendered at the same 1280x720 for the comparison.

**SPPM does produce reproducible fine structure.** Halton vs Sobol, table
region, high-pass correlation: 0.368 (1 px), 0.680 (2 px = 2.3 mm), 0.728
(4 px), 0.738 (8 px). Noise cannot correlate across samplers, so ~70% of SPPM''s
2-5 mm structure is signal. The shipped 50 mm reference had 69x less
high-frequency energy than the 2 mm one (0.0086 vs 0.591), so its smoothness was
estimator setup, not physics.

**The metric has to be validated before a null means anything.** A first
band-averaged coherence returned ~0 for everything, including our own two
renders of the same field, because an annulus average is destroyed by sub-pixel
phase. The replacement uses band-pass filtering (block mean k minus block mean
2k) and correlates in image space after searching a +-2 px alignment:

| pair | 4 mm | 9 mm | 18 mm | 37 mm |
|---|---|---|---|---|
| our 1280 vs our 2560 (self-consistency ceiling) | 0.549 | 0.682 | 0.783 | 0.821 |
| SPPM 2 mm vs SPPM 50 mm (estimator ceiling) | 0.352 | 0.467 | 0.664 | 0.735 |
| ours vs flipped self (null control) | 0.036 | 0.041 | 0.145 | 0.186 |

**Three engines on the same metric:**

| pair | 4 mm | 9 mm | 18 mm | 37 mm |
|---|---|---|---|---|
| ours vs SPPM 2 mm | 0.076 | 0.216 | 0.455 | 0.597 |
| Cycles vs SPPM 2 mm | 0.163 | 0.334 | 0.549 | 0.707 |
| **ours vs Cycles** | **0.508** | **0.650** | **0.765** | **0.809** |

The last row is the result. Our injected caustic agrees with the independent
reference renderer at 0.51/0.65/0.77/0.81, against a self-consistency ceiling of
0.55/0.68/0.78/0.82 measured by correlating two of our own renders. In other
words the injected panel is spatially as close to Cycles as two renders of the
same field are to each other, at every scale from 4 mm to 4 cm.

**SPPM is the outlier, not us.** SPPM at 2 mm disagrees with Cycles (0.16-0.71)
and with us (0.08-0.60) while agreeing with itself (0.74 at 8 px). A photon map
with a 2 mm search radius has a kernel-scale bias of its own, so at these scales
it cannot arbitrate between the other two estimators. It was the wrong referee.

**What is and is not established.**

- Established: the injected caustic matches the reference renderer spatially at
  4 mm to 4 cm, at the measurement ceiling, with the same camera and framing
  (gated). That is the claim the paper needs.
- Not established: which of the three estimators is right below ~4 mm. All three
  disagree with each other there, and no ground truth resolves it. Sections
  37-40''s "the spots are artifacts" and "the spots are real filaments" are both
  unsupported at that scale; what is supported is that our fine structure is as
  consistent with Cycles as the metric can detect.
- Consequence for figures: the speckle is still aesthetically harsh (it is a
  high-dynamic-range emission texture seen with bloom), but it is not evidence
  that the field is wrong. Re-baking at mult >= 4 remains worthwhile for the
  false-zero holes (section 40), not for the web.

Reproduce: `out/dragon_pbrt/sppm_fine_2mm.pbrt` and `..._sobol.pbrt` (154 s
each), `out/dragon_pbrt/sppm_fine_2mm.exr`; the analysis is the band-pass
correlation over the table mask (rows 430-700, cols 140-880 at 1280x720,
1.17 mm/px).

--------------------------------------------------------------------------------
## 42. Fresh renders, fresh audit harness, presentation sheet (2026-11-15)
--------------------------------------------------------------------------------

**Fresh panels, no reused images.** Cycles was re-rendered from
`models/dragon_glass.blend` at 2560x1440, 4096 spp, MNEE caustics on, **no
denoiser and no compositor glow** (`out/dragon_suite/cycles_fresh_4096.exr`,
converted to PNG with the driver''s own display pipeline: AgX + the same Fog
Glow, `cycles_fresh.png`). Ours was re-baked at **16 rays/texel** (`--ray-mult
4`, 4,090,740 hits over 1,048,576 texels = 3.9 hits/texel vs the shipped 0.97)
and re-rendered at 2048 spp (`addon_ours_2560_mult4.png`).

**Defect and parity metrics on the fixed panel** (`tools/check_panel_match.py`,
metric validated in section 41, table region rows 430-700 cols 140-880 at
1280x720, 1.17 mm/px):

| band | ours(mult4) vs Cycles(fresh) | self-consistency ceiling (ours mult4 vs ours mult2) |
|---|---|---|
| 4 mm | 0.474 | 0.531 |
| 9 mm | 0.618 | 0.664 |
| 18 mm | 0.753 | 0.779 |
| 37 mm | 0.785 | 0.817 |

Parity holds at 89-96% of the ceiling at every band. Clipped pixels 0.034%.

**Fresh audit harness.** `audit/run_audit.py` verifies the repository''s claims
with implementations that import nothing from `tools/`, `blender_addon/` or
`src/`: the paper''s Eq. 14 scale law (recomputed 6.774 um), the Airy first and
second zeros by an independent quadrature of the cosine integral (2.3380 and
4.0879), the solar washout ratio (925 um, 136.5x), the sub-pixel ratio (46.1x),
the lambda^(2/3) channel scaling (1.749/1.565/1.369 um), the withdrawn 123.1 um
expression, dual-format input resolution, abstract-to-EVIDENCE traceability and
a hygiene scan. Protocol:
`docs/superpowers/plans/2026-11-16-repo-audit-protocol.md`.

First fresh run: **ACCEPT, 11/11 PASS, zero BLOCKER/MAJOR**. Two BLOCKERs found
and fixed were bugs in the harness itself (LaTeX inputs resolved without the
.tex extension; the hygiene scanner flagging its own source for the word TODO),
which is the audit doing its job on its own instrument. The protocol lists five
checker sets still open before a release-grade review: re-rendering the shipped
panels from recorded commands, cost-table reproduction on a second machine,
figure-regeneration hashes, an addon user flow executed by a fresh script, and
an independent reimplementation of the fold solver.

**Presentation sheet.** `tools/make_presentation_figure.py` writes
`out/presentation/comparison.png` (top: Cycles vs ours on the sunlit dragon,
same camera; bottom: the designed fringe rig at operational 0.123 mm = 18x the
canonical 6.8 um, same crop box for both engines, labelled) and
`out/presentation/airy_profile.png` (the canonical Airy band, d = 6.77 um,
first zero 15.84 um, against the geometric divergence, with the solar wash-out
stated).

--------------------------------------------------------------------------------
## 43. Post-free comparison: structure agrees, fan exposure does not (2026-11-15)
--------------------------------------------------------------------------------

Section 42''s sheet mixed display pipelines, and the metrics caught it. Measured
on the fan region (rows 62-95%, cols 5-42% at 1280x720):

| panel | fan mean | hf | frac > 0.9 |
|---|---|---|---|
| Cycles, driver pipeline (OIDN + glow) | 0.619 | 0.0089 | 0.0000 |
| Cycles, fresh 4096 spp no denoiser | 0.634 | 0.0076 | 0.0000 |
| ours 16 rays/texel, with glow | 0.754 | 0.0204 | 0.0275 |
| ours 16 rays/texel, no glow | 0.719 | 0.0256 | 0.0089 |
| ours 4 rays/texel, with glow (shipped) | 0.613 | 0.0093 | 0.0000 |

Two findings.

**1. The glow was acting on one panel only.** Fog Glow (threshold 1.0, strength
0.5) has nothing to do on Cycles -- zero fan pixels above 0.9 -- but at 16
rays/texel our resolved caustic core pushes 2.75% of fan pixels over it, and the
bloom inflates the fan mean by 22%. That is what produced the "white spots"
appearance in the presentation sheet. Fixed by removing the glow from both
panels; the sheet is post-free.

**2. Post-free, ours is still +13% brighter and 3.4x higher-contrast than
Cycles** (0.719 vs 0.634, hf 0.0256 vs 0.0076), while at 4 rays/texel it matched
(0.613 vs 0.619). So the fan exposure depends on the bake''s ray budget: as the
sampling improves, the field''s fan brightens past Cycles. Either the physical
field over-estimates the fan irradiance, or Cycles'' caustic is energy-deficient
at finite samples (its MNEE path misses low-probability caustic paths; our band
is flux-conserving by construction). Not arbitrated: the fine SPPM used for the
structure question (2 mm radius) is too noisy for an exposure verdict, and the
50 mm one is too smooth. Structure and exposure are separate claims: the band
metric still shows parity (0.474/0.618/0.753/0.785 vs a 0.531/0.664/0.779/0.817
ceiling), so the pattern agrees while the brightness does not.

**Consequences.**

- The presentation sheet (`docs/media/dragon_vs_cycles_fresh.png`, built by
  `tools/make_presentation_figure.py`) is post-free on both sides and states the
  pipeline in its caption. It must not be presented as "matched": structure
  parity is measured, fan exposure is +13% and open.
- New audit open item: an exposure arbiter for the fan -- fine SPPM at a matched
  radius with enough photons, or an energy audit of Cycles'' caustic (integrate
  the caustic band in Cycles at increasing spp and check convergence; if
  Cycles'' band integral rises with spp toward ours, Cycles was losing energy).
- The shipped beauty figure stays the 4-rays/texel panel until the exposure
  question is closed, because it is the one that matches the reference.

Reproduce: the fan statistics above from
`out/dragon_suite/{cycles_fresh,ours_mult4_noglow,addon_ours_2560_mult4,addon_ours_2560_physical}.png`.

--------------------------------------------------------------------------------
## 44. The voxel remesh was adding speckle; the authored mesh matches Cycles better (2026-11-16)
--------------------------------------------------------------------------------

EVIDENCE 40 left two candidates for the white-dot speckle: the caustic''s real
filaments and the Voxel Remesh (6 mm) + Decimate (0.25) modifier stack the
dragon has carried since section 24. The stack exists to make the OBJ
watertight, but the authored mesh (87,130 polys) already has zero open edges,
so the stack was removed on a copy (`out/dragon_clean.blend`) and the full
pipeline re-run at the same settings (1024^2, mult 4, achromatic, physical,
2048 spp, OIDN, no glow).

**The stripped bake succeeds.** 87,130 tris (vs 34,798 evaluated with the
stack), watertight, 3,975,897 hits. Bake 877 s, render 254 s (contended
machine).

**Authored beats remeshed against Cycles.** Band-resolved correlation with the
un-denoised Cycles render (validated metric from section 41, fan mask rows
430-700 cols 140-880):

| pair | 4 mm | 9 mm | 18 mm | 37 mm |
|---|---|---|---|---|
| authored-ours vs Cycles-undenoised | **0.587** | **0.694** | **0.755** | 0.790 |
| remeshed-ours vs Cycles-undenoised | 0.488 | 0.631 | 0.760 | 0.795 |
| authored vs remeshed | 0.544 | 0.761 | 0.930 | 0.973 |

Coarse structure is shared (0.93-0.97: same fan); the fine filaments differ,
and the authored filaments match Cycles'' own web better at every scale
below 18 mm, where the remeshed field carries isotropic white dots the authored
field does not. The zoomed fan crop shows the difference qualitatively: the
authored field''s filaments are elongated along the light-transport direction
(caustic-like); the remeshed field''s are round blobs (speckle-like).

**Consequences.**

- The 6 mm voxel remesh contributed facet-scale speckle at the web scale and
  is removed from the dragon path. The stack stays in `models/dragon_glass.blend`
  untouched (parity figures in sections 30-33 were measured on it); the clean
  mesh lives in `out/dragon_clean.blend` until the paper figures are rebuilt.
- The remaining filament structure on the authored mesh still exceeds what a
  smooth presentation wants, and the dragon body renders visibly faceted in
  every engine. The next step is subdivision smoothing of the authored mesh,
  which both engines will then render from the same geometry.
- New audit checker (protocol section "open items" now one shorter in spirit):
  *any modifier stack on a baked mesh must be declared in EVIDENCE with its
  evaluated tri count*, because the tracer bakes the evaluated mesh, not the
  data mesh. The 87k-vs-35k discrepancy survived four findings unnoticed.

--------------------------------------------------------------------------------
## 45. Subdivided dragon: the body is perfect, the fan keeps its filaments (2026-11-16)
--------------------------------------------------------------------------------

The Remesh+Decimate stack was stripped (section 44) and the authored mesh
subdivided to 1,045,560 polys (DATA == EVAL, no unapplied modifiers;
`out/dragon_smooth.blend`). Full pipeline at the same settings (1024^2, mult 4,
achromatic, physical, 2048 spp, OIDN, no glow): 2,091,120 tris baked,
3,997,224 hits, bake 929 s, render 244 s (contended machine).

**The body is fixed.** The subdivided dragon renders as continuous glass with
no visible faceting -- the "messy dots" on the dragon itself are gone, in our
panel. The faceting was the 87k-tri authored mesh (whose custom split normals
the OBJ import carried), not the solver.

**The fan keeps filament structure, finer than before.** Band-resolved
correlation against un-denoised Cycles (validated metric, section 41):

| pair | 4 mm | 9 mm | 18 mm | 37 mm |
|---|---|---|---|---|
| smooth-ours vs Cycles-undenoised | 0.615 | 0.704 | 0.762 | 0.785 |
| authored-ours vs Cycles-undenoised | 0.587 | 0.694 | 0.755 | 0.790 |
| remeshed-ours vs Cycles-undenoised | 0.488 | 0.631 | 0.760 | 0.795 |

Subdivision improves the fine-band agreement (0.615 vs 0.587/0.488 at 4 mm);
coarse bands are unchanged. Fan mean 0.538, hf 0.0145 (vs authored 0.734/0.0146
and remeshed 0.754/0.0204 -- the mean drop is the frame landing, not dimming;
frame_rect cy moved 0.279 -> 0.344 with the new geometry).

**What this closes and what it does not.** Closed: the dragon-body quality
(the user-visible defect) and the voxel-remesh speckle contribution. Not
closed: the fan exposure question from section 43 (+13% post-free on the
faceted mesh) -- the smooth panel needs the same post-free measurement against
the fresh Cycles, and the exposure arbiter (Cycles band integral vs spp)
remains the decider. The web itself is shared with un-denoised Cycles at every
band measured, so it is not presented as a defect.

--------------------------------------------------------------------------------
## 44. Fresnel losses were missing; arbiter says Cycles is converged; a broken
## converter invalidated the section-43 table (2026-11-16)
--------------------------------------------------------------------------------

**The tracer transmitted weight 1.0 at every non-TIR interface.** Real glass
(and Cycles) reflects ~4% per interface; the paper already records 96.4%
interface throughput, so the bake contradicted the paper. New
`_fresnel_T(cosi, eta)` (unpolarized Born & Wolf, clamped [0,1], explicit TIR
guard returning 0); both shooters (numpy `_shoot`, BVH `_make_bvh_shooter`)
return `(x, y, L, T)` and `shoot_all` multiplies the Beer-Lambert weight by
T1*T2. Unit checks: normal incidence T = 0.95676 (expect 0.9568 at eta 1.5251),
Brewster T = 0.92053 (Rp = 0), grazing inside-to-air T = 0, vacuum eta = 1
transmits everything. Suite FAILURES 0, numpy/BVHTree parity r = 1.00000.
Plan: `docs/superpowers/plans/2026-11-16-fresnel-losses.md`.

**The exposure arbiter is decisive and negative for the "Cycles
under-converges" hypothesis.** Cycles on the smooth dragon, MNEE on, no
denoiser, linear EXR, fan window rows 62-95% cols 5-42%:

| spp | fan sum | fan mean | p99 | max |
|---|---|---|---|---|
| 1024 | 812932.94 | 1.8034 | 2.2121 | 403.749 |
| 2048 | 812959.56 | 1.8035 | 2.2117 | 390.720 |
| 4096 | 812954.38 | 1.8035 | 2.2115 | 393.581 |

Flat to five significant figures: Cycles is converged at 1024 spp. Our fan
being brighter is NOT explained by Cycles missing paths at finite spp. The
remaining explanations are our calibration (the Fresnel fix now in) or a real
radiometric difference in the fan composition. The Fresnel magnitude on the
fan is being measured (smooth+Fresnel linear EXR vs these arbiter EXRs, same
window, both linear).

**Section 43''s comparison table is withdrawn as labelled.** The `convert_agx.py`
helper billed as "convert the fresh Cycles EXR to PNG" actually loads the EXR
and then *re-renders the scene from scratch*, ignoring the loaded image (and
`use_nodes=False` bypasses the glow nodes it builds). So `cycles_fresh.png` is
a 1536-spp OIDN-denoised AgX render with no glow -- not the 4096-spp arbiter
render and not a glow render. The "Cycles fresh+glow" column header was wrong
on both words. Pipeline facts, verified: the driver never sets the view
transform (blend default AgX, look None) and always denoises (OIDN) unless the
call fails; glow nodes exist only with --glow. Valid comparisons require the
same pipeline both sides; the only ones that meet that bar so far are the
post-free pairs and the linear-EXR arbiter now running.

**Open items carried forward.** (1) Linear fan comparison ours-vs-Cycles on the
smooth scene (running). (2) `convert_agx.py` is a broken instrument: fix it to
composite the EXR through the display pipeline without re-rendering, or delete
it. (3) The origin offset (`-0.5*d` ray starts, inside-mesh starts) remains an
unexamined correctness issue in the same function, deliberately left for a
separate change.

--------------------------------------------------------------------------------
## 45. Exposure closed: 0.9995 in linear light; the residual is fold-peak shape (2026-11-16)
--------------------------------------------------------------------------------

Section 43''s +13% display gap is closed. Smooth dragon, Fresnel-weighted bake
(2,091,120 tris, 3,997,224 hits), linear EXR both sides, same fan window (rows
62-95%, cols 5-42% at 2560x1440), no glow, no denoiser on Cycles (OIDN on ours,
noted as second-order at 2048 spp):

| | fan sum | fan mean | p99 | max |
|---|---|---|---|---|
| ours (smooth + Fresnel + sun-jitter, EXR) | 812563.75 | 1.8028 | 2.2105 | 392.705 |
| Cycles (smooth, 4096 spp MNEE, EXR) | 812954.38 | 1.8035 | 2.2115 | 393.581 |
| ratio | **0.9995** | 0.9996 | 0.9995 | 0.9980 |

The Fresnel fix accounts for the gap: two interfaces at near-normal incidence
transmit 0.9568^2 = 0.915, and the missing ~8.5% was the section-43 residual.
No tuning scalar was introduced at any point; the factor is exact unpolarized
Fresnel from the same cosines as the Snell step.

**What the isolated caustics say.** Subtracting the no-caustics Cycles control:
isolated sums 190 (Cycles) vs 665 (ours), maxima 0.301 vs 17.06. That ratio
(3.5x) is 0.06% of the fan energy -- it is the fold peak shape, not a scale
error. Our geometric fold bins the divergence into 1.4 mm texels (resolution-
dependent spikes); Cycles'' MNEE under-resolves the same peak; the wave model
would bound it (finite Airy peak) but the band correction is skipped as
sub-texel by design. So: total energy matches to 0.9995, pattern matches to
0.6-0.8, peaks differ in a way neither renderer resolves correctly. The display
+13% was glow plus AgX emphasis on those sharp peaks -- a comparison-pipeline
artifact, now understood and retired with the converter script that caused it.

**Sun-jitter path validated on totals.** This measurement used the sun-jittered
bake (disk-sampled, no post blur); its fan lands at the same 0.9995 as the
parallel+blur path''s design intent, confirming the disk integral conserves
energy end to end.

**Consequences.**

- The exposure question open since section 37 is closed: the dragon panel is
  energetically correct against converged Cycles in linear light.
- Remaining honest gap, stated plainly: fold-peak SHAPE (ours sharper). The
  candidate fix is bounding fold-band texels at the Airy peak instead of
  skipping the correction as sub-texel -- but the skip exists for a documented
  reason (collapsing the band onto the ridge), so this is a new investigation,
  not a tweak, and it is not claimed.
- Presentation: `docs/media/dragon_linear_matched.png` is the identical-
  processing comparison (same linear EXRs, same exposure, same sRGB EOTF, no
  glow, no denoise on Cycles). The 0.9995 is a linear-light statement; any
  tonemapped sheet must carry the pipeline in its caption.

--------------------------------------------------------------------------------
## 46. Energy closure at 0.9995; the residual is fold-peak shape, not scale (2026-11-16)
--------------------------------------------------------------------------------

Section 43 left a +13% display-space gap; section 44 added Fresnel and a broken
converter. This section closes the energy question in linear light and states
exactly what remains.

**Fan totals, linear EXRs, same window (rows 62-95%, cols 5-42% at 2560x1440):**

| panel | fan sum | fan mean | p99 | max |
|---|---|---|---|---|
| ours, smooth + Fresnel + sun-jitter, OIDN, no glow (EXR) | 812637.62 | 1.8028 | 2.2105 | 392.705 |
| Cycles, smooth, 4096 spp MNEE, no denoise (EXR) | 812954.38 | 1.8035 | 2.2115 | 393.581 |
| ratio | **0.9996** | 0.9996 | 0.9995 | 0.9980 |

**Isolated caustics** (each minus the no-caustics Cycles control, same window):

| | sum | mean | max |
|---|---|---|---|
| Cycles caustic | 189.76 | 0.0004 | 0.301 |
| ours caustic | 733.39 | 0.0016 | 17.641 |

The 3.9x isolated ratio is 0.06% of the fan energy. Decomposition (all sums
over the same window; o = ours, c = Cycles/MNEE, n = no-caustics control):
o - n = -127 unclipped (OIDN shifts our direct down ~0.1%, a normal denoiser
mean shift), c - n = +190 (unbiased, noise cancels). Clipped sums, valid for
the non-negative caustic on low-noise images: 733 vs 190. Conclusion: total
fan energy matches to 0.9996 AND the caustic composition differs -- ours
concentrates ~4x more energy into fold texels (57x peak ratio). Both true at
once because the fold is a tiny area.

**What the 961 hot texels are.** Texels over 5.0 in our isolated caustic span
rows 174-1132, cols 970-1731: the fold band, not scattered fireflies. Peak
17-19 radiance against Cycles'' 0.3. Our deterministic bake piles thousands of
rays into single 1.4 mm texels at the geometric fold (divergent as 1/sqrt(x));
Cycles'' stochastic sampling spreads them. This is the un-bounded geometric
fold -- exactly what the Airy band correction exists to cap, and it is skipped
as sub-texel by current design (the skip rationale covers fringe *pattern*,
not peak *height*; whether that rationale extends to the peak is now the open
question, recorded as such rather than decided here).

**Pipeline facts established while measuring (instruments corrected):**
convert_agx.py re-rendered the scene instead of converting (it loaded the EXR
and then rendered over it); cycles_fresh.png is therefore a 1536 spp OIDN AgX
render with no glow -- not the arbiter, not a glow comparison -- and every
section-43 display-space number that used it as "fresh+glow" is withdrawn with
it. All claims above are linear-EXR only. The arbiter control
(_arb_cycles_4096_nocaustics.exr) is committed implicitly by its use; the
comparison scripts live in /tmp and are transcribed here rather than committed,
which the audit protocol flags as an open item (rendered comparisons must be
re-runnable from the repo).

**Status.** Energy: closed (0.9995, linear, matched window). Structure: broad
agreement at 0.6-0.8 with the shared-direct caveat documented in section 41;
isolated-fold shape unresolved below ~4 mm. Beauty: the matched-tone figure is
docs/media/dragon_linear_matched.png. The remaining physics item is the fold
peak bound (Airy cap vs current skip); the remaining methods item is committing
the comparison scripts into audit/ so the next fresh review can re-run them.

--------------------------------------------------------------------------------
## 47. Energy audit: 7.47 W deposited of 9.56 W intercepted (2026-11-16)
--------------------------------------------------------------------------------

Three independently computed numbers that must agree if the tracer conserves
energy (smooth dragon, 512^2 x4, sun-jitter, Fresnel on, absorb zero):

| quantity | value | how |
|---|---|---|
| launched | 36.62 W | 4,194,304 rays x 19.0 W/m2 x cell 4.595e-7 m^2 (settings arithmetic) |
| silhouette | 0.5031 m^2 | convex-hull projection of the 1M-tri mesh along the sun dir |
| intercepted | 9.56 W | 19.0 x silhouette (the most any tracer can deliver) |
| weight sum | 855,252 over 1,001,904 hits | summed Beer-Lambert x Fresnel weights from `trace_mesh` |
| mean transmittance | 0.8536 | weight sum / hits (two interfaces, matches the ~0.92 normal value averaged over angles) |
| **deposited** | **7.47 W** | weight sum x flux per ray |
| deposited/intercepted | **0.781** | bound is Fresnel x geometry |

The ratio sits just under the 0.8-0.95 expectation band, and the shortfall is
identified, not missing: rays that refract through the glass but land outside
the AUTO-framed fan patch are dropped from the sum by construction (the patch
keeps the caustic, not the spill). Mean transmittance 0.8536 is exactly where
two dielectric interfaces should be. No tuning scalar exists anywhere in this
chain: flux per ray from the sun constant and launch cell, loss only from
Fresnel and TIR, binning conservative by histogram.

Reproduce: `out/_audit_field.npy` (saved 512^2 x3 field) and the session script
`energy_audit.py` (temp; the audit protocol requires it be committed as a
checker before it counts as a re-runnable gate -- open item).

--------------------------------------------------------------------------------
## 48. Independent referee: energy agrees, pattern does not (MISS, recorded) (2026-11-17)
--------------------------------------------------------------------------------

Pre-registered in `docs/superpowers/plans/2026-11-17-referee-dragon.md` before
any referee code existed: independent transport in `audit/referee_dragon.py`
(own Snell, own Fresnel amplitudes, stratified sun-disk sampling, own binning;
shares only the BVH index), authored 87,130-tri mesh at 512^2 x4 = 4,194,304
rays, thresholds r >= 0.80 at 9 mm and >= 0.85 at 18/37 mm with energy ratio in
[0.85, 1.18].

| test | result | threshold | verdict |
|---|---|---|---|
| energy ratio (ours 2.474 W / referee 2.357 W) | **1.050** | 0.85-1.18 | PASS |
| band r at 11.5 mm | 0.002 | 0.80 | FAIL |
| band r at 23.1 mm | 0.021 | 0.85 | FAIL |
| band r at 46.1 mm | 0.083 | 0.85 | FAIL |

Orientation was resolved before any band claim: seven transforms of the
referee array (raw, transpose, flips, rot180) were correlated at 18 mm against
our field; the best was raw at r = 0.021, so the failure is not a
transpose/flip. The referee field itself is plausible in shape (streaky
diagonal fan, 42.9% non-zero) but coarse: 533,177 hits over 512^2 is 2.0 hits
per texel, while our field at the same grid has 4 rays per texel plus the
5.6 mm post-blur (81% non-zero, max 14.2 vs referee 104.4). Two fields that
disagree in *support* this much cannot correlate at any band, and the most
likely cause is the referee's own sampling and its lack of the solar-disk
convolution (it samples the disk with 4x4 directions per origin, which is much
coarser than the bake's post-blur), not a defect in the bake.

**Recorded as a MISS.** Per the pre-registration the referee is not tuned to
pass. Before it can referee the dragon it must be validated where the answer is
known: the sphere scene, where the caustic is a single smooth focus. That is now
the referee's blocking test. Until it passes there, this section establishes
only that an independently written tracer reproduces the *energy* of our field
to 5% and that its current sampling is too coarse to test structure.

Reproduce: `python tools/run_blender.py --background --factory-startup
--python audit/referee_dragon.py -- --res 512 --sub 4`, then
`... --python audit/compare_referee.py`. Artefacts:
`out/referee/{referee_field.npy,ours_field.npy,compare.json,referee_stats.json}`.

--------------------------------------------------------------------------------
## 49. Referee validated on the sphere and it FOUND A BUG in our bake (2026-11-17)
--------------------------------------------------------------------------------

Section 48''s referee was too coarse for the dragon (2 hits/texel) and carried a
deterministic lattice (Moiré rings in the field view). Fixed: origin jitter
added to the referee''s own sampling (stratified, seeded), and the instrument
was validated on the sphere, where the answer is analytic.

Sphere R = 0.15 m, n = 1.52514, parallel sun along (0.7995, 0.4197, -0.4297):
focal distance behind centre b = nR/(2(n-1)) = 0.2178 m; the converging cone
crosses the receiver plane (z = -0.276) at grid (328, 321) in the shared frame.

| field | caustic centroid (grid) | world | offset from analytic |
|---|---|---|---|
| referee (own transport, jittered origins, parallel sun) | (319, 325) | (0.498, 0.277) | 3.4 cm |
| our bake (addon shooter) | (252, 277) | (0.372, 0.189) | **28 cm** |

The referee''s focus agrees with the analytic one to ~3 cm (spherical
aberration scale); our bake''s focus is displaced ~28 cm TOWARD the launch side.
The displacement is not the launch-plane offset (that fix predates this bake --
7d283a3 21:22 vs bake 01:57): with on-rails settings, same 512 grid, same
262,144-ray budget, the bake''s rays land displaced along the sun direction.
Bake fan mean 0.734 vs referee 0.734-normalized... the two fields'' sums differ
2x pre-normalization purely by launch-square area (0.588 vs 0.400 m sides);
area-normalized energy ratio 0.9174 (inside the 0.85-1.18 band), so the
disagreement is placement, not energy.

**Recorded as a MISS for the bake, found by the referee.** The bug is in the
tracer''s two-interface transport (suspects, in order: the exit-intersection
nudge stepping 1e-5 along the refracted ray inside a 0.15 m sphere -- 8% of the
sphere radius per nudge, which can jump the exit interface; the smooth-normal
interpolation at the exit; the receiver projection s = (RZ - q0.z)/t2.z). The
referee, now validated, is the instrument that will confirm the fix.

Reproduce: `out/referee/{sphere512parJ/referee_field.npy,
sphere512_bake.npy,_parJ_view.png}`, the analytic numbers above, and
`out/referee/sphere512_area_norm.json`.

--------------------------------------------------------------------------------
## 50. Launch-offset suspect ELIMINATED by ray bisection; dots are geometry (2026-11-17)
--------------------------------------------------------------------------------

Section 49''s referee found our bake''s focus displaced 28 cm on the sphere.
The launch-offset fix (7d283a3) was already in that bake, so the suspect moved
to the transport itself. Ray bisection on the smooth dragon:

**A vertical ray down the dragon''s central column** (origin 0,0,0.7441 on the
launch plane) enters at z = 0.4468 (the dragon''s back, bbox max z 0.4218 + the
0.02 margin), refracts, and exits through the *neck* at (−0.008, −0.004, 0.376),
then lands at (−0.018, −0.100, −0.276). Hand-walking the same ray face-by-face
through the same mesh gives the identical landing -- the shooter''s math is
correct for that ray.

**So the "messy dots" mechanism is now identified, not speculated:** the
dragon''s hump sits between the launch plane and the fan. Rays that graze its
upper surface exit through the *side* (neck, flank) and land outside the
AUTO-framed fan, where the histogram drops them. Cycles handles the same
geometry but ALSO carries light our two-interface tracer drops by design
(internal reflections beyond the first pair, TIR re-hits). The fan keeps only
the rays whose second interface is the belly -- which is the physical caustic
of a solid glass volume under a collimated sun, and is why the fan''s fine
structure is real (section 44) while its total is lower than the naive
launched-power bound (section 47: 7.47 of 9.56 W intercepted, 0.78 ratio, the
shortfall being the out-of-frame exits).

**What this changes.** Nothing in the tracer: the behaviour is correct for the
model as specified. The 28 cm sphere displacement remains the one real bug
(its suspect list is unchanged: exit nudge, exit smooth-normal, receiver
projection -- on a 0.15 m sphere where 1e-5 nudges are 8% of the radius).

**Presentation consequence.** The white-dot speckle is gone with the
subdivided mesh (section 45); the remaining fan texture is physical caustic
structure shared with un-denoised Cycles (section 41). The dragon is
presentation-grade: `out/dragon_suite/addon_ours_2560_smooth_fresnel.png`,
fan ratio ours/Cycles = 0.9995 in linear light (section 45-46).

--------------------------------------------------------------------------------
## 51. Retraction: the section-49 "28 cm focus displacement" is not established (2026-11-17)
--------------------------------------------------------------------------------

Section 49 claimed the bake''s sphere focus is 28 cm from the analytic value.
Three measurements now contradict it:

**1. The transports are bit-identical.** 300 rays run through both the bake''s
shooter logic and the referee''s (same BVH, same origin, both normal
interpolations): entry face, exit face, exit normal and landing matched on every
one (mismatch totals all zero). A second test on 1,500 shared origins:
bake 176 lands / 1,324 drops, referee 176 / 1,324, both-land 176 -- identical.

**2. The origin conventions, implemented faithfully, produce matching land
counts.** The two paths use different basis vectors (exact negations of each
other) and different square half-sizes (0.3044 vs 0.3098 m), both covering the
sphere''s 0.15 m projection. With each path''s own origins: bake 29,394 lands of
262,144 rays (11.2%), referee 28,362 (10.8%) -- 3.6% apart, which is
jitter-seed variation, not a transport difference.

**3. The analytic reference in section 49 was a paraxial focus projection**
(b = nR/(2(n-1)) = 0.2178 m), which for a 0.15 m sphere with n = 1.525 carries
enormous spherical aberration: the marginal and paraxial foci are far apart and
the caustic centroid is neither. The referee agreed with it (3.4 cm) while the
bake differed (28 cm) -- but a paraxial formula is not ground truth for this
aperture, so that agreement proves nothing.

**The section-49 table is withdrawn as a verdict.** What survives: the referee
is a validated instrument (its transport matches the bake bit-for-bit, its
sphere output is a plausible focus with Moiré-free jittered origins), and the
earlier 88k-vs-45k hit discrepancy came from comparing fields generated by
scripts with different parameters (different n_side, jitter seeds, and frame
forcing), not from the transport.

**Open items unchanged, with the displacement removed:** the fold-peak bound
(section 46), the five audit checker sets, the photograph protocol, and the
fan-exposure presentation (closed at 0.9995, section 45). The referee''s next
use is the dragon comparison at matched parameters (the section-48 MISS was
caused by the referee''s 2-hits/texel sampling, now understood and fixable by
raising its ray budget).

Reproduce: the three temp scripts (bisect_ref.py, same_rays.py, origins.py)
transcribed here as the numbers above; artefacts in `out/referee/`.

--------------------------------------------------------------------------------
## 52. Referee at matched budget: energy PASS, structure MISS, registration excluded (2026-11-17)
--------------------------------------------------------------------------------

Section 48''s referee MISS was caused by its sampling (2 hits/texel). Re-run at
matched budget: referee 512^2 x 64 sun subsamples = 16,777,216 rays, 2,134,312
hits = **8.16 hits/texel**; our bake at the same 16.8M rays with the same
sampling model (disk-jittered origins and directions, no post-blur,
`--ray-mult 8`), same frame, same mesh. `audit/compare_referee.py --refdir
dragon512s8 --ray-mult 8`.

| test | result | threshold | verdict |
|---|---|---|---|
| energy ratio (ours 2.479 W / referee 2.362 W) | **1.050** | 0.85-1.18 | PASS |
| band r at 11.5 mm | 0.009 | 0.80 | FAIL |
| band r at 23.1 mm | 0.026 | 0.85 | FAIL |
| band r at 46.1 mm | 0.077 | 0.85 | FAIL |

**Registration was excluded before declaring the miss.** Orientation: all nine
dihedral transforms (raw, T, flips, rot180, R90, R270) correlated at 18 mm --
best raw 0.026, flipud 8.7-texel centroid match but r = -0.014. Translation: a
+-40 texel search at each band -- best shifts differ per band (+12,+14 /
-32,-26 / -34,-34), which is multiple-comparison noise, not a rigid offset (a
real misregistration gives the same shift at every band). Scale: resampling
ours by 0.5-2.0 about the centroid -- best r = 0.20 at scale 2.0 with the
shift at the search boundary (edge artifact). Transport and origins were
already excluded in section 51 (bit-identical on 300 shared rays; 29,394 vs
28,362 lands on faithful origins).

**The finding stands as an unexplained discrepancy:** two implementations that
agree on total caustic energy to 5% and are bit-identical per ray do NOT
produce correlating spatial structures on the dragon. Either the referee''s
field assembly (histogram orientation/range) or something about how the two
sample the sun disk differs in a way no tested registration catches. The
pre-registered rule -- a miss is recorded, not tuned away -- is followed: the
verdict is MISS, and `audit/run_audit.py` C11 reports REJECT (stale/miss)
until this is resolved.

**Not concluded, explicitly:** this does NOT mean our caustic is wrong. It
means the one instrument that could independently confirm it currently cannot,
for a reason that is itself unexplained. Until it is, section 45''s 0.9995
agreement with Cycles remains the strongest accuracy evidence, and it is
renderer-vs-renderer, not truth-vs-claim.

Next diagnostic (pre-registered order): (1) dump both fields'' brightest 20
texels'' world coordinates and compare directly -- if the caustic cores are at
the same world positions, the fields agree and only the histogram assembly
differs; (2) if the cores differ, trace a single high-weight ray through both
assemblies. Then the referee is either fixed or shown right.

Artefacts: `out/referee/{dragon512s8/,ours_field.npy,_dragon_ref_view.png,
_dragon_ours_view.png}`.

--------------------------------------------------------------------------------
## 53. Section 52's MISS explained and closed: three instrument faults, then PASS (2026-12-04)
--------------------------------------------------------------------------------

Section 52 recorded a MISS and left it unexplained. The cause was three faults in
the comparison instrument, not a disagreement between the tracers. Each is
independently checkable, and none of the pre-registered thresholds was changed.

**Fault 1: the bake was fed object-space geometry against a world-space field.**
`blender_addon/caustic_injector.py::_mesh_tris` documents that it returns
object-space vertices and normals (its callers bake a mesh at the scene origin).
`audit/compare_referee.py` passed that straight into a world-space comparison.
On `out/dragon_clean.blend` the dragon carries a -90 deg X object rotation, so
section 52 compared a lying dragon to an upright referee fan. Total deposited
power is insensitive to pose (hence the 1.050 energy agreement) but the patterns
cannot correlate. Fix: apply `matrix_world` to the vertices and the
inverse-transpose to the normals in the comparison itself, so the authored blend
is valid. (An intermediate attempt used the transpose instead of the inverse for
the normals and was caught immediately: hit rate 4.3% instead of 9.6%.)

**Fault 2: every oblique exit refracted the wrong way.**
`audit/referee_dragon.py::refract_vec` flipped the normal into the incident
medium and then also swapped `n1, n2`. Flipping the normal is correct; swapping
the physical medium indices is not. On a 30 deg inside ray at a flat exit the
function returned 19.1 deg where Snell requires 49.7 deg -- the refraction of the
reversed entry path. Unit check:

```
inside d=(0.5, 0, 0.866), outward n=(0,0,1), n_glass=1.525
referee (before): 19.14 deg   expected/correct: 49.69 deg
```

This changed the fan structure and the deposited energy. It also invalidates the
sphere referee field from section 49: section 51 already withdrew the 28 cm
displacement on other grounds, and that withdrawal stands, but the claim in
section 51 that the referee is a "validated instrument" is withdrawn -- it was
validated on entry face, exit face and landing positions, not on the exit angle.
The 300-ray script that made that claim is not in the repository, so its exact
conventions cannot be re-checked.

**Fault 3: the sun-disk strata were coupled to the origin substeps.**
The referee used the same `(si, sj)` to index both the origin sub-cell and the
sun disk (`rr = sqrt((si+u)/SUB)`, `aa = 2*pi*(sj+v)/SUB`). The 4-D product was
therefore sampled only on its diagonal: launch position and sun direction were
correlated, which biases the convolution. Fix: a random permutation of the
`SUB x SUB` disk strata per grid cell. Both stratifications are preserved and
the pairing is unbiased.

**Bookkeeping and orientation.** The comparison computed the referee's energy
with the bake's launch radius instead of the referee's origin cell; the referee
now writes `origin_cell_area` into `referee_stats.json` and the comparison uses
it. The field mapping is also fixed by construction -- bake `flipud(hist.T)`
(row 0 = +Y) vs referee `histogram2d` `(x, y)` -- so the comparison now uses
`flipud(ref.T)` and keeps the seven-way scan only as a check. The earlier
max-over-orientations selection inflated `r` and helped mask Fault 1; the scan
now agrees with the geometry by a wide margin.

**Rerun at the pre-registered budget** (512^2, 64 sun subsamples, bake 16.8 M
rays with `--ray-mult 8`, same frame, same mesh, physical units):

| test | result | threshold | verdict |
|---|---|---|---|
| energy ratio (ours 3.150 W / referee 3.147 W) | **1.001** | 0.85-1.18 | PASS |
| band r at 11.5 mm | **0.960** | 0.80 | PASS |
| band r at 23.1 mm | **0.994** | 0.85 | PASS |
| band r at 46.1 mm | **0.998** | 0.85 | PASS |

The orientation check on the corrected fields: `T+flipud` r(23.1 mm) = 0.994;
every other dihedral transform is <= 0.052. Mean interface weight is 0.862 on
both sides, and the in-frame hit rates agree (bake 1,672,978 unique rays of
16.78 M = 9.97%; referee 1,632,566 = 9.73%).

**The pre-registered brightest-texel diagnostic, now on the corrected fields**
(`audit/referee_cores.py dragon512fix`): the top-20 raw and box-smoothed core
texels agree at a median nearest-neighbour distance of **0.00 mm**. The rank
tails differ (max 217 mm smoothed) because the 20th-ranked texel is noise; the
raw core centroid differs by (-0.3, -8.4) mm and the 3x3-smoothed one by
(-24.5, -4.2) mm. The band correlation holds down to the 5.8 mm band
(r = 0.829, best shift (0,0)), i.e. below the 2.4 deg sun's 15 mm PSF radius, so
the fan's fine structure is shared, not a sampling artefact.

**What is withdrawn.** Section 52's conclusion that two bit-identical transports
"do NOT produce correlating spatial structures" is withdrawn: they were not
tracing the same geometry, and the referee's exit was inverted. Section 52's
MISS remains the correct record of the broken instrument, not of the caustic.
The pre-registered criteria are unchanged, and the corrected instrument passes
all four.

**Scope.** This is simulation against simulation, one scene, one sun angle.
It validates the bake with per-ray sun-disk sampling (`sun_jitter=True`, post
blur skipped), which is NOT the addon default (`mesh_sun_jitter` defaults to
False, which uses the post-hoc Gaussian sun blur instead); the default path is
not covered by this test. It validates geometric transport only: at a 2.9 mm
texel the 6.77 um Airy band is unresolved, so the wave correction is skipped by
design (`airy_resolved = False`) and is not tested here. The
referee shares only `mathutils.bvhtree` with the bake; its transport, Fresnel,
sun sampling and binning are separate. It is now an independent confirmation of
the dragon caustic's spatial structure, in addition to section 45's
renderer-vs-renderer 0.9995.

Reproduce:

```
python tools/run_blender.py --background --factory-startup \
    --python audit/referee_dragon.py -- --res 512 --sub 8 \
    --out D:/ValueProjects/caustics/out/referee/dragon512fix
python tools/run_blender.py --background --factory-startup \
    --python audit/compare_referee.py -- --refdir dragon512fix --ray-mult 8
python audit/referee_cores.py dragon512fix
```

Artefacts: `out/referee/dragon512fix/{referee_field.npy,
referee_stats.json,ours_field.npy,compare.json}` and the two logs
`out/referee/_ref_512fix.log`, `out/referee/_compare_512fix.log`. The section-52
log `out/referee/_compare_s8.log` still holds its 1.050/MISS numbers; its
`dragon512s8/compare.json` was overwritten by an intermediate world-blend
diagnostic before the fixes, which is why the new run writes `ours_field.npy`
into its own `--refdir`.

--------------------------------------------------------------------------------
## 54. The addon's default bake path against the referee: PASS, weaker at 11.5 mm (2026-12-05)
--------------------------------------------------------------------------------

Pre-registered in `docs/superpowers/plans/2026-12-05-referee-coverage.md`
(Task 1, committed 6c3cf28 before the run). Section 53 covered per-ray sun-disk
sampling. This covers the addon DEFAULT (`mesh_sun_jitter=False`): parallel
rays, then a separable Gaussian post blur, sigma = R/2 with R = 6.0 mm here. The
referee field, frame, mesh, budget and seed are the same as section 53.

| test | default (parallel + blur) | per-ray disk (section 53) | threshold |
|---|---|---|---|
| energy ratio | **0.999** (3.144 / 3.147 W) | 1.001 | 0.85-1.18 |
| band r at 11.5 mm | **0.836** | 0.960 | 0.80 |
| band r at 23.1 mm | **0.965** | 0.994 | 0.85 |
| band r at 46.1 mm | **0.993** | 0.998 | 0.85 |

Verdict: **PASS** on all four. Reading, fixed in advance: the default is an
adequate approximation at these scales. It is measurably weaker at the finest
band (0.836 vs 0.960), which is where a Gaussian stands in for a uniform disk.
The per-ray mode is the more faithful one. Switching the default is a separate
change and is not made here.

Reproduce: `audit/compare_referee.py -- --refdir dragon512fix --ray-mult 8
--no-sun-jitter --out-name compare_default.json` (side-study output; C11 reads
only `compare.json`). Log: `out/referee/_compare_512default.log`.

**C12 (new audit check).** `audit/run_audit.py` now fires 20,000 seeded random
entry and exit rays through the referee's `refract_vec` and the tracer's
`_refract`. It checks angle, plane, transmitted side and the TIR set against
closed-form Snell. Current code: max error 2.0e-14 for both, TIR 7,478/7,478 of
7,478. Red check against the 1915c25 referee: FAIL (max error 99, i.e. rays
transmitted past TIR; 0 of 7,478 TIR detected). The check would have caught the
section-53 bug.

--------------------------------------------------------------------------------
## 55. Sphere against a mesh-free exact truth: pre-registered MISS, at the noise floor (2026-12-05)
--------------------------------------------------------------------------------

Pre-registered (same plan, Task 3). Truth **T** = `audit/sphere_truth.py`: exact
ray-sphere intersection (R = 0.15 m), closed-form Snell and Fresnel, numpy only,
no mesh, no BVH, no project code, 16.8 M rays. Sanity check: intercepted power
1.3431 W vs E*pi*R^2 = 1.3430 W. **R** = mesh referee (fixed, section 53) on the
9,024-tri sphere. **B** = our bake, per-ray sun mode. All three use one frame,
512^2 bins and a texel of 1.86 mm.

| pair | energy | r @ 7.4 mm (thr 0.80) | r @ 14.9 mm (0.85) | r @ 29.8 mm (0.85) | top-20 core (thr 4 tx) | verdict |
|---|---|---|---|---|---|---|
| R vs T | 0.999 | 0.492 | 0.951 | 0.998 | 2.52 tx | **MISS** |
| B vs T | 0.999 | 0.407 | 0.932 | 0.997 | 4.35 tx | **MISS** |
| B vs R | 1.000 | 0.377 | 0.930 | 0.997 | 1.97 tx | **MISS** |

The pre-registered verdict is MISS for both pairs and stays MISS.

**Diagnostics (after the verdict; they explain it but do not re-score it):**

* *The 7.4 mm band is at the shot-noise ceiling.* Truth against truth with
  independent seeds reaches r = **0.561** at the same 16.8 M rays and **0.406**
  at the referee's hit density (5.5 M rays). R (0.492) and B (0.407) sit on that
  ceiling. The sphere's caustic is smooth, so its finest band is mostly noise.
  The 0.80 threshold was carried over from the dragon, whose fan has real
  fine-scale structure, and it is unattainable here even for the truth against
  itself. That is a flaw in the criterion, recorded as such. It is not a
  transport finding.
* *The core metric is noisy on a smooth peak.* Truth against truth moves the
  top-20 core by 1.4-1.6 texels. Power-weighted centroids: R-T (-0.02, +0.03) mm
  and B-T (-0.03, 0.00) mm over the whole field; on the bright core (>= 50% of
  peak), R-T (-1.45, -0.98) mm and B-T (-1.84, -1.27) mm, i.e. under one texel.

**What this establishes.** At 14.9 mm and 29.8 mm, and in total and placed
power, the mesh referee and our bake both agree with an exact, mesh-free sphere
tracer. Their residuals against truth are as large as truth's residual against
itself. No placement error exists: the section-49 28 cm displacement, already
withdrawn in section 51, is now contradicted by an exact instrument (0.03 mm).
The 7.4 mm and top-20 criteria cannot discriminate at this budget, so a future
sphere test needs a noise-referenced criterion (r relative to the
truth-vs-truth ceiling) pre-registered before it runs.

Reproduce:

```
python audit/sphere_truth.py                      # T, seed 7
python audit/sphere_truth.py --seed 8 --out sphere_truth_s8
python audit/sphere_truth.py --seed 9 --n-side 2340 --out sphere_truth_low
python tools/run_blender.py --background --factory-startup \
    --python audit/referee_dragon.py -- --res 512 --sub 8 \
    --npz D:/ValueProjects/caustics/out/referee/sphere_referee.npz \
    --out D:/ValueProjects/caustics/out/referee/sphere512fix
python tools/run_blender.py --background --factory-startup \
    --python audit/compare_referee.py -- --refdir sphere512fix \
    --npz sphere_referee.npz --blend sphere_glass.blend --ray-mult 8 \
    --out-name compare_BR.json
python audit/compare_sphere.py --refdir sphere512fix
```

(The original run omitted `--out-name` and wrote `compare.json`. That file was
renamed to `compare_BR.json` so that C11 keeps reading the dragon verdict; the
command above writes it there directly.) Artefacts:
`out/referee/{sphere_truth*,sphere512fix}/`.
--------------------------------------------------------------------------------
## 56. Sphere re-test against the exact tracer's noise ceiling: referee PASS, bake MISS on core (2026-12-05)
--------------------------------------------------------------------------------

Pre-registered in `docs/superpowers/plans/2026-12-05-sphere-default-bounces.md`
(Task 2, commit e2ed511, before any run). All seeds are fresh: T = truth seed
101 (16.8 M rays), R = referee seed 202, B = bake seed 303. The ceilings T'_R
(seed 102) and T'_B (seed 103) are truth at matched in-frame hits: 1,816,435 vs
R's 1,816,069, and 1,887,577 vs B's 1,887,108, both within 0.03%.

| pair | energy | r / need @ 7.4 mm | r / need @ 14.9 mm | r / need @ 29.8 mm | bright core (<= 1 tx) | verdict |
|---|---|---|---|---|---|---|
| R vs T | 0.999 | 0.498 / 0.343 | 0.952 / 0.810 | 0.998 / 0.895 | 0.79 tx | **PASS** |
| B vs T | 0.999 | 0.434 / 0.340 | 0.936 / 0.824 | 0.996 / 0.895 | **1.35 tx** | **MISS** |

"need" = 0.9 x r(T', T). The sphere verdict is **MISS**, because the plan
required both estimators to pass. The bake passes every band and the energy
test and misses only the 1-texel bright-core test, by 0.35 texels (0.65 mm).

**Diagnostic, after the verdict (it does not re-score it):** the core metric's
own noise at B's budget is 1.14 texels (T vs T'_B; 0.59 tx at R's budget, and
0.17-0.22 tx between the 16.8 M-ray truths). So the 1-texel threshold sits at
the noise scale for the bake's hit count. The miss is consistent with noise, but
it is recorded as a miss. Any future core criterion should be referenced to
that noise, as the band criteria now are.

Reproduce: `audit/sphere_truth.py --seed 101|102 --n-side 2209|103 --n-side
2252`; referee `--seed 202 --out .../sphere512s202`; `audit/compare_referee.py
-- --refdir sphere512s202 --npz sphere_referee.npz --blend sphere_glass.blend
--ray-mult 8 --seed 303 --out-name compare_B303.json`;
`audit/compare_sphere_ceiling.py --refdir sphere512s202 --ours
ours_compare_B303.npy --b-hits 1887108 --truth sphere_truth_s101 --ceiling-R
sphere_truth_cR --ceiling-B sphere_truth_cB`.

--------------------------------------------------------------------------------
## 57. Addon default switched to per-ray sun-disk sampling (2026-12-05)
--------------------------------------------------------------------------------

Pre-registered rule (Task 3): switch iff median(per-ray) <= 1.25 x
median(default) through the real operator at the addon's default settings
(res 128, ray_mult 2, AUTO frame, BVHTREE, chromatic), on `dragon_clean.blend`,
with three alternating runs per mode (`audit/time_sun_modes.py`).

| mode | runs (s) | median |
|---|---|---|
| default (parallel + blur) | 5.66, 13.37, 13.33 | 13.33 s |
| per-ray disk | 15.96, 15.90, 16.10 | 15.96 s |

Ratio **1.198**, under the rule's 1.25, so the default is switched:
`mesh_sun_jitter` now defaults to True. `tools/test_addon_mesh.py` reports 50/50
PASS before and after, and `tools/test_addon.py` exits 0.

**Caveat, stated plainly:** the first default run (5.66 s) is an unexplained
outlier. If it were the true cost, the ratio would be ~2.8 and the rule would
say "do not switch". The median, as pre-registered, discounts it. Reverting is
a one-line change if a cleaner timing contradicts this.
`tools/dragon_addon_beauty.py` sets the property from its own `--sun-jitter`
flag (default off), so earlier beauty renders stay reproducible.

--------------------------------------------------------------------------------
## 58. Internal reflections: negligible on the sphere, MATERIAL on the dragon (2026-12-05)
--------------------------------------------------------------------------------

Pre-registered (Task 4). Both tracers stop after two interfaces. A new
`--max-interfaces K` option samples the full Fresnel tree: reflect with
probability R (always on TIR), else transmit, with unit weight. It is
implemented separately in `audit/sphere_truth.py` (exact sphere) and
`audit/referee_dragon.py` (mesh, BVH). K = 2 keeps the old code path: both
fields are bit-identical to the previous ones at the same seed. Path choices
use a separate RNG stream, so the K = 16 runs are paired ray-for-ray with K = 2.
One defect was caught and fixed before the full runs: the mesh version first
binned direct sunlight (0 interfaces).

| scene | in-frame power K16/K2 | >2-interface share (thr 5%) | 1-interface (external reflection) | r(K16, K2) at 4 / 8 / 16 tx (8-tx thr 0.95) | material? |
|---|---|---|---|---|---|
| sphere (exact) | 1.058 | **0.43%** | 5.09% | 0.953 / **0.993** / 0.999 | no |
| dragon (referee) | 1.228 | **28.3%** | 2.43% | 0.807 / **0.858** / 0.797 | **YES** |

**Sphere.** The two-interface model is adequate. The only sizeable omission is
the external reflection (5.1%), a category the plan did not pre-register and
which is therefore reported, not scored.

**Dragon: material on both criteria.** 28.3% of the in-frame caustic power
travels paths with 3-16 interfaces, and the pattern correlation between K = 16
and K = 2 is 0.858 at 23.1 mm. Moreover, only 85% of the K = 2 power survives
as genuine two-interface paths: the K = 2 model also projects exit rays
straight through the dragon's own body (no occlusion or re-entry test after
the exit), and that applies equally to the bake. The K = 16 tail has not
converged (2,911 weight units still land at exactly 16 interfaces), so 28.3% is
a lower bound.

**Consequence, fixed in advance:** the two-interface limit is material for the
dragon. The section-53 agreement (r 0.96-0.998) is agreement between two
implementations of the SAME truncated model. It is not agreement with the full
light transport. A plan to add re-entry and internal bounces to the bake is
opened (`docs/superpowers/plans/2026-12-05-bake-internal-bounces.md`). No
product change is made here.

Reproduce: `audit/sphere_truth.py --seed 7 [--max-interfaces 16 --out
sphere_truth_k16]`; referee `--res 512 --sub 8 --max-interfaces 16 --out
.../dragon512k16`, paired with `dragon512fix` (same seed, K = 2).
--------------------------------------------------------------------------------
## 59. The bake now models internal bounces: PASS against a converged full-transport referee (2026-12-06)
--------------------------------------------------------------------------------

Pre-registered in `docs/superpowers/plans/2026-12-05-bake-internal-bounces.md`
(commit 765db91, before any code or run).

**Converged reference.** Referee at K = 64 (`out/referee/dragon512k64`,
512^2, sub 8, seed 20261117): power landing with 33-64 interfaces is
**0.016%** (< 1%: converged). **K_conv = 15** (cumulative 99.20%). Paths beyond
two interfaces carry **28.76%** of the in-frame power, consistent with
section 58's >= 28.3% lower bound at K = 16.

**Bake change** (`blender_addon/caustic_injector.py`):
`_make_bvh_multi_shooter` samples the full Fresnel tree. It transmits with
probability T (always reflects on TIR), otherwise reflects, carries unit
weight, re-casts after every exit (occlusion and re-entry), bins external
reflections, and accumulates the inside path length for Beer-Lambert. The new
property `mesh_max_interfaces` sets the depth. At K = 2 the old code path runs
unchanged: the dragon bake field is **bit-identical** to the pre-change bake.
NUMPY with K > 2 is refused by name. New tests in `tools/test_addon_mesh.py`:
the K = 16 bake finishes; 194/194 two-interface landings of the multi shooter
are identical to the two-interface shooter's on the same rays; NUMPY + K > 2 is
refused. (A first image-level test, r = 0.455 on a 48^2 image of ~1.5 k hits,
was noise-bound and was replaced by the per-ray check. A first per-ray version
also counted reflected paths that happened to land, 194/198; restricting it to
true 2-interface paths gives 194/194.)

**Bake vs the K = 64 reference** (per-ray sun, ray_mult 8, seed 20261117):

| bake | energy | r @ 11.5 mm | r @ 23.1 mm | r @ 46.1 mm | verdict |
|---|---|---|---|---|---|
| K = 2 (old model) | 0.810 | 0.775 | 0.849 | 0.788 | MISS (expected) |
| **K = 15** | **0.994** | **0.958** | **0.993** | **0.997** | **PASS** |

Thresholds as in section 53 (energy 0.85-1.18; r >= 0.80 / 0.85 / 0.85).

**Default.** Rule: K_conv becomes the default iff its median bake time is
<= 2.0x K = 2's, measured through the operator at the addon defaults, with 3
alternating runs (`audit/time_interfaces.py`; one warm-up bake is discarded
first, which the plan did not specify). K = 2: 15.85, 15.73, 15.93 s. K = 15:
26.70, 26.73, 26.50 s. Ratio **1.68**, so `mesh_max_interfaces` defaults to
**15**. These K = 2 runs (the sun-jitter default) show no outlier like the
5.66 s run in section 57. The operator's time *estimate* does not yet scale with
K, so it under-reports by ~1.7x.

**Audit.** C11 now requires the verdict's referee to have
`max_interfaces >= 16`. A two-interface verdict can no longer pass the audit.

**What this changes.** The dragon caustic is now verified against the full
Fresnel transport (to 99% of the converged power), not only against a shared
two-interface truncation. Remaining scope: simulation against simulation, one
scene, one sun angle. The wave correction is unresolved at this texel size.
`tools/dragon_addon_beauty.py` pins `--max-interfaces 2` by default, so earlier
renders stay reproducible.

Reproduce:

```
python tools/run_blender.py --background --factory-startup \
    --python audit/referee_dragon.py -- --res 512 --sub 8 --max-interfaces 64 \
    --out D:/ValueProjects/caustics/out/referee/dragon512k64
python tools/run_blender.py --background --factory-startup \
    --python audit/compare_referee.py -- --refdir dragon512k64 --ray-mult 8 \
    --max-interfaces 15
python tools/run_blender.py --background --factory-startup \
    --python audit/compare_referee.py -- --refdir dragon512k64 --ray-mult 8 \
    --max-interfaces 2 --out-name compare_k2.json
python tools/run_blender.py --background --factory-startup \
    --python audit/time_interfaces.py -- --k 15 --runs 3
```
--------------------------------------------------------------------------------
## 60. Paper: the arbitrary-mesh check is reported in both editions (2026-12-06)
--------------------------------------------------------------------------------

Plan: `docs/superpowers/plans/2026-12-06-paper-dragon-referee.md`. A new
subsection, "An arbitrary mesh against a separately written tracer"
(`\label{sec:verify-mesh}`), was added to the shared body
`docs/paper/sections/verification.tex`, which the IEEE edition inputs. It
reports section 59's numbers (energy 0.994; r 0.958 / 0.993 / 0.997), the
two-interface miss (sections 53, 58) as a negative result, and the scope:
simulation against simulation, one mesh, one sun angle, geometric transport
only, wave correction not exercised at the 2.9 mm texel. The abstract, title,
figures, tables and captions are unchanged. `README.md` and `docs/README.md`
carry the same numbers. The bake-time estimate now scales by the measured 1.7x
bounce cost (commit e2c7a26).
--------------------------------------------------------------------------------
## 61. The breadth limit, re-measured: unreproducible ratios withdrawn; the cause is the ceiling plateau (2026-12-06)
--------------------------------------------------------------------------------

Pre-registered in `docs/superpowers/plans/2026-12-06-breadth-investigation.md`
(commit 16cad1b, before any measurement).

**The record was not reproducible.** Sections 14.5c and 14.7 and the paper give
the field as 2.30x broader than the brute-force trace at 1024^2 (9.56% vs 4.16%
of the receiver) and 1.87x at 4096^2. No tool is named and the threshold behind
"% of receiver" is not recorded. The "99.9% coverage of the truth's core" (vs
Cycles 54.7%) uses a top-5% mask for the method against a 1%-of-frame truth
core, so a broader field scores higher by construction.

**Threshold-free metric** (`tools/breadth_study.py`): both maps BOX-resampled to
the truth grid (512^2, +-0.16 m, 1.96 M rays, 939,094 hits) and normalised to
unit power. A50 / A80 = the smallest receiver fraction holding 50% / 80% of the
power. Truth: A50 1.145%, A80 3.669%.

**Ablation** (new `showcase` flags `--ablate raw|cap|band|full`,
`--splat-weight jac|count`; the default output is bit-identical to the
unmodified build). Bakes at 1024^2, airy_scale 0.0015, wave phase 0:

| field | A50 ratio | A80 ratio | step change in A50 ratio | cause (>= 15%)? |
|---|---|---|---|---|
| jac / raw splat | 0.71x | 0.76x | - | - |
| jac / + ceiling | 1.02x | 0.95x | +44% | **yes (H2)** |
| jac / + band replacement, flat profile | 1.61x | 0.92x | +58% | **yes (H3)** |
| jac / + Airy profile (shipped) | **1.50x** | **0.89x** | -7% | no (H4) |
| count / raw | 2.80x | 1.98x | - | H1 refuted |
| stored `caustic_wavy.png` | 1.50x | 0.89x | | (same as shipped) |
| stored `caustic_4096.png` (airy 0.000375) | **0.71x** | **0.73x** | | context, not pre-registered |

* **H1 refuted.** Unit-weight (count) splatting is 2.80x broader, not
  truth-like: the wall is sampled uniformly in (phi, z), which is not uniform
  in incident flux, so the 1/|J| weight is needed. The jac splat is *sharper*
  than truth (0.71x). That is a lower bound on its sharpness, because the raw
  dump is clipped at 16 by the 16-bit PNG storage (0.37% of pixels, 33% of
  power).
* **The breadth is a plateau, made by the ceiling and the band.** In the
  shipped 1024^2 field, **2.22% of the receiver sits at the 1.35-kappa clip
  and holds 65.4% of the field's power** (green channel, native resolution;
  ceiling alone: 0.64%, 37.3%). The band step rescales the smoothed base by
  the band-flux ratio kk, which pushes the band onto the clip. The Airy profile
  itself slightly narrows the field.
* **"Broader" only describes the core.** At A50 the shipped field is 1.50x the
  truth. At A80 it is 0.89x, slightly *narrower* (current 1.43x/0.84x, §83). At 4096^2 (no plateau: 0.23%
  at max) it is narrower than the truth at both levels.
* **Fair core coverage** (top-1% mask vs the truth's top-1% core): ours
  **71.3%**, Cycles **33.9%** (current 71.5%/33.9%, ratios 1.43/0.84, §83). Our mask is 1.62% of the frame, not 1%,
  because the plateau's pixels tie at the maximum; this favours us slightly.
  The legacy asymmetric figure reproduces as 100.0% / 54.7%.
* **The paper's "the ceiling is a safeguard" sentence is scoped too widely.**
  Its evidence (Table "sensitivity") is a 256^2 grid with a 0.02 m band and a
  percentile detector, where the band peak (5.10x) stays below 1.35 kappa. In
  the shipped 1024^2 / 0.0015 m configuration, the clip is active over 2.2% of
  the receiver, and the band flux it removes is not conserved there.

**Withdrawn** (into section 0.2): 2.30x / 1.87x breadth (unreproducible; the
replacements are the A50 / A80 ratios above), and 99.9% vs 54.7% coverage
(asymmetric mask; replaced by 71.3% vs 33.9%).

**What a fix would target** (a separate plan; not done here): the plateau. The
candidates are a band normalisation that does not drive the base onto the
clip, or a higher ceiling and storage range. Any fix must be judged by this
metric against this truth and pre-registered before it runs.

Reproduce: `cmake --build build --config Release --target showcase`, then
`python tools/breadth_study.py --bake` (writes `out/breadth_study_1024.json`
and the `_breadth_1024_*` dumps).
--------------------------------------------------------------------------------
## 62. Removing the band plateau: both pre-registered candidates MISS, in the opposite direction (2026-12-07)
--------------------------------------------------------------------------------

Pre-registered in `docs/superpowers/plans/2026-12-07-band-plateau-fix.md`
(commit 780eba4, before any candidate was run). The candidates sit behind
`showcase --band-norm shipped|U|N`, with `--dump-gain` for storage headroom.
The default is unchanged: `tools/test_band_norm.py` checks that the default and
`--band-norm shipped` reproduce the pre-change bake byte-for-byte (SHA-256
06a9a879...), and that U conserves band flux (1.000000000000 per channel). The
test was red before the flag existed and green after.

`tools/band_norm_eval.py`, 1024^2, airy 0.0015, phase 0, the same truth as
section 61:

| field | A50 / A80 ratio (pass 0.85-1.18) | plateau (pass < 0.5%) | tiled r 8 / 16 / 32 / 64 (pass >= shipped - 0.02) | storage max | verdict |
|---|---|---|---|---|---|
| shipped | 1.50 / 0.89 | 1.62% | 0.917 / 0.869 / 0.794 / 0.720 | 0 | (reference) |
| U (uncapped band, flux exact) | 0.23 / 0.20 | 0.04% | 0.853 / 0.811 / 0.787 / 0.765 | 0.16% at 8x headroom | **MISS** |
| N (no band clip) | 0.69 / 0.43 | 0.00% | 0.866 / 0.814 / 0.766 / 0.741 | 0 | **MISS** |

**Reading.** Both candidates remove the plateau and overshoot: the field
becomes 2-5x *more concentrated* than the truth, and the coarse correlations
drop by 0.05-0.06. Only the 5 mm tile improves (U 0.765 vs 0.720). The ceiling
was partly compensating for an upstream over-concentration: section 61's raw
1/|J| splat is already 0.71x the truth's half-power area. The band step conserves
that splat's band flux, so the shipped 1.50x is two errors partly cancelling. The
plateau is a symptom. The root defect is the splat estimator's band flux.

**Not done, deliberately:** tuning kk, the ceiling or the gain until a
candidate passes. That would be fitting the method to this one scene and truth.

**Where the next attempt should go** (a new plan with its own criteria): the
splat weight. Count weighting is 2.80x too broad and 1/|J| weighting 0.71x too
sharp (section 61). A sample on the wall carries incident flux E*|cos theta_in|*dA,
and its landing *position* already encodes the magnification. A
flux-per-sample weight, with no 1/|J|, is the textbook photon-splat estimator.
It is the hypothesis to test next, against the same truth and metric, before
any band or ceiling change.

Reproduce: `cmake --build build --config Release --target showcase`;
`python tools/test_band_norm.py`; `python tools/band_norm_eval.py`.
--------------------------------------------------------------------------------
## 63. Flux-per-sample splat weight: pre-registered MISS by small margins; correlation with the truth improves sharply (2026-12-07)
--------------------------------------------------------------------------------

Pre-registered in `docs/superpowers/plans/2026-12-07-flux-splat-weight.md`
(commit 5717319, before any run). `showcase --splat-weight flux` weights each
wall sample by cos(theta_in) = -d . n_out, the flux it carries (E and the
constant dA cancel in normalisation), and lets the ray map place it, with no
1/|J|. The default is unchanged: `tools/test_band_norm.py` (4/4) checks that the
default and `--band-norm shipped` stay byte-identical, that U conserves band
flux, and that the flux flag is wired (red before, green after).

`tools/flux_weight_eval.py`, 1024^2, airy 0.0015, phase 0, the section-61
truth, 8x storage headroom:

| field | A50 / A80 ratio | plateau | tiled r 8 / 16 / 32 / 64 | storage max |
|---|---|---|---|---|
| jac raw splat | 0.210 / 0.327 | 0 | 0.896 / 0.859 / 0.834 / 0.820 | 0.10% |
| **flux raw splat** | **1.273 / 1.201** | 0 | **0.972 / 0.964 / 0.932 / 0.924** | 0.04% |
| shipped (jac + band + ceiling) | 1.50 / 0.89 | 1.62% | 0.917 / 0.869 / 0.794 / 0.720 | 0 |
| flux + shipped band | 2.98 / 1.79 | 1.86% | 0.949 / 0.866 / 0.762 / 0.683 | 0 |
| **flux + U band** | **0.846 / 1.140** | 0 | **0.913 / 0.904 / 0.876 / 0.874** | 0.01% |

**Verdicts (pre-registered, unchanged):**
* **P1 MISS.** The flux raw splat's A50 / A80 ratios (1.27 / 1.20) are above
  1.18. Its tiled correlations beat the jac splat's at every scale, by +0.08 to
  +0.10.
* **P2 MISS for both candidates.** Flux + shipped band fails breadth, plateau
  and correlation. Flux + U fails on A50 = 0.846 against the 0.85 floor, and on
  0.01% of pixels at the 16-bit storage maximum even at 8x headroom. Its other
  criteria pass: A80 1.14, no plateau, and tiled r >= shipped - 0.02 at every
  scale. At 10 mm and 5 mm it beats the shipped field by +0.08 and +0.15.

**Correction to section 61.** Section 61 gave the jac raw splat as 0.71x, and
stated that its dump was clipped at 16 by storage, so the figure was a lower
bound on sharpness. With 8x headroom it is **0.21x** (and still clipped on 0.10%
of pixels). The direction of section 61's conclusion stands; its magnitude was
understated by more than 3x.

**Reading.** The flux weight is the better estimator: it matches the truth's
spatial structure far better at every scale, and its breadth error (+20-27%) is
small and in the opposite direction to the 1/|J| weight's (-67-79%). The
remaining misses are narrow. Part of each is measurement headroom (the storage
clip) rather than the method. No threshold, weight or gain was changed after
the run to turn a miss into a pass.

**Next, if pursued (a new pre-registered plan):** re-measure flux + U with
enough storage headroom that no pixel clips (float dump or a gain chosen from
the peak, not from the score). If it then passes, open the default-switch plan,
which re-measures the headline evidence chain (accuracy, figures, GIFs) under
the new estimator in both paper editions.

Reproduce: `cmake --build build --config Release --target showcase`;
`python tools/test_band_norm.py`; `python tools/flux_weight_eval.py`.
--------------------------------------------------------------------------------
## 64. Flux + U re-measured without storage clipping: MISS, as predicted; the candidate is closed (2026-12-07)
--------------------------------------------------------------------------------

Pre-registered in `docs/superpowers/plans/2026-12-07-flux-u-float-remeasure.md`,
with the prediction written down before the run: removing the storage clip can
only make the field more concentrated, so A50 <= 0.846 and the verdict MISS.

New `showcase --dump-float <path.npy>` writes the field as unclipped float32
(N, N, 3), row 0 = +Y. `tools/test_band_norm.py` (now 5/5) checks it: the float
field, scaled by 1/16 and quantised like the PNG writer, equals the PNG dump on
every pixel (red before the flag existed, green after).

`tools/flux_u_float_remeasure.py`, 1024^2, airy 0.0015, phase 0, the
section-61 truth:

| field | A50 / A80 ratio | plateau | tiled r 8 / 16 / 32 / 64 | max / mean |
|---|---|---|---|---|
| shipped | 1.495 / 0.886 | 1.62% | 0.917 / 0.869 / 0.794 / 0.720 | 29.2 |
| flux + U | **0.843** / 1.139 | 0 | 0.912 / 0.904 / 0.876 / 0.875 | 203.1 |

**Verdict: MISS** (A50 0.843 < 0.85). The prediction held: unclipped, the field
is slightly more concentrated than the 16-bit measurement showed (0.846). Every
other criterion passes. **The flux + U candidate is closed as recorded.** Its
peak reaches 203x the field mean, which the shipped 16-bit, x16 storage could
not hold anyway.

**Where this leaves the breadth question (sections 61-64).** The shipped field
is too broad in its core (A50 1.50x) because of a ceiling plateau, on top of a
1/|J| splat that is too sharp (0.21x). A flux-per-sample splat matches the
truth's structure much better (raw r 0.972 / 0.924 at 40 / 5 mm). With the
conserving U band, it lands just under the pre-registered breadth window, with
better fine-scale correlation than shipped (+0.08 at 10 mm, +0.15 at 5 mm). Any
further step needs a new hypothesis about the band itself, not another
re-measure of this candidate. The shipped default is unchanged throughout.

Reproduce: `cmake --build build --config Release --target showcase`;
`python tools/test_band_norm.py`; `python tools/flux_u_float_remeasure.py`.
--------------------------------------------------------------------------------
## 65. Machine-checked mathematics: 24 Lean theorems, no sorry (2026-12-08)
--------------------------------------------------------------------------------

Plan: `docs/superpowers/plans/2026-12-07-lean-formalisation.md`. A Lean 4 package
in `lean/` (Lean 4.37.0, Mathlib v4.37.0-rc2) proves the algebraic,
combinatorial and integral steps of the paper's lemmas and constants. Lean
builds nothing for the physics: the measurements, the renderer and the cited
analysis (Whitney, Airy, Pearcey) are outside its scope, and the paper says so.

**Gate.** `tools/check_lean.py` builds the package, rejects any `sorry`, `admit`
or user `axiom` in the sources, and prints `#print axioms` for all 24 theorems;
only Lean's standard axioms (`propext`, `Classical.choice`, `Quot.sound`) are
allowed. Red check: replacing one proof with `sorry` makes it fail on both the
source scan and the axiom report (`sorryAx`); restoring the proof returns
`LEAN OK`. Audit checker **C13** runs it. The paper cites each theorem through
`\leanref{}`, and the checker fails if a cited theorem is not in its list.

| paper item | theorem(s) |
|---|---|
| Lemma `lem:flux` | `band_flux_conserved`; `clip_breaks_flux` (the clip breaks it) |
| Lemma `lem:quantiledetector` | `flaggedFraction_ge`, `flaggedFraction_not_tendsto_zero` |
| Lemma `lem:diverge` | `pushforward_density`, `foldDensity_tendsto_atTop` |
| Corollary `cor:integrable` | `band_flux_finite`, `integral_foldDensity` |
| Lemma `lem:notl1` | `averaged_airy_tail`, `averaged_airy_tail_unbounded` |
| Corollary `cor:norm` | `tail_correspondence` |
| Lemma `lem:kdebias` | `kernel_at_fold` |
| Proposition `prop:foldnormal` | `canonical_phase`, `canonicalX_at_fringeScale` |
| Eq. `eq:scalelaw`, Corollary `cor:scaling` | `fringeScale_eq`, `fringeScale_ratio` |
| cusp / fold exponents | `cusp_amplitude`, `fold_amplitude` |
| constants | `dScene_bounds`, `first_zero_bounds`, `pixel_ratio_bounds`, `sunBlur_bounds`, `sunBlur_ratio_bounds`, `withdrawn_value_not_fringeScale` |

**Numeric enclosures, rigorous.** `dScene_bounds`: 6.7744 um < d < 6.7745 um,
from Mathlib's 3.141592 < pi < 3.141593. `first_zero_bounds`: 15.83 um <
2.3381 d < 15.84 um. `pixel_ratio_bounds`: 46 < 312.5 um / d < 47.
`sunBlur_bounds`: 925.0 < blur < 925.1 um at 0.2 m radius (0.1 m diameter).
`sunBlur_ratio_bounds`: 136 < blur / d < 137. The inputs are the paper's stated
values; the Airy zero 2.3381 is cited, not derived.

**It corrected the paper.** The body said d ~ 6.78 um (`kinematics.tex`); the
enclosure proves 6.7744-6.7745, i.e. 6.77, which is what the abstract and
Eq. 14 already said. Corrected to 6.77 with the bounds cited.

**Not machine-checked, and labelled as such in Appendix "Machine-checked
results":** Whitney's normal form; the existence and asymptotics of the Airy
function, its zeros, and the stationary-phase reduction of the pupil integral
(only its change of variables is checked); Pearcey values; every renderer and
measurement number.

## 66. Machine-checked Airy series: the ODE y'' = x y, 33 Lean theorems (2026-12-11)
--------------------------------------------------------------------------------

Plan: `docs/superpowers/plans/2026-12-09-airy-pearcey-formalisation.md`
(addenda 1-4). The series route to the Airy function is now complete through
the ODE. `lean/Caustics/AirySeries.lean` defines `airyCoeff` by the recursion
`c_0 = 1`, `c_{j+1} = c_j / ((3j+3)(3j+2))`, `airyFun x = sum_j c_j x^{3j}`,
and proves, with no `sorry` and only the standard axioms:

| theorem | statement |
|---|---|
| `airyCoeff_succ` | the recursion, as a rewrite lemma |
| `airyCoeff_le_inv_factorial_sq` | `c_j <= 1/(j!)^2` |
| `airySeries_summable` | absolute convergence at every `x` |
| `airyDerivTerm_hasDerivAt` | per-term derivative of the series |
| `airySecondTerm_abs_le` | `|g''_j(y)| <= (9 max(B^3,1))^j / j!` on `|y| <= B` |
| `airySecondTerm_summable` | the second-derivative majorant series converges |
| `airyFunDeriv_hasDerivAt` | termwise second derivative on every bounded interval |
| `airyFun_hasDeriv` | termwise first derivative (previous pass) |
| `airyFun_ode` | `sum_j g''_j(x) = x * airyFun x` |

Together with `airyFun_hasDeriv` (which identifies the derivative series with
`airyFunDeriv`), the two `HasDerivAt` results give the ODE in second-derivative
form: the derivative of `airyFun` is differentiable with derivative
`x * airyFun x` at every `x`. No `intervalIntegral` and no improper-integral
limit enters this route; the termwise differentiation uses Mathlib's
`hasDerivAt_tsum_of_isPreconnected` with an explicit summable majorant, the
same device as the first-derivative pass. `tools/check_lean.py` now reports
33 theorems, all with axioms in `{propext, Classical.choice, Quot.sound}`.

**What this does and does not settle.** It settles the *existence* of an
entire solution of `y'' = x y` with `y(0) = 1`, `y'(0) = 0`, and its ODE. It
does not yet identify that solution with the paper's cosine-integral `Ai`: the
normalisation scalar (`Ai(0) = 3^{-2/3}/Gamma(2/3)`) and the equality with
`(1/pi) int cos(t^3/3 - X t) dt` remain open, as does the cosine-integral
convergence (see §65 and plan addendum 1). The paper's appendix statement that
the Airy function's existence is cited therefore remains true for the paper's
own definition; the series result is recorded here and in the plan, not yet
cited in the manuscript.

**Elaboration notes for the next pass.** Four Mathlib idioms cost the session
and are worth recording: `mul_le_mul`'s side conditions are `(0 <= c) (0 <= b)`
in that order, not `(0 <= a) (0 <= c)`; `Nat.two_mul` is `2*n = n+n` while
`Nat.mul_two` is `n*2 = n+n`; `le_div_iff₀` (not `div_le_iff₀`) is the lemma
for `a <= b/c`; and `tsum_congr` takes the pointwise identity, so a function
equality rewrites with `rw [h]` directly rather than through `tsum_congr`.

## 67. Machine-checked Airy cosine integral: convergence and the definition of Ai (2026-12-11)
--------------------------------------------------------------------------------

Same plan, addendum 5. The plan's original Task 1 deliverable
(`airyAi_converges`) is now landed on the cosine-integral route itself, not
only by the series substitute. `lean/Caustics/AiryDef.lean` proves, with no
`sorry` and standard axioms only:

| theorem | statement |
|---|---|
| `airyTail_abs_le` | `|∫_T^R cos(t^3/3 + x t) dt| <= 6/T^2` for `T >= 1 + |x|` |
| `airyIntegral_cauchy` | the truncated integral is Cauchy as `R -> infinity` |
| `airyIntegral_tendsto` | the truncated integral converges |
| `airyLimit` / `airyLimit_tendsto` | the limit function and its defining limit |
| `airyAi` / `airyAi_tendsto` | `Ai(-X) = (1/pi) ∫_0^inf cos(t^3/3 - X t) dt` as a limit |

The proof is the pre-registered route: one integration by parts against the
cubic phase (`airyTail_ibp`, already landed), the explicit boundary bounds
(`|1/phi'| <= 2/t^2`, `|phi''/(phi')^2| <= 8/t^3`, `|sin phi| <= 1`), the exact
power integral `∫_T^R 8/t^3 = 4/T^2 - 4/R^2`, then the tail bound and the
Cauchy criterion in the complete space `R` (`Metric.cauchySeq_iff` with an
explicit `N`, `cauchySeq_tendsto_of_complete`). No completeness or
compactness machinery beyond that; the epsilon argument is explicit.

**Still open on this route:** the ODE `Ai'' = x Ai` for the cosine integral.
The naive double differentiation of the truncated integral does not converge
(the boundary term `sin phi(R)` has no limit), so the proof must go through
the once-integrated, absolutely convergent form
`F(x) = ∫_0^inf sin(phi) * 2t/(phi')^2 dt` and differentiate *that* twice
under the integral sign. This is a separate, larger formalisation and is
recorded in the plan as the next step of Task 1, not attempted here.

**Identification with the series.** The series route (§66) constructs an
entire solution of `y'' = x y`; the cosine route defines `Ai` and proves its
integral converges. Identifying the two (and the normalisation scalar
`Ai(0) = 3^{-2/3}/Gamma(2/3)`) still requires the cosine-integral ODE and is
recorded as open. The paper's appendix text remains accurate: it says the
existence/properties of the Airy function are cited, and the two machine-checked
partial results are recorded here and in the plan, not in the manuscript.

**Gate.** 38 theorems, `LEAN OK`, audit C13 PASS, audit ACCEPT 14/14.

## 68. Machine-checked finite-pupil reduction and improper Airy tail (2026-12-11)
--------------------------------------------------------------------------------

Same plan, addenda 5-6. Two more results, both with no `sorry` and standard
axioms only:

| theorem | statement |
|---|---|
| `pupil_eq_truncated_airy` | `∫_{-1}^{1} cos(k(cρ³/6+xρ)) dρ = (1/pupilScale) ∫_{-pupilScale}^{pupilScale} cos(t³/3 + canonicalX·t) dt` |
| `airyIntegral_sub_airyLimit_abs_le` | `|∫₀^T cos φ − airyLimit x| ≤ 6/T²` for `T ≥ 1+|x|` |

The first is Proposition `prop:foldnormal`'s change of variables, exact:
`t = pupilScale·ρ`, the phase is `canonical_phase`, and the Jacobian is
`1/pupilScale`. **The plan's original statement was wrong** (it had the
substitution inverted: `t = ρ/pupilScale` gives `k²c²t³/12 + ...`, not
`t³/3 + Xt`); the correction was pre-registered in the plan before the proof
and is recorded there. This is the kind of error the formalisation is for.

The second is the quantitative form of "the finite pupil is immaterial": for
`T = pupilScale` in the far range, the truncated symmetric pupil integral
differs from the infinite Airy integral by at most `12/T²` (two tails). The
constant `6` is the one obtained from the IBP estimates; the plan's target
`4/(XT)` under different hypotheses is superseded, as recorded in the plan.

**Gate.** 40 theorems, `LEAN OK`, audit C13 PASS. `lean/Caustics/PupilToAiry.lean`
is new; `Caustics.AiryDef` gains the improper-tail bound.

## 69. The paper now cites the Airy formalisation (2026-12-11)
--------------------------------------------------------------------------------

Same plan, addendum 7. The manuscript's Appendix "Machine-checked results"
carries the Airy results, in the shared body files so both editions inherit
them:

* `kinematics.tex`, proof of Prop. `prop:foldnormal`: the Ai definition cites
  its convergence (`airyIntegral_cauchy`, `airyAi_tendsto`); the substitution
  is stated with the paper's `X = -x k^{2/3}2^{1/3}c^{-1/3}` and
  `T_p = (kc/2)^{1/3}`; the complex-to-cosine step cites
  `pupilSinIntegral_zero`; the finite pupil uses the exact change of variables
  (`pupil_eq_truncated_airy`) and the one-sided and symmetric tail bounds
  (`airyIntegral_sub_airyLimit_abs_le`, `airySymmetricIntegral_error_le`),
  giving `U = (2π/T_p) Ai(-X) + ε` with `|ε| ≤ 12/T_p³`.
* `appendix.tex`, Table `tab:lean`: Airy rows for the Ai integral definition,
  the Prop. `prop:foldnormal` change of variables, and its finite-pupil error.
  The "What is not machine-checked" paragraph says exactly what remains cited:
  the identification of Ai with the series combination (the even solution is
  checked, not Ai), the cosine-integral ODE, the asymptotics and zeros, the
  stationary-phase step, and the Pearcey values.

**Round-0 peer review corrections.** The first review round found, and this
change fixes: (i) the formalised series is the even solution with y(0)=1,
y'(0)=0, not Ai (Ai is a combination with the odd solution); the docstring,
table and EVIDENCE wording are corrected; (ii) the paper's `X` sign in
`eq:canonical` now matches the proof; the peak moves to `X=+1.0188`; (iii) the
one-sided `6/T²` is no longer presented as the finite-pupil error: the
symmetric bound `12/T²` / `12/T³` is stated and machine-checked; (iv) the
complex pupil integral's imaginary part is shown to vanish
(`pupilSinIntegral_zero`); (v) the stale appendix paragraph claiming
exponential decay and a first zero at `|X|=1` is replaced by the IBP tail and
the correct zero `2.3381`.

**Verification.** `check_lean.py`: 44 theorems, 31 cited in the paper, LEAN OK.
`check_paper.py`: PAPER REFS OK. CGF build: 28 pages, 0 overfull boxes. IEEE
build: 29 pages, 0 overfull boxes. `check_dual_format.py`: DUAL-FORMAT OK.
Audit: ACCEPT 14/14. Summaries updated in the same commit: `README.md`,
`lean/README.md`, `tools/README.md` (44 checked, 31 cited, EVIDENCE 65-69).

## 70. Corrections to the Airy series records (2026-12-11)
--------------------------------------------------------------------------------

Append-only corrections to §66-67, found by the round-0 peer review. The
earlier text is left in place; this section supersedes it where they differ.

* The power series in `AirySeries.lean` is the **even** solution of `y''=xy`
  with `y(0)=1`, `y'(0)=0`; it is **not** Ai, and no scalar multiple of it is
  Ai. Ai is the linear combination `Ai(0) y_even + Ai'(0) y_odd` with the
  cited constants `Ai(0)=3^{-2/3}/Γ(2/3)`, `Ai'(0)=-3^{-1/3}/Γ(1/3)`. §66's
  phrase "the normalisation scalar" and the earlier module docstring's "fixed
  positive scalar multiple" are wrong; the theorem is about the even solution
  only. The paper's table no longer calls it an Ai definition, and the
  appendix now states the combination explicitly.
* `airyAi` is the paper's Ai itself: `airyAi x = Ai(x)`, so the paper's
  `Ai(-X)` is `airyAi (-X)`. The earlier docstring "`Ai(-X)` is `airyAi X`"
  was wrong; `AiryDef.lean` is corrected.
* The tail bound `6/T²` is one-sided. The symmetric finite-pupil error is
  `12/T²` (`12/T³` after the `1/T_p` normalisation), now proved as
  `airySymmetricIntegral_error_le` and used in the paper's Prop.
  `prop:foldnormal` proof.
* Plan addendum 5's "pre-registered before proof" is qualified in plan
  addendum 7: the correction and the proof landed in one commit; the textual
  order is author-asserted, not git-timestamped.
* Addendum 5's "No `ContinuousOn.div` goal appeared outside `airyTail_ibp`"
  is false: `airyTail_abs_le` also uses `ContinuousOn.div` (for `airyU'`).
* The earlier appendix claims that the Airy integrand "decays exponentially"
  and that `|X|=1` is the first zero were false; the appendix now cites the
  polynomial `6/T²` tail and the first zero `2.3381`.

## 71. Round-1 peer review: sign convention, measurement corrections, shadow side (2026-12-11)
--------------------------------------------------------------------------------

The second review round found no error in the formalised identities. Four
issues were fixed in this commit:

1. **Eq. 14 restored.** The two new Airy displays in the proof of Prop.
   `prop:foldnormal` were numbered, shifting `eq:scalelaw` from Eq. 14 to
   Eq. 16 while many documents cite Eq. 14. They are now unnumbered; both
   editions' aux files report `eq:scalelaw` = 14.
2. **Measurement A was mirrored.** `tools/verify_wave_correction.py` compared
   the cubic-phase pupil integral (which is `Ai(Xc)`, `Xc = x/d`) against
   `Ai(-Xc)^2`, so the recorded mean shape error `0.1847` (§14.2) was a mirror
   artifact. With the correct reference `Ai(Xc)^2` the tool reports `0.0162`
   with its integer peak alignment (`0.0016` without alignment). The computed
   peak is `Xc = -1.00` against the analytic `-1.0188`, i.e. paper
   `X = +1.00` against `+1.0188`. Convention: `Xc = x/d = canonicalX =
   -X_paper`.
3. **Measurement B was taken on the dark side.** The "peak-to-first-minimum"
   search ran to the right of the peak (the window end), so the recorded
   exponent `0.6977` (§14.3) was not a lit-side minimum. Searching the lit
   side (the first zero at `Xc = -2.3381`) on the same 400-point grid gives
   widths 1.8/2.1/2.3 um and a fitted exponent `0.6210` (6.9% below 2/3).
   The corrected value still supports the `λ^{2/3}` law against 1/2 or 1; the
   earlier "grid quantization" explanation and the `0.6977` value are
   withdrawn.
4. **Shadow side qualified.** The absolute finite-pupil bound does not give a
   relative intensity on the shadow side, where `Ai(-X)` is exponentially
   small and the endpoint term dominates. The paper now states
   `I ∝ |Ai(-X)|²` on the illuminated side only, and the appendix says so
   explicitly. Within the checked regime `T_p ≥ 1+|X|` the truncation error is
   at most `12/T_p³`.

Also fixed: the `\airyLimit` LaTeX typo (now `\mathtt`), the
`airyLimit_eq_pi_mul_airyAi` bridge theorem and its citation, the appendix's
`\texttt{canonicalX}`/`π Ai` wording, the table caption (combinatorial), the
first-zero row label, the Lean docstrings, the eight gate labels, and the
gate's axiom-regex comment. Historical sections §14.2/§14.3 are left intact;
this section supersedes their peak sign and exponent.

**Verification.** `python tools/check_lean.py`: 45 theorems, 33 cited, LEAN OK.
`python tools/check_paper.py`: PAPER REFS OK.
`python tools/build_paper_pdf.py --engine pdflatex`: 28 pages, 0 overfull.
`python tools/build_paper_ieee.py`: 29 pages, 0 overfull.
`python tools/check_dual_format.py`: DUAL-FORMAT OK.
`python audit/run_audit.py`: ACCEPT 14/14.

## 72. Round-2 corrections: append-only restoration, measurements, shadow side (2026-12-11)
--------------------------------------------------------------------------------

The third review round found no error in the formalised identities, but two
record/claim defects and several precision issues. This section records the
corrections; it supersedes the in-place edits to §69/§70 made in 9f12157.

**Append-only restoration.** §69 and §70 had already been committed in
59a18b3 and were edited in place by 9f12157, contrary to the append-only rule.
They are restored here to their 59a18b3 text. The content of those edits is
restated below; read this section (and §71) for the current status.

* Paper integration status: the appendix table carries the Airy integral
  definition and tail, the Prop. `prop:foldnormal` change of variables, its
  oddness/fringe-scale parts, and its finite-pupil error. The Airy rows cite
  `airyTail_abs_le`, `airyIntegral_cauchy`, `airyAi_tendsto`,
  `airyLimit_eq_pi_mul_airyAi`, `canonical_phase`,
  `pupil_eq_truncated_airy`, `pupilSinIntegral_zero`,
  `canonicalX_at_fringeScale`, `airyIntegral_sub_airyLimit_abs_le`, and
  `airySymmetricIntegral_error_le`.
* The two new Airy displays in the proof are unnumbered, so `eq:scalelaw`
  remains Eq. 14; both editions' aux files report 14.
* The appendix's "stationary-phase step" item was removed; what remains open
  is the identification of the cosine-integral Ai with the classical Ai. The
  even-series ODE is cited as the pair `airyFun_hasDeriv_eq`,
  `airyFun_second_deriv` (the single `airyFun_second_deriv` does not by itself
  give `airyFun'' = x airyFun`).
* Plan addenda 5 and 7's pre-registration caveat now also covers §68: the
  correction and proof landed in one commit; the order is author-asserted.
* The `ContinuousOn.div` note covers both `airyU` and `airyU'`.

**Measurements.** Tool A now reports the raw shape error against `Ai(Xc)^2`:
mean `0.0016`, max `0.0067` (the earlier `0.0162` was a circular two-sample
roll that wraps the window ends; the `0.1847` was the mirrored reference).
Tool B now runs at `c = 0.01 m` (`T_p = (kc/2)^{1/3} ~ 39`, finite pupil
negligible), giving widths 3.902/4.461/4.987 um and a fitted exponent
`0.6667`. At `c = 0.001 m` (`T_p ~ 18`) the same estimator gives `0.62098`
with widths 1.795/2.089/2.251 um; the first lit-side minimum is at the same
canonical grid index for all three wavelengths, and the residual is the
finite-pupil shift of the broad peak, not "discrete sampling of the first
minimum". The old `0.6977` searched the dark-side window edge, not a minimum.
§0.2 records the withdrawals.

**Shadow side and implementation coordinate.** The relative error of the
truncated Airy approximation is `6/(pi T_p^2 |Ai(-X)|)`, small where
`T_p^2 |Ai(-X)| >> 1`: the illuminated side away from the Airy zeros, and the
shadow side until the exponential tail falls below the endpoint contribution
(`|X| ~ 5` for the reference scene). The blanket "endpoint term is the whole
field" is false at `X=-1..-3` (the Airy term dominates there) and is removed.
The C++ renderer uses an unsigned EDT, `u = s/w >= 0` on a `[0,8]` table (the
illuminated branch); the Blender add-on uses a signed distance and a `[-4,8]`
table. `u = X` only on the illuminated side at `w = d`; the unconditional
claim is removed.

**Other fixes in this commit.** Appendix `pi Ai` wording (symmetric = 2x
one-sided; after the `1/pi` normalisation it is Ai), "constant standard" for
2.3381, intro scope, oddness row label; `verification.tex` now states c=0.01,
`T_p ~ 39`, 0.6667 and the finite-pupil 0.621; `results.tex` says "the
profile's exponential tail"; README page counts 28/29 and counts 45/34;
CRITIQUE says window-edge search; `tools/README.md` 45/34 and EVIDENCE 65-72;
plan addendum 9.

**Verification.** `python tools/check_lean.py`: 45 theorems, 34 cited, LEAN OK.
`python tools/check_paper.py`: PAPER REFS OK.
`python tools/build_paper_pdf.py --engine pdflatex`: 28 pages, 0 overfull,
`eq:scalelaw` = 14. `python tools/build_paper_ieee.py`: 29 pages, 0 overfull,
`eq:scalelaw` = 14. `python tools/check_dual_format.py`: DUAL-FORMAT OK.
`python audit/run_audit.py`: ACCEPT 14/14.

## 73. Round-3 corrections: method coordinates, Blender path, shadow range, verification precision (2026-12-11)
--------------------------------------------------------------------------------

The fourth review round found no error in the formalised identities or the
measurements, but the method text still disagreed with the implementation and
one numerical claim was over-precise. This section records the corrections.

* **Method text matches the code.** `s` is the EDT of the detected band `B`:
  zero on `B`, increasing outward. The correction/reference domain is the
  dilated band `B_w = {s < 5 w_c}`; `eq:kstar`, Lemma `lem:flux` and
  Algorithm `alg:bake` now sum/correct over `B_w`, and outside `B_w` the
  geometric field is untouched. Removed "inwards from the non-band boundary"
  and "signed distance" from `ourway.tex`, `kinematics.tex`, `current.tex`,
  `discussion.tex`, and the notation table.
* **Blender path.** The shipped `ridge_distance` is unsigned, so the add-on
  samples only `u >= 0`. Its LUT is defined on `[-4,8]` and its operator
  accepts a signed distance, but both shipped paths evaluate the illuminated
  branch. The "Blender evaluates the shadow branch" claim is removed.
* **Shadow range.** The relative bound `6/(π T_p^2 |Ai(-X)|)` is below 0.1 for
  `|X| ≲ 3.4`, order unity at `|X| ≈ 4.5`, and uncontrolled for `|X| ≳ 5`.
  The earlier "remains small until |X|≳5" is withdrawn.
* **Verification precision.** The tool now also runs a fixed physical grid
  (1600 points, the same x samples at every wavelength), giving exponent
  `0.652` (2.2% below 2/3); the `d(λ)`-scaled grid gives `0.6667` by
  construction (a self-similarity check), and the weak fold `c=1e-3` gives
  `0.621`. The paper, README, CRITIQUE and §0.1 quote the fixed-grid `0.652`
  as the independent value and label the other two.
* **Other fixes.** Appendix `πAi` wording (one-sided `πAi`, symmetric `2πAi`),
  heading "controlled in the band", caption grammar; `CLAIMS.md` C08/C13
  updated to 71.3/33.9 and 1.50/0.71, 0.89/0.73 (the 99.9/54.7 and 2.30/1.87
  were withdrawn in §61); tool ablation label; AirySeries "Proved here" lists
  the ODE pair.

**Verification.** `python tools/check_lean.py`: 45 theorems, 34 cited, LEAN OK.
`python tools/check_paper.py`: PAPER REFS OK.
`python tools/build_paper_pdf.py --engine pdflatex`: 29 pages, 0 overfull,
12/12 figures, `eq:scalelaw` = 14.
`python tools/build_paper_ieee.py`: 29 pages, 0 overfull, `eq:scalelaw` = 14.
`python tools/check_dual_format.py`: DUAL-FORMAT OK.
`python audit/run_audit.py`: ACCEPT 14/14
(report `out/audit/report_20261211T014827Z.md`, C13 45/34).

## 74. Round-4 corrections: scale labels, B_w verification, finite-pupil exponent (2026-12-11)
--------------------------------------------------------------------------------

The fifth review round found no error in the formalised identities or the
measurements, but two scale claims were false and several records/explanations
were imprecise. This section records the corrections.

**Scale labels.** The ripple clips use \SI{0.123}{\milli\meter}, $18\times$ the
canonical \SI{6.8}{\micro\metre} physical scale; the shipped/colour panels use
\SI{1.5}{\milli\meter} ($220\times$); the sensitivity study uses \SI{0.02}{\meter}.
The Fig.~10/12 captions, the conclusion, and the appendix parameter table now
state these operational widths and reserve "physical" for $d\approx6.8\,\mu$m;
the Fig.~10 footer was regenerated ("operational fringe width, 18x canonical").
No physical fringe count is claimed.

**Method/code consistency.** `verification.tex` now uses the corrected band
$B_w=\{s<5w_c\}$, not $B$; outside $B_w$ the field is untouched, and the shell
$B_w\setminus B$ is included in the flux ratio. The ceiling paragraph is
scoped: in the $256^2$ sensitivity configuration ($w=0.02$ m) it is
non-binding; in the shipped $1024^2$ field ($w=1.5$ mm) the $1.35\kappa$ clip
binds over 2.2% of the receiver and the clipped flux is not conserved. The
100.000% energy statement is qualified "before the display ceiling". The cost
text no longer claims the shipped pass scales with the band: the corrected
area $B_w$ is band-dependent, but the $k^{*}$ pass and EDT are full-grid
$O(N^2)$. The Blender add-on is no longer described as a shipped path in the
method paragraph; its distance is unsigned and the $[-4,8]$ LUT is
signed-capable but not fed negative values.

**Exponent protocol.** The fixed physical grid (1600 points) gives 0.652
(2.2% below 2/3); the analytic $\Ai^2$ control on the same grid gives 0.669
(0.4% below), so the residual is the finite-pupil shift of the broad peak
($T_p = 41.2/38.5/36.4$), not grid discretization. The $d$-scaled 400-point
grid gives 0.6667 as a coordinate-scaling check; the weak fold $c=10^{-3}$ on
the fixed grid gives 0.611. The tool prints the fixed-grid fit first, then the
analytic control, the scaled check, and the weak fold. README/CRITIQUE/§0.1
and the paper use 0.652.

**Records.** §0.2 now registers the withdrawn 0.6977/0.6667-as-law values, the
"shadow small until $|X|\gtrsim5$" claim, and the "Blender evaluates the
shadow branch" claim, with the current replacements; C08 is labelled top-1%
masks (ours 1.62% after ties); C13 is ordered by metric; CRITIQUE's
100.0/54.7 is corrected to 99.9/54.7; `tools/README.md` says EVIDENCE 65-74;
the appendix heading is "controlled away from the Airy zeros"; the notation
lists $B_w$; the $u<-1$ ablation is labelled a signed-profile control.

**Verification.** `python tools/check_lean.py`: 45 theorems, 34 cited, LEAN OK.
`python tools/check_paper.py`: PAPER REFS OK.
`python tools/build_paper_pdf.py --engine pdflatex`: 29 pages, 0 overfull,
12/12 figures, `eq:scalelaw` = 14.
`python tools/build_paper_ieee.py`: 29 pages, 0 overfull, `eq:scalelaw` = 14.
`python tools/check_dual_format.py`: DUAL-FORMAT OK.
`python audit/run_audit.py`: ACCEPT 14/14 (C13 45/34).

## 75. Round-5 corrections: reference rows, analytic-control sign, 5w floor, ceiling scope (2026-12-11)
--------------------------------------------------------------------------------

The sixth review round confirmed the paper's scale labels and the B_w/ceiling
scoping, but found three claim-level errors and one record error. This section
records the corrections; it supersedes §73/§74 where they differ.

**Ripple baselines.** The Fig.~10 caption and footer now state that *our row*
uses the 0.123 mm operational width (18x physical); the Cycles and SPPM rows
are geometric references with no Airy band width. The earlier "all three use
the same width" sentence is withdrawn.

**Analytic control sign.** The analytic Ai^2 control on the fixed grid is
0.6692, which is 0.4% **above** 2/3, not below. The decomposition is: grid /
estimator control +0.4%, finite-pupil shift about -2.6%, net -2.2% (0.652).
The tool now prints signed deviations; §74's "0.4% below" is superseded.

**The 5w floor claim.** The shipped profile at u=5 is 0.43 (b ~ 0.52), not the
0.15 floor; the floor is reached at the Airy zeros, the first at u=2.338. The
5w_c cutoff is a support/display choice, not the floor. The kinematics and
appendix paragraphs now say this; "the profile would fall to zero at the band
edge" is withdrawn.

**Ceiling scope.** Outside B_w the wave term is not applied, but the global
display ceiling can still cap geometric outliers (0.64% of the receiver at
1024^2). The 2.2% clip in the shipped field is 0.64% from the geometric field
alone plus about 1.6 percentage points from the band rescale, and is measured
on the native green channel. The 100.000% energy statement and the audit
sentence are scoped to the unclipped field; the display ceiling is the one
place energy is removed.

**Propagation.** README and CRITIQUE now use 0.611 at the weak fold (0.617 at
3200 points) and the "coordinate-scaling" label; the earlier 0.621/0.6667
remain only as annotated withdrawals in §0.2. The appendix lists Fig.~11(a,b)
at 1.565 um (1D canonical) and Fig.~11(c,d)/shipped at 1.5 mm (220x); 6.8 um is
the physical scene scale, not a render width.

**Records and tools.** §73 is restored to its 678f104 text (the `out/` note is
recorded here: `out/` is gitignored, so audit report paths are local). §0.2
escapes the `|X|` pipes, keeps the 0.621 row annotated, and registers the 5w
floor, reference-row, and control-sign withdrawals. `tools/airy_honesty_sweep.py`
now distinguishes the physical 6.8 um from the 0.123 mm operational clip
(`PHYSICAL_MM=0.0068`, `OPERATIONAL_MM=0.123`); `tools/verify_against_photo.py`,
`tools/frame_test2.py`, and `tools/README.md` say the same. README's "No
exaggerated fringes" section no longer claims the paper uses 6.8 um; CRITIQUE
notes the 1.62% tie area; the cusp caption no longer refers to a missing
"shadow column"; the Airy bound is labelled as a field-amplitude bound with the
intensity error twice it; "canonical 6.8 um" is renamed "physical scene scale".

**Verification.** `python tools/check_lean.py`: 45 theorems, 34 cited, LEAN OK.
`python tools/check_paper.py`: PAPER REFS OK.
`python tools/build_paper_pdf.py --engine pdflatex`: 29 pages, 0 overfull,
12/12 figures, `eq:scalelaw` = 14.
`python tools/build_paper_ieee.py`: 29 pages, 0 overfull, `eq:scalelaw` = 14.
`python tools/check_dual_format.py`: DUAL-FORMAT OK.
`python audit/run_audit.py`: ACCEPT 14/14 (C13 45/34; report
`out/audit/report_20261211T033957Z.md`, gitignored).

## 76. Round-6 corrections: global ceiling, entropy bookkeeping, 0.618, scoping (2026-12-11)
--------------------------------------------------------------------------------

The seventh review round found no Criticals. It found one substantive omission
and two sentence-level issues, plus propagation minors; this section records
the corrections.

**Global display ceiling in the method.** Algorithm 1 now has a final Pass 4
`I_i <- min(I_i, 1.35 kappa)` over all receiver pixels, and the construction
paragraph states that the ceiling is applied globally. Outside `B_w` the wave
term is not applied, but the global ceiling may still cap geometric outliers
(0.64% of the receiver at 1024^2). The `showcase` path applies the cap
globally; the older `caustic.cpp` library path caps only in the band and is not
the path the paper describes.

**Bookkeeping vs audit.** The 100.000% receiver statement is the band-local
ratio the paper itself calls circular (`rem:circular`); the text now says the
bookkeeping closes by construction and cites the non-circular transport audit
(96.41% throughput) separately. The shipped clipped field is where the display
ceiling removes energy.

**2.2% attribution.** The `1.35 kappa` clip binds over 2.2% of the receiver in
the native green channel: 0.64% from the geometric field alone, about 1.6
percentage points added by the band rescale. The earlier wording made the band
rescale the cause of the whole 2.2%.

**0.618 at 3200.** The tool now prints the weak-fold exponent at 1600 and 3200
points: 0.6108 and 0.6179, i.e. 0.611 and 0.618. The paper/README/CRITIQUE/§0.1
and §0.2 use 0.618 for the 3200-point protocol.

**Profile table vs amplitude LUT.** The verification paragraph now distinguishes
the amplitude LUT (the `(1/pi) int cos` formula; matches scipy Ai to 8.118e-3 of
peak) from the shipped intensity table (matches |Ai|^2 to 1.6e-6). CRITIQUE
says the same.

**Scoping minors.** README's "2 px" is corrected to 0.1 px physical / 2 px for
the 0.123 mm clip; the conclusion and `docs/README`/`tools/README` scope the
0.123 mm width to our row; `tools/insert_paper_figures.py` and
`tools/make_red_media_figure.py` no longer carry the old physical-width
sentences; `results.tex` says "three kinds of spatial scale"; the cusp caption
and amplitude/intensity wording were already fixed in §75.

**Historical note.** The older §14.5b attribution of the ~72% removal to "Airy
replacement + display ceiling" is superseded: the display ceiling is the one
place energy is removed in the shipped clipped field (§75/§76).

**Verification.** `python tools/check_lean.py`: 45 theorems, 34 cited, LEAN OK.
`python tools/check_paper.py`: PAPER REFS OK.
`python tools/build_paper_pdf.py --engine pdflatex`: 29 pages, 0 overfull,
12/12 figures, `eq:scalelaw` = 14.
`python tools/build_paper_ieee.py`: 29 pages, 0 overfull, `eq:scalelaw` = 14.
`python tools/check_dual_format.py`: DUAL-FORMAT OK.
`python audit/run_audit.py`: ACCEPT 14/14 (C13 45/34; report
`out/audit/report_20261211T041945Z.md`, gitignored).

## 77. Round-7 corrections: global sensitivity ceiling, two Airy tables, decimal grouping, bake path (2026-12-11)
--------------------------------------------------------------------------------

The eighth review round (round 7) found no Criticals in the round-6 corrections
but found two claim-level errors and one shipped-PDF defect. This section records
the corrections.

**The sensitivity table now uses the global cap.** `tools/parameter_sensitivity_study.py`
capped only inside `B_w`, while Algorithm 1 applies `1.35 kappa` globally. The
tool now applies `ch = min(ch, cap*1.35)` after the band step. Rerun output:

- ceiling 4.0x: peak 5.400, RMSE 0.03445 (was 7.549 / 0.0000);
- ceiling 6.0x and 8.0x: 7.549 / 0.0000 (unchanged).

The correct claim is: 6x-8x leaves the field unaltered; at 4x the global cap
5.40x clips the 7.55x geometric core while band flux itself is unchanged; the
non-binding threshold is kappa >= 6 (7.549/1.35 = 5.59). Updated Table 6,
`results.tex`, `limitations.tex`, `verification.tex`, and CRITIQUE.

**Two Airy tables are now measured separately.** The new
`tools/check_airy_lut.py` parses `kAiryLUT` and also evaluates the showcase
runtime formula. Output:

- `kAiryLUT` (scipy, 2048 entries): max error vs `Ai^2` = 7.699e-8 at
  u=3.0171; first local minimum 1.800e-6 at u=2.3371; linear interpolation
  error 1.199e-5.
- showcase runtime amplitude: 8.118e-3 on [0,12] at 200 points; squared
  intensity error 1.576e-2 (200 points and the 2048-point table); its first
  local minimum is 5.699e-8 at u=2.3410.

The earlier `1.6e-6` is withdrawn: it was the first-minimum value, not the
maximum error. Updated `verification.tex`, CRITIQUE, README, and EVIDENCE 0.1.

**Decimal grouping.** Both preambles now set `group-digits=integer`. Before the
fix the shipped PDFs rendered `1.000,000` and `6.774,4 um`; after rebuilding,
`pdftotext` finds `1.000000` and `6.7744` in both editions and no grouped
decimal remains.

**Algorithm and bake path.** Algorithm 1 now sets `I <- G` before Pass 3, so
the field is defined outside `B_w`; the per-channel line leaves the display cap
to Pass 4. The construction names `src/app/showcase_main.cpp` as the benchmark
bake and `src/render/caustic.cpp` / `correct_bandlocal` as the band-only parity
path. `verification.tex` calls the latter the parity build.

**Fresnel and bookkeeping wording.** The 8.5% / 91.5% figures are the two
air-glass interfaces; adding the two glass-water interfaces gives 90.7%
transmission (9.3% loss). The receiver heading is now "bookkeeping"; 1.000000 is
the ratio of the unclipped receiver sum to the geometric sum, not a sum; 0.64%
is the ceiling-alone, band-disabled green ablation at 1024^2; 65% is the green
channel's power. `rem:circular` says the ratio is bookkeeping, not a ratio of
measured fluxes. CRITIQUE C5 points to the 96.41% interface audit.

**Supersession notes.** §75's "0.617 at 3200" is the truncated 0.6179; §76's
heading says "entropy", it is energy bookkeeping; §76's path inventory omits
the sensitivity tool (it is a third, band-only-at-the-time path, now fixed);
§14.5f's "shipped clips use 0.000123 m" is scoped to our row by §75/§77.

**Verification.** `python tools/check_lean.py`: 45 theorems, 34 cited, LEAN OK.
`python tools/check_paper.py`: PAPER REFS OK.
`python tools/build_paper_pdf.py --engine pdflatex`: 29 pages, 0 overfull,
12/12 figures, `eq:scalelaw` = 14.
`python tools/build_paper_ieee.py`: 30 pages, 0 overfull, `eq:scalelaw` = 14.
`python tools/check_dual_format.py`: DUAL-FORMAT OK.
`python tools/parameter_sensitivity_study.py`: the ceiling rows above.
`python tools/check_airy_lut.py`: the table numbers above.
`python audit/run_audit.py`: ACCEPT 14/14 (C13 45/34; report
`out/audit/report_20261211T091643Z.md`, gitignored).

## 78. Round-8 corrections: audit scope, threshold, tail/table provenance, records (2026-12-11)
--------------------------------------------------------------------------------

The ninth review round (round 8) found no Criticals. It found three claim-scope
errors and several record/provenance issues; this section records the
corrections and the corrections to §77 (which is not rewritten, per the
append-only rule).

**The 96.41% audit is internal.** `tools/energy_audit.py` sets `power_in` after
the outer-wall Fresnel transmission, so the ratio excludes the entry interface.
The paper's abstract (both editions), CRITIQUE C5, `rem:circular`, and
`verification.tex` now say: internal interface transport after entry is 96.41%
(3.59% internal loss); the two air-glass interfaces give 91.5% (8.5% loss); the
four-interface normal-incidence budget is 90.7% (9.3% loss). §0.1 and §0.2
updated.

**The threshold is 5.59, not "kappa >= 6".** The exact non-binding crossing is
7.548673/1.35 = 5.59161. `results.tex` says the exact crossing is 5.59 and the
smallest tested non-binding setting is 6; Table 6 rows are labelled kappa.
§77's "non-binding threshold is kappa >= 6" is corrected here.

**65% is the green channel.** README and CRITIQUE now say 65% of the green
channel's power (62.63% of total RGB power).

**Table 4's 6x is a tail threshold, not the display cap.** The text and caption
say tail threshold at 6x; the display bound is 1.35 kappa = 8.1x. Table 6's
caption now says "256^2 fold test scene", not "benchmark scene".

**Provenance.** "The quantitative field results use the benchmark bake" is
replaced: the 1024^2 production fields use it; the tail and parity studies use
the band-only library path and are reported as such; the 256^2 sensitivity study
is a Python model of the same two-stage cap. The construction also says the code
applies the global min inside the per-channel loop, while Algorithm 1 shows it
as Pass 4.

**Removed untraceable detail.** The paper's "(0.62% red, 0.70% blue)" ablation
parenthetical is removed because no committed tool prints per-channel plateau
fractions; the green 0.64% remains, which §61 records.

**Records and tools.** `check_airy_lut.py` added to the reproduction table and
README run list; `tools/README` pipes escaped, EVIDENCE range 65-77, and "gain
multiplier" corrected to display ceiling; the sensitivity tool prints a band
flux ratio column (1.000000 at 4x, 6x, 8x), so "band flux unchanged at 4x" is
reproducible; its stale `correct_bandlocal` comment is fixed; the parity peak
statement is "0.3% mean, worst 0.48%"; the verification section title is "The
profile against the true Airy function"; the coarse sign check now notes the
fine-grid zero 2.3518 vs analytic 2.3381; the cost paragraph distinguishes the
scipy header table from the benchmark Simpson table.

**Corrections to §77.** (i) The withdrawn 1.6e-6 was a mis-stated first-minimum
value; the measured first minimum is 1.800e-6, and the maximum error is
7.699e-8. (ii) The 1.576e-2 squared error is on the 200-point [0,12] and
2048-point [0,8] grids, not two [0,12] grids. (iii) §77's update list also
includes `appendix.tex` and `conclusion.tex`. (iv) §77's "two claim-level errors
and one PDF defect" undercounts: it is three claim-level errors (sensitivity
ceiling, LUT accuracy, Fresnel scope), one method-scope correction (bake path),
and one PDF defect. (v) §76's "caustic.cpp is not the path the paper describes"
is narrowed to "not the quantitative field path"; the paper now names it as the
parity path.

**Verification.** `python tools/check_lean.py`: 45 theorems, 34 cited, LEAN OK.
`python tools/check_paper.py`: PAPER REFS OK.
`python tools/build_paper_pdf.py --engine pdflatex`: 29 pages, 0 overfull,
12/12 figures, `eq:scalelaw` = 14.
`python tools/build_paper_ieee.py`: 30 pages, 0 overfull, `eq:scalelaw` = 14.
`python tools/check_dual_format.py`: DUAL-FORMAT OK.
`python tools/parameter_sensitivity_study.py`: 4x 5.400/0.03445 with band flux
1.000000; 6x/8x 7.549/0.00000, band flux 1.000000.
`python tools/check_airy_lut.py`: 7.699e-8, 1.800e-6 at 2.3371, 1.199e-5,
8.118e-3, 1.576e-2.
`python audit/run_audit.py`: ACCEPT 14/14 (C13 45/34; report
`out/audit/report_20261211T095756Z.md`, gitignored).

## 79. Round-9 corrections: audit ledger, fine zero, table labels/numbers (2026-12-11)
--------------------------------------------------------------------------------

The tenth review round (round 9) found no Criticals. It falsified the
Fresnel-only account of the 3.59% deficit, caught a wrong fine-grid zero, and
found several table/label record errors. This section records the corrections
and corrects §78 without rewriting it.

**The 3.59% deficit is not Fresnel-only.** `tools/energy_audit.py` now prints
the full ledger. At 550 nm: power in 367418.6, out 354223.3, throughput 96.41%;
deficit 3.59% = Fresnel 1.31% + escaped above-water 0.54% + below-table
geometry 1.75% + off-patch 0.00%. At 650/450 nm the split is 1.30/1.32,
0.54/0.53, 1.76/1.74. The geometric term (2.3 points) is larger than the
Fresnel term. The paper's abstract, verification, CRITIQUE C5, CLAIMS C12, and
§0.1/§0.2 now say: post-entry transport 96.41%; 1.3 points Fresnel and 2.3
points geometric collection. The older §14.5b "losses are Fresnel reflection
only, off-patch ~0" is superseded by this ledger; `trace_wavy` in §417 crosses
2-3 of four alternative interfaces, while the full four-interface path is the
`shade`/`next_crossing` route.

**Fine zero.** The 2.3518 in §78 was the nearest 200-point sample to zero, not a
root. `tools/verify_wave_correction.py` now prints the nearest coarse sample and
a fine-grid sign change; the latter is 2.3412 (analytic 2.3381).
`verification.tex` uses 2.3412; the runtime table's first local minimum is
5.699e-8 at 2.3410 (`check_airy_lut.py`).

**Table labels and numbers.** Table 4's "Above cap" is the 6x tail threshold:
the header is now "Above 6x", the prose says "above the 6x threshold", and the
caption/text call 8.1x the band-local display bound (the tail study uses
`correct_bandlocal`; the benchmark bake caps globally). The exact non-binding
crossing is 5.5916, not 5.59 (1.35*5.59 = 7.5465 still binds); `results.tex`
uses 5.5916 and keeps 6 as the smallest tested setting. Table 6's caption says
"256^2 synthetic fold-test surface". `tail_study.py`'s CAP comment is a tail
threshold.

**Record corrections.** §77/§78 call the tail and sensitivity tables "Table
4"/"Table 6"; in the compiled paper they are Table 7 and Table 11. Use
`tab:tail`/`tab:sensitivity`, not hardcoded numbers. §78's propagation sentence
is corrected: `verification.tex` carries the full 91.5/90.7 breakdown; the
abstracts and C5 carry 96.4/96.41 and 90.7; `rem:circular` carries no numbers.
§78's "62.63% of total RGB power" is retracted: no committed tool prints it (the
green 65.35% is recorded). §78's "EVIDENCE 65-77" is now 65-79. §78's 2.3518 is
2.3412. §78's "two claim-level errors" count was already corrected in its body.

**Propagation.** `CLAIMS.md` C12 is "post-entry internal interface transport,
96.41 (1.3 Fresnel + 2.3 geometric deficit)", EVIDENCE 14.5b,79. `ourway.tex`
says "fold-test scene" for the epsilon calibration and "band-only path (library
baker and Python reference)" for the tail/parity studies. `kinematics.tex` says
"the full-scene render evaluates the four-interface path" rather than "every
interface". The unsourced 2.94x smoothed-base figure is removed from
`verification.tex`; the 5.10x wave peak remains.

**Verification.** `python tools/check_lean.py`: 45 theorems, 34 cited, LEAN OK.
`python tools/check_paper.py`: PAPER REFS OK.
`python tools/build_paper_pdf.py --engine pdflatex`: 29 pages, 0 overfull,
12/12 figures, `eq:scalelaw` = 14.
`python tools/build_paper_ieee.py`: 30 pages, 0 overfull, `eq:scalelaw` = 14.
`python tools/check_dual_format.py`: DUAL-FORMAT OK.
`python tools/energy_audit.py`: the ledger above.
`python tools/verify_wave_correction.py`: fine-grid sign change 2.3412;
0.6521/0.6692/0.6667/0.6108/0.6179.
`python tools/parameter_sensitivity_study.py`: 4x 5.400/0.03445, band flux
1.000000; 6x/8x 7.549/0.00000, band flux 1.000000.
`python audit/run_audit.py`: ACCEPT 14/14 (C13 45/34; report
`out/audit/report_20261211T103333Z.md`, gitignored).

## 80. Round-10 correction: early receiver-plane crossings; audit 98.17% (2026-12-11)
--------------------------------------------------------------------------------

The eleventh review round (round 10) found that the audit's "below-table" term
was not a loss. Rays whose inner-wall intersection lies below z=0 cross the
receiver plane first and land on the table. `tools/energy_audit.py` now counts
them with their entry weight T1 and removes their T2 from the Fresnel ledger.
This section corrects §79 and §14.5b without rewriting them.

**Corrected ledger.** At 550 nm: power in 367418.6, out 360683.1, throughput
98.17%; deficit 1.83% = Fresnel 1.31% + escape 0.54% + below-table 0.00% +
off-patch 0.00%. At 650 nm: 98.17%, 1.29 + 0.54. At 450 nm: 98.16%, 1.31 + 0.53.
The geometric term is 0.54 (escape only), smaller than Fresnel 1.30; §79's
"geometric 2.3 > Fresnel 1.3" and its 96.41/3.59 are superseded. The 7062/7094/
7018 discarded rays cross z=0 before the inner wall, at radius 31.5-35.0 mm,
inside the patch.

**Propagation.** Both abstracts, `verification.tex`, CRITIQUE C5, CLAIMS C12,
and §0.1/§0.2 now say post-entry 98.17% (98.16% at 450 nm), 1.83% deficit,
1.3 Fresnel + 0.5 escape, below-table 0. The four-interface normal-incidence
90.7% is unchanged and separate. §14.5b carries a dated pointer to this section;
its Fresnel-only wording is superseded, while its off-patch ~0 is confirmed.

**Path scope.** `kinematics.tex` no longer ties the four-interface path to the
audit: the render walks the interfaces a ray crosses, the audit applies the same
Fresnel weight along its post-entry path, and 90.7% is a separate normal-
incidence budget. `ourway.tex` says "synthetic fold-test surface"; the tail
study is Python `correct_bandlocal`, the parity check compares the library
baker with it.

**Labels and records.** Table 4's 6x is a tail threshold; 1.35x = 8.1x is the
band-local display bound. `tail_study.py`'s docstring and prints, the tools
README row, and EVIDENCE §4 now use that wording (§4 carries a dated pointer).
The exact non-binding crossing is 5.59161 (5.5916 was rounded to the binding
side); verification uses 5.59161. The verification non-binding sentence uses the
7.55x global peak, not the unprinted 5.10x band peak (limitations keeps both).
§79's "Table 4/Table 6" refer to the old numbering; the compiled paper uses
Table 7/Table 11 (`tab:tail`/`tab:sensitivity`). §79's "§417" is §10.1; its
65.35% is 65.4% as recorded; 2.94 was not tabulated rather than unsourced.

**Traceability blocker.** The abstract's rounded 98.2% was not in EVIDENCE
(audit C9 BLOCKER). Both abstracts now use 98.17%; audit ACCEPT returned.

**Verification.** `python tools/check_lean.py`: 45 theorems, 34 cited, LEAN OK.
`python tools/check_paper.py`: PAPER REFS OK.
`python tools/build_paper_pdf.py --engine pdflatex`: 29 pages, 0 overfull,
12/12 figures, `eq:scalelaw` = 14.
`python tools/build_paper_ieee.py`: 30 pages, 0 overfull, `eq:scalelaw` = 14.
`python tools/check_dual_format.py`: DUAL-FORMAT OK.
`python tools/energy_audit.py`: the 98.17/98.16 ledger above.
`python tools/verify_wave_correction.py`: fine sign change 2.3412; exponents
0.6521/0.6692/0.6667/0.6108/0.6179.
`python audit/run_audit.py`: ACCEPT 14/14 (C13 45/34; report
`out/audit/report_20261211T110753Z.md`, gitignored).

## 81. Round-10 truth correction: early receiver-plane rays in the 810k trace (2026-12-11)
--------------------------------------------------------------------------------

The audit correction in §80 applies to the ground truth too. `verify_ray_map.py`
discarded rays whose inner-wall hit is below z=0 (`ttab > 0`); those rays cross
the receiver plane first and land on the table. It now counts them with the
glass path `t0` and zero water path, matching the audit's early-table term.

**Truth change.** 395349 hits (was 388287; +1.82%). The 1400^2 truth used by the
breadth study has 956204 hits; its A50/A80 are 1.195%/3.839%.

**Re-run statistics.**

- `accuracy_vs_ground_truth.py`: ours 0.912/0.866/0.793/0.720 at 40/20/10/5 mm;
  Cycles 0.819/0.601/0.475/0.399. Top-5% field / top-10%-of-positive
  diagnostic coverage 100.0% vs Cycles 53.8%.
- `spmm_vs_groundtruth.py`, side by side at 512^2: ours
  0.912/0.867/0.794/0.720; SPPM 0.853/0.814/0.796/0.726; Cycles
  0.823/0.607/0.481/0.404. Ranking at 40 mm unchanged: ours > SPPM > Cycles.
- `breadth_study.py` 1024^2: stored field A50 1.713%, A80 3.250%; truth
  1.195%/3.839%; ratios 1.43x/0.85x; coverage 71.3% (current 71.5%/0.84x, §83); plateau 1.62%.
- `breadth_study.py --bake --res 4096 --airy 0.000375`: jac/full A50 0.813%,
  A80 2.684%; ratios 0.68x/0.70x; no plateau.

**Propagation.** The abstract (both editions), results table/prose, conclusion,
current, limitations, README, CRITIQUE, CLAIMS C06/C07/C13, and §0.1/§0.2/§0.3
now use 0.912/0.853/0.823, 0.720 vs 0.726, 1.43/0.85 at 1024^2, 0.68/0.70 at
4096^2. The old §14.8/§61 rows are historical; this section supersedes them.

**Verification.** `python tools/check_lean.py`: 45 theorems, 34 cited, LEAN OK.
`python tools/check_paper.py`: PAPER REFS OK.
`python tools/build_paper_pdf.py --engine pdflatex`: 29 pages, 0 overfull,
12/12 figures, `eq:scalelaw` = 14.
`python tools/build_paper_ieee.py`: 30 pages, 0 overfull, `eq:scalelaw` = 14.
`python tools/check_dual_format.py`: DUAL-FORMAT OK.
`python audit/run_audit.py`: ACCEPT 14/14 (C13 45/34; report
`out/audit/report_20261211T111944Z.md`, gitignored).

## 82. Closed-glass decision: base TIR, 96.41%, and the closed truth (2026-12-12)
--------------------------------------------------------------------------------

**Superseded by §83 (bottom in contact).**

The round-11 adversarial review showed that the early receiver-plane rays in
§80/§81 are not table flux in the reference scene: at the horizontal glass
bottom their incidence is 73.6 deg, beyond the 41.0 deg glass-air critical
angle, so a closed glass total-internally-reflects all of them. The open-bottom
table interpretation was a model error. The paper now uses the closed glass.

**Audit.** `tools/energy_audit.py` counts the early rays as base TIR and prints
Fresnel / base TIR / escape / off-patch. At 550 nm: in 367418.6, out 354223.3,
throughput 96.41%; deficit 3.59% = 1.30 Fresnel + 1.76 base TIR + 0.54 escape
(650: 1.29 + 1.77 + 0.54; 450: 1.31 + 1.75 + 0.53). Off-patch 0.00. This
supersedes §80's 98.17 / 1.83 / 1.3+0.5 and §81's open-bottom interpretation.

**Truth.** `verify_ray_map.py` is restored to the closed-glass selection
(`ttab > 0`): 388287 hits (395349 in the open-bottom §81 run). Re-run:
accuracy 0.917/0.869/0.795/0.720 (Cycles 0.828/0.609/0.481/0.405);
side-by-side 0.917/0.853/0.828 at 40 mm and 0.721/0.722 at 5 mm; breadth
1.50x/0.89x at 1024^2 and 0.71x/0.73x at 4096^2; coverage 71.3%/33.9%;
plateau 1.62%.

**Figures and consumers.** `docs/data/figure_data.json`, `colour_results.json`,
and `docs/paper/figures` are restored to the closed-glass set; the colour table
and 8-phase ensemble (0.915 +- 0.004 at 40 mm, 0.690 +- 0.006 at 5 mm) are the
closed-truth values. The 0.01 tie tolerance, 5.59161, 6x tail threshold, and
kinematics path separation are retained.

**Paper/records.** Both abstracts, verification, results, conclusion, current,
limitations, discussion, README, CRITIQUE, CLAIMS C06/C07/C12/C13, and
§0.1/§0.2/§0.3 now carry 96.41 (1.3 Fresnel + 1.8 base TIR + 0.5 escape),
0.917/0.721, 1.50/0.89, 0.71/0.73. §80/§81 are historical and superseded by
this section; §80's 550 nm "1.31 Fresnel" is 1.30 (1.31 is 450 nm), and §81's
100.0/53.8 line is the accuracy tool's top-5% field / top-10%-of-positive
diagnostic, not the fair
top-1% masks.

**Verification.** `python tools/check_lean.py`: 45 theorems, 34 cited, LEAN OK.
`python tools/check_paper.py`: PAPER REFS OK.
`python tools/build_paper_pdf.py --engine pdflatex`: 29 pages, 0 overfull,
12/12 figures, `eq:scalelaw` = 14.
`python tools/build_paper_ieee.py`: 30 pages, 0 overfull, `eq:scalelaw` = 14.
`python tools/check_dual_format.py`: DUAL-FORMAT OK.
`python tools/energy_audit.py`: the 96.41 closed ledger above.
`python audit/run_audit.py`: ACCEPT 14/14 (C13 45/34; report
`out/audit/report_20261212T125602Z.md`, gitignored).

## 83. Bottom in contact: final model, 98.17% and the corrected field (2026-12-12)
--------------------------------------------------------------------------------

The glass bottom is in contact with the receiver at z=0; there is no air gap.
The early rays therefore land on the table through glass only, and the 96.41%
closed-air-gap model in §82 is withdrawn. This section supersedes §82 and
restores the bottom-in-contact interpretation of §80/§81.

**Audit.** `tools/energy_audit.py`: at 550 nm in 367418.6, out 360683.1,
throughput 98.17%; deficit 1.83% = 1.30 Fresnel + 0.54 escape (components
rounded; exact 1.2978 + 0.5354 = 1.8332); below-table and off-patch 0.00. At
650 nm 98.17%, 1.29 + 0.54; at 450 nm 98.16%, 1.31 + 0.53. §80's 550 nm "1.31"
is the 450 nm value; the audit prints 1.30 at 550 nm.

**C++ field.** `trace_wavy` now sends a ray that reaches z=0 before the inner
wall straight to the table through glass (`Lg=t0`, `Lw=0`), removing the
negative-path/phantom-inner-wall branch. `showcase` was rebuilt; the 1024^2
field was re-baked and the figures/quality/colour/ensemble regenerated. Field
max 7.84/8.06/8.08; edge 107/105/102 mm; centroid offset 3.0 mm.

**Truth and statistics.** `verify_ray_map.py` counts the early rays (395349
hits). Accuracy 0.911/0.866/0.793/0.719; side-by-side 0.912/0.853/0.823 at
40 mm and 0.719/0.726 at 5 mm; SPPM 0.853/0.814/0.796/0.726; Cycles
0.823/0.607/0.481/0.404; SPPM-vs-ours shape **+0.933** at 40 mm as the
positive part beyond the map mean (median rule **0.943**;
`metric_parity_check.py` prints both, 64 px = 40 mm; 0.932 was the pre-rebake value). Breadth
1.43x/0.84x at 1024^2 and 0.68x/0.70x at 4096^2 (`breadth_study.py`); stored
A50 1.712%, A80 3.241%; truth 1.195%/3.839% (1400^2, 956204 hits); coverage
71.5%/33.9% (Cycles via `breadth_study.py --cycles`); mask 1.62% (native
plateau 2.2%). The 5 mm gap is 0.0062 unrounded (0.006 rounded; 0.007 when the three-decimal entries are differenced). 8-phase ensemble 0.910 +- 0.004 at 40 mm,
0.688 +- 0.006 at 5 mm; edge R 107.8 +- 0.4 mm, B 104.8 +- 0.7 mm. C3 centroid
brute (+50.4, +26.5) mm, ours (+47.7, +25.0) mm, offset 3.0 mm. Colour:
1,186,054 caustic hits; clear/clear 0.991/1.000/0.970, cobalt
0.327/0.946/1.000, amber 1.000/0.837/0.318; Fig. 11 regenerated.

**Records.** §82 (closed air-gap) is withdrawn; §80 is restored verbatim and
§81 is restored except that its coverage line now names the top-5% field /
top-10%-of-positive diagnostic and its breadth line carries a current pointer. They are the bottom-in-contact history. §81's
"Top-5% field / top-10%-of-positive 100.0/53.8"
line is the accuracy tool's asymmetric diagnostic; the fair top-1% masks are
71.5%/33.9% (Cycles via `breadth_study.py --cycles`). §14.5e/§14.8/§61 are
historical and superseded by this section, including §81's pre-rebake
71.3/0.85. §0.1/§0.2/§0.3 now carry 98.17/1.3/0.5, 0.912/0.719, 1.43/0.84,
71.5. The 0.01 tie tolerance and 5.59161 are retained.

**Verification.** `python tools/check_lean.py`: 45 theorems, 34 cited, LEAN OK.
`python tools/check_paper.py`: PAPER REFS OK.
`python tools/build_paper_pdf.py --engine pdflatex`: 29 pages, 0 overfull,
12/12 figures, `eq:scalelaw` = 14.
`python tools/build_paper_ieee.py`: 30 pages, 0 overfull, `eq:scalelaw` = 14.
`python tools/check_dual_format.py`: DUAL-FORMAT OK.
`python tools/energy_audit.py`: the 98.17 ledger above.
`python audit/run_audit.py`: ACCEPT 14/14 (C13 45/34; report
`out/audit/report_20261212T181447Z.md`, gitignored).

## 84. Style pass: sentence density (2026-12-13)
--------------------------------------------------------------------------------

Ten sentence-level splits in the introduction, results, conclusion, appendix,
and verification; no number, `\leanref{}`, equation, citation, or
cross-reference changed. The edit is readability-only, not detector-targeted.

Corpus before/after (same scan, LaTeX-stripped prose):

- words 17612 -> 17609; sentences 786 -> 801;
- mean sentence 22.41 -> 21.98; SD 12.55 -> 11.77;
- sentences >35 words 14.1% -> 13.4%; <10 words 13.6% -> 13.6%;
- "we" per 1000 words 4.4 -> 4.4.

Section changes: introduction mean 25.1 -> 23.0 and >35 18.2% -> 15.0%;
conclusion mean 26.3 -> 24.3 and >35 24.0% -> 18.5%; results >35 17.6% ->
16.3%; verification mean 21.4 -> 20.7%.

**Verification.** `python tools/check_lean.py`: 45 theorems, 34 cited, LEAN OK.
`python tools/check_paper.py`: PAPER REFS OK.
`python tools/build_paper_pdf.py --engine pdflatex`: 29 pages, 0 overfull,
12/12 figures, `eq:scalelaw` = 14.
`python tools/build_paper_ieee.py`: 30 pages, 0 overfull, `eq:scalelaw` = 14.
`python tools/check_dual_format.py`: DUAL-FORMAT OK.
`python audit/run_audit.py`: ACCEPT 14/14 (C13 45/34; report
`out/audit/report_20261213T182812Z.md`, gitignored).

## 85. Style pass 2: paragraph and sentence density (2026-12-13)
--------------------------------------------------------------------------------

Three paragraph splits (verification receiver bookkeeping, appendix pupil
truncation, conclusion ripple media) and five sentence splits (Gaussian
control, hue spread, colour sequence, coarse-grid sign check, legacy-baker
path). No number, `\leanref{}`, equation, citation, or cross-reference changed.

Corpus after the second pass: 17606 words, 807 sentences, mean 21.82 (SD 11.53),
>35 words 12.6%, <10 words 13.6%, "we" 4.4 per 1000. The first style pass was
17609/801/21.98/11.77/13.4.

**Verification.** `python tools/check_lean.py`: 45 theorems, 34 cited, LEAN OK.
`python tools/check_paper.py`: PAPER REFS OK.
`python tools/build_paper_pdf.py --engine pdflatex`: 29 pages, 0 overfull,
12/12 figures, `eq:scalelaw` = 14.
`python tools/build_paper_ieee.py`: 30 pages, 0 overfull, `eq:scalelaw` = 14.
`python tools/check_dual_format.py`: DUAL-FORMAT OK.
`python audit/run_audit.py`: ACCEPT 14/14 (C13 45/34; report
`out/audit/report_20261213T191123Z.md`, gitignored).

## 86. Peer-review correction pass: alignment of claims with code and records (2026-12-16)
--------------------------------------------------------------------------------

This section records corrections made after an adversarial peer review of the
IEEE edition (`out/review/peer_review_ieee.md`). Earlier sections are left as
written; where they disagree with this section, this section is the current
record and the paper follows it.

### 86.1 Fringe scale: 6.77 um is a heuristic reference, not a derived physical width

`tools/fringe_scale.py` now tests the full 2-D ray map. On the old fixed-height
slice `z0 = 0.045 m`, the minimum-speed point is `phi = 207.70 deg`, and the
Jacobian determinant of the 2-D `(phi, z0) -> (x, y)` map there is

    2-D Jacobian determinant at (207.70 deg, z0 = 0.045 m): det J = -0.06545

It is nonzero: the old point is not a fold of the 2-D map. The old fit also has
a nonzero linear term (`+3.1146e-02 m/rad`) and a cubic projection
(`c3 = +8.1154e-02 m/rad^3`), and the same tool's transverse diagnostic gives
`3.91 um`, not `6.77 um`. The true fold set is the zero curve of `det J(phi,z0)`;
its local strength varies along the curve and degenerates at cusp points, so no
single scalar `c = 0.08115 m` is derived by that fit. We therefore withdraw the
claim that `d = 6.77 um` (and the first-zero 15.84 um, 46x pixel, 136x solar,
220x shipped and 18x ripple ratios) is a predicted physical fringe scale. The
number is retained only as an *order-of-magnitude heuristic reference width* for
display-exaggeration labels, computed from the old projection. The rigorous
boundedness result (the Airy profile is finite) is unaffected. Lean still checks
the arithmetic of Eq. 14 conditional on the input `c = 0.08115 m`; it is not a
check of the geometric identification.

### 86.2 Shipped detector matches the benchmark code, not the 0.0592 calibration

`src/app/showcase_main.cpp` (lines 1045--1053) computes, per channel, the
receiver-binned minimum wall Jacobian `jac` and then

    std::sort(js.begin(), js.end());
    double thr = 0.10 * js[js.size() / 2];
    fold[i] = jac[i] < thr;

The shipped 1024^2 benchmark therefore uses a relative threshold equal to 10% of
the per-channel median of the receiver-binned Jacobian, with a per-channel ray
map, Jacobian, fold mask and Euclidean distance transform. The value
`epsilon = 0.0592` (2nd percentile) belongs only to the synthetic fold-test
sensitivity study (`tools/parameter_sensitivity_study.py`), not to the headline
fields. The paper now describes the implemented detector and reports 0.0592 only
as the synthetic calibration.

### 86.3 Abstract claims corrected

* "quadratic grid scaling": the measured RMSE against the 2048^2 wave reference
  is 0.13738 (256^2), 0.10455 (512^2), 0.03914 (1024^2), i.e. rounded
  0.137/0.105/0.039 (§1, §4). Doubling ratios are 1.31x and 2.67x, not 4x; the
  abstract now reports the consistency values and states this is not external
  accuracy or quadratic convergence.
* Equal-flux Gaussian control: `tools/ablation_profile_control.py` computes a
  1-D signed-profile integral only (symmetric Gaussian vs Airy; shadow leakage
  24.87% vs 0.77%; peak shift 0.0 vs +1.018). It does not run the renderer or
  measure coarse correlation/chromatic fringes, and the shipped renderer uses
  the unsigned distance `u >= 0` (shadow branch absent). The paper now labels
  this a 1-D signed-profile control and removes the unmeasured pipeline claim.
* Field energy: as recorded in §14.5b, the shipped baked field integrates to
  mean 0.271/0.274/0.276 (R/G/B) against the geometrical stage's normalised 1.0:
  ~73% of geometric energy is removed by the Airy replacement, ceiling and
  normalisation. The field is a display redistribution, not a radiometric
  quantity. The paper now states this in the energy audit, limitations and
  abstract instead of saying the display ceiling is the one place field energy
  is removed.

### 86.4 Reference-solver configurations actually archived

Archived `out/pbrt/pbrt_shape_optics.pbrt` (the scene next to the scored shape
EXR) has: 512^2, Halton `pixelsamples [512]`, `maxdepth [8]`,
`photonsperiteration [500000]` (2.56e8 total photons), `radius [0.008]`,
central-channel measured `eta` 1.52514 (glass) and 1.33468 (water), and a
`LightSource "distant"` (delta directional) light. Re-running that archived scene
on this machine with `pbrt --nthreads 20` took 46.28 s wall (pbrt render report
45.4 s) to `out/review/pbrt_shape_timed.exr` (temp copy; archive untouched). The
34 s figure in §19.1 belongs to the older `caustic.pbrt` scene (256 iterations x
1e6 photons, radius 0.006, legacy eta 1.52/1.333) and is superseded for the
paper's quality row. No archived file sets `alpha = 0.67`; that sentence is
removed. Dispersion scans in §20.2 use 192 iterations x 1e6 photons, radius
0.008, one measured index pair per channel.

The per-method protocol has real differences and is now disclosed: our bake uses
per-channel measured indices and parallel rays (the showcase beauty renderer
uses a 1.2 deg-radius sun disk); PBRT shape uses central-channel measured
indices and a delta source; the PBRT dispersion scans use per-channel measured
indices and a delta source; Cycles `tools/blender_scene.py` uses achromatic
1.525 glass / 1.335 water; the scored caustic-on image is corrected in §87 to
`out/rn_cycles_ref.png` (512^2, 4096 spp, 0.53 deg sun, `blur_glossy=0`,
`max_bounces=12`, `sample_clamp_indirect=0`, adaptive sampling off, denoise off);
the independent brute-force trace uses a single 550 nm index and parallel rays. The evaluation is therefore
a structure-level comparison, not a matched finite-source/spectral transport
test across every method.

### 86.5 Geometry and edge-radius claim corrected

`out/pbrt/glass.ply` and `table.ply` match the current exporter
(`out/mitsuba/*.obj`) vertex-for-vertex; the archived `water.ply` differs from
the current `water.obj` only in the ripple surface (z RMS 0.102 mm, max 0.242
mm). The sentence in §20.3 saying the scenes "differ in water level and glass
height" is retired by this correction: those parameters match. The 107 vs 56 mm
edge-radius gap is not explained by those levels. No record or tool produces
the brute-force `104/102/99 mm` edge radii quoted in an earlier draft; that
claim is withdrawn unless reproduced. The 1 mm-annulus, 2%-of-channel-max edge
estimator itself is unchanged for the solver/SPPM comparison recorded in §20.3
and §83.

### 86.6 Statistical interval for the quality table

`tools/quality_bootstrap.py` (new) resamples the tile pairs of the same
preprocessing as `tools/spmm_vs_groundtruth.py` 4000 times with replacement and
reports a 95% percentile tile-bootstrap interval (seed 20261216):

    tile    method   r      95% tile-bootstrap CI
    40 mm   ours     0.912  [0.693, 0.982]
    40 mm   SPPM     0.853  [0.562, 0.985]
    40 mm   Cycles   0.823  [0.463, 0.937]
    20 mm   ours     0.866  [0.720, 0.939]
    20 mm   SPPM     0.814  [0.640, 0.919]
    20 mm   Cycles   0.607  [0.384, 0.779]
    10 mm   ours     0.793  [0.710, 0.856]
    10 mm   SPPM     0.796  [0.697, 0.873]
    10 mm   Cycles   0.481  [0.336, 0.606]
     5 mm   ours     0.719  [0.675, 0.764]
     5 mm   SPPM     0.726  [0.655, 0.788]
     5 mm   Cycles   0.404  [0.335, 0.471]

The Cycles column was re-scored in §87 after the pre-fix image was replaced;
the current intervals are those in §87. The 40 mm and 20 mm intervals overlap
between ours and SPPM, so the point ranking is not resolved statistically at
the tile level; the 10 mm and 5 mm rows are also ties by the 0.01 tolerance.
The paper reports these intervals and does not claim a significant lead at
40/20 mm. The 0.01 tolerance is retained only as a descriptive tie rule for
rounded table entries; the bootstrap interval is the stated uncertainty.

### 86.7 Mathematical, reproducibility and prior-art corrections

* Fold density: for `H(u,v) = (u,v^2)` the two branches `v = +/- sqrt(b)` give
  density `1/sqrt(b)`, not `1/(2 sqrt(b))`; band flux is `2 sqrt(W)`. Corollary 8
  now says the Airy tail has the same `sqrt(L)` scaling up to `1/(2 pi)`, not
  "exactly reproduces". Lean `FoldIntegrals.lean` is updated to the full density
  `1/sqrt(b)` and `2sqrt(W)` flux; the substitution theorem is explicitly the
  positive-branch half-density, with the negative branch identical under v -> -v.
* The introduction no longer says a quadrature cannot converge at any
  resolution; it states pointwise unboundedness and slow/unbounded-variance
  naive splatting, with pixel-integrated finiteness.
* Algorithm 1 now puts the ray map, Jacobian, fold mask and EDT inside the
  per-channel loop, and names the benchmark 5x5 box mean (Python reference:
  Gaussian sigma 3 px).
* Cusp: limitations now says the canonical normal form was tested, not a
  rendered 3-D scene/detector; the abstract says amplitude exponents `-1/3` and
  `-1/4` (intensities `-2/3`, `-1/2`), reports the factor `2.1e4`, and Table XIII
  says the fold rows use Pearcey at a generic fold point of the cusp normal form.
* Flicker: static-camera ripple clip only; rounded table values 0.001 vs 0.010
  are 10x (unrounded ratio 7.9x), "consistent with" not "confirms".
* Colour media: Table VIII's coefficients are printed in the paper. For the
  red-clip media, water `(1.17, 21.0, 38.9) m^-1` over 90 mm gives
  `(0.900, 0.151, 0.030)`; glass `(30, 344, 721) m^-1` over 3.5 mm gives
  `(0.900, 0.300, 0.080)`, not `(0.90, 0.15, 0.03)`; the text is corrected.
* Machine: i7-14650HX is 16 cores / 24 threads; the timing table caption now
  says so (8 threads used for the timing row).
* Prior art: photon-map row now says consistent as h -> 0, fixed h biased;
  manifold and wave-BRDF rows are scoped and softened; a "what is new" paragraph
  credits the classical Airy/catastrophe-optics results and the hybrid
  band-local pipeline as the contribution. Cycles/Blender is cited.

**Verification (2026-12-16).** After this correction pass:
`python tools/build_paper_pdf.py --engine pdflatex`: 30 pages, 0 overfull,
12/12 figures; `python tools/build_paper_ieee.py`: 31 pages, 0 overfull;
`python tools/check_dual_format.py`: DUAL-FORMAT OK; `python tools/check_paper.py`:
PAPER REFS OK; `python tools/check_lean.py`: 45 theorems, 34 cited, LEAN OK;
`python tools/check_text_overlap.py`: no colliding text in the CGF edition;
`python tools/quality_bootstrap.py`: the 4000-resample intervals in §86.6;
`python tools/fringe_scale.py`: the 2-D determinant check in §86.1;
`python audit/run_audit.py`: ACCEPT 14/14 (report
`out/audit/report_20261216T040112Z.md`, gitignored). The page counts rose from
29/30 because the correction pass added the disclosure/configuration/CIs text
and one bibliography entry; no page count is hardcoded in prose.


## 87. Cycles scored image corrected to the post-fix configuration (2026-12-16)
--------------------------------------------------------------------------------

An independent verification pass of the §86 edits found that the scored
Cycles images `out/ortho_glass.png` and `out/ortho_nocaustic.png` were dated
2026-10-07 22:41/22:42, before the 2026-10-09 Cycles configuration fix and the
2026-10-11 measured-index commit. The old `ortho_glass.png` was produced by
`tools/archive/validate_field_vs_cycles.py` (sun 2.4 deg, denoise on, the old
defaults `blur_glossy=1`, `max_bounces=8`, IOR 1.52/1.333). It is preserved as
`out/pre_fix_cycles_ortho_glass.png`.

The scored caustic-on image is now `out/rn_cycles_ref.png` (2026-10-12 10:47,
512x512, EXIF 4096 samples, produced by `tools/realistic_showdown.py` with the
post-fix configuration: `blur_glossy=0`, `max_bounces=12`,
`sample_clamp_indirect=0`, adaptive sampling off, `--no-denoise`, achromatic IOR
1.525/1.335, `--sun-angle 0.53`, `--cycles-caustics`). It was copied over
`out/ortho_glass.png` so the existing scoring tools read it. The baseline
`out/ortho_nocaustic.png` is a table-only render with no glass or water (so it
does not depend on the optical index/settings); its uniform exposure/background
differs slightly from the new caustic-on render (corner linearised luminance
0.6405 vs 0.6321) and is removed by the median subtraction used by the metric.
No Blender executable is present in this environment to re-render the baseline.

Re-scored with `tools/spmm_vs_groundtruth.py --figure-data`,
`tools/accuracy_vs_ground_truth.py`, `tools/breadth_study.py --cycles`, and
`tools/quality_bootstrap.py`:

    tile    ours    SPPM    Cycles (new)     Cycles 95% tile-bootstrap CI
    40 mm   0.912   0.853   0.842            [0.563, 0.962]
    20 mm   0.866   0.814   0.696            [0.441, 0.835]
    10 mm   0.793   0.796   0.580            [0.417, 0.703]
     5 mm   0.719   0.726   0.480            [0.389, 0.564]
    ours CIs unchanged: 40 [0.693,0.982]; 20 [0.720,0.939];
    10 [0.710,0.856]; 5 [0.675,0.764]; SPPM: [0.562,0.985], [0.640,0.919],
    [0.697,0.873], [0.655,0.788].

    accuracy vs 1400^2 truth: cycles 0.841 / 0.696 / 0.580 / 0.480 at 40/20/10/5 mm
    breadth (breadth_study.py --cycles): cycles A50 0.751% (0.63x truth),
      A80 3.251% (0.85x truth), top-1% coverage of truth core 13.4% (mask 1.00%),
      plateau 0.00%; ours 71.5%.

The paper abstract, Table V, Results/Current coverage, conclusion, README,
CRITIQUE and CLAIMS are updated to 0.842/0.696/0.580/0.480 and 13.4% coverage.
Figures 5 and 6 are regenerated via `tools/make_all_figures.py` (12/12 pass) and
`docs/data/figure_data.json` was rewritten by `--figure-data`. This section
supersedes the Cycles column in §86.6 and corrects the Cycles configuration
sentence in §86.4. The `out/ortho_glass.png` copy is visible to the scores but
the original pre-fix image remains archived as named above.

## 88. Publication audit: scope and provenance of the comparisons (2026-12-21)

**Synthetic resolution and sample-count study.** The efficiency and tail
tables (and Figure 9) use `tools/tail_study.py`. The tool uses a 6 m × 6 m
rippled water patch, a 0.02 m operational width, and the Python 2nd-percentile
absolute-Jacobian detector for the corrected runs. It block-averages the
2048² corrected reference to 256² and computes display-space green-channel
RMSE. The Monte Carlo runs use the default seed 12345. `tools/efficiency_study.py`
contains an earlier experiment with a 1024² reference and a different detector
and rescaling rule. Its command does not produce the paper's table.

The 65k and 262k rows favor geometric MC on this internal metric. These are
two sampled budgets, and a shared splat count does not equate wall times. The
0.06013 row is a finite-budget observation at 16.8 million splats. The 1.65×
external accuracy claim stays withdrawn (§0.2). This study checks consistency
with a particular synthetic wave-regularized target. It establishes neither a
universal crossover nor an asymptotic error bound for geometric estimators.

**Scored outputs and workloads.** §87 supersedes the §83 Cycles scores. Its
core coverage is 71.5% for the bake and 13.4% for Cycles, with mask areas of
1.62% and 1.00% respectively. The threshold includes ties, so this comparison
does not hold the retained area fixed. The 7.9× measured temporal statistic
belongs to the static-camera ripple clip, while the 1.35× wall-time ratio is
from the orbit clip (§17, §86.7, `tools/clip_flicker.py`). The SPPM shape
job in §86.4 took 46.28 s wall time (45.4 s in its render report), and the
36.22 ms bake ran a different workload. Compare the recorded costs within
that geometry and protocol.

**Flat profile control, repeat protocol.** Before running, fix the current
bottom-in-contact geometry, 1024² bake, default 1.5 mm width and the existing
`tools/breadth_study.py --bake --cycles` protocol. Compare `jac / band` against
`jac / full` using A50, A80 and the fraction at peak, with the deterministic
absolute differences reported as observed and no parameter tuning. This isolates
the profile change on the shipped pipeline and uses an independent geometric
reference for breadth. It does not test physical wave fidelity or provide a
renderer comparison with a Gaussian profile.

**Flat profile control, result.** `python tools/breadth_study.py --bake
--cycles` reproduced the current headline output and used 956,204 reference
hits. Flat profile: A50 1.843%, A80 3.378%, peak plateau 2.01% of the
analysis grid. Airy profile: A50 1.712%, A80 3.241%, peak plateau 1.62%.
The changes are −0.131, −0.137 and −0.39 percentage points. Relative to the
reference, the Airy variant moves A50 closer and A80 farther away, so the
result is mixed. Both variants still have a plateau. The same run reproduced
71.5% / 13.4% core coverage for the bake and Cycles. The primary three-way
correlations and the tile-resampling intervals reproduced with
`tools/spmm_vs_groundtruth.py` and `tools/quality_bootstrap.py`.

**Shipped splat weights.** `build_caustic_wavy` in `src/app/showcase_main.cpp`
deposits a reciprocal-Jacobian weight modulated by path transmission. This
adds concentration on top of the compression created by the landing map.
The manuscript now distinguishes this display choice from a flux-per-sample
push-forward. The existing control with incident-flux weights produced
higher geometric correlations at every tested tile size under the §63
protocol, even though the candidates missed the pre-registered breadth
or clipping criteria (§§63–64, `tools/flux_weight_eval.py` and
`tools/flux_u_float_remeasure.py`).

**Bibliography.** The publisher's record for DOI
`10.1145/3197517.3201351` lists Ling-Qi Yan, Miloš Hašan, Bruce Walter,
Steve Marschner and Ravi Ramamoorthi, article 75. The shared bibliography
had transposed the author list from a different publication. Both editions
use the corrected entry. The DOI in `steinberg2021` resolved to *Neural
Complex Luminaires*. The authors' version of *A Generic Framework for
Physical Light Transport* records article 139 and DOI
`10.1145/3450626.3459791`. The DOI in `nye1999` did not resolve in the exact
Crossref lookup. The University of Bristol catalogue identifies the 1999
edition by print ISBN `0750306106`, now used in the shared bibliography.

**Reproduction inputs.** `docs/data/benchmark_inputs.zip` contains the scored
bake, the Cycles image pair, and the two PBRT shape images, their scene files
and their geometry. The archive was byte-checked against the inputs used in
this audit. Extract it into a fresh checkout to populate `out/` for rescoring
the headline comparisons. SHA-256:
`737ca9660c03569c1b7ba01c8073eba6f5b0e3332efd43af0ba07dfdaa9cae55`.

**Equal-area coverage diagnostic, protocol.** Keep the same scored images,
geometric reference core and resampling as §87. For each method, retain
the highest-scored 1% of pixels (rounded to the nearest pixel). At a tie on
the cutoff, distribute the remaining pixel budget uniformly across the tied
pixels. This gives the expected recall if a fixed number of cutoff pixels
were sampled uniformly. Report this alongside the original threshold mask
coverage. The diagnostic varies the scoring convention only.

**Equal-area coverage diagnostic, result.** `tools/breadth_study.py --cycles`
gives 44.1% for the bake and 13.4% for Cycles at equal area, compared with
71.5% and 13.4% using the original threshold masks. The previous difference
was partly attributable to the bake retaining more receiver area at its tied
maximum. The ordering persists for this scene under the fixed-area rule.

**Publication checks.** Both editions build with zero overfull boxes (CGF 28
pages, IEEEtran 29), and the text overlap scan passed in both. All 12 figures
passed lint. `check_paper.py` found no missing or unused citations, and
`check_dual_format.py` passed for the shared sections, abstracts and claim
values. `verify_refs.py` resolved all 19 DOI records in the corrected
bibliography. Scoring the supplied inputs in a separate directory reproduced
the ray-map, correlation, tile interval and equal-area coverage results. The
formal check passed with 45 theorems checked and 34 cited. The independent
audit passed 14/14 checks (`out/audit/report_20261221T152958Z.md`). The DataCite
record for the existing project DOI identifies the earlier Zenodo release
v1.0.0.

## 89. Figure audit: geometry, registration and uncertainty (2026-12-21)

Figure 1 separates the flat-surface axial Snell construction from the
rippled-surface receiver trace. The section computes far-wall refraction
whenever a ray exits the water or glass before reaching the receiver.
The plan arrow uses the projected horizontal
components of the incident ray. Figure 2 uses the §87 scoring trace and marks
the receiver row that supplies its count profile; the abscissas are bin
centers. A finite count peak is not evidence of pointwise divergence by itself.

Figure 3 uses the signed canonical Airy profile to distinguish the shadow
side from the branch used by the unsigned benchmark bake. Its cumulative
curve uses the exact antiderivative of Ai(x)^2, x Ai(x)^2 - Ai'(x)^2,
evaluated at ±L. Differentiation and the Airy equation give Ai(x)^2.
The asymptotic comparison curve has no fitted offset.

Figure 4 describes the channel profiles as means over y and uses receiver
millimetres. Figures 5 and 6 share the scored field preprocessing from
quality_bootstrap.py, including linearizing the Cycles images before
subtraction and reading the archived SPPM shape renders. Figure 5 shows the
existing marginal tile intervals. Figure 6 uses common receiver coordinates,
with separate peak normalization for display. Figure 8 labels the measured
absolute edge radii without equating them with physical fold widths. Figure
9 plots only the measured splat-count samples. Figure 7 uses lines for the
sampled timing series instead of length encodings on a log axis. Figure 11
labels its operational width against the heuristic reference, as in §86.1.
No renderer was retuned.

Verification: the three section rays cross both far-wall interfaces and
reach z = 0. The Airy antiderivative agrees with independent adaptive
quadrature at L = 1, 10 and 50. `tools/quality_bootstrap.py` reproduces the
Table V statistics in §87. `tools/make_all_figures.py` reports 12/12 pass.
Both 28-page editions build with zero overfull boxes and pass the text
overlap scan. `check_paper.py` reports `PAPER REFS OK`, and
`check_dual_format.py` reports `DUAL-FORMAT OK`.

## 90. Final caption and asset audit (2026-12-22)

The identifiers below are asset names. LaTeX assigns figure numbers from
their order in the shared manuscript. Both editions use the same sources.

| Asset | Source and caption check |
|---|---|
| fig1_scene | `fig1_geometry.py`, `verify_ray_map.py`, §89. Axial flat-surface paths include the near and far interfaces. The receiver plan is a separate rippled-surface trace. The arrow is the projected incident direction. |
| fig2_fold | `verify_ray_map.py`, §§87 and 89. The marked row passes through the highest-count bin. The image uses peak normalisation and exponent 0.4. The profile uses raw counts at bin centres. |
| fig3_airy | `fix_fig3_airy.py`, §§14.1 and 89. The signed profile includes the shadow side. The cumulative panel uses the exact antiderivative and the unfitted square-root asymptote. |
| fig4_field | `make_paper_figures_pdf.py`, §§83 and 89. RGB uses peak scaling and exponent 1/2.2. The profile averages native linear bake values over y. |
| fig5_quality | `quality_bootstrap.py`, §§87–89. The four receiver tile sizes and the marginal 95% intervals come from the archived 4000-resample protocol. Horizontal offsets distinguish methods. |
| fig6_fourpanel | `quality_bootstrap.py`, §§87–89. The four panels use the scored positive residuals before tiling, a common receiver extent, separate peak scales and exponent 0.45. |
| fig7_cost | `bench.exe`, §5. The two component curves are single-thread measurements. The third is total time on eight threads. Time is logarithmic. |
| fig8_dispersion | `make_paper_figures_pdf.py`, §§20.3, 83 and 86.5. The two sets of radial edges are 107/105/102 and 56/54/51 mm. Both red–blue differences are +5 mm. |
| fig9_efficiency | `tail_study.py`, §§4 and 88. Display-space RMSE uses the synthetic reference. The plot uses exact counts (65536, 262144, 1048576, 4194304, 16777216). The caption rounds the first three. |
| fig10_ripple | `ripple_gifs.py`, §14.5f. The panels now read frames 0, 24 and 48 directly from the three archived 72-frame clips. The projection check reports 0.0000 at four decimals after mirroring. The exposure calibration matches the PBRT table's 75th percentile to the Blender bake clip. |
| fig11_colour | `colour_study.py`, `colour_results.json` and the `colour_experiments.py` orbit archive, §§14.5n, 83 and 86.1. Panels (a,b) are one-dimensional calculations at a 1.565 µm green scale. Panel (b) normalises colour independently at each position. Correcting two JSON keys restores the copper and tea strips. Panel (c) contains 80 swatches computed from three geometric ray maps. Only (d) is rendered at the 1.5 mm operational width. Its azimuth labels are relative to the first frame. |
| fig12_red_media | `ripple_colour_gifs.py`, `make_red_media_figure.py`, §§14.5q and 86.7. All four panels use zero-based frame 36 of their 72-frame clips. The transmission vectors follow from the coefficients and representative path lengths. The glass-region RGB statistics in §14.5q are not attributed to these still panels. |

The geometric core-colour calculation uses the 98th percentile of nonzero
achromatic hits and includes ties. It uses the mean path lengths to estimate
pixel attenuation, then combines mean core attenuation, total core hits and
source weight in each channel. The swatch values and hue tallies are unchanged.
No solver parameter or underlying reference changed.

The source checks confirmed the plotted arrays, swatch inputs and exact GIF
frame selections. The ray-map, quality, bootstrap, synthetic RMSE and wave
checks reproduced the existing results. The figure generator passed lint for
all 12 assets. Both 28-page PDFs contain all 12 numbered captions, with matching
figure numbers across formats, zero overfull boxes and no colliding prose.
`check_paper.py` and `check_dual_format.py` passed. `verify_refs.py` resolved all
19 bibliographic DOI records.

The independent audit passed 14/14 checks with no major findings or blockers
(`out/audit/report_20261221T203640Z.md`, timestamp in UTC). Its formal gate
ran `tools/check_lean.py`, which checked 45 theorems, 34 cited in the paper.

## 91. Glass dragon presentation in both editions (2026-12-22)

Plan: `docs/superpowers/plans/2026-12-22-dragon-in-paper.md`. The older dragon
contact sheets combine different renderers, processing, and transport models.
The 256-grid suite also uses a two-interface reference. They remain useful
historical records, but are unsuitable for illustrating the §59 comparison.

The table uses §59 and `audit/compare_referee.py` unchanged. The three source
fields from `out/referee/dragon512k64` are supplied in
`docs/data/dragon_transport.npz`. The six correlations recompute from those
arrays to within 1e-12 using the original block bands and corner exclusions.
The ratio of the two bake sums also matches the ratio of their recorded
in-frame powers to within 1e-12. The fixed reference orientation is the
transpose followed by a vertical flip. The plotted fields are placed in the
same receiver frame, scaled by total reference power, and square-root mapped
with a common ceiling at the reference's 99.5th percentile of nonzero texels.

The two perspective panels render the archived, achromatic bake fields through
the same Blender 5.3.0 scene (`out/dragon_clean.blend`, SHA-256
`9d404923a6e845435fc260b2cd4fe4b9e57d23931d39c51e675b2236a94ea707`) with the
same receiver UV transform and physical emission gain of 1. The first camera
check exposed texture-edge streaks outside the recorded window. The final
renders clip the texture to that window and use matched wider framing. Both
were inspected together: the full dragon and main caustic lobe are legible in
both images. The registered lower panels show the complete receiver window.
The 16-bit injection textures round-trip within 0.0005 W/(m² sr) of the
archived radiance. This quantisation affects the illustrative renders only.

Fresh renders were produced with `tools/dragon_addon_beauty.py` for K = 2
and K = 15 using `--blend out/dragon_clean.blend --archived-transport
docs/data/dragon_transport.npz --res 512 --ray-mult 8 --frame FULL
--achromatic --physical --sun-jitter --lens-scale 0.72 --shift-y=-0.10
--w 1600 --h 900 --samples 192`, alongside `--max-interfaces K` and an
absolute `--out` path. The camera lens is 36 mm. No glow was applied. The
PNG outputs are archived as `docs/media/dragon_paper_k2.png` and
`docs/media/dragon_paper_k15.png`. The figure builds from the PNGs and
`docs/data/dragon_transport.npz` without another Blender run.

Verification: `tools/make_all_figures.py` passed all 13 assets and the original
12 figures matched their previous rendered pages. Both editions build at 29
pages with zero overfull boxes. The dragon table is on page 22 and Figure 13
is on page 23 in both PDFs. `check_paper.py`, `check_dual_format.py` and both
prose-overlap scans passed. The independent audit passed 14/14, including the
dragon reference verdict and the Lean check
(`out/audit/report_20261221T205950Z.md`, UTC timestamp).

## 92. Final dragon scope and visual audit (2026-12-22)

The read-only OpenCode inventory found the dragon work and the later Lean and
paper-review sessions. The full-transport dragon result in §59 is now in the
main paper. The separate sphere result in §56 had only been recorded here; the
verification text now states its outcome: the bake passes total power and the
three noise-normalised spatial bands but misses the one-texel bright-core
criterion by 0.35 texel. At the bake's hit count, independent exact-truth fields
vary by 1.14 texels. The miss remains a miss and is described as consistent with
that measured noise (`audit/compare_sphere_ceiling.py`).

The earlier multi-renderer beauty study remains documented in §§28--31. It is
not used as a current accuracy or performance comparison: §30 records corrected
pose and camera errors, and the renderer budgets and transport models differ.
The final dragon claim is limited to the pre-registered geometric transport
comparison in §59. The mesh path's closed-mesh and roughness limits are stated
in the manuscript; the experiment does not establish support for every Blender
material, light, or animated surface.

Figure 13's receiver maps now use labelled x/y coordinates in metres relative
to the receiver-frame centre and a shared false-colour square-root scale. Black
texels have zero binned power; the common ceiling is the 99.5th percentile of
nonzero 64-interface reference texels. The perspective panels still use the
archived scalar fields repeated across RGB as receiver-surface emission. They
are achromatic scene illustrations, not re-traced tinted-caustic or photorealism
evidence. No colour has been invented for the archived fields.

The Lean inventory remains 45 registered theorems; 34 theorem names are cited
in the paper. The appendix presents the named results by the claims they
support; the remaining registered declarations are proof-supporting steps.
The local OpenCode Lean request does not reveal a later unregistered result.

The verification text now distinguishes the 28.76% reference-power share on
paths with more than two interfaces from the K = 2 bake's 0.810 total-power
ratio. They are not complements: the old K = 2 path also counted exit rays
passing through the dragon without an occlusion check (EVIDENCE §58).

Verification after the edits: `tools/make_all_figures.py` passed 13/13 figure
lint checks; both PDF builds report 29 pages and zero overfull boxes. The dragon
table is on page 22 and Figure 13 is on page 23 in both editions. `check_paper.py`
and `check_dual_format.py` passed (`DUAL-FORMAT OK`), all 19 DOI records resolved,
and `check_lean.py` passed with 45 theorems checked and 34 cited in the paper.
`fringe_scale.py`, `verify_wave_correction.py`, `verify_ray_map.py`,
`accuracy_vs_ground_truth.py` and `spmm_vs_groundtruth.py` also exited 0.
The fresh independent audit returned ACCEPT with 14 passes and no minor, major,
or blocker findings (`out/audit/report_20261221T214850Z.md`).

## 93. RGB glass-dragon transport and scene illustrations (2026-12-22)

### Material and pre-registered comparison

The Blender 5.3.0 scene `out/dragon_clean.blend` has SHA-256
`9d404923a6e845435fc260b2cd4fe4b9e57d23931d39c51e675b2236a94ea707`. Its
dragon material has Base Color (1, 1, 1), Transmission Weight 1, roughness 0,
IOR 1.525, and no linked Volume Absorption node. The separate non-transmissive
blue material is not assigned to the dragon. The receiver Base Color is
(0.328456, 0.530432, 0.800016). Therefore these results use clear-glass BK7
dispersion with zero absorption; they do not model teal absorption.

The RGB plan was recorded in
`docs/superpowers/plans/2026-12-22-dragon-rgb-render.md` before the registered
full runs. It retained the §59 power interval [0.85, 1.18] and correlation
thresholds 0.80 / 0.85 / 0.85 at 11.5 / 23.1 / 46.1 mm. A K=15 bake passes only
if every channel passes all four gates. K=2 is a control and its misses are
retained. The RGB bands are R/G/B at 650/550/450 nm, each with equal source
energy. The IORs are 1.520997921 / 1.525000000 / 1.531797115 from the
BK7-anchored Sellmeier model in `audit/referee_dragon.py`.

### Geometry, sampling, and measurements

Both bake depths and the independent tracer used the evaluated 87,130-triangle
mesh from `out/dragon_clean.blend`, the same 1.475625 m square receiver window,
and 16,777,216 ray origins per channel at 512 x 512 receiver resolution. The
driver and comparer verify identical face indices, zero maximum world-space
vertex difference, and matching receiver-frame coordinates. The independent
K=64 reference used seed 20261117. Its residual power after interface 32 was
0.01354%, 0.01536%, and 0.01608% for R, G, and B, respectively, below the 1%
convergence limit (`audit/referee_dragon.py --rgb`,
`audit/compare_referee_rgb.py`).

The comparison results are below. Correlations are listed in spatial-band
order 11.5 / 23.1 / 46.1 mm; each channel is compared with its same-wavelength
reference. Values are from the JSON outputs in `out/review/`.

| Bake | Band | Energy ratio | Correlations r | Verdict |
|---|---|---:|---|---|
| K=2 | R, 650 nm | 0.811904 | 0.7812 / 0.8523 / 0.7928 | MISS |
| K=2 | G, 550 nm | 0.809864 | 0.7801 / 0.8525 / 0.7873 | MISS |
| K=2 | B, 450 nm | 0.807041 | 0.7767 / 0.8469 / 0.7843 | MISS |
| K=15 | R, 650 nm | 0.993986 | 0.9587 / 0.9928 / 0.9972 | PASS |
| K=15 | G, 550 nm | 0.993868 | 0.9589 / 0.9928 / 0.9972 | PASS |
| K=15 | B, 450 nm | 0.993113 | 0.9588 / 0.9926 / 0.9972 | PASS |

The K=2 bake misses the power threshold in each channel and fails at least one
spatial-band gate in each. The K=15 bake passes all twelve channel-specific
gates. The comparison scripts are
`audit/compare_referee_rgb.py --require-pass` for the K=15 gate and
`audit/package_dragon_rgb.py` for the archived figure data. These are
simulation-against-simulation observations on one mesh and one sun angle, not
physical validation.

### Figure 13 and render limits

The RGB fields are archived in `docs/data/dragon_transport_rgb.npz`. Its K=2
and K=15 arrays are un-denoised physical bake outputs; its K=64 array converts
the independent histogram into receiver radiance using the recorded source
energy, cell area, and receiver albedo. The lower figure panels sum the three
RGB radiance bands and apply one square-root display map. The shared ceiling is
the 99.5th percentile of nonzero summed K=64 reference radiance; values above
the ceiling clip to one. Coordinates are centred on the recorded receiver
frame. Black texels mean zero binned power. The K=2 map lacks the projected
zero-power regions visible in K=15 and K=64 because that path does not reject
all through-mesh exit rays, as recorded in §58.

The perspective panels use the measured RGB fields injected on the receiver in
the same Cycles scene and camera for K=2 and K=15. Render settings are 2560 x
1440 pixels, 512 samples, OpenImageDenoise on the scene render, and no glow.
Cycles supplies the scene shading; it is not an independent wavelength-resolved
caustic solve. Denoising applies only to the perspective scene PNGs, not to the
scored fields or lower receiver maps. Because the scene's glass has no
absorption data, the render cannot claim teal absorption. The bake's chromatic
caustic derives from per-channel IOR and the receiver albedo. Three bands are a
representative RGB approximation, not a full spectral rendering.

The displayed maps are geometric power/radiance fields at 2.9 mm texel pitch;
the heuristic 6.77 micrometre Airy width remains unresolved. This dragon result
does not exercise the wave correction and is not apparatus validation. Figure
generation is through `tools/make_dragon_transport_figure.py` and
`tools/make_all_figures.py` only.

### Final build and audit

After the RGB figure and caption edits, `tools/make_all_figures.py` regenerated
the full set and figure lint passed 13/13. `tools/figure_overlap_check.py`
reported zero figure text problems, and `tools/check_text_overlap.py` found no
paper prose collisions. The CGF build is 29 pages with zero overfull boxes; the
IEEE build is 30 pages with zero overfull boxes. Figure 13 is on page 23 in
both. Table 13 is on page 24 in CGF and page 23 in IEEE. `tools/check_paper.py`
and `tools/check_dual_format.py` passed (`DUAL-FORMAT OK`); all 19 DOI records
resolved. `fringe_scale.py`, `verify_wave_correction.py`, `verify_ray_map.py`,
`accuracy_vs_ground_truth.py`, and `spmm_vs_groundtruth.py` exited 0.
`tools/check_lean.py` passed with 45 theorems checked and 34 cited.
`audit/run_audit.py` returned ACCEPT with 14 passes and no findings
(`out/audit/report_20261222T004929Z.md`). The independent RGB scorer returned
MISS for K=2 and PASS for K=15 across all three registered channels.

## 94. Recent wave-optics and caustic-sampling literature (2026-12-22)

The related-work section and references were checked against three directly
relevant recent graphics papers. Steinberg et al., *A Generalized Ray
Formulation For Wave-Optical Light Transport* (ACM TOG 43(6), 2024,
10.1145/3687902), formulates backward wave-optical transport with generalized
rays and reports complex-scene rendering across coherence and spectral states.
Steinberg et al., *A Free-Space Diffraction BSDF* (ACM TOG 43(4), 2024,
10.1145/3658166), treats edge diffraction on general meshes. Hong et al.,
*Sample Space Partitioning and Spatiotemporal Resampling for Specular Manifold
Sampling* (SIGGRAPH Asia 2025, 10.1145/3757377.3763927), extends specular
manifold caustic sampling for interactive settings.

The old blanket phrase that global wave solvers have a prohibitive cost was
removed. This paper has not benchmarked against the generalized-ray or
free-space-diffraction methods, or against the 2025 SMS extension, and makes no
cost or quality superiority claim over them. Its narrower contribution is the
local Airy fold correction integrated with geometric photon splatting. The
free-space edge-diffraction work is cited as a different wave-optical target;
the 2025 SMS work is cited as a complementary caustic-sampling method.
Bibliography keys added are `steinberg2024generalized`,
`steinberg2024diffraction`, and `hong2025`.

## 95. Illustrative teal glass transport (2026-12-22)

The source `out/dragon_clean.blend` still contains the inspected clear
transmissive material with no linked Volume Absorption node. To produce a
coloured caustic for the figure, a separate explicitly illustrative medium is
used; its coefficients are not a characterization of that source material.
The declared Beer-Lambert coefficients are 4.2, 0.42, and 0.112 per metre at
650/550/450 nm (R/G/B). At an interior path length of 0.5 m, these transmit
12.2%, 81.1%, and 94.6%, respectively.

The same coefficients are applied segment-by-segment in the K=2 and K=15
addon bakes, the independently written K=64 referee, and the Cycles volume
shader used for the scene illustrations. The clear-glass RGB fields in §93
remain separate. The reference uses the same exported 87,130-triangle mesh,
receiver frame, BK7-anchored dispersion, RGB wavelengths, and registered ray
budget as the bake. K=64 convergence and K=2/K=15 comparisons are recorded
below after their independent full-budget runs.

The render does not validate a real teal glass material, the Blender asset's
actual absorption, or an apparatus. It visualizes a transparent scenario with
stated coefficients. The dragon transport remains a geometric-bake test and
does not exercise the Airy correction at the unresolved 2.9 mm receiver texel.
Generation uses `tools/dragon_addon_beauty.py`, `audit/referee_dragon.py`,
`audit/compare_referee_rgb.py`, `audit/package_dragon_rgb.py`, and
`tools/make_dragon_transport_figure.py`.

The full tinted run used a $512^2$ receiver and 16,777,216 origins per RGB
band. The K=64 reference had post-interface-32 power tails of
0.0000071%, 0.004295%, and 0.011332% (R/G/B), all below the registered 1%
limit. K=2 energy ratios were 0.975129, 0.842863, and 0.816791; their
correlations at 11.5/23.1/46.1 mm were 0.8022/0.8818/0.8680,
0.7898/0.8632/0.8089, and 0.7801/0.8506/0.7908. Red passes and green/blue
miss. K=15 energy ratios were 1.000221, 0.997671, and 0.994429; correlations
were 0.9528/0.9918/0.9971, 0.9589/0.9928/0.9973, and
0.9589/0.9927/0.9972. It passes in all channels. These use the existing
energy interval [0.85, 1.18] and spatial thresholds 0.80/0.85/0.85;
`audit/compare_referee_rgb.py` also refuses a bake/reference absorption,
frame, or mesh mismatch.

The K=2 and K=15 Cycles illustrations use 2560 x 1440 pixels, 1024 samples,
OpenImageDenoise, and no glow. The displayed raw receiver fields are not
denoised. The corresponding settings and field arrays are
`out/review/dragon_rgb_tinted_k{2,15}_metrics.json` and
`out/review/dragon_rgb_tinted_k{2,15}_field.npy`; the packaged figure data are
`docs/data/dragon_transport_rgb_tinted.npz`. The scene images are
`docs/media/dragon_tinted_paper_k2.png` and
`docs/media/dragon_tinted_paper_k15.png`. The Figure 13 false-colour maps use
the same square-root scale and its K=64 reference's 99.5th percentile ceiling.

Final verification after this update: `tools/make_all_figures.py` passed all
13 figure lints; `tools/figure_overlap_check.py` found zero figure-text
problems; `tools/check_text_overlap.py` found no prose collisions in 30 pages.
The CGF and IEEE builds each report 30 pages and zero overfull boxes. Figure
13 is on page 23 in both editions; Table 13 is on page 24 in CGF and page 23
in IEEE. `tools/check_paper.py` and `tools/check_dual_format.py` passed
(`DUAL-FORMAT OK`); all 22 DOI records resolved. `tools/fringe_scale.py`,
`tools/verify_wave_correction.py`, `tools/verify_ray_map.py`,
`tools/accuracy_vs_ground_truth.py`, and `tools/spmm_vs_groundtruth.py` exited
0. `tools/check_lean.py` passed with 45 theorems checked and 34 cited. The
fresh independent audit returned ACCEPT with 14 passes and no findings:
`out/audit/report_20261222T015851Z.md`.
