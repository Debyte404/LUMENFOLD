"""Package the matched RGB dragon bakes and independent reference for the paper."""
import json
import argparse
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SOURCE_NPZ = ROOT / "out" / "referee" / "dragon_referee_87k.npz"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="dragon_rgb",
                    help="shared prefix for review and K=64 referee outputs")
    ap.add_argument("--out", default="docs/data/dragon_transport_rgb.npz")
    args = ap.parse_args()
    review = ROOT / "out" / "review"
    referee = ROOT / "out" / "referee" / f"{args.tag}_k64"
    output = ROOT / args.out
    stats = json.loads((referee / "referee_stats.json").read_text())
    source = np.load(SOURCE_NPZ)
    ref = np.load(referee / "referee_field.npy")
    bake_fields = []
    metric_files = []
    comparisons = []
    for depth in (2, 15):
        bake = json.loads((review / f"{args.tag}_k{depth}_metrics.json").read_text())
        compare = json.loads((review / f"{args.tag}_k{depth}_compare.json").read_text())
        field = np.load(review / f"{args.tag}_k{depth}_field.npy")
        if field.ndim != 3 or field.shape[-1] != 3:
            raise ValueError(f"K={depth} field must be HxWx3, got {field.shape}")
        if not np.isfinite(field).all():
            raise ValueError(f"K={depth} field contains non-finite values")
        if not np.allclose(bake["frame_rect"], stats["frame"], rtol=0, atol=1e-7):
            raise ValueError(f"K={depth} bake and referee frames differ")
        bake_fields.append(field)
        metric_files.append(bake)
        comparisons.append(compare)

    if ref.shape != (3, 512, 512) or not stats.get("rgb"):
        raise ValueError(f"unexpected K=64 RGB reference shape {ref.shape}")
    if not all(item.get("reference_converged_all_channels") for item in comparisons):
        raise ValueError("one or more comparison records lacks a converged RGB reference")

    # Convert the independent histogram counts into receiver radiance with the
    # exact source energy, launch cell area and measured receiver albedo.
    cx, cy, half = [float(v) for v in stats["frame"]]
    res = int(stats["res"])
    texel_area = (2 * half / res) ** 2
    cell_area = float(stats["origin_cell_area"])
    sub = int(stats["sub"])
    e_sun = float(source["sun_energy"])
    albedo = np.asarray(metric_files[1]["receiver_albedo"], dtype=float)
    ref_rgb = np.stack([np.flipud(ref[c].T) for c in range(3)], axis=-1)
    ref_rgb = ref_rgb * (e_sun * cell_area / (sub * sub * texel_area))
    ref_rgb *= albedo[None, None, :] / np.pi

    energy = np.asarray([
        [channel["energy_ratio"] for channel in item["channels"]]
        for item in comparisons], dtype=float)
    corr = np.asarray([
        [[channel["correlations"][scale]["r"]
          for scale in ("11.5", "23.1", "46.1")]
         for channel in item["channels"]]
        for item in comparisons], dtype=float)
    tails = np.asarray(stats["tail_33_64_pct_by_channel"], dtype=float)
    ior = np.asarray(metric_files[1]["ior_rgb"], dtype=float)

    output.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        output,
        bake_k2_rgb=bake_fields[0],
        bake_k15_rgb=bake_fields[1],
        referee_k64_rgb=ref_rgb,
        frame_m=np.asarray(stats["frame"], dtype=float),
        wavelength_nm=np.asarray([650, 550, 450], dtype=int),
        ior_rgb=ior,
        absorption_per_m=np.asarray(metric_files[1]["absorption_per_m"], dtype=float),
        receiver_albedo=albedo,
        tail_33_64_pct_by_channel=tails,
        energy_ratios=energy,
        correlations=corr,
        bake_depths=np.asarray([2, 15], dtype=int),
        spatial_scales_mm=np.asarray([11.5, 23.1, 46.1], dtype=float),
    )
    print(f"wrote {output}")
    print(f"K=2 verdict: {comparisons[0]['verdict']}")
    print(f"K=15 verdict: {comparisons[1]['verdict']}")
    print("energy ratios (K2/K15 x RGB):", energy.tolist())
    print("correlations (K2/K15 x RGB x scale):", corr.tolist())
    print("reference tail percentages (RGB):", tails.tolist())


if __name__ == "__main__":
    main()
