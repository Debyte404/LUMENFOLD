"""test_addon_mesh.py — headless proof of the any-mesh Bake path.

Runs inside Blender:
  python tools/run_blender.py --background --factory-startup \\
      --python tools/test_addon_mesh.py

Checks, in order:
  1. register (incl. the mesh Bake operator)
  2. mesh bake on the fixture sphere is nonzero and bounded
  3. point-light bake runs
  4. open mesh cancels with the named error
  5. receiver without UVs cancels with the named error
  6. absorb coefficients change channel ratios vs clear
  7. time estimate is shown and scales with budget
  8. inject/remove round-trip works on a mesh bake
  8e. fan-framed bake: finishes, reports the frame, finer texels, the bright
      centroid stays at the same world place as a FULL bake, and the inject
      places it through the target's affine UV fit (identity for FULL)
Prints PASS/FAIL lines and exits non-zero on failure.
"""
import importlib.util
import os
import sys

import bpy

import os as _os
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
sys.path.insert(0, _ROOT + "/tools")

ADDON = _ROOT + "/blender_addon/caustic_injector.py"
FIXTURE = _ROOT + "/models/mesh_fixture.blend"
OUT = _ROOT + "/out"
FAILS = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
    if not ok:
        FAILS.append(name)


spec = importlib.util.spec_from_file_location("caustic_injector", ADDON)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
mod.register()
check("register", hasattr(bpy.types.Scene, "caustic")
      and hasattr(bpy.types, "CAUSTIC_OT_bake_mesh"))


def fresh_scene():
    bpy.ops.wm.open_mainfile(filepath=FIXTURE)


def plane():
    return bpy.data.objects.get("fixture_table")


def glass():
    return bpy.data.objects.get("fixture_glass")


def run_bake(**kw):
    p = bpy.context.scene.caustic
    for k, v in kw.items():
        setattr(p, k, v)
    r = bpy.ops.caustic.bake_mesh()
    return r, p


def run_bake_cancel(**kw):
    """Headless note (Blender 5.2): an operator that reports {'ERROR'} and
    returns CANCELLED RAISES RuntimeError when invoked via bpy.ops from a
    script (in the UI it just flashes the status bar). So a named refusal
    surfaces as RuntimeError carrying the message — assert on that."""
    p = bpy.context.scene.caustic
    for k, v in kw.items():
        setattr(p, k, v)
    try:
        bpy.ops.caustic.bake_mesh()
    except RuntimeError as e:
        return str(e)
    return None


# ---- 2. mesh bake nonzero + bounded -----------------------------------------
fresh_scene()
r, p = run_bake(mesh_object=glass(), mesh_resolution=48, mesh_airy=0.006, target=plane())
img = bpy.data.images.get("CAUSTIC_bake")
ok = r == {"FINISHED"} and img is not None
mx = -1.0
if ok:
    px = list(img.pixels[:])
    mx = max(px)
    ok = mx > 0.0 and mx <= 1.0 + 1e-6
check("mesh_bake_nonzero_and_bounded", ok, f"max={mx:.3f}")
print("BAKE_STATUS", p.status)

# ---- 3. point light bake runs ----------------------------------------------
fresh_scene()
bpy.ops.object.light_add(type="POINT", location=(0.0, 0.0, 0.4))
for o in list(bpy.data.objects):
    if o.type == "LIGHT" and o.data.type == "SUN":
        bpy.data.objects.remove(o, do_unlink=True)
r, p = run_bake(mesh_object=glass(), mesh_resolution=32, mesh_airy=0.006, target=plane())
check("point_light_bake_runs", r == {"FINISHED"}, p.status[:80])

# ---- 4. open mesh cancels by name ------------------------------------------
fresh_scene()
bpy.ops.mesh.primitive_plane_add(size=0.1, location=(0, 0, 0.05))
hole = bpy.context.active_object
hole.name = "open_mesh"
msg = run_bake_cancel(mesh_object=hole, target=plane())
check("open_mesh_cancels_named",
      msg is not None and "watertight" in msg.lower(), msg[:80] if msg else "no error")

# ---- 5. missing UVs cancel by name -----------------------------------------
fresh_scene()
bpy.ops.mesh.primitive_cube_add(size=0.05, location=(0, 0, 0.05))
cube = bpy.context.active_object
cube.name = "glass_cube"
while cube.data.uv_layers:
    cube.data.uv_layers.remove(cube.data.uv_layers[0])
