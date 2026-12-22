# Final dragon and Lean audit

## Goal

Audit the current CGF and IEEE editions against the relevant OpenCode work,
make the dragon comparison interpretable, include material validation scope,
and rebuild both PDFs.

## Findings to resolve

- The 2-, 15-, and 64-interface panels are receiver-plane power maps, but the
  figure has no coordinate axes or legend and does not explain its square-root
  display scale.
- The two perspective renders use scalar achromatic fields. They are scene
  context, not a spectral glass-colour or photorealism result.
- The separate exact-sphere experiment is absent from the manuscript. Its
  pre-registered bake miss is only 0.35 texel beyond the core threshold, at a
  measured truth-noise scale of 1.14 texels; retain the miss and its limitation.
- The mesh test covers a closed glass dragon at one sun angle, not every Blender
  material, light, or animated surface setting.
- The relevant OpenCode Lean work is represented by the registered theorem list;
  verify the current Lean gate and paper citations before completion.

## Changes

1. Clarify the dragon mesh scope and report the sphere control's noise-qualified
   miss in the shared verification text.
2. Explain why the reference's deep-path power share is not the complement of
   the K = 2 bake's total-power ratio; the truncated path also counted some
   exit rays passing through the dragon.
3. Label the receiver maps with axes, units, a shared false-colour legend, and
   clear interface-count titles. Mark the beauty renders as achromatic scene
   illustrations in the caption.
4. Update the evidence ledger and summaries that repeat the affected claims.
5. Rebuild both editions and rerun the prescribed figure, paper, Lean,
   numerical, parity, and independent-audit gates. Inspect the dragon figure
   and both compiled editions.

## Scope

Do not colourize the scalar transport arrays or present the scene illustration
as a physical RGB caustic. Preserve all previously measured dragon arrays and
thresholds. Do not add a new experiment or dependency.

## Completion

- Rebuilt both PDFs at 29 pages; both report zero overfull boxes. Inspected the
  dragon table on page 22 and the revised figure on page 23 in each edition.
- Figure generation/lint passed 13/13; `check_paper.py` and dual-format parity
  passed. All 19 DOI records resolved.
- Lean checked all 45 registered theorems (34 cited by the paper).
- The independent audit returned ACCEPT: 14 passes, zero findings, report
  `out/audit/report_20261221T214850Z.md`.
