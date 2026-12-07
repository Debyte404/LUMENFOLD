"""flux_weight_eval.py -- score the flux-per-sample splat weight against the
brute-force truth (plan docs/superpowers/plans/2026-12-07-flux-splat-weight.md).

  python tools/flux_weight_eval.py

P1 (estimator): raw splat, flux vs jac. P2 (pipeline): flux + shipped band and
flux + U band against the shipped field. All dumps use 8x storage headroom,
except the shipped reference, which never exceeds the 1.35-kappa ceiling.
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import verify_ray_map as V                                 # noqa: E402
from accuracy_vs_ground_truth import read_png16, corr      # noqa: E402

OUT = os.path.join(ROOT, "out")
EXE = os.path.join(ROOT, "build", "src", "app", "Release", "showcase.exe")


def area_frac(m, q):
    v = np.sort(m.ravel())[::-1]
    c = np.cumsum(v) / v.sum()
    return (np.searchsorted(c, q) + 1) / v.size


X, Y, nhit, _, _ = V.trace(n_side=1400)
gt = V.to_grid(X, Y)
gtn = gt / gt.sum()
G50, G80 = area_frac(gtn, 0.5), area_frac(gtn, 0.8)
print("truth: %d hits  A50 %.3f%%  A80 %.3f%%" % (nhit, 100 * G50, 100 * G80))


def bake(name, flags, gain):
    path = os.path.join(OUT, "_fluxw_%s.png" % name)
    subprocess.run([EXE, "--res", "1024", "--airy", "0.0015", "--n", "64",
                    "--ssaa", "1", "--out", os.path.join(OUT, "_bl_throw.png"),
                    "--dump-caustic", path, "--dump-gain", str(gain)] + flags,
                   capture_output=True, text=True, check=True, timeout=7200)
    raw = read_png16(path)
    smax = float((raw >= 16.0 - 1e-6).mean())
    f = raw.mean(axis=2) * gain
    m = np.asarray(Image.fromarray(f.astype(np.float32), mode="F")
                   .resize(gt.shape[::-1], Image.BOX), dtype=np.float64)
    m /= m.sum()
    r = {"A50_ratio": area_frac(m, 0.5) / G50, "A80_ratio": area_frac(m, 0.8) / G80,
         "plateau": float((m >= m.max() * (1 - 1e-6)).mean()),
         "tiles_r": {k: corr(gt, m, k) for k in (8, 16, 32, 64)},
         "storage_max_frac": smax}
    print("%-14s r50 %5.2fx r80 %5.2fx plateau %5.2f%% storage-max %.4f%%  r %s"
          % (name, r["A50_ratio"], r["A80_ratio"], 100 * r["plateau"], 100 * smax,
             " ".join("%d:%.3f" % (k, v) for k, v in r["tiles_r"].items())))
    return r


rows = {
    "jac_raw": bake("jac_raw", ["--ablate", "raw"], 8.0),
    "flux_raw": bake("flux_raw", ["--ablate", "raw", "--splat-weight", "flux"], 8.0),
    "shipped": bake("shipped", [], 1.0),
    "flux_shipped": bake("flux_shipped", ["--splat-weight", "flux"], 8.0),
    "flux_U": bake("flux_U", ["--splat-weight", "flux", "--band-norm", "U"], 8.0),
}


def in_range(x):
    return 0.85 <= x["A50_ratio"] <= 1.18 and 0.85 <= x["A80_ratio"] <= 1.18


# P1
fr, jr = rows["flux_raw"], rows["jac_raw"]
p1 = []
if not in_range(fr):
    p1.append("A50/A80 %.2f/%.2f" % (fr["A50_ratio"], fr["A80_ratio"]))
for k in (8, 16, 32, 64):
    if fr["tiles_r"][k] < jr["tiles_r"][k] - 0.02:
        p1.append("tiles %d %.3f < %.3f - 0.02" % (k, fr["tiles_r"][k], jr["tiles_r"][k]))
print("VERDICT P1 %s %s" % ("PASS" if not p1 else "MISS", p1))

# P2
base = rows["shipped"]["tiles_r"]
p2 = {}
for cand in ("flux_shipped", "flux_U"):
    x = rows[cand]
    fails = []
    if not in_range(x):
        fails.append("A50/A80 %.2f/%.2f" % (x["A50_ratio"], x["A80_ratio"]))
    if x["plateau"] >= 0.005:
        fails.append("plateau %.2f%%" % (100 * x["plateau"]))
    for k in (8, 16, 32, 64):
        if x["tiles_r"][k] < base[k] - 0.02:
            fails.append("tiles %d %.3f < %.3f - 0.02" % (k, x["tiles_r"][k], base[k]))
    if x["storage_max_frac"] > 0:
        fails.append("storage max %.4f%%" % (100 * x["storage_max_frac"]))
    p2[cand] = fails
    print("VERDICT P2 %s %s %s" % (cand, "PASS" if not fails else "MISS", fails))
rows["verdicts"] = {"P1": p1, "P2": p2}
json.dump(rows, open(os.path.join(OUT, "flux_weight_eval.json"), "w"), indent=2)
