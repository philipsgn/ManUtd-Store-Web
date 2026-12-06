"""
Verification & 3-Angle QA Render Script for Clean Rebuild v2 — Module M01 (01_Pitch)
Checks:
- Collection 01_Pitch bounding box & individual component dims vs SPEC.md (max dev <= 2%)
- Triangle budget (<= 12,000 tris), scale == (1,1,1), zero .00x duplicates
- Locked Seam Markers: SPAWN_pitch_center, INT_sw_tunnel, INT_1910_tunnel
- Renders 3 daylight QA PNGs to blender/renders/
"""

import math
import os
import time
import bpy
from mathutils import Vector

RENDER_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\renders"


def world_bbox(objs):
    bpy.context.view_layer.update()
    min_v = Vector((float('inf'), float('inf'), float('inf')))
    max_v = Vector((float('-inf'), float('-inf'), float('-inf')))
    for obj in objs:
        if obj.type != 'MESH' or obj.name.startswith('COL_'):
            continue
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            min_v.x = min(min_v.x, wc.x)
            min_v.y = min(min_v.y, wc.y)
            min_v.z = min(min_v.z, wc.z)
            max_v.x = max(max_v.x, wc.x)
            max_v.y = max(max_v.y, wc.y)
            max_v.z = max(max_v.z, wc.z)
    return (max_v - min_v), min_v, max_v


def count_tris(collection):
    total = 0
    for obj in collection.objects:
        if obj.type == 'MESH' and not obj.name.startswith('COL_'):
            for poly in obj.data.polygons:
                total += max(1, len(poly.vertices) - 2)
    return total


def verify_metrics():
    c01 = bpy.data.collections.get("01_Pitch")
    assert c01 is not None, "Missing collection 01_Pitch"

    checks = [
        ("Pitch_Turf (105x68m)", [bpy.data.objects["Pitch_Turf"]], (105.0, 68.0, None), False),
        ("Goal_West (2.095x7.56x2.56m)", [bpy.data.objects["Goal_West"]], (2.095, 7.56, 2.56), False),
        ("Goal_East (2.095x7.56x2.56m)", [bpy.data.objects["Goal_East"]], (2.095, 7.56, 2.56), False),
        ("Pitch_Runoff_Apron (117x80m)", [bpy.data.objects["Pitch_Runoff_Apron"]], (117.0, 80.0, None), False),
        ("Pitch_SW_Tunnel_Collar (4.5x3.5x3.20m local)", [bpy.data.objects["Pitch_SW_Tunnel_Collar"]], (4.50, 3.50, 3.20), True),
    ]

    print("=== BANG DO BOUNDING BOX M01 (01_Pitch v2) ===")
    max_dev = 0.0
    for label, objs, spec, use_local in checks:
        dim = objs[0].dimensions.copy() if use_local else world_bbox(objs)[0]
        parts = []
        for axis, val, s in zip(('X', 'Y', 'Z'), (dim.x, dim.y, dim.z), spec):
            if s is not None:
                dev = abs(val - s) / s * 100.0
                max_dev = max(max_dev, dev)
                parts.append(f"{axis}: {val:.3f}m/{s:.3f}m ({dev:.2f}%)")
        print(f"- {label}: " + " | ".join(parts))

    sw_obj = bpy.data.objects["Pitch_SW_Tunnel_Collar"]
    sw_rot_deg = math.degrees(sw_obj.rotation_euler.z)
    print(f"- Pitch_SW_Tunnel_Collar RotZ: {sw_rot_deg:.2f} deg (expected -45.00 +/- 0.10 deg)")
    assert abs(sw_rot_deg - (-45.0)) <= 0.1, f"SW Tunnel Z-rotation {sw_rot_deg:.2f} != -45.0!"

    col_dim, col_min, col_max = world_bbox(list(c01.objects))
    tris = count_tris(c01)
    bad_scales = [o.name for o in c01.objects if any(abs(s - 1.0) > 1e-4 for s in o.scale)]
    dup_names = [o.name for o in c01.objects if ".00" in o.name]
    req_markers = ["COL_Pitch_Ground", "SPAWN_pitch_center", "INT_sw_tunnel", "INT_1910_tunnel"]
    missing = [m for m in req_markers if bpy.data.objects.get(m) is None]

    print(f"- 01_Pitch Total Bounds: ({col_min.x:.2f},{col_min.y:.2f},{col_min.z:.2f}) -> ({col_max.x:.2f},{col_max.y:.2f},{col_max.z:.2f}) | Dim: {col_dim.x:.2f}x{col_dim.y:.2f}x{col_dim.z:.2f}m")
    print(f"- Renderable Triangles: {tris} (v2 M01 limit <= 12,000)")
    print(f"- Max Spec Deviation: {max_dev:.2f}% (limit <= 2.0%)")
    print(f"- Bad Scales: {bad_scales} | Duplicate .00x: {dup_names} | Missing Markers: {missing}")

    assert max_dev <= 2.0, f"Spec deviation {max_dev:.2f}% > 2.0%!"
    assert tris <= 12000, f"Tris {tris} > 12,000!"
    assert not bad_scales and not dup_names and not missing


def render_qa_shots():
    os.makedirs(RENDER_DIR, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = 16

    # Setup temporary overcast Manchester daylight world & sun
    world = bpy.data.worlds.new("_Tmp_M01_World")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.55, 0.63, 0.74, 1.0)
        bg.inputs[1].default_value = 0.85
    old_world = scene.world
    scene.world = world

    sun_data = bpy.data.lights.new("_Tmp_M01_Sun", type='SUN')
    sun_data.energy = 2.8
    sun_data.angle = 0.21
    sun_obj = bpy.data.objects.new("_Tmp_M01_Sun", sun_data)
    sun_obj.rotation_euler = (0.65, 0.25, 0.72)
    scene.collection.objects.link(sun_obj)

    cam_data = bpy.data.cameras.new("_Tmp_M01_Cam")
    cam_data.clip_start = 0.1
    cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new("_Tmp_M01_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    old_cam = scene.camera
    scene.camera = cam_obj

    shots = [
        ("v2_m01_pitch_overview.png",       Vector((-74.0, 56.0, 42.0)),  Vector((0.0, -6.0, 0.0)),   26.0),
        ("v2_m01_pitch_eyelevel.png",       Vector((0.0, -14.0, 1.62)),   Vector((0.0, -38.5, 1.2)),  26.0),
        ("v2_m01_pitch_closeup_seams.png",  Vector((-43.0, -24.5, 1.85)), Vector((-56.4, -37.9, 1.55)), 28.0),
        ("v2_m01_pitch_sw_topdown.png",     Vector((-53.5, -35.0, 26.0)), Vector((-55.5, -37.0, 0.0)), 32.0),
    ]

    try:
        for fname, loc, tgt, lens in shots:
            t0 = time.time()
            cam_data.lens = lens
            cam_obj.location = loc
            cam_obj.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
            out_path = os.path.join(RENDER_DIR, fname)
            scene.render.filepath = out_path
            bpy.ops.render.render(write_still=True)
            print(f"Rendered {fname} in {time.time() - t0:.1f}s")
    finally:
        scene.camera = old_cam
        scene.world = old_world
        bpy.data.objects.remove(cam_obj, do_unlink=True)
        bpy.data.cameras.remove(cam_data)
        bpy.data.objects.remove(sun_obj, do_unlink=True)
        bpy.data.lights.remove(sun_data)
        bpy.data.worlds.remove(world)


if __name__ == "__main__":
    verify_metrics()
    render_qa_shots()
