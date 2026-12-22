# RGB glass dragon bake and render

## Goal

Replace the achromatic dragon scene illustrations with a physically grounded
RGB caustic render and a matched RGB reference comparison, while preserving the
existing scalar 2/15/64 result as its own measurement.

## Material inspection

Blender 5.3.0 inspection of `models/dragon_glass.blend` and
`out/dragon_clean.blend` found that the dragon's transmissive material has
white Base Color, Transmission Weight 1, IOR 1.525, roughness 0, and no linked
Volume Absorption node. The blue non-transmissive material is not assigned to
the dragon mesh. Therefore the supported first RGB result is clear-glass
dispersion with zero absorption; a teal absorption coefficient is not present
in the scene and will not be guessed. The top-row colour currently visible in
the scene render is reflected environment light, not material absorption.

## Pre-registered method and pass criterion

- Use the dragon mesh, receiver, sun and frame from the existing §59 setup.
- Trace R/G/B representative bands at 650/550/450 nm using the repository's
  BK7-anchored per-channel IOR model. Use equal source energy per channel and
  zero Beer-Lambert absorption, matching the inspected material.
- Produce K=2 and K=15 addon bakes and an independently implemented K=64
  reference on the same 512² receiver and sun sampling budget. Keep the
  independent reference free of imports from the addon or `mesh_caustic`.
- Check K=64 convergence separately per channel: power at interfaces 33–64
  must be below 1% of that channel's total. If any channel misses, state the
  residual and do not call that channel converged.
- Score each bake/channel against its same-channel reference with the existing
  pre-registered energy interval [0.85, 1.18] and spatial-band correlations
  r >= 0.80 / 0.85 / 0.85 at 11.5 / 23.1 / 46.1 mm. K=15 passes only if every
  channel passes all four gates. K=2 is a control; retain any misses.
- Keep a common linear exposure and a common channel mapping for both bake
  depths. No independent per-panel or per-channel normalization, invented tint,
  denoising of the measured fields, or post-hoc tuning to improve the verdict.
- If the RGB comparison passes, show the actual RGB maps and a matched Cycles
  scene illustration. If it fails, report the failure and keep the current
  figure's achromatic illustration labelled as such.

## Deliverables

1. Extend the independent referee to emit per-channel fields and convergence
   statistics without calling addon transport code.
2. Add a reproducible driver for RGB bake, inject and render, plus saved arrays
   and settings sidecars.
3. Add per-channel metrics, a compact comparison table and the RGB render to
   both manuscript editions. The body is shared, and both PDFs must be rebuilt.
4. Append the measured result to `docs/EVIDENCE.md`; update the README, docs
   README, critique and tools README wherever they repeat changed claims.
5. Run the project verification gates, independent audit, dual-format check,
   and inspect the rendered figure/table pages in both PDFs.

## Open limitation

The scene does not specify teal volumetric absorption. If a coloured-medium
render is required in addition to dispersion colour, record a user-provided or
measured absorption coefficient and pre-register a separate experiment before
using that tint in evidence.

## Execution note: receiver-frame alignment

The first exploratory K=2 render covered the Blender receiver's full UV extent,
whereas the referee uses the fixed 1.48 m square window from the exported
dragon setup. Its direct comparison returned an energy ratio near 0.02 and
correlations near zero, so that run is rejected as a frame mismatch and is not
evidence. The driver now accepts `--ref-frame` to bake and inject on the exact
exported window, and the RGB comparer refuses a bake whose recorded frame does
not match the referee. A 128² K=15 smoke run confirmed the frame and UV mapping;
the registered 512² full-budget runs are being repeated on that matched window.

The first full run also used the 34,938-triangle mesh in
`models/dragon_glass.blend`, but the existing reference was exported from the
87,130-triangle `out/dragon_clean.blend`. Those comparisons and renders are
rejected. The full runs now name `out/dragon_clean.blend` explicitly; the driver
records its evaluated triangle count and the RGB comparer requires it to equal
the reference export before scoring. An 87,130-triangle smoke run confirmed the
correct scene, receiver window and UV placement.

The reference driver also transforms the evaluated dragon vertices and normals
from object space to world space before tracing. The beauty driver initially
missed that step. It now applies the same transform and, when `--ref-frame` is
used, checks the world-space vertex coordinates and triangle indices against
the referee NPZ. The 128² smoke check reports an exact face match and zero
maximum vertex difference; full RGB bakes are being repeated once more with
this geometry guard enabled.

## Completion (2026-12-22)

The full K=2 and K=15 RGB bakes and independent K=64 reference completed with
the registered 512² receiver and 16,777,216 ray origins per channel. Both bake
metrics confirm the exact 87,130-triangle mesh, identical face indices, zero
maximum world-space vertex difference, and matching receiver frame. K=64 tails
after interface 32 were 0.01354%, 0.01536%, and 0.01608% for R/G/B, all below
the 1% convergence limit. K=2 missed every channel; K=15 passed every channel.
Final field and comparison data are in `docs/data/dragon_transport_rgb.npz`.
The generated Figure 13 and both editions include the RGB scene illustrations,
the three receiver maps, and the achromatic and RGB comparison rows. Rendered
RGB colour is supported by dispersion and receiver albedo; no absorption tint
was added because the inspected material has no absorption node. Both PDFs were
rebuilt (CGF 29 pages, IEEE 30, zero overfull boxes); Figure 13 is page 23 in
both, and Table 13 is page 24 in CGF and 23 in IEEE. Figure lint passed 13/13,
paper and dual-format checks passed, all 19 DOI records resolved, Lean passed
45/45 theorems with 34 cited, and the fresh independent audit returned ACCEPT
(14 passes, no findings; `out/audit/report_20261222T004929Z.md`).