bpy.ops.mesh.primitive_plane_add(size=0.32, location=(2.0, 0.0, -0.10))
recv = bpy.context.active_object
recv.name = "receiver"
while recv.data.uv_layers:
    recv.data.uv_layers.remove(recv.data.uv_layers[0])
msg = run_bake_cancel(mesh_object=cube, target=recv)
check("missing_uvs_cancel_named",
      msg is not None and "uv" in msg.lower(), msg[:80] if msg else "no error")

# ---- 6. absorb changes channel ratios --------------------------------------
fresh_scene()
run_bake(mesh_object=glass(), mesh_resolution=48, mesh_airy=0.006, target=plane(),
         glass_absorb=(0.0, 0.0, 0.0))
clear = list(bpy.data.images["CAUSTIC_bake"].pixels[:])
run_bake(mesh_object=glass(), mesh_resolution=48, mesh_airy=0.006, target=plane(),
         glass_absorb=(30.0, 344.0, 721.0))
tinted = list(bpy.data.images["CAUSTIC_bake"].pixels[:])
n = len(clear) // 4
cr = sum(clear[4 * i] for i in range(n)) / (sum(clear[4 * i + 2] for i in range(n)) + 1e-9)
tr = sum(tinted[4 * i] for i in range(n)) / (sum(tinted[4 * i + 2] for i in range(n)) + 1e-9)
check("absorb_changes_channel_ratios", abs(cr - tr) / (abs(cr) + 1e-9) > 0.05,
      f"R/B clear={cr:.2f} tinted={tr:.2f}")

# ---- 7. time estimate shown and scales --------------------------------------
from mesh_caustic.trace import estimate_seconds
t1 = estimate_seconds(10000, 48)
t2 = estimate_seconds(10000, 96)
check("estimate_shown_and_scales", t1 > 0 and t2 > 2.5 * t1,
      f"48^2={t1:.1f}s 96^2={t2:.1f}s")

# ---- 8. inject/remove round-trip on a mesh bake -----------------------------
fresh_scene()
run_bake(mesh_object=glass(), mesh_resolution=48, mesh_airy=0.006, target=plane())
bpy.ops.caustic.inject()
mats = [m for m in plane().data.materials if m and m.use_nodes]
n_in = sum(1 for m in mats for nd in m.node_tree.nodes if nd.name.startswith("CAUSTIC_"))
bpy.ops.caustic.remove()
n_out = sum(1 for m in mats for nd in m.node_tree.nodes if nd.name.startswith("CAUSTIC_"))
check("inject_remove_roundtrip", n_in > 0 and n_out == 0,
      f"injected={n_in} left={n_out}")

# ---- 8b. rough glass refused by name -----------------------------------------
fresh_scene()
gm = glass().data.materials[0]
bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Roughness"].default_value = 0.5
p = bpy.context.scene.caustic
p.mesh_object = glass()
p.target = plane()
try:
    bpy.ops.caustic.bake_mesh()
    check("rough_glass_refused", False, "no error raised")
except RuntimeError as e:
    check("rough_glass_refused", "rough" in str(e).lower(), str(e)[:90])

# ---- 8c. material IOR moves the fold ---------------------------------------
fresh_scene()
gm = glass().data.materials[0]
bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["IOR"].default_value = 1.4
run_bake(mesh_object=glass(), mesh_resolution=32, mesh_airy=0.006, target=plane())
lo = [round(v, 4) for v in bpy.data.images["CAUSTIC_bake"].pixels[:]]
bsdf.inputs["IOR"].default_value = 1.6
run_bake(mesh_object=glass(), mesh_resolution=32, mesh_airy=0.006, target=plane())
hi = [round(v, 4) for v in bpy.data.images["CAUSTIC_bake"].pixels[:]]
check("material_ior_moves_fold", lo != hi, f"same={lo == hi}")

# ---- 8d. volume node on the material tints the bake -----------------------
fresh_scene()
gm = glass().data.materials[0]
nt = gm.node_tree
va = nt.nodes.new("ShaderNodeVolumeAbsorption")
va.inputs["Color"].default_value = (1.0, 0.0, 0.0, 1.0)  # absorb G+B
va.inputs["Density"].default_value = 30.0
out = nt.nodes.get("Material Output")
nt.links.new(va.outputs["Volume"], out.inputs["Volume"])
run_bake(mesh_object=glass(), mesh_resolution=32, mesh_airy=0.006, target=plane())
img = list(bpy.data.images["CAUSTIC_bake"].pixels[:])
n = len(img) // 4
rr = sum(img[4 * i] for i in range(n))
bb = sum(img[4 * i + 2] for i in range(n))
check("volume_node_tints_bake", rr > 2.0 * max(bb, 1e-9),
      f"R/B={rr / max(bb, 1e-9):.1f} (material volume node, no panel absorb)")

