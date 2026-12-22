"""Compare the RGB mesh bake to the independent RGB referee field.

The bake is linear physical radiance (H,W,3); the independent referee is
three unnormalised wavelength-band histograms (3,H,W). This checker converts
each channel to watts using its receiver albedo and sampling cell area, then
applies the pre-registered energy and spatial-band thresholds from the scalar
dragon study independently to R, G and B.
"""
import argparse
import json
from pathlib import Path

import numpy as np


def blockmean(a, k):
    h, w = a.shape
    return a[:h // k * k, :w // k * k].reshape(
        h // k, k, w // k, k).mean(axis=(1, 3))


def band(a, k):
    b = blockmean(a, k)
    coarse = np.repeat(np.repeat(blockmean(a, 2 * k), 2, 0), 2, 1)
    return b[:coarse.shape[0], :coarse.shape[1]] - coarse


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ours", required=True, help="physical bake (H,W,3) .npy")
    ap.add_argument("--ref", required=True, help="referee field (3,H,W) .npy")
    ap.add_argument("--stats", required=True, help="referee stats JSON")
    ap.add_argument("--npz", default="out/referee/dragon_referee_87k.npz")
    ap.add_argument("--metrics", required=True, help="bake metrics JSON")
    ap.add_argument("--out", required=True, help="result JSON")
    ap.add_argument("--require-pass", action="store_true")
    args = ap.parse_args()

    ours = np.load(args.ours)
    ref_native = np.load(args.ref)
    stats = json.loads(Path(args.stats).read_text(encoding="utf-8"))
    bake = json.loads(Path(args.metrics).read_text(encoding="utf-8"))
    source = np.load(args.npz)
    if ours.ndim != 3 or ours.shape[-1] != 3:
        raise ValueError(f"bake must be HxWx3, got {ours.shape}")
    if ref_native.shape != (3, ours.shape[0], ours.shape[1]):
        raise ValueError(f"referee must be 3xHxW, got {ref_native.shape}")
    if not stats.get("rgb") or stats.get("wavelength_nm") != [650, 550, 450]:
        raise ValueError("referee stats do not identify the registered RGB bands")
    if bake.get("achromatic") or not bake.get("physical"):
        raise ValueError("bake must be chromatic and in physical units")
    bake_absorb = np.asarray(bake.get("absorption_per_m"), dtype=float)
    ref_absorb = np.asarray(stats.get("absorption_per_m"), dtype=float)
    if (bake_absorb.shape != (3,) or ref_absorb.shape != (3,)
            or not np.allclose(bake_absorb, ref_absorb, rtol=0.0, atol=1e-6)):
        raise ValueError(
            f"bake/reference absorption differs: {bake_absorb} vs {ref_absorb}")
    if int(bake.get("mesh_triangles", -1)) != len(source["tris"]):
        raise ValueError(
            f"bake mesh has {bake.get('mesh_triangles')} triangles; "
            f"referee mesh has {len(source['tris'])}")
    if (bake.get("mesh_faces_match") is not True
            or float(bake.get("mesh_vertex_max_abs_diff", float("inf"))) > 1e-5):
        raise ValueError("bake world-space mesh does not match the referee export")

    res = ours.shape[0]
    cx, cy, half = [float(v) for v in stats["frame"]]
    bake_frame = bake.get("frame_rect")
    if bake_frame is None or not np.allclose(
            np.asarray(bake_frame, dtype=float), [cx, cy, half],
            rtol=0.0, atol=1e-7):
        raise ValueError(
            f"bake frame {bake_frame} does not match referee frame "
            f"{[cx, cy, half]}")
    texel_area = (2.0 * half / res) ** 2
    cell_area = float(stats["origin_cell_area"])
    sub = int(stats["sub"])
    e_sun = float(source["sun_energy"])
    albedo = np.asarray(bake["receiver_albedo"], dtype=float)
    if albedo.shape != (3,) or np.any(albedo <= 0):
        raise ValueError(f"invalid receiver albedo: {albedo}")
    tail = stats.get("tail_33_64_pct_by_channel", [float("inf")] * 3)

    measurements = []
    for c, name in enumerate(("R", "G", "B")):
        ref = np.flipud(ref_native[c].T)
        our_w = float(ours[..., c].sum() * texel_area * np.pi / albedo[c])
        ref_w = float(ref_native[c].sum() * e_sun * cell_area / (sub * sub))
        energy = our_w / max(ref_w, 1e-30)
        correlations = {}
        for k, label, threshold in ((4, "11.5", 0.80),
                                    (8, "23.1", 0.85),
                                    (16, "46.1", 0.85)):
            ba, bb = band(ours[..., c], k), band(ref, k)
            mask = np.ones(ba.shape, dtype=bool)
            mask[:2, :2] = mask[:2, -2:] = mask[-2:, :2] = mask[-2:, -2:] = False
            r = float(np.corrcoef(ba[mask], bb[mask])[0, 1])
            correlations[label] = {"r": r, "threshold": threshold,
                                   "pass": bool(np.isfinite(r) and r >= threshold)}
        pass_energy = bool(0.85 <= energy <= 1.18)
        pass_bands = all(x["pass"] for x in correlations.values())
        channel_pass = pass_energy and pass_bands
        measurements.append({
            "channel": name, "wavelength_nm": [650, 550, 450][c],
            "bake_W": our_w, "reference_W": ref_w,
            "energy_ratio": energy, "pass_energy": pass_energy,
            "correlations": correlations, "pass": channel_pass,
            "reference_tail_33_64_percent": float(tail[c]),
            "reference_converged": bool(tail[c] < 1.0),
        })
        print(f"{name} {measurements[-1]['wavelength_nm']}nm "
              f"energy={energy:.6f} "
              f"r={correlations['11.5']['r']:.4f}/"
              f"{correlations['23.1']['r']:.4f}/"
              f"{correlations['46.1']['r']:.4f} "
              f"tail={tail[c]:.4f}% verdict="
              f"{'PASS' if channel_pass else 'MISS'}")

    reference_converged = all(m["reference_converged"] for m in measurements)
    overall = bool(reference_converged and all(m["pass"] for m in measurements))
    result = {
        "bake_depth": int(bake["max_interfaces"]),
        "reference_depth": int(stats.get("max_interfaces", 0)),
        "reference_converged_all_channels": reference_converged,
        "ior_550": float(bake["material_ior_550"]),
        "ior_rgb": bake["ior_rgb"],
        "absorption_per_m": bake["absorption_per_m"],
        "channels": measurements,
        "verdict": "PASS" if overall else "MISS",
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(result, indent=2) + "\n",
                              encoding="utf-8")
    print("RGB_REFEREE_VERDICT", result["verdict"], "wrote", args.out)
    if args.require_pass and not overall:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
