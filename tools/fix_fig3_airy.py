"""Figure 3: signed canonical Airy profile and cumulative intensity."""
from pathlib import Path

import numpy as np
from scipy.special import airy

from paper_figs import palette, style

style.apply()
import matplotlib.pyplot as plt


def cumulative_airy_intensity(x):
    """Antiderivative of Ai(x)^2, using Ai''(x) = x Ai(x)."""
    ai, derivative, _, _ = airy(x)
    return x * ai**2 - derivative**2


def main():
    fig, (profile, tail) = plt.subplots(
        1, 2, figsize=(style.FULL_MM * style.MM, 61 * style.MM))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.16, top=0.76, wspace=0.40)
    u = np.linspace(-4, 8, 2401)
    intensity = airy(-u)[0] ** 2
    peak = 1.01879297
    profile.axvspan(-4, 0, color=palette.PANEL)
    profile.axvline(0, color=palette.RULE, lw=0.75, ls=":")
    profile.plot(u[u <= 0], intensity[u <= 0], color=palette.INK_SOFT, ls="--")
    profile.plot(u[u >= 0], intensity[u >= 0], color=palette.METHOD["ours"])
    profile.plot(peak, airy(-peak)[0] ** 2, "o", color=palette.METHOD["ours"])
    profile.text(-3.8, 0.32, "Shadow")
    profile.text(3.7, 0.32, "Illuminated")
    profile.annotate("First maximum", xy=(peak, airy(-peak)[0] ** 2), xytext=(2.8, 0.258),
                     arrowprops={"arrowstyle": "-", "lw": 0.55})
    profile.set_title("(a) Canonical profile", y=1.22)
    profile.set(xlabel="Signed fold coordinate $u$",
                ylabel=r"$|\mathrm{Ai}(-u)|^2$", xlim=(-4, 8), ylim=(0, 0.36))

    limit = np.geomspace(1, 5000, 450)
    integral = cumulative_airy_intensity(limit) - cumulative_airy_intensity(-limit)
    tail.plot(limit, integral, color=palette.METHOD["ours"], label="Airy integral")
    tail.plot(limit, np.sqrt(limit) / np.pi, color=palette.INK, ls="--",
              label=r"Asymptote $\sqrt{L}/\pi$")
    tail.set_title("(b) Cumulative intensity", y=1.22)
    tail.set(xlabel="$L$ (symmetric truncation)",
             ylabel="Integral over $[-L,L]$", xscale="log", yscale="log")
    tail.legend(loc="lower center", bbox_to_anchor=(0.5, 1.015),
                ncol=2, frameon=False, columnspacing=1.0)
    style.polish(tail)
    style.fit(fig)
    output = Path(__file__).resolve().parents[1] / "docs/paper/figures/fig3_airy.pdf"
    style.save(fig, str(output), width_mm=style.FULL_MM)
    plt.close(fig)
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
