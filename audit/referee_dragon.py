"""referee_dragon.py -- independent two-interface referee for the dragon caustic.

Independence contract (see docs/superpowers/plans/2026-11-17-referee-dragon.md):
  * shares ONLY the geometry index (mathutils.bvhtree, a library call);
  * ALL transport is written here from scratch: refraction via the vector Snell
    form with explicit n1/n2, Fresnel via amplitude (s/p) coefficients,
    stratified sun-disk sampling, own binning;
  * reads the exported npz (a different serialization than the bake consumes);
  * imports nothing from tools/mesh_caustic, blender_addon or src.

Run inside Blender (uses mathutils only):
  python tools/run_blender.py --background --factory-startup \\
      --python audit/referee_dragon.py -- [--res 512] [--sub 4]
Output: out/referee/referee_field.npy and referee_stats.json
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NPZ = os.path.join(ROOT, "out", "referee", "dragon_referee_87k.npz")
OUTDIR = os.path.join(ROOT, "out", "referee")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RES = int(argv[argv.index("--res") + 1]) if "--res" in argv else 512
SUB = int(argv[argv.index("--sub") + 1]) if "--sub" in argv else 4
if "--npz" in argv:
    NPZ = argv[argv.index("--npz") + 1]
if "--out" in argv:
    OUTDIR = argv[argv.index("--out") + 1]

d = np.load(NPZ)
verts = d["verts"]
tris = d["tris"]
cnorm = d["corner_normals"]          # (M,3,3) per-corner shading normals
sun_dir = d["sun_dir"].astype(float)  # unit, direction of travel
E_SUN = float(d["sun_energy"])
HALF_ANGLE = math.radians(float(d["sun_angle_deg"])) / 2.0
RZ = float(d["receiver_z"])
CX, CY, HALF = [float(x) for x in d["frame_rect"]]
ALBEDO = d["albedo"].astype(float)
IOR = float(d["ior"])
RGB = "--rgb" in argv
IOR550 = (float(argv[argv.index("--ior550") + 1])
          if "--ior550" in argv else IOR)
ABSORB_RGB = (tuple(float(v) for v in argv[argv.index("--absorb-rgb") + 1].split(","))
              if "--absorb-rgb" in argv else (0.0, 0.0, 0.0))
if len(ABSORB_RGB) != 3 or any(v < 0.0 for v in ABSORB_RGB):
    raise ValueError("--absorb-rgb must be three nonnegative R,G,B values")


def bk7_n(wl_um):
    """Independent Sellmeier evaluation for the representative RGB bands."""
    B = (1.03961212, 0.231792344, 1.01046945)
    C = (0.00600069867, 0.0200179144, 103.560653)
    l2 = float(wl_um) ** 2
    return math.sqrt(1.0 + sum(b * l2 / (l2 - c)
                               for b, c in zip(B, C)))


IOR_RGB = tuple(IOR550 + bk7_n(w) - bk7_n(0.55)
                for w in (0.65, 0.55, 0.45))

print("REFEREE tris", len(tris), "res", RES, "sun-sub", SUB,
      "frame", (round(CX, 3), round(CY, 3), round(HALF, 3)))

bvh = BVHTree.FromPolygons([tuple(v) for v in verts],
                           [tuple(int(x) for x in t) for t in tris],
                           all_triangles=True, epsilon=0.0)

# ---- independent transport -------------------------------------------------
def refract_vec(dvec, nvec, n1, n2):
    """Vector Snell form with explicit indices; None on TIR."""
    cosi = -(dvec @ nvec)
    if cosi < 0.0:
        # Flip the normal into the incident medium. The medium indices do NOT
        # swap: n1/n2 are physical incident/transmitted indices, and swapping
        # them inverted every oblique exit (49.7 deg expected, 19.1 returned
        # on a 30 deg exit -- caught by the 2026-12-04 rerun).
        nvec = -nvec
        cosi = -cosi
    eta = n1 / n2
    sin2t = eta * eta * (1.0 - cosi * cosi)
    if sin2t > 1.0:
        return None, cosi
    cost = math.sqrt(1.0 - sin2t)
    return eta * dvec + (eta * cosi - cost) * nvec, cosi


def fresnel_T_amplitudes(cosi, n1, n2):
    """Unpolarized transmittance via s/p amplitude coefficients.
    Independent derivation: solve the Fresnel equations directly."""
    cosi = min(max(abs(cosi), 0.0), 1.0)
    sint2 = (n1 / n2) ** 2 * (1.0 - cosi * cosi)
    if sint2 >= 1.0:
        return 0.0
    cost = math.sqrt(1.0 - sint2)
    a, b = n1 * cosi, n2 * cost
    rs = (a - b) / (a + b)
    c, e = n1 * cost, n2 * cosi
    rp = (c - e) / (c + e)
    R = 0.5 * (rs * rs + rp * rp)
    return max(0.0, min(1.0, 1.0 - R))


def shade_normal(hit_index, loc, fallback):
    """Interpolate the exported per-corner normal at the hit point."""
    tri = tris[hit_index]
    p0, p1, p2 = (verts[tri[0]], verts[tri[1]], verts[tri[2]])
    v0, v1, v2 = p1 - p0, p2 - p0, np.asarray(loc, float) - p0
    d00, d01, d11 = v0 @ v0, v0 @ v1, v1 @ v1
    d20, d21 = v2 @ v0, v2 @ v1
    den = d00 * d11 - d01 * d01
    if abs(den) < 1e-20:
        return np.asarray(fallback, float)
    u = (d11 * d20 - d01 * d21) / den
    w = (d00 * d21 - d01 * d20) / den
    s = 1.0 - u - w
    nrm = s * cnorm[hit_index][0] + u * cnorm[hit_index][1] + w * cnorm[hit_index][2]
    ln = np.linalg.norm(nrm)
    return nrm / ln if ln > 1e-12 else np.asarray(fallback, float)


def trace_one(origin, direction, ior=IOR, absorb=0.0):
    """Return (x, y, T) or None."""
    loc, nor, idx, dist = bvh.ray_cast(Vector(origin), Vector(direction))
    if loc is None:
        return None
    n = shade_normal(int(idx), loc, nor)
    t, cosi = refract_vec(np.asarray(direction, float), n, 1.0, ior)
    if t is None:
        return None
    T1 = fresnel_T_amplitudes(cosi, 1.0, ior)
    p = np.asarray(loc, float) + t * 1e-6
    loc2, nor2, idx2, _ = bvh.ray_cast(Vector(p), Vector(t))
    tries = 0
    while loc2 is not None and int(idx2) == int(idx) and tries < 3:
        p = p + t * 1e-5
        loc2, nor2, idx2, _ = bvh.ray_cast(Vector(p), Vector(t))
        tries += 1
    if loc2 is None or int(idx2) == int(idx):
        return None
    n2 = shade_normal(int(idx2), loc2, nor2)
    t2, cosi2 = refract_vec(t, n2, ior, 1.0)
    if t2 is None or abs(t2[2]) < 1e-9:
        return None
    T2 = fresnel_T_amplitudes(cosi2, ior, 1.0)
    q0 = np.asarray(loc2, float)
    s = (RZ - q0[2]) / t2[2]
    if s <= 0.0:
        return None
    q = q0 + s * t2
    if abs(q[0] - CX) > HALF or abs(q[1] - CY) > HALF:
        return None
    path_length = float(np.linalg.norm(np.asarray(loc2, float) - np.asarray(loc, float)))
    return (float(q[0]), float(q[1]), T1 * T2 * math.exp(-absorb * path_length))


def _cast_skip(p, d, skip):
    """ray_cast from p along d, nudging past the triangle just left."""
    q = p + d * 1e-6
    loc, nor, idx, _ = bvh.ray_cast(Vector(q), Vector(d))
    tries = 0
    while loc is not None and int(idx) == skip and tries < 3:
        q = q + d * 1e-5
        loc, nor, idx, _ = bvh.ray_cast(Vector(q), Vector(d))
        tries += 1
    if loc is not None and int(idx) == skip:
        return None, None, None
    return loc, nor, idx


def trace_multi(origin, direction, kmax, ior=IOR, path_rng=None, absorb=0.0):
    """Full Fresnel tree, sampled (K > 2): reflect with probability R (always
    on TIR), else transmit; weight 1. An air ray that meets the mesh again
    re-enters it (occlusion and re-entry are modelled, unlike K = 2). Returns
    (x, y, 1.0, interfaces) or None."""
    p = np.asarray(origin, float)
    d = np.asarray(direction, float)
    if path_rng is None:
        path_rng = rng2
    inside = False
    skip = -1
    count = 0
    weight = 1.0
    while True:
        if skip < 0:
            loc, nor, idx, _ = bvh.ray_cast(Vector(p), Vector(d))
        else:
            loc, nor, idx = _cast_skip(p, d, skip)
        if loc is None:
            # count == 0 is direct sunlight that never met the glass: not part
            # of the caustic, and not binned by any other estimator here
            if inside or count == 0 or d[2] > -1e-9:
                return None
            s = (RZ - p[2]) / d[2]
            if s <= 0.0:
                return None
            q = p + s * d
            if abs(q[0] - CX) > HALF or abs(q[1] - CY) > HALF:
                return None
            return (float(q[0]), float(q[1]), weight, count)
        if count >= kmax:
            return None
        count += 1
        idx = int(idx)
        if inside:
            weight *= math.exp(-absorb * float(np.linalg.norm(
                np.asarray(loc, float) - p)))
        n = shade_normal(idx, loc, nor)
        n1, n2 = (ior, 1.0) if inside else (1.0, ior)
        t, cosi = refract_vec(d, n, n1, n2)
        T = 0.0 if t is None else fresnel_T_amplitudes(cosi, n1, n2)
        p = np.asarray(loc, float)
        if t is not None and path_rng.random() < T:
            d = t / np.linalg.norm(t)
            inside = not inside
        else:
            nn = n if d @ n < 0.0 else -n
            d = d - 2.0 * (d @ nn) * nn
            d /= np.linalg.norm(d)
        skip = idx


# ---- stratified sun-disk sampling -----------------------------------------
right = np.cross(sun_dir, [0.0, 0.0, 1.0])
if np.linalg.norm(right) < 1e-6:
    right = np.cross(sun_dir, [0.0, 1.0, 0.0])
right /= np.linalg.norm(right)
up = np.cross(right, sun_dir)
up /= np.linalg.norm(up)
tan_half = math.tan(HALF_ANGLE)

lo = verts.min(axis=0)
hi = verts.max(axis=0)
ctr = 0.5 * (lo + hi)
rad = 0.5 * float(np.linalg.norm(hi - lo)) + 0.05
plane_ctr = ctr - sun_dir * (rad + 0.05)
grid = np.linspace(-rad, rad, RES)
cell = 2.0 * rad / (RES - 1)

SEED = int(argv[argv.index("--seed") + 1]) if "--seed" in argv else 20261117
rng = np.random.default_rng(SEED)
# --max-interfaces K: 2 keeps trace_one (unchanged RNG stream); K > 2 samples
# the Fresnel tree with a separate stream, so launch rays are paired.
KMAX = int(argv[argv.index("--max-interfaces") + 1]) if "--max-interfaces" in argv else 2
rng2 = np.random.default_rng(SEED + 1_000_003)
hits = []
hits_rgb = [[], [], []]
total = 0
for gx in grid:
    for gy in grid:
        # Pair the origin substeps with the sun-disk strata through a random
        # permutation. Sharing (si,sj) with the disk (the earlier code) only
        # visited the diagonal of the 4-D product, coupling launch position to
        # sun direction and biasing the convolution. The permutation keeps both
        # SUBxSUB stratifications and makes the pairing unbiased.
        perm = rng.permutation(SUB * SUB)
        for si in range(SUB):
            for sj in range(SUB):
                total += 1
                ox = (gx + (si + rng.random()) / SUB * cell - 0.5 * cell)
                oy = (gy + (sj + rng.random()) / SUB * cell - 0.5 * cell)
                o = plane_ctr + ox * right + oy * up
                # stratified disk sample (sqrt radius for uniform area)
                di, dj = divmod(int(perm[si * SUB + sj]), SUB)
                rr = tan_half * math.sqrt((di + rng.random()) / SUB)
                aa = 2.0 * math.pi * ((dj + rng.random()) / SUB)
                dd = sun_dir + rr * (math.cos(aa) * right + math.sin(aa) * up)
                dd /= np.linalg.norm(dd)
                if RGB:
                    for c, eta in enumerate(IOR_RGB):
                        r = (trace_one(o, dd, eta, ABSORB_RGB[c]) if KMAX <= 2 else
                             trace_multi(o, dd, KMAX, eta, rng2, ABSORB_RGB[c]))
                        if r is not None:
                            hits_rgb[c].append(r)
                else:
                    r = (trace_one(o, dd, absorb=ABSORB_RGB[1]) if KMAX <= 2
                         else trace_multi(o, dd, KMAX, absorb=ABSORB_RGB[1]))
                    if r is not None:
                        hits.append(r)

if RGB:
    print("REFEREE RGB rays/channel", total,
          "hits", [len(x) for x in hits_rgb],
          "IOR", [round(x, 9) for x in IOR_RGB])
    h_rgb = [np.asarray(x, float) if x else
             np.zeros((0, 3 if KMAX <= 2 else 4)) for x in hits_rgb]
    field = np.zeros((3, RES, RES), dtype=np.float64)
    for c, h_c in enumerate(h_rgb):
        if len(h_c):
            field[c], _, _ = np.histogram2d(
                h_c[:, 0], h_c[:, 1], bins=RES, weights=h_c[:, 2],
                range=[[CX - HALF, CX + HALF], [CY - HALF, CY + HALF]])
    h = None
else:
    print("REFEREE rays", total, "hits", len(hits))
    h = np.asarray(hits, float) if hits else np.zeros((0, 3 if KMAX <= 2 else 4))
    field = np.zeros((RES, RES), dtype=np.float64)
    if len(h):
        field, _, _ = np.histogram2d(h[:, 0], h[:, 1], bins=RES,
                                     weights=h[:, 2],
                                     range=[[CX - HALF, CX + HALF],
                                            [CY - HALF, CY + HALF]])
os.makedirs(OUTDIR, exist_ok=True)
np.save(os.path.join(OUTDIR, "referee_field.npy"), field)
stats = {"res": RES, "sub": SUB, "rays": total,
         "hits": (sum(len(x) for x in h_rgb) if RGB else int(len(h))),
         "frame": [CX, CY, HALF],
         "origin_cell_area": float(cell * cell), "seed": SEED}
if RGB:
    stats["rgb"] = True
    stats["wavelength_nm"] = [650, 550, 450]
    stats["ior_550"] = IOR550
    stats["ior_rgb"] = list(IOR_RGB)
    stats["absorption_per_m"] = list(ABSORB_RGB)
    stats["hits_by_channel"] = [int(len(x)) for x in h_rgb]
    stats["sum_by_channel"] = [float(x.sum()) for x in field]
    stats["tail_33_64_pct_by_channel"] = []
    stats["weight_by_interfaces_by_channel"] = []
    if KMAX > 2:
        for h_c in h_rgb:
            weights = {str(int(c)): float(h_c[h_c[:, 3] == c, 2].sum())
                       for c in np.unique(h_c[:, 3])}
            total_w = sum(weights.values())
            tail_w = sum(v for k, v in weights.items()
                         if 33 <= int(k) <= 64)
            stats["weight_by_interfaces_by_channel"].append(weights)
            stats["tail_33_64_pct_by_channel"].append(
                100.0 * tail_w / max(total_w, 1e-30))
else:
    stats["sum"] = float(field.sum())
    stats["max"] = float(field.max()) if field.size else 0.0
if KMAX > 2:
    stats["max_interfaces"] = KMAX
    if not RGB:
        stats["weight_by_interfaces"] = {
            str(int(c)): float(h[h[:, 3] == c, 2].sum())
            for c in np.unique(h[:, 3])}
with open(os.path.join(OUTDIR, "referee_stats.json"), "w") as f:
    json.dump(stats, f, indent=2)
print("REFEREE_STATS", json.dumps(stats))
