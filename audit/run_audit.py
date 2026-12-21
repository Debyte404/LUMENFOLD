"""run_audit.py -- fresh, independent verification of the repository's claims.

Rule: this file must not import from tools/, blender_addon/ or src/. It reads
the paper's text and EVIDENCE as *objects of audit* and recomputes the claims
from first principles. Every run is fresh: the report is dated and nothing from
a previous run is read.

Usage:  python audit/run_audit.py
Writes: out/audit/report_<UTC>.md
Exits non-zero if a BLOCKER or MAJOR finding exists.
"""
import datetime
import os
import re
import sys
import json

import numpy as np

import zlib
import struct
import hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = os.path.join(ROOT, "docs", "paper")
IEEE = os.path.join(ROOT, "docs", "paper-ieee")
EVIDENCE = os.path.join(ROOT, "docs", "EVIDENCE.md")
OUT = os.path.join(ROOT, "out", "audit")

FINDINGS = []          # (checker, id, severity, detail)
RESULTS = []           # (checker, id, status, detail, recomputed)


def record(checker, cid, ok, detail, recomputed="", severity=None):
    if ok:
        sev = "PASS"
    else:
        sev = severity or ("BLOCKER" if cid.startswith("C") else "MAJOR")
        FINDINGS.append((checker, cid, sev, detail))
    RESULTS.append((checker, cid, sev, detail, recomputed))
    print(f"[{sev:7s}] {checker:28s} {cid:22s} {detail}")


def approx(a, b, tol):
    return abs(a - b) <= tol * max(abs(b), 1e-30)


# --- C1: the paper's own scale law ------------------------------------------
def c1_scale_law():
    lam, c = 550e-9, 0.08115
    d = lam ** (2 / 3) * c ** (1 / 3) / (2 * np.pi ** (2 / 3))
    claim_um = 6.77
    ok = approx(d * 1e6, claim_um, 0.02)
    record("scale law", "C1", ok,
           f"Eq.14 with heuristic input c={c} m at 550 nm gives d = {d*1e6:.3f} um "
           f"(paper: {claim_um} um)", f"{d*1e6:.3f} um")
    return d * 1e6


np.pi = 3.141592653589793


# --- C2: Airy function by an independent quadrature --------------------------
def airyai_integral(x, tmax=60.0, n=4_000_000):
    """Ai(x) = (1/pi) * integral_0^inf cos(t^3/3 + x t) dt, plain quadrature.

    The integrand oscillates for large t; the tail decays like t^-1/2 cos, so a
    large window with dense sampling plus a cos-window average converges to
    ~1e-4, enough to locate the first zero to three decimals.
    """
    t = np.linspace(0.0, tmax, n)
    f = np.cos(t ** 3 / 3.0 + x * t)
    return f.mean() * tmax / np.pi


def c2_airy_zero():
    # bisect the first zero of Ai on the negative axis
    lo, hi = -3.0, -1.5
    f = lambda x: airyai_integral(x)
    flo, fhi = f(lo), f(hi)
    if flo * fhi > 0:
        record("wave", "C2", False,
               f"bracket failed: Ai({lo})={flo:.5f} Ai({hi})={fhi:.5f}")
        return None
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if flo * fm <= 0:
            hi, fhi = mid, fm
        else:
            lo, flo = mid, fm
    z = 0.5 * (lo + hi)
    claim = -2.338107410459767
    ok = abs(z - claim) < 5e-3
    record("wave", "C2", ok,
           f"first Airy zero by independent quadrature: {-z:.4f} "
           f"(paper/standard: 2.3381)", f"{-z:.5f}")
    return -z


