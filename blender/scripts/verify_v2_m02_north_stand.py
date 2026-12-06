"""
Verification & 4-Angle QA Render Script for Clean Rebuild v2 — Module M02 (02_North_Stand + NW/NE Corners)
Checks:
- Collection 02_North_Stand bounds & individual component spans vs SPEC (max dev <= 2.0%)
- Renderable triangles <= 35,000, Scale == (1,1,1), zero .00x duplicates
- Required markers: COL_North_Stand_Shell, SPAWN_north_concourse, INT_statue_ferguson
- Renders 4 QA PNGs (with BOTH 01_Pitch & 02_North_Stand visible to verify 0.000m seam alignment!):
  1. v2_m02_north_from_pitch.png (eye-level view from pitch center looking North)
  2. v2_m02_north_aerial_seam.png (elevated oblique showing NW/NE quadrants + M01<->M02 seam)
  3. v2_m02_north_exterior_facade.png (North Plaza looking South at SIR ALEX FERGUSON STAND & statue)
  4. v2_m02_north_vomitory_cutout.png (close-up of hollow Tier-1 Vomitory & yellow walking aisles)
"""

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
    c02 = bpy.data.collections.get("02_North_Stand")
    assert c02 is not None, "Missing collection 02_North_Stand"

    checks = [
        ("North_Bowl_Tiers (117x43.7x35.35m)", [bpy.data.objects["North_Bowl_Tiers"]], (117.00, 43.70, 35.35)),
        ("North_Corner_NW (X/Y/Z)", [bpy.data.objects["North_Corner_NW"]], (44.05, 44.05, 35.35)),
        ("North_Corner_NE (X/Y/Z)", [bpy.data.objects["North_Corner_NE"]], (44.05, 44.05, 35.35)),
        ("North_Exterior_Facade (117x4.4x35.35m)", [bpy.data.objects["North_Exterior_Facade"]], (117.00, 4.40, 35.35)),
    ]

    print("=== BANG DO BOUNDING BOX M02 (02_North_Stand v2) ===")
    max_dev = 0.0
    for label, objs, spec in checks:
        dim, min_v, max_v = world_bbox(objs)
        parts = []
        for axis, val, s in zip(('X', 'Y', 'Z'), (dim.x, dim.y, dim.z), spec):
            if s is not None:
                dev = abs(val - s) / s * 100.0
                max_dev = max(max_dev, dev)
                parts.append(f"{axis}: {val:.2f}m/{s:.2f}m ({dev:.2f}%)")
        print(f"- {label}: " + " | ".join(parts) + f" | Min=({min_v.x:.2f},{min_v.y:.2f},{min_v.z:.2f}) Max=({max_v.x:.2f},{max_v.y:.2f},{max_v.z:.2f})")

    col_dim, col_min, col_max = world_bbox(list(c02.objects))
    tris = count_tris(c02)
    bad_scales = [o.name for o in c02.objects if any(abs(s - 1.0) > 1e-4 for s in o.scale)]
    dup_names = [o.name for o in c02.objects if ".00" in o.name]
    req_markers = ["COL_North_Stand_Shell", "SPAWN_north_concourse", "INT_statue_ferguson"]
    missing = [m for m in req_markers if bpy.data.objects.get(m) is None]

    print(f"- 02_North_Stand Total Bounds: ({col_min.x:.2f},{col_min.y:.2f},{col_min.z:.2f}) -> ({col_max.x:.2f},{col_max.y:.2f},{col_max.z:.2f}) | Dim: {col_dim.x:.2f}x{col_dim.y:.2f}x{col_dim.z:.2f}m")
    print(f"- Renderable Triangles: {tris} (v2 M02 limit <= 35,000)")
    print(f"- Max Spec Deviation: {max_dev:.2f}% (limit <= 2.0%)")
    print(f"- Bad Scales: {bad_scales} | Duplicate .00x: {dup_names} | Missing Markers: {missing}")

    assert max_dev <= 2.0, f"Spec deviation {max_dev:.2f}% > 2.0%!"
    assert tris <= 35000, f"Tris {tris} > 35,000!"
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

    world = bpy.data.worlds.new("_Tmp_M02_World")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.55, 0.64, 0.76, 1.0)
        bg.inputs[1].default_value = 0.85
    old_world = scene.world
    scene.world = world

    sun_data = bpy.data.lights.new("_Tmp_M02_Sun", type='SUN')
    sun_data.energy = 2.8
    sun_data.angle = 0.20
    sun_obj = bpy.data.objects.new("_Tmp_M02_Sun", sun_data)
    sun_obj.rotation_euler = (0.72, 0.25, -0.68)
    scene.collection.objects.link(sun_obj)

    fill_data = bpy.data.lights.new("_Tmp_M02_NorthFill", type='SUN')
    fill_data.energy = 1.4
    fill_data.angle = 0.35
    fill_obj = bpy.data.objects.new("_Tmp_M02_NorthFill", fill_data)
    fill_obj.rotation_euler = (-0.75, 0.20, 2.85)
    scene.collection.objects.link(fill_obj)

    cam_data = bpy.data.cameras.new("_Tmp_M02_Cam")
    cam_data.clip_start = 0.2
    cam_data.clip_end = 800.0
    cam_obj = bpy.data.objects.new("_Tmp_M02_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    old_cam = scene.camera
    scene.camera = cam_obj

    shots = [
        ("v2_m02_north_from_pitch.png",      Vector((0.0, -28.0, 1.62)),    Vector((0.0, 62.0, 16.0)),  20.0),
        ("v2_m02_north_aerial_seam.png",     Vector((-115.0, -52.0, 62.0)), Vector((0.0, 48.0, 12.0)),  24.0),
        ("v2_m02_north_exterior_facade.png", Vector((18.0, 132.0, 5.5)),    Vector((0.0, 84.0, 14.5)),  24.0),
        ("v2_m02_north_vomitory_cutout.png", Vector((-15.0, 24.0, 3.8)),    Vector((-15.0, 51.0, 5.0)), 28.0),
    ]

    try:
        win = bpy.context.window_manager.windows[0]
        area = next((a for a in win.screen.areas if a.type == 'VIEW_3D'), win.screen.areas[0])
        region = next((r for r in area.regions if r.type == 'WINDOW'), area.regions[0])
        for fname, loc, tgt, lens in shots:
            t0 = time.time()
            cam_data.lens = lens
            cam_obj.location = loc
            cam_obj.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
            scene.render.filepath = os.path.join(RENDER_DIR, fname)
            with bpy.context.temp_override(window=win, area=area, region=region, scene=scene):
                bpy.ops.render.render(write_still=True)
            print(f"Rendered {fname} in {time.time() - t0:.1f}s")
    finally:
        scene.camera = old_cam
        scene.world = old_world
        bpy.data.objects.remove(cam_obj, do_unlink=True)
        bpy.data.cameras.remove(cam_data)
        bpy.data.objects.remove(sun_obj, do_unlink=True)
        bpy.data.lights.remove(sun_data)
        bpy.data.objects.remove(fill_obj, do_unlink=True)
        bpy.data.lights.remove(fill_data)
        bpy.data.worlds.remove(world)


if __name__ == "__main__":
    verify_metrics()
    render_qa_shots()
