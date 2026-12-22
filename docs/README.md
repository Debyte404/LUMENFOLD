# docs/ — the written record

The paper, the measurement record behind it, and the presentation media. Nothing here
is asserted without a measurement; currency is stated per file.

## Current

| File | What it is |
|---|---|
| [`paper/main.pdf`](paper/main.pdf) | **The paper.** Typeset in Computer Graphics Forum's own class (`egpubl.cls`, Eurographics): kinematics, how computer graphics builds caustics, the current solvers, the method, results, verification, limits, discussion, appendices. Source in `paper/`. Compile with `tools/build_paper_pdf.py`. |
| [`paper-ieee/`](paper-ieee/) | IEEEtran two-column edition. Shares every body section with `paper/`; only the preamble and frontmatter differ. Built by `tools/build_paper_ieee.py`. |
| [`CLAIMS.md`](CLAIMS.md) | Canonical quantitative claims and their evidence sections; read by `tools/check_dual_format.py`. |
| [`EVIDENCE.md`](EVIDENCE.md) | **The measurement record.** Start at **§0 "Results that survived"** for the current position, then the chronological log: every number in the paper with its provenance, including the negative results, the estimator traps that manufactured false conclusions, and the defects found after publication-grade checks had passed. Sections `14.5a`–`14.5r` are the colour, colour-rendering and add-on findings. |
| [`CRITIQUE.md`](CRITIQUE.md) | Adversarial audit of our own claims: which survived, which were inflated, which were vacuous. Carries the active falsifier list. |
| [`BLENDER_PLUGIN.md`](BLENDER_PLUGIN.md) | The Blender caustic-injector add-on: install, every control, both node graphs, the silent-failure traps, the scene contract, and troubleshooting. |
| [`PHYSICAL_TEST.md`](PHYSICAL_TEST.md) | How the physical questions *would* be settled with apparatus: protocol, falsifiable predictions, what a photograph cannot settle. **Optional appendix — out of scope for this work**, not cited as evidence. |

## Directories

| Path | Contents |
|---|---|
| `paper/` | The CGF LaTeX source: `main.tex`, `sections/`, `refs.bib`, `egpubl.cls` and the vector figures in `paper/figures/`. |
| [`data/benchmark_inputs.zip`](data/benchmark_inputs.zip) | The scored bake and Cycles and SPPM images, plus the PBRT shape scenes and meshes. In a fresh checkout, run `python -m zipfile -e docs/data/benchmark_inputs.zip .` to populate `out/` for the three-way quality, bootstrap, and coverage scripts. The scripts use NumPy and Pillow, and the three-way and bootstrap tools use Mitsuba to read EXR files (EVIDENCE §88). |
| `media/` | Presentation media. The ripple animation three ways — **`ripple_{ours,cycles,spmm}.gif`**, one verified camera — where our clip uses the operational 0.123 mm fringe width (18× the heuristic reference width 6.8 µm; EVIDENCE 14.5f) and the Cycles/SPPM rows are geometric references with no Airy band width. The PBRT table exposure is calibrated to the 75th percentile of the Blender bake clip (EVIDENCE §§14.5f, 90). Plus **`hero_comparison.gif`/`.png`**, **`no_exaggeration.png`**, and the colour set: **`colour_media_grid.png`** (20 rendered caustics, 4 glass × 5 water), **`colour_sun_orbit.gif`** (camera fixed, sun rotated a full turn), and **`ripple_{water,glass,both}_red.gif`** (one medium variable at a time). |
| `data/` | Machine-readable artefacts: the baked caustic field (`caustic_wave.npy`), the efficiency study results, **`colour_results.json`** (the full 4×5×4 glass × water × source factorial — 80 caustic cases, 15 fringe cases), **`figure_data.json`** (archived quality and edge data), **`control_corpus.json`** (156 pre-2020 human control abstracts for stylometry and overlap baselines), and **`detector_results.json`** (chunked AI detector evaluations). |
| `archive/` | Superseded material, kept for the record rather than deleted: `PAPER.md` and `PAPER_PLAN.md` (the markdown draft of the manuscript, and its planning document — both replaced by `paper/main.tex`) and `figures/` (the earlier raster figures, replaced by the vector PDFs in `paper/figures/`). |

The generated `docs/PAPER.html` was removed rather than archived: it was a 2.1 MB
by-product of `PAPER.md`, rebuildable from the archived source by
`tools/archive/build_paper_html.py`.

## Where the numbers come from

Nothing in the paper is asserted without a measurement behind it. The independent
instruments, none of which share code with the estimator:

- **brute-force geometric trace** — 810 k explicit rays, no parametrisation, no
  Jacobian, no renormalisation (`tools/verify_ray_map.py`). The primary geometric reference.
- **closed-form cylinder** — exact Snell, fold found by bisection to machine precision
  (`tools/analytic_caustic.py`).
- **PBRT-v4 SPPM** — the reference conforming caustic solver
  (`tools/pbrt_reference.py`, `tools/spmm_vs_groundtruth.py`).
- **separately written mesh tracer** - for the add-on's closed-mesh bake path
  only: full Fresnel tree to 64 interfaces on one glass dragon. In the
  achromatic run, the 15-interface bake gives energy 0.994 and r = 0.958 / 0.993
  / 0.997 at 11.5 / 23.1 / 46.1 mm (EVIDENCE 59). The matched RGB run uses clear
  BK7 dispersion at 650/550/450 nm: K=15 passes in all channels, while K=2
  misses all three (EVIDENCE 93, `audit/compare_referee_rgb.py`). This is a
  simulation-against-simulation geometric check on one mesh. Figure 13 adds a
  separate illustrative teal-absorption medium with per-path Beer-Lambert
  attenuation and a matched K=64 RGB reference (EVIDENCE 95). These coefficients
  are visualization assumptions, not measurements of the clear glass in the
  source asset. The [clear RGB fields](data/dragon_transport_rgb.npz) and
  [tinted fields](data/dragon_transport_rgb_tinted.npz) remain separate. The
  exact-sphere control misses its one-texel core criterion
  by 0.35 texel at a 1.14-texel measured truth-noise scale (EVIDENCE 56, 92).
- **Mitsuba 3 spectral** — independent measured index data for the dispersion order
  (`tools/mitsuba_reference.py`).
- **Blender Cycles** — path-traced comparison, with its configuration audited and
  corrected before any claim was made (`tools/blender_scene.py`).

Two estimator conventions are documented because each one manufactured a false
conclusion before being caught (EVIDENCE §14.5e): the sign convention for a
differential caustic, and the tile-size-vs-tile-count naming collision.

The splat-budget figure uses `tools/tail_study.py` and a synthetic reference
from the same model family. The current renderer scores are in EVIDENCE §§87–88,
including the equal-area core coverage and the mixed flat-profile ablation.

The revised figures use a separate axial ray section and receiver plan,
marked measurement slices, and the same field preprocessing and tile
intervals as the primary benchmark (EVIDENCE §89).

The [final figure audit](EVIDENCE.md#90-final-caption-and-asset-audit-2026-12-22)
lists all 12 assets, their generators and evidence. The colour panel separates
computed swatches from rendered orbit frames. The comparison and tinted-media
panels identify their frame selections from the archived clips.