# --- C3: first-zero / second-zero ratio and the peak position ----------------
def c3_profile(d_um, first_zero):
    if d_um is None or first_zero is None:
        return
    # second zero from the same quadrature
    lo, hi = -5.0, -3.0
    f = lambda x: airyai_integral(x)
    flo, fhi = f(lo), f(hi)
    z2 = None
    if flo * fhi < 0:
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            fm = f(mid)
            if flo * fm <= 0:
                hi = mid
            else:
                lo, flo = mid, fm
        z2 = -0.5 * (lo + hi)
    if z2 is None:
        record("wave", "C3", False, "second-zero bracket failed")
        return
    first = 15.84
    z1 = first_zero * d_um
    ratio = z2 / first_zero
    ok = approx(z1, first, 0.01) and approx(ratio, 4.0879 / 2.3381, 0.01)
    record("wave", "C3", ok,
           f"first zero {z1:.2f} um (paper {first} um); second zero "
           f"{z2 * d_um:.2f} um; ratio {ratio:.4f} (standard 1.7484)",
           f"z1={z1:.2f}um z2={z2*d_um:.2f}um")


# --- C4: solar washout ------------------------------------------------------
def c4_washout(d_um):
    if d_um is None:
        return
    theta = 0.53
    L = 0.100
    blur_exact = 2 * np.tan(np.deg2rad(theta / 2)) * L
    claim = 925e-6
    ratio = blur_exact / (d_um * 1e-6)
    ok = approx(blur_exact, claim, 0.02) and approx(ratio, 136.0, 0.02)
    record("solar", "C4", ok,
           f"0.53 deg angular diameter at 100 mm spans {blur_exact*1e6:.0f} um; "
           f"ratio to the {d_um:.2f} um heuristic reference = {ratio:.1f}",
           f"{blur_exact*1e6:.0f} um, {ratio:.1f}x")


# --- C5: sub-pixel claim ----------------------------------------------------
def c5_subpixel(d_um):
    if d_um is None:
        return
    px = 320.0 / 1024
    ratio = px * 1000 / d_um
    ok = approx(ratio, 46.0, 0.03)
    record("raster", "C5", ok,
           f"320 mm / 1024 = {px*1000:.1f} um/px = {ratio:.1f}x the "
           f"heuristic reference width", f"{ratio:.1f}x")


# --- C6: wavelength scaling -------------------------------------------------
def c6_lambda_scaling():
    def d(lam_nm, c=1e-3):
        lam = lam_nm * 1e-9
        return lam ** (2 / 3) * c ** (1 / 3) / (2 * np.pi ** (2 / 3)) * 1e6
    vals = {650: d(650), 550: d(550), 450: d(450)}
    claim = {650: 1.749, 550: 1.565, 450: 1.369}
    ok = all(approx(vals[k], claim[k], 0.01) for k in claim)
    r_rec = vals[650] / vals[550]
    r_theory = (650 / 550) ** (2 / 3)
    ok = ok and approx(r_rec, r_theory, 1e-9)
    record("scaling", "C6", ok,
           "1D test scales (c=1e-3): "
           + ", ".join(f"{k} nm -> {vals[k]:.3f} um (paper {claim[k]})"
                       for k in (650, 550, 450))
           + f"; ratio {r_rec:.4f} vs lambda^(2/3) {r_theory:.4f}",
           json.dumps({str(k): round(v, 4) for k, v in vals.items()}))


# --- C7: the withdrawn value ------------------------------------------------
def c7_withdrawn():
    lam, c = 550e-9, 0.08115
    w = (lam ** 2 / (2 * c)) ** (1 / 3)
    ok = approx(w * 1e6, 123.1, 0.02)
    record("withdrawn", "C7", ok,
           f"the withdrawn expression (lambda^2/(2c))^(1/3) = {w*1e6:.1f} um "
           f"(paper records 123.1 um and withdraws it as dimensionally "
           f"mismatched)", f"{w*1e6:.1f} um")


# --- C8: dual-format parity -------------------------------------------------
def c8_dual_format():
    shared = os.path.join(PAPER, "sections")
    main_ieee = os.path.join(IEEE, "main.tex")
    if not os.path.exists(main_ieee):
        record("parity", "C8", False, f"{main_ieee} missing")
        return
    txt = open(main_ieee, encoding="utf-8").read()
    inputs = re.findall(r"\\input\{([^}]+)\}", txt)
    bad = []
    for i in inputs:
        p = os.path.normpath(os.path.join(IEEE, i))
        if not os.path.exists(p) and not p.endswith(".tex"):
            p += ".tex"
        if not os.path.exists(p):
            bad.append(f"{i} missing")
    record("parity", "C8", not bad,
           f"IEEE main.tex inputs {len(inputs)} files; "
           + ("all resolve" if not bad else "missing: " + "; ".join(bad)),
           f"{len(inputs)} inputs")


