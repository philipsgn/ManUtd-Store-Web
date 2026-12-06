"""
Audit Seam & Geometry — Old Trafford v1 Baseline (`old_trafford_v2_upgrade.blend`)
Inspects collections `00_Site_Context` .. `06_Exterior_Plaza` combined together:
1. Prints per-collection & per-mesh World Bounding Boxes (Min -> Max), tris, `.00x` suffixes, and bad scales.
2. Checks `07_*` / `08_*` origins (whether placed at world origin `(0,0,0)` or stadium world coords) and hides them during bowl audit renders.
3. Renders 4 `1280x720` diagnostic shots into `blender/renders/`:
   - `v1_audit_overview.png`
   - `v1_audit_pitch_seams.png`
   - `v1_audit_south_sw_seams.png`
   - `v1_audit_exterior_east_south.png`
"""

import math
import os
import bpy
from mathutils import Vector

UPGRADE_V2 = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scenes\old_trafford_v2_upgrade.blend"
RENDER_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\renders"

BOWL_COLS = (
    "00_Site_Context",
    "01_Pitch",
    "02_North_Stand",
    "03_South_Stand",
    "04_West_East_Stands",
    "05_Roof_Trusses",
    "06_Exterior_Plaza",
)


def world_bbox(objs):
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    found = False
    for obj in objs:
        if obj.type != "MESH" or obj.name.startswith("COL_"):
            continue
        mw = obj.matrix_world
        for corner in obj.bound_box:
            wc = mw @ Vector(corner)
            for i in range(3):
                if wc[i] < mins[i]:
                    mins[i] = wc[i]
                if wc[i] > maxs[i]:
                    maxs[i] = wc[i]
            found = True
    if not found:
        return None, None, None
    return maxs - mins, mins, maxs


def count_collection_tris(col, deps):
    total = 0
    for o in col.objects:
        if o.type == "MESH" and not o.name.startswith("COL_"):
            ev = o.evaluated_get(deps)
            m = ev.to_mesh()
            m.calc_loop_triangles()
            total += len(m.loop_triangles)
            ev.to_mesh_clear()
    return total


def setup_camera_and_render(scene, win, area, region, name, loc, target, lens, filepath):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.clip_start = 0.1
    cam_data.clip_end = 1000.0
    cam = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam)
    cam.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.filepath = filepath
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    with bpy.context.temp_override(window=win, area=area, region=region):
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)


def main():
    if os.path.normpath(bpy.data.filepath or "") != os.path.normpath(UPGRADE_V2):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    scene = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()

    print("=== V1 BASELINE SEAM & BBOX AUDIT (00..06) ===")
    total_tris = 0
    dups = []
    bad_scales = []

    for cname in BOWL_COLS:
        col = bpy.data.collections.get(cname)
        if not col:
            print(f"[MISSING COLLECTION] {cname}")
            continue
        tris = count_collection_tris(col, deps)
        total_tris += tris
        dim, mn, mx = world_bbox(col.objects)
        if dim:
            print(
                f"\n[{cname}] objs={len(col.objects)} | tris={tris} | "
                f"Size=({dim.x:.2f}x{dim.y:.2f}x{dim.z:.2f}m) | "
                f"Min=({mn.x:.2f},{mn.y:.2f},{mn.z:.2f}) Max=({mx.x:.2f},{mx.y:.2f},{mx.z:.2f})"
            )
        for o in col.objects:
            if ".00" in o.name:
                dups.append(o.name)
            if any(abs(s - 1.0) > 1e-3 or s <= 0 for s in o.scale):
                bad_scales.append((o.name, tuple(round(s, 3) for s in o.scale)))
            if o.type == "MESH" and not o.name.startswith("COL_"):
                od, omn, omx = world_bbox([o])
                if od:
                    print(
                        f"  * {o.name}: ({od.x:.2f}x{od.y:.2f}x{od.z:.2f}m) "
                        f"Min=({omn.x:.2f},{omn.y:.2f},{omn.z:.2f}) Max=({omx.x:.2f},{omx.y:.2f},{omx.z:.2f})"
                    )

    print(f"\nTotal 00..06 tris: {total_tris}")
    print(f".00x suffixes ({len(dups)}): {dups}")
    print(f"Bad scales ({len(bad_scales)}): {bad_scales}")

    # Hide 07_* and 08_* during bowl renders so origin-centered props don't cover the pitch
    saved_vis = {}
    for col in bpy.data.collections:
        if col.name.startswith("07_") or col.name.startswith("08_"):
            saved_vis[col.name] = (col.hide_render, col.hide_viewport)
            col.hide_render = True
            col.hide_viewport = True

    scene.render.engine = "BLENDER_EEVEE"
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 16
    if scene.world and scene.world.use_nodes:
        bg = scene.world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.48, 0.56, 0.66, 1.0)
            bg.inputs[1].default_value = 0.85

    os.makedirs(RENDER_DIR, exist_ok=True)
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    region = next((r for r in area.regions if r.type == "WINDOW"), area.regions[0])

    shots = [
        ("v1_audit_overview", (145.0, -145.0, 92.0), (0.0, 0.0, 10.0), 26.0, "v1_audit_overview.png"),
        ("v1_audit_pitch_seams", (0.0, -28.0, 2.2), (0.0, 58.0, 14.0), 22.0, "v1_audit_pitch_seams.png"),
        ("v1_audit_south_sw_seams", (-18.0, 18.0, 4.5), (-18.0, -52.0, 8.0), 22.0, "v1_audit_south_sw_seams.png"),
        ("v1_audit_exterior_east_south", (125.0, -95.0, 28.0), (20.0, -10.0, 12.0), 26.0, "v1_audit_exterior_east_south.png"),
    ]
    for cname, loc, tgt, lens, fname in shots:
        fp = os.path.join(RENDER_DIR, fname)
        setup_camera_and_render(scene, win, area, region, cname, loc, tgt, lens, fp)
        print(f"Rendered {fname}")

    # Restore collection visibility without touching saved geometry
    for cname, (hr, hv) in saved_vis.items():
        col = bpy.data.collections.get(cname)
        if col:
            col.hide_render = hr
            col.hide_viewport = hv


if __name__ == "__main__":
    main()
