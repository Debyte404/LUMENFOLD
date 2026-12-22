"""dragon_addon_beauty.py -- reproducible ours-injected dragon panel.

Drives the addon's any-mesh Bake end to end on models/dragon_glass.blend:
bake the dragon, inject into the receiver plane (Cycles caustics off), render
CAM_beauty with the paper-grade settings from tools/dragon_spike_render.py.
Writes a JSON sidecar with the measured numbers so EVIDENCE can quote them.

Usage (Steam Blender 5.2):
  blender --background --factory-startup --python tools/dragon_addon_beauty.py -- \
      --res 1024 --ray-mult 1 --frame AUTO --w 2560 --h 1440 --samples 1024 \
      --out out/dragon_suite/addon_ours_2560_framed.png
"""
import argparse
import importlib.util
import json
import os
import sys
import time

import bpy

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_ROOT, "tools"))

ADDON = os.path.join(_ROOT, "blender_addon", "caustic_injector.py")
BLEND = os.path.join(_ROOT, "models", "dragon_glass.blend")


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--blend", default=BLEND)
    ap.add_argument("--res", type=int, default=1024)
    ap.add_argument("--ray-mult", type=int, default=1)
    ap.add_argument("--frame", default="AUTO", choices=["AUTO", "FULL"])
    ap.add_argument("--accel", default="BVHTREE", choices=["BVHTREE", "NUMPY"])
    ap.add_argument("--achromatic", action="store_true",
                    help="scalar IOR (match Cycles' achromatic glass) instead "
                         "of per-channel BK7 dispersion")
    ap.add_argument("--physical", action="store_true",
                    help="write the field in physical radiance (requires gain 1.0)")
    ap.add_argument("--denoiser", default="OPENIMAGEDENOISE",
                    choices=["OPENIMAGEDENOISE", "OPTIX"])
    ap.add_argument("--glow", action="store_true",
                    help="compositor Fog Glow on the render (display effect)")
    ap.add_argument("--inject-mode", default="SURFACE",
                    choices=["SURFACE", "LIGHT_CARD"],
                    help="SURFACE = emission on the receiver (matched panel); "
                         "LIGHT_CARD = invisible emissive card (transport)")
    ap.add_argument("--directional", action="store_true",
                    help="modulate the injected caustic by the receiver's "
                         "specular BRDF for the sun direction (glossy "
                         "receivers answer at the right angles; Lambertian "
                         "receivers are unchanged)")
    ap.add_argument("--sun-jitter", action="store_true",
                    help="sample the sun's disk per ray (cone of half-angle "
                         "angle/2) instead of parallel rays; integrates the "
                         "solar penumbra directly and skips the post blur")
    ap.add_argument("--max-interfaces", type=int, default=2,
                    help="glass interfaces per light path; 2 reproduces the "
                         "earlier renders, 15 is the addon default (EVIDENCE "
                         "59; BVHTREE only)")
    ap.add_argument("--glass-absorb", default="0,0,0",
                    help="illustrative or measured Beer-Lambert coefficients "
                         "per metre at 650/550/450 nm, R/G/B")
    ap.add_argument("--archived-transport",
                    help="render the matching 2- or 15-interface field from "
                         "docs/data/dragon_transport.npz on the benchmark scene")
    ap.add_argument("--exr", action="store_true",
                    help="write linear OpenEXR instead of PNG (measurement; "
                         "bypasses the display transform)")
    ap.add_argument("--margin", type=float, default=0.15)
    ap.add_argument("--airy", type=float, default=6.77e-6,
                    help="display Airy width, metres; the canonical 6.77 um "
                         "is sub-texel at this scale, so the bake shows the "
                         "geometric field and the sun blur supplies the softness")
    ap.add_argument("--gain", type=float, default=0.25)
    ap.add_argument("--table-rough", type=float, default=None,
                    help="override the receiver table's Principled roughness "
                         "(polished-table rig for the directional comparison; "
                         "recorded in the metrics sidecar)")
    ap.add_argument("--w", type=int, default=2560)
    ap.add_argument("--h", type=int, default=1440)
    ap.add_argument("--lens-scale", type=float, default=1.0,
                    help="scale the beauty camera focal length")
    ap.add_argument("--shift-y", type=float,
                    help="override vertical framing on the beauty camera")
    ap.add_argument("--samples", type=int, default=1024)
    ap.add_argument("--seed", type=int, default=20261117,
                    help="seed for launch and Fresnel-path sampling")
    ap.add_argument("--field-out",
                    help="save the physical linear bake field as a NumPy array")
    ap.add_argument("--ref-frame",
                    help="NPZ export whose receiver frame the fresh bake must match")
    ap.add_argument("--out", default=os.path.join(
        _ROOT, "out", "dragon_suite", "addon_ours_2560_framed.png"))
    return ap.parse_args(argv)


