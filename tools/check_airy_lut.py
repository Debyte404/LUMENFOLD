"""check_airy_lut.py -- measure both Airy tables the paper talks about.

Two different things are easy to conflate:

  1. src/render/airy_lut.hpp's kAiryLUT: a 2048-entry float32 intensity
     table generated from scipy.special.airy (tools/gen_lut.py).  It is the
     table caustic.cpp samples.
  2. The showcase runtime amplitude formula, (1/pi) int_0^12 cos(t^3/3 - u t)
     dt, which src/app/showcase_main.cpp evaluates and squares at runtime.

This script prints the accuracy of each against scipy, on the grid each one
actually uses, so a paper sentence can name the table and its number.

Run:  python tools/check_airy_lut.py
"""
import os as _os
import re

import numpy as np
from scipy.special import airy

_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
_HPP = _os.path.join(_ROOT, "src", "render", "airy_lut.hpp")

# The runtime formula is defined once, in the verification tool.
import sys
sys.path.insert(0, _os.path.join(_ROOT, "tools"))
from verify_wave_correction import airy_lut_as_cpp  # noqa: E402


def parse_header(path):
    text = open(path, encoding="utf-8").read()
    n = int(re.search(r"kAiryN\s*=\s*(\d+)", text).group(1))
    umax = float(re.search(r"kAiryUmax\s*=\s*([0-9.eE+-]+)f", text).group(1))
    peak = float(re.search(r"AIRY_PEAK\s*=\s*([0-9.eE+-]+)f", text).group(1))
    body = text.split("kAiryLUT[kAiryN] = {", 1)[1].split("};", 1)[0]
    vals = np.array([float(x) for x in re.findall(r"([0-9.]+)f", body)])
    if len(vals) != n:
        raise SystemExit(f"parsed {len(vals)} values, header says {n}")
    return n, umax, peak, vals


def first_local_min(vals, u):
    idx = np.where((vals[1:-1] < vals[:-2]) & (vals[1:-1] < vals[2:]))[0] + 1
    if len(idx) == 0:
        return float("nan"), float("nan")
    i = int(idx[0])
    return float(u[i]), float(vals[i])


def main():
    n, umax, peak, vals = parse_header(_HPP)
    u = np.linspace(0.0, umax, n)
    ref = airy(-u)[0]
    ref = (ref / np.abs(ref).max()) ** 2

    diff = np.abs(vals - ref)
    i = int(np.argmax(diff))
    print("=== airy_lut.hpp: scipy-generated intensity table ===")
    print(f"  {n} entries, u in [0, {umax:g}], AIRY_PEAK = {peak:.8f}")
    print(f"  max |LUT - |Ai(-u)|^2/peak| = {diff[i]:.3e} at u = {u[i]:.4f}")
    umin, vmin = first_local_min(vals, u)
    print(f"  first local minimum = {vmin:.3e} at u = {umin:.4f} "
          f"(analytic zero 2.3381)")

    uf = np.linspace(0.0, umax, 8 * n)
    reff = airy(-uf)[0]
    reff = (reff / np.abs(reff).max()) ** 2
    interp = np.interp(uf, u, vals)
    print(f"  linear-interpolation max error = {np.abs(interp - reff).max():.3e}")

    print()
    print("=== showcase runtime amplitude formula: (1/pi) int cos ===")
    us = np.linspace(0.0, 12.0, 200)
    mine = airy_lut_as_cpp(us)
    amp = airy(-us)[0]
    amp_err = np.abs(mine / mine.max() - amp / np.abs(amp).max()).max()
    sq_err = np.abs((mine / mine.max()) ** 2
                    - (amp / np.abs(amp).max()) ** 2).max()
    print(f"  200-point grid [0,12]: amplitude error = {amp_err:.3e}")
    print(f"  200-point grid [0,12]: squared intensity error = {sq_err:.3e}")

    u2 = np.linspace(0.0, umax, n)
    mine2 = airy_lut_as_cpp(u2)
    amp2 = airy(-u2)[0]
    sq2 = np.abs((mine2 / mine2.max()) ** 2
                 - (amp2 / np.abs(amp2).max()) ** 2)
    j = int(np.argmax(sq2))
    print(f"  {n}-point grid [0,{umax:g}]: squared intensity error = "
          f"{sq2[j]:.3e} at u = {u2[j]:.4f}")
    umin2, vmin2 = first_local_min((mine2 / mine2.max()) ** 2, u2)
    print(f"  runtime table first local minimum = {vmin2:.3e} at u = {umin2:.4f}")


if __name__ == "__main__":
    main()