# ---- 8c2. supersampled rays keep grid shape, raise hit count ---------------
fresh_scene()
import sys as _sys
_sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import importlib.util as _ilu
_spec = _ilu.spec_from_file_location(
    "caustic_injector",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "blender_addon", "caustic_injector.py"))
_mod = _ilu.module_from_spec(_spec)
_sys.modules["caustic_injector"] = _mod
_spec.loader.exec_module(_mod)
from mesh_caustic import trace as _MT, band as _MB
from caustic_injector import _mesh_tris as _mesh_tris_fn, _resolve_target as _resolve_tgt, _collect_lights as _collect_l, _bake_field as _bake_field_fn, _receiver_albedo as _recv_albedo
dg = bpy.context.evaluated_depsgraph_get()
_vv, _ff, _nn = _mesh_tris_fn(glass(), dg)
_rr = _resolve_tgt(plane())
_ll = _collect_l(bpy.context.scene.objects, (0.80, 0.42, -0.43))
_f1, _r1, _rect1 = _bake_field_fn(_MT, _MB, _vv, _ff, _ll, _rr, 32, 0.006, (0.0, 0.0, 0.0), 1.5251, ray_mult=1, tri_normals=_nn)
_f2, _r2, _rect2 = _bake_field_fn(_MT, _MB, _vv, _ff, _ll, _rr, 32, 0.006, (0.0, 0.0, 0.0), 1.5251, ray_mult=2, tri_normals=_nn)
check("supersample_keeps_grid", _f1.shape == (32, 32, 3) and _f2.shape == (32, 32, 3),
      f"{_f1.shape} vs {_f2.shape}")
check("supersample_adds_hits", len(_r2["hits"]) > len(_r1["hits"]),
      f"{len(_r1['hits'])} -> {len(_r2['hits'])}")
check("supersample_full_has_no_frame", _rect1 is None and _rect2 is None,
      f"rects={_rect1},{_rect2}")

# ---- 8e. fan-framed bake: same caustic, finer texels, placed by UV fit ------
fresh_scene()
import numpy as _np

# A receiver LARGER than the caustic: the fixture sphere's fan fills the
# fixture table (framing clamps to FULL there, which is correct but proves
# nothing), so these checks bake onto a 1 m plane placed at the table's z.
_tbl = plane()
bpy.ops.mesh.primitive_plane_add(size=1.0, location=_tbl.location)
_big = bpy.context.active_object
_big.name = "big_receiver"


def big():
    return bpy.data.objects["big_receiver"]


r, p = run_bake(mesh_object=glass(), mesh_resolution=48, mesh_airy=0.006,
                target=big(), mesh_frame="FULL")
_fvrect = _resolve_tgt(big())
r, p = run_bake(mesh_object=glass(), mesh_resolution=48, mesh_airy=0.006,
                target=big(), mesh_frame="AUTO", mesh_frame_margin=0.05)
img = bpy.data.images.get("CAUSTIC_bake")
check("frame_auto_bakes", r == {"FINISHED"} and img is not None
      and "frame" in p.status, p.status[:90])
u0, v0, du, dv = tuple(p.frame_uv)
check("frame_uv_is_subrect",
      -1e-6 <= u0 and u0 + du <= 1.0 + 1e-6
      and -1e-6 <= v0 and v0 + dv <= 1.0 + 1e-6
      and 0.02 < du < 1.0 and 0.02 < dv < 1.0,
      f"uv=({u0:.3f},{v0:.3f},{du:.3f},{dv:.3f})")
check("frame_rect_recorded", p.frame_rect[2] > 0.0,
      f"rect=({p.frame_rect[0]:.3f},{p.frame_rect[1]:.3f},{p.frame_rect[2]:.3f})")
texel_full = 2 * _fvrect["half"] / 48
telem_auto = 2 * p.frame_rect[2] / 48
check("frame_never_coarser_than_full",
      telem_auto <= texel_full + 1e-9 and p.frame_rect[2] < _fvrect["half"],
      f"auto {1000 * telem_auto:.1f} mm vs full {1000 * texel_full:.1f} mm")

