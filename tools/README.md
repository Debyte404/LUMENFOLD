# tools/ — measurement, verification, references, production

Every number in the paper comes from one of these. Nothing here is a build step; the
C++ binaries are built by CMake (see the root README).

Two Python interpreters are in play, because the dependencies differ:

| Interpreter | Has | Used for |
|---|---|---|
| system Python 3.12 | `matplotlib`, `scipy`, `numpy`, `Pillow`, `markdown_it` | figures, Airy verification, everything that plots |
| `third_party/luxvenv` | `mitsuba` (EXR reading), `pyluxcore` | PBRT/Mitsuba EXR handling, the archived LuxCore probes |

## Independent instruments — the ground truths

These share no code with the estimator, which is the point.

| Tool | Purpose |
|---|---|
| `verify_ray_map.py` | **Primary ground truth.** 810 k explicit rays, no parametrisation, no Jacobian, no renormalisation — the hit density *is* the caustic. Also the importable module the other comparison tools build on. |
| `analytic_caustic.py` | Closed-form caustic of a solid refracting cylinder: every step exact Snell, fold found by bisection. Reproduced to 0.1 mm. |
| `verify_wave_correction.py` | Showcase runtime amplitude formula vs `scipy.special.airy`; the canonical cubic-phase fold integral; the λ^(2/3) exponent (weak fold printed at 1600 and 3200 points). Needs scipy. |
| `check_airy_lut.py` | Parses the shipped `kAiryLUT` (`src/render/airy_lut.hpp`) and prints its error against `\|Ai\|²`, the first local minimum, and the interpolation error; separately prints the runtime amplitude and squared errors. |
| `energy_audit.py` | Post-entry power vs landing, split into Fresnel / escape; the bottom is in contact, so early receiver-plane rays are table flux. The non-circular replacement for the withdrawn flux claim. |
| `ensemble_study.py` | Agreement across 8 wave phases, to show the single-phase numbers are representative. |

## Comparisons against the estimator

| Tool | Purpose |
|---|---|
| `accuracy_vs_ground_truth.py` | Three-way accuracy: ours vs Cycles vs the brute-force truth, tiled. Its coverage line uses an asymmetric top-5% mask (withdrawn, EVIDENCE 61); use `breadth_study.py`. |
| `band_norm_eval.py`, `test_band_norm.py` | Band-normalisation candidates behind `showcase --band-norm shipped\|U\|N` (`--dump-gain` for storage headroom), scored against the brute-force truth by pre-registered criteria; the test checks that the default stays byte-identical and that U conserves band flux. EVIDENCE 62 (both candidates MISS). |
| `flux_weight_eval.py` | `showcase --splat-weight flux` (cos(theta_in) per wall sample, no 1/\|J\|) scored against the truth: raw estimator vs jac, and the pipeline with the shipped and U bands. EVIDENCE 63. |
| `check_lean.py` | Builds `lean/` (Lean 4 + Mathlib), rejects `sorry`/`admit`/`axiom`, prints `#print axioms` for all 45 theorems (34 cited in the paper), and fails if a theorem the paper cites via `\leanref{}` is missing. Audit C13. EVIDENCE 65-83. |
| `flux_u_float_remeasure.py` | flux + U and shipped scored from unclipped float dumps (`showcase --dump-float x.npy`: float32 (N, N, 3), row 0 = +Y). EVIDENCE 64. |
| `breadth_study.py` | Half-power and 80%-power areas, threshold and equal-area core coverage, and peak plateau. Equal-area coverage uses fractional weights for cutoff ties. `--cycles` scores the linearized Cycles differential on the same grid as the reference. `--bake` repeats the pipeline ablation (EVIDENCE §§61, 83, 87–88). |
| `spmm_vs_groundtruth.py` | SPPM scored on the same axis, with the sign convention stated. `--figure-data` rewrites the quality arrays in `docs/data/figure_data.json`. |
| `metric_parity_check.py` | Scores all methods under both estimator conventions and reports where the ordering flips — this is what caught the false `r = 0.40` for SPPM. |
| `fold_diag.py` | Fold-locus convergence: analytic `\|det J\|` vs the intensity percentile. |
| `band_flux_test.py` | Flux ablation: post-clamp global rescale vs band-local. |
| `tail_study.py` | Tail/boundedness statistics of the fold against a 6× tail threshold (band-local display bound 1.35×). |
| `parity_cpp_vs_py.py`, `parity_cpp.py` | C++/Python port agreement, and parallel-vs-serial agreement. |
| `fringe_scale.py` | Heuristic fringe reference width at the fold versus the width the renderer draws (EVIDENCE 86.1). |
| `dispersion_scale.py` | How wide the Airy band must be before dispersion is visible at all. |
| `physical_predictions.py` | Prints the falsifiable predictions from a bake, in camera-independent units. |
| `verify_against_photo.py` | Measures those same quantities from a photograph. **Appendix only** — see `docs/PHYSICAL_TEST.md`. |
| `clip_flicker.py` | Temporal flicker of the clips, caustic region vs control region. |
| `pearcey_cusp.py` | Higher-order cusp catastrophe evaluation via the Pearcey integral ($O(N^4)$ comparison vs Airy table, measuring $-0.3333$ divergence exponent vs analytic $-1/3$). |
| `airy_facts.py` | Numeric verification of Airy Ai function zeros, peak values, and asymptotic decay rates. |
| `ablation_profile_control.py` | Profile control ablation: Airy vs Gaussian vs box profile with identical band flux and width. |
| `parameter_sensitivity_study.py` | Sensitivity sweep over fold detection threshold, band width scale, and display ceiling (not a gain). |

