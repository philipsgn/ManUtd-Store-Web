"""
Old Trafford v5 — Final Polish: Anti-Aliased 2K Signage Atlas + Nishita Sky & Warm Interior Glow Lighting

Operates on `blender/scenes/old_trafford_v2_upgrade.blend`:
1. Reloads the anti-aliased 2K signage atlas (`old_trafford_signage_atlas_2k.png`, 34.8 KB, sRGB)
   into all 5 signage materials (`MAT_Sign_Block_LED`, `MAT_Sign_Exit_Green`, `MAT_LED_Ribbon_Red`,
   `MAT_Atlas_1910_Plaque`, `MAT_Atlas_Fascia_Sign`).
2. Adds `North_Concourse_Exit_Sign_Atlas` (`EXIT >>`) next to the `BLOCK N1402` concourse portal
   (`X = -12.15, Y = 52.85, Z = 5.55`) and curved `NE_Corner_Ferguson_Sign_Atlas` (`SIR ALEX FERGUSON STAND`)
   flush on the NE red brick cornice (`Y = 44.72..66.31, Z = 18.0..20.8`).
3. Configures Blender 5.3 Nishita daylight/overcast Manchester sky (`MULTIPLE_SCATTERING`),
   preserves the exact 9 shadow-casting lights (`8` roof `SPOT` + `1` `SUN`, zero EEVEE shadow buffer
   overflow), and adds warm shadowless `3000K` interior glow inside Executive Boxes, North Atrium,
   East Glass Curtain Wall, Concourses & 1910 Tunnel (`Light_v5_Interior_Glow`).
4. Saves `.blend` and re-exports the 5 atlas-using Hub GLBs (`01`, `02`, `03`, `04`, `06`),
   leaving batched `05_roof_trusses.glb` & `00_site_context.glb` untouched.
"""

import os
import sys
import bmesh
import bpy
from mathutils import Vector

SCRIPT_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from upgrade_v4_pbr_shadows_atlas import (
    HUB_STADIUM_DIR,
    UPGRADE_V2,
    export_hub_collection,
    get_or_make_mat,
    load_packed_image,
    set_face_atlas_uvs,
)

ATLAS_PATH = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\textures\v4\old_trafford_signage_atlas_2k.png"


def refresh_atlas_in_materials():
    assert os.path.exists(ATLAS_PATH), f"Missing atlas: {ATLAS_PATH}"
    img_atlas = load_packed_image(ATLAS_PATH, "sRGB")
    mat_names = (
        "MAT_Sign_Block_LED",
        "MAT_Sign_Exit_Green",
        "MAT_LED_Ribbon_Red",
        "MAT_Atlas_1910_Plaque",
        "MAT_Atlas_Fascia_Sign",
    )
    for mname in mat_names:
        mat = get_or_make_mat(mname)
        if mat.node_tree:
            for nd in mat.node_tree.nodes:
                if nd.type == "TEX_IMAGE":
                    nd.image = img_atlas
    print(f"RELOADED & PACKED 2K Atlas into {len(mat_names)} materials ({os.path.getsize(ATLAS_PATH)/1024.0:.1f} KB)")


