"""Figure 1: an axial ray section and an independent plan-view trace."""
from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, Rectangle

import fig1_geometry as G
import verify_ray_map as V
from paper_figs import palette, style

style.apply()
import matplotlib.pyplot as plt


def main():
    fig, (ax, plan) = plt.subplots(
        1, 2, figsize=(style.FULL_MM * style.MM, 74 * style.MM),
        gridspec_kw={"width_ratios": [1.65, 1], "wspace": 0.32})
    fig.subplots_adjust(left=0.08, right=0.98, top=0.90, bottom=0.16)

    outer, inner, height, water = 1000 * np.array([G.R_OUT, G.R_IN, G.H_GLASS, G.WATER])
    for x in (-outer, inner):
        ax.add_patch(Rectangle((x, 0), outer - inner, height,
                               facecolor="0.86", edgecolor=palette.INK, lw=0.65))
    ax.add_patch(Rectangle((-inner, 0), 2 * inner, water,
                           facecolor="#e3f1f8", edgecolor=palette.METHOD["ours"], lw=0.55))
    ax.plot([-90, 123], [0, 0], color=palette.INK, lw=1.1)
    for entry in (69, 78, 87):
        b = (entry / 1000 - G.Z_AT_B0) / G.DZ_DB
        points, landing = G.path(b)
        points = np.asarray(points) * 1000
        if landing is None or len(points) < 5 or abs(points[3, 0]) > inner:
            raise ValueError(f"Selected ray does not enter the flat water surface: {entry} mm")
        points[0] = points[1] - 55 * G.D
        ax.plot(*points.T, color=palette.METHOD["ours"], lw=0.95)
        ax.plot(*points[1:-1].T, "o", ms=2, color=palette.METHOD["ours"])
        a = points[0] + 0.4 * (points[1] - points[0])
        ax.annotate("", xy=a + 7 * G.D, xytext=a, arrowprops={
            "arrowstyle": "->", "color": palette.METHOD["ours"], "lw": 0.85})

    ax.text(-81, 129, "Parallel illumination", color=palette.METHOD["ours"])
    ax.annotate("3.5 mm glass", xy=(outer - 1.75, 71), xytext=(53, 105),
                arrowprops={"arrowstyle": "-", "lw": 0.55}, ha="left")
    ax.annotate("Receiver", xy=(101, 0), xytext=(97, 16),
                arrowprops={"arrowstyle": "-", "lw": 0.55}, ha="center")
    ax.set(title="(a) Axial section, flat surface", xlabel="Along illumination azimuth (mm)",
           ylabel="Height (mm)", xlim=(-93, 125), ylim=(-6, 140), aspect="equal")
    ax.set_xticks([-70, -35, 0, 35, 70, 105])
    ax.set_yticks([0, 30, 59.4, 90, 120])
    ax.set_yticklabels(["0", "30", "59.4", "90", "120"])

    grid = V.to_grid(*V.trace()[:2])
    extent = 1000 * V.EXT
    plan.imshow((grid / grid.max()) ** 0.4, extent=[-extent, extent, -extent, extent],
                cmap=palette.RAMP_FIELD, interpolation="nearest")
    plan.add_patch(Circle((0, 0), outer, fill=False, ec="white", lw=0.75))
    azimuth = V.SUN[:2] / np.linalg.norm(V.SUN[:2])
    a, b = -140 * azimuth, -48 * azimuth
    plan.annotate("", xy=b, xytext=a, arrowprops={"arrowstyle": "->", "color": "white", "lw": 0.9})
    plan.set(title="(b) Receiver, rippled surface", xlabel="$x$ (mm)", ylabel="$y$ (mm)")
    plan.set_xticks([-160, -80, 0, 80, 160])
    plan.set_yticks([-160, -80, 0, 80, 160])

    style.fit(fig)
    output = Path(__file__).resolve().parents[1] / "docs/paper/figures/fig1_scene.pdf"
    style.save(fig, str(output), width_mm=style.FULL_MM)
    plt.close(fig)
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