## Reference renderers

| Tool | Purpose |
|---|---|
| `pbrt_reference.py` | Generate and run the PBRT-v4 SPPM scene (measured etas by default). |
| `dispersion_pbrt.py` | Per-channel SPPM dispersion, centroids and edges. |
| `compare_pbrt.py` | PBRT vs our field, tiled correlation, with the documented X-mirror correction. |
| `pbrt_comparison_figure.py` | The PBRT / ours / overlay figure. |
| `mitsuba_reference.py` | Mitsuba 3 spectral render, using its own measured index data. |
| `blender_scene.py` | The Blender/Cycles scene that imports the baked field as an emission texture. |
| `studio.py` | The studio lighting rig and surface detail for that scene. |
| `audit_cycles_settings.py` | Dump the live Cycles configuration (imported by `blender_scene.py`). |
| `realistic_showdown.py` | Our injection vs Cycles' own caustics: RMSE table plus the hero stills. |
| `caustic_vs_cycles.py`, `hard_caustic_ab.py` | Caustic-noise A/B, including the hard small-source regime. |
| `caustic_field_validation.py` | The baked field vs Cycles' caustics-on-minus-off differential. |
| `compare_to_reference.py` | Photograph statistics (mean, percentiles, warmth, detail) for a render. |
| `export_scene_obj.py` | Export the scene geometry for Mitsuba and PBRT (identical vertices); `--wave-t` for a per-phase animation. |
| `airy_scale_sweep.py` | Choose `airy_scale` by measurement against a path-traced caustic. |
| `test_addon.py` | Headless test of the Blender caustic-injector add-on. |

## Production, figures, paper

