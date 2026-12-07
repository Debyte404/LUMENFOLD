"""flux_u_float_remeasure.py -- flux + U band vs the brute-force truth from
unclipped float32 dumps (plan docs/superpowers/plans/2026-12-07-flux-u-float-remeasure.md,
EVIDENCE 64). Same criteria as EVIDENCE 63 P2; storage cannot clip.

  python tools/flux_u_float_remeasure.py
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, "tools")
import verify_ray_map as V
from accuracy_vs_ground_truth import corr
EXE = r"build\src\app\Release\showcase.exe"
def af(m, q):
    v = np.sort(m.ravel())[::-1]; c = np.cumsum(v) / v.sum()
    return (np.searchsorted(c, q) + 1) / v.size
X, Y, _, _, _ = V.trace(n_side=1400); gt = V.to_grid(X, Y); gtn = gt / gt.sum()
G50, G80 = af(gtn, .5), af(gtn, .8)
rows = {}
for name, flags in (("shipped", []), ("flux_U", ["--splat-weight", "flux", "--band-norm", "U"])):
    npy = f"out/_float_{name}.npy"
    subprocess.run([EXE, "--res", "1024", "--airy", "0.0015", "--n", "64", "--ssaa", "1",
                    "--out", "out/_bl_throw.png", "--dump-float", npy] + flags,
                   check=True, capture_output=True, timeout=7200)
    f = np.load(npy).astype(np.float64).mean(axis=2)
    m = np.asarray(Image.fromarray(f.astype(np.float32), mode="F").resize((512, 512), Image.BOX), dtype=np.float64)
    m /= m.sum()
    rows[name] = {"A50_ratio": af(m, .5) / G50, "A80_ratio": af(m, .8) / G80,
                  "plateau": float((m >= m.max() * (1 - 1e-6)).mean()),
                  "tiles_r": {k: corr(gt, m, k) for k in (8, 16, 32, 64)},
                  "field_max_over_mean": float(f.max() / f.mean())}
    r = rows[name]
    print("%-8s r50 %.4f r80 %.4f plateau %.3f%% max/mean %.1f  r %s" % (name, r["A50_ratio"], r["A80_ratio"],
          100 * r["plateau"], r["field_max_over_mean"], " ".join("%d:%.3f" % kv for kv in r["tiles_r"].items())))
x, b = rows["flux_U"], rows["shipped"]["tiles_r"]
fails = []
if not (0.85 <= x["A50_ratio"] <= 1.18 and 0.85 <= x["A80_ratio"] <= 1.18):
    fails.append("A50/A80 %.4f/%.4f" % (x["A50_ratio"], x["A80_ratio"]))
if x["plateau"] >= 0.005: fails.append("plateau")
for k in (8, 16, 32, 64):
    if x["tiles_r"][k] < b[k] - 0.02: fails.append("tiles %d" % k)
print("VERDICT flux_U", "PASS" if not fails else "MISS", fails, "(storage: float, no clip)")
rows["verdict"] = fails
json.dump(rows, open("out/flux_u_float_remeasure.json", "w"), indent=2)
