"""
Verification & 4-Angle QA Render Script for Clean Rebuild v2 — Module M03 (03_South_Stand & 04_West_East_Stands)
Checks:
- Collection bounds vs SPEC (max dev <= 2.0%), tris (03_South <= 20k, 04_West_East <= 25k)
- Scale == (1,1,1), zero .00x duplicates, required SPAWN/INT/COL markers
- Renders 4 QA PNGs with ALL 4 modules (01_Pitch + 02_North_Stand + 03_South_Stand + 04_West_East_Stands) visible:
  1. v2_m03_bowl_overview.png
  2. v2_m03_stretford_from_pitch.png
  3. v2_m03_south_from_pitch.png
  4. v2_m03_east_south_railway.png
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
    c_s = bpy.data.collections.get("03_South_Stand")
    c_we = bpy.data.collections.get("04_West_East_Stands")
    assert c_s is not None and c_we is not None, "Missing 03_South_Stand or 04_West_East_Stands"

    checks = [
        ("West_Stand_Stretford (36.5x80x25.35m)", [bpy.data.objects["West_Stand_Stretford"]], (36.50, 80.00, 25.35)),
        ("East_Stand_Bowl (36.5x80x25.35m)",     [bpy.data.objects["East_Stand_Bowl"]],     (36.50, 80.00, 25.35)),
        ("Corner_SW (25x22x11.96m)",             [bpy.data.objects["Corner_SW"]],           (25.00, 22.00, 11.96)),
        ("Corner_SE (25x22x11.96m)",             [bpy.data.objects["Corner_SE"]],           (25.00, 22.00, 11.96)),
        ("South_Stand_Bowl (117x22.2x17.85m)",   [bpy.data.objects["South_Stand_Bowl"]],    (117.00, 22.20, 17.85)),
        ("South_Exterior_And_Railway (124x6.6x17.85m)", [bpy.data.objects["South_Exterior_And_Railway"]], (124.00, 6.60, 17.85)),
    ]

    print("=== BANG DO BOUNDING BOX M03 (03_South_Stand + 04_West_East_Stands v2) ===")
    max_dev = 0.0
    for label, objs, spec in checks:
        dim, min_v, max_v = world_bbox(objs)
        parts = []
        for axis, val, s in zip(('X', 'Y', 'Z'), (dim.x, dim.y, dim.z), spec):
            dev = abs(val - s) / s * 100.0
            max_dev = max(max_dev, dev)
            parts.append(f"{axis}:{val:.2f}/{s:.2f}({dev:.2f}%)")
        print(f"- {label}: " + " | ".join(parts) + f" | Min=({min_v.x:.2f},{min_v.y:.2f},{min_v.z:.2f}) Max=({max_v.x:.2f},{max_v.y:.2f},{max_v.z:.2f})")

    tris_s = count_tris(c_s)
    tris_we = count_tris(c_we)
    all_objs = list(c_s.objects) + list(c_we.objects)
    bad_scales = [o.name for o in all_objs if any(abs(s - 1.0) > 1e-4 for s in o.scale)]
    dup_names = [o.name for o in all_objs if ".00" in o.name]
    req_markers = [
        "COL_West_East_Shell", "SPAWN_stretford_end", "INT_east_scoreboard",
        "COL_South_Stand_Shell", "SPAWN_south_concourse", "INT_munich_tunnel",
    ]
    missing = [m for m in req_markers if bpy.data.objects.get(m) is None]

    print(f"- 03_South_Stand tris: {tris_s} (limit <= 20,000) | 04_West_East_Stands tris: {tris_we} (limit <= 25,000)")
    print(f"- Max Spec Deviation: {max_dev:.2f}% (limit <= 2.0%)")
    print(f"- Bad Scales: {bad_scales} | Duplicate .00x: {dup_names} | Missing Markers: {missing}")

    assert max_dev <= 2.0, f"Spec deviation {max_dev:.2f}% > 2.0%!"
    assert tris_s <= 20000, f"03_South_Stand tris {tris_s} > 20,000!"
    assert tris_we <= 25000, f"04_West_East_Stands tris {tris_we} > 25,000!"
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

    world = bpy.data.worlds.new("_Tmp_M03_World")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.55, 0.64, 0.76, 1.0)
        bg.inputs[1].default_value = 0.85
    old_world = scene.world
    scene.world = world

    sun_data = bpy.data.lights.new("_Tmp_M03_Sun", type='SUN')
    sun_data.energy = 2.6
    sun_data.angle = 0.22
    sun_obj = bpy.data.objects.new("_Tmp_M03_Sun", sun_data)
    sun_obj.rotation_euler = (0.70, 0.22, -0.65)
    scene.collection.objects.link(sun_obj)

    fill_data = bpy.data.lights.new("_Tmp_M03_Fill", type='SUN')
    fill_data.energy = 1.5
    fill_data.angle = 0.35
    fill_obj = bpy.data.objects.new("_Tmp_M03_Fill", fill_data)
    fill_obj.rotation_euler = (-0.75, -0.25, 2.50)
    scene.collection.objects.link(fill_obj)

    cam_data = bpy.data.cameras.new("_Tmp_M03_Cam")
    cam_data.clip_start = 0.2
    cam_data.clip_end = 900.0
    cam_obj = bpy.data.objects.new("_Tmp_M03_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    old_cam = scene.camera
    scene.camera = cam_obj

    shots = [
        ("v2_m03_bowl_overview.png",        Vector((145.0, -130.0, 95.0)), Vector((0.0, 5.0, 8.0)),    24.0),
        ("v2_m03_stretford_from_pitch.png", Vector((28.0, 0.0, 2.0)),      Vector((-78.0, 0.0, 12.0)), 20.0),
        ("v2_m03_south_from_pitch.png",     Vector((0.0, 16.0, 1.8)),      Vector((0.0, -48.0, 7.5)),  20.0),
        ("v2_m03_east_south_railway.png",   Vector((118.0, -108.0, 24.0)), Vector((28.0, -52.0, 6.0)), 24.0),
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
