# Literature positioning audit

## Goal

Check the wave-optics and caustic-sampling claims against relevant recent
graphics work. Correct stale scope wording and cite directly adjacent methods
in the shared manuscript body and both editions.

## Sources checked

- Steinberg et al., *A Generalized Ray Formulation For Wave-Optical Light
  Transport*, ACM TOG 43(6), 2024, DOI 10.1145/3687902.
- Steinberg et al., *A Free-Space Diffraction BSDF*, ACM TOG 43(4), 2024,
  DOI 10.1145/3658166.
- Hong et al., *Sample Space Partitioning and Spatiotemporal Resampling for
  Specular Manifold Sampling*, SIGGRAPH Asia 2025, DOI
  10.1145/3757377.3763927.

## Planned edits

1. Add the records to `docs/paper/refs.bib` and cite them in the existing
   related-work discussion and method-family table.
2. Replace the blanket claim that global wave solvers are prohibitively costly
   with the narrower scope actually supported: a local fold correction on a
   geometric splat estimator, not a general wave-transport replacement.
3. Append a dated literature audit to `docs/EVIDENCE.md`; update `docs/CRITIQUE.md`
   where it records the final positioning.
4. Rebuild both editions; run reference, paper, dual-format, figure and
   independent-audit checks, then inspect the changed pages.

## Non-claims

Do not claim priority over these methods or a performance advantage against
them. The repository has not benchmarked the dragon or ripple scenes with the
generalized-ray, free-space-diffraction, or 2025 SMS methods.

## Completion (2026-12-22)

Added all three papers to the references and related-work discussion, removed
the broad cost claim, and rebuilt both editions after the later RGB dragon
figure update. All 22 DOI records resolved; paper checks, figure lint, dual
format parity, and the final independent audit passed. The final audit report
is `out/audit/report_20261222T015851Z.md`.