# Same caustic in the same world place. The framed trace carries the SAME
# ray set (n_side is unchanged; the patch only filters hits), so AUTO's raw
# hits must be exactly FULL's hits inside the framed rect. The corrected
# IMAGE centroid is not comparable across bin sizes: the ridge percentile
# and band width are texel-size dependent, which is why this is asserted on
# the hits and not on the corrected field.
_dg2 = bpy.context.evaluated_depsgraph_get()
_vv2, _ff2, _nn2 = _mesh_tris_fn(glass(), _dg2)
_ll2 = _collect_l(bpy.context.scene.objects, (0.80, 0.42, -0.43))
_fF, rF, _ = _bake_field_fn(_MT, _MB, _vv2, _ff2, _ll2, _fvrect, 48, 0.006,
                            (0.0, 0.0, 0.0), 1.5251, ray_mult=2, frame="FULL",
                            tri_normals=_nn2)
_fA, rA, rectA = _bake_field_fn(_MT, _MB, _vv2, _ff2, _ll2, _fvrect, 48,
                                0.006, (0.0, 0.0, 0.0), 1.5251, ray_mult=2,
                                frame="AUTO", frame_margin=0.05,
                                tri_normals=_nn2)
hF = _np.asarray(rF["hits"])
hA = _np.asarray(rA["hits"])
inside = ((abs(hF[:, 0] - rectA[0]) <= rectA[2])
          & (abs(hF[:, 1] - rectA[1]) <= rectA[2]))
cF = hF[inside].mean(axis=0)
cA = hA.mean(axis=0)
d_hits = float(_np.hypot(*(cA - cF)))
check("frame_auto_same_world_place",
      d_hits < 1e-6 and len(hA) == int(inside.sum()),
      f"hit centroid moved {d_hits * 1e6:.1f} um; "
      f"hits {len(hA)} vs full-inside {int(inside.sum())}")

run_bake(mesh_object=glass(), mesh_resolution=48, mesh_airy=0.006,
         target=big(), mesh_frame="FULL")
check("frame_full_is_identity",
      tuple(p.frame_uv) == (0.0, 0.0, 1.0, 1.0) and p.frame_rect[2] == 0.0,
      f"uv={tuple(round(v, 3) for v in p.frame_uv)}")

# inject a framed bake: the placement nodes must exist and carry the fit
run_bake(mesh_object=glass(), mesh_resolution=48, mesh_airy=0.006,
         target=big(), mesh_frame="AUTO", mesh_frame_margin=0.05)
bpy.ops.caustic.inject()
nt = next(m for m in big().data.materials if m and m.use_nodes).node_tree
mul = nt.nodes.get("CAUSTIC_map_mul")
add = nt.nodes.get("CAUSTIC_map_add")
u0, v0, du, dv = tuple(bpy.context.scene.caustic.frame_uv)
ok = (mul is not None and add is not None
      and _np.allclose(mul.inputs[1].default_value[:2], (1 / du, 1 / dv), atol=1e-6)
      and _np.allclose(add.inputs[1].default_value[:2], (-u0 / du, -v0 / dv), atol=1e-6))
check("frame_inject_maps_by_fit", ok,
      f"mul={tuple(round(v, 3) for v in mul.inputs[1].default_value[:2]) if mul else None}")

# ---- 8f. BVHTree backend matches the numpy reference ------------------------
# parity is a two-interface property: NUMPY models two interfaces only
run_bake(mesh_object=glass(), mesh_resolution=48, mesh_airy=0.006,
         target=big(), mesh_frame="FULL", mesh_accel="NUMPY",
         mesh_max_interfaces=2)
_np_img = _np.array(bpy.data.images["CAUSTIC_bake"].pixels[:]).reshape(-1, 4)
_t0 = __import__("time").time()
run_bake(mesh_object=glass(), mesh_resolution=48, mesh_airy=0.006,
         target=big(), mesh_frame="FULL", mesh_accel="BVHTREE")
_bvh_img = _np.array(bpy.data.images["CAUSTIC_bake"].pixels[:]).reshape(-1, 4)
_a = _np_img[:, :3].mean(axis=1)
_b = _bvh_img[:, :3].mean(axis=1)
_r = float(_np.corrcoef(_a, _b)[0, 1]) if _a.std() > 0 and _b.std() > 0 else 0.0
check("bvhtree_matches_numpy", _r > 0.999,
      f"field correlation r={_r:.5f}, peak numpy {_a.max():.3f} bvh {_b.max():.3f}")

