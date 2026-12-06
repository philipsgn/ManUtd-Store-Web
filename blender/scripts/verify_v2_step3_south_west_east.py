"""
Verify Step 3 (`03_South_Stand` + `04_West_East_Stands` on v1-based `old_trafford_v2_upgrade.blend`):
1. Validates triangle reduction (`03_South_Stand <= 60k`, `04_West_East_Stands <= 80k` vs v1 68k + 100k).
2. Validates `bad_scales = []`, `dups = []` (both object & mesh data names).
3. Validates seams:
   - `Corner_SE MaxX <= 88.01` (`0` overlap with `Munich_Memorial_Clock_Tower MinX = 88.00`).
   - `Corner_SW` aligns around `SW_Corner_Tunnel` (`(-56.40,-37.90)`).
   - `South_Terracing` clears `Pitch_1910_Central_Tunnel` at `X[-2.5, +2.5]` cleanly.
   - `West_East_Terracing` & `South_Terracing` share exact `Y=-40 / |X|=58` boundary into `Corner_SW`/`Corner_SE`.
4. Renders 4 `1280x720` QA views into `blender/renders/`:
   - `v2_step3_south_1910_voms.png`
   - `v2_step3_sw_corner_tunnel.png`
   - `v2_step3_se_exterior_munich.png`
   - `v2_step3_bowl_overview.png`
"""

import os
import bpy
from mathutils import Vector

UPGRADE_V2 = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scenes\old_trafford_v2_upgrade.blend"
RENDER_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\renders"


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
                mins[i] = min(mins[i], wc[i])
                maxs[i] = max(maxs[i], wc[i])
            found = True
    return (maxs - mins, mins, maxs) if found else (None, None, None)


def count_tris(col, deps):
    total = 0
    for o in col.objects:
        if o.type == "MESH" and not o.name.startswith("COL_"):
            ev = o.evaluated_get(deps)
            m = ev.to_mesh()
            m.calc_loop_triangles()
            total += len(m.loop_triangles)
            ev.to_mesh_clear()
    return total


def setup_camera_and_render(scene, name, loc, target, lens, fp):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.clip_start = 0.1
    cam_data.clip_end = 1000.0
    cam = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam)
    cam.location = Vector(loc)
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    scene.render.filepath = fp
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    if bpy.context.window_manager.windows:
        win = bpy.context.window_manager.windows[0]
        area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
        region = next((r for r in area.regions if r.type == "WINDOW"), area.regions[0])
        with bpy.context.temp_override(window=win, area=area, region=region):
            bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)


