"""check_lean.py -- build the Lean formalisation and prove it is complete.

  python tools/check_lean.py

1. `lake build` in lean/ must exit 0.
2. No `sorry`, `admit` or user `axiom` in lean/Caustics/*.lean.
3. `#print axioms` for every theorem in THEOREMS must report only Lean's
   standard axioms (propext, Classical.choice, Quot.sound). A `sorry` anywhere
   in a proof's dependency cone would show up here as `sorryAx`.
4. Every theorem name cited in the paper (\\leanref{...}) is in THEOREMS.

Prints LEAN OK on success. The `imports Mathlib ... module system` lines from
lake are a Mathlib packaging advisory and are filtered.
"""
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEAN = os.path.join(ROOT, "lean")
PAPER = os.path.join(ROOT, "docs", "paper", "sections")
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}

# theorem -> paper item. This is also the source of the paper's table.
THEOREMS = {
    "Caustics.band_flux_conserved": "Lemma lem:flux",
    "Caustics.clip_breaks_flux": "text after Lemma lem:flux (the clip)",
    "Caustics.flaggedFraction_ge": "Lemma lem:quantiledetector",
    "Caustics.flaggedFraction_not_tendsto_zero": "Lemma lem:quantiledetector",
    "Caustics.pushforward_density": "Lemma lem:diverge (substitution b = v^2)",
    "Caustics.foldDensity_tendsto_atTop": "Lemma lem:diverge (unbounded density)",
    "Caustics.integral_foldDensity": "Corollary cor:integrable (general limits)",
    "Caustics.band_flux_finite": "Corollary cor:integrable",
    "Caustics.averaged_airy_tail": "Lemma lem:notl1 (averaged tail)",
    "Caustics.averaged_airy_tail_unbounded": "Lemma lem:notl1 (divergence)",
    "Caustics.tail_correspondence": "Corollary cor:norm",
    "Caustics.kernel_at_fold": "Lemma lem:kdebias",
    "Caustics.canonical_phase": "Proposition prop:foldnormal (change of variables)",
    "Caustics.canonicalX_at_fringeScale": "Eq. eq:scalelaw (|X| = 1 at x = d)",
    "Caustics.fringeScale_eq": "Eq. eq:scalelaw",
    "Caustics.fringeScale_ratio": "Corollary cor:scaling",
    "Caustics.cusp_amplitude": "cusp exponent -1/3 (Sec. sec:verify-cusp)",
    "Caustics.fold_amplitude": "fold exponent -1/4 (Sec. sec:verify-cusp)",
    "Caustics.dScene_bounds": "d = 6.77 um",
    "Caustics.first_zero_bounds": "first Airy zero 15.84 um",
    "Caustics.pixel_ratio_bounds": "pixel / d about 46",
    "Caustics.sunBlur_bounds": "solar blur about 925 um",
    "Caustics.sunBlur_ratio_bounds": "solar blur / d about 136",
    "Caustics.withdrawn_value_not_fringeScale": "withdrawn 123.1 um value",
    "Caustics.airyCoeff_succ": "even series of y'' = x y (recursion)",
    "Caustics.airyCoeff_le_inv_factorial_sq": "even series of y'' = x y (c_j <= 1/(j!)^2)",
    "Caustics.airySeries_summable": "even series of y'' = x y (absolute convergence)",
    "Caustics.airyFun_hasDeriv": "even series of y'' = x y (termwise first derivative)",
    "Caustics.airyDerivTerm_hasDerivAt": "even series of y'' = x y (termwise second derivative, per term)",
    "Caustics.airySecondTerm_abs_le": "even series of y'' = x y (second-derivative majorant)",
    "Caustics.airySecondTerm_summable": "even series of y'' = x y (majorant convergence)",
    "Caustics.airyFunDeriv_hasDerivAt": "even series of y'' = x y (termwise second derivative)",
    "Caustics.airyFun_ode": "even series of y'' = x y (second-derivative series identity)",
    "Caustics.airyFun_hasDeriv_eq": "even series of y'' = x y (derivative series identity)",
    "Caustics.airyFun_second_deriv": "even series of y'' = x y (ODE step, with airyFun_hasDeriv_eq)",
    "Caustics.airyTail_abs_le": "Ai definition and tail (6/T^2)",
    "Caustics.airyIntegral_cauchy": "Ai definition (Cauchy convergence)",
    "Caustics.airyIntegral_tendsto": "Ai definition (improper integral converges)",
    "Caustics.airyLimit_tendsto": "Ai definition (limit of the truncated integral)",
    "Caustics.airyAi_tendsto": "Ai definition (Ai(-X) = (1/pi) integral)",
    "Caustics.airyLimit_eq_pi_mul_airyAi": "Ai definition (airyLimit = pi * Ai)",
    "Caustics.airyIntegral_sub_airyLimit_abs_le": "Ai definition (improper tail <= 6/T^2)",
    "Caustics.airySymmetricIntegral_error_le": "Ai definition (symmetric tail <= 12/T^2)",
    "Caustics.pupilSinIntegral_zero": "Proposition prop:foldnormal (imaginary part vanishes)",
    "Caustics.pupil_eq_truncated_airy": "Proposition prop:foldnormal (finite-pupil change of variables)",
}


