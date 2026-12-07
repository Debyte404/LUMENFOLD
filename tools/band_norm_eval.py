"""band_norm_eval.py -- score the band-normalisation candidates against the
brute-force truth (plan docs/superpowers/plans/2026-12-07-band-plateau-fix.md).

  python tools/band_norm_eval.py              # 1024^2, scored
  python tools/band_norm_eval.py --res 4096 --airy 0.000375   # context only

Per candidate (shipped, U, N): A50/A80 ratio, plateau, tiled correlation
(8/16/32/64 tiles, the accuracy_vs_ground_truth metric), storage-max pixels,
and the pre-registered PASS/MISS.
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
argv = sys.argv[1:]
RES = int(argv[argv.index("--res") + 1]) if "--res" in argv else 1024
AIRY = argv[argv.index("--airy") + 1] if "--airy" in argv else "0.0015"
GAIN = 8.0


def area_frac(m, q):
    v = np.sort(m.ravel())[::-1]
    c = np.cumsum(v) / v.sum()
    return (np.searchsorted(c, q) + 1) / v.size


X, Y, nhit, _, _ = V.trace(n_side=1400)
gt = V.to_grid(X, Y)
gtn = gt / gt.sum()
G50, G80 = area_frac(gtn, 0.5), area_frac(gtn, 0.8)
print("truth: %d hits  A50 %.3f%%  A80 %.3f%%" % (nhit, 100 * G50, 100 * G80))

rows = {}
for cand in ("shipped", "U", "N"):
    path = os.path.join(OUT, "_bandnorm_eval_%d_%s.png" % (RES, cand))
    gain = 1.0 if cand == "shipped" else GAIN
    r = subprocess.run([EXE, "--res", str(RES), "--airy", AIRY, "--n", "64",
                        "--ssaa", "1", "--out", os.path.join(OUT, "_bl_throw.png"),
                        "--dump-caustic", path, "--band-norm", cand,
                        "--dump-gain", str(gain)],
                       capture_output=True, text=True, check=True, timeout=7200)
    raw = read_png16(path)                        # values in [0, 16]
    at_storage_max = float((raw >= 16.0 - 1e-6).mean())
    f = raw.mean(axis=2) * gain
    m = np.asarray(Image.fromarray(f.astype(np.float32), mode="F")
                   .resize(gt.shape[::-1], Image.BOX), dtype=np.float64)
    m /= m.sum()
    a50, a80 = area_frac(m, 0.5) / G50, area_frac(m, 0.8) / G80
    plateau = float((m >= m.max() * (1 - 1e-6)).mean())
    tiles = {k: corr(gt, m, k) for k in (8, 16, 32, 64)}
    rows[cand] = {"A50_ratio": a50, "A80_ratio": a80, "plateau": plateau,
                  "tiles_r": tiles, "storage_max_frac": at_storage_max}
    print("%-8s r50 %5.2fx r80 %5.2fx plateau %5.2f%% storage-max %.4f%%  r %s"
          % (cand, a50, a80, 100 * plateau, 100 * at_storage_max,
             " ".join("%d:%.3f" % (k, v) for k, v in tiles.items())))

scored = RES == 1024 and AIRY == "0.0015"
if scored:
    base = rows["shipped"]["tiles_r"]
    for cand in ("U", "N"):
        x = rows[cand]
        fails = []
        if not (0.85 <= x["A50_ratio"] <= 1.18 and 0.85 <= x["A80_ratio"] <= 1.18):
            fails.append("A50/A80 ratio %.2f/%.2f" % (x["A50_ratio"], x["A80_ratio"]))
        if x["plateau"] >= 0.005:
            fails.append("plateau %.2f%%" % (100 * x["plateau"]))
        for k, v in x["tiles_r"].items():
            if v < base[k] - 0.02:
                fails.append("tiles %d: %.3f < %.3f - 0.02" % (k, v, base[k]))
        if x["storage_max_frac"] > 0:
            fails.append("storage max %.4f%%" % (100 * x["storage_max_frac"]))
        x["fails"], x["pass"] = fails, not fails
        print("VERDICT %s %s %s" % (cand, "PASS" if not fails else "MISS", fails))
dst = os.path.join(OUT, "band_norm_eval_%d.json" % RES)
json.dump(rows, open(dst, "w"), indent=2)
print("WROTE", dst)
