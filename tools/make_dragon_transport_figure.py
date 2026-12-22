"""Combine RGB dragon renders with matched receiver transport fields."""

from pathlib import Path

import numpy as np
from PIL import Image

from paper_figs import style

style.apply()
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]


def main():
    with np.load(ROOT / "docs/data/dragon_transport_rgb_tinted.npz") as data:
        fields_rgb = [data["bake_k2_rgb"], data["bake_k15_rgb"],
                      data["referee_k64_rgb"]]
        frame = data["frame_m"].copy()

    fields = [field.sum(axis=-1) for field in fields_rgb]
    reference = fields[-1]

    half = float(frame[2])
    fig = plt.figure(figsize=(style.FULL_MM * style.MM, 124 * style.MM))
    rows = fig.add_gridspec(2, 1, height_ratios=[0.86, 1.14], hspace=0.19,
                           left=0.045, right=0.975, bottom=0.065, top=0.935)
    beauty = rows[0].subgridspec(1, 2, wspace=0.035)
    for i, depth in enumerate((2, 15)):
        ax = fig.add_subplot(beauty[0, i])
        with Image.open(ROOT / f"docs/media/dragon_tinted_paper_k{depth}.png") as im:
            ax.imshow(np.asarray(im.convert("RGB")), interpolation="bilinear")
        ax.set_title(f"({chr(97 + i)}) Teal medium, RGB bake, K={depth}")
        ax.set_axis_off()

    # Sum the three representative bands. The fields are physical radiance;
    # show them at one shared display exposure without per-panel normalization.
    ceiling = float(np.percentile(reference[reference > 0], 99.5))
    receiver = rows[1].subgridspec(2, 3, height_ratios=[1, 0.08],
                                   hspace=0.32, wspace=0.12)
    titles = ("(c) K=2 bake\nocclusion omitted",
              "(d) K=15 bake\ninternal bounces",
              "(e) K=64 reference\nfull Fresnel tree")
    display = None
    for i, (title, field) in enumerate(zip(titles, fields)):
        ax = fig.add_subplot(receiver[0, i])
        display = ax.imshow(
            np.sqrt(np.clip(field / ceiling, 0, 1)), cmap="magma",
            interpolation="nearest", origin="upper",
            extent=(-half, half, -half, half), vmin=0, vmax=1)
        ax.set_title(title, pad=2, fontsize=7.2, linespacing=0.95)
        tick_labels = (f"-{half:.2f}", "0", f"{half:.2f}")
        ax.set_xticks((-half, 0, half), tick_labels)
        ax.set_yticks((-half, 0, half), tick_labels)
        ax.set_xlabel("receiver x (m)", labelpad=1)
        if i == 0:
            ax.set_ylabel("receiver y (m)", labelpad=1)
        else:
            ax.set_yticklabels([])
        ax.tick_params(labelsize=6.5, length=2, pad=1)
        ax.set_aspect("equal")

    cax = fig.add_subplot(receiver[1, :])
    cb = fig.colorbar(display, cax=cax, orientation="horizontal",
                      ticks=(0, 0.5, 1))
    cb.set_label(r"$\sqrt{L_{RGB}/L_{99.5}}$", labelpad=1, fontsize=7)
    cb.ax.tick_params(labelsize=6.5, length=2, pad=1)
    output = ROOT / "docs/paper/figures/fig13_dragon_transport.pdf"
    style.save(fig, str(output), width_mm=style.FULL_MM)
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
