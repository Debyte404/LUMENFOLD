"""compare_sphere_ceiling.py -- sphere verdict against the exact tracer's own
noise ceiling (pre-registered in
docs/superpowers/plans/2026-12-05-sphere-default-bounces.md, Task 2).

For X in {R (mesh referee), B (our bake)} vs T (analytic-sphere truth):
  * energy ratio in [0.85, 1.18];
  * every band k in {4, 8, 16} texels: r(X, T) >= 0.9 * r(T'_X, T), where T'_X
    is truth at an independent seed with in-frame hits within 10% of X's;
  * bright-core centroid (power-weighted, texels >= 50% of peak) within 1 texel.

  python audit/compare_sphere_ceiling.py --refdir sphere512s202 \\
      --ours ours_compare_B303.npy --b-hits <n> --truth sphere_truth_s101 \\
      --ceiling-R sphere_truth_cR --ceiling-B sphere_truth_cB
Writes out/referee/<refdir>/sphere_ceiling.json.
"""
import json
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[1:]


def arg(name, cast=str):
    if name not in argv:
        raise SystemExit("missing " + name)
    return cast(argv[argv.index(name) + 1])


OR = os.path.join(ROOT, "out", "referee")
RD = os.path.join(OR, arg("--refdir"))
st_r = json.load(open(os.path.join(RD, "referee_stats.json")))
exp = np.load(os.path.join(OR, "sphere_referee.npz"))
RES = int(st_r["res"])
CX, CY, HALF = st_r["frame"]
E_SUN = float(exp["sun_energy"])
texel = (2 * HALF / RES) ** 2
alb = float(np.mean(exp["albedo"]))
B_HITS = arg("--b-hits", int)


def truth(name):
    d = os.path.join(OR, name)
    st = json.load(open(os.path.join(d, "truth_stats.json")))
    assert st["res"] == RES and np.allclose(st["frame"], st_r["frame"])
    return np.flipud(np.load(os.path.join(d, "truth_field_W.npy")).T), st


T, st_t = truth(arg("--truth"))
CR, st_cr = truth(arg("--ceiling-R"))
CB, st_cb = truth(arg("--ceiling-B"))
Rf = np.flipud(np.load(os.path.join(RD, "referee_field.npy")).T) \
    * E_SUN * float(st_r["origin_cell_area"]) / st_r["sub"] ** 2
B = np.load(os.path.join(RD, arg("--ours"))) * texel * math.pi / alb

seeds = {st_t["seed"], st_cr["seed"], st_cb["seed"], st_r.get("seed")}
assert len(seeds) == 4, "truth, ceilings and referee must use distinct seeds"
hits = {"R": (st_r["hits"], st_cr["landed"]), "B": (B_HITS, st_cb["landed"])}
for k, (x, c) in hits.items():
    print("HITS %s %d  ceiling %d  ratio %.3f" % (k, x, c, c / x))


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


def core(f):
    w = np.where(f >= 0.5 * f.max(), f, 0.0)
    yy, xx = np.mgrid[0:RES, 0:RES]
    return np.array([(w * yy).sum(), (w * xx).sum()]) / w.sum()


mm = 2 * HALF / RES * 1000
out = {"texel_mm": mm, "pairs": {}}
ok_all = True
for name, X, C in (("R", Rf, CR), ("B", B, CB)):
    x_hits, c_hits = hits[name]
    budget_ok = abs(c_hits / x_hits - 1.0) <= 0.10
    ratio = float(X.sum() / T.sum())
    rows = {}
    fails = []
    for k in (4, 8, 16):
        rx = corr(band(X, k), band(T, k))
        rc = corr(band(C, k), band(T, k))
        rows["%.1f" % (k * mm)] = {"r": rx, "ceiling": rc, "need": 0.9 * rc}
        if rx < 0.9 * rc:
            fails.append("%.1f mm: %.3f < 0.9 x %.3f" % (k * mm, rx, rc))
    dc = float(np.linalg.norm(core(X) - core(T)))
    if not 0.85 <= ratio <= 1.18:
        fails.append("energy %.4f" % ratio)
    if dc > 1.0:
        fails.append("core %.2f tx" % dc)
    if not budget_ok:
        fails.append("ceiling budget off by %.1f%%" % (100 * (c_hits / x_hits - 1)))
    ok = not fails
    ok_all &= ok
    out["pairs"][name + "vsT"] = {"energy_ratio": ratio, "bands": rows,
                                  "core_texels": dc, "fails": fails, "pass": ok}
    print("%s vs T  energy %.4f  %s  core %.2f tx -> %s %s"
          % (name, ratio, " ".join("%s:%.3f/%.3f" % (k, v["r"], v["need"])
                                    for k, v in rows.items()),
             dc, "PASS" if ok else "MISS", fails))
out["verdict"] = "PASS" if ok_all else "MISS"
print("SPHERE_VERDICT", out["verdict"])
json.dump(out, open(os.path.join(RD, "sphere_ceiling.json"), "w"), indent=2)
