"""compare_sphere.py -- score the mesh referee (R) and our bake (B) against the
mesh-free analytic-sphere truth (T), plus R vs B. Pure numpy, no Blender.

Pre-registered in docs/superpowers/plans/2026-12-05-referee-coverage.md, Task 3:
per pair: energy ratio in [0.85, 1.18]; band r >= 0.80 at 4 texels and >= 0.85
at 8 and 16 texels; brightest-texel centroid within 4 texels.

  python audit/compare_sphere.py [--refdir sphere512fix]

Inputs (all on one frame and one grid):
  out/referee/sphere_truth/truth_field_W.npy   W per bin, histogram (x, y)
  out/referee/<refdir>/referee_field.npy       weights, histogram (x, y)
  out/referee/<refdir>/ours_field.npy          W/(m^2 sr), row 0 = +Y
Writes out/referee/<refdir>/sphere_vs_truth.json (not compare.json: the C11
verdict is the dragon's).
"""
import json
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[1:]
NAME = argv[argv.index("--refdir") + 1] if "--refdir" in argv else "sphere512fix"
RD = os.path.join(ROOT, "out", "referee", NAME)
TD = os.path.join(ROOT, "out", "referee", "sphere_truth")

st_r = json.load(open(os.path.join(RD, "referee_stats.json")))
st_t = json.load(open(os.path.join(TD, "truth_stats.json")))
exp = np.load(os.path.join(ROOT, "out", "referee", "sphere_referee.npz"))
RES = int(st_r["res"])
assert st_t["res"] == RES and np.allclose(st_t["frame"], st_r["frame"])
CX, CY, HALF = st_r["frame"]
E_SUN = float(exp["sun_energy"])
texel = (2 * HALF / RES) ** 2
alb = float(np.mean(exp["albedo"]))


def to_img(h):          # histogram (x, y) -> image row 0 = +Y
    return np.flipud(h.T)


T = to_img(np.load(os.path.join(TD, "truth_field_W.npy")))
Rf = to_img(np.load(os.path.join(RD, "referee_field.npy"))
            * E_SUN * float(st_r["origin_cell_area"]) / st_r["sub"] ** 2)
B = np.load(os.path.join(RD, "ours_field.npy")) * texel * math.pi / alb
fields = {"T": T, "R": Rf, "B": B}
for k, f in fields.items():
    print("POWER %s %.4f W  shape %s" % (k, f.sum(), f.shape))


def blockmean(a, k):
    h, w = a.shape
    return a[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k).mean(axis=(1, 3))


def band(a, k):
    b = blockmean(a, k)
    t = np.repeat(np.repeat(blockmean(a, 2 * k), 2, 0), 2, 1)
    return b - t[:b.shape[0], :b.shape[1]]


def corr(a, b):
    m = np.ones(a.shape, dtype=bool)
    m[:2, :2] = m[:2, -2:] = m[-2:, :2] = m[-2:, -2:] = False
    return float(np.corrcoef(a[m], b[m])[0, 1])


def core_centroid(f, n=20):
    p = np.pad(f, 1, mode="edge")
    s = sum(p[1 + dy:1 + dy + f.shape[0], 1 + dx:1 + dx + f.shape[1]]
            for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9.0
    idx = np.argsort(s, axis=None)[::-1][:n]
    return np.array([idx // RES, idx % RES], float).mean(axis=1)


mm = 2 * HALF / RES * 1000
out = {"texel_mm": mm, "power_W": {k: float(f.sum()) for k, f in fields.items()},
       "pairs": {}}
for a, b in (("R", "T"), ("B", "T"), ("B", "R")):
    fa, fb = fields[a], fields[b]
    ratio = float(fa.sum() / fb.sum())
    bands = {}
    fails = []
    for k, th in ((4, 0.80), (8, 0.85), (16, 0.85)):
        r = corr(band(fa, k), band(fb, k))
        bands["%.1f" % (k * mm)] = r
        if r < th:
            fails.append(["%.1f mm" % (k * mm), r, th])
    dc = float(np.linalg.norm(core_centroid(fa) - core_centroid(fb)))
    ok = (0.85 <= ratio <= 1.18) and not fails and dc <= 4.0
    out["pairs"][a + "vs" + b] = {"energy_ratio": ratio, "bands_r": bands,
                                  "core_centroid_texels": dc, "fails": fails,
                                  "pass": ok}
    print("%s vs %s  energy %.4f  r %s  core d %.2f tx  -> %s"
          % (a, b, ratio, " / ".join("%.3f@%s" % (v, k) for k, v in bands.items()),
             dc, "PASS" if ok else "MISS"))

# noise floor: the 4-texel band of two INDEPENDENT truth-like fields is limited
# by shot noise, so also report each field's expected self-correlation ceiling
# (split-half by hits is unavailable; report hits/texel instead).
out["hits_per_texel_in_support"] = {
    "T": st_t["landed"] / max(int((T > 0).sum()), 1),
    "R": st_r["hits"] / max(int((Rf > 0).sum()), 1)}
print("HITS/texel in support", out["hits_per_texel_in_support"])
json.dump(out, open(os.path.join(RD, "sphere_vs_truth.json"), "w"), indent=2)
print("WROTE", os.path.join(RD, "sphere_vs_truth.json"))
