"""quality_bootstrap.py -- tile bootstrap confidence intervals for the quality table.

Reuses the exact preprocessing of tools/spmm_vs_groundtruth.py (independent
brute-force ground truth from verify_ray_map.trace(), positive-part metric, same
tile sizes) and resamples the tile pairs with replacement to report a 95%
percentile interval for each table entry.  Spatial correlation between
neighbouring tiles means this is a tile-level sampling interval, not a rerun
interval; it measures how stable the score is to which tiles are in the patch.

Run:  python tools/quality_bootstrap.py
"""
import os
import sys

import numpy as np
from PIL import Image

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import verify_ray_map as V
import spmm_vs_groundtruth as S

OUT = f"{_ROOT}/out"
TILES = [(64, 40), (32, 20), (16, 10), (8, 5)]
NBOOT = 4000


def tile_pairs(a, b, size):
    h, w = a.shape
    nh, nw = h // size, w // size
    A = a[:nh * size, :nw * size].reshape(nh, size, nw, size).mean(axis=(1, 3))
    B = b[:nh * size, :nw * size].reshape(nh, size, nw, size).mean(axis=(1, 3))
    return A.ravel(), B.ravel()


def corr_tiles(x, y):
    x = x - x.mean()
    y = y - y.mean()
    d = np.sqrt((x * x).sum() * (y * y).sum())
    return float((x * y).sum() / d) if d > 0 else 0.0


def bootstrap(a, b, size, rng):
    x, y = tile_pairs(a, b, size)
    n = x.size
    pt = corr_tiles(x, y)
    vals = np.empty(NBOOT)
    for i in range(NBOOT):
        idx = rng.integers(0, n, n)
        vals[i] = corr_tiles(x[idx], y[idx])
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return pt, float(lo), float(hi)


def read_png16(path):
    import struct
    import zlib
    d = open(path, "rb").read()
    pos, idat, w = 8, b"", None
    while pos < len(d):
        ln, typ = struct.unpack(">I4s", d[pos:pos + 8])
        body = d[pos + 8:pos + 8 + ln]
        if typ == b"IHDR":
            w, h, depth, ct = struct.unpack(">IIBB", body[:10])
        elif typ == b"IDAT":
            idat += body
        elif typ == b"IEND":
            break
        pos += 12 + ln
    raw = zlib.decompress(idat)
    stride = w * 3 * 2
    out = np.zeros((h, w, 3), np.uint16)
    p = 0
    for y in range(h):
        p += 1
        out[y] = np.frombuffer(raw[p:p + stride], dtype=">u2").reshape(w, 3)
        p += stride
    return out.astype(np.float32) / 65535.0 * 16.0


def srgb_to_linear(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def lum(p):
    return srgb_to_linear(np.asarray(Image.open(p).convert("RGB")).astype(np.float32) / 255.0).mean(axis=2)


def scored_fields():
    w = S.exr(f"{OUT}/pbrt/pbrt_shape_optics.exr")
    o = S.exr(f"{OUT}/pbrt/pbrt_shape_nooptics.exr")
    d = ((w - o).mean(axis=2))[:, ::-1]
    X, Y, nhit, nwall, nesc = V.trace()
    gt = V.to_grid(X, Y)
    H, W = gt.shape
    sp = np.asarray(Image.fromarray(d.astype(np.float32), mode="F").resize((W, H), Image.BOX))
    fld = read_png16(f"{OUT}/caustic_wavy.png").mean(axis=2)
    ours = np.asarray(Image.fromarray(fld.astype(np.float32), mode="F").resize((W, H), Image.BOX))
    cyc = np.clip(lum(f"{OUT}/ortho_glass.png") - lum(f"{OUT}/ortho_nocaustic.png"), 0, None)
    cyc = np.asarray(Image.fromarray(cyc.astype(np.float32), mode="F").resize((W, H), Image.BOX))

    fields = {"reference": gt, "ours": ours, "SPPM": sp, "Cycles": cyc}
    return {name: np.clip(field - np.median(field), 0, None)
            for name, field in fields.items()}


def quality_rows(fields):
    rng = np.random.default_rng(20261216)
    reference = fields["reference"]
    for size, mm in TILES:
        for name in ("ours", "SPPM", "Cycles"):
            yield mm, name, *bootstrap(reference, fields[name], size, rng)


def main():
    print("tile    method   r      95% tile-bootstrap CI")
    for mm, name, r, lo, hi in quality_rows(scored_fields()):
        print(f"{mm:>3} mm  {name:6s}  {r:.3f}  [{lo:.3f}, {hi:.3f}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
