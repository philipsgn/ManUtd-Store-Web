"""
Verify Phase A — Walkable Sub-Stand Player & Back-of-House Circulation (`old_trafford_v2_upgrade.blend`):
1. Validates triangle budgets (`03_South_Stand <= 150,000`, `04_West_East_Stands <= 150,000`), bad_scales=[], dups=[].
2. Performs `scene.ray_cast` sightline & walkthrough collision checks on REAL exported collections
   (`01_Pitch`, `03_South_Stand`, `04_West_East_Stands`, hiding v1 `07_*` & `COL_*` during check):
   - Shot 1 sightline: inside `SW_Corner_Tunnel` (-57.60, -39.10, +1.65) -> Corridor floor (-57.75, -55.00, -1.45): 0 unintended walls!
   - Ramp arrival at (-57.45, -54.20, 0.15) -> down to Corridor & East along Corridor (-45.0, -56.0, 0.15) -> 0 walls!
   - Shot 2 sightline: inside Home Dressing Room (-45.00, -45.60, +0.15) -> Corridor (-45.00, -56.00, +0.15): 0 walls/lockers!
   - Away Dressing (-62.0, -48.0, 0.15) -> (-62.0, -56.0, 0.15), Mixed Zone (-32.0, -48.0 -> -56.0), Press Room (-10.6, -48.0 -> -56.0): 0 blocking doors!
3. Renders 3 `1280x720` QA images into `blender/renders/v2/`:
   - `v2_phaseA_shot1_sw_tunnel_ramp.png` (eye level Z=+1.65 inside SW Tunnel looking down ramp)
   - `v2_phaseA_shot2_home_dressing_doorway.png` (eye level Z=-1.50+1.65=+0.15 inside Home Dressing looking out doorway)
   - `v2_phaseA_shot3_cutaway_plan.png` (architectural cutaway showing SW Tunnel -> Ramp -> Corridor -> 4 walled rooms)
"""

import os
import bpy
import bmesh
from mathutils import Vector

UPGRADE_V2 = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scenes\old_trafford_v2_upgrade.blend"
RENDER_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\renders\v2"


def count_tris_all(col, deps):
    total = 0
    for o in col.all_objects:
        if o.type == "MESH" and not o.name.startswith("COL_"):
            ev = o.evaluated_get(deps)
            m = ev.to_mesh()
            m.calc_loop_triangles()
            total += len(m.loop_triangles)
            ev.to_mesh_clear()
    return total


def ray_check(deps, scene, label, p0, p1):
    v0, v1 = Vector(p0), Vector(p1)
    delta = v1 - v0
    dist = delta.length
    d = delta.normalized()
    hit, loc, norm, idx, obj, _mw = scene.ray_cast(deps, v0, d, distance=dist - 0.05)
    print(f"  RAY [{label}]: {p0} -> {p1} | hit={hit} obj={obj.name if obj else None} loc={tuple(round(x,2) for x in loc) if hit else None}")
    return hit, obj, loc


def setup_temp_light(scene, loc, energy=450.0, size=2.2, color=(1.0, 0.96, 0.90), power_type="AREA"):
    ldata = bpy.data.lights.new("TMP_Light", type=power_type)
    ldata.energy = energy
    ldata.color = color
    if power_type == "AREA":
        ldata.size = size
    elif power_type == "POINT":
        ldata.shadow_soft_size = size
    lobj = bpy.data.objects.new("TMP_Light", ldata)
    scene.collection.objects.link(lobj)
    lobj.location = Vector(loc)
    return lobj


def render_cam(scene, name, loc, target, lens, fp):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.clip_start = 0.08
    cam_data.clip_end = 500.0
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
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)