def add_concourse_exit_lightbox():
    """Adds a clean double-sided illuminated `EXIT >>` lightbox at North Tier-1 Concourse next to BLOCK N1402."""
    col = bpy.data.collections["02_North_Stand"]
    old = bpy.data.objects.get("North_Concourse_Exit_Sign_Atlas")
    if old:
        od = old.data
        bpy.data.objects.remove(old, do_unlink=True)
        if od and od.users == 0:
            bpy.data.meshes.remove(od)

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    cx, cy, cz = -12.15, 52.85, 5.55
    hw, hh, hd = 0.78, 0.19, 0.06
    z_ceil = 6.45

    def add_box(x0, x1, y0, y1, z0, z1, mat_idx):
        vs = [
            bm.verts.new((x0, y0, z0)), bm.verts.new((x1, y0, z0)), bm.verts.new((x1, y1, z0)), bm.verts.new((x0, y1, z0)),
            bm.verts.new((x0, y0, z1)), bm.verts.new((x1, y0, z1)), bm.verts.new((x1, y1, z1)), bm.verts.new((x0, y1, z1)),
        ]
        quads = [
            (vs[0], vs[3], vs[2], vs[1]), (vs[4], vs[5], vs[6], vs[7]),
            (vs[0], vs[1], vs[5], vs[4]), (vs[2], vs[3], vs[7], vs[6]),
            (vs[3], vs[0], vs[4], vs[7]), (vs[1], vs[2], vs[6], vs[5]),
        ]
        for q in quads:
            f = bm.faces.new(q)
            f.material_index = mat_idx

    # Slot 0: Dark Steel housing & rods, Slot 1: Glowing EXIT atlas face
    add_box(cx - hw, cx + hw, cy - hd, cy + hd, cz - hh, cz + hh, 0)
    for rx in (cx - hw * 0.72, cx + hw * 0.72):
        add_box(rx - 0.016, rx + 0.016, cy - 0.016, cy + 0.016, cz + hh, z_ceil, 0)

    # Front (+Y, facing concourse camera at Y=58.8) & Back (-Y) glowing `EXIT >>` faces mapped to Band 3R
    for sy in (-1.0, 1.0):
        fy = cy + sy * (hd + 0.008)
        if sy > 0:
            vs = [
                bm.verts.new((cx + hw - 0.04, fy, cz - hh + 0.03)),
                bm.verts.new((cx - hw + 0.04, fy, cz - hh + 0.03)),
                bm.verts.new((cx - hw + 0.04, fy, cz + hh - 0.03)),
                bm.verts.new((cx + hw - 0.04, fy, cz + hh - 0.03)),
            ]
        else:
            vs = [
                bm.verts.new((cx - hw + 0.04, fy, cz - hh + 0.03)),
                bm.verts.new((cx + hw - 0.04, fy, cz - hh + 0.03)),
                bm.verts.new((cx + hw - 0.04, fy, cz + hh - 0.03)),
                bm.verts.new((cx - hw + 0.04, fy, cz + hh - 0.03)),
            ]
        f = bm.faces.new(vs)
        f.material_index = 1

    bm.normal_update()
    for f in bm.faces:
        if f.material_index == 1:
            set_face_atlas_uvs(bm, f, uv_layer, 0.506, 0.994, 0.758, 0.992)

    me = bpy.data.meshes.new("North_Concourse_Exit_Sign_Atlas_Mesh")
    me.materials.append(get_or_make_mat("MAT_Dark_Steel"))
    me.materials.append(get_or_make_mat("MAT_Sign_Exit_Green"))
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("North_Concourse_Exit_Sign_Atlas", me)
    col.objects.link(obj)