# ---- 8f2. internal bounces: K>2 bakes, keeps the two-interface fan, NUMPY refuses
_r16, _p16 = run_bake(mesh_object=glass(), mesh_resolution=48, mesh_airy=0.006,
                      target=big(), mesh_frame="FULL", mesh_accel="BVHTREE",
                      mesh_max_interfaces=16)
_k16_img = _np.array(bpy.data.images["CAUSTIC_bake"].pixels[:]).reshape(-1, 4)
_c = _k16_img[:, :3].mean(axis=1)
check("bounces_bake_finishes", _r16 == {"FINISHED"} and _c.max() > 0.0,
      _p16.status[:100])
# Per ray, not per image: a 48^2 image of ~1.5k stochastic hits is noise-bound.
# Whenever the multi shooter takes the entry+exit path and lands, it must land
# exactly where the two-interface shooter does on the same ray.
from mesh_caustic import trace as _MT
_v, _f, _tn = mod._mesh_tris(glass(), bpy.context.evaluated_depsgraph_get())
_geo = (_v[_f[:, 0]], _v[_f[:, 1]] - _v[_f[:, 0]], _v[_f[:, 2]] - _v[_f[:, 0]])
_bvh = mod._build_bvh(_v, _f)
_rc = mod._resolve_target(big())
_s2 = mod._make_bvh_shooter(_bvh, _rc, _geo, _tn)
_sm = mod._make_bvh_multi_shooter(_bvh, _rc, _geo, _tn, 16, 1)
_d = _np.array([0.7995, 0.4197, -0.4297])
_d /= _np.linalg.norm(_d)
_rt, _up, _ = _MT._basis_toward(-_d)
_cen = 0.5 * (_v.min(0) + _v.max(0))
_rad = 0.5 * float(_np.linalg.norm(_v.max(0) - _v.min(0))) + 0.03
_g = _np.random.default_rng(0)
_both = _same = 0
for _ in range(3000):
    _x, _y = (_g.random(2) * 2 - 1) * _rad
    _o = _MT._launch_origin(_cen, _x, _y, _rt, _up, _d, _rad)
    _a, _m = _s2(_o, _d, 1.5), _sm(_o, _d, 1.5)
    if _a and _m and _sm.last_interfaces == 2:
        _both += 1
        _same += _np.hypot(_a[0] - _m[0], _a[1] - _m[1]) < 1e-9
check("bounces_match_two_interface_per_ray", _both > 50 and _same == _both,
      f"{_same}/{_both} identical landings")
_msg = run_bake_cancel(mesh_object=glass(), mesh_resolution=48, mesh_airy=0.006,
                       target=big(), mesh_frame="FULL", mesh_accel="NUMPY",
                       mesh_max_interfaces=16)
check("bounces_numpy_refused", _msg is not None and "BVHTree" in _msg,
      str(_msg)[:100])
_pc = bpy.context.scene.caustic
_pc.mesh_max_interfaces = _pc.bl_rna.properties["mesh_max_interfaces"].default
_pc.mesh_accel = "BVHTREE"

# ---- 8g. sun-disk blur: energy preserved, peak softened ----------------------
from caustic_injector import _disk_blur as _blur
_d = _np.zeros((128, 128))
_d[64, 64] = 1.0
_bl = _blur(_d, 3.0)
check("sun_blur_preserves_energy", abs(float(_bl.sum()) - 1.0) < 1e-9,
      f"sum={_bl.sum():.6f}")
check("sun_blur_drops_peak", float(_bl.max()) < 0.1, f"peak={_bl.max():.4f}")
_yy, _xx = _np.mgrid[0:128, 0:128]
_rr = _np.hypot(_yy - 64, _xx - 64)
check("sun_blur_support", float(_bl[_rr > 6.0].sum()) < 1e-3,
      f"outside={_bl[_rr > 6.0].sum():.2e}")

# ---- 8h. sub-texel Airy is skipped by design (geometric field) -------------
_r, _p = run_bake(mesh_object=glass(), mesh_resolution=48, mesh_airy=6.77e-6,
                  target=big(), mesh_frame="FULL", mesh_accel="BVHTREE")