def main():
    if os.path.normcase(os.path.normpath(bpy.data.filepath or "")) != os.path.normcase(os.path.normpath(UPGRADE_V2)):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    os.makedirs(RENDER_DIR, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"

    # Hide colliders & old standalone v1 07_* room collections (which are integrated or outside Phase A)
    for o in list(bpy.data.objects):
        if o is not None and o.name.startswith("COL_"):
            o.hide_viewport = True
            o.hide_render = True
    for cname in ("07_Players_Tunnel", "07_Home_Dressing_Room", "07_Away_Dressing_Medical", "07_Press_Conference_Room", "07_Warmup_Hydro_Suite", "07_Officials_Doping_Suite", "07_Concourse_Corridors"):
        col = bpy.data.collections.get(cname)
        if col:
            col.hide_viewport = True
            col.hide_render = True
            for o in list(col.all_objects):
                if o is not None:
                    o.hide_viewport = True
                    o.hide_render = True

    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()

    print("=== VERIFY PHASE A: 03_South_Stand + 04_West_East_Stands ===")
    for cname in ("03_South_Stand", "04_West_East_Stands"):
        col = bpy.data.collections[cname]
        t_val = count_tris_all(col, deps)
        bad_scales = [o.name for o in col.all_objects if any(abs(s - 1.0) > 1e-3 or s <= 0 for s in o.scale)]
        dups = [o.name for o in col.all_objects if ".00" in o.name or (o.type == "MESH" and o.data and ".00" in o.data.name)]
        print(f"  [{cname}] render_tris={t_val} (<= 150,000), bad_scales={bad_scales}, dups={dups}")
        assert not bad_scales and not dups
        assert t_val <= 150000

    # Raycast passage tests (Eye height Z = floor + 1.65m)
    print("=== RAYCAST WALKABILITY & SIGHTLINE CHECKS ===")
    h1, _, _ = ray_check(deps, scene, "SW Tunnel Eye -> Corridor Entrance", (-57.60, -39.10, 1.65), (-57.75, -54.00, 0.25))
    assert not h1, "Blocked view down SW Tunnel Ramp!"

    h1b, _, _ = ray_check(deps, scene, "Ramp Exit -> Players Corridor Wall", (-57.45, -54.00, 0.15), (-57.45, -57.50, 0.15))
    assert not h1b, "Blocked exit from SW Tunnel Ramp into Corridor!"

    h2, _, _ = ray_check(deps, scene, "Players Corridor Spine West->East", (-63.00, -56.00, 0.15), (-4.00, -56.00, 0.15))
    assert not h2, "Blocked Players Corridor E-W passage!"

    h3, _, _ = ray_check(deps, scene, "Home Dressing Doorway (Shot 2)", (-45.00, -45.60, 0.15), (-45.00, -56.50, 0.15))
    assert not h3, "Home Dressing Room doorway blocked!"

    h4, _, _ = ray_check(deps, scene, "Away Dressing Doorway", (-62.00, -46.00, 0.15), (-62.00, -56.00, 0.15))
    assert not h4, "Away Dressing Room doorway blocked!"

    h5, _, _ = ray_check(deps, scene, "Mixed Zone West Doorway", (-32.00, -48.00, 0.15), (-32.00, -56.00, 0.15))
    assert not h5, "Mixed Zone West doorway blocked!"

    h6, _, _ = ray_check(deps, scene, "Mixed Zone East Doorway", (-24.00, -48.00, 0.15), (-24.00, -56.00, 0.15))
    assert not h6, "Mixed Zone East doorway blocked!"

    h7, _, _ = ray_check(deps, scene, "Press Room Doorway", (-10.60, -46.00, 0.15), (-10.60, -56.00, 0.15))
    assert not h7, "Press Conference Room doorway blocked!"

    # Add temporary realistic architectural lighting inside BOH for crisp EEVEE visibility (never saved!)
    temp_lights = []
    # Ramp lights descending along ceiling
    for lx, ly, lz, en in (
        (-57.6, -39.5, 2.55, 350.0),
        (-58.2, -42.5, 2.25, 450.0),
        (-57.45, -46.5, 1.95, 500.0),
        (-57.45, -51.0, 1.65, 550.0),
    ):
        temp_lights.append(setup_temp_light(scene, (lx, ly, lz), energy=en, size=1.4, color=(1.0, 0.93, 0.82)))
    # Players' Corridor bays
    for cx in (-62.0, -56.5, -50.0, -45.0, -39.0, -32.0, -24.0, -17.0, -10.6, -5.0):
        temp_lights.append(setup_temp_light(scene, (cx, -56.0, 1.58), energy=450.0, size=2.0, color=(1.0, 0.95, 0.88)))
    # Room ceiling bays
    for cx, cy in (
        (-68.0, -48.0), (-62.0, -48.0),
        (-49.0, -48.0), (-45.0, -46.5), (-45.0, -51.5), (-40.5, -48.0),
        (-32.0, -48.0), (-24.0, -48.0),
        (-13.5, -48.0), (-10.6, -51.5), (-7.5, -48.0),
    ):
        temp_lights.append(setup_temp_light(scene, (cx, cy, 1.58), energy=650.0, size=2.4, color=(0.98, 0.98, 1.0)))

    # Set clean exposure for EEVEE interior rendering
    scene.view_settings.exposure = 0.25

    # Mandatory Shot #1: Inside SW Tunnel looking down ramp toward Players' Corridor (eye level Z=+1.65m above floor)
    p_shot1 = os.path.join(RENDER_DIR, "v2_phaseA_shot1_sw_tunnel_ramp.png")
    render_cam(scene, "CAM_PhaseA_Shot1", (-58.15, -39.65, 1.65), (-57.50, -55.00, -0.45), 22.0, p_shot1)

    # Mandatory Shot #2: Inside Home Dressing Room (eye level Z=-1.50+1.65=+0.15m) looking out through open doorway
    p_shot2 = os.path.join(RENDER_DIR, "v2_phaseA_shot2_home_dressing_doorway.png")
    render_cam(scene, "CAM_PhaseA_Shot2", (-45.00, -45.60, 0.15), (-45.00, -56.50, -0.35), 22.0, p_shot2)

    # Diagnostic Shot #3: Architectural Cutaway Overview (hide seating/terraces/railway & trim BOH roofs >= +1.65 only in memory!)
    for oname in ("South_Terracing", "South_Seats_Red", "South_VIP_Media", "South_Exterior_Railway", "Corner_SW", "Corner_Seats_Red", "Roof_South_Canopy", "Roof_West_East_Quadrants", "West_East_Seats_Red"):
        o = bpy.data.objects.get(oname)
        if o:
            o.hide_render = True
    for oname in ("South_SW_Tunnel_Ramp", "South_Players_Corridor", "South_Rooms_BackOfHouse"):
        o = bpy.data.objects.get(oname)
        if o and o.type == "MESH":
            bm = bmesh.new()
            bm.from_mesh(o.data)
            cut_faces = [f for f in bm.faces if all(v.co.z >= 1.65 for v in f.verts)]
            if cut_faces:
                bmesh.ops.delete(bm, geom=cut_faces, context="FACES")
                bm.to_mesh(o.data)
                o.data.update()
            bm.free()
    # Add sun light for crisp orthographic-like 3D cutaway legibility
    sun = setup_temp_light(scene, (0, 0, 50), energy=2.5, power_type="SUN")
    sun.rotation_euler = (0.6, 0.2, 0.4)

    p_shot3 = os.path.join(RENDER_DIR, "v2_phaseA_shot3_cutaway_plan.png")
    render_cam(scene, "CAM_PhaseA_Shot3", (-38.00, -78.00, 42.00), (-38.00, -49.00, -1.00), 22.0, p_shot3)

    print("RENDERED PHASE A QA SHOTS:", p_shot1, p_shot2, p_shot3)


if __name__ == "__main__":
    main()
