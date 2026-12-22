# Teal tinted dragon transport illustration

## Goal

Make the dragon's glass colour affect the caustic itself. Keep the existing
clear-glass RGB benchmark intact, and add a separately identified tinted-medium
variant with a matched independent RGB reference and a publishable render.

## Material model and scope

- The inspected Blender source has no absorption volume, so this is a distinct
  illustrative glass material, not a reconstruction of the source material.
- Use Beer-Lambert coefficients at 650/550/450 nm of
  `(4.2, 0.42, 0.112) m^-1`. This is a declared teal display assumption; it is
  not claimed as measured glass data. At a 0.5 m interior path it transmits
  approximately 12.2%, 81.1%, and 94.6% in R/G/B.
- Preserve the existing BK7-anchored dispersion model, geometry, receiver,
  lighting, frame, and RGB ray budget. Apply absorption to every in-glass
  segment in both the addon bake and independent referee.
- Compare K=2 and K=15 to an independently implemented K=64 reference. Retain
  the existing acceptance gates: K=15 must pass 0.85--1.18 total-power ratio
  and correlations >=0.80 / 0.85 / 0.85 at 11.5 / 23.1 / 46.1 mm; K=2 remains
  a control. The K=64 tail after interface 32 must remain under 1% per channel.
- Do not pool these results with the clear-glass RGB run or imply validation of
  a physical dragon specimen.

## Deliverables

1. Add absorption input and per-path attenuation to the independent referee and
   beauty driver; require the bake and reference absorption vectors to match.
2. Run full-budget K=2, K=15, and K=64 RGB transport and archive fields,
   settings, comparisons, and rendered scene illustrations separately.
3. Update Figure 13 and its table/caption so the tinted fields and rendered
   material are explicit; preserve the clear-glass result in the evidence log.
4. Update summaries and documentation, rebuild both editions, run the relevant
   checks, and inspect both PDFs.

## Non-claims

The coefficients are an illustrative input, not a measured optical constant.
The scene render is not physical apparatus validation, and the tint does not
change or validate the Airy fold correction.

## Completion (2026-12-22)

The full K=2 and K=15 tinted bakes and independent K=64 reference used the
registered 512^2 receiver and 16,777,216 ray origins per RGB band. K=64 tails
after interface 32 were 0.0000071%, 0.004295%, and 0.011332% (R/G/B), all
below 1%. K=2 passed red and missed green/blue; K=15 passed all three bands
with energy ratios 1.000221/0.997671/0.994429. Fields and settings are
archived in `out/review/dragon_rgb_tinted_*`; the figure package is
`docs/data/dragon_transport_rgb_tinted.npz`.

Both high-resolution scene illustrations render the assumed volume tint and
inject the matching RGB bake. Figure 13 and Table 13 were rebuilt in both
editions. `make_all_figures.py` passed 13/13; both PDFs report 30 pages and
zero overfull boxes. Figure overlap and text-overlap checks passed, reference
verification resolved all 22 DOI records, and dual-format checking printed
`DUAL-FORMAT OK`. Lean passed 45 theorems with 34 cited. The independent audit
returned ACCEPT (14 passes, no findings) at
`out/audit/report_20261222T015851Z.md`.