def load_addon():
    spec = importlib.util.spec_from_file_location("caustic_injector", ADDON)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.register()
    return mod


def load_archived_bake(mod, props, args):
    """Place the scored radiance field in its original receiver frame."""
    import numpy as np

    if (args.max_interfaces not in (2, 15) or not args.physical
            or not args.achromatic or args.frame != "FULL"):
        raise ValueError("Archived transport needs K=2 or 15 with physical, achromatic, FULL settings")
    with np.load(args.archived_transport) as data:
        radiance = data[f"bake_k{args.max_interfaces}"]
        rect = tuple(data["frame_m"])
    if radiance.shape != (args.res, args.res) or not np.isfinite(radiance).all():
        raise ValueError("Invalid archived transport field for the requested resolution")
    if radiance.min() < 0 or radiance.max() > 64:
        raise ValueError("Archived transport would be clipped by the injection image")
    props.frame_rect = rect
    props.frame_uv = mod._uv_rect_for_world_rect(props.target, rect)
    path = os.path.splitext(args.out)[0] + "_field.png"
    mod._write_bake_image(np.repeat(radiance[..., None], 3, axis=2), path)
    props.image_path = path
    props.status = f"Archived geometric transport, {args.max_interfaces} interfaces"


def main():
    a = parse_args()
    a.glass_absorb = tuple(float(v) for v in a.glass_absorb.split(","))
    if len(a.glass_absorb) != 3 or any(v < 0 for v in a.glass_absorb):
        raise ValueError("--glass-absorb must be three nonnegative R,G,B values")
    a.out = os.path.abspath(a.out)  # Blender resolves relative render paths
    # against the .blend's directory, not the process CWD
    bpy.ops.wm.open_mainfile(filepath=a.blend)
    mod = load_addon()
    # The add-on's default temp PNG is shared by Blender processes. Give each
    # reproducible driver run its own directory so parallel K=2/K=15 renders
    # cannot overwrite one another's injected texture.
    run_tag = os.path.splitext(os.path.basename(a.out))[0]
    mod.TMP_DIR = os.path.join(os.path.dirname(a.out),
                               f".{run_tag}_caustic_tmp")
    field_out = os.path.abspath(a.field_out) if a.field_out else None
    reference_frame = None
    reference_vertices = None
    reference_faces = None
    if a.ref_frame:
        if a.archived_transport:
            raise ValueError("--ref-frame requires a fresh bake")
        import numpy as np
        with np.load(os.path.abspath(a.ref_frame)) as source:
            reference_frame = tuple(float(v) for v in source["frame_rect"])
            reference_vertices = np.asarray(source["verts"], dtype=float)
            reference_faces = np.asarray(source["tris"], dtype=np.int64)
        if len(reference_frame) != 3 or reference_frame[2] <= 0:
            raise ValueError("reference frame must be (cx, cy, positive half-width)")
        original_resolve_target = mod._resolve_target

        def resolve_target_in_reference_frame(target):
            receiver = dict(original_resolve_target(target))
            receiver["cx"], receiver["cy"], receiver["half"] = reference_frame
            return receiver

        mod._resolve_target = resolve_target_in_reference_frame

    original_mesh_tris = mod._mesh_tris
    mesh_vertex_max_abs_diff = None
    mesh_faces_match = None

    def world_mesh_tris(obj, depsgraph):
        nonlocal mesh_vertex_max_abs_diff, mesh_faces_match
        import numpy as np
        verts, faces, normals = original_mesh_tris(obj, depsgraph)
        matrix = np.asarray(obj.matrix_world, dtype=float)
        verts = np.asarray(verts, dtype=float) @ matrix[:3, :3].T + matrix[:3, 3]
        normals = np.asarray(normals, dtype=float) @ np.linalg.inv(matrix[:3, :3])
        normals /= np.maximum(np.linalg.norm(normals, axis=2, keepdims=True), 1e-12)
        faces = np.asarray(faces, dtype=np.int64)
        if reference_vertices is not None:
            mesh_faces_match = bool(np.array_equal(faces, reference_faces))
            if verts.shape != reference_vertices.shape:
                raise ValueError(
                    f"world mesh vertices {verts.shape} do not match reference "
                    f"{reference_vertices.shape}")
            mesh_vertex_max_abs_diff = float(
                np.max(np.abs(verts - reference_vertices)))
            if not mesh_faces_match or mesh_vertex_max_abs_diff > 1e-5:
                raise ValueError(
                    "world mesh does not match referee export: "
                    f"faces_match={mesh_faces_match}, "
                    f"max_vertex_error={mesh_vertex_max_abs_diff:.3e}")
        return verts, faces, normals

    mod._mesh_tris = world_mesh_tris
    field_summary = None
    if field_out or reference_frame is not None:
        if a.archived_transport:
            raise ValueError("field capture and frame matching require a fresh bake")
        import numpy as np
        original_bake_field = mod._bake_field

        def capture_bake_field(*args, **kwargs):
            nonlocal field_summary
            kwargs["jitter_seed"] = a.seed
            result = original_bake_field(*args, **kwargs)
            if field_out:
                os.makedirs(os.path.dirname(field_out), exist_ok=True)
                np.save(field_out, result[0])
                field_summary = {
                    "shape": list(result[0].shape),
                    "channel_sums": [float(result[0][..., c].sum())
                                     for c in range(result[0].shape[-1])],
                    "channel_maxima": [float(result[0][..., c].max())
                                       for c in range(result[0].shape[-1])],
                }
                print("FIELD_SAVED", field_out, field_summary)
            if reference_frame is not None:
                return result[0], result[1], reference_frame
            return result

        mod._bake_field = capture_bake_field
    p = bpy.context.scene.caustic
    p.bake_source = "MESH"
    p.mesh_object = bpy.data.objects["dragon"]
    p.target = bpy.data.objects["Plane"]
    dg = bpy.context.evaluated_depsgraph_get()
    _, mesh_faces, _ = mod._mesh_tris(p.mesh_object, dg)
    mesh_triangles = int(len(mesh_faces))
    p.mesh_resolution = a.res
    p.mesh_airy = a.airy
    p.gain = a.gain
    p.glass_absorb = a.glass_absorb
    if hasattr(p, "mesh_ray_mult"):
        p.mesh_ray_mult = a.ray_mult
    if hasattr(p, "mesh_frame"):
        p.mesh_frame = a.frame
        p.mesh_frame_margin = a.margin
    if hasattr(p, "mesh_accel"):
        p.mesh_accel = a.accel
    if hasattr(p, "mesh_achromatic"):
        p.mesh_achromatic = a.achromatic
    if hasattr(p, "mesh_physical_exposure"):
        p.mesh_physical_exposure = a.physical
    if hasattr(p, "inject_mode"):
        p.inject_mode = a.inject_mode
    if hasattr(p, "directional"):
        p.directional = a.directional
    if hasattr(p, "mesh_sun_jitter"):
        p.mesh_sun_jitter = a.sun_jitter
    if hasattr(p, "mesh_max_interfaces"):
        p.mesh_max_interfaces = a.max_interfaces
    if a.table_rough is not None:
        for m in bpy.data.objects["Plane"].data.materials:
            if not (m and m.use_nodes):
                continue
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Roughness"].default_value = float(a.table_rough)
    if a.physical:
        p.gain = 1.0  # physical radiance must not be scaled twice

    if any(v > 0.0 for v in a.glass_absorb):
        for mat in p.mesh_object.data.materials:
            if mat and mat.use_nodes:
                mod._absorb_into_material(mat, a.glass_absorb)
    material = mod._resolve_material(p.mesh_object)
    from mesh_caustic import trace as MT
    bake_ior = (float(material["ior"]) if a.achromatic
                else list(MT.ior_rgb(material["ior"])))

    t0 = time.time()
    if a.archived_transport:
        os.makedirs(os.path.dirname(a.out), exist_ok=True)
        load_archived_bake(mod, p, a)
    elif bpy.ops.caustic.bake_mesh() != {"FINISHED"}:
        raise SystemExit(f"bake failed: {p.status}")
    bake_s = time.time() - t0
    print("BAKE_STATUS", p.status)

    t1 = time.time()
    if bpy.ops.caustic.inject() != {"FINISHED"}:
        raise SystemExit("inject failed")
    if a.archived_transport:
        # The archived field is defined only on its recorded receiver window.
        # Extending a boundary texel outside it produces streaks on the table.
        for material in p.target.data.materials:
            texture = material.node_tree.nodes.get("CAUSTIC_img")
            if texture is not None:
                texture.extension = "CLIP"
    inject_s = time.time() - t1

    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.render.resolution_x = a.w
    sc.render.resolution_y = a.h
    sc.cycles.samples = a.samples
    try:
        sc.cycles.use_denoising = True
        sc.cycles.denoiser = a.denoiser
    except Exception as e:
        print("DENOISE_FALLBACK", e)
    sc.cycles.blur_glossy = 0.0
    sc.cycles.max_bounces = 12
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 12
    sc.cycles.volume_bounces = 8 if any(v > 0.0 for v in a.glass_absorb) else 0
    sc.cycles.sample_clamp_indirect = 0.0
    sc.cycles.use_adaptive_sampling = False
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.refresh_devices()
        prefs.compute_device_type = "OPTIX"
        for d in prefs.devices:
            d.use = True
        sc.cycles.device = "GPU"
    except Exception as e:
        print("DEVICE_FALLBACK", e)
    sc.camera = bpy.data.objects["CAM_beauty"]
    if a.lens_scale <= 0:
        raise ValueError("Camera lens scale must be positive")
    sc.camera.data.lens *= a.lens_scale
    if a.shift_y is not None:
        sc.camera.data.shift_y = a.shift_y
    if a.glow:
        # display effect only: Fog Glow makes the emission read as light on a
        # surface instead of a pasted texture. Labelled in the figure/EVIDENCE.
        ng = bpy.data.node_groups.new("CausticGlow", "CompositorNodeTree")
        sc.compositing_node_group = ng
        sc.use_nodes = True
        rl = ng.nodes.new("CompositorNodeRLayers")
        glare = ng.nodes.new("CompositorNodeGlare")
        glare.inputs["Type"].default_value = "Fog Glow"
        glare.inputs["Quality"].default_value = "High"
        glare.inputs["Threshold"].default_value = 1.0
        glare.inputs["Size"].default_value = 7
        glare.inputs["Strength"].default_value = 0.5
        comp = ng.nodes.new("NodeGroupOutput")
        ng.interface.new_socket("Image", in_out="OUTPUT",
                                socket_type="NodeSocketColor")
        ng.links.new(rl.outputs["Image"], glare.inputs["Image"])
        ng.links.new(glare.outputs["Image"], comp.inputs["Image"])
    sc.render.resolution_percentage = 100
    if a.exr:
        sc.render.image_settings.file_format = "OPEN_EXR"
        sc.render.image_settings.color_depth = "32"
    else:
        sc.render.image_settings.file_format = "PNG"
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    sc.render.filepath = a.out
    t2 = time.time()
    bpy.ops.render.render(write_still=True)
    render_s = time.time() - t2

    sidecar = os.path.splitext(a.out)[0] + "_metrics.json"
    metrics = {
        "res": a.res, "ray_mult": a.ray_mult, "frame": a.frame,
        "airy": a.airy, "gain": a.gain, "samples": a.samples,
        "achromatic": a.achromatic, "physical": a.physical,
        "denoiser": a.denoiser, "glow": a.glow,
        "inject_mode": a.inject_mode, "directional": a.directional,
        "sun_jitter": a.sun_jitter, "max_interfaces": a.max_interfaces,
        "glass_absorb_requested_per_m": list(a.glass_absorb),
        "archived_transport": a.archived_transport,
        "seed": a.seed, "field_out": field_out,
        "reference_frame_rect": list(reference_frame)
        if reference_frame is not None else None,
        "field_summary": field_summary, "material_ior_550": float(material["ior"]),
        "mesh_triangles": mesh_triangles,
        "mesh_faces_match": mesh_faces_match,
        "mesh_vertex_max_abs_diff": mesh_vertex_max_abs_diff,
        "ior_rgb": bake_ior,
        "absorption_per_m": list(material["absorb"] or p.glass_absorb),
        "receiver_albedo": list(mod._target_albedo(p.target)),
        "lens_mm": sc.camera.data.lens,
        "shift_y": sc.camera.data.shift_y,
        "table_rough": a.table_rough, "exr": a.exr,
        "out_size": [a.w, a.h], "bake_s": round(bake_s, 1),
        "inject_s": round(inject_s, 1), "render_s": round(render_s, 1),
        "status": p.status,
        "frame_uv": list(p.frame_uv) if hasattr(p, "frame_uv") else None,
        "frame_rect": list(p.frame_rect) if hasattr(p, "frame_rect") else None,
    }
    with open(sidecar, "w") as f:
        json.dump(metrics, f, indent=2)
    print("DRIVER_OK", json.dumps(metrics))


if __name__ == "__main__":
    main()