| Tool | Purpose |
|---|---|
| `production_renders.py` | The deliverable stills and clips (`--combined-only`, `--cycles-clips`). |
| `ripple_gifs.py` | The three ripple GIFs, one camera; our row uses the operational 0.123 mm Airy width (18× heuristic reference), the Cycles/SPPM rows are geometric references (`--validate` for frame 0 only, `--encode-only`). |
| `make_no_exaggeration_figure.py` | Heuristic reference width (6.8 µm) vs the ~220× exaggeration, side by side, for the README. |
| `make_paper_figures_pdf.py` | The paper's figures as vector PDF (incl. Fig. 1 as a to-scale technical drawing) with alpha flattened. |
| `build_paper_pdf.py` | Compile the CGF paper with tectonic or pdflatex and report the page count. |
| `build_paper_ieee.py` | Compile the IEEEtran edition and fail on engine errors or overfull boxes. |
| `check_dual_format.py` | Prove the CGF and IEEE editions share the same body, abstract, and canonical claim values. |
| `check_paper.py` | Dangling \ref targets, uncited bibliography entries, missing citations. |
| `scan_ai_tells.py` | AI-writing tells in the manuscript (strips LaTeX comments first; the naive version over-counted em dashes 20x). |
| `verify_refs.py` | Resolves the exact DOIs in the current shared bibliography and caches their returned metadata. `verify_refs2.py` records the older title-search approach. |
| `airy_honesty_sweep.py` | What narrowing the Airy band to the operational clip width (0.123 mm, 18× the heuristic reference 6.8 µm) costs (fringe colour vs aliasing). |
| `colour_study.py` | Caustic + fringe colour over the full 4x5x4 factorial, from the traced ray map (3 traces serve all 80 combinations). |
| `colour_experiments.py` | The rendered visual proof: medium grid, fixed-camera sun orbit (needs `--cam-fixed`), source sweep as a palindrome. `--mode verify` proves the az/el flags reproduce the default bit-exactly. |
| `make_colour_figure.py` | Figure asset 11: one-dimensional profiles and hue strips, the geometric core-colour factorial, and the fixed-camera orbit renders. Only the orbit panel uses the 1.5 mm display width (EVIDENCE §90). |
| `addon_bringup.py` | Loads the Blender add-on headless and exercises the coloured-medium path: node built, node LINKED, `volume_bounces` raised off its default 0. A built-but-unlinked node and a linked-but-unintegrated volume both render as nothing, silently — so those two assertions are the point. |
| `ripple_colour_gifs.py` | The ripple clip through red water, red glass, and both. Sets the medium in BOTH the bake and the Blender volume; needed `volume_bounces`, which Cycles defaults to 0, silently ignoring the volume shader. |
| `caustic_colour_probe.py` | Where the caustic's colour actually responds to the medium. Ranks by response, not by brightness — a tinted caustic is DIMMER, so luminance-ranking samples the pixels the tint moved least. |
| `render_vs_computed_colour.py` | Rendered against computed colour, tile by tile. The check that would have caught the missing light-path absorption at the start. |
| `frame_test2.py` | Chooses the GIF camera by measuring the caustic's margin with a differential mask. |
| `cam_projection_check.py` | Proves the Blender and PBRT cameras agree, analytically, point by point. |
| `fix_spmm_exposure.py`, `tune_spmm_scale.py` | Calibrate the SPMM clip's exposure to the Blender one. |
| `make_comparison_figure.py` | The photograph / ours / Cycles comparison figure. |
| `airy_caustic.py` | Python reference baker for the pool scene, and its comparison image. |
| `efficiency_study.py` | Historical synthetic study with an intensity-percentile detector and a 1024² reference. |
| `tail_study.py` | Produces the paper's sample-count RMSE and tail statistics against the internal 2048² synthetic reference (EVIDENCE §88). |
| `gen_lut.py` | Regenerate the Airy LUT header from its `.npz` source. |
| `make_hero.py` | 3-way animated hero comparison (ours vs Cycles vs SPPM) for repository and documentation. |
| `make_all_figures.py` | Runs all figure producers in sequence and gates on `figure_lint.py`. |

## Manuscript QA, forensics, and compilation

| Tool | Purpose |
|---|---|
| `paper_forensics.py` | Pattern scan, stylometry vs control, internal duplication, and literature/self-plagiarism checks. |
| `control_corpus.py` | Builds the 156-abstract human control corpus from Crossref and OpenAlex. |
| `make_detector_sample.py` | Strips LaTeX markup to emit clean plain text for AI detector input. |
| `make_detector_pdf.py` | Generates a paginated text-only PDF for file-based detection tools. |
| `paper_qa.py` | Verifies placed raster DPI (≥300), vertical whitespace bands, and bibliography citation syntax. |
| `figure_lint.py` | Measures every figure against type size, margins, font face, and dimensions. |
| `figure_colour_audit.py` | Audits figure colours against the unified palette spec. |
| `figure_greyscale_check.py` | Verifies figure contrast and readability in black and white. |
| `figure_overlap_check.py` | Bounding-box overlap and occlusion diagnostics for figures. |
| `check_text_overlap.py` | Ink collision detection for labels and text elements. |
| `check_layout.py` | Margin intrusions and page budget consistency check. |
| `find_overfull.py` | Scans TeX logs for overfull `\hbox` and `\vbox` warnings. |
| `check_control_chars.py` | Checks manuscript sources for invisible control characters or rogue unicode. |
| `gif_flicker_audit.py` | Measures frame-to-frame luminance variance across animated GIFs. |
| `pdftex_bringup.py` | MiKTeX environment verification and package installation automation. |
| `insert_paper_figures.py` | Helper script migrating figures into LaTeX section templates. |

