"""fringe_scale.py - the fringe-width reference used for scale labels.

Our field softens the caustic near its folds with an Airy profile of width
`airy_scale`, currently 0.0015 m. That number was chosen for VISIBILITY (it keeps
at least 3 pixels per fringe at the bake resolution) and is documented as such.

An earlier version of this tool called the value below a "physical fringe
scale". That is not established: it fitted a cubic to a fixed-height 1-D slice
of the map (z0 = 0.045 m) at a point where the 2-D Jacobian determinant does
not vanish, so the point is not a fold of the 2-D map. The 2-D determinant is
zero along a curve in (phi, z0), and its local fold strength varies along that
curve (and degenerates at cusp points). We therefore keep the old number only
as an order-of-magnitude *heuristic reference width* for display-exaggeration
labels, not as a prediction of a physical fringe spacing.

The heuristic uses the wavefront's cubic term. Near a fold the ray map behaves
as x(phi) ~ x_f + (1/6) c3 (phi - phi_f)^3, and the canonical fold diffraction
width used by the paper's Eq. 14 is

    d = lam^(2/3) c^(1/3) / (2 pi^(2/3))

with c taken from the old cubic projection (tools/analytic_caustic.py). An
earlier draft used the dimensionally mismatched heuristic
delta = (lam^2 / (2 |c3|))^(1/3), which gave 123 um; that value is withdrawn and
printed below only for the record. This tool also checks the 2-D Jacobian at the
old point and reports the curvature diagnostic that was previously quoted.

Run:  python tools/fringe_scale.py
"""
import numpy as np

from analytic_caustic import R, SUN, glass_index, hit

LAM = 550e-9      # metres
AIRED = 0.0015    # what the renderer actually uses (metres)


def main():
    n = glass_index(550.0)
    print("=== heuristic fringe-width reference (not a validated physical scale) ===")
    print(f"  wavelength {LAM*1e9:.0f} nm, cylinder radius {R*1000:.1f} mm, "
          f"n = {n:.4f}")

    # find the old 1-D minimum-speed azimuth on the fixed z0=0.045 slice, then fit
    # the local cubic; this is NOT a fold of the 2-D map (check below).
    phis = np.linspace(np.radians(150), np.radians(260), 200001)
    _rows = []
    for p in phis:
        h = hit(p, n)
        _rows.append(h if h is not None else np.array([np.nan, np.nan]))
    pts = np.array(_rows)
    d = np.gradient(pts, phis, axis=0)
    speed = np.linalg.norm(d, axis=1)
    good = np.isfinite(speed)
    phf = phis[np.nanargmin(np.where(good, speed, np.nan))]

    # 2-D Jacobian determinant of the full (phi, z0) map at that point
    e = 1e-5
    dp = (hit(phf + e, n) - hit(phf - e, n)) / (2 * e)
    dz = (hit(phf, n, 0.045 + e) - hit(phf, n, 0.045 - e)) / (2 * e)
    det2d = dp[0] * dz[1] - dp[1] * dz[0]

    # local expansion of the map along the old 1-D slice
    w = np.radians(1.5)
    m = np.abs(phis - phf) < w
    t = phis[m] - phf
    # project onto the map's dominant direction so the fit is 1-D
    q = pts[m]
    q = q - q[len(q) // 2]
    u, s, vt = np.linalg.svd(q, full_matrices=False)
    along = q @ vt[0]
    # x(t) ~ a1 t + a3 t^3/6   (the old fit's linear term is not zero)
    A = np.vstack([t, t ** 3 / 6.0]).T
    coef, *_ = np.linalg.lstsq(A, along, rcond=None)
    a1, c3 = coef
    print()
    print(f"  old 1-D min-speed point on z0 = 0.045 m slice: phi = {np.degrees(phf):.2f} deg")
    print(f"  2-D Jacobian determinant there: det J = {det2d:+.5f} (nonzero: not a fold)")
    print(f"  local 1-D map: linear {a1:+.4e} m/rad, cubic c3 = {c3:+.4e} m/rad^3")
    # Eq. 14 normal-form diffraction width: d = (lambda^(2/3) * c^(1/3)) / (2 * pi^(2/3))
    # where c is the wavefront cubic curvature parameter in metres.
    c = abs(c3)
    d_eq14 = (LAM ** (2.0 / 3.0) * c ** (1.0 / 3.0)) / (2.0 * np.pi ** (2.0 / 3.0))
    # Transverse quadratic acceleration across the old slice point (diagnostic only)
    transverse = q @ vt[1]
    poly_trans = np.polyfit(t, transverse, 2)
    C_angle = abs(2.0 * poly_trans[0])
    d_trans = (LAM ** (2.0 / 3.0) * C_angle ** (1.0 / 3.0)) / (2.0 * np.pi ** (2.0 / 3.0))

    # The withdrawn heuristic formula from early drafts:
    delta_withdrawn = (LAM ** 2 / (2.0 * abs(c3))) ** (1.0 / 3.0)

    print()
    print(f"  heuristic reference via Eq. 14 (c = {c:.5f} m): d = {d_eq14*1e6:8.2f} um ({d_eq14*1000:.4f} mm)")
    print(f"  non-fold transverse diagnostic (C_angle = {C_angle:.5f} m): d = {d_trans*1e6:8.2f} um (not used)")
    print(f"  first Airy zero at that reference (|X| = 2.3381): z1 = {2.3381*d_eq14*1e6:7.2f} um")
    print(f"  withdrawn heuristic formula (early draft):    delta = {delta_withdrawn*1e6:8.1f} um")
    print(f"  what renderer uses for visibility:            airy_scale = {AIRED*1e6:8.1f} um")

    # Does the fringe pattern survive the source's angular size at all?
    SUN_ANGLE = np.radians(0.53)      # the real sun
    L_TO_CAUSTIC = 0.10               # glass to where the caustic forms, m
    blur = SUN_ANGLE * L_TO_CAUSTIC
    print()
    print("  ...under a real sun, fringes do not exist:")
    print(f"     source angular size 0.53 deg at {L_TO_CAUSTIC*1000:.0f} mm "
          f"blurs by {blur*1e6:.0f} um")
    print(f"     that is {blur/d_eq14:.1f}x the heuristic reference width -> washed out")
    print()
    print("  CONCLUSION: the 6.77 um number is retained only as a heuristic display")
    print("  reference; a genuine 2-D fold calculation has no single scalar c along")
    print("  the caustic curve. The defensible physical claim is boundedness, not")
    print("  the fringe pattern or its width.")
    print()
    print("  What the wave model does predict PHYSICALLY, and a photograph can")
    print("  test, is that the intensity stays FINITE at the fold instead of")
    print("  diverging: a bounded bright ridge, not a singularity. That is the")
    print("  claim to take to an experiment - boundedness, not pattern.")


if __name__ == "__main__":
    main()