def add_ne_corner_ferguson_fascia():
    """Mounts a curved `SIR ALEX FERGUSON STAND` signboard flush on the NE red brick cornice for Shot 1."""
    col = bpy.data.collections["04_West_East_Stands"]
    old = bpy.data.objects.get("NE_Corner_Ferguson_Sign_Atlas")
    if old:
        od = old.data
        bpy.data.objects.remove(old, do_unlink=True)
        if od and od.users == 0:
            bpy.data.meshes.remove(od)

    # Exact outer arc vertices of Quadrant_NW_NE_Enclosure at Z=21m, offset outward +0.18m radially
    raw_arc = [
        (87.81, 44.72),
        (87.25, 49.39),
        (86.32, 53.94),
        (85.03, 58.31),
        (83.40, 62.45),
        (81.45, 66.31),
    ]
    pivot = Vector((64.5, 40.0, 0.0))
    arc_pts = []
    for px, py in raw_arc:
        v = Vector((px, py, 0.0))
        rad = (v - pivot).normalized()
        vp = v + rad * 0.20
        arc_pts.append((vp.x, vp.y))

    arc_lens = [0.0]
    for i in range(1, len(arc_pts)):
        d = (Vector((arc_pts[i][0], arc_pts[i][1])) - Vector((arc_pts[i - 1][0], arc_pts[i - 1][1]))).length
        arc_lens.append(arc_lens[-1] + d)
    tot_len = arc_lens[-1]

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    z0, z1 = 18.0, 20.85
    u0, u1 = 0.006, 0.494
    v0, v1 = 0.008, 0.242

    bot_vs = [bm.verts.new((px, py, z0)) for px, py in arc_pts]
    top_vs = [bm.verts.new((px, py, z1)) for px, py in arc_pts]
    for i in range(len(arc_pts) - 1):
        # Outward face pointing NE toward plaza camera
        f = bm.faces.new((bot_vs[i], bot_vs[i + 1], top_vs[i + 1], top_vs[i]))
        ua = u0 + (arc_lens[i] / tot_len) * (u1 - u0)
        ub = u0 + (arc_lens[i + 1] / tot_len) * (u1 - u0)
        for loop, uv_val in zip(f.loops, ((ua, v0), (ub, v0), (ub, v1), (ua, v1))):
            loop[uv_layer].uv = uv_val

    bm.normal_update()
    me = bpy.data.meshes.new("NE_Corner_Ferguson_Sign_Atlas_Mesh")
    me.materials.append(get_or_make_mat("MAT_Atlas_Fascia_Sign"))
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("NE_Corner_Ferguson_Sign_Atlas", me)
    col.objects.link(obj)