## archive/

Superseded harnesses, kept because they produced documented findings and because two of
them are cited in `docs/EVIDENCE.md`. Nothing live imports them.

| Tool | Why it is here |
|---|---|
| `luxcore/{probe_lux,probe_lux2,lux_photon_caustic,lux_debug_view}.py` | The LuxCore PhotonGI attempt — never produced a caustic here. Documented as a **negative result** in EVIDENCE §11.3. |
| `repro_3452.py`, `two_medium_demo.py` | The MuJoCo air/water physics demos from this repo's earlier stage (see the History section of the root README). |
| `dispersion_analytic.py` | Superseded by the dispersion work in EVIDENCE §20. |
| `edt_debug.py`, `probe_blender.py`, `where_diff.py`, `mid_diff.py`, `bisect_parity.py`, `compare_caustic_maps.py`, `showdown_common_mask.py`, `validate_field_vs_cycles.py` | One-off diagnostic inquests, each superseded once its question was answered. |
| `make_paper_figures.py` | Regenerated the 9 raster figures in `docs/archive/figures/`. Replaced by `make_paper_figures_pdf.py`, which emits the vector PDFs the paper actually uses. |
| `build_paper_html.py` | Rendered the markdown draft (`docs/archive/PAPER.md`) to a printable web page. The LaTeX build replaced it as the typeset artefact. |

## Note on layout

Tools are deliberately **flat** rather than grouped into subpackages: several import
their siblings by inserting their own directory on `sys.path`, so moving a module would
silently break the harnesses that reproduce the paper's numbers. The only exception is
`archive/`, whose members were verified first — they either import nothing local, or
hardcode the tools path, or move as a self-contained cluster.

## The figure system

Figures are not written ad hoc. They are produced against a spec and then measured
against it, and the measurement gates the build.

    tools/paper_figs/style.py      the house style: typography, geometry, strokes,
                                   and save() guarantees
    tools/paper_figs/palette.py    one meaning, one colour -- channels, methods,
                                   media, sources
    tools/figure_lint.py           measures every figure and fails if one is off spec
    tools/make_all_figures.py      runs all producers in order, then lints

Producers (one writer per figure -- never two tools to the same file):

    make_paper_figures_pdf.py   figs 2, 4, 5, 6, 7, 8, 9, 10
    make_fig1_scene.py          fig 1   (flat-surface ray section and independent rippled receiver trace)
    fix_fig3_airy.py            fig 3   (signed Airy profile and exact cumulative intensity)
    make_colour_figure.py       fig 11  (colour: channels, medium, sun)
    make_red_media_figure.py    fig 12  (tinted-medium renders)
    make_dragon_transport_figure.py fig 13 (dragon renders and measured receiver fields)

### What the lint checks, and why each one exists

| check | why |
|---|---|
| serif font family | matplotlib substitutes DejaVu Serif silently when Times is absent, and figures stop matching the text face |
| body text at or above 6pt, scripts at or above 4.5pt | a 7pt axis once produced 4.9pt superscripts |
| no colliding text | two labels sharing ink; fig2's colorbar label printed through the next panel's axis label |
| no text outside the canvas | a rotated ylabel's bearing sat at x = -1.1pt |
| raster at or above 300 dpi | one panel embedded at 98 dpi |
| no /SMask and no non-opaque alpha | the venue forbids transparent figure content |
| width equals the \includegraphics width | otherwise LaTeX rescales the figure and its type size and dpi are not what the source says |
| geometry constants match the compiled paper | both sides could otherwise share the same wrong constant |

