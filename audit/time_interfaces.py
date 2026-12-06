"""time_interfaces.py -- wall time of the addon's mesh bake at K = 2 vs K = K_conv
interfaces, through the real operator at the addon's default settings.

Pre-registered rule (docs/superpowers/plans/2026-12-05-bake-internal-bounces.md,
Task 4): default = K_conv iff median(K_conv) <= 2.0 x median(K = 2).

  python tools/run_blender.py --background --factory-startup \\
      --python audit/time_interfaces.py -- --k 15 [--runs 3]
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
KC = int(argv[argv.index("--k") + 1])

spec = importlib.util.spec_from_file_location(
    "caustic_injector", os.path.join(ROOT, "blender_addon", "caustic_injector.py"))
mod = importlib.util.module_from_spec(spec)
sys.modules["caustic_injector"] = mod
spec.loader.exec_module(mod)
mod.register()

bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "out", "dragon_clean.blend"))
p = bpy.context.scene.caustic
names = ("mesh_resolution", "mesh_ray_mult", "mesh_frame", "mesh_accel",
         "mesh_achromatic", "mesh_sun_jitter")
defaults = {k: p.bl_rna.properties[k].default for k in names}
for k, v in defaults.items():
    setattr(p, k, v)
p.mesh_object = bpy.data.objects["dragon"]
p.target = bpy.data.objects["Plane"]
print("DEFAULTS", json.dumps(defaults), "K_conv", KC)

times = {2: [], KC: []}
order = []
bpy.ops.caustic.bake_mesh()          # warm-up, discarded (EVIDENCE 57 outlier)
for i in range(RUNS):
    for k in ((2, KC) if i % 2 == 0 else (KC, 2)):
        p.mesh_max_interfaces = k
        t0 = time.perf_counter()
        r = bpy.ops.caustic.bake_mesh()
        dt = time.perf_counter() - t0
        if "FINISHED" not in r:
            raise SystemExit("bake failed: " + p.status)
        times[k].append(dt)
        order.append((k, round(dt, 2)))
        print("RUN", order[-1])

m2 = statistics.median(times[2])
mk = statistics.median(times[KC])
out = {"defaults": defaults, "k_conv": KC, "runs": order, "median_k2_s": m2,
       "median_kconv_s": mk, "ratio": mk / m2, "rule": "<= 2.0",
       "default_kconv": mk / m2 <= 2.0}
print("TIMING", json.dumps(out))
json.dump(out, open(os.path.join(ROOT, "out", "audit", "interfaces_timing.json"),
                    "w"), indent=2)
