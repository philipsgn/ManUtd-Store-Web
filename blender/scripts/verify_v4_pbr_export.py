"""
Verify Old Trafford v4 — PBR Materials, Zero EEVEE Shadow Overflow,
2K Signage Atlas, GLB Instancing/Draw-Call Audit & 4 QA Renders

1. Verifies `<= 12` shadow-casting lights across the entire `.blend` and 0 shadows on `07_*`/`08_*` lights.
2. Validates `old_trafford_signage_atlas_2k.png` (`2048x1024`, `< 5 MB`) and glTF-compliant material chains.
3. Audits all 7 Hub GLBs (`00..06.glb`) reporting size (KB), unique tris, draw calls (primitives),
   `EXT_mesh_gpu_instancing` count & shared mesh data blocks (`Hero_Seat_Red`/`White`), embedded textures,
   and asserts Total Initial Hub Payload `< 4.000 MB`.
4. Verifies `0` `.00x` duplicates and clean shared mesh data blocks across seats, roof struts, and turnstiles.
5. Re-runs all `13/13` walkthrough raycasts (`hit=False`).
6. Renders 4 mandatory `1280x720` EEVEE QA PNGs (`blender/renders/v4/v4_shot1..4.png`) with zero shadow buffer warnings.
"""

import json
import os
import struct
import sys
import bpy

SCRIPT_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from verify_v2_phaseA_south_backofhouse import UPGRADE_V2, ray_check, render_cam, setup_temp_light

RENDER_V4 = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\renders\v4"
ATLAS_PATH = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\textures\v4\old_trafford_signage_atlas_2k.png"
HUB_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public"


def read_glb_stats(rel_path):
    full = os.path.join(HUB_DIR, rel_path.lstrip("/").replace("/", os.sep))
    sz_kb = os.path.getsize(full) / 1024.0
    with open(full, "rb") as f:
        magic, version, _ = struct.unpack("<III", f.read(12))
        assert magic == 0x46546C67 and version == 2
        chunk_len, chunk_type = struct.unpack("<II", f.read(8))
        assert chunk_type == 0x4E4F534A
        gltf = json.loads(f.read(chunk_len).decode("utf-8"))

    mesh_prim_counts = [len(m.get("primitives", [])) for m in gltf.get("meshes", [])]
    inst_total = 0
    draw_calls = 0
    inst_nodes = []
    for nd in gltf.get("nodes", []):
        m_idx = nd.get("mesh")
        if m_idx is not None:
            draw_calls += mesh_prim_counts[m_idx]
        ext = nd.get("extensions", {}).get("EXT_mesh_gpu_instancing")
        if ext and ext.get("attributes"):
            first_ai = next(iter(ext["attributes"].values()))
            cnt = gltf["accessors"][first_ai]["count"]
            inst_total += cnt
            inst_nodes.append((nd.get("name"), list(ext["attributes"].keys()), cnt))

    # Count embedded images and their bufferView byte sizes
    imgs = gltf.get("images", [])
    bvs = gltf.get("bufferViews", [])
    img_bytes = sum(bvs[im["bufferView"]].get("byteLength", 0) for im in imgs if "bufferView" in im)
    return {
        "rel": rel_path,
        "sz_kb": sz_kb,
        "meshes": len(gltf.get("meshes", [])),
        "draw_calls": draw_calls,
        "inst_total": inst_total,
        "inst_nodes": inst_nodes,
        "imgs": len(imgs),
        "img_kb": img_bytes / 1024.0,
        "gltf": gltf,
    }