def setup_v5_matchday_lighting():
    """Configures Nishita (MULTIPLE_SCATTERING) Manchester sky, 9 shadow lights, and warm interior glow."""
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"

    # 1. Realistic Manchester Overcast / Matchday Nishita Sky World
    w = scene.world or bpy.data.worlds.new("OldTraffordSky")
    scene.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = False
    sky.sun_elevation = 0.52
    sky.sun_rotation = 0.72
    sky.air_density = 1.65
    bg.inputs["Strength"].default_value = 0.48
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # 2. Keep exact 9 shadow-casting lights (8 roof SPOT + 1 SUN) & EEVEE pool settings
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data:
            o.data.use_shadow = False

    for fname in (
        "LIGHT_floodlight_NW", "LIGHT_floodlight_NE", "LIGHT_floodlight_SW", "LIGHT_floodlight_SE",
        "LIGHT_floodlight_North_W", "LIGHT_floodlight_North_E", "LIGHT_floodlight_South_W", "LIGHT_floodlight_South_E",
    ):
        lo = bpy.data.objects.get(fname)
        if lo and lo.data:
            lo.data.use_shadow = True
            lo.data.shadow_maximum_resolution = 0.12

    sun = bpy.data.objects.get("SUN_Overcast_Matchday")
    if sun and sun.data:
        sun.data.use_shadow = True
        sun.data.energy = 3.2
        sun.data.angle = 0.10
        sun.data.color = (1.0, 0.98, 0.95)
        sun.data.shadow_maximum_resolution = 0.15
        sun.rotation_euler = (0.56, 0.20, 0.50)

    if hasattr(scene.eevee, "shadow_pool_size"):
        scene.eevee.shadow_pool_size = "1024"
    if hasattr(scene.eevee, "shadow_resolution_scale"):
        scene.eevee.shadow_resolution_scale = 0.65

    # 3. Dedicated shadowless warm 3000K interior glow (Executive Boxes, Atrium, Curtain Wall, Concourses, 1910 Tunnel)
    gcol = bpy.data.collections.get("Light_v5_Interior_Glow")
    if gcol is None:
        gcol = bpy.data.collections.new("Light_v5_Interior_Glow")
        scene.collection.children.link(gcol)
    else:
        for o in list(gcol.objects):
            ld = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if ld and ld.users == 0:
                bpy.data.lights.remove(ld)

    glow_specs = [
        # Warm Executive Box interior glow behind North Tier 1-2 glazing
        ("V5_Glow_ExecBox_W2", (-42.0, 54.0, 12.8), 1400.0, 8.0, (1.0, 0.84, 0.64), (0.0, -1.0, 0.0)),
        ("V5_Glow_ExecBox_W1", (-14.0, 54.0, 12.8), 1400.0, 8.0, (1.0, 0.84, 0.64), (0.0, -1.0, 0.0)),
        ("V5_Glow_ExecBox_E1", (14.0, 54.0, 12.8), 1400.0, 8.0, (1.0, 0.84, 0.64), (0.0, -1.0, 0.0)),
        ("V5_Glow_ExecBox_E2", (42.0, 54.0, 12.8), 1400.0, 8.0, (1.0, 0.84, 0.64), (0.0, -1.0, 0.0)),
        # Warm North Atrium & East Glass Curtain Wall architectural interior glow
        ("V5_Glow_NorthAtrium_W", (-22.0, 77.5, 13.5), 2200.0, 9.0, (1.0, 0.86, 0.68), (0.0, 1.0, -0.15)),
        ("V5_Glow_NorthAtrium_E", (22.0, 77.5, 13.5), 2200.0, 9.0, (1.0, 0.86, 0.68), (0.0, 1.0, -0.15)),
        ("V5_Glow_EastCurtain_S", (88.5, -14.0, 14.0), 2600.0, 10.0, (1.0, 0.86, 0.68), (1.0, 0.0, -0.1)),
        ("V5_Glow_EastCurtain_N", (88.5, 14.0, 14.0), 2600.0, 10.0, (1.0, 0.86, 0.68), (1.0, 0.0, -0.1)),
        # Concourse & 1910 Tunnel soft architectural fill (zero shadows)
        ("V5_Glow_Concourse_Main", (-14.8, 55.4, 5.20), 1050.0, 4.5, (1.0, 0.94, 0.86), (0.0, 0.0, -1.0)),
        ("V5_Glow_Concourse_Vom", (-15.0, 50.0, 5.10), 620.0, 4.0, (1.0, 0.95, 0.88), (0.0, 0.0, -1.0)),
        ("V5_Glow_1910_Tunnel", (-1.0, -33.5, 3.60), 420.0, 4.0, (1.0, 0.92, 0.82), (0.0, -1.0, -0.2)),
    ]
    for gname, pos, energy, size, col_rgb, dir_v in glow_specs:
        ld = bpy.data.lights.new(name=gname, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = col_rgb
        ld.use_shadow = False
        lo = bpy.data.objects.new(name=gname, object_data=ld)
        lo.location = pos
        lo.rotation_euler = Vector(dir_v).normalized().to_track_quat("-Z", "Y").to_euler()
        gcol.objects.link(lo)

    shadow_casters = [o.name for o in bpy.data.objects if o.type == "LIGHT" and o.data and o.data.use_shadow]
    print(f"V5 LIGHTING CONFIGURED: Nishita sky + {len(shadow_casters)} shadow casters + {len(glow_specs)} warm glow lights")
    assert len(shadow_casters) == 9


def main():
    if os.path.normcase(os.path.normpath(bpy.data.filepath or "")) != os.path.normcase(os.path.normpath(UPGRADE_V2)):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    refresh_atlas_in_materials()
    add_concourse_exit_lightbox()
    add_ne_corner_ferguson_fascia()
    setup_v5_matchday_lighting()

    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=UPGRADE_V2)
    print(f"SAVED {UPGRADE_V2}")

    # Re-export the 5 Hub GLBs referencing the upgraded anti-aliased 2K atlas
    for cname, fname, is_inst in (
        ("01_Pitch", "01_pitch.glb", False),
        ("02_North_Stand", "02_north_stand.glb", True),
        ("03_South_Stand", "03_south_stand.glb", True),
        ("04_West_East_Stands", "04_west_east_stands.glb", True),
        ("06_Exterior_Plaza", "06_exterior_plaza.glb", False),
    ):
        export_hub_collection(cname, os.path.join(HUB_STADIUM_DIR, fname), instanced=is_inst)

    print("V5 LIGHTING & ANTI-ALIASED 2K ATLAS EXPORT COMPLETE!")


if __name__ == "__main__":
    main()
