"""
Verify Old Trafford v3 Complete (v3.1 Fixes + v3.2 Roof Trusses/Catwalks/Drainage + v3.3 MEP/Signage/Safety)

1. Checks `_Assets` hidden `Hero_Seat_Red` / `Hero_Seat_White` contoured meshes (`<= 250` tris, scale=1).
2. Verifies total Geometry Nodes instanced seats (`70,000 <= total <= 78,000`) & strict aisle clearance (`>= 0.72m` from aisle centerlines).
3. Verifies `unique_tris <= 150,000`, `bad_scales=[]`, `dups=[]` across `02_North_Stand`, `03_South_Stand`, `04_West_East_Stands`, `05_Roof_Trusses`.
4. Audits exported GLBs (`02..05`), `EXT_mesh_gpu_instancing`, bufferView bounds & Total Initial Hub Payload `< 4.000 MB`.
5. Runs all 13 walkthrough & sightline `scene.ray_cast` checks (`hit=False`).
6. Renders 4 mandatory `1280x720` EEVEE QA PNGs into `blender/renders/v3/`:
   - `v3_final_shot1_hero_seat_closeup.png`
   - `v3_final_shot2_nw_quadrant_north_west.png`
   - `v3_final_shot3_east_south_scoreboards.png`
   - `v3_final_shot4_concourse_mep_vomitory.png`
"""

import json
import os
import struct
import sys
import bpy
from mathutils import Vector

SCRIPT_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from verify_v2_phaseA_south_backofhouse import UPGRADE_V2, ray_check, render_cam, setup_temp_light
from verify_v3_1_seats import audit_glb_instancing

RENDER_V3 = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\renders\v3"
HUB_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public"