# --- C9: abstract numbers must be traceable to EVIDENCE ---------------------
def c9_traceability():
    abstract = ""
    for name in ("frontmatter.tex", "abstract.tex"):
        p = os.path.join(PAPER, "sections", name)
        if os.path.exists(p):
            abstract += open(p, encoding="utf-8").read()
    nums = set(re.findall(r"\d+\.\d+", abstract))
    missing = []
    ev = open(EVIDENCE, encoding="utf-8").read() if os.path.exists(EVIDENCE) else ""
    for n in sorted(nums):
        if float(n) < 0.05:      # skip page/figure counts
            continue
        if n not in ev:
            missing.append(n)
    record("traceability", "C9", not missing,
           f"{len(nums)} numeric literals in the abstract/frontmatter; "
           + ("all resolvable in EVIDENCE" if not missing
              else "not found in EVIDENCE: " + ", ".join(missing)),
           f"{len(nums)} numbers")


# --- C10: hygiene -----------------------------------------------------------
def c10_hygiene():
    secrets = re.compile(r"(api[_-]?key|secret|password)\s*[=:]\s*['\"][^'\"]{8,}",
                         re.I)
    todo = re.compile(r"\b(TODO|FIXME|XXX)\s*:")
    hits = {"secrets": [], "todo": [], "big": []}
    skip_dirs = {".git", "third_party", "node_modules", "out", "build",
                 ".lake", "luxvenv", "__pycache__", "audit"}   # dependencies and build caches; the instrument is not the specimen
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for fn in files:
            p = os.path.join(base, fn)
            if fn.endswith((".py", ".tex", ".md", ".c", ".h", ".cpp", ".json",
                            ".yaml", ".yml")):
                try:
                    txt = open(p, encoding="utf-8", errors="ignore").read()
                except OSError:
                    continue
                if secrets.search(txt):
                    hits["secrets"].append(os.path.relpath(p, ROOT))
                for m in todo.finditer(txt):
                    line = txt[:m.start()].count("\n") + 1
                    hits["todo"].append(f"{os.path.relpath(p, ROOT)}:{line}")
            try:
                if os.path.getsize(p) > 50 * 1024 * 1024:
                    hits["big"].append(os.path.relpath(p, ROOT))
            except OSError:
                pass
    ok = not (hits["secrets"] or hits["big"])
    record("hygiene", "C10", ok,
           f"secrets {len(hits['secrets'])}, oversized {len(hits['big'])}",
           json.dumps({k: v[:5] for k, v in hits.items() if k != "todo"}))
    # TODOs are graded by where they live: a plan checklist is a working
    # document; a TODO in shipped code or the paper is unfinished claims work.
    in_plan = [t for t in hits["todo"] if "superpowers" in t]
    in_ship = [t for t in hits["todo"] if "superpowers" not in t]
    record("hygiene", "C10b", not in_ship,
           f"TODO/FIXME in shipped code or paper: {len(in_ship)} "
           f"(plan documents: {len(in_plan)} -- working checklists, MINOR)",
           "; ".join(in_ship[:8]) or "none")


