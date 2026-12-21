"""breadth_study.py -- how much broader is a baked field than the brute-force
ground truth, by a threshold-free metric? Optionally across pipeline ablations.

Pre-registered in docs/superpowers/plans/2026-12-06-breadth-investigation.md.

Metric: each map is BOX-resampled to the truth grid (verify_ray_map: 512^2 over
+-0.16 m) and normalised to unit power. A50 / A80 = the smallest fraction of the
receiver that holds 50% / 80% of the power. Breadth ratio = A(map) / A(truth).
Core coverage: threshold masks and fixed-area expected recall under cutoff ties.

> `breadth_study.py --cycles` scores the Cycles differential (ortho_glass −
> ortho_nocaustic, sRGB→linear) on the same grid/truth; EVIDENCE 83.

  python tools/breadth_study.py                 # stored out/caustic_wavy.png
  python tools/breadth_study.py --bake          # plus the ablation bakes
  python tools/breadth_study.py --bake --res 4096 --airy 0.000375
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import verify_ray_map as V                     # noqa: E402
from accuracy_vs_ground_truth import read_png16  # noqa: E402

OUT = os.path.join(ROOT, "out")
EXE = os.path.join(ROOT, "build", "src", "app", "Release", "showcase.exe")
argv = sys.argv[1:]
RES = int(argv[argv.index("--res") + 1]) if "--res" in argv else 1024
AIRY = argv[argv.index("--airy") + 1] if "--airy" in argv else "0.0015"


def area_frac(m, q):
    v = np.sort(m.ravel())[::-1]
    c = np.cumsum(v) / v.sum()
    return (np.searchsorted(c, q) + 1) / v.size


def to_truth_grid(field, shape):
    f = field.mean(axis=2) if field.ndim == 3 else field
    return np.asarray(Image.fromarray(f.astype(np.float32), mode="F")
                      .resize(shape[::-1], Image.BOX), dtype=np.float64)


def equal_area_coverage(field, core):
    """Expected core recall when cutoff ties share a fixed top-1% pixel budget."""
    values = field.ravel()
    count = max(1, round(0.01 * values.size))
    cutoff = np.partition(values, values.size - count)[values.size - count]
    above = field > cutoff
    tied = field == cutoff
    tie_weight = (count - above.sum()) / tied.sum()
    return float(((above & core).sum() + tie_weight * (tied & core).sum()) / core.sum())


def score(name, m, gt, gt_core):
    m = m / m.sum()
    a50, a80 = area_frac(m, 0.5), area_frac(m, 0.8)
    # >= not >: a capped field has a plateau of identical maxima, and a strict
    # mask at its 99th percentile can be empty (it was, first run). The mask
    # can then exceed 1% of the frame; its area is reported alongside.
    top = m >= np.percentile(m, 99)
    cov = float((top & gt_core).sum() / gt_core.sum())
    equal_cov = equal_area_coverage(m, gt_core)
    plateau = float((m >= m.max() * (1 - 1e-6)).mean())
    r = {"A50": a50, "A80": a80, "A50_ratio": a50 / GT["A50"],
         "A80_ratio": a80 / GT["A80"], "core_cover_top1": cov,
         "core_cover_equal_area": equal_cov,
         "top1_mask_area": float(top.mean()), "plateau_at_max": plateau}
    print("%-24s A50 %6.3f%% A80 %6.3f%% r50 %5.2fx r80 %5.2fx  core %5.1f%% "
          "(mask %4.2f%%)  equal-area core %5.1f%%  plateau %5.2f%%"
          % (name, 100 * a50, 100 * a80, r["A50_ratio"], r["A80_ratio"],
             100 * cov, 100 * top.mean(), 100 * equal_cov, 100 * plateau))
    return r


print("building the brute-force truth (1400^2 rays)...")
X, Y, nhit, _, _ = V.trace(n_side=1400)
gt = V.to_grid(X, Y)
gtn = gt / gt.sum()
GT = {"A50": area_frac(gtn, 0.5), "A80": area_frac(gtn, 0.8)}
gt_core = gtn > np.percentile(gtn, 99)
print("truth: %d hits  A50 %.3f%%  A80 %.3f%%" % (nhit, 100 * GT["A50"], 100 * GT["A80"]))
results = {"truth": GT, "res": RES, "airy": AIRY}

results["stored caustic_wavy.png"] = score(
    "stored caustic_wavy.png",
    to_truth_grid(read_png16(os.path.join(OUT, "caustic_wavy.png")), gt.shape), gt, gt_core)

if "--cycles" in argv:
    def lum(path):
        a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255.0
        lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
        return lin.mean(axis=2)
    cyc = np.clip(lum(os.path.join(OUT, "ortho_glass.png"))
                  - lum(os.path.join(OUT, "ortho_nocaustic.png")), 0, None)
    results["cycles"] = score("cycles", to_truth_grid(cyc, gt.shape), gt, gt_core)

if "--bake" in argv:
    for weight in ("jac", "count"):
        for stage in ("raw", "cap", "band", "full"):
            path = os.path.join(OUT, "_breadth_%d_%s_%s.png" % (RES, weight, stage))
            if "--reuse" not in argv or not os.path.exists(path):
                subprocess.run([EXE, "--res", str(RES), "--airy", AIRY, "--n", "64",
                                "--ssaa", "1", "--out", os.path.join(OUT, "_bl_throw.png"),
                                "--dump-caustic", path, "--ablate", stage,
                                "--splat-weight", weight],
                               capture_output=True, text=True, check=True, timeout=7200)
            key = "%s/%s" % (weight, stage)
            results[key] = score(key, to_truth_grid(read_png16(path), gt.shape),
                                 gt, gt_core)

dst = os.path.join(OUT, "breadth_study_%d.json" % RES)
json.dump(results, open(dst, "w"), indent=2)
print("WROTE", dst)