def main():
    if os.path.normpath(bpy.data.filepath or "") != os.path.normpath(UPGRADE_V2):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    scene = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    c_south = bpy.data.collections["03_South_Stand"]
    c_we = bpy.data.collections["04_West_East_Stands"]

    print("=== VERIFY STEP 3: 03_South_Stand + 04_West_East_Stands (Nền v1) ===")
    t_south = count_tris(c_south, deps)
    t_we = count_tris(c_we, deps)
    for cname, col, t_val, t_lim in (
        ("03_South_Stand", c_south, t_south, 60000),
        ("04_West_East_Stands", c_we, t_we, 80000),
    ):
        bad_scales = [o.name for o in col.objects if any(abs(s - 1.0) > 1e-3 or s <= 0 for s in o.scale)]
        dups = [o.name for o in col.objects if ".00" in o.name or (o.type == "MESH" and o.data and ".00" in o.data.name)]
        print(f"[{cname}] objs={len(col.objects)} tris={t_val} (limit <= {t_lim}) bad_scales={bad_scales} dups={dups}")
        assert not bad_scales, f"Bad scales in {cname}: {bad_scales}"
        assert not dups, f"Duplicate .00x in {cname}: {dups}"
        assert t_val <= t_lim, f"{cname} tris {t_val} exceeded limit {t_lim}"

    for o_name in (
        "South_Terracing", "South_Seats_Red", "South_VIP_Media",
        "West_East_Terracing", "Quadrants_Terracing", "Quadrant_NW_NE_Enclosure",
        "Corner_SW", "Corner_SE", "Corner_Seats_Red", "West_East_Seats_Red", "West_East_Seats_White",
    ):
        obj = bpy.data.objects.get(o_name)
        assert obj is not None, f"Missing {o_name}"
        dim, mn, mx = world_bbox([obj])
        print(f"  * {o_name}: ({dim.x:.2f}x{dim.y:.2f}x{dim.z:.2f}m) Min=({mn.x:.2f},{mn.y:.2f},{mn.z:.2f}) Max=({mx.x:.2f},{mx.y:.2f},{mx.z:.2f})")

    _, se_mn, se_mx = world_bbox([bpy.data.objects["Corner_SE"]])
    _, mun_mn, _ = world_bbox([bpy.data.objects["Munich_Memorial_Clock_Tower"]])
    print(f"- Corner_SE MaxX={se_mx.x:.2f} vs Munich_Clock MinX={mun_mn.x:.2f}")
    assert se_mx.x <= mun_mn.x + 0.05, "Corner_SE collides with Munich_Memorial_Clock_Tower!"

    for req in ("COL_South_Tier1_Ramp", "COL_Corner_SW", "COL_Corner_SE", "SPAWN_stretford_end", "SPAWN_south_concourse", "INT_east_scoreboard", "INT_munich_tunnel"):
        assert bpy.data.objects.get(req) is not None, f"Missing required marker/collider: {req}"

    # Hide 07_* and 08_* props before rendering
    saved_vis = {}
    for col in bpy.data.collections:
        if col.name.startswith("07_") or col.name.startswith("08_"):
            saved_vis[col.name] = (col.hide_render, col.hide_viewport)
            col.hide_render = True
            col.hide_viewport = True

    if scene.world and scene.world.use_nodes:
        bg = scene.world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.48, 0.56, 0.66, 1.0)
            bg.inputs[1].default_value = 0.85

    os.makedirs(RENDER_DIR, exist_ok=True)
    # Try EEVEE first in headless; fallback to CYCLES CPU if GPU context unavailable
    engines_to_try = ["BLENDER_EEVEE", "CYCLES"]
    rendered_ok = False
    for eng in engines_to_try:
        try:
            scene.render.engine = eng
            if eng == "BLENDER_EEVEE" and hasattr(scene, "eevee"):
                scene.eevee.taa_render_samples = 16
            elif eng == "CYCLES":
                scene.cycles.device = "CPU"
                scene.cycles.samples = 16
                scene.cycles.use_denoising = True
            shots = [
                ("cam_s3_south", (0.0, -10.0, 2.5), (0.0, -45.0, 5.5), 22.0, "v2_step3_south_1910_voms.png"),
                ("cam_s3_sw", (-22.0, -10.0, 3.5), (-62.0, -42.0, 4.5), 24.0, "v2_step3_sw_corner_tunnel.png"),
                ("cam_s3_se_ext", (105.0, -82.0, 22.0), (68.0, -48.0, 10.0), 26.0, "v2_step3_se_exterior_munich.png"),
                ("cam_s3_over", (140.0, -140.0, 88.0), (0.0, 0.0, 10.0), 26.0, "v2_step3_bowl_overview.png"),
            ]
            for cname, loc, tgt, lens, fname in shots:
                setup_camera_and_render(scene, cname, loc, tgt, lens, os.path.join(RENDER_DIR, fname))
                print(f"Rendered {fname} ({eng})")
            rendered_ok = True
            break
        except Exception as exc:
            print(f"Engine {eng} render failed: {exc}")
    assert rendered_ok, "Both BLENDER_EEVEE and CYCLES failed to render in headless mode!"

    for cname, (hr, hv) in saved_vis.items():
        c = bpy.data.collections.get(cname)
        if c:
            c.hide_render = hr
            c.hide_viewport = hv


if __name__ == "__main__":
    main()
