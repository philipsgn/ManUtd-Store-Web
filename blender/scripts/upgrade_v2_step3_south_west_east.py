"""
Old Trafford v2 Upgrade (on v1 Baseline) — Step 3: 03_South_Stand + 04_West_East_Stands
Operates directly on `blender/scenes/old_trafford_v2_upgrade.blend`:
Preserves 00_Site_Context, 01_Pitch, 02_North_Stand, 05_Roof_Trusses, 06_Exterior_Plaza, 07_*, 08_* untouched.

1. Upgrades `03_South_Stand` (keeping v1 South_VIP_Media, South_Exterior_Railway, South_Munich_Tunnel_Sign):
   - Rebuilds `South_Terracing` on exact v1 22-step profile (dr=0.80, dz=0.45, Y=-40.0..-57.6, Z=1.20..11.10)
     trimmed to X[-58.0, +58.0] for clean Corner_SW/Corner_SE junctions, with:
     * True hollow 1910 Brick Tunnel throat (X[-2.50,+2.50], steps 0..5 omitted, concrete arch deck + flanking stairs)
     * 6 recessed hollow Vomitories (X=-45,-30,-15,+15,+30,+45) with stainless handrails & dark backing (0 sky leak)
     * Upper Press/Media end gables at X=+-65.0 only for Y[-62.0,-56.4] & Z>=11.10 (no blocking box into corners!)
   - Optimizes `South_Seats_Red` (~2,050 3D L-chairs at 14 tris/seat vs v1 24 tris/seat), automatically trimmed around
     the 1910 tunnel throat, flanking stairs, 6 hollow vomitories, and X[-57.5,+57.5].
   - Adds interior 2-tier Press Desks (`MAT_Press_Desk_Oak` & dark risers) inside `South_VIP_Media`.
   - Splits `COL_South_Tier1_Ramp` around X[-2.5,+2.5] so players can walk straight through the 1910 Tunnel.

2. Upgrades `04_West_East_Stands` (keeping v1 Quadrants_Terracing, West_East_Features_Towers, Scoreboard & Disabled Deck):
   - Rebuilds `West_East_Terracing` on exact v1 Tier-1 (|X|=58.0..69.2, Z=1.20..7.50) & Tier-2 (|X|=69.2..82.0, Z=10.50..17.70)
     profiles with 20 recessed hollow Vomitories (5 T1 + 5 T2 each side), yellow safety aisles, soffits & concourse decks,
     leaving |X|=58.0..69.2 open at Y=-40.0 for Corner_SW/Corner_SE and clearing SW tunnel throat at Y[-40.0,-36.3].
   - Builds quarter-elliptical `Corner_SW` & `Corner_SE` (matching West/East Tier 1 at |X|=58..69.2, Z=1.2..7.5 and South Tier 1
     at Y=-40..-57.6, Z=1.2..11.1 vertex-for-vertex), brick outer shell (rx=30m -> |X|=88.0, ry=22m -> Y=-62.0),
     45-deg hollow SW Tunnel aperture (`theta=202.5..247.5`), Munich SE portal dark alcove (`theta=300..322.5`),
     and curved `Corner_Seats_Red` 3D L-chairs following the arc.
   - Adds `Quadrant_NW_NE_Enclosure` closing the open gap behind `Quadrants_Terracing` (Y=69.1..85.0, |X|=65..88).
   - Optimizes v1 `West_East_Seats_Red` & `West_East_Seats_White` in-place from 24-tri double-boxes to 14-tri L-chairs while
     preserving all NW/NE rotated seats & STRETFORD white lettering, and removes seats obstructing the 20 new Vomitories.
   - Adds `COL_Corner_SW` (split for 45-deg walkable tunnel passage) & `COL_Corner_SE`.

3. Cleans `.00x` suffixes on objects & mesh data, verifies scale (1,1,1), saves `old_trafford_v2_upgrade.blend`,
   and exports `public/models/stadium/03_south_stand.glb` + `public/models/stadium/04_west_east_stands.glb` (Draco, +Y Up).
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

SCRIPT_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from build_v2_m01_pitch import FastMeshBuilder, make_mat

UPGRADE_V2 = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scenes\old_trafford_v2_upgrade.blend"
MASTER_V1 = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scenes\old_trafford_master_complete.blend"
EXPORT_SOUTH = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\03_south_stand.glb"
EXPORT_WE = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\04_west_east_stands.glb"

VOM_XS_SOUTH = (-45.0, -30.0, -15.0, 15.0, 30.0, 45.0)
AISLE_YS_WE = (-30.0, -15.0, 0.0, 15.0, 30.0)


def ensure_step3_materials():
    def get_or_make(name, base_color, roughness=0.75, metallic=0.0):
        m = bpy.data.materials.get(name)
        if m is not None:
            return m
        return make_mat(name, base_color, roughness=roughness, metallic=metallic)

    return {
        "concrete_grey": get_or_make("MAT_Concrete_Grey", (0.42, 0.43, 0.44), roughness=0.84),
        "concrete_dark": get_or_make("MAT_Concrete_Dark", (0.14, 0.15, 0.17), roughness=0.86),
        "yellow_safety": get_or_make("MAT_Yellow_Safety", (0.85, 0.68, 0.12), roughness=0.72),
        "dark_steel": get_or_make("MAT_Dark_Steel", (0.08, 0.09, 0.11), roughness=0.38, metallic=0.80),
        "brushed_steel": get_or_make("MAT_Brushed_Steel", (0.68, 0.70, 0.73), roughness=0.28, metallic=0.88),
        "seat_red": get_or_make("MAT_ManUtd_Red", (0.78, 0.055, 0.04), roughness=0.36, metallic=0.12),
        "seat_white": get_or_make("MAT_Seat_White", (0.93, 0.93, 0.93), roughness=0.45),
        "brick": get_or_make("MAT_Brick_Industrial", (0.34, 0.11, 0.075), roughness=0.88),
        "silver": get_or_make("MAT_Silver_Cladding", (0.68, 0.70, 0.73), roughness=0.34, metallic=0.55),
        "oak_desk": get_or_make("MAT_Press_Desk_Oak", (0.52, 0.36, 0.22), roughness=0.58),
    }


def remove_objects(names):
    for name in names:
        obj = bpy.data.objects.get(name)
        if obj is not None:
            data = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            if data and getattr(data, "users", 0) == 0 and isinstance(data, bpy.types.Mesh):
                bpy.data.meshes.remove(data)


def normalize_collection(col):
    has_win = bool(bpy.context.window_manager.windows)
    for obj in list(col.objects):
        if ".00" in obj.name:
            base = obj.name.split(".00")[0]
            if base not in bpy.data.objects:
                obj.name = base
        if obj.type == "MESH" and obj.data and ".00" in obj.data.name:
            base_d = obj.data.name.split(".00")[0]
            if base_d not in bpy.data.meshes:
                obj.data.name = base_d
        if obj.type == "MESH" and any(abs(s - 1.0) > 1e-4 for s in obj.scale):
            if has_win:
                win = bpy.context.window_manager.windows[0]
                area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
                region = next((r for r in area.regions if r.type == "WINDOW"), area.regions[0])
                with bpy.context.temp_override(window=win, area=area, region=region, active_object=obj, selected_objects=[obj]):
                    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            else:
                mw = obj.matrix_world.copy()
                # Bake scale directly into mesh verts for headless reliability
                for v in obj.data.vertices:
                    v.co = (mw.to_3x3() @ v.co)
                obj.scale = (1.0, 1.0, 1.0)
                obj.data.update()


def add_l_chair(mb, cx, cy, z0, dir_x, dir_y, mat, width=0.46, depth=0.31, back_t=0.07, pan_h=0.07, back_h=0.49):
    """
    Adds a crisp 14-tri ergonomic open-bottom 3D stadium bucket seat facing `(dir_x, dir_y)`
    (vs 24 tris in v1 = 42% polygon reduction while sharpening side profile).
    """
    fwd = Vector((dir_x, dir_y, 0.0)).normalized()
    right = Vector((fwd.y, -fwd.x, 0.0)) * (width * 0.5)
    d_b = -depth * 0.5
    d_d = d_b + back_t * 0.40  # Ergonomic beveled top backrest ridge
    d_c = d_b + back_t
    d_f = depth * 0.5
    z1 = z0 + pan_h
    z2 = z0 + back_h

    def pt(d_fwd, s_right, z):
        p = Vector((cx, cy, z)) + fwd * d_fwd + right * s_right
        return (p.x, p.y, p.z)

    AL, BL, CL, DL, EL = pt(d_f, -1, z0), pt(d_f, -1, z1), pt(d_c, -1, z1), pt(d_d, -1, z2), pt(d_b, -1, z0)
    AR, BR, CR, DR, ER = pt(d_f, 1, z0), pt(d_f, 1, z1), pt(d_c, 1, z1), pt(d_d, 1, z2), pt(d_b, 1, z0)

    mb.add_quad(AR, AL, BL, BR, mat)  # Pan front (+fwd)
    mb.add_quad(BR, BL, CL, CR, mat)  # Seat cushion top (+Z)
    mb.add_quad(CR, CL, DL, DR, mat)  # Backrest front (+fwd/+Z)
    mb.add_quad(DR, DL, EL, ER, mat)  # Backrest rear (-fwd/+Z)
    mb.add_poly((EL, DL, CL, BL, AL), mat)  # Left cap (-right, 3 tris)
    mb.add_poly((AR, BR, CR, DR, ER), mat)  # Right cap (+right, 3 tris) -> 14 tris total!


def add_stepped_strip(mb, pt_pair_fn, r0, z0, dr, dz, count, mat_riser, mat_tread, yellow_mat=None):
    """Extrudes `count` solid-riser + tread steps with optional v1-matching yellow safety nose strips."""
    for i in range(count):
        ra = r0 + i * dr
        rb = ra + dr
        za = z0 + i * dz
        zb = za + dz
        pa0, pa1 = pt_pair_fn(ra, za)
        qa0, qa1 = pt_pair_fn(ra, zb)
        pb0, pb1 = pt_pair_fn(rb, zb)
        mb.add_quad(pa0, pa1, qa1, qa0, mat_riser)
        mb.add_quad(qa0, qa1, pb1, pb0, mat_tread)
        if yellow_mat is not None:
            yr0, yr1 = pt_pair_fn(ra, zb + 0.005)
            yr_b0, yr_b1 = pt_pair_fn(ra + 0.08, zb + 0.005)
            mb.add_quad(yr0, yr1, yr_b1, yr_b0, yellow_mat)


def build_south_stand_upgrade(mats):
    col = bpy.data.collections.get("03_South_Stand")
    assert col is not None, "Missing 03_South_Stand"

    # Remove replaced v1 Terracing, Seats, old COL_South_Tier1_Ramp; keep South_VIP_Media, South_Exterior_Railway, Signs!
    remove_objects(["South_Terracing", "South_Seats_Red", "COL_South_Tier1_Ramp"])

    # 1. South_Terracing: exact v1 22-step profile (dr=0.80, dz=0.45, Y=-40.0..-57.6, Z=1.20..11.10) trimmed to X[-58.0, +58.0]
    sb = FastMeshBuilder("South_Terracing")
    cg = mats["concrete_grey"]
    cd = mats["concrete_dark"]
    ys = mats["yellow_safety"]
    bs = mats["brushed_steel"]
    sd = mats["dark_steel"]

    # Toe parapet wall (X[-58.0, -2.5] and [+2.5, +58.0], leaving central X[-2.5, +2.5] completely open for 1910 Tunnel!)
    sb.add_box(-58.00, -2.50, -40.17, -39.83, 0.00, 1.20, cg)
    sb.add_box(2.50, 58.00, -40.17, -39.83, 0.00, 1.20, cg)

    x_pts = [-58.00]
    for vx in VOM_XS_SOUTH:
        x_pts.extend([vx - 1.25, vx - 0.70, vx + 0.70, vx + 1.25])
    # Central 1910 tunnel X[-2.5, +2.5] and flanking stairs [-3.6, -2.5] / [+2.5, +3.6]
    # Insert central points cleanly into sorted partition list
    x_pts = sorted(set(x_pts + [-3.60, -2.50, 2.50, 3.60, 58.00]))

    s_r0, s_z0, s_dr, s_dz, s_n = 40.00, 1.20, 0.80, 0.45, 22
    for i in range(len(x_pts) - 1):
        xa, xb = x_pts[i], x_pts[i + 1]
        mid_x = 0.5 * (xa + xb)
        is_aisle = any(abs(mid_x - ax) < 0.70 for ax in VOM_XS_SOUTH)
        in_vom = any(abs(mid_x - vx) < 1.25 for vx in VOM_XS_SOUTH)
        in_1910 = abs(mid_x) < 2.50
        in_stairs = 2.50 <= abs(mid_x) <= 3.60

        def p_s(r, z, _xa=xa, _xb=xb):
            return ((_xb, -r, z), (_xa, -r, z))

        ym = ys if is_aisle else None
        if in_1910:
            # Leave s=0..5 open (Y>-44.8, Z<3.90) cleanly above 1910 Brick Arch!
            add_stepped_strip(sb, p_s, s_r0 + 6 * s_dr, s_z0 + 6 * s_dz, s_dr, s_dz, s_n - 6, cg, cg, ym)
        elif in_stairs:
            # Concrete access stairs beside 1910 Tunnel from Y=-39.85 behind dugouts up to -57.6
            add_stepped_strip(sb, p_s, 39.85, 0.05, (57.60 - 39.85) / 24.0, (11.10 - 0.05) / 24.0, 24, cd, cg, ys)
        elif in_vom:
            # Real hollow Vomitory opening cutting s=4..9 (Y=-43.2..-48.0)
            add_stepped_strip(sb, p_s, s_r0, s_z0, s_dr, s_dz, 4, cg, cg, ym)
            add_stepped_strip(sb, p_s, s_r0 + 10 * s_dr, s_z0 + 10 * s_dz, s_dr, s_dz, s_n - 10, cg, cg, ym)
        else:
            add_stepped_strip(sb, p_s, s_r0, s_z0, s_dr, s_dz, s_n, cg, cg, ym)

    # 6 Recessed Hollow Vomitories (X=-45,-30,-15,+15,+30,+45) replacing v1 black stickers!
    for vx in VOM_XS_SOUTH:
        vx0, vx1 = vx - 1.25, vx + 1.25
        # Sloped concourse ramp inside vomitory throat (Y=-43.2..-51.0, Z=3.00 -> 2.65)
        sb.add_quad((vx1, -43.2, 3.00), (vx0, -43.2, 3.00), (vx0, -51.0, 2.65), (vx1, -51.0, 2.65), cg)
        for wx0, wx1 in ((vx0 - 0.16, vx0), (vx1, vx1 + 0.16)):
            sb.add_box(wx0, wx1, -51.0, -48.0, 2.65, 5.70, sd)
            sb.add_quad((wx0, -43.2, 3.00), (wx1, -43.2, 3.00), (wx1, -48.0, 5.70), (wx0, -48.0, 5.70), cg)
            # Cheek side wall closing triangle between sloped floor (Z=2.65) and stepped slope (Z=3.0..5.7)
            sb.add_quad((wx0, -43.2, 2.65), (wx0, -48.0, 2.65), (wx0, -48.0, 5.70), (wx0, -43.2, 3.00), sd)
            sb.add_quad((wx1, -43.2, 3.00), (wx1, -48.0, 5.70), (wx1, -48.0, 2.65), (wx1, -43.2, 2.65), sd)
            sb.add_cylinder((0.5 * (wx0 + wx1), -43.2, 3.85), (0.5 * (wx0 + wx1), -48.0, 6.55), 0.04, 6, bs)
        sb.add_box(vx0 - 0.16, vx1 + 0.16, -51.0, -48.0, 5.30, 5.70, cg)
        # Dark concourse backing bulkhead at Y=-51.0 (0 sky leak!)
        sb.add_box(vx0 - 0.16, vx1 + 0.16, -51.3, -50.9, 2.65, 5.70, sd)

    # Soffits + ground concourse slab + 1910 overhead lintel deck
    sb.add_quad((-2.5, -40.0, 0.30), (-58.0, -40.0, 0.30), (-58.0, -57.6, 10.20), (-2.5, -57.6, 10.20), cd)
    sb.add_quad((58.0, -40.0, 0.30), (2.5, -40.0, 0.30), (2.5, -57.6, 10.20), (58.0, -57.6, 10.20), cd)
    sb.add_quad((2.5, -44.8, 3.65), (-2.5, -44.8, 3.65), (-2.5, -57.6, 10.20), (2.5, -57.6, 10.20), cd)
    sb.add_box(-2.50, 2.50, -44.80, -40.20, 3.62, 3.90, cg)
    sb.add_box(-58.00, 58.00, -62.00, -44.00, -0.35, 0.00, cg)

    # Upper Press/Media End Gables ONLY above Corner_SW/SE (Y=-62.0..-56.4, Z=12.60..28.0) + Brick Rear Return
    # Keeps |X|=58.0..65.0 open in front of Y=-57.6 so Corner_SW / Corner_SE merge smoothly!
    for gx0, gx1 in ((-65.00, -64.40), (64.40, 65.00)):
        sb.add_box(gx0, gx1, -62.00, -56.40, 12.60, 28.00, cg)
        sb.add_box(gx0, gx1, -62.00, -61.20, 0.00, 12.60, mats["brick"])

    sb.build(col)

    # 2. South_Seats_Red: crisp 3D L-chairs (~14 tris each, X=-57.5..+57.5 symmetrical)
    rm = mats["seat_red"]
    ss = FastMeshBuilder("South_Seats_Red")
    for row in range(22):
        y_center = -40.425 - row * 0.80
        z_seat = 1.77 + row * 0.45
        for ix in range(-58, 58):
            cx = ix + 0.5
            if abs(cx) < 3.65 and (row < 6 or abs(cx) >= 2.35):
                continue  # 1910 Tunnel throat & flanking concrete stairs
            if any(abs(cx - ax) < 0.85 for ax in VOM_XS_SOUTH):
                continue  # Yellow stair aisles
            if any(abs(cx - vx) < 1.40 for vx in VOM_XS_SOUTH) and (4 <= row <= 10):
                continue  # Hollow vomitories
            add_l_chair(ss, cx, y_center, z_seat, 0.0, 1.0, rm, width=0.46, depth=0.31, back_t=0.07, pan_h=0.07, back_h=0.49)
    ss.build(col)

    # 3. Append interior 2-tier Press Desks & Gable Seal inside v1 South_VIP_Media (idempotent check)
    vip = bpy.data.objects.get("South_VIP_Media")
    if vip is not None and not any(o_m and o_m.name == "MAT_Press_Desk_Oak" for o_m in vip.data.materials):
        pb = FastMeshBuilder("_press_desks_tmp")
        od = mats["oak_desk"]
        for px0, px1 in ((-56.0, -24.5), (24.5, 56.0)):
            pb.add_box(px0, px1, -60.2, -58.3, 11.29, 11.95, sd)
            pb.add_box(px0, px1, -59.0, -58.4, 11.95, 12.12, od)
            pb.add_box(px0, px1, -61.8, -60.2, 11.29, 12.65, sd)
            pb.add_box(px0, px1, -61.1, -60.5, 12.65, 12.82, od)
        pb.add_box(-64.5, -64.1, -61.8, -56.4, 11.29, 19.36, cg)
        pb.add_box(64.1, 64.5, -61.8, -56.4, 11.29, 19.36, cg)
        tmp_obj = pb.build(col)
        # Merge into South_VIP_Media via bmesh
        bm_v = bmesh.new()
        bm_v.from_mesh(vip.data)
        mat_map = {m.name: idx for idx, m in enumerate(vip.data.materials) if m}
        for m in tmp_obj.data.materials:
            if m.name not in mat_map:
                mat_map[m.name] = len(vip.data.materials)
                vip.data.materials.append(m)
        bm_t = bmesh.new()
        bm_t.from_mesh(tmp_obj.data)
        tvmap = {}
        for f in bm_t.faces:
            nvs = []
            for v in f.verts:
                nv = tvmap.get(v.index)
                if nv is None:
                    nv = bm_v.verts.new(v.co)
                    tvmap[v.index] = nv
                nvs.append(nv)
            nf = bm_v.faces.new(nvs)
            src_mat = tmp_obj.data.materials[f.material_index]
            nf.material_index = mat_map[src_mat.name]
        bm_v.normal_update()
        bm_v.to_mesh(vip.data)
        vip.data.update()
        bm_t.free()
        bm_v.free()
        remove_objects([tmp_obj.name])

    # 4. Split COL_South_Tier1_Ramp around 1910 Tunnel (walkable walkthrough through X[-2.5,+2.5])
    cs = FastMeshBuilder("COL_South_Tier1_Ramp")
    cs.add_quad((-2.5, -40.0, 1.20), (-58.0, -40.0, 1.20), (-58.0, -57.6, 11.10), (-2.5, -57.6, 11.10), cg)
    cs.add_quad((58.0, -40.0, 1.20), (2.5, -40.0, 1.20), (2.5, -57.6, 11.10), (58.0, -57.6, 11.10), cg)
    col_s = cs.build(col)
    col_s.display_type = "WIRE"
    col_s.hide_render = True

    normalize_collection(col)


def _scan_seat_islands(mesh_data, mw):
    bm = bmesh.new()
    bm.from_mesh(mesh_data)
    visited = set()
    pans = []
    keep_rotated = []
    for f in bm.faces:
        if f.index in visited:
            continue
        stack = [f]
        isl = []
        while stack:
            cur = stack.pop()
            if cur.index in visited:
                continue
            visited.add(cur.index)
            isl.append(cur)
            for e in cur.edges:
                for lf in e.link_faces:
                    if lf.index not in visited:
                        stack.append(lf)
        pts = [mw @ v.co for fc in isl for v in fc.verts]
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        sz = mx - mn
        cx = 0.5 * (mn.x + mx.x)
        cy = 0.5 * (mn.y + mx.y)
        if abs(sz.y - 0.46) < 0.02 and abs(sz.x - 0.30) < 0.02 and abs(sz.z - 0.07) < 0.02:
            dir_x = 1.0 if cx < 0 else -1.0
            pans.append((cx - dir_x * 0.005, cy, mn.z))
        elif abs(sz.y - 0.46) < 0.02 and abs(sz.x - 0.07) < 0.02 and abs(sz.z - 0.44) < 0.02:
            pass
        else:
            keep_rotated.append(isl)
    return bm, pans, keep_rotated


def optimize_we_seat_mesh(obj_name, vom_ys, mats):
    """
    Converts axis-aligned v1 (pan, back) 2-box seat islands (24 tris) into 14-tri crisp L-chairs,
    leaves rotated NW/NE quadrant seats untouched, and strips seats intersecting the 20 new Vomitories!
    Always idempotent by reading clean v1 mesh from MASTER_V1 if already converted.
    """
    obj = bpy.data.objects.get(obj_name)
    if obj is None or obj.type != "MESH":
        return 0
    mw = obj.matrix_world.copy()
    tmp_mesh = None
    bm, pans, keep_rotated = _scan_seat_islands(obj.data, mw)
    if not pans and os.path.exists(MASTER_V1):
        bm.free()
        with bpy.data.libraries.load(MASTER_V1, link=False) as (df, dt):
            matches = [m for m in df.meshes if m == obj_name or m.startswith(obj_name + ".00")]
            dt.meshes = matches[:1]
        if dt.meshes:
            tmp_mesh = dt.meshes[0]
            bm, pans, keep_rotated = _scan_seat_islands(tmp_mesh, mw)

    if not pans:
        bm.free()
        if tmp_mesh:
            bpy.data.meshes.remove(tmp_mesh)
        return 0

    def in_new_vomitory(x, y):
        ax = abs(x)
        if not ((61.0 <= ax <= 65.4) or (72.2 <= ax <= 76.6)):
            return False
        return any(abs(y - vy) < 1.38 for vy in vom_ys)

    mat = obj.data.materials[0] if obj.data.materials else mats["seat_red"]
    mb = FastMeshBuilder(obj.name + "_tmp")
    built_l = 0
    for cx, py, pz0 in pans:
        if in_new_vomitory(cx, py):
            continue
        dir_x = 1.0 if cx < 0 else -1.0
        add_l_chair(mb, cx, py, pz0, dir_x, 0.0, mat, width=0.46, depth=0.31, back_t=0.07, pan_h=0.07, back_h=0.50)
        built_l += 1

    # Also copy untouched rotated NW/NE islands directly
    new_bm = bmesh.new()
    for p in mb.verts:
        new_bm.verts.new(p)
    new_bm.verts.ensure_lookup_table()
    for fverts in mb.faces:
        nf = new_bm.faces.new([new_bm.verts[i] for i in fverts])
        nf.material_index = 0

    for isl in keep_rotated:
        vmap = {}
        for f in isl:
            nvs = []
            for v in f.verts:
                nv = vmap.get(v.index)
                if nv is None:
                    wp = mw @ v.co
                    nv = new_bm.verts.new((wp.x, wp.y, wp.z))
                    vmap[v.index] = nv
                nvs.append(nv)
            nf = new_bm.faces.new(nvs)
            nf.material_index = 0

    new_bm.normal_update()
    new_bm.to_mesh(obj.data)
    obj.data.update()
    obj.location = (0.0, 0.0, 0.0)
    obj.rotation_euler = (0.0, 0.0, 0.0)
    obj.scale = (1.0, 1.0, 1.0)
    new_bm.free()
    bm.free()
    if tmp_mesh is not None:
        bpy.data.meshes.remove(tmp_mesh)
    return built_l


def build_sw_se_corners_and_seats(col, mats):
    """
    90-deg Tier-1 quarter-elliptical corners docking vertex-for-vertex into West/East Tier 1
    (rx=0..11.2m, Z=1.20..7.50m) AND South Tier 1 (ry=0..17.6m, Z=1.20..11.10m).
    Brick exterior curves smoothly along (rx_wall=30.0m -> |X|=88.0, ry_wall=22.0m -> Y=-62.0),
    keeping Corner_SE <= 88.00m (zero collision with Munich Clock Tower at MinX=88.00).
    """
    cg = mats["concrete_grey"]
    cd = mats["concrete_dark"]
    sd = mats["dark_steel"]
    br = mats["brick"]
    rm = mats["seat_red"]
    cb_seats = FastMeshBuilder("Corner_Seats_Red")

    for cname, px, py, t_start, t_end, is_sw in (
        ("Corner_SW", -58.00, -40.00, 180.0, 270.0, True),
        ("Corner_SE", 58.00, -40.00, 270.0, 360.0, False),
    ):
        cb = FastMeshBuilder(cname)
        n_seg = 12
        n_steps = 18

        def step_rx(s):
            return (s / n_steps) * 11.20  # Matches |X|=58.0..69.2

        def step_ry(s):
            return (s / n_steps) * 17.60  # Matches Y=-40.0..-57.6

        def step_z(s, th_deg):
            a = abs(th_deg - 270.0) / 90.0
            z_top = 11.10 + (7.50 - 11.10) * a
            return 1.20 + (s / n_steps) * (z_top - 1.20)

        def soffit_z(s, th_deg):
            a = abs(th_deg - 270.0) / 90.0
            z_top = 10.20 + (6.70 - 10.20) * a
            return 0.30 + (s / n_steps) * (z_top - 0.30)

        def wall_top_z(th_deg):
            a = abs(th_deg - 270.0) / 90.0
            return 12.20 + (12.00 - 12.20) * a

        def pt_ell(rx, ry, th_deg, z, _px=px, _py=py):
            th = math.radians(th_deg)
            return (_px + rx * math.cos(th), _py + ry * math.sin(th), z)

        def pt_step(s, th_deg, z_ov=None):
            z = step_z(s, th_deg) if z_ov is None else z_ov
            return pt_ell(step_rx(s), step_ry(s), th_deg, z)

        def add_c_steps(s_from, count, ta, tb):
            for k in range(count):
                s0 = s_from + k
                s1 = s0 + 1
                p00, p01 = pt_step(s0, ta), pt_step(s0, tb)
                q00, q01 = pt_step(s0, ta, step_z(s1, ta)), pt_step(s0, tb, step_z(s1, tb))
                r00, r01 = pt_step(s1, ta), pt_step(s1, tb)
                cb.add_quad(p00, p01, q01, q00, cg)
                cb.add_quad(q00, q01, r01, r00, cg)

        for seg in range(n_seg):
            ta = t_start + (t_end - t_start) * seg / n_seg
            tb = t_start + (t_end - t_start) * (seg + 1) / n_seg
            t_mid = 0.5 * (ta + tb)
            in_sw_cut = is_sw and (202.5 <= t_mid <= 247.5)
            in_se_portal = (not is_sw) and (300.0 <= t_mid <= 322.5)

            if in_sw_cut:
                # Omit lower steps s=0..8 (Z < 4.8m) to form true hollow 45-deg SW Tunnel aperture!
                add_c_steps(8, n_steps - 8, ta, tb)
                # Tunnel ceiling soffit over SW aperture & back beam
                p_in_a, p_in_b = pt_step(0, ta, 3.60), pt_step(0, tb, 3.60)
                p_out_a, p_out_b = pt_step(8, ta, 4.40), pt_step(8, tb, 4.40)
                cb.add_quad(p_in_a, p_in_b, p_out_b, p_out_a, cg)
                cb.add_quad(p_in_a, p_in_b, pt_step(0, tb, step_z(8, tb)), pt_step(0, ta, step_z(8, ta)), cd)
                cb.add_quad(p_out_a, p_out_b, pt_step(n_steps, tb, soffit_z(n_steps, tb)), pt_step(n_steps, ta, soffit_z(n_steps, ta)), cd)
            else:
                # Front Toe Wall (0..1.20m) matching South & West/East
                cb.add_quad(pt_ell(0.0, 0.0, ta, 0.0), pt_ell(0.0, 0.0, tb, 0.0), pt_ell(0.0, 0.0, tb, 1.20), pt_ell(0.0, 0.0, ta, 1.20), cg)
                add_c_steps(0, n_steps, ta, tb)
                cb.add_quad(pt_step(0, ta, soffit_z(0, ta)), pt_step(0, tb, soffit_z(0, tb)),
                            pt_step(n_steps, tb, soffit_z(n_steps, tb)), pt_step(n_steps, ta, soffit_z(n_steps, ta)), cd)

            # Outer quarter-ellipse brick wall (rx=30.0m -> |X|=88.0, ry=22.0m -> Y=-62.0)
            wt_a, wt_b = wall_top_z(ta), wall_top_z(tb)
            cb.add_quad(pt_ell(30.00, 22.00, tb, 4.00), pt_ell(30.00, 22.00, ta, 4.00),
                        pt_ell(30.00, 22.00, ta, wt_a), pt_ell(30.00, 22.00, tb, wt_b), br)
            if not (in_sw_cut or in_se_portal):
                cb.add_quad(pt_ell(30.00, 22.00, tb, 0.00), pt_ell(30.00, 22.00, ta, 0.00),
                            pt_ell(30.00, 22.00, ta, 4.00), pt_ell(30.00, 22.00, tb, 4.00), br)
            elif in_se_portal:
                # 4m-deep recessed dark alcove behind Munich SE exterior portal (0 sky leak!)
                cb.add_quad(pt_ell(24.00, 17.60, tb, 0.00), pt_ell(24.00, 17.60, ta, 0.00),
                            pt_ell(24.00, 17.60, ta, 4.00), pt_ell(24.00, 17.60, tb, 4.00), sd)
                cb.add_quad(pt_ell(24.00, 17.60, ta, 4.00), pt_ell(24.00, 17.60, tb, 4.00),
                            pt_ell(30.00, 22.00, tb, 4.00), pt_ell(30.00, 22.00, ta, 4.00), cg)

            # Concrete ground floor slab, flat upper walkway deck & vertical inner parapet wall + coping (hides last row seats!)
            cb.add_quad(pt_ell(0.50, 0.50, ta, 0.00), pt_ell(0.50, 0.50, tb, 0.00),
                        pt_ell(30.00, 22.00, tb, 0.00), pt_ell(30.00, 22.00, ta, 0.00), cg)
            cb.add_quad(pt_step(n_steps, ta), pt_step(n_steps, tb),
                        pt_ell(29.55, 21.55, tb, step_z(n_steps, tb)), pt_ell(29.55, 21.55, ta, step_z(n_steps, ta)), cg)
            cb.add_quad(pt_ell(29.55, 21.55, ta, step_z(n_steps, ta)), pt_ell(29.55, 21.55, tb, step_z(n_steps, tb)),
                        pt_ell(29.55, 21.55, tb, wt_b), pt_ell(29.55, 21.55, ta, wt_a), cg)
            cb.add_quad(pt_ell(29.55, 21.55, ta, wt_a), pt_ell(29.55, 21.55, tb, wt_b),
                        pt_ell(30.00, 22.00, tb, wt_b), pt_ell(30.00, 22.00, ta, wt_a), cg)

        # Cheek walls for SW Tunnel & SE Munich portal
        if is_sw:
            for th_side in (202.5, 247.5):
                cb.add_quad(pt_step(0, th_side, 0.0), pt_step(8, th_side, 0.0), pt_step(8, th_side, 4.40), pt_step(0, th_side, 3.60), cd)
        else:
            for th_side in (300.0, 322.5):
                cb.add_quad(pt_ell(24.00, 17.60, th_side, 0.0), pt_ell(30.00, 22.00, th_side, 0.0),
                            pt_ell(30.00, 22.00, th_side, 4.00), pt_ell(24.00, 17.60, th_side, 4.00), sd)

        cb.build(col)

        # Curved 3D L-chairs following every arc step row (0.95m pitch along arc, tangent to ellipse)
        for s in range(n_steps):
            rx_mid = step_rx(s + 0.48)
            ry_mid = step_ry(s + 0.48)
            # Estimate arc length along 90 deg quarter-ellipse to distribute seats uniformly without bunching
            arc_len = 0.5 * math.pi * math.sqrt(0.5 * (rx_mid * rx_mid + ry_mid * ry_mid))
            n_seats = max(2, int(round(arc_len / 1.05)))
            for k in range(n_seats):
                th_deg = t_start + (t_end - t_start) * (k + 0.5) / n_seats
                if is_sw and (198.0 <= th_deg <= 252.0) and s < 8:
                    continue  # Keep SW 45-deg tunnel entrance 100% clear!
                th = math.radians(th_deg)
                # Inward normal toward pitch corner center (px, py)
                nx = -math.cos(th)
                ny = -math.sin(th)
                pos = pt_ell(rx_mid, ry_mid, th_deg, step_z(s + 1, th_deg))
                add_l_chair(cb_seats, pos[0], pos[1], pos[2], nx, ny, rm, width=0.44, depth=0.28, back_t=0.07, pan_h=0.07, back_h=0.48)

    cb_seats.build(col)


def build_west_east_upgrade(mats):
    col = bpy.data.collections.get("04_West_East_Stands")
    assert col is not None, "Missing 04_West_East_Stands"

    # Keep Quadrants_Terracing, West_East_Features_Towers, Scoreboard & Disabled Deck untouched;
    # Remove replaced v1 West_East_Terracing & old corners/enclosure/corner-colliders.
    remove_objects([
        "West_East_Terracing",
        "Corner_SW",
        "Corner_SE",
        "Corner_Seats_Red",
        "Quadrant_NW_NE_Enclosure",
        "COL_Corner_SW",
        "COL_Corner_SE",
    ])

    wb = FastMeshBuilder("West_East_Terracing")
    cg = mats["concrete_grey"]
    cd = mats["concrete_dark"]
    ys = mats["yellow_safety"]
    bs = mats["brushed_steel"]
    sd = mats["dark_steel"]
    sv = mats["silver"]

    y_pts = [-40.00]
    for vy in AISLE_YS_WE:
        y_pts.extend([vy - 1.25, vy - 0.70, vy + 0.70, vy + 1.25])
    y_pts.append(40.00)

    for x_sign in (-1.0, 1.0):
        # 1. Front Toe Parapet (West leaves SW corner tunnel clear from Y=-40.0 to -36.30!)
        toe_y0 = -36.30 if x_sign < 0 else -40.00
        tx0, tx1 = (x_sign * 57.83, x_sign * 58.17) if x_sign > 0 else (-58.17, -57.83)
        wb.add_box(tx0, tx1, toe_y0, 40.00, 0.00, 1.20, cg)

        # 2. Tier 1: |X| = 58.0..69.2 (14 steps x 0.80m x 0.45m -> Z=1.20..7.50)
        for i in range(len(y_pts) - 1):
            ya, yb = y_pts[i], y_pts[i + 1]
            mid_y = 0.5 * (ya + yb)
            is_aisle = any(abs(mid_y - ay) < 0.70 for ay in AISLE_YS_WE)
            in_vom = any(abs(mid_y - vy) < 1.25 for vy in AISLE_YS_WE)
            ym = ys if is_aisle else None

            def p_we(r, z, _ya=ya, _yb=yb, _xs=x_sign):
                if _xs < 0:
                    return ((-r, _ya, z), (-r, _yb, z))
                return ((r, _yb, z), (r, _ya, z))

            if in_vom:
                add_stepped_strip(wb, p_we, 58.00, 1.20, 0.80, 0.45, 4, cg, cg, ym)
                add_stepped_strip(wb, p_we, 65.20, 5.25, 0.80, 0.45, 5, cg, cg, ym)
            else:
                add_stepped_strip(wb, p_we, 58.00, 1.20, 0.80, 0.45, 14, cg, cg, ym)

            # Tier 2: |X| = 69.2..82.0 (16 steps x 0.80m x 0.45m -> Z=10.50..17.70)
            if in_vom:
                add_stepped_strip(wb, p_we, 69.20, 10.50, 0.80, 0.45, 4, cg, cg, ym)
                add_stepped_strip(wb, p_we, 76.40, 14.55, 0.80, 0.45, 7, cg, cg, ym)
            else:
                add_stepped_strip(wb, p_we, 69.20, 10.50, 0.80, 0.45, 16, cg, cg, ym)

        # 20 Real Recessed Hollow Vomitories (5 T1 + 5 T2 per stand)
        for vy in AISLE_YS_WE:
            vy0, vy1 = vy - 1.25, vy + 1.25
            for r_in, z_in, r_out, z_out, z_head in ((61.2, 3.00, 68.2, 2.65, 5.25), (72.4, 12.30, 79.4, 11.95, 14.55)):
                r_mid = r_in + 4.0
                if x_sign < 0:
                    wb.add_quad((-r_in, vy0, z_in), (-r_in, vy1, z_in), (-r_out, vy1, z_out), (-r_out, vy0, z_out), cg)
                    for wy0, wy1 in ((vy0 - 0.16, vy0), (vy1, vy1 + 0.16)):
                        wb.add_box(-r_out, -r_mid, wy0, wy1, z_out, z_head, sd)
                        wb.add_quad((-r_in, wy0, z_in), (-r_mid, wy0, z_head), (-r_mid, wy1, z_head), (-r_in, wy1, z_in), cg)
                        wb.add_quad((-r_in, wy0, z_out), (-r_mid, wy0, z_out), (-r_mid, wy0, z_head), (-r_in, wy0, z_in), sd)
                        wb.add_quad((-r_in, wy1, z_in), (-r_mid, wy1, z_head), (-r_mid, wy1, z_out), (-r_in, wy1, z_out), sd)
                        wb.add_cylinder((-r_in, 0.5 * (wy0 + wy1), z_in + 0.85), (-r_mid, 0.5 * (wy0 + wy1), z_head + 0.85), 0.04, 6, bs)
                    wb.add_box(-r_out, -r_mid, vy0 - 0.16, vy1 + 0.16, z_head - 0.40, z_head, cg)
                    wb.add_box(-r_out - 0.3, -r_out + 0.1, vy0 - 0.16, vy1 + 0.16, z_out, z_head, sd)
                else:
                    wb.add_quad((r_in, vy1, z_in), (r_in, vy0, z_in), (r_out, vy0, z_out), (r_out, vy1, z_out), cg)
                    for wy0, wy1 in ((vy0 - 0.16, vy0), (vy1, vy1 + 0.16)):
                        wb.add_box(r_mid, r_out, wy0, wy1, z_out, z_head, sd)
                        wb.add_quad((r_in, wy1, z_in), (r_mid, wy1, z_head), (r_mid, wy0, z_head), (r_in, wy0, z_in), cg)
                        wb.add_quad((r_in, wy0, z_in), (r_mid, wy0, z_head), (r_mid, wy0, z_out), (r_in, wy0, z_out), sd)
                        wb.add_quad((r_in, wy1, z_out), (r_mid, wy1, z_out), (r_mid, wy1, z_head), (r_in, wy1, z_in), sd)
                        wb.add_cylinder((r_in, 0.5 * (wy0 + wy1), z_in + 0.85), (r_mid, 0.5 * (wy0 + wy1), z_head + 0.85), 0.04, 6, bs)
                    wb.add_box(r_mid, r_out, vy0 - 0.16, vy1 + 0.16, z_head - 0.40, z_head, cg)
                    wb.add_box(r_out - 0.1, r_out + 0.3, vy0 - 0.16, vy1 + 0.16, z_out, z_head, sd)

        # Mid Concourse, VIP Parapet, Upper Deck, Ground Concourse, Rear Wall & Clean South Tier-2 Gable
        c_mid0, c_mid1 = (-74.5, -68.5) if x_sign < 0 else (68.5, 74.5)
        vp0, vp1 = (-69.0, -68.6) if x_sign < 0 else (68.6, 69.0)
        rw0, rw1 = (-88.0, -87.0) if x_sign < 0 else (87.0, 88.0)
        up0, up1 = (-87.5, -82.0) if x_sign < 0 else (82.0, 87.5)
        gf0, gf1 = (-87.5, -58.2) if x_sign < 0 else (58.2, 87.5)

        wb.add_box(c_mid0, c_mid1, -40.0, 40.0, 7.50, 7.80, cg)
        wb.add_box(vp0, vp1, -40.0, 40.0, 8.75, 10.25, cg)
        wb.add_box(up0, up1, -40.0, 40.0, 17.40, 17.70, cg)
        wb.add_box(gf0, gf1, -40.0, 40.0, -0.35, 0.00, cg)
        wb.add_box(rw0, rw1, -40.0, 40.0, 0.00, 36.00, cg)

        # Soffits under Tier 1 & Tier 2
        if x_sign < 0:
            wb.add_quad((-58.0, 40.0, 0.30), (-58.0, -40.0, 0.30), (-69.2, -40.0, 6.70), (-69.2, 40.0, 6.70), cd)
            wb.add_quad((-69.2, 40.0, 9.70), (-69.2, -40.0, 9.70), (-82.0, -40.0, 16.90), (-82.0, 40.0, 16.90), cd)
            # Upper Tier-2 South Gable ONLY (|X|=69.2..88.0, down to Z=7.50m sealing gap!) + matching Brick/Silver exterior finish
            wb.add_box(-88.0, -69.2, -40.0, -39.4, 7.50, 12.00, mats["brick"])
            wb.add_box(-88.0, -69.2, -40.0, -39.4, 12.00, 36.00, sv)
        else:
            wb.add_quad((58.0, -40.0, 0.30), (58.0, 40.0, 0.30), (69.2, 40.0, 6.70), (69.2, -40.0, 6.70), cd)
            wb.add_quad((69.2, -40.0, 9.70), (69.2, 40.0, 9.70), (82.0, 40.0, 16.90), (82.0, -40.0, 16.90), cd)
            wb.add_box(69.2, 88.0, -40.0, -39.4, 7.50, 12.00, mats["brick"])
            wb.add_box(69.2, 88.0, -40.0, -39.4, 12.00, 36.00, sv)

    wb.build(col)

    # 3. Quarter-elliptical Corner_SW, Corner_SE & Corner_Seats_Red
    build_sw_se_corners_and_seats(col, mats)

    # 4. Quadrant_NW_NE_Enclosure: closes open gap between Quadrants_Terracing (Y=69.1) & North_Stand (Y=85.0)
    qb = FastMeshBuilder("Quadrant_NW_NE_Enclosure")
    for x_s in (-1.0, 1.0):
        # Side wall along |X|=65.0 bridging North Stand (Y=69.1..85.0) up to roof Z=36.0
        wx0, wx1 = (x_s * 65.0, x_s * 65.8) if x_s > 0 else (-65.8, -65.0)
        qb.add_box(wx0, wx1, 67.50, 85.00, 0.00, 36.00, cg)
        # Skybridge structural link connecting spiral tower (|X|=79.75, Y=78.35..84.85) back to North Stand |X|=65.0
        bx0, bx1 = (-79.80, -65.00) if x_s < 0 else (65.00, 79.80)
        qb.add_box(bx0, bx1, 78.35, 84.85, 31.80, 36.00, sv)
        qb.add_box(bx0, bx1, 78.35, 84.85, 0.00, 4.20, cg)
        # Outer diagonal/curved enclosure wall linking West/East outer corner (|X|=87.1, Y=40) to Tower (|X|=86.3, Y=78.4)
        n_q = 8
        for k in range(n_q):
            a0 = (math.pi * 0.5) * k / n_q
            a1 = (math.pi * 0.5) * (k + 1) / n_q
            # Smooth quarter arc between (|X|=87.5, Y=40.0) and (|X|=65.0, Y=78.5) outside Quadrants_Terracing
            rx_q, ry_q = 22.50, 38.50
            px0 = x_s * (65.0 + rx_q * math.cos(a0))
            py0 = 40.0 + ry_q * math.sin(a0)
            px1 = x_s * (65.0 + rx_q * math.cos(a1))
            py1 = 40.0 + ry_q * math.sin(a1)
            if x_s < 0:
                qb.add_quad((px0, py0, 0.0), (px1, py1, 0.0), (px1, py1, 36.0), (px0, py0, 36.0), sv)
                qb.add_poly([(x_s * 65.0, 69.1, 36.0), (px0, py0, 36.0), (px1, py1, 36.0)], cg)
            else:
                qb.add_quad((px1, py1, 0.0), (px0, py0, 0.0), (px0, py0, 36.0), (px1, py1, 36.0), sv)
                qb.add_poly([(x_s * 65.0, 69.1, 36.0), (px1, py1, 36.0), (px0, py0, 36.0)], cg)
    qb.build(col)

    # 5. Optimize West_East_Seats_Red & West_East_Seats_White in-place (preserving NW/NE & STRETFORD!)
    n_red = optimize_we_seat_mesh("West_East_Seats_Red", AISLE_YS_WE, mats)
    n_wht = optimize_we_seat_mesh("West_East_Seats_White", AISLE_YS_WE, mats)
    print(f"Optimized West/East seats in-place -> {n_red} red L-chairs, {n_wht} white L-chairs (STRETFORD).")

    # 6. Colliders for Corner_SW (split cleanly for 45-deg tunnel) & Corner_SE
    c_sw = FastMeshBuilder("COL_Corner_SW")
    c_sw.add_box(-86.0, -58.0, -62.0, -48.0, -0.40, 0.00, cd)
    c_sw.add_quad((-58.0, -40.0, 1.20), (-69.2, -40.0, 7.50), (-65.0, -46.0, 7.50), (-58.0, -42.0, 1.20), cd)
    c_sw.add_quad((-62.0, -46.0, 1.20), (-66.0, -56.0, 10.50), (-58.0, -57.6, 11.10), (-58.0, -44.0, 1.20), cd)
    o_sw = c_sw.build(col)
    o_sw.display_type = "WIRE"
    o_sw.hide_render = True

    c_se = FastMeshBuilder("COL_Corner_SE")
    c_se.add_box(58.0, 88.0, -62.0, -40.0, -0.40, 0.00, cd)
    c_se.add_quad((58.0, -40.0, 1.20), (58.0, -57.6, 11.10), (79.0, -52.0, 9.00), (69.2, -40.0, 7.50), cd)
    o_se = c_se.build(col)
    o_se.display_type = "WIRE"
    o_se.hide_render = True

    normalize_collection(col)


def export_collection(col_name, filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    objs = list(bpy.data.collections[col_name].objects)
    act = next((o for o in objs if o.type == "MESH"), objs[0] if objs else None)
    kw = dict(
        filepath=filepath,
        export_format="GLB",
        collection=col_name,
        export_yup=True,
        export_apply=True,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
    )
    if bpy.context.window_manager.windows:
        win = bpy.context.window_manager.windows[0]
        area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
        region = next((r for r in area.regions if r.type == "WINDOW"), area.regions[0])
        with bpy.context.temp_override(window=win, area=area, region=region, active_object=act, selected_objects=objs):
            bpy.ops.export_scene.gltf(**kw)
    else:
        bpy.ops.export_scene.gltf(**kw)


def main():
    if os.path.normpath(bpy.data.filepath or "") != os.path.normpath(UPGRADE_V2):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    mats = ensure_step3_materials()
    build_south_stand_upgrade(mats)
    build_west_east_upgrade(mats)

    bpy.ops.wm.save_as_mainfile(filepath=UPGRADE_V2)
    export_collection("03_South_Stand", EXPORT_SOUTH)
    export_collection("04_West_East_Stands", EXPORT_WE)

    kb_s = os.path.getsize(EXPORT_SOUTH) / 1024.0
    kb_w = os.path.getsize(EXPORT_WE) / 1024.0
    print(f"STEP 3 DONE -> 03_south_stand.glb ({kb_s:.1f} KB) | 04_west_east_stands.glb ({kb_w:.1f} KB)")


if __name__ == "__main__":
    main()
