"""
Verify Step 2 (`01_Pitch` + `00_Site_Context` on v1-based `old_trafford_v2_upgrade.blend`):
1. Checks seam contact: `Pitch_Runoff` (`+-58.5 x +-40.0`) covers North/South stand toe (`+-39.83`) with ZERO gap.
2. Checks `Site_Away_Compound` (`X>=98.9`) & `Site_South_Railway_AwayCompound` (`Max Y <= -60.3`)
   clear `03_South_Stand` (`X[-65,+65]`) & `Munich_Memorial_Clock_Tower` (`X[88,97.55], Y[-45.08,-35.60]`).
3. Checks `0` bad scales, `0` `.00x` suffixes, tris count, required colliders & markers.
4. Renders 4 `1280x720` diagnostic views into `blender/renders/`:
   - `v2_step2_pitch_south_1910.png`
   - `v2_step2_sw_tunnel_seam.png`
   - `v2_step2_site_south_east_clear.png`
   - `v2_step2_overview.png`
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
        if obj.type != "MESH":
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


def setup_camera_and_render(scene, win, area, region, name, loc, target, lens, fp):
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
    with bpy.context.temp_override(window=win, area=area, region=region):
        bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)


def main():
    if os.path.normpath(bpy.data.filepath or "") != os.path.normpath(UPGRADE_V2):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    scene = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    c_pitch = bpy.data.collections["01_Pitch"]
    c_site = bpy.data.collections["00_Site_Context"]

    print("=== VERIFY STEP 2: 01_Pitch + 00_Site_Context (Nền v1) ===")
    for cname, col in (("01_Pitch", c_pitch), ("00_Site_Context", c_site)):
        tris = count_tris(col, deps)
        bad_scales = [o.name for o in col.objects if any(abs(s - 1.0) > 1e-3 or s <= 0 for s in o.scale)]
        dups = [o.name for o in col.objects if ".00" in o.name or (o.type == "MESH" and o.data and ".00" in o.data.name)]
        print(f"[{cname}] objs={len(col.objects)} tris={tris} bad_scales={bad_scales} dups={dups}")
        assert not bad_scales, f"Bad scales in {cname}: {bad_scales}"
        assert not dups, f"Duplicate .00x in {cname}: {dups}"

    # Verify seam coverage & zero collisions
    _, r_mn, r_mx = world_bbox([bpy.data.objects["Pitch_Runoff"]])
    _, n_mn, _ = world_bbox([bpy.data.objects["North_Terracing"]])
    _, s_mn, s_mx = world_bbox([bpy.data.objects["South_Terracing"]])
    gap_n = n_mn.y - r_mx.y
    gap_s = r_mn.y - s_mx.y
    print(f"- Pitch_Runoff Y=[{r_mn.y:.2f}, {r_mx.y:.2f}] vs North MinY={n_mn.y:.2f} (overlap/seal={gap_n:.2f}m) | South MaxY={s_mx.y:.2f} (overlap/seal={gap_s:.2f}m)")
    assert r_mx.y >= n_mn.y and r_mn.y <= s_mx.y, "Pitch_Runoff still leaves a gap with North/South stands!"

    _, led_n_mn, led_n_mx = world_bbox([bpy.data.objects["COL_LED_North"]])
    print(f"- COL_LED_North MinY={led_n_mn.y:.2f} MaxY={led_n_mx.y:.2f} (expected ~39.20..39.55, fixed from Y=0!)")
    assert led_n_mn.y > 38.0, "COL_LED_North still blocking midfield!"

    _, away_mn, away_mx = world_bbox([bpy.data.objects["Site_Away_Compound"]])
    _, rail_mn, rail_mx = world_bbox([bpy.data.objects["Site_South_Railway_AwayCompound"]])
    _, mun_mn, mun_mx = world_bbox([bpy.data.objects["Munich_Memorial_Clock_Tower"]])
    print(f"- Site_Away_Compound Min=({away_mn.x:.2f},{away_mn.y:.2f}) Max=({away_mx.x:.2f},{away_mx.y:.2f}) | Clock MaxX={mun_mx.x:.2f}")
    print(f"- Site_South_Railway MaxY={rail_mx.y:.2f} (clears Munich MinY={mun_mn.y:.2f})")
    assert away_mn.x > mun_mx.x + 1.0, "Site_Away_Compound overlaps Munich Clock Tower!"
    assert rail_mx.y < -60.0, "Railway still overlaps South Stand inner seats!"

    for req in (
        "Pitch_Turf", "Pitch_Markings", "Goal_West", "Goal_East", "Pitch_Runoff",
        "Perimeter_LED_Boards", "South_Dugouts", "Pitch_1910_Central_Tunnel",
        "SW_Corner_Tunnel", "SW_Tunnel_Sign_Text", "COL_Pitch_Ground", "COL_LED_North",
        "COL_LED_South", "COL_LED_East", "COL_LED_West", "COL_Dugout_West", "COL_Dugout_East",
        "COL_SW_Tunnel_Wall_L", "COL_SW_Tunnel_Wall_R", "SPAWN_pitch_center",
        "INT_sw_tunnel", "INT_1910_tunnel", "Site_Away_Compound", "SPAWN_away_compound",
    ):
        assert bpy.data.objects.get(req) is not None, f"Missing required object: {req}"

    for o_name in ("Pitch_Runoff", "Perimeter_LED_Boards", "Pitch_1910_Central_Tunnel", "South_Dugouts", "SW_Corner_Tunnel"):
        dim, mn, mx = world_bbox([bpy.data.objects[o_name]])
        print(f"  * {o_name}: ({dim.x:.2f}x{dim.y:.2f}x{dim.z:.2f}m) Min=({mn.x:.2f},{mn.y:.2f},{mn.z:.2f}) Max=({mx.x:.2f},{mx.y:.2f},{mx.z:.2f})")

    # Render 4 Step 2 QA images (hiding 07_*, 08_* props)
    saved_vis = {}
    for col in bpy.data.collections:
        if col.name.startswith("07_") or col.name.startswith("08_"):
            saved_vis[col.name] = (col.hide_render, col.hide_viewport)
            col.hide_render = True
            col.hide_viewport = True

    scene.render.engine = "BLENDER_EEVEE"
    if hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = 16
    os.makedirs(RENDER_DIR, exist_ok=True)
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    region = next((r for r in area.regions if r.type == "WINDOW"), area.regions[0])

    shots = [
        ("cam_s2_south", (0.0, -18.0, 2.0), (0.0, -40.0, 1.8), 26.0, "v2_step2_pitch_south_1910.png"),
        ("cam_s2_sw", (-42.0, -23.0, 3.0), (-58.0, -39.0, 1.5), 28.0, "v2_step2_sw_tunnel_seam.png"),
        ("cam_s2_site", (120.0, -82.0, 22.0), (92.0, -48.0, 2.0), 26.0, "v2_step2_site_south_east_clear.png"),
        ("cam_s2_over", (140.0, -140.0, 88.0), (0.0, 0.0, 8.0), 26.0, "v2_step2_overview.png"),
    ]
    for cname, loc, tgt, lens, fname in shots:
        setup_camera_and_render(scene, win, area, region, cname, loc, tgt, lens, os.path.join(RENDER_DIR, fname))
        print(f"Rendered {fname}")

    for cname, (hr, hv) in saved_vis.items():
        c = bpy.data.collections.get(cname)
        if c:
            c.hide_render = hr
            c.hide_viewport = hv


if __name__ == "__main__":
    main()