### The width contract

Every figure is authored at EXACTLY the width the paper includes it at -- 177.1 mm for
`width=\textwidth`, 84.4 mm for `width=\linewidth` -- and `style.save(width_mm=...)`
raises if the produced page differs. Those two numbers are measured from the compiled
paper, not assumed from the class.

Previously every figure was saved with a tight bounding box, which CROPPED it: a figure
asked for at 174 mm came out at 142 mm and LaTeX scaled it back, so the type size and
raster dpi on the page were not the values in the source, and no two figures agreed.

### Adding a figure

    from paper_figs import palette, style
    style.apply()
    fig, ax = style.new_fig(style.COL_MM, 60)
    ...
    style.fit(fig)
    style.save(fig, path, width_mm=style.COL_MM)

Then run `python tools/make_all_figures.py`; if the lint fails, fix the figure rather
than the check.

## Choosing a camera by measurement

`tools/camera_sweep.py` and `tools/camera_refine.py` pick the rotating-source camera.
The orbit has a FIXED camera and a rotating sun, so the caustic travels right round the
glass and the WORST sun position is the one that matters: a camera that looks fine at
0 degrees but hides the caustic behind the glass at 180 degrees gives an animation that
appears to break part way through.

The metric is calibrated against real frames, not guessed. Measured on a render, the
table surface sits at L = 124-144 and the caustic at L = 200-243, so the caustic
isolates cleanly at `med + 0.6*(P99.9 - med)`. Score is the worst-case caustic area over
a full revolution, with "not cropped" as a HARD constraint -- a rotation that loses its
subject is worse than one that shows it smaller.

    python tools/camera_sweep.py     # azimuth x elevation x zoom, 8 sun positions
    python tools/camera_refine.py    # narrow the band around the best result

The renderer exposes `--eye-az / --eye-el / --eye-zoom`; `-120 / 26 / 1.0` reproduces the
original hardcoded direction `(-0.45, -0.78, 0.44)` bit-identically.

## Exaggeration must be labelled

The renderer's default Airy scale is 0.0015 m; the heuristic reference width for this geometry
at 550 nm is $\approx 6.8\,\mu\text{m}$ (from Eq. 14), so the visual default draws fringes **$\approx 220\times$ wider than the heuristic reference**.
That is deliberate (the heuristic reference fringe is deeply sub-pixel at standard rasters and would not be
visible) but it must be STATED wherever it is shown, or a reader measures a fringe and
assumes physical reality.

`colour_experiments.AIRY_FACTOR` derives the number dynamically from the two lengths, so it cannot
go stale. Panels (c) and (d) of Figure 11 state it in their titles and caption ($\approx 220\times$);
panels (a) and (b) are computed from the canonical wave integral at micro-scale, and the caption
supplies the micro-scale explanation. The shipped ripple clips use 0.123 mm, which is **18×** the
heuristic reference width 6.8 µm — an
earlier operational width, still sub-pixel at the delivered raster, and labelled as such rather than
called physical.

## Complex geometry: the glass dragon

The dragon rig is separate from the tumbler measurements. Its closed-mesh
transport checks appear in the verification section and in EVIDENCE §§59, 92,
and 93.