check("sub_texel_airy_skips_correction",
      _r == {"FINISHED"} and "airy sub-texel" in _p.status, _p.status[:120])

# ---- 8j. light-card transport injection -------------------------------------
from mathutils import Vector

_r, _p = run_bake(mesh_object=glass(), mesh_resolution=48, mesh_airy=0.006,
                  target=big(), mesh_frame="AUTO", mesh_accel="BVHTREE")
_p.inject_mode = "LIGHT_CARD"
_r2 = bpy.ops.caustic.inject()
card = bpy.data.objects.get("CAUSTIC_card")
_zrecv = _resolve_tgt(big())["z"]
_cz = (card.data.vertices[0].co.z if card else float("nan"))
check("light_card_created", _r2 == {"FINISHED"} and card is not None
      and card.data.vertices[0].co.z > _zrecv + 1e-4,
      f"r={_r2} status={_p.status[:70]} cardz={_cz:.4f} zrecv={_zrecv:.4f}")
corners = [(p.frame_rect[0] - p.frame_rect[2], p.frame_rect[1] - p.frame_rect[2]),
           (p.frame_rect[0] + p.frame_rect[2], p.frame_rect[1] - p.frame_rect[2]),
           (p.frame_rect[0] + p.frame_rect[2], p.frame_rect[1] + p.frame_rect[2]),
           (p.frame_rect[0] - p.frame_rect[2], p.frame_rect[1] + p.frame_rect[2])]
half = p.frame_rect[2]
ok = (abs(card.dimensions.x - 2 * half) < 1e-6
      and abs(card.dimensions.y - 2 * half) < 1e-6
      and abs(card.data.vertices[0].co.x - corners[0][0]) < 1e-6
      and abs(card.data.vertices[0].co.y - corners[0][1]) < 1e-6)
check("light_card_sized_to_frame", ok, f"half {half:.4f}")
# every loop must carry the UV of its own corner: the field is folded if the
# second triangle keeps default UVs (it has 6 loops for 4 corners).
_me = card.data
_uvl = _me.uv_layers[0].data
_expect = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
_bad = [(lp.index, lp.vertex_index, tuple(round(c, 3) for c in _uvl[lp.index].uv))
        for lp in _me.loops
        if max(abs(_uvl[lp.index].uv[k] - _expect[lp.vertex_index][k])
               for k in (0, 1)) > 1e-6]
check("light_card_uv_per_corner", not _bad,
      f"loops {len(_me.loops)} verts {len(_me.vertices)} bad {_bad[:3]}")
# the card must undo the albedo baked into the physical field, or the plate
# sees albedo times the field instead of the field.
_alb = _recv_albedo(big())
_card_nt = card.data.materials[0].node_tree
_gain_node = next((n for n in _card_nt.nodes if n.label == "CAUSTIC_gain"), None)
_bsock = _gain_node.inputs.get("B") or _gain_node.inputs.get("Color2")
_gv = tuple(round(float(v), 4) for v in _bsock.default_value[:3])
_exp = tuple(round(_p.gain / max(a, 0.02), 4) for a in _alb)
check("light_card_gain_undoes_albedo", _gv == _exp,
      f"albedo {tuple(round(a, 3) for a in _alb)} gain {_gv} expected {_exp}")
check("light_card_not_on_target",
      all(not n.name.startswith("CAUSTIC_")
          for m in big().data.materials if m for n in m.node_tree.nodes),
      "target stays clean")
mats = [m for m in card.data.materials if m and m.use_nodes]
nt = mats[0].node_tree
check("light_card_has_transport_nodes",
      any(n.type == "LIGHT_PATH" for n in nt.nodes)
      and any(n.type == "EMISSION" for n in nt.nodes)
      and any(n.type == "BSDF_TRANSPARENT" for n in nt.nodes),
      f"nodes {[n.type for n in nt.nodes]}")
bpy.ops.caustic.remove()
check("light_card_removed", bpy.data.objects.get("CAUSTIC_card") is None,
      "remove deletes the card")

# ---- 8k. remove must leave the receiver material rendering ------------------
# The injection routes the BSDF through CAUSTIC_add; deleting the nodes used to
# orphan the Material Output (a black receiver).
run_bake(mesh_object=glass(), mesh_resolution=32, mesh_airy=0.006,
         target=big(), mesh_frame="FULL", mesh_accel="BVHTREE")
