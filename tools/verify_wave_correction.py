"""verify_wave_correction.py — independent verification of the physics at the
heart of the method, which until now has been asserted rather than tested.

The solver's whole "wave-corrected" claim rests on three things:

  A. near a fold, the light field's intensity really follows an Airy function;
  B. the fold's spatial scale goes as lambda^(2/3), which is why the code sets
     fringe width w = airy_scale * (lambda/550)^(2/3);
  C. the showcase runtime amplitude formula, (1/pi) * int_0^12
     cos(t^3/3 - u t) dt, really equals the Airy function.  The header
     table kAiryLUT is a different path and is checked by
     tools/check_airy_lut.py.

Each is checked here against an independent computation, not against the code's
own output.

A is checked by doing the fold diffraction integral from scratch - the field
behind a wavefront with a cubic phase term, which is the canonical fold - and
comparing the result with Ai^2. B is checked by redoing that integral at several
wavelengths for a fixed geometry and fitting the exponent. C is checked against
scipy's Airy implementation.

Run:  python tools/verify_wave_correction.py
"""
import numpy as np
from scipy.special import airy


def airy_lut_as_cpp(u):
    """Reproduce the showcase runtime amplitude formula exactly."""
    S = 4000
    h = 12.0 / S
    t = np.arange(S + 1) * h
    w = np.ones(S + 1)
    w[1:-1:2] = 4.0
    w[2:-1:2] = 2.0
    out = np.empty_like(np.asarray(u, dtype=float))
    for i, uu in enumerate(np.atleast_1d(u)):
        out[i] = np.sum(w * np.cos(t ** 3 / 3.0 - uu * t)) * h / 3.0 / np.pi
    return out


def fold_intensity(x, lam, c, n_rho=120001):
    """Independent fold diffraction integral, chunked.

    A cubic-phase wavefront is the canonical fold:

        u(x) = int_{-1}^{1} exp( i (2 pi / lam) [ c rho^3 / 6 + rho x ] ) d rho

    Sampling matters: the phase turns over 2x/lam cycles across the pupil, so the
    window has to stay within a few Airy scales of the fold or the trapezoid rule
    aliases and the "pattern" is pure numerical noise. That mistake was made
    first, and it produced a peak at the edge of the array 20 Airy scales away.
    """
    rho = np.linspace(-1.0, 1.0, n_rho)
    k = 2.0 * np.pi / lam
    out = np.empty_like(x)
    step = 16
    for s0 in range(0, len(x), step):
        xs = x[s0:s0 + step]
        ph = k * (np.outer(xs, rho) + c * (rho ** 3)[None, :] / 6.0)
        out[s0:s0 + step] = np.abs(np.trapezoid(np.exp(1j * ph), rho, axis=1)) ** 2
    return out


def airy_scale(lam, c):
    """Spatial scale of the fold pattern, from the canonical mapping.

    Setting rho = alpha s and matching the cubic term to s^3/3 gives
    alpha = (2/(k c))^(1/3), so the canonical variable is
        Xc = x * k^(2/3) * 2^(1/3) * c^(-1/3)      hence  x ~ lam^(2/3) c^(1/3)
    which is exactly the lambda^(2/3) dependence the solver's dispersion uses.
    Xc is the Lean canonicalX; the paper's coordinate is X = -Xc.
    """
    k = 2.0 * np.pi / lam
    return 1.0 / (k ** (2.0 / 3.0) * 2.0 ** (1.0 / 3.0) * c ** (-1.0 / 3.0))