def main():
    if os.path.normcase(os.path.normpath(bpy.data.filepath or "")) != os.path.normcase(os.path.normpath(UPGRADE_V2)):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    os.makedirs(RENDER_V3, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"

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

    # 1. Verify _Assets Contoured Hero Seats
    acol = bpy.data.collections.get("_Assets")
    assert acol is not None and acol.hide_viewport and acol.hide_render
    for hname in ("Hero_Seat_Red", "Hero_Seat_White"):
        ho = bpy.data.objects.get(hname)
        assert ho is not None
        assert all(abs(s - 1.0) < 1e-4 for s in ho.scale)
        ho.data.calc_loop_triangles()
        htris = len(ho.data.loop_triangles)
        assert htris <= 250, f"Hero seat {hname} too heavy: {htris} tris"
        print(f"  _Assets/{hname}: {htris} tris, scale={tuple(ho.scale)}, hidden=True (contoured)")

    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()

    # 2. Verify GN instances & strict yellow-aisle bolt clearance
    print("=== V3 FINAL UNIQUE MESH BUDGET & GEOMETRY NODES AUDIT ===")
    seat_counts = {}
    aisle_violations = 0
    v_north = (-45.0, -30.0, -15.0, 0.0, 15.0, 30.0, 45.0)
    v_we = (-30.0, -15.0, 0.0, 15.0, 30.0)
    v_south = (-45.0, -30.0, -15.0, 15.0, 30.0, 45.0)

    for inst in deps.object_instances:
        if inst.is_instance and inst.parent:
            pname = inst.parent.original.name
            if "Seats_" in pname:
                seat_counts[pname] = seat_counts.get(pname, 0) + 1
                loc = inst.matrix_world.translation
                if pname.startswith("North_") and any(abs(loc.x - ax) < 0.90 for ax in v_north):
                    aisle_violations += 1
                elif pname.startswith("South_") and any(abs(loc.x - ax) < 0.90 for ax in v_south):
                    aisle_violations += 1
                elif (pname.startswith("West_") or pname.startswith("East_")) and any(abs(loc.y - ay) < 0.90 for ay in v_we):
                    aisle_violations += 1

    total_seats = sum(seat_counts.values())
    for k in sorted(seat_counts.keys()):
        print(f"  GN Emitter [{k}]: {seat_counts[k]:,} seats")
    print(f"  TOTAL GN INSTANCED SEATS: {total_seats:,} | aisle_clip_violations={aisle_violations}")
    assert 70000 <= total_seats <= 78000, f"Seat count {total_seats} out of [70000, 78000]"
    assert aisle_violations == 0, f"Found {aisle_violations} seats clipping yellow stair aisles!"

    for cname in ("02_North_Stand", "03_South_Stand", "04_West_East_Stands", "05_Roof_Trusses"):
        col = bpy.data.collections[cname]
        bad_scales = [o.name for o in col.all_objects if o and any(abs(s - 1.0) > 1e-3 or s <= 0 for s in o.scale)]
        dups = [o.name for o in col.all_objects if o and (".00" in o.name or (o.type == "MESH" and o.data and ".00" in o.data.name))]
        unique_tris = 0
        for o in col.all_objects:
            if o and o.type == "MESH" and not o.name.startswith("COL_"):
                if any(m.type == "NODES" for m in o.modifiers):
                    h = bpy.data.objects.get("Hero_Seat_White" if "White" in o.name else "Hero_Seat_Red")
                    h.data.calc_loop_triangles()
                    unique_tris += len(h.data.loop_triangles)
                else:
                    o.data.calc_loop_triangles()
                    unique_tris += len(o.data.loop_triangles)
        print(f"  [{cname}] unique_tris={unique_tris:,} (<= 150,000), bad_scales={bad_scales}, dups={dups}")
        assert not bad_scales and not dups
        assert unique_tris <= 150000

    # 3. Audit all exported GLBs & Total Hub Payload (< 4.0 MB)
    print("=== V3 FINAL GLB EXT_MESH_GPU_INSTANCING & PAYLOAD AUDIT ===")
    for rel in (
        "/models/stadium/02_north_stand.glb",
        "/models/stadium/03_south_stand.glb",
        "/models/stadium/04_west_east_stands.glb",
    ):
        _, cnt, gltf = audit_glb_instancing(rel)
        assert "EXT_mesh_gpu_instancing" in gltf.get("extensionsUsed", [])
        assert cnt > 0
    audit_glb_instancing("/models/stadium/05_roof_trusses.glb")

    with open(os.path.join(HUB_DIR, "..", "src", "data", "rooms.json"), "r", encoding="utf-8") as f:
        rooms = json.load(f)
    with open(os.path.join(HUB_DIR, "..", "src", "data", "world.json"), "r", encoding="utf-8") as f:
        world = json.load(f)
    hub = next(r for r in rooms if r["id"] == "stadium-hub")
    init_paths = (
        [hub["glbPath"]]
        + hub["extraGlbPaths"]
        + [
            world["player"]["avatarGlbPath"],
            "/draco/draco_decoder.js",
            "/draco/draco_decoder.wasm",
            "/draco/draco_wasm_wrapper.js",
            "/ktx2/basis_transcoder.js",
            "/ktx2/basis_transcoder.wasm",
        ]
    )
    tot_bytes = sum(os.path.getsize(os.path.join(HUB_DIR, p.lstrip("/").replace("/", os.sep))) for p in init_paths)
    tot_mb = tot_bytes / (1024.0 * 1024.0)
    print(f"  TOTAL INITIAL HUB PAYLOAD: {tot_mb:.3f} MB (limit < 4.000 MB)")
    assert tot_mb < 4.0

    # 4. Run 13 walkthrough & sightline raycast checks
    print("=== V3 FINAL RAYCAST CLEARANCE CHECKS ===")
    checks = [
        ("North Exterior -> Ground Concourse (Eye W)", (-13.0, 88.0, 1.65), (-13.0, 70.0, 1.65)),
        ("North Exterior -> Ground Concourse (Eye E)", (13.0, 88.0, 1.65), (13.0, 70.0, 1.65)),
        ("West Exterior -> Ground Concourse (North)", (-92.0, 19.0, 1.65), (-78.0, 19.0, 1.65)),
        ("West Exterior -> Ground Concourse (South)", (-92.0, -13.5, 1.65), (-78.0, -13.5, 1.65)),
        ("East Plaza -> Glass Portal -> Ground Concourse", (96.0, 19.0, 1.65), (78.0, 19.0, 1.65)),
        ("SE Away Turnstiles -> Corner SE Concourse", (80.0, -59.5, 1.65), (70.0, -48.5, 1.65)),
        ("North T1 Concourse -> Open Vomitory -15 -> Pitch", (-15.0, 56.0, 4.50), (-15.0, 15.0, 0.50)),
        ("North T1 Concourse -> Open Vomitory 0 -> Pitch", (0.0, 56.0, 4.50), (0.0, 15.0, 0.50)),
        ("West T1 Concourse -> Open Vomitory 0 -> Pitch", (-71.5, 0.0, 4.30), (-25.0, 0.0, 0.50)),
        ("East T1 Concourse -> Open Vomitory +15 -> Pitch", (71.5, 15.0, 4.30), (25.0, 15.0, 0.50)),
        ("South Concourse -> Open Vomitory -15 -> Pitch", (-15.0, -53.5, 4.30), (-15.0, -15.0, 0.50)),
        ("SW Corner Tunnel Throat Clearance", (-57.6, -39.1, 1.65), (-57.5, -54.0, -1.45)),
        ("South BOH Home Dressing -> Corridor", (-45.0, -45.6, 0.15), (-45.0, -56.0, 0.15)),
    ]
    for label, p0, p1 in checks:
        hit, obj, loc = ray_check(deps, scene, label, p0, p1)
        assert not hit, f"Blocked passage on {label}: hit {obj.name if obj else None} at {loc}"

    # 5. Render 4 Required High-Detail QA Shots (keep fill lights shadowless to avoid shadow-buffer bloat)
    sun = setup_temp_light(scene, (0, 0, 95), energy=3.8, power_type="SUN")
    sun.rotation_euler = (0.58, 0.22, 0.48)
    for lx, ly, lz, en in (
        (-15.5, 55.4, 5.15, 1150.0),
        (-15.0, 50.0, 5.1, 650.0),
        (-15.0, 45.0, 4.5, 500.0),
        (0.0, 0.0, 35.0, 14000.0),
    ):
        fl = setup_temp_light(scene, (lx, ly, lz), energy=en, size=5.0, color=(1.0, 0.97, 0.94))
        fl.data.use_shadow = False

    scene.view_settings.exposure = 0.22

    # Shot 1: Contoured Hero Seat Close-up beside yellow stair aisle (zero bolt clipping!)
    p1 = os.path.join(RENDER_V3, "v3_final_shot1_hero_seat_closeup.png")
    render_cam(scene, "CAM_v3_Shot1", (-14.70, 42.65, 3.12), (-16.18, 41.38, 2.02), 36.0, p1)

    # Shot 2: Seamless NW Quadrant + Extended North Stand Tier 3 + Stretford End + NW Corner Scoreboard + Roof Trusses
    p2 = os.path.join(RENDER_V3, "v3_final_shot2_nw_quadrant_north_west.png")
    render_cam(scene, "CAM_v3_Shot2", (32.00, -24.00, 19.00), (-34.00, 42.00, 18.00), 17.0, p2)

    # Shot 3: East Stand (no giant screen!) + South Stand + NE Corner Scoreboard + Roof Trusses & Floodlights
    p3 = os.path.join(RENDER_V3, "v3_final_shot3_east_south_scoreboards.png")
    render_cam(scene, "CAM_v3_Shot3", (-32.00, 22.00, 18.00), (34.00, -10.00, 15.00), 16.5, p3)

    # Shot 4: Eye-level inside Concourse looking through Open Vomitory (overhead HVAC/Sprinklers/Cable Trays + Illuminated BLOCK sign + Steel Handrails!)
    p4 = os.path.join(RENDER_V3, "v3_final_shot4_concourse_mep_vomitory.png")
    render_cam(scene, "CAM_v3_Shot4", (-15.55, 58.80, 4.25), (-14.75, 42.00, 4.40), 16.0, p4)

    print("RENDERED V3 COMPLETE QA SHOTS:", p1, p2, p3, p4)


if __name__ == "__main__":
    main()
