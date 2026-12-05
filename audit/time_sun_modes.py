"""time_sun_modes.py -- wall time of the addon's mesh bake, default sun model
vs per-ray sun-disk sampling, through the real operator at default settings.

Pre-registered rule (docs/superpowers/plans/2026-12-05-sphere-default-bounces.md,
Task 3): switch the default iff median(per-ray) <= 1.25 x median(default).

  python tools/run_blender.py --background --factory-startup \\
      --python audit/time_sun_modes.py -- [--runs 3]
"""
import importlib.util
import json
import os
import statistics
import sys
import time

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RUNS = int(argv[argv.index("--runs") + 1]) if "--runs" in argv else 3

spec = importlib.util.spec_from_file_location(
    "caustic_injector", os.path.join(ROOT, "blender_addon", "caustic_injector.py"))
mod = importlib.util.module_from_spec(spec)
sys.modules["caustic_injector"] = mod
spec.loader.exec_module(mod)
mod.register()

bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "out", "dragon_clean.blend"))
p = bpy.context.scene.caustic
defaults = {k: p.bl_rna.properties[k].default for k in
            ("mesh_resolution", "mesh_ray_mult", "mesh_frame", "mesh_accel",
             "mesh_achromatic", "mesh_sun_jitter")}
for k, v in defaults.items():
    setattr(p, k, v)
p.mesh_object = bpy.data.objects["dragon"]
p.target = bpy.data.objects["Plane"]
print("DEFAULTS", json.dumps(defaults))

times = {False: [], True: []}
order = []
for i in range(RUNS):
    for jit in ((False, True) if i % 2 == 0 else (True, False)):
        p.mesh_sun_jitter = jit
        t0 = time.perf_counter()
        r = bpy.ops.caustic.bake_mesh()
        dt = time.perf_counter() - t0
        if "FINISHED" not in r:
            raise SystemExit("bake failed: " + p.status)
        times[jit].append(dt)
        order.append(("per-ray" if jit else "default", round(dt, 2)))
        print("RUN", order[-1], "status:", p.status[:80])

md = statistics.median(times[False])
mj = statistics.median(times[True])
out = {"defaults": defaults, "runs": order, "median_default_s": md,
       "median_per_ray_s": mj, "ratio": mj / md, "rule": "<= 1.25",
       "switch": mj / md <= 1.25}
print("TIMING", json.dumps(out))
os.makedirs(os.path.join(ROOT, "out", "audit"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "out", "audit", "sun_mode_timing.json"), "w"),
          indent=2)
