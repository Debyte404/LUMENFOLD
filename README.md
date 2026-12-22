# LUMENFOLD

### Wave-corrected caustics over photon splatting

[![License: MIT](https://img.shields.io/badge/License-MIT-3DA639.svg)](LICENSE)
[![Zenodo v1.1.0+cgf](https://zenodo.org/badge/DOI/10.5281/zenodo.25539671.svg)](https://doi.org/10.5281/zenodo.25539671)
[![Paper](https://img.shields.io/badge/paper-PDF-B31B1B.svg)](docs/paper/main.pdf)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0004--2672--3503-A6CE39.svg)](https://orcid.org/0009-0004-2672-3503)
[![ORCID](https://img.shields.io/badge/ORCID-0000--0003--0549--4727-A6CE39.svg)](https://orcid.org/0000-0003-0549-4727)
[![C++17](https://img.shields.io/badge/C%2B%2B-17-00599C.svg)](#quickstart)
[![Dependencies](https://img.shields.io/badge/dependencies-none-success.svg)](#quickstart)

A caustic estimator that replaces the geometric fold singularity with the
wave-optical **Airy** profile inside a detected fold band, plus a measured
comparison against the caustic solvers in current practice — **PBRT-v4 SPPM**,
**Blender Cycles** and **Mitsuba 3**.

<p align="center">
  <img src="docs/media/hero_comparison.gif" width="880"
       alt="The same animating caustic rendered three ways: our wave-corrected field, Blender Cycles and PBRT-v4 SPPM">
  <br>
  <em>One animation, one camera, three renderers. Left to right: our wave-corrected
  field, Blender Cycles tracing the caustics itself, and PBRT-v4 SPPM. Reproduce with
  <code>python tools/make_hero.py</code>.</em>
</p>

The geometric ray map has a vanishing Jacobian determinant at a fold. The
pointwise density diverges there, while the flux over a pixel remains finite.
The bake uses an Airy profile to redistribute flux in a detected band and
applies a display ceiling afterward.

- 📄 **[Read the paper (CGF edition)](docs/paper/main.pdf)** — official Eurographics /
  *Computer Graphics Forum* class (`egpubl.cls`). Section 11 is the full reproduction list.
- 📦 **[CGF preprint on Zenodo](https://doi.org/10.5281/zenodo.25539671)** — version
  `v1.1.0+cgf`; this record previews the CGF/Eurographics PDF only.
- 📄 **[IEEEtran edition](docs/paper-ieee/main.pdf)** — two columns, numbered citations, shared body and claims.
- 🔬 **[Every number, traced](docs/EVIDENCE.md)** — the measurement log, including the
  results that went against us.
- ⚔️ **[Our own attack on our claims](docs/CRITIQUE.md)** — the adversarial audit, and
  three claims from our earlier record that are explicitly withdrawn.

---

## Contents

- [Results](#results)
- [Quickstart](#quickstart)
- [How it works](#how-it-works)
- [No exaggerated fringes](#no-exaggerated-fringes)
- [Repository map](#repository-map)
- [Reproducing the results](#reproducing-the-results)
- [Scope & Limitations](#scope--limitations)
- [History](#history)
- [License](#license) · [Citation](#citation)

---

## Results

Quality, scored on **one independent axis** — a brute-force geometric trace of 810 k
explicit rays that neither method produced — with an identical metric:

| correlation vs. independent trace | ours | PBRT-v4 SPPM | Cycles |
|---|---|---|---|
| 40 mm tiles | **0.912** | 0.853 | 0.842 |
| 5 mm tiles | 0.719 | 0.726 | 0.480 |
| coverage of the geometric reference core (equal 1% area with fractional weights for cutoff ties) | **44.1 %** | — | 13.4 % |

The 5 mm gap is 0.0062 before rounding, below the 0.01 descriptive tolerance.
Marginal tile-resampling intervals overlap at 40 and 20 mm. Counting all cutoff
ties gives 71.5% coverage for the bake with 1.62% of the receiver selected. The
equal-area score accounts for that advantage. Sources and procedures:
`tools/spmm_vs_groundtruth.py`, `tools/quality_bootstrap.py`, and
`tools/breadth_study.py --cycles` (EVIDENCE §§87–88).

Production cost for **one fixed geometry family** — not a general speed-up claim:

| workload | ours | Cycles | PBRT-v4 SPPM |
|---|---|---|---|
| produce a caustic, 512² | **36.22 ms** (8 threads) | — | 46 s |
| production still, 1600×1000 @ 2048 spp | 34.1 s | 36.1 s | — |
| orbit clip, 1280×720, 120 frames | **773.3 s** | 1043.2 s | — |
| ripple clip, 960×540, 72 frames | 481.9 s | **453.0 s** | — |

These timings compare specific jobs on one machine. The orbit clip is 1.35×
faster than the Cycles version, the still is close, and the static-camera ripple
clip is slower. In that ripple clip the measured caustic-region flicker is
7.9× lower (`tools/clip_flicker.py`, EVIDENCE §§17, 86.7). In a separate synthetic
test, geometric Monte Carlo has lower internal-reference RMSE at the two sampled
budgets of about 65k and 262k splats (`tools/tail_study.py`, EVIDENCE §88).
At 1024² the caustic core is saturated: 2.2 % of the
receiver sits at the display ceiling and holds 65 % of the green channel's power, so the half-power
area is 1.43× the brute-force trace's (80 %-power area 0.84×; no plateau at 4096²;
EVIDENCE 61, 83).

In the renderer control, adding the Airy profile to a flat band moved the
half-power area closer to the geometric reference and the 80%-power area farther
from it (`tools/breadth_study.py --bake --cycles`, EVIDENCE §88).

### Glass-dragon internal transport

The closed-mesh bake was checked on one 87,130-triangle glass dragon against an
independently written tracer that follows paths to 64 glass interfaces. The
bake and reference used the same mesh and a 512² receiver, with 16,777,216 ray
origins per RGB channel; the reference's remaining power after interface 32 is below
0.017% in each channel (EVIDENCE §93; `audit/referee_dragon.py --rgb`,
`audit/compare_referee_rgb.py`). Here, `K` is the maximum number of
glass-interface interactions included in a bake; it controls transport depth,
not image resolution. The 2-interface bake misses registered gates, while the
15-interface bake passes all of them in the clear-glass RGB run.

| Run | K=2 power ratio | K=15 power ratio | Gate result |
|---|---:|---:|---|
| Achromatic scalar | 0.810 | 0.994 | K=2 misses; K=15 passes |
| Clear BK7 RGB, 650/550/450 nm | 0.812 / 0.810 / 0.807 | 0.994 / 0.994 / 0.993 | K=2 misses all; K=15 passes all |
| Illustrative absorption, R/G/B | 0.975 / 0.843 / 0.817 | 1.000 / 0.998 / 0.994 | K=2 passes red only; K=15 passes all |

Each bake is scored against its matching independent K=64 reference. The
registered power interval is [0.85, 1.18], with spatial-band correlation gates
of 0.80 / 0.85 / 0.85. At K=2, the path omits later internal bounces and its
visibility check does not reject every ray that passes through the dragon, so
its receiver map also lacks the projected zero-power regions seen with K=15
and K=64. Measurements and scoring details are in EVIDENCE §§59, 93 and 95
(`audit/compare_referee.py`, `audit/compare_referee_rgb.py`).

<p align="center">
  <img src="docs/media/dragon_tinted_paper_k2.png" width="48%"
       alt="Cycles scene illustration with the dragon's two-interface caustic bake">
  <img src="docs/media/dragon_tinted_paper_k15.png" width="48%"
       alt="Cycles scene illustration with the dragon's 15-interface caustic bake">
  <br>
  <em>Same Cycles scene and camera, with the corresponding RGB bake injected on
  the receiver. The teal absorption is illustrative, not a measured property of
  the source glass. These are scene renders; the scores above come from receiver
  fields compared with the independent tracer (EVIDENCE §95;
  <code>tools/dragon_addon_beauty.py</code>).</em>
</p>

The clear RGB fields are in
[`docs/data/dragon_transport_rgb.npz`](docs/data/dragon_transport_rgb.npz), and
the separate illustrative absorption fields are in
[`docs/data/dragon_transport_rgb_tinted.npz`](docs/data/dragon_transport_rgb_tinted.npz).
The dragon check covers geometric transport on one mesh and one sun angle. Its
receiver grid does not resolve the heuristic Airy width, so the experiment does
not test the wave correction (EVIDENCE §93; `tools/make_dragon_transport_figure.py`,
`tools/fringe_scale.py`).

## Quickstart

The core C++ solver builds with a compiler and CMake. To rescore the archived
benchmark, use Python with NumPy, Pillow and Mitsuba's EXR reader.

```bash
# Build the solver (8 targets, no external SDKs)
cmake -S . -B build
cmake --build build --config Release

# In a fresh checkout, extract the scored renderer inputs to out/
python -m zipfile -e docs/data/benchmark_inputs.zip .

# Independent geometric trace and three-way quality comparison
python tools/verify_ray_map.py
python tools/spmm_vs_groundtruth.py
```

**Not needed to reproduce the paper:** only the two interactive 3D viewers want MuJoCo
and Filament (~5 GB). They are skipped automatically when absent — `src/physics` guards
its MuJoCo include behind an `if(EXISTS)` test — and `tools/fetch_third_party.sh`
fetches them if you want the viewer. The reference renderers used for comparison
(PBRT-v4, Mitsuba 3, Blender) are external projects expected on `PATH`.

Python side: `numpy` for the analysis tools, plus `scipy` for
`verify_wave_correction.py` and `matplotlib` for the figure scripts.

## How it works

1. **Geometric backbone.** Refract the surface by Snell's law and splat to the receiver,
   with the ray map `H(x)` and its Jacobian `det J`. Efficient wherever the map is
   smooth, divergent where it folds.
2. **Fold locus.** Detect `det J = 0` by thresholding the receiver-binned minimum Jacobian against `0.10 * median(|det J|)` per channel (the shipped benchmark; the synthetic sensitivity study uses the 2nd percentile, calibrated to `\epsilon_0 = 0.0592`) rather than an ungrounded raw intensity quantile.
3. **Band-local Airy replacement.** Inside the band, redistribute the band's *own*
   energy by `|Ai(-s/w)|²` with per-channel width `w ∝ λ^(2/3)`, so fringes stay finite
   and chromatic ordering follows from the profile and the measured index laws rather
   than being added as an effect.

Verified independently of the solver: the shipped `kAiryLUT` intensity table equals $|\Ai|^2$ to **7.7e-08** of peak, while the showcase runtime amplitude formula equals Ai to **8.118e-03** and its square to **1.6e-2**; the canonical cubic-phase fold integral peaks at `X = +1.00` against the analytic
`+1.0188` (the tool's coordinate is `Xc = x/d = −X`, so `Xc = −1.00` against `−1.0188`). The fringe exponent measures **0.652** on a fixed physical grid at 1600 points, 2.2% below the analytic `2/3 = 0.6667` (which the renderer evaluates exactly); the analytic Ai² control on the same grid is 0.669 (0.4% above), a grid scaled by `d(λ)` returns `0.6667` by construction (a coordinate-scaling check), and at `c = 0.001 m` the fixed-grid estimator gives `0.611` (`0.618` at 3200 points) because the finite pupil shifts the broad peak. A closed-form cylinder caustic is reproduced to **0.1 mm**.

The paper's algebra and the Airy backbone are machine-checked: 45 theorems in
Lean 4 + Mathlib (`lean/`), 34 of them cited in the paper, no `sorry`, standard
axioms only (`python tools/check_lean.py`). The Airy cosine integral is proved
convergent; the even power-series solution of `y'' = x y` (not `Ai` itself) is
proved to satisfy the ODE; and the finite-pupil reduction of
Prop. `prop:foldnormal` is exact, with explicit one-sided (`6/T_p²`) and
symmetric (`12/T_p²`, `12/T_p³` in the field) tail bounds. What stays cited:
Whitney's normal form; the identification of `Ai` with the even and odd series
combination and its constants; the cosine-integral ODE and its identification
with the classical `Ai`; the asymptotics and zeros; the Pearcey values; and
every renderer or measurement number (Appendix "Machine-checked results").

The closed-mesh dragon test and its clear-glass and illustrative-absorption
results are summarized in [Glass-dragon internal transport](#glass-dragon-internal-transport).
It checks geometric transport on one mesh and does not exercise the Airy
correction. A separate exact-sphere control misses its one-texel core criterion
by 0.35 texel
at a measured 1.14-texel truth-noise scale (EVIDENCE 56, 92).

<p align="center">
  <img src="docs/media/comparison_ours_vs_cycles.png" width="760"
       alt="Our baked caustic beside Blender Cycles on the identical scene">
</p>

## No exaggerated fringes

The shipped stills bake the fold band at `airy_scale = 1.5 mm` so the fringes
would be visible on screen. That value is exaggerated ($\approx 220\times$) relative to the
heuristic reference width from Eq. 14 for this geometry (not a derived physical fringe prediction; EVIDENCE 86.1) ($d \approx 6.8\,\mu\text{m}$, first zero at $15.8\,\mu\text{m}$).
At the heuristic reference scale on a 1024² raster, fringes are deeply sub-pixel and average into a smooth bright ridge,
so the visible fringes are an operational choice for raster demonstration rather than solar reality.

<p align="center">
  <img src="docs/media/no_exaggeration.png" width="880"
       alt="Heuristic reference width, the same band stretched for visibility, and the difference between them">
</p>

Left: the heuristic reference scale ($d \approx 6.8\,\mu\text{m}$), which is the scale law, not the width used by the shipped stills.
Middle: the band expanded for visibility (`1.5 mm`, $\approx220\times$ the heuristic reference), which is what the stills show; the ripple clips use `0.123 mm` ($18\times$).
Right: the difference.

Worth noticing from the difference panel: exaggeration changes the *fringe structure*
inside the band, not the position or the extent of the caustic — the bright region keeps
the same footprint in both. So an exaggerated render is not "wrong about where the light
goes", it is wrong about the texture inside the fold; at the heuristic reference width that texture
is below the resolution of the bake anyway (the heuristic-reference 5w band is ≈0.1 px at 1024²;
even the 5w band of the 0.123 mm clip is ≈2 px, since `w_c` itself is 0.39 px). That is the
same conclusion the paper reaches from the coherence argument: the fringes are the visible
signature of the correction, not its justification.

## Colour: the caustic, the fringes, and a sun that moves

The fringes are coloured, and the reason is dimensional: the fold band's width goes as
λ^(2/3), so the three channels put their bright edge in three different places. Measured
Airy scales are 1.749 / 1.565 / 1.369 µm, whose ratios are 1.1178 / 1.000 / 0.8748 — the
analytic (λ/550)^(2/3) values to four decimals. The caustic therefore has a coloured edge
even under a colourless source.

<p align="center">
  <img src="docs/media/colour_media_grid.png" width="880"
       alt="20 rendered caustics: 4 glass tints x 5 water tints">
</p>

Twenty rendered caustics — every tinted glass against every tinted water — from the same
real-time baker. The numeric side of this is the **complete 4×5×4 factorial** (glass ×
water × source, 80 combinations) in `docs/data/colour_results.json`, computed from three
traced ray maps: the geometry does not depend on the medium, so each combination is only a
reweighting of rays already traced and the whole sweep is nearly free. Across the 80 the
hue spread is red 20, green 18, yellow 15, blue 14, cyan 11, neutral 2.
The paper shows these computed core colours as swatches. Its separate orbit
panel shows rendered frames at the 1.5 mm operational width (EVIDENCE §90,
`tools/make_colour_figure.py`).

Two findings worth stating plainly, because they are easy to get backwards:

* **The medium and the source are interchangeable for tint.** Both act by multiplying the
  three channels independently, so a blue-tinted water and a cool sun produce a similar
  core colour by different means. Moving the source from solar to 3400 K shifts the core's
  normalised RGB by 0.620, comparable to tinting the glass at all.
* **Neither can move a fringe.** The colour *sequence* across the band only responds to
  λ^(2/3). So a coloured fringe pattern is evidence of the wave correction specifically,
  not of coloured media.

One correction worth recording, because the rendered grid originally contradicted the
table above it. The caustic field was baked as a **purely geometric** quantity —
compression × Airy profile — and the shader then multiplied it by `tp`, the throughput
along the **camera** ray. But the caustic is a *light-side* quantity: its colour is set by
what the sunlight crossed before landing. For the fan thrown clear of the glass the camera
path is pure air, so `tp ≈ 1` and the water could not tint the caustic at all — measured, a
copper water that should remove 90% of the red moved the caustic by 0.2%, and water set to
an opaque 500/m left it unchanged. Glass appeared to work only because some caustic pixels
are seen *through* the glass.

The fix carries the light path into the field: `Hit` now records the metres travelled in
glass and water, each ray is weighted by `exp(−µL)` per channel, and the channel's mean
transmission is restored after the shape normalisation so the three channels stop being
equal. Copper water now takes the caustic from R/G 1.03 to 0.53 — a 194-level change.
`A_c` is a uniform per-channel scalar, so field peak positions, extents and the chromatic
separation are invariant; only intensities move. Confirm with
`tools/caustic_colour_probe.py` and `tools/render_vs_computed_colour.py` (rendered against
computed, tile by tile — the check that would have caught this immediately).

<p align="center">
  <img src="docs/media/colour_sun_orbit.gif" width="880"
       alt="Camera held fixed while the sun is rotated a full turn about the glass">
</p>

With the **camera held fixed** and the sun rotated a full turn about the glass, the caustic
orbits: its centroid traces a circle of 54.2 mm (σ = 0.7 mm) and is thrown on the far side
of the glass from the source. This needed a code change, and the reason is a trap worth
recording — by default the camera follows the caustic's centroid, so rotating the source
makes the frame pan to follow it and **the two motions cancel**; the caustic looks static,
which is the opposite of what is happening. `--cam-fixed` locks the frame.

### Red medium, one variable at a time

The same ripple animation as `ripple_ours.gif` — same camera, same operational Airy
width (0.123 mm, 18× the heuristic reference 6.8 µm), studio rig, and 72 frames.
Only the medium changes. The paper shows frame 36 from each clip
(`tools/make_red_media_figure.py`, EVIDENCE §90).

<p align="center">
  <img src="docs/media/ripple_water_red.gif" width="560" alt="Red water">
</p>
<p align="center">
  <em>red water</em>
</p>
<p align="center">
  <img src="docs/media/ripple_glass_red.gif" width="560" alt="Red glass">
</p>
<p align="center">
  <em>red glass</em>
</p>
<p align="center">
  <img src="docs/media/ripple_both_red.gif" width="560" alt="Red water and red glass">
</p>
<p align="center">
  <em>both</em>
</p>

Coefficients are per-metre Beer–Lambert chosen so each medium transmits roughly
(0.90, 0.15, 0.03) over its real path — about 90 mm of water and 3.5 mm of glass. They are
experiment parameters, not measured materials. Exposure is deliberately **not** re-solved
per clip: the Blender render is the final image, so the red medium genuinely loses light,
and re-normalising each clip would hide exactly that.

Two things that make these work, both of which are easy to miss:

* The colour has to be set **twice**. `--water-abs/--glass-abs` on the bake tints the
  caustic field, which is a light-side quantity; `--water-absorb/--glass-absorb` on the
  Blender side tints the glass and water bodies through a volume shader. Doing only one
  gives you a red object with a neutral caustic, or a red caustic in a clear glass.
* `scene.cycles.volume_bounces` defaults to **0**, and at 0 Cycles *silently ignores* a
  connected volume shader. The absorption is built into the material, never integrated,
  and the medium renders colourless with no warning anywhere in the log. `blender_scene.py`
  now sets it to 8.

Measured in the glass region: R goes 0.978 → 1.000 and B drops 1.000 → 0.955 against the
clear clip. The whole frame stays comparatively cool, which is correct — the studio rig
illuminates the table directly and is not filtered by the medium.

Reproduce with `tools/ripple_colour_gifs.py --case all`.

Reproduce all of it with `tools/colour_study.py` (numbers) and
`tools/colour_experiments.py` (renders); `tools/make_colour_figure.py` builds the figure the
paper uses.

## Blender add-on

The caustic baker ships as a Blender add-on. Instead of letting Cycles path-trace the
caustics — the noisiest thing in a glass render, and worse as the source shrinks — it bakes
the wave-corrected caustic deterministically and injects it into a Cycles material as light.
It can also give the glass and water a **coloured medium**.

**Full instructions: [docs/BLENDER_PLUGIN.md](docs/BLENDER_PLUGIN.md)** — install, every
control, the scene contract, and troubleshooting.

    Edit > Preferences > Add-ons > Install from Disk…  →  blender_addon/caustic_injector.py
    N-panel (3D View sidebar) > Caustic tab

Quick start: set **Target**, then **Bake caustic → Inject into material → render**.

Two things the docs exist mainly to prevent, because both fail *silently*:

* A caustic's colour is set by the path the **light** travelled. The bake is what tints
  it (`Glass absorb` / `Water absorb`); the medium's own body needs a separate volume
  shader (**Tint this object's medium**). Set one and not the other and you get a red
  caustic in a clear glass, or a red glass with a neutral caustic.
* `scene.cycles.volume_bounces` defaults to **0**, and at 0 Cycles ignores a connected
  volume shader entirely — colourless medium, no warning, nothing in the log. The tint
  operator raises it for you; if you wire volumes by hand, set it yourself.

## Repository map

```
src/render/caustic.*          pool-scene caustic field baker (1-D, real-time path)
src/render/airy_lut.*         the 2048-entry Airy profile table (+ generator)
src/app/showcase_main.cpp     the paper's offline estimator + showcase renderer
src/app/bench_main.cpp        bake timing harness
src/app/dump_main|parity_main parity / dump helpers
src/physics/two_medium.*      ORIGIN of the scene: air/water buoyancy (see History)
src/app/viewer_*.cpp          MuJoCo + Filament viewer from that earlier stage
models/, blender_addon/       MJCF scene, Blender caustic injector
tools/                        measurement + verification harnesses  -> tools/README.md
docs/                         paper, evidence, audit, figures, media -> docs/README.md
third_party/                  prebuilt drops, NOT committed (tools/fetch_third_party.sh)
out/                          working artefacts (gitignored); out/probes = superseded
```

Two index files carry the detail: **[`tools/README.md`](tools/README.md)** groups all 60+
harnesses by what they measure, and **[`docs/README.md`](docs/README.md)** indexes the
paper, the evidence log and the media.

`main` is the default branch and holds the current repository line. The source release
is tagged `v1.1.0`; short-lived topic branches are merged into `main` and removed once
their commits are reachable there. The latest Zenodo paper version is `v1.1.0+cgf` and
contains the CGF/Eurographics PDF only.

## Reproducing the results

The paper's own reproduction list is **Section 11**. The core harnesses:

```bash
python tools/verify_ray_map.py            # the independent brute-force ground truth
python tools/verify_wave_correction.py    # Airy profile, fold integral, λ^(2/3)  (needs scipy)
python tools/check_airy_lut.py            # shipped kAiryLUT vs runtime amplitude table
python tools/accuracy_vs_ground_truth.py  # three-way accuracy against that truth
python tools/spmm_vs_groundtruth.py       # SPPM scored on the same axis
python tools/analytic_caustic.py          # closed-form cylinder reference
python tools/energy_audit.py              # post-entry energy ledger (Fresnel/escape/below)
python tools/ensemble_study.py            # robustness across 8 wave phases
python tools/colour_study.py              # caustic + fringe colour, full 80-combination factorial
python tools/colour_experiments.py        # rendered media grid, sun orbit, source sweep
python tools/ablation_profile_control.py  # Airy vs Gaussian vs box profile control
python tools/parameter_sensitivity_study.py # parameter sensitivity sweep (width, threshold, ceiling)
python tools/make_all_figures.py          # all paper figures, in order
python tools/figure_lint.py               # measure every figure against geometry and typography spec
python tools/make_hero.py                 # the comparison animation at the top
python tools/build_paper_pdf.py           # compile the CGF paper
python tools/build_paper_ieee.py          # compile the IEEEtran edition
python tools/check_dual_format.py         # prove both editions share body, abstract, and claims
python tools/check_paper.py               # dangling refs, title page, flattened files
python tools/scan_ai_tells.py             # AI-writing tells in the manuscript
python tools/paper_forensics.py           # stylometry, control corpus, and literature overlap audit
python tools/verify_refs.py               # every citation, against Crossref
```

Every tool derives the repository root from its own `__file__`, so they run from any
working directory.

## Scope & Limitations

One scene, one machine, no laboratory ground truth - this is a **computational
evaluation** and physical-apparatus validation is deliberately out of scope. The shipped field is a **display redistribution, not radiometric**: it integrates to mean 0.271/0.274/0.276 (R/G/B) against the normalised geometric stage, i.e. about 73% of the geometric energy is removed by the Airy replacement, ceiling and display normalisation (EVIDENCE 14.5b, 86.3). The physical
claim is one of *form* (finite fringes, chromatic ordering, no `1/√·` divergence), not
absolute fringe width: for a glass this size the heuristic reference fringes are 6.8 µm wide
(0.0068 mm). The estimated footprint of a 0.53° source is much wider than that
heuristic reference. The measured production costs apply to one geometry family.

Further limits are itemised in **Section 8** of the paper. Two are worth stating here:

- **The correction is defined only for a fold — and the cusp case has now been
  tested.** At a cusp the local phase is quartic and the diffraction pattern is a
  **Pearcey** function rather than an Airy one, and the divergence exponent changes
  with it: a fold's amplitude goes as `|δ|^-1/4`, a cusp's as `|y|^-1/3` (measured
  −0.2434 and −0.3333 against the analytic −1/4 and −1/3). The substitution itself
  transfers cleanly — the corrected field is bounded exactly where the geometric one
  diverges. **The cost does not**: a direct Pearcey evaluation measures ~2.1×10⁴
  slower than an Airy table lookup, and the table route that would make it affordable
  needs roughly 35 minutes to build at 256². The generalisation is mathematically
  available and computationally is not, at least not this way — see
  `tools/pearcey_cusp.py`.
- **Source extent.** The estimated footprint of a 0.53° source at the receiver
  is about 925 µm, roughly 136× the heuristic 6.8 µm width. The displayed fringe
  spacing uses the operational settings. A physical visibility prediction needs
  the local fold strength and the source and detector response (EVIDENCE §86.1).

## History

This repo began as an air/water interaction demo: `src/physics/two_medium.*` implements
the Archimedes force with a centre of buoyancy for MuJoCo (the gap filed as
[google-deepmind/mujoco#3452](https://github.com/google-deepmind/mujoco/issues/3452),
closed unmerged), rendered through Filament. `models/pool.xml` and the `viewer_*` binaries
are that stage, kept because the caustic work grew out of the same scene. The caustics
estimator and the comparison against SPPM/Cycles/Mitsuba — the current work — live in
`src/render/caustic.*` and `src/app/showcase_main.cpp`.

## License

[MIT](LICENSE) for the code, tools and figure scripts. The paper text
(`docs/paper/**`, and the archived draft in `docs/archive/`) is a manuscript intended
for journal submission and is
governed by the venue's terms, not by the MIT grant.

## Citation

The latest Zenodo paper record is `v1.1.0+cgf` and contains the CGF/Eurographics
edition only. To cite this preprint, use the following record.

```bibtex
@misc{chetri2026lumenfold,
  title       = {Wave-Corrected Caustics over Photon Splatting},
  author      = {Chetri, Ankit and Chauhan, Vaishali},
  institution = {Manipal University Jaipur},
  year        = {2026},
  version     = {v1.1.0+cgf},
  doi         = {10.5281/zenodo.25539671},
  note        = {ORCID: 0009-0004-2672-3503, 0000-0003-0549-4727},
  url         = {https://doi.org/10.5281/zenodo.25539671}
}
```