def lake():
    exe = shutil.which("lake") or r"D:\elan\bin\lake.exe"
    if not os.path.exists(exe) and not shutil.which("lake"):
        raise SystemExit("lake not found: install elan or put D:\\elan\\bin on PATH")
    return exe


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    fails = []
    r = subprocess.run([lake(), "build"], cwd=LEAN, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    out = "\n".join(l for l in (r.stdout + r.stderr).splitlines()
                    if "module system" not in l)
    if r.returncode != 0:
        print(out[-4000:])
        fails.append("lake build failed")
    else:
        print("lake build: OK")

    src = os.path.join(LEAN, "Caustics")
    # \baxiom\b also catches private/attribute-prefixed declarations, unlike
    # the old ^\s*axiom\s; the #print axioms probe is the second line of defence.
    bad = re.compile(r"\b(sorry|admit|axiom)\b", re.M)
    for f in sorted(os.listdir(src)):
        if f.endswith(".lean"):
            text = open(os.path.join(src, f), encoding="utf-8").read()
            code = re.sub(r"/-.*?-/", "", text, flags=re.S)
            code = re.sub(r"--.*", "", code)
            for m in bad.finditer(code):
                fails.append("%s: forbidden '%s'" % (f, m.group(0).strip()))
    print("sources scanned: %d files" % len([f for f in os.listdir(src) if f.endswith(".lean")]))

    probe = os.path.join(LEAN, "AxiomProbe.lean")
    with open(probe, "w", encoding="utf-8") as fh:
        fh.write("import Caustics\n")
        for t in THEOREMS:
            fh.write("#print axioms %s\n" % t)
    try:
        r = subprocess.run([lake(), "env", "lean", "AxiomProbe.lean"], cwd=LEAN,
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
    finally:
        os.remove(probe)
    text = r.stdout + r.stderr
    if r.returncode != 0:
        print(text[-3000:])
        fails.append("axiom probe failed")
    blocks = re.findall(r"'([\w.]+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)",
                        text)
    seen = {}
    for name, axs in blocks:
        seen[name] = {a.strip() for a in axs.split(",") if a.strip()}
    for t in THEOREMS:
        if t not in seen:
            fails.append("no axiom report for %s" % t)
            continue
        extra = seen[t] - ALLOWED
        tag = "OK" if not extra else "EXTRA " + ",".join(sorted(extra))
        print("  %-48s %-40s %s" % (t, THEOREMS[t][:40], tag))
        if extra:
            fails.append("%s uses %s" % (t, sorted(extra)))

    cited = set()
    for f in os.listdir(PAPER):
        if f.endswith(".tex"):
            cited |= set(re.findall(r"\\leanref\{([\w.]+)\}",
                                    open(os.path.join(PAPER, f), encoding="utf-8").read()))
    for c in sorted(cited):
        if "Caustics." + c not in THEOREMS and c not in THEOREMS:
            fails.append("paper cites unknown theorem %s" % c)
    print("theorems checked: %d; cited in paper: %d" % (len(THEOREMS), len(cited)))

    if fails:
        print("LEAN FAIL")
        for f in fails:
            print("  -", f)
        return 1
    print("LEAN OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
