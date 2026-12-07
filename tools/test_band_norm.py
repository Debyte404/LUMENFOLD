"""test_band_norm.py -- guards for `showcase --band-norm` (plan
docs/superpowers/plans/2026-12-07-band-plateau-fix.md).

  python tools/test_band_norm.py

1. The default and `--band-norm shipped` reproduce the pre-change bake
   byte-for-byte (SHA-256 recorded below from the unmodified build).
2. Candidate U conserves band flux: the solver's per-channel
   sum(band out) / sum(band in) is 1 to 1e-9.
"""
import hashlib
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = os.path.join(ROOT, "build", "src", "app", "Release", "showcase.exe")
OUT = os.path.join(ROOT, "out")
# SHA-256 of `showcase --res 1024 --n 64 --ssaa 1 --dump-caustic` from the
# build before --band-norm existed (out/_breadth_base.png, 2026-12-06).
BASE_SHA = "06a9a8791d7288fb48a3a280e0159a09cabb5f5a08e7743ef1b4f1ded6512659"
FAILS = []


def run(extra, name):
    path = os.path.join(OUT, "_bandnorm_%s.png" % name)
    r = subprocess.run([EXE, "--res", "1024", "--n", "64", "--ssaa", "1",
                        "--out", os.path.join(OUT, "_bl_throw.png"),
                        "--dump-caustic", path] + extra,
                       capture_output=True, text=True, timeout=3600)
    return path, r.stdout + r.stderr


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name, detail)
    if not ok:
        FAILS.append(name)


p, _ = run([], "default")
check("default_bit_identical", sha(p) == BASE_SHA, sha(p)[:16])
p, _ = run(["--band-norm", "shipped"], "shipped")
check("shipped_flag_bit_identical", sha(p) == BASE_SHA, sha(p)[:16])
_, log = run(["--band-norm", "U", "--dump-gain", "8"], "U")
ratios = [float(x) for x in re.findall(r"\[band\] ch\d conservation ([0-9.eE+-]+)", log)]
check("U_conserves_band_flux",
      len(ratios) == 3 and all(abs(x - 1.0) < 1e-9 for x in ratios), str(ratios))
# flux splat weight (plan 2026-12-07-flux-splat-weight): wired and distinct
pj, logj = run(["--ablate", "raw", "--dump-gain", "8"], "raw_jac")
pf, logf = run(["--ablate", "raw", "--dump-gain", "8", "--splat-weight", "flux"],
               "raw_flux")
check("flux_weight_wired", sha(pf) != sha(pj) and "[warn]" not in logf,
      "%s vs %s" % (sha(pf)[:12], sha(pj)[:12]))
# float dump convention (plan 2026-12-07-flux-u-float-remeasure): the float
# field, scaled by 1/16 and quantised like the PNG writer, equals the PNG dump
import numpy as np                                            # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "tools"))
from accuracy_vs_ground_truth import read_png16              # noqa: E402
npy = os.path.join(OUT, "_bandnorm_float.npy")
pp, _ = run(["--dump-float", npy], "float_png")
if os.path.exists(npy):
    fl = np.load(npy).astype(np.float64)
    q = np.clip(fl / 16.0 * 65535.0, 0.0, 65535.0).astype(np.uint16)
    png = np.round(read_png16(pp) / 16.0 * 65535.0).astype(np.uint16)
    check("float_dump_matches_png", fl.shape == (1024, 1024, 3)
          and np.array_equal(q, png), "mismatch px %d" % int((q != png).sum()))
else:
    check("float_dump_matches_png", False, "no npy written")
print("FAILURES:", len(FAILS), FAILS)
sys.exit(1 if FAILS else 0)
