"""sphere_truth.py -- mesh-free ground truth for the glass-sphere caustic.

Exact ray-sphere intersection, closed-form Snell and unpolarized Fresnel, the
same two-interface model as the referee and the bake (one entry, one exit, TIR
dropped, no internal bounces). No mesh, no BVH, no project imports: numpy only.
Sun model: per-ray disk sampling (uniform in the cone of half-angle angle/2).

  python audit/sphere_truth.py [--res 512] [--n-side 4096] [--seed 7]

Reads the sun, receiver, frame and IOR from out/referee/sphere_referee.npz
(sphere centre and radius are fitted from its vertices). Writes
out/referee/sphere_truth/{truth_field_W.npy, truth_stats.json}, where
truth_field_W[i, j] is the power (W) landing in histogram bin (x_i, y_j),
the same (x, y) layout as the referee's histogram2d.
"""
import json
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[1:]


def arg(name, default, cast):
    return cast(argv[argv.index(name) + 1]) if name in argv else default


RES = arg("--res", 512, int)
NS = arg("--n-side", 4096, int)
SEED = arg("--seed", 7, int)
# --max-interfaces K: 2 = the two-interface model (unchanged code path and RNG
# stream); K > 2 samples the full Fresnel tree up to K interfaces.
K = arg("--max-interfaces", 2, int)
OUTDIR = os.path.join(ROOT, "out", "referee", arg("--out", "sphere_truth", str))

d = np.load(os.path.join(ROOT, "out", "referee", "sphere_referee.npz"))
verts = d["verts"].astype(float)
C = verts.mean(axis=0)
R = float(np.linalg.norm(verts - C, axis=1).max())   # vertices lie ON the sphere
S = d["sun_dir"].astype(float)
S /= np.linalg.norm(S)
E_SUN = float(d["sun_energy"])
HALF_ANGLE = math.radians(float(d["sun_angle_deg"])) / 2.0
RZ = float(d["receiver_z"])
CX, CY, HALF = [float(x) for x in d["frame_rect"]]
N = float(d["ior"])
print("TRUTH centre", C.round(6), "R", R, "n", N, "frame", (CX, CY, HALF))

# launch square perpendicular to the sun, covering the sphere plus the cone
a = np.cross(S, [0.0, 0.0, 1.0])
a /= np.linalg.norm(a)
b = np.cross(a, S)
half_l = R * 1.05 + 0.01
cell = 2.0 * half_l / NS
tan_h = math.tan(HALF_ANGLE)


def fresnel_T(cosi, n1, n2):
    s2 = (n1 / n2) ** 2 * (1.0 - cosi ** 2)
    ok = s2 < 1.0
    ct = np.sqrt(np.clip(1.0 - s2, 0.0, 1.0))
    rs = (n1 * cosi - n2 * ct) / (n1 * cosi + n2 * ct)
    rp = (n2 * cosi - n1 * ct) / (n2 * cosi + n1 * ct)
    return np.where(ok, 1.0 - 0.5 * (rs ** 2 + rp ** 2), 0.0), ok


def refract(dv, nv, n1, n2):
    """nv points INTO the incident medium (against dv)."""
    cosi = -np.einsum("ij,ij->i", dv, nv)
    eta = n1 / n2
    k = 1.0 - eta * eta * (1.0 - cosi * cosi)
    ok = k >= 0.0
    t = eta * dv + (eta * cosi - np.sqrt(np.clip(k, 0.0, None)))[:, None] * nv
    return t, cosi, ok


def hit_sphere(o, dv, far):
    oc = o - C
    bq = np.einsum("ij,ij->i", oc, dv)
    cq = np.einsum("ij,ij->i", oc, oc) - R * R
    disc = bq * bq - cq
    ok = disc > 0.0
    sq = np.sqrt(np.clip(disc, 0.0, None))
    t = -bq + sq if far else -bq - sq
    return t, ok & (t > 0.0)


def reflect(dv, nv):
    return dv - 2.0 * np.einsum("ij,ij->i", dv, nv)[:, None] * nv


def land(p, e):
    """Project air rays to the receiver plane; rays that never reach it get
    a far-away point (dropped by the frame test)."""
    ok = e[:, 2] < -1e-9
    s = (RZ - p[:, 2]) / np.where(ok, e[:, 2], -1.0)
    ok &= s > 0.0
    q = p + s[:, None] * e
    q[~ok] = 1e9
    return q


