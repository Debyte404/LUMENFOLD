"""referee_cores.py -- brightest-texel and band-shift check for a referee run.

The pre-registered follow-up in EVIDENCE 52: locate the brightest caustic cores
in world coordinates and check whether the band-pass correlation peaks at zero
shift. Reads <refdir>/ours_field.npy (bake, row 0 = +Y) and
<refdir>/referee_field.npy (histogram2d, (x, y)); the comparison orientation is
therefore flipud(ref.T).

  python audit/referee_cores.py dragon512fix

Prints only; no files are written.
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = sys.argv[1] if len(sys.argv) > 1 else "dragon512fix"
REFDIR = os.path.join(ROOT, "out", "referee", NAME)
ours = np.load(os.path.join(REFDIR, "ours_field.npy"))
ref = np.load(os.path.join(REFDIR, "referee_field.npy"))
st = json.load(open(os.path.join(REFDIR, "referee_stats.json")))
RES = int(st["res"])
CX, CY, HALF = st["frame"]
mpp = 2 * HALF / RES
print("RES", RES, "frame", (CX, CY, HALF), "mpp_mm", mpp * 1000)
assert ours.shape == (RES, RES) and ref.shape == (RES, RES)

ref_o = np.flipud(ref.T)


def world(row, col):
    x = CX - HALF + (col + 0.5) * mpp
    y = CY + HALF - (row + 0.5) * mpp
    return x, y


def box3(a):
    p = np.pad(a, 1, mode="edge")
    return (p[:-2, :-2] + p[:-2, 1:-1] + p[:-2, 2:]
            + p[1:-1, :-2] + p[1:-1, 1:-1] + p[1:-1, 2:]
            + p[2:, :-2] + p[2:, 1:-1] + p[2:, 2:]) / 9.0


for name, smooth in (("raw", False), ("box3", True)):
    fa = box3(ours) if smooth else ours
    fb = box3(ref_o) if smooth else ref_o
    print("\n== top-20 %s ==" % name)
    out = {}
    for tag, f in (("ours", fa), ("ref", fb)):
        idx = np.argsort(f, axis=None)[::-1][:20]
        rc = [(int(i // RES), int(i % RES)) for i in idx]
        w = [world(r, c) for r, c in rc]
        val = [float(f[r, c]) for r, c in rc]
        out[tag] = (rc, w, val)
        print(tag)
        for (r, c), (x, y), v in list(zip(rc, w, val))[:10]:
            print("   (%4d,%4d) world (%+.4f,%+.4f) rel_mm (%+.2f,%+.2f) v %.3g"
                  % (r, c, x, y, (x - CX) * 1000, (y - CY) * 1000, v))
    wa = np.array(out["ours"][1])
    wb = np.array(out["ref"][1])
    d = np.linalg.norm(wa[:, None, :] - wb[None, :, :], axis=2)
    print("ours->ref nearest: median %.2f mm, max %.2f mm"
          % (np.median(d.min(1)) * 1000, d.min(1).max() * 1000))
    dc = (wa.mean(0) - wb.mean(0)) * 1000
    print("centroid delta (ours-ref) mm: (%+.2f, %+.2f)" % (dc[0], dc[1]))
    print("ref->ours nearest: median %.2f mm" % (np.median(d.min(0)) * 1000))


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


print("\n== band-pass r vs shift ==")
for k in (2, 4, 8, 16, 32):
    ba, bb = band(ours, k), band(ref_o, k)
    r0 = corr(ba, bb)
    best = (-2.0, 0, 0)
    for dy in range(-24, 25):
        for dx in range(-24, 25):
            sx = np.roll(np.roll(bb, dy, axis=0), dx, axis=1)
            v = corr(ba, sx)
            if v > best[0]:
                best = (v, dy, dx)
    print("k=%2d  lambda=%5.1f mm  r(0,0)=%+.3f  best %+.3f at (dy,dx)=(%+d,%+d)"
          % (k, k * mpp * 1000, r0, best[0], best[1], best[2]))
