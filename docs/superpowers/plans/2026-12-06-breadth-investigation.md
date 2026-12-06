# Why is the solver's caustic broader than the brute-force trace?

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans
> and superpowers:systematic-debugging. Steps use checkbox (`- [ ]`) syntax.

**Pre-registered 2026-12-06, before any measurement below.** This plan
investigates. A fix, if any, is a separate plan, written after the findings.

## What is claimed now, and what is wrong with the record

* Paper (`limitations.tex`, `results.tex`) and EVIDENCE 14.5c/14.7 say the
  field is 2.30x broader than the brute-force trace at 1024^2 (9.56% vs 4.16%
  of the receiver) and 1.87x at 4096^2. **No tool is named for these numbers,
  and the threshold behind "% of receiver" is not recorded.** They cannot be
  reproduced as stated.
* Paper (`current.tex`) and README claim our field "covers 99.9%" of the truth's
  caustic core, against 54.7% for Cycles. In `tools/accuracy_vs_ground_truth.py`
  our mask is the top 5% of the frame while the truth core is 1%, so a broad
  field scores high by construction. The metric rewards the defect under study.

## Phase A: a reproducible, threshold-free breadth metric

`tools/breadth_study.py` (numpy only). Both maps are put on the truth's grid
(`verify_ray_map.py`: 512^2 over +-0.16 m, 1.96 M rays) by BOX resampling, and
each is normalised to unit total power. **Metric: A50 and A80**, the smallest
fraction of the receiver that holds 50% and 80% of the map's power. Breadth
ratio = A(ours) / A(truth). Also report the fair core coverage: our top-1% mask
against the truth's top-1% core (equal areas).

## Phase B: ablate the pipeline

New `showcase` flags. The defaults keep the current output bit-identical
(checked):
* `--ablate raw|cap|band|full`: raw = normalised geometric splat only;
  cap = raw + the final ceiling; band = cap + the 5x5-mean band replacement
  with a flat profile; full = current behaviour (Airy profile).
* `--splat-weight jac|count`: jac = current (each sample splatted with weight
  1/|J|); count = unit weight per sample (a hit-count density, which is what the
  truth estimates).

All at 1024^2, airy_scale 0.0015 (the showcase default), t as in
`caustic_wavy.png`.

**Hypotheses and pre-registered readings:**
* **H1 (estimator):** splatting 1/|J| at sample points that already crowd where
  |J| is small makes the field go as 1/|J|^2, not 1/|J|. Prediction: raw+count
  gives an A50 ratio within [0.85, 1.18], and raw+jac does not.
* **H2 (cap):** the ceiling flattens peaks into plateaus. It is responsible if
  cap vs raw (jac) changes the A50 ratio by >= 15% relative.
* **H3 (band):** the 5x5 band mean plus its replacement. Responsible if band vs
  cap changes the A50 ratio by >= 15%.
* **H4 (Airy profile):** responsible if full vs band changes it by >= 15%.

Every stage's A50/A80 ratio is reported whether or not it crosses 15%. A stage
that crosses is called a cause. If none crosses, the breadth is spread across
stages and is reported as such.

## Phase C: record

EVIDENCE section with every number. The paper's breadth and coverage sentences
are corrected in the shared body, so both editions change; README and CRITIQUE
follow. The unreproducible 2.30x/1.87x and the asymmetric 99.9% are withdrawn
into EVIDENCE 0.2 if the new metric does not reproduce them.

- [ ] Phase A tool
- [ ] Phase B flags, bit-identity check, runs
- [ ] Phase C records, both editions
