"""
Verify Phase B — Exterior Turnstile Entrances, Continuous Fan Concourses & True Open Vomitories
Also re-verifies the smoothed SW Tunnel Ramp curve (`v2_phaseA_shot1_sw_tunnel_ramp.png`).

1. Validates triangle counts (`<= 150,000` across 00, 02, 03, 04, 06), `bad_scales = []`, `dups = []`.
2. Runs 10 `scene.ray_cast` walkthrough & sightline checks across North, East, West, South & SE Away.
3. Renders 4 `1280x720` EEVEE QA shots into `blender/renders/v2/`:
   - `v2_phaseA_shot1_sw_tunnel_ramp.png` (Phase A smooth Hermite SW Tunnel Ramp curve)
   - `v2_phaseB_shot1_stand_cutaway.png` (North Stand top-down cutaway showing Turnstiles, Ground/T1 Concourses, Stairwells & Open Vomitories)
   - `v2_phaseB_shot2_turnstile_entrance.png` (Eye-level Z=1.65m at North Exterior Turnstile Entrance looking inside Concourse)
   - `v2_phaseB_shot3_concourse_vomitory_pitch.png` (Eye-level Z=4.50m=1.65m above concourse floor looking straight through Open Vomitory onto green Pitch)
"""

import os
import sys
import bpy
import bmesh
from mathutils import Vector

SCRIPT_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from verify_v2_phaseA_south_backofhouse import (
    RENDER_DIR,
    UPGRADE_V2,
    count_tris_all,
    ray_check,
    render_cam,
    setup_temp_light,
)