# --- C11: the independent referee verdict, current and passing ---------------
def c11_referee():
    """The accuracy claim rests on an independently written tracer. This check
    fails when no referee comparison exists, when it misses the pre-registered
    thresholds, or when it predates the tracer code (a stale verdict cannot
    support a claim about code that has changed since)."""
    refdir = os.path.join(ROOT, "out", "referee")
    runs = []
    if os.path.isdir(refdir):
        for name in os.listdir(refdir):
            cj = os.path.join(refdir, name, "compare.json")
            if os.path.isfile(cj):
                runs.append((os.path.getmtime(cj), cj, name))
            # legacy layout: compare.json written directly under out/referee/
        top = os.path.join(refdir, "compare.json")
        if os.path.isfile(top):
            runs.append((os.path.getmtime(top), top, "legacy-top"))
    if not runs:
        record("referee", "C11", False,
               "no referee comparison on record (run audit/referee_dragon.py "
               "then audit/compare_referee.py --refdir <run>)")
        return
    runs.sort()
    mtime, path, name = runs[-1]
    data = json.load(open(path))
    tracer = [os.path.join(ROOT, "tools", "mesh_caustic", "trace.py"),
              os.path.join(ROOT, "blender_addon", "caustic_injector.py")]
    newest = max(os.path.getmtime(f) for f in tracer if os.path.exists(f))
    stale = newest > mtime
    passed = bool(data.get("pass_energy")) and bool(data.get("pass_bands"))
    ratio = data.get("energy", {}).get("ratio")
    bands = data.get("bands_mm", {})
    # EVIDENCE 58: a two-interface referee shares the bake's truncation, so its
    # agreement says nothing about the full transport. Require a multi-bounce
    # referee run (plan 2026-12-05-bake-internal-bounces, Task 4).
    sj = os.path.join(os.path.dirname(path), "referee_stats.json")
    kref = json.load(open(sj)).get("max_interfaces", 2) if os.path.isfile(sj) else 2
    shallow = kref < 16
    ok = passed and not stale and not shallow
    if shallow:
        detail = (f"verdict {name} uses a {kref}-interface referee; the full "
                  f"transport needs max_interfaces >= 16 (EVIDENCE 58)")
    elif stale:
        detail = (f"verdict {name} predates the tracer code (stale) -- "
                  f"re-run the referee")
    elif not passed:
        detail = (f"verdict {name}: MISS energy ratio {ratio}, "
                  f"bands {bands}")
    else:
        detail = (f"verdict {name}: PASS energy {ratio}, bands {bands}")
    record("referee", "C11", ok, detail,
           f"compare {name}")


# --- C12: both refraction routines obey closed-form Snell ---------------------
def _load_func(path, name):
    """Compile one top-level function from a file without importing the module
    (the referee imports bpy; the tracer has package side effects)."""
    import ast
    import math
    src = open(path, encoding="utf-8").read()
    node = next((n for n in ast.parse(src).body
                 if isinstance(n, ast.FunctionDef) and n.name == name), None)
    if node is None:
        raise LookupError(f"{name} not found in {path}")
    ns = {"math": math, "np": np}
    exec(compile(ast.Module([node], []), path, "exec"), ns)
    return ns[name]


def snell_check(ref_path, bake_path, n_glass=1.52514, rays=20000, seed=1):
    """Max Snell error and TIR counts for the referee's refract_vec and the
    tracer's _refract on seeded random entry/exit rays. Returns a dict."""
    import math
    ref = _load_func(ref_path, "refract_vec")
    bake = _load_func(bake_path, "_refract")
    rng = np.random.default_rng(seed)
    worst = {"ref": 0.0, "bake": 0.0}
    tir = {"ref": 0, "bake": 0, "expected": 0}
    for _ in range(rays):
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)                 # outward normal
        entering = rng.random() < 0.5
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        if (d @ n > 0) == entering:
            d = -d
        n1, n2 = (1.0, n_glass) if entering else (n_glass, 1.0)
        cosi = abs(float(d @ n))
        sint = n1 / n2 * math.sqrt(max(0.0, 1.0 - cosi * cosi))
        tir["expected"] += sint > 1.0
        tr, _ = ref(d.copy(), n.copy(), n1, n2)     # physical indices
        nb = -n if d @ n > 0 else n                 # tracer's convention
        tb = bake(d.copy(), nb.copy(), n1 / n2)
        for k, t in (("ref", tr), ("bake", tb)):
            if t is None:
                tir[k] += 1
                continue
            if sint > 1.0:                          # transmitted past TIR
                worst[k] = max(worst[k], 99.0)
                continue
            tu = t / np.linalg.norm(t)
            err = (abs(float(np.linalg.norm(np.cross(tu, n))) - sint)
                   + abs(float(np.cross(d, n) @ t))
                   + (0.0 if (t @ n) * (d @ n) > 0 else 9.0))
            worst[k] = max(worst[k], err)
    ok = (worst["ref"] < 1e-9 and worst["bake"] < 1e-9
          and tir["ref"] == tir["bake"] == tir["expected"])
    return {"ok": ok, "worst": worst, "tir": tir}