| Tool | Purpose |
|---|---|
| `dragon_glass_setup.py` | Convert `models/dragon.blend` to a closed glass volume with one sun and two cameras. |
| `dragon_export.py` | Export the shared OBJ and `receiver.json`; `--dump-camera` also writes `cam_beauty.json` (camera matrix, lens, and the dragon world bbox). The OBJ is written with `up_axis='Z'` so every engine gets Blender's world coordinates. |
| `dragon_trace.py` | Independent triangle-mesh tracer: the referee. |
| `dragon_suite.py` | Engine runners and the append-only CSV. `--check` covers the metric and the FOV conversions. |
| `dragon_addon_beauty.py` | Reproducible addon bake, inject and Cycles render. `--field-out` saves the raw physical linear bake; `--ref-frame` uses the referee NPZ's receiver window and verifies world-space vertices and faces against that export. `--glass-absorb` applies matching per-channel Beer-Lambert absorption to the bake and the Cycles volume shader. Writes a JSON settings and mesh sidecar. The clear RGB run uses zero absorption; the separate illustrative tinted run is recorded in EVIDENCE §95. |
| `check_dragon_framing.py` | Reconstructs the Cycles, PBRT and Mitsuba cameras from their own scene files, projects the dragon bbox, and fails unless all three agree and the OBJ pose matches the blend world bbox. |
| `check_card_transport.py` | Proves the light-card injection transports a field: a 2x2 diffuse plate under a card carrying a synthetic 0.25/0.05 field must read exactly that, and a camera render with the plate hidden must be black. Catches UV-folding and albedo-scale regressions. |
| `check_directional.py` | Proves the directional injection term: Lambertian receiver (spec 0) with directional ON reads 0.2500/0.0500 for a 0.25/0.05 field; a polished plate (rough 0.05, F0 0.04) peaks ~7000x over its far field at the mirror direction while the specular-0 control stays 1.008. |
| `dragon_addon_beauty.py` flags `--directional`, `--table-rough` | `--directional` turns on the GGX sun-direction response in the SURFACE injection; `--table-rough` overrides the receiver roughness (polished-table rig, recorded in the metrics sidecar). |
| `make_dragon_beauty_figure.py` | The four-engine figure; refuses a non-16:9 panel instead of squashing it. |
| `make_dragon_transport_figure.py` | Figure 13 pairs the illustrative tinted RGB scene renders with false-colour maps of total RGB radiance from the 2-interface bake, 15-interface bake and matched 64-interface reference. The receiver maps share coordinates and one square-root scale. Rebuild through `make_all_figures.py`; inputs and mapping are documented in EVIDENCE §95. |
| `dragon_addon_beauty.py` flag `--max-interfaces` | Glass interfaces per light path. The default 2 reproduces the earlier renders; 15 is the addon's default since EVIDENCE 59 (internal bounces, re-entry, occlusion; BVHTREE only). |

### Referee and audit (`audit/`)

| script | what it does |
|---|---|
| `referee_dragon.py` | Independent mesh tracer (shares only `mathutils.bvhtree`). `--max-interfaces K` samples the full Fresnel tree; `--absorb-rgb` applies per-channel Beer-Lambert path attenuation; `--seed`, `--npz`, `--out`. |
| `compare_referee.py` | Bake vs referee on one frame: energy and band correlations against the pre-registered thresholds. `--max-interfaces`, `--no-sun-jitter`, `--seed`, `--blend`, `--npz`, `--out-name` (only `compare.json` is the C11 verdict). |
| `compare_referee_rgb.py` | Scores R/G/B at 650/550/450 nm separately against the RGB K=64 reference. It checks matched absorption, receiver frame and mesh before reporting energy and three spatial bands. |
| `package_dragon_rgb.py` | Packages matched raw RGB bake fields, converted reference radiance and comparison metrics. `--tag` and `--out` select the clear or tinted run; Figure 13 uses `docs/data/dragon_transport_rgb_tinted.npz`. |
| `referee_cores.py` | Brightest-texel world positions and band-shift search for a referee run. |
| `sphere_truth.py` | Mesh-free exact glass-sphere tracer (numpy only); `--max-interfaces` for the bounce study. |
| `compare_sphere.py`, `compare_sphere_ceiling.py` | Sphere scoring: fixed thresholds (EVIDENCE 55), and against the exact tracer's own noise ceiling (EVIDENCE 56). |
| `time_sun_modes.py`, `time_interfaces.py` | Operator timing behind the sun-model and bounce-depth defaults (EVIDENCE 57, 59). |
| `run_audit.py` | Fresh audit. C11 requires a multi-bounce referee verdict; C12 checks both refraction routines against closed-form Snell. |

`quality_bootstrap.py` reports 95% tile-bootstrap intervals for the three-way quality table (reuses `spmm_vs_groundtruth.py` preprocessing).