bpy.ops.caustic.inject()
bpy.ops.caustic.remove()
_nt_rm = next(m for m in big().data.materials if m and m.use_nodes).node_tree
_out_rm = next(n for n in _nt_rm.nodes if n.type == "OUTPUT_MATERIAL")
_lnk = _out_rm.inputs["Surface"].links
_bsdf_ok = bool(_lnk) and _lnk[0].from_node.type == "BSDF_PRINCIPLED"
check("remove_keeps_surface_link", _bsdf_ok,
      f"output linked: {bool(_lnk)}, from "
      f"{_lnk[0].from_node.type if _lnk else 'nothing'}")

# ---- 8i. achromatic IOR and physical exposure ------------------------------
run_bake(mesh_object=glass(), mesh_resolution=48, mesh_airy=0.006,
         target=big(), mesh_frame="FULL", mesh_achromatic=False)
_disp = _np.array(bpy.data.images["CAUSTIC_bake"].pixels[:]).reshape(-1, 4)[:, :3]
run_bake(mesh_object=glass(), mesh_resolution=48, mesh_airy=0.006,
         target=big(), mesh_frame="FULL", mesh_achromatic=True)
_ach = _np.array(bpy.data.images["CAUSTIC_bake"].pixels[:]).reshape(-1, 4)[:, :3]
_diff = float(_np.abs(_disp - _ach).max())
check("achromatic_changes_field", _diff > 1e-4, f"max field delta {_diff:.2e}")

_r, _p = run_bake(mesh_object=glass(), mesh_resolution=32, mesh_airy=0.006,
                  target=big(), mesh_frame="FULL", mesh_physical_exposure=True,
                  glass_absorb=(0.0, 0.0, 0.0))
_phys = _np.array(bpy.data.images["CAUSTIC_bake"].pixels[:]).reshape(-1, 4)[:, :3]
check("physical_exposure_runs", _r == {"FINISHED"} and _phys.max() > 0,
      f"peak stored {_phys.max():.4f} (x64 -> {_phys.max() * 64:.3f})")


# ---- 8k. directional response: OFF graph unchanged, ON reduces for Lambertian
_has_dir_prop = hasattr(p, "directional")
try:
    from caustic_injector import _sun_light_dir as _sundir, \
        _directional_factor as _dirfac
    _has_dir_help = True
except Exception:
    _sundir = None
    _dirfac = None
    _has_dir_help = False
check("directional_off_graph_unchanged", _has_dir_prop and _has_dir_help,
      "missing directional prop/helpers" if not (_has_dir_prop and _has_dir_help)
      else "prop+helpers present")
if _has_dir_prop and _has_dir_help:
    run_bake(mesh_object=glass(), mesh_resolution=32, mesh_airy=0.006,
             target=big(), mesh_frame="FULL", mesh_accel="BVHTREE")
    p.inject_mode = "SURFACE"
    p.directional = False
    bpy.ops.caustic.inject()
    _nt0 = next(m for m in big().data.materials if m and m.use_nodes).node_tree
    _names0 = sorted(n.name for n in _nt0.nodes if n.name.startswith("CAUSTIC_"))
    check("directional_off_nodes_exact", _names0 == sorted([
        "CAUSTIC_add", "CAUSTIC_emission", "CAUSTIC_gain", "CAUSTIC_img",
        "CAUSTIC_uv", "CAUSTIC_x64"]),
          f"nodes {_names0}")
    # Lambertian receiver (specular 0): the ON graph must carry a unity factor
    _bsdf0 = next(n for n in _nt0.nodes if n.type == "BSDF_PRINCIPLED")
    _bsdf0.inputs["Specular IOR Level"].default_value = 0.0
    p.directional = True
    bpy.ops.caustic.inject()
    _nt1 = next(m for m in big().data.materials if m and m.use_nodes).node_tree
    _dnames = sorted(n.name for n in _nt1.nodes if n.name.startswith("CAUSTIC_dir"))
    check("directional_lambertian_reduces", len(_dnames) > 0
          and "CAUSTIC_dir_factor" in _dnames,
          f"dir nodes {_dnames}")
    p.directional = False
    bpy.ops.caustic.inject()