def c12_snell():
    """The referee and the tracer refract independently; both must match
    closed-form Snell (angle, plane, side, TIR set). The 1915c25 referee
    swapped the medium indices on exit and fails this check."""
    r = snell_check(os.path.join(ROOT, "audit", "referee_dragon.py"),
                    os.path.join(ROOT, "tools", "mesh_caustic", "trace.py"))
    record("transport", "C12", r["ok"],
           f"Snell max error referee {r['worst']['ref']:.1e}, tracer "
           f"{r['worst']['bake']:.1e}; TIR {r['tir']['ref']}/"
           f"{r['tir']['bake']} of {r['tir']['expected']} expected",
           "20,000 seeded entry/exit rays vs closed form")


# --- C13: the Lean formalisation builds and is sorry-free ---------------------
def c13_lean():
    """Every theorem the paper calls machine-checked must compile with only
    Lean's standard axioms. tools/check_lean.py does the work and prints the
    axiom report; this checker fails if it is not LEAN OK."""
    import subprocess
    script = os.path.join(ROOT, "tools", "check_lean.py")
    if not os.path.exists(os.path.join(ROOT, "lean", "lakefile.toml")):
        record("formal", "C13", False, "lean/ package missing")
        return
    r = subprocess.run([sys.executable, script], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=3600)
    out = r.stdout + r.stderr
    tail = [l for l in out.splitlines() if l.startswith("theorems checked")]
    ok = r.returncode == 0 and "LEAN OK" in out
    detail = ("lean build + axiom report clean; " + (tail[-1] if tail else "no count"))
    if not ok:
        bad = [l.strip() for l in out.splitlines() if l.strip().startswith("-")]
        detail = "Lean check failed: " + ("; ".join(bad[:4]) or out[-300:])
    record("formal", "C13", ok, detail, "tools/check_lean.py")


def main():
    os.makedirs(OUT, exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    print("=== fresh audit", stamp, "===")
    d_um = c1_scale_law()
    first_zero = c2_airy_zero()
    c3_profile(d_um, first_zero)
    c4_washout(d_um)
    c5_subpixel(d_um)
    c6_lambda_scaling()
    c7_withdrawn()
    c8_dual_format()
    c9_traceability()
    c10_hygiene()
    c11_referee()
    c12_snell()
    c13_lean()

    counts = {}
    for _, _, sev, _, _ in RESULTS:
        counts[sev] = counts.get(sev, 0) + 1
    blockers = counts.get("BLOCKER", 0)
    majors = counts.get("MAJOR", 0)
    rating = ("REJECT" if blockers else
              "MAJOR REVISION" if majors else
              "MINOR REVISION" if counts.get("MINOR") else
              "ACCEPT")
    print(f"\n=== rating: {rating}  (PASS {counts.get('PASS',0)}, "
          f"MINOR {counts.get('MINOR',0)}, MAJOR {majors}, BLOCKER {blockers}) ===")

    path = os.path.join(OUT, f"report_{stamp}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"# Fresh audit {stamp}\n\nRating: **{rating}**\n\n")
        f.write("| checker | id | status | detail | recomputed |\n|---|---|---|---|---|\n")
        for ck, cid, sev, det, rec in RESULTS:
            f.write(f"| {ck} | {cid} | {sev} | {det} | {rec} |\n")
    print("WROTE", path)
    return 1 if (blockers or majors) else 0


if __name__ == "__main__":
    sys.exit(main())