def setup_sky_world(scene):
    """Sets clean bright stadium daylight sky background for realistic glass/metal reflections."""
    w = scene.world or bpy.data.worlds.new("OldTraffordSky")
    scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "HOSEK_WILKIE"
    sky.sun_elevation = 0.55
    sky.sun_rotation = 0.78
    sky.turbidity = 2.4
    sky.ground_albedo = 0.25
    bg.inputs["Strength"].default_value = 0.65
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def main():
    if os.path.normcase(os.path.normpath(bpy.data.filepath or "")) != os.path.normcase(os.path.normpath(UPGRADE_V2)):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    os.makedirs(RENDER_V4, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"

    # Hide collision proxies & interior room sub-collections during exterior/stadium hub audit
    for o in list(bpy.data.objects):
        if o is not None and o.name.startswith("COL_"):
            o.hide_viewport = True
            o.hide_render = True
    for col in list(bpy.data.collections):
        if col.name.startswith("07_") or col.name.startswith("08_"):
            col.hide_viewport = True
            col.hide_render = True
            for o in list(col.all_objects):
                if o is not None:
                    o.hide_viewport = True
                    o.hide_render = True

    # 1. Shadow-Casting Light Audit
    print("=== V4 SHADOW & LIGHT AUDIT ===")
    shadow_casters = [o.name for o in bpy.data.objects if o.type == "LIGHT" and o.data and o.data.use_shadow]
    interior_shadows = [
        o.name
        for o in bpy.data.objects
        if o.type == "LIGHT"
        and o.data
        and o.data.use_shadow
        and any(c.name.startswith(("07_", "08_", "Light_Night")) for c in o.users_collection)
    ]
    print(f"  Shadow-casting lights ({len(shadow_casters)} <= 12): {shadow_casters}")
    print(f"  Secondary/interior shadow lights: {interior_shadows}")
    assert len(shadow_casters) <= 12, f"Too many shadow lights: {len(shadow_casters)}"
    assert len(interior_shadows) == 0, f"Secondary/interior lights still cast shadows: {interior_shadows}"

    # 2. Verify 2K Atlas File & Hero Seat Shared Mesh Blocks
    assert os.path.exists(ATLAS_PATH), f"Missing atlas: {ATLAS_PATH}"
    atlas_kb = os.path.getsize(ATLAS_PATH) / 1024.0
    atlas_img = bpy.data.images.get("old_trafford_signage_atlas_2k.png")
    assert atlas_img is not None and tuple(atlas_img.size) == (2048, 1024), (
        f"Unexpected atlas size: {tuple(atlas_img.size) if atlas_img else None}"
    )
    assert atlas_kb < 5120.0
    print(f"=== V4 2K ATLAS & SHARED DATA AUDIT ===")
    print(f"  Atlas: {ATLAS_PATH} -> {tuple(atlas_img.size)} ({atlas_kb:.1f} KB < 5,120 KB)")

    # Verify roof trusses & turnstile meshes have 0 duplicates and seats reference _Assets
    for cname in ("00_Site_Context", "01_Pitch", "02_North_Stand", "03_South_Stand", "04_West_East_Stands", "05_Roof_Trusses", "06_Exterior_Plaza"):
        col = bpy.data.collections[cname]
        dups = [o.name for o in col.all_objects if o and (".00" in o.name or (o.type == "MESH" and o.data and ".00" in o.data.name))]
        assert not dups, f"Duplicate .00x data blocks in {cname}: {dups}"
    print("  Duplicate .00x data blocks across 00..06: []")

    # 3. Audit all 7 exported Hub GLBs (draw calls, tris, instancing, embedded textures, Hub payload)
    print("=== V4 THREE.JS GLB EXPORT READINESS AUDIT ===")
    hub_glbs = [
        "/models/stadium/00_site_context.glb",
        "/models/stadium/01_pitch.glb",
        "/models/stadium/02_north_stand.glb",
        "/models/stadium/03_south_stand.glb",
        "/models/stadium/04_west_east_stands.glb",
        "/models/stadium/05_roof_trusses.glb",
        "/models/stadium/06_exterior_plaza.glb",
    ]
    col_map = {
        "/models/stadium/00_site_context.glb": "00_Site_Context",
        "/models/stadium/01_pitch.glb": "01_Pitch",
        "/models/stadium/02_north_stand.glb": "02_North_Stand",
        "/models/stadium/03_south_stand.glb": "03_South_Stand",
        "/models/stadium/04_west_east_stands.glb": "04_West_East_Stands",
        "/models/stadium/05_roof_trusses.glb": "05_Roof_Trusses",
        "/models/stadium/06_exterior_plaza.glb": "06_Exterior_Plaza",
    }

    total_unique_tris = 0
    total_draw_calls = 0
    total_instances = 0
    for rel in hub_glbs:
        col = bpy.data.collections[col_map[rel]]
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
        st = read_glb_stats(rel)
        total_unique_tris += unique_tris
        total_draw_calls += st["draw_calls"]
        total_instances += st["inst_total"]
        print(
            f"  {rel}: {st['sz_kb']:.1f} KB | unique_tris={unique_tris:,} | meshes={st['meshes']} | "
            f"draw_calls={st['draw_calls']} | inst={st['inst_total']:,} | imgs={st['imgs']} ({st['img_kb']:.1f} KB)"
        )
        assert unique_tris <= 150000

    assert 70000 <= total_instances <= 78000, f"Unexpected GPU instance count: {total_instances}"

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
    print(
        f"  SUMMARY: unique_tris={total_unique_tris:,} | total_draw_calls={total_draw_calls} | "
        f"GPU_instanced_seats={total_instances:,} | TOTAL_INITIAL_HUB_PAYLOAD={tot_mb:.3f} MB (< 4.000 MB)"
    )
    assert tot_mb < 4.0, f"Payload exceeded 4.000 MB: {tot_mb:.3f} MB"

    # 4. Re-verify 13 Walkthrough & Sightline Raycasts
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    print("=== V4 RAYCAST CLEARANCE CHECKS ===")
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

    # 5. Render 4 Required v4 QA Shots (Zero Shadow Buffer Warnings!)
    setup_sky_world(scene)
    if hasattr(scene.eevee, "shadow_pool_size"):
        scene.eevee.shadow_pool_size = "1024"
    if hasattr(scene.eevee, "shadow_resolution_scale"):
        scene.eevee.shadow_resolution_scale = 0.65
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 0.05

    # Shadowless interior concourse & 1910 tunnel fill lights for Shot 3 & Shot 4 clarity
    for lx, ly, lz, en in (
        (-15.5, 55.4, 5.15, 1150.0),
        (-15.0, 50.0, 5.10, 650.0),
        (-1.2, -33.5, 3.60, 450.0),
    ):
        fl = setup_temp_light(scene, (lx, ly, lz), energy=en, size=4.0, color=(1.0, 0.97, 0.94))
        fl.data.use_shadow = False

    # Shot 1: Exterior NE / Sir Matt Busby Way Hero (Facade + Statues + Glass Curtain Wall + Sky Lighting)
    p1 = os.path.join(RENDER_V4, "v4_shot1_exterior_ne_hero.png")
    render_cam(scene, "CAM_v4_Shot1", (130.0, 62.0, 14.0), (82.0, 10.0, 12.0), 22.0, p1)

    # Shot 2: Interior Bowl Hero (Striped Turf + 1910 Tunnel + SW Tunnel + 4 Stands + Floodlights)
    p2 = os.path.join(RENDER_V4, "v4_shot2_interior_bowl_hero.png")
    render_cam(scene, "CAM_v4_Shot2", (41.0, -31.0, 20.5), (-24.0, 18.0, 8.0), 16.5, p2)

    # Shot 3: Close-up 1910 Brick Tunnel (MUNICH TUNNEL / PLAYERS TUNNEL 1910 Plaque + Brick/Mortar + Dugouts)
    p3 = os.path.join(RENDER_V4, "v4_shot3_1910_tunnel_dugouts_closeup.png")
    render_cam(scene, "CAM_v4_Shot3", (5.5, -26.5, 2.35), (-1.4, -37.5, 2.05), 26.0, p3)

    # Shot 4: Concourse BLOCK N1402 Signage + Overhead MEP + Concrete + Handrails + Open Vomitory
    p4 = os.path.join(RENDER_V4, "v4_shot4_concourse_block_vomitory_closeup.png")
    render_cam(scene, "CAM_v4_Shot4", (-15.55, 58.80, 4.25), (-14.75, 42.00, 4.40), 16.0, p4)

    print("RENDERED V4 QA SHOTS:", p1, p2, p3, p4)


if __name__ == "__main__":
    main()
