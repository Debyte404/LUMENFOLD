"""Combine matched dragon renders with the three recorded receiver fields."""

from pathlib import Path

import numpy as np
from PIL import Image

from paper_figs import style

style.apply()
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]


def main():
    with np.load(ROOT / "docs/data/dragon_transport.npz") as data:
        reference = np.flipud(data["referee_k64_xy"].T)
        fields = [data["bake_k2"], data["bake_k15"], reference]
        ratios = [*data["power_ratios"], 1.0]

    fig = plt.figure(figsize=(style.FULL_MM * style.MM, 117 * style.MM))
    rows = fig.add_gridspec(2, 1, height_ratios=[0.95, 1], hspace=0.16,
                           left=0.023, right=0.977, bottom=0.045, top=0.935)
    beauty = rows[0].subgridspec(1, 2, wspace=0.035)
    for i, depth in enumerate((2, 15)):
        ax = fig.add_subplot(beauty[0, i])
        with Image.open(ROOT / f"docs/media/dragon_paper_k{depth}.png") as im:
            ax.imshow(np.asarray(im.convert("RGB")), interpolation="bilinear")
        ax.set_title(f"({chr(97 + i)}) Scene render, {depth} interfaces")
        ax.set_axis_off()

    # Convert to fractions of the same total reference power per texel.
    # Reference counts are proportional to power. The bake ratios retain
    # the measured integrated power difference instead of erasing it.
    ceiling = float(np.percentile(reference[reference > 0], 99.5)) / reference.sum()
    receiver = rows[1].subgridspec(1, 3, wspace=0.035)
    titles = ("(c) Bake, 2 interfaces", "(d) Bake, 15 interfaces",
              "(e) Reference, 64 interfaces")
    for i, (title, field, ratio) in enumerate(zip(titles, fields, ratios)):
        ax = fig.add_subplot(receiver[0, i])
        power = field * (ratio / field.sum())
        ax.imshow(np.sqrt(np.clip(power / ceiling, 0, 1)), cmap="gray",
                  interpolation="bilinear", vmin=0, vmax=1)
        ax.set_title(title)
        ax.set_axis_off()

    output = ROOT / "docs/paper/figures/fig13_dragon_transport.pdf"
    style.save(fig, str(output), width_mm=style.FULL_MM)
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