def main():
    if os.path.normcase(os.path.normpath(bpy.data.filepath or "")) != os.path.normcase(os.path.normpath(UPGRADE_V2)):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    os.makedirs(RENDER_DIR, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"

    # Hide colliders & old standalone v1 07_* collections
    for o in list(bpy.data.objects):
        if o is not None and o.name.startswith("COL_"):
            o.hide_viewport = True
            o.hide_render = True
    for col in list(bpy.data.collections):
        if col.name.startswith("07_"):
            col.hide_viewport = True
            col.hide_render = True
            for o in list(col.all_objects):
                if o is not None:
                    o.hide_viewport = True
                    o.hide_render = True

    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()

    print("=== VERIFY PHASE B: ALL COLLECTIONS <= 150,000 TRIS ===")
    for cname in ("00_Site_Context", "02_North_Stand", "03_South_Stand", "04_West_East_Stands", "06_Exterior_Plaza"):
        col = bpy.data.collections[cname]
        t_val = count_tris_all(col, deps)
        bad_scales = [o.name for o in col.all_objects if any(abs(s - 1.0) > 1e-3 or s <= 0 for s in o.scale)]
        dups = [o.name for o in col.all_objects if ".00" in o.name or (o.type == "MESH" and o.data and ".00" in o.data.name)]
        print(f"  [{cname}] render_tris={t_val} (<= 150,000), bad_scales={bad_scales}, dups={dups}")
        assert not bad_scales and not dups
        assert t_val <= 150000

    print("=== PHASE B RAYCAST WALKABILITY & SIGHTLINE CHECKS ===")
    checks = [
        ("North Exterior -> Ground Concourse (Eye W)", (-13.0, 88.0, 1.65), (-13.0, 70.0, 1.65)),
        ("North Exterior -> Ground Concourse (Eye E)", (13.0, 88.0, 1.65), (13.0, 70.0, 1.65)),
        ("West Exterior -> Ground Concourse (North)", (-92.0, 19.0, 1.65), (-78.0, 19.0, 1.65)),
        ("West Exterior -> Ground Concourse (South)", (-92.0, -13.5, 1.65), (-78.0, -13.5, 1.65)),
        ("East Plaza -> Glass Portal -> Ground Concourse", (96.0, 19.0, 1.65), (78.0, 19.0, 1.65)),
        ("SE Away Turnstiles -> Corner SE Concourse", (80.0, -59.5, 1.65), (70.0, -48.5, 1.65)),
        ("North T1 Concourse -> Open Vomitory -15 -> Pitch", (-15.0, 54.0, 4.50), (-15.0, 15.0, 0.50)),
        ("North T1 Concourse -> Open Vomitory 0 -> Pitch", (0.0, 54.0, 4.50), (0.0, 15.0, 0.50)),
        ("West T1 Concourse -> Open Vomitory 0 -> Pitch", (-71.5, 0.0, 4.30), (-25.0, 0.0, 0.50)),
        ("East T1 Concourse -> Open Vomitory +15 -> Pitch", (71.5, 15.0, 4.30), (25.0, 15.0, 0.50)),
        ("South Concourse -> Open Vomitory -15 -> Pitch", (-15.0, -53.5, 4.30), (-15.0, -15.0, 0.50)),
    ]
    for label, p0, p1 in checks:
        hit, obj, loc = ray_check(deps, scene, label, p0, p1)
        assert not hit, f"Blocked passage on {label}: hit {obj.name if obj else None} at {loc}"

    # Add interior concourse & turnstile lighting + Phase A ramp lights for crisp EEVEE legibility (never saved!)
    temp_lights = []
    # 1. Phase A SW Ramp + Corridor lights (for smoothed Shot 1 re-render)
    for lx, ly, lz, en in (
        (-57.8, -39.8, 2.50, 350.0),
        (-57.6, -43.5, 2.15, 480.0),
        (-57.4, -48.5, 1.80, 520.0),
        (-57.4, -55.8, 1.58, 520.0),
    ):
        temp_lights.append(setup_temp_light(scene, (lx, ly, lz), energy=en, size=1.4, color=(1.0, 0.94, 0.85)))
    # 2. North Turnstile Portals + North Ground Concourse + North Tier-1 Concourse Gallery lights
    for tx in (-44.0, -13.0, 13.0, 44.0):
        temp_lights.append(setup_temp_light(scene, (tx, 83.2, 3.25), energy=550.0, size=2.2, color=(1.0, 0.95, 0.86)))
        temp_lights.append(setup_temp_light(scene, (tx, 74.0, 3.35), energy=950.0, size=3.5, color=(1.0, 0.96, 0.90)))
        temp_lights.append(setup_temp_light(scene, (tx, 63.0, 3.35), energy=950.0, size=3.5, color=(1.0, 0.96, 0.90)))
    for ax in (-55.5, -28.0, 0.0, 28.0, 55.5):
        temp_lights.append(setup_temp_light(scene, (ax, 61.0, 3.25), energy=650.0, size=2.2, color=(1.0, 0.92, 0.78)))
    for vx in (-45.0, -30.0, -15.0, 0.0, 15.0, 30.0, 45.0):
        temp_lights.append(setup_temp_light(scene, (vx, 55.5, 6.00), energy=850.0, size=2.8, color=(0.98, 0.98, 1.0)))
    # Exterior North Plaza daylight fill + overhead Sun for clear exterior facade & pitch sunlit contrast!
    sun = setup_temp_light(scene, (0, 0, 80), energy=3.2, power_type="SUN")
    sun.rotation_euler = (0.55, 0.25, 0.45)

    scene.view_settings.exposure = 0.25

    # 1. Re-verify Shot 1 (Phase A Smoothed SW Tunnel Ramp curve)
    p_a1 = os.path.join(RENDER_DIR, "v2_phaseA_shot1_sw_tunnel_ramp.png")
    render_cam(scene, "CAM_PhaseA_Shot1", (-58.15, -39.65, 1.65), (-57.50, -55.00, -0.45), 22.0, p_a1)

    # 2. Mandatory Phase B Shot #2: Eye-level (Z=+1.65m) outside North Exterior Turnstile Entrance looking inside into Ground Concourse
    p_b2 = os.path.join(RENDER_DIR, "v2_phaseB_shot2_turnstile_entrance.png")
    render_cam(scene, "CAM_PhaseB_Shot2", (-13.00, 86.20, 1.65), (-13.00, 61.50, 1.45), 22.0, p_b2)

    # 3. Mandatory Phase B Shot #3: Eye-level (Z=+4.50m = 1.65m above 2.85m Concourse floor) looking straight through Open Vomitory onto Pitch!
    p_b3 = os.path.join(RENDER_DIR, "v2_phaseB_shot3_concourse_vomitory_pitch.png")
    render_cam(scene, "CAM_PhaseB_Shot3", (-15.00, 54.20, 4.50), (-15.00, 10.00, 0.40), 22.0, p_b3)

    # 4. Mandatory Phase B Shot #1: Top-down Angled Cutaway of North Stand showing Turnstiles, Concourses, Stairwells & Open Vomitories
    #    Temporarily hide Roof, VIP Fascia, Upper Tiers (Z > 9.5m), Ground ceiling slabs & T1 ceiling (ONLY in memory, never saved!)
    for oname in ("Roof_North_Cantilever", "Roof_West_East_Quadrants", "North_VIP_Fascia", "North_Stand_Sign", "North_Seats_White"):
        o = bpy.data.objects.get(oname)
        if o:
            o.hide_render = True
    for oname in ("North_Terracing", "North_Seats_Red", "North_Exterior_Facade", "North_Concourse_Interior"):
        o = bpy.data.objects.get(oname)
        if o and o.type == "MESH":
            bm = bmesh.new()
            bm.from_mesh(o.data)
            cut_faces = []
            for f in bm.faces:
                c = f.calc_center_median()
                # Keep T1 seating steps/vomitories (Y<53, Z<7.5) & Ground/T1 floors, stairs, columns, turnstiles; slice off ceilings/upper tiers!
                if (
                    c.z > 7.5
                    or (oname == "North_Exterior_Facade" and c.z > 4.2)
                    or (oname == "North_Concourse_Interior" and ((c.z > 3.52 and c.y > 58.3) or (c.z > 6.32 and 52.5 <= c.y <= 58.8) or c.z > 6.5))
                ):
                    cut_faces.append(f)
            if cut_faces:
                bmesh.ops.delete(bm, geom=cut_faces, context="FACES")
                bm.to_mesh(o.data)
                o.data.update()
            bm.free()

    p_b1 = os.path.join(RENDER_DIR, "v2_phaseB_shot1_stand_cutaway.png")
    render_cam(scene, "CAM_PhaseB_Shot1", (-18.00, 88.00, 44.00), (-10.00, 62.00, 2.00), 21.0, p_b1)

    print("RENDERED PHASE B QA SHOTS:", p_a1, p_b1, p_b2, p_b3)


if __name__ == "__main__":
    main()