def main():
    print("=== C. does the showcase runtime amplitude formula equal Ai? ===")
    us = np.linspace(0.0, 12.0, 200)
    mine = airy_lut_as_cpp(us)
    ref = airy(-us)[0]                      # Ai(-u): the bright side of a fold
    # the C++ table is normalised by its own maximum
    scale = mine.max() / ref.max()
    err = np.abs(mine / mine.max() - ref * scale / (ref.max() * scale)).max()
    print(f"  compared at {len(us)} points over u in [0,12]")
    print(f"  max |LUT/peak - Ai(-u)/peak| = {err:.3e}")
    zero_ref = 2.338107410459767
    print(f"  nearest 200-point sample to zero: u = "
          f"{us[np.argmin(np.abs(mine[:60]))]:.4f} (analytic {zero_ref:.4f})")
    # find where the reference crosses zero going positive
    idx = np.where(np.diff(np.sign(ref)) != 0)[0]
    print(f"  reference's first sign change at u = {us[idx[0]]:.4f} "
          f"(analytic 2.3381)")
    print(f"  LUT's first sign change at u = "
          f"{us[np.where(np.diff(np.sign(mine)) != 0)[0][0]]:.4f}")
    # the coarse grid cannot resolve the root; evaluate the formula finely
    uf = np.linspace(2.2, 2.5, 4001)
    mf = airy_lut_as_cpp(uf)
    idxf = np.where(np.diff(np.sign(mf)) != 0)[0]
    if len(idxf):
        i0 = int(idxf[0])
        root = uf[i0] - mf[i0] * (uf[i0 + 1] - uf[i0]) / (mf[i0 + 1] - mf[i0])
        print(f"  fine-grid sign change at u = {root:.4f} (analytic 2.3381)")

    print()
    print("=== A. is the fold pattern really Ai^2? ===")
    lam, c = 550e-9, 1e-3
    d = airy_scale(lam, c)
    x = np.linspace(-3.2 * d, 1.6 * d, 400)
    I = fold_intensity(x, lam, c)
    # The continuous integral with phase k(x rho + c rho^3/6) is Ai(Xc) with
    # Xc = x/d (the Lean canonicalX).  The paper's canonical coordinate is
    # X_paper = -Xc, so the peak is at Xc = -1.0188, i.e. X_paper = +1.0188.
    Xc = x / d
    ref = airy(Xc)[0] ** 2
    # compare SHAPE, normalised at the peak: no free scale factors beyond the
    # analytic mapping above
    In = I / I.max()
    Rn = ref / ref.max()
    err = np.abs(In - Rn).mean()
    errmax = np.abs(In - Rn).max()
    print(f"  lambda {lam*1e9:.0f} nm, cubic coefficient {c:.1e}")
    print(f"  analytic fold scale d = {d*1e6:.1f} um; window "
          f"[{x[0]*1e6:.0f}, {x[-1]*1e6:.0f}] um, {len(x)} points")
    print(f"  computed peak at x = {x[np.argmax(I)]*1e6:+.1f} um  "
          f"(Xc = x/d = {Xc[np.argmax(I)]:+.2f}; Ai(Xc)^2 peaks at Xc = -1.0188; "
          f"paper X = -Xc = {-(Xc[np.argmax(I)]):+.2f})")
    print(f"  mean |I/peak - Ai(Xc)^2/peak| = {err:.4f} "
          f"(max {errmax:.4f}; no alignment)")
    i1 = np.argmax(I)
    seg = I[:i1]
    mins = np.where((seg[1:-1] < seg[:-2]) & (seg[1:-1] < seg[2:]))[0] + 1
    j = int(mins[-1]) if len(mins) else i1
    print(f"  first lit-side minimum at Xc = {Xc[j]:+.3f}  "
          f"(Ai(Xc)^2's first zero Xc = -2.3381)")

    print()
    print("=== B. does the fringe scale really go as lambda^(2/3)? ===")
    lams = np.array([450e-9, 550e-9, 650e-9])
    cB = 1e-2

    # Fixed physical grid (same x samples for all wavelengths): the independent
    # exponent measurement.  The window is not scaled by d(lambda).
    dmax = max(airy_scale(L, cB) for L in lams)
    xf = np.linspace(-3.2 * dmax, 1.6 * dmax, 1600)
    widths_f = []
    for L in lams:
        II = fold_intensity(xf, L, cB)
        ip = int(np.argmax(II))
        seg = II[:ip]
        mins = np.where((seg[1:-1] < seg[:-2]) & (seg[1:-1] < seg[2:]))[0] + 1
        jj = int(mins[-1]) if len(mins) else ip
        widths_f.append(abs(xf[jj] - xf[ip]))
    widths_f = np.array(widths_f)
    fit_f = np.polyfit(np.log(lams), np.log(widths_f), 1)[0]
    dev_f = (fit_f - 2/3) / (2/3) * 100
    print(f"  fixed physical grid, c = {cB:.0e} m "
          f"(T_p ~ 39), 1600 points, same x samples:")
    print(f"    widths {[f'{w*1e6:.3f}' for w in widths_f]} um; "
          f"fitted exponent {fit_f:.4f} ({dev_f:+.1f}% vs 2/3)")

    # Analytic Ai(Xc)^2 on the SAME fixed grid: isolates the finite-pupil
    # shift from the discrete estimator.
    widths_a = []
    for L in lams:
        dd = airy_scale(L, cB)
        IIa = np.abs(airy(xf / dd)[0]) ** 2
        ip = int(np.argmax(IIa))
        seg = IIa[:ip]
        mins = np.where((seg[1:-1] < seg[:-2]) & (seg[1:-1] < seg[2:]))[0] + 1
        jj = int(mins[-1]) if len(mins) else ip
        widths_a.append(abs(xf[jj] - xf[ip]))
    widths_a = np.array(widths_a)
    fit_a = np.polyfit(np.log(lams), np.log(widths_a), 1)[0]
    dev_a = (fit_a - 2/3) / (2/3) * 100
    print(f"    analytic Ai^2 control on the same grid: "
          f"exponent {fit_a:.4f} ({dev_a:+.1f}% vs 2/3)")

    # d(lambda)-scaled 400-point grid: a coordinate-scaling check, not an
    # independent exponent (the sampling itself carries the lambda^(2/3)).
    widths = []
    for L in lams:
        dd = airy_scale(L, cB)
        xx = np.linspace(-3.2 * dd, 1.6 * dd, 400)
        II = fold_intensity(xx, L, cB)
        ip = int(np.argmax(II))
        seg = II[:ip]
        mins = np.where((seg[1:-1] < seg[:-2]) & (seg[1:-1] < seg[2:]))[0] + 1
        jj = int(mins[-1]) if len(mins) else ip
        widths.append(abs(xx[jj] - xx[ip]))
    widths = np.array(widths)
    fit = np.polyfit(np.log(lams), np.log(widths), 1)[0]
    print(f"  d-scaled 400-point grid (coordinate-scaling check): "
          f"exponent {fit:.4f}")

    # Weak fold c=1e-3 on the same fixed-grid protocol: the finite-pupil
    # shift of the broad peak is stronger there.  Two resolutions show the
    # trend.
    cW = 1e-3
    dmax_w = max(airy_scale(L, cW) for L in lams)
    for npts in (1600, 3200):
        xw = np.linspace(-3.2 * dmax_w, 1.6 * dmax_w, npts)
        widths_w = []
        for L in lams:
            II = fold_intensity(xw, L, cW)
            ip = int(np.argmax(II))
            seg = II[:ip]
            mins = np.where((seg[1:-1] < seg[:-2]) & (seg[1:-1] < seg[2:]))[0] + 1
            jj = int(mins[-1]) if len(mins) else ip
            widths_w.append(abs(xw[jj] - xw[ip]))
        fit_w = np.polyfit(np.log(lams), np.log(np.array(widths_w)), 1)[0]
        print(f"  weak fold c = {cW:.0e} m (T_p ~ 18), fixed {npts} grid: "
              f"exponent {fit_w:.4f} (finite-pupil-limited)")


if __name__ == "__main__":
    main()