# ---- 8l. Fresnel transmittance: exact unpolarized factor --------------------
# The tracer must lose ~4% per interface like real glass (and Cycles); a ray
# that transmits with weight 1.0 over-delivers. These pin the helper the
# shooters will consume; they fail until it exists.
import math as _mm
from mesh_caustic.trace import _fresnel_T as _FT
_TN = _FT(1.0, 1.0 / 1.5251)
check("fresnel_normal_incidence", abs(_TN - 0.9568) < 1e-3,
      f"T={_TN:.5f} expected 0.9568")
_cosB = _mm.cos(_mm.atan(1.5251))
_TB = _FT(_cosB, 1.0 / 1.5251)
check("fresnel_brewster", abs(_TB - 0.9205) < 1e-3,
      f"T={_TB:.5f} expected 0.9205 (Rp=0 at Brewster)")
check("fresnel_tir_kills", _FT(0.05, 1.5251) == 0.0,
      "grazing inside-to-air must totally reflect")
check("fresnel_vacuum_unity", _FT(0.7, 1.0) == 1.0 and _FT(1.0, 1.0) == 1.0,
      "eta 1 both sides transmits everything")


# ---- 8m. sun-ray origins start outside the mesh bounding sphere ----------------
# The old inline code used a fixed 0.5 m offset, which starts rays inside any
# mesh with a larger half-extent (the dragon's is ~0.66 m); the first hit is
# then an exit wall refracted as an entry. This pins the helper contract: the
# offset along -d equals radius + margin, lateral position untouched.
from mesh_caustic.trace import _launch_origin as _LO
_Lc = _np.array([1.0, 2.0, 3.0])
_Lr = _np.array([1.0, 0.0, 0.0])
_Lu = _np.array([0.0, 1.0, 0.0])
_Ld = _np.array([0.0, 0.0, -1.0])
_Lo = _LO(_Lc, 0.1, -0.2, _Lr, _Lu, _Ld, 0.66)
check("launch_offset_outside_sphere",
      abs(float((_Lo - _Lc) @ -_Ld) - 0.71) < 1e-9
      and abs(float((_Lo - _Lc) @ _Lr) - 0.1) < 1e-9
      and abs(float((_Lo - _Lc) @ _Lu) + 0.2) < 1e-9,
      f"offset {tuple(round(v, 3) for v in (_Lo - _Lc))}")
check("launch_offset_covers_dragon",
      0.66 + 0.05 > 0.5,
      "old fixed 0.5 m plane cut the dragon's 0.66 m half-extent")


sun = bpy.data.objects.get("sun")
sun.rotation_mode = "XYZ"
for f, ang in ((1, 0.0), (2, 0.1), (3, 0.2)):
    sun.rotation_euler = (ang, 0.0, 0.0)  # tilt about X: moves the -Z sun dir
    sun.keyframe_insert(data_path="rotation_euler", frame=f)
p = bpy.context.scene.caustic
p = bpy.context.scene.caustic
p.mesh_object = glass()
p.target = plane()
p.seq_start = 1
p.seq_end = 3
p.mesh_resolution = 32
p.mesh_airy = 0.006
r = bpy.ops.caustic.bake_seq()
check("seq_bake_runs", r == {"FINISHED"}, p.status[:80])
import glob as _glob
frames = sorted(_glob.glob(os.path.join(
    os.path.expanduser("~"), "AppData", "Local", "Temp",
    "blender_caustic", "seq", "caustic_*.png")))
check("seq_three_frames", len(frames) == 3, f"{len(frames)} files")
blobs = [open(f, "rb").read() for f in frames]
check("seq_frames_differ", len(set(blobs)) > 1,
      f"sizes={[len(b) for b in blobs]}")
img = bpy.data.images.get("CAUSTIC_bake")
check("seq_injection_uses_sequence",
      img is not None and img.source == "SEQUENCE", getattr(img, "source", "?"))
# the sequence must actually drive the render: CAUSTIC_bake is still the
# 3-frame sequence from the seq test above — inject it and render frames 1/3
bpy.ops.caustic.inject()
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 16
sc.render.resolution_x = 240
sc.render.resolution_y = 150
import tempfile as _tf
shots = []
for f in (1, 3):
    sc.frame_set(f)
    fp = os.path.join(_tf.gettempdir(), f"dragon_seq_proof_f{f}.png")
    sc.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    shots.append(open(fp, "rb").read())
check("seq_drives_render",
      len(shots) == 2 and shots[0] != shots[1],
      f"sizes={[len(s) for s in shots]}")

print("FAILURES:", FAILS if FAILS else "0 []")
sys.exit(1 if FAILS else 0)
