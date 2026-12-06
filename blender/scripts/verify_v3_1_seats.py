"""
Verify Old Trafford v3.1 — Geometry Nodes Seating (~74k Seats) & Pre-v3 Vomitory Floor Fix

1. Verifies `_Assets` hidden collection with `Hero_Seat_Red` / `Hero_Seat_White` (<= 100 tris each, scale=1).
2. Verifies total GPU-instanced seats via depsgraph (`70,000 <= total <= 78,000`).
3. Verifies unique mesh triangles <= 150,000 per collection, `bad_scales=[]`, `dups=[]`.
4. Parses exported `.glb` binaries (`02_north_stand.glb`, `03_south_stand.glb`, `04_west_east_stands.glb`)
   confirming glTF v2 header, `EXT_mesh_gpu_instancing`, bufferView bounds, and Hub payload < 4.0 MB.
5. Re-runs all 11 Phase B `scene.ray_cast` checks + Corner_SW tunnel clearance (`hit=False`).
6. Renders 4 `1280x720` EEVEE QA shots into `blender/renders/v3/`:
   - `v3_1_shot1_hero_seat_closeup.png`
   - `v3_1_shot2_north_west_bowl.png`
   - `v3_1_shot3_south_east_bowl.png`
   - `v3_1_shot4_vomitory_floor_fixed.png`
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

RENDER_V3 = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\renders\v3"
HUB_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public"


def audit_glb_instancing(rel_path):
    abs_path = os.path.join(HUB_DIR, rel_path.lstrip("/").replace("/", os.sep))
    sz = os.path.getsize(abs_path)
    with open(abs_path, "rb") as f:
        magic, ver, length = struct.unpack("<III", f.read(12))
        assert magic == 0x46546C67 and ver == 2 and length == sz, f"Bad GLB header in {rel_path}"
        jlen, jtype = struct.unpack("<II", f.read(8))
        assert jtype == 0x4E4F534A
        gltf = json.loads(f.read(jlen).decode("utf-8"))
        blen, btype = struct.unpack("<II", f.read(8))
        assert btype == 0x004E4942
        assert gltf["buffers"][0]["byteLength"] == blen
        for bv in gltf.get("bufferViews", []):
            assert bv.get("byteOffset", 0) + bv["byteLength"] <= blen, f"Out-of-bounds bufferView in {rel_path}"

    inst_nodes = []
    inst_total = 0
    for nd in gltf.get("nodes", []):
        ext = nd.get("extensions", {}).get("EXT_mesh_gpu_instancing")
        if ext:
            attrs = ext.get("attributes", {})
            first_ai = next(iter(attrs.values()))
            cnt = gltf["accessors"][first_ai]["count"]
            inst_total += cnt
            inst_nodes.append((nd.get("name", "?"), list(attrs.keys()), cnt))
    print(f"  GLB [{rel_path}]: {sz/1024:.1f} KB | inst_total={inst_total:,} | nodes={inst_nodes}")
    return sz, inst_total, gltf


def main():
    if os.path.normcase(os.path.normpath(bpy.data.filepath or "")) != os.path.normcase(os.path.normpath(UPGRADE_V2)):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    os.makedirs(RENDER_V3, exist_ok=True)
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

    # 1. Verify _Assets hidden Hero Seats
    acol = bpy.data.collections.get("_Assets")
    assert acol is not None and acol.hide_viewport and acol.hide_render, "_Assets collection must exist & be hidden"
    for hname in ("Hero_Seat_Red", "Hero_Seat_White"):
        ho = bpy.data.objects.get(hname)
        assert ho is not None and ho.name in [x.name for x in acol.objects], f"Missing {hname} in _Assets"
        assert all(abs(s - 1.0) < 1e-4 for s in ho.scale), f"Unapplied scale on {hname}: {ho.scale}"
        ho.data.calc_loop_triangles()
        htris = len(ho.data.loop_triangles)
        assert htris <= 100, f"Hero seat {hname} too heavy: {htris} tris"
        print(f"  _Assets/{hname}: {htris} tris, scale={tuple(ho.scale)}, hidden=True")

    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()

    # 2. Verify GN instance counts & unique mesh tris per collection
    print("=== V3.1 UNIQUE MESH BUDGET & GEOMETRY NODES INSTANCE AUDIT ===")
    seat_counts = {}
    for inst in deps.object_instances:
        if inst.is_instance and inst.parent:
            pname = inst.parent.original.name
            if "Seats_" in pname:
                seat_counts[pname] = seat_counts.get(pname, 0) + 1

    total_seats = sum(seat_counts.values())
    for k in sorted(seat_counts.keys()):
        print(f"  GN Emitter [{k}]: {seat_counts[k]:,} seats")
    print(f"  TOTAL GN INSTANCED SEATS: {total_seats:,} (target ~74,000)")
    assert 70000 <= total_seats <= 78000, f"Seat count {total_seats} outside [70000, 78000]"

    for cname in ("02_North_Stand", "03_South_Stand", "04_West_East_Stands"):
        col = bpy.data.collections[cname]
        bad_scales = [o.name for o in col.all_objects if any(abs(s - 1.0) > 1e-3 or s <= 0 for s in o.scale)]
        dups = [o.name for o in col.all_objects if ".00" in o.name or (o.type == "MESH" and o.data and ".00" in o.data.name)]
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

    # 3. Audit compacted GLBs & total Hub initial payload (< 4.0 MB)
    print("=== V3.1 GLB EXT_MESH_GPU_INSTANCING & PAYLOAD AUDIT ===")
    for rel in (
        "/models/stadium/02_north_stand.glb",
        "/models/stadium/03_south_stand.glb",
        "/models/stadium/04_west_east_stands.glb",
    ):
        _, cnt, gltf = audit_glb_instancing(rel)
        assert "EXT_mesh_gpu_instancing" in gltf.get("extensionsUsed", [])
        assert cnt > 0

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

    # 4. Raycast walkthrough checks (proving zero seats block vomitories, turnstiles, or tunnels!)
    print("=== V3.1 RAYCAST CLEARANCE CHECKS ===")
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
        ("SW Corner Tunnel Throat Clearance", (-57.6, -39.1, 1.65), (-57.5, -54.0, -1.45)),
        ("South BOH Home Dressing -> Corridor", (-45.0, -45.6, 0.15), (-45.0, -56.0, 0.15)),
    ]
    for label, p0, p1 in checks:
        hit, obj, loc = ray_check(deps, scene, label, p0, p1)
        assert not hit, f"Blocked passage on {label}: hit {obj.name if obj else None} at {loc}"

    # 5. Render 4 EEVEE QA shots (zero shadow-buffer bloat by keeping shadow off fill lights)
    sun = setup_temp_light(scene, (0, 0, 90), energy=3.8, power_type="SUN")
    sun.rotation_euler = (0.58, 0.22, 0.48)
    for lx, ly, lz, en in (
        (-15.0, 55.0, 6.0, 750.0),
        (-15.0, 46.0, 5.2, 500.0),
        (0.0, 0.0, 35.0, 12000.0),
    ):
        fl = setup_temp_light(scene, (lx, ly, lz), energy=en, size=6.0, color=(1.0, 0.97, 0.94))
        fl.data.use_shadow = False

    scene.view_settings.exposure = 0.18

    p1 = os.path.join(RENDER_V3, "v3_1_shot1_hero_seat_closeup.png")
    render_cam(scene, "CAM_v3_1_Shot1", (-14.78, 42.32, 3.00), (-16.10, 41.32, 2.02), 36.0, p1)

    p2 = os.path.join(RENDER_V3, "v3_1_shot2_north_west_bowl.png")
    render_cam(scene, "CAM_v3_1_Shot2", (26.00, -22.00, 21.50), (-30.00, 42.00, 14.50), 17.5, p2)

    p3 = os.path.join(RENDER_V3, "v3_1_shot3_south_east_bowl.png")
    render_cam(scene, "CAM_v3_1_Shot3", (-30.00, 22.00, 20.50), (26.00, -28.00, 11.00), 17.5, p3)

    p4 = os.path.join(RENDER_V3, "v3_1_shot4_vomitory_floor_fixed.png")
    render_cam(scene, "CAM_v3_1_Shot4", (-15.00, 54.20, 4.50), (-15.00, 10.00, 0.40), 22.0, p4)

    print("RENDERED V3.1 QA SHOTS:", p1, p2, p3, p4)


if __name__ == "__main__":
    main()