def multi_interface(p1, dv, n1):
    """Full Fresnel tree, sampled: at each interface reflect with probability
    R (always on TIR), else transmit; weight stays 1. The sphere is convex, so
    an air ray never meets it again. Returns (landing xy, weight, interfaces)."""
    m = len(p1)
    qs, ws, ns = [], [], []
    # interface 1: entry
    t, cos1, ok1 = refract(dv, n1, 1.0, N)
    T1, _ = fresnel_T(cos1, 1.0, N)
    go_in = ok1 & (rng2.random(m) < T1)
    out = ~go_in                                     # external reflection
    if out.any():
        e = reflect(dv[out], n1[out])
        qs.append(land(p1[out], e)[:, :2]); ns.append(np.full(out.sum(), 1))
    p = p1[go_in]
    d_in = t[go_in] / np.linalg.norm(t[go_in], axis=1, keepdims=True)
    c = 1
    while len(p) and c < K:
        tt, _ = hit_sphere(p, d_in, far=True)
        p = p + tt[:, None] * d_in
        c += 1
        nin = -(p - C) / R                           # points into the glass
        e, cosi, ok = refract(d_in, nin, N, 1.0)
        T, _ = fresnel_T(cosi, N, 1.0)
        leave = ok & (rng2.random(len(p)) < T)
        if leave.any():
            qs.append(land(p[leave], e[leave])[:, :2])
            ns.append(np.full(leave.sum(), c))
        stay = ~leave
        d_in = reflect(d_in[stay], nin[stay])
        p = p[stay]
    if not qs:
        return np.zeros((0, 2)), np.zeros(0), np.zeros(0, int)
    q = np.concatenate(qs)
    return q, np.ones(len(q)), np.concatenate(ns)


rng = np.random.default_rng(SEED)
rng2 = np.random.default_rng(SEED + 1_000_003)   # path choices only (K > 2)
by_count = {}
H = np.zeros((RES, RES))
rays = 0
landed = 0
inter_W = 0.0
ray_W = E_SUN * cell * cell
rows = max(1, 2_000_000 // NS)
for i0 in range(0, NS, rows):
    i1 = min(NS, i0 + rows)
    gi, gj = np.meshgrid(np.arange(i0, i1), np.arange(NS), indexing="ij")
    u = -half_l + (gi.ravel() + rng.random(gi.size)) * cell
    v = -half_l + (gj.ravel() + rng.random(gj.size)) * cell
    m = u.size
    rays += m
    o = C - S * (R + 0.5) + u[:, None] * a + v[:, None] * b
    rr = tan_h * np.sqrt(rng.random(m))
    ph = 2.0 * math.pi * rng.random(m)
    dv = S + rr[:, None] * (np.cos(ph)[:, None] * a + np.sin(ph)[:, None] * b)
    dv /= np.linalg.norm(dv, axis=1, keepdims=True)
    t1, ok = hit_sphere(o, dv, far=False)
    inter_W += float(ok.sum()) * ray_W
    o, dv, t1 = o[ok], dv[ok], t1[ok]
    p1 = o + t1[:, None] * dv
    n1 = (p1 - C) / R                              # outward = into air
    if K > 2:
        q, w, nif = multi_interface(p1, dv, n1)
        keep = (np.abs(q[:, 0] - CX) <= HALF) & (np.abs(q[:, 1] - CY) <= HALF)
        landed += int(keep.sum())
        for c in np.unique(nif[keep]):
            sel = keep & (nif == c)
            by_count[int(c)] = by_count.get(int(c), 0.0) + float(w[sel].sum()) * ray_W
        h, _, _ = np.histogram2d(q[keep, 0], q[keep, 1], bins=RES,
                                 weights=w[keep] * ray_W,
                                 range=[[CX - HALF, CX + HALF], [CY - HALF, CY + HALF]])
        H += h
        continue
    t, cos1, ok1 = refract(dv, n1, 1.0, N)
    T1, _ = fresnel_T(cos1, 1.0, N)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    t2, okb = hit_sphere(p1, t, far=True)          # chord: exit is the far root
    keep = ok1 & okb
    p2 = p1 + t2[:, None] * t
    n2 = -(p2 - C) / R                             # into the glass (incident)
    e, cos2, ok2 = refract(t, n2, N, 1.0)
    T2, _ = fresnel_T(cos2, N, 1.0)
    keep &= ok2 & (np.abs(e[:, 2]) > 1e-9)
    s = (RZ - p2[:, 2]) / np.where(np.abs(e[:, 2]) > 1e-9, e[:, 2], 1.0)
    keep &= s > 0.0
    q = p2 + s[:, None] * e
    keep &= (np.abs(q[:, 0] - CX) <= HALF) & (np.abs(q[:, 1] - CY) <= HALF)
    w = (T1 * T2)[keep] * ray_W
    landed += int(keep.sum())
    h, _, _ = np.histogram2d(q[keep, 0], q[keep, 1], bins=RES, weights=w,
                             range=[[CX - HALF, CX + HALF], [CY - HALF, CY + HALF]])
    H += h

os.makedirs(OUTDIR, exist_ok=True)
np.save(os.path.join(OUTDIR, "truth_field_W.npy"), H)
st = {"res": RES, "n_side": NS, "rays": rays, "landed": landed,
      "frame": [CX, CY, HALF], "centre": C.tolist(), "radius": R, "ior": N,
      "power_in_frame_W": float(H.sum()), "intercepted_W": inter_W,
      "seed": SEED}
if K > 2:
    st["max_interfaces"] = K
    st["power_by_interfaces_W"] = {str(k): v for k, v in sorted(by_count.items())}
json.dump(st, open(os.path.join(OUTDIR, "truth_stats.json"), "w"), indent=2)
print("TRUTH_STATS", json.dumps(st))
