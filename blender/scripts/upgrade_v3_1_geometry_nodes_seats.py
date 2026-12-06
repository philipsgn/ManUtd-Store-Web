"""
Old Trafford v3.1 (Full QA Upgrade) — Contoured Hero Seats, Seamless 3-Tier NW/NE Quadrants,
Extended North Tier 3, East Giant-Screen Removal & NW/NE Corner Scoreboards

Fixes all 4 architectural & detail issues on `blender/scenes/old_trafford_v2_upgrade.blend`:
1. Contoured Hero Seat (`_Assets/Hero_Seat_Red`, `_Assets/Hero_Seat_White`, ~200 tris):
   - Curved ergonomic 5x4 beveled plastic backrest (smooth-shaded).
   - Curved folded-up seat cushion pan (+4cm separation gap) with waterfall top roll & dark pivot housing.
   - Slim curved 6-sided armrests + sculpted elbow brackets.
   - Twin raked steel legs + chamfered floor bolt plates & hex bolts sitting flush at Z=0.000.
   - Strict yellow aisle margin (`|pos - aisle| >= 0.94m`) so ZERO bolt plates clip yellow stair markings.
2. Extended North Stand Tier 3 (No Blank Red Wall):
   - 102 rows exact (`T1: 30`, `T2: 28`, `T3: 44`) extending T3 cleanly up from `Y=63.0, Z=21.5` to `Y=81.6, Z=34.4`
     topped by dark executive box glazing + dark acoustic roof-backing spandrel (`Z=34.4..40.5`).
   - Trims `North_Terracing`, `North_VIP_Fascia` & seats cleanly at `|X| <= 58.00` (removing the old side gable walls
     that sliced into the corners) so NW/NE Quadrants dock 100% vertex-for-vertex.
3. Seamless 3-Tier NW & NE Curved Quadrants + SW/SE Corners:
   - Rebuilds `Quadrants_Terracing` & `Quadrant_NW_NE_Enclosure` pivoted at `(+-58.00, 40.00)` bridging West/East
     2-tier geometry (`|X|=58.00..84.75, Z=1.2..19.47`) smoothly into North 3-tier geometry (`Y=40.00..81.60, Z=1.2..34.40`),
     with zero floating seat triangles and zero grey corner void!
   - Full curved GPU-instanced seats on all 3 Quadrant tiers (`NW + NE`) + `SW/SE Corners` (`~74,000` seats total!).
4. East Stand Scoreboard Fix:
   - Removes the inaccurate East Stand giant screen from `West_East_Features_Towers`.
   - Removes duplicate upper T2 steps cleanly (`wc.z <= 19.60`), filling East Stand continuously with `"MUFC"`.
   - Adds realistic angled LED Corner Scoreboards (`Corner_Scoreboards_NW_NE`) suspended under the NW & NE corner roofs.
"""

import json
import math
import os
import struct
import sys
import bpy
import bmesh
from mathutils import Vector

SCRIPT_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from build_v2_m01_pitch import FastMeshBuilder, make_mat
from upgrade_v2_phaseA_south_backofhouse import INV_SQRT2
from upgrade_v2_phaseB_concourses_turnstiles import ensure_phaseB_materials
from upgrade_v2_step3_south_west_east import (
    AISLE_YS_WE,
    UPGRADE_V2,
    VOM_XS_SOUTH,
    add_stepped_strip,
    ensure_step3_materials,
    normalize_collection,
    remove_objects,
)

VOM_XS_NORTH = (-45.0, -30.0, -15.0, 0.0, 15.0, 30.0, 45.0)

EXPORT_NORTH = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\02_north_stand.glb"
EXPORT_SOUTH = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\03_south_stand.glb"
EXPORT_WE = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\04_west_east_stands.glb"

SEAT_LAT_PITCH = 0.410
# Yellow aisles span +-0.70m; seat max half-width (armrest outer edge) is 0.192m -> 0.94m guarantees >=4.8cm clearance!
AISLE_SEAT_EXCLUSION = 0.94

FONT_5X7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


def build_text_mask_grid(text, col_scale=2, gap_cols=2, space_cols=4):
    cols_bits = []
    for idx, ch in enumerate(text):
        if ch == " ":
            for _ in range(space_cols):
                cols_bits.append([False] * 7)
            continue
        glyph = FONT_5X7[ch]
        for c in range(5):
            col_mask = [glyph[r][c] == "1" for r in range(7)]
            for _ in range(col_scale):
                cols_bits.append(col_mask)
        if idx + 1 < len(text) and text[idx + 1] != " ":
            for _ in range(gap_cols):
                cols_bits.append([False] * 7)
    return cols_bits


def is_letter_pixel(cols_bits, seat_col_offset, row_from_top):
    if row_from_top < 0 or row_from_top >= 7:
        return False
    if seat_col_offset < 0 or seat_col_offset >= len(cols_bits):
        return False
    return cols_bits[seat_col_offset][row_from_top]


def diag_coords(x, y):
    s = -(x + y) * INV_SQRT2
    t = (y - x) * INV_SQRT2
    return s, t


def ensure_v3_materials(base_mats):
    mats = ensure_phaseB_materials(base_mats)
    def g(name, color, rough=0.45, metal=0.1, emissive=None, strength=0.0, alpha=1.0):
        m = bpy.data.materials.get(name)
        if m is None:
            m = make_mat(name, color, roughness=rough, metallic=metal, emission=emissive, emission_strength=strength)
            if alpha < 0.99:
                m.blend_method = "BLEND" if hasattr(m, "blend_method") else "HASHED"
                bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                if bsdf and "Alpha" in bsdf.inputs:
                    bsdf.inputs["Alpha"].default_value = alpha
        return m

    mats["sb_screen"] = bpy.data.materials.get("MAT_Scoreboard_Screen") or g("MAT_Scoreboard_Screen", (0.025, 0.03, 0.04), rough=0.25, metal=0.1, emissive=(0.14, 0.24, 0.38), strength=1.4)
    mats["sb_led_red"] = g("MAT_LED_Board", (0.9, 0.08, 0.08), rough=0.25, emissive=(0.95, 0.12, 0.10), strength=2.2)
    mats["acoustic_dark"] = g("MAT_Acoustic_Backing", (0.045, 0.05, 0.06), rough=0.78, metal=0.15)
    return mats


def ensure_assets_and_hero_seats(mats):
    """
    Creates hidden `_Assets` collection containing detailed contoured stadium seat assets:
    - Curved ergonomic 5x4 beveled backrest (smooth polymer shading).
    - Folded-up curved seat cushion pan with rounded top waterfall edge & dark underside bracket.
    - Slim 6-sided rounded armrests on curved side brackets.
    - Twin raked steel legs + chamfered bolt plates & hex bolts flush at Z=0.000.
    """
    acol = bpy.data.collections.get("_Assets")
    if acol is None:
        acol = bpy.data.collections.new("_Assets")
        bpy.context.scene.collection.children.link(acol)
    else:
        for obj in list(acol.objects):
            data = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            if data and data.users == 0:
                bpy.data.meshes.remove(data)

    acol.hide_viewport = True
    acol.hide_render = True

    sd = mats["dark_steel"]
    bs = mats["brushed_steel"]
    hero_objs = {}

    def build_contoured_shell(bm, mat_idx, col_us, row_specs, thickness):
        """
        Builds a closed curved shell grid across `col_us` (width u in [-1..+1]) x `row_specs`
        [(half_w, y_center, z, curve_depth)] with smooth normals.
        """
        nr = len(row_specs)
        nc = len(col_us)
        front_grid = []
        back_grid = []
        for hw, yc, z, cdepth in row_specs:
            fr_row, bk_row = [], []
            for u in col_us:
                px = u * hw
                # Parabolic ergonomic cup curve forward (+Y) at outer side bolsters
                py_c = yc + cdepth * (u * u)
                fr_row.append(bm.verts.new((px, py_c + 0.5 * thickness, z)))
                bk_row.append(bm.verts.new((px, py_c - 0.5 * thickness, z)))
            front_grid.append(fr_row)
            back_grid.append(bk_row)

        def add_smooth_quad(v0, v1, v2, v3):
            try:
                f = bm.faces.new((v0, v1, v2, v3))
                f.material_index = mat_idx
                f.smooth = True
            except ValueError:
                pass

        for r in range(nr - 1):
            for c in range(nc - 1):
                add_smooth_quad(front_grid[r][c], front_grid[r][c + 1], front_grid[r + 1][c + 1], front_grid[r + 1][c])
                add_smooth_quad(back_grid[r][c + 1], back_grid[r][c], back_grid[r + 1][c], back_grid[r + 1][c + 1])
        # Perimeter bevel-closing rim quads (bottom, top, left, right)
        for c in range(nc - 1):
            add_smooth_quad(back_grid[0][c], back_grid[0][c + 1], front_grid[0][c + 1], front_grid[0][c])
            add_smooth_quad(front_grid[-1][c], front_grid[-1][c + 1], back_grid[-1][c + 1], back_grid[-1][c])
        for r in range(nr - 1):
            add_smooth_quad(back_grid[r][0], front_grid[r][0], front_grid[r + 1][0], back_grid[r + 1][0])
            add_smooth_quad(front_grid[r][-1], back_grid[r][-1], back_grid[r + 1][-1], front_grid[r + 1][-1])

    def add_hex_tube(bm, mat_idx, p0, p1, r, n_sides=6):
        v0 = Vector(p0)
        v1 = Vector(p1)
        axis = (v1 - v0).normalized()
        up = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
        u_dir = axis.cross(up).normalized()
        v_dir = axis.cross(u_dir).normalized()
        ring0 = [
            bm.verts.new(v0 + (u_dir * math.cos(2 * math.pi * k / n_sides) + v_dir * math.sin(2 * math.pi * k / n_sides)) * r)
            for k in range(n_sides)
        ]
        ring1 = [
            bm.verts.new(v1 + (u_dir * math.cos(2 * math.pi * k / n_sides) + v_dir * math.sin(2 * math.pi * k / n_sides)) * r)
            for k in range(n_sides)
        ]
        for k in range(n_sides):
            kn = (k + 1) % n_sides
            f = bm.faces.new((ring0[k], ring0[kn], ring1[kn], ring1[k]))
            f.material_index = mat_idx
            f.smooth = True
        for ring, rev in ((ring0, True), (ring1, False)):
            f = bm.faces.new(list(reversed(ring)) if rev else ring)
            f.material_index = mat_idx

    def add_beveled_plate(bm, mat_idx, cx, cy, z0, z1, rx, ry):
        pts = [(-rx, -ry * 0.7), (rx, -ry * 0.7), (rx * 0.85, ry), (-rx * 0.85, ry)]
        bot = [bm.verts.new((cx + dx, cy + dy, z0)) for dx, dy in pts]
        top = [bm.verts.new((cx + dx * 0.9, cy + dy * 0.9, z1)) for dx, dy in pts]
        for k in range(4):
            kn = (k + 1) % 4
            f = bm.faces.new((bot[k], bot[kn], top[kn], top[k]))
            f.material_index = mat_idx
        bm.faces.new(list(reversed(bot))).material_index = mat_idx
        bm.faces.new(top).material_index = mat_idx

    for name, seat_mat in (("Hero_Seat_Red", mats["seat_red"]), ("Hero_Seat_White", mats["seat_white"])):
        if name in bpy.data.objects:
            old = bpy.data.objects[name]
            d = old.data
            bpy.data.objects.remove(old, do_unlink=True)
            if d and d.users == 0:
                bpy.data.meshes.remove(d)

        mesh = bpy.data.meshes.new(name + "_Mesh")
        obj = bpy.data.objects.new(name, mesh)
        acol.objects.link(obj)
        obj.data.materials.append(seat_mat)  # 0
        obj.data.materials.append(sd)        # 1 (dark powder-coated steel)
        obj.data.materials.append(bs)        # 2 (stainless hex bolts)

        bm = bmesh.new()
        col_us = (-1.0, -0.40, 0.40, 1.0)

        # 1. Beveled curved ergonomic backrest (slot 0, cupped bolsters + arch crest)
        back_specs = [
            (0.164, -0.056, 0.340, 0.024),
            (0.172, -0.072, 0.530, 0.028),
            (0.148, -0.100, 0.770, 0.014),
        ]
        build_contoured_shell(bm, 0, col_us, back_specs, thickness=0.032)

        # 2. Folded-up curved seat cushion pan clearly separated forward (+Y) of backrest
        pan_specs = [
            (0.148, 0.036, 0.215, -0.010),
            (0.158, 0.024, 0.365, -0.016),
            (0.150, 0.008, 0.498, -0.012),
        ]
        build_contoured_shell(bm, 0, col_us, pan_specs, thickness=0.036)

        # 3. Twin floor/riser-mounted steel legs + chamfered bolt plates + stainless bolts (Z=0.000)
        for sx in (-0.118, 0.118):
            add_beveled_plate(bm, 1, sx, -0.056, 0.000, 0.014, rx=0.036, ry=0.044)
            add_beveled_plate(bm, 2, sx, -0.056, 0.014, 0.020, rx=0.010, ry=0.022)
            add_hex_tube(bm, 1, (sx, -0.056, 0.012), (sx, -0.034, 0.320), 0.017, n_sides=4)

        # Horizontal pivot axle tube & side armrest frame loops + slim rounded armrests
        add_hex_tube(bm, 1, (-0.176, -0.030, 0.312), (0.176, -0.030, 0.312), 0.015, n_sides=4)
        for sx in (-1.0, 1.0):
            ax = sx * 0.176
            add_hex_tube(bm, 1, (sx * 0.168, -0.032, 0.312), (ax, -0.068, 0.432), 0.012, n_sides=4)
            add_hex_tube(bm, 1, (ax, -0.072, 0.432), (ax, 0.056, 0.438), 0.015, n_sides=5)

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        mesh.calc_loop_triangles()

        obj.hide_viewport = True
        obj.hide_render = True
        print(f"Built {obj.name}: {len(mesh.loop_triangles)} tris, {len(mesh.polygons)} polys (contoured)")
        hero_objs[name] = obj

    normalize_collection(acol)
    return hero_objs


def ensure_gn_stadium_seats_tree():
    name = "GN_Stadium_Seats"
    old = bpy.data.node_groups.get(name)
    if old is not None:
        bpy.data.node_groups.remove(old)

    nt = bpy.data.node_groups.new(name, "GeometryNodeTree")
    nt.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    nt.interface.new_socket("Seat Object", in_out="INPUT", socket_type="NodeSocketObject")
    nt.interface.new_socket("Base Rot Z", in_out="INPUT", socket_type="NodeSocketFloat")
    nt.interface.new_socket("Use Point Rot", in_out="INPUT", socket_type="NodeSocketBool")
    nt.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    n_in = nt.nodes.new("NodeGroupInput")
    n_out = nt.nodes.new("NodeGroupOutput")
    n_info = nt.nodes.new("GeometryNodeObjectInfo")
    n_comb = nt.nodes.new("ShaderNodeCombineXYZ")
    n_xf = nt.nodes.new("GeometryNodeTransform")
    n_attr = nt.nodes.new("GeometryNodeInputNamedAttribute")
    n_attr.data_type = "FLOAT_VECTOR"
    n_attr.inputs["Name"].default_value = "seat_rot"
    n_sw = nt.nodes.new("GeometryNodeSwitch")
    n_sw.input_type = "VECTOR"
    n_inst = nt.nodes.new("GeometryNodeInstanceOnPoints")

    nt.links.new(n_in.outputs["Seat Object"], n_info.inputs["Object"])
    nt.links.new(n_in.outputs["Base Rot Z"], n_comb.inputs["Z"])
    nt.links.new(n_comb.outputs["Vector"], n_xf.inputs["Rotation"])
    nt.links.new(n_info.outputs["Geometry"], n_xf.inputs["Geometry"])
    nt.links.new(n_in.outputs["Use Point Rot"], n_sw.inputs["Switch"])
    nt.links.new(n_attr.outputs["Attribute"], n_sw.inputs["True"])
    nt.links.new(n_xf.outputs["Geometry"], n_inst.inputs["Instance"])
    nt.links.new(n_in.outputs["Geometry"], n_inst.inputs["Points"])
    nt.links.new(n_sw.outputs["Output"], n_inst.inputs["Rotation"])
    nt.links.new(n_inst.outputs["Instances"], n_out.inputs["Geometry"])

    sock_map = {}
    for item in nt.interface.items_tree:
        if getattr(item, "in_out", None) == "INPUT" and item.name != "Geometry":
            sock_map[item.name] = item.identifier
    return nt, sock_map


def create_gn_seat_emitter(col, name, points, hero_obj, gn_tree, sock_map, base_rot_z=0.0, rot_vecs=None):
    mesh = bpy.data.meshes.new(name + "_Pts")
    mesh.from_pydata(points, [], [])
    if rot_vecs is not None:
        attr = mesh.attributes.new(name="seat_rot", type="FLOAT_VECTOR", domain="POINT")
        attr.data.foreach_set("vector", [c for v in rot_vecs for c in v])
    mesh.update()

    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    mod = obj.modifiers.new("GN_Seats", "NODES")
    mod.node_group = gn_tree
    inp = mod.properties.inputs
    getattr(inp, sock_map["Seat Object"]).value = hero_obj
    getattr(inp, sock_map["Base Rot Z"]).value = float(base_rot_z)
    getattr(inp, sock_map["Use Point Rot"]).value = bool(rot_vecs is not None)
    return obj


def rebuild_north_terracing_and_seats(mats, heroes, gn_tree, sock_map):
    """
    Rebuilds North_Terracing across X[-58.0, +58.0] (102 rows exact: T1:30, T2:28, T3:44),
    extending Tier 3 cleanly up to Y=81.60, Z=34.40 right under the roof trusses, replacing
    the old blank red rear wall (`Z=30..45`) with executive glazing + dark acoustic spandrel,
    and removing side concrete gables at X=+-65 so NW/NE Quadrants dock seamlessly.
    """
    col = bpy.data.collections["02_North_Stand"]
    remove_objects(["North_Terracing", "North_Seats_Red", "North_Seats_White"])

    cg = mats["concrete_grey"]
    cd = mats["concrete_dark"]
    ys = mats["yellow_safety"]
    bs = mats["brushed_steel"]
    cw = mats["charcoal_wall"]
    cf = mats["concourse_floor"]
    gl = mats["glass_dark"]
    ac = mats["acoustic_dark"]
    sd = mats["dark_steel"]

    # Trim North_VIP_Fascia to |X| <= 58.00 so glass strips don't poke diagonally into NW/NE Quadrants
    nvf = bpy.data.objects.get("North_VIP_Fascia")
    if nvf and nvf.type == "MESH":
        bm_v = bmesh.new()
        bm_v.from_mesh(nvf.data)
        mw_v = nvf.matrix_world
        bmesh.ops.bisect_plane(bm_v, geom=list(bm_v.verts) + list(bm_v.edges) + list(bm_v.faces), plane_co=(-58.0, 55.0, 14.0), plane_no=(1, 0, 0), clear_outer=False)
        bmesh.ops.bisect_plane(bm_v, geom=list(bm_v.verts) + list(bm_v.edges) + list(bm_v.faces), plane_co=(58.0, 55.0, 14.0), plane_no=(1, 0, 0), clear_outer=False)
        del_v = [f for f in bm_v.faces if abs((mw_v @ f.calc_center_median()).x) > 58.02]
        if del_v:
            bmesh.ops.delete(bm_v, geom=del_v, context="FACES")
            bm_v.normal_update()
            bm_v.to_mesh(nvf.data)
            nvf.data.update()
        bm_v.free()

    # Replace upper blank red interior wall on North_Exterior_Facade (Y=82.0, Z=30..45) with glazed media gallery + dark acoustic spandrel
    nef = bpy.data.objects.get("North_Exterior_Facade")
    if nef and nef.type == "MESH":
        bm_nf = bmesh.new()
        bm_nf.from_mesh(nef.data)
        mw_nf = nef.matrix_world
        red_idx = next((i for i, m in enumerate(nef.data.materials) if m and "ManUtd_Red" in m.name), -1)
        del_nf = [
            f for f in bm_nf.faces
            if f.material_index == red_idx and (mw_nf @ f.calc_center_median()).z > 29.0 and (mw_nf @ f.calc_center_median()).y < 82.8
        ]
        if del_nf:
            bmesh.ops.delete(bm_nf, geom=del_nf, context="FACES")
            bm_nf.normal_update()
            bm_nf.to_mesh(nef.data)
            nef.data.update()
        bm_nf.free()

    nb = FastMeshBuilder("North_Terracing")
    nb.add_box(-58.00, 58.00, 39.83, 40.17, 0.00, 1.20, cg)

    x_pts = [-58.00]
    for vx in VOM_XS_NORTH:
        x_pts.extend([vx - 1.25, vx - 0.70, vx + 0.70, vx + 1.25])
    x_pts = sorted(set(x_pts + [58.00]))

    # 102 North rows exact: T1=30 (40.0..52.8, 1.2..8.4), T2=28 (52.8..64.0, 14.4..20.7), T3=44 (63.0..81.6, 21.5..34.4)
    n_t1, n_t2, n_t3 = 30, 28, 44
    n_t1_dr, n_t1_dz = (52.80 - 40.00) / n_t1, (8.40 - 1.20) / n_t1
    n_t2_dr, n_t2_dz = (64.00 - 52.80) / n_t2, (20.70 - 14.40) / n_t2
    n_t3_dr, n_t3_dz = (81.60 - 63.00) / n_t3, (34.40 - 21.50) / n_t3

    for i in range(len(x_pts) - 1):
        xa, xb = x_pts[i], x_pts[i + 1]
        mid_x = 0.5 * (xa + xb)
        is_aisle = any(abs(mid_x - ax) < 0.70 for ax in VOM_XS_NORTH)
        in_vom = any(abs(mid_x - vx) < 1.25 for vx in VOM_XS_NORTH)
        ym = ys if is_aisle else None

        def p_n(r, z, _xa=xa, _xb=xb):
            return ((_xa, r, z), (_xb, r, z))

        if in_vom:
            # T1 open rows 8..18 (Y=43.41..47.68)
            add_stepped_strip(nb, p_n, 40.00, 1.20, n_t1_dr, n_t1_dz, 8, cg, cg, ym)
            add_stepped_strip(nb, p_n, 40.00 + 19 * n_t1_dr, 1.20 + 19 * n_t1_dz, n_t1_dr, n_t1_dz, n_t1 - 19, cg, cg, ym)
            # T2 open rows 8..17 (Y=56.00..60.00)
            add_stepped_strip(nb, p_n, 52.80, 14.40, n_t2_dr, n_t2_dz, 8, cg, cg, ym)
            add_stepped_strip(nb, p_n, 52.80 + 18 * n_t2_dr, 14.40 + 18 * n_t2_dz, n_t2_dr, n_t2_dz, n_t2 - 18, cg, cg, ym)
            # T3 open rows 10..20 (Y=67.23..71.88)
            add_stepped_strip(nb, p_n, 63.00, 21.50, n_t3_dr, n_t3_dz, 10, cg, cg, ym)
            add_stepped_strip(nb, p_n, 63.00 + 21 * n_t3_dr, 21.50 + 21 * n_t3_dz, n_t3_dr, n_t3_dz, n_t3 - 21, cg, cg, ym)
        else:
            add_stepped_strip(nb, p_n, 40.00, 1.20, n_t1_dr, n_t1_dz, n_t1, cg, cg, ym)
            add_stepped_strip(nb, p_n, 52.80, 14.40, n_t2_dr, n_t2_dz, n_t2, cg, cg, ym)
            add_stepped_strip(nb, p_n, 63.00, 21.50, n_t3_dr, n_t3_dz, n_t3, cg, cg, ym)

    # Open Vomitory Tunnels: T1 trimmed cleanly at Y=52.60 & cheek Z=2.858 (0 Z-fighting!)
    for vx in VOM_XS_NORTH:
        vx0, vx1 = vx - 1.25, vx + 1.25
        nb.add_quad((vx0, 43.41, 3.00), (vx1, 43.41, 3.00), (vx1, 52.60, 2.852), (vx0, 52.60, 2.852), cf)
        nb.add_quad((vx1, 47.68, 5.40), (vx0, 47.68, 5.40), (vx0, 52.60, 7.60), (vx1, 52.60, 7.60), cg)
        for wx0, wx1 in ((vx0 - 0.16, vx0), (vx1, vx1 + 0.16)):
            nb.add_box(wx0, wx1, 47.68, 52.60, 2.858, 5.45, cg)
            nb.add_quad((wx0, 43.41, 2.858), (wx0, 47.68, 2.858), (wx0, 47.68, 5.65), (wx0, 43.41, 3.00), cw)
            nb.add_quad((wx1, 43.41, 3.00), (wx1, 47.68, 5.65), (wx1, 47.68, 2.858), (wx1, 43.41, 2.858), cw)
            nb.add_cylinder((0.5 * (wx0 + wx1), 43.41, 3.85), (0.5 * (wx0 + wx1), 47.68, 6.55), 0.04, 6, bs)
            nb.add_cylinder((0.5 * (wx0 + wx1), 47.68, 3.80), (0.5 * (wx0 + wx1), 52.60, 3.72), 0.04, 6, bs)

        nb.add_quad((vx0, 56.00, 16.20), (vx1, 56.00, 16.20), (vx1, 64.00, 15.80), (vx0, 64.00, 15.80), cf)
        nb.add_quad((vx1, 60.00, 18.20), (vx0, 60.00, 18.20), (vx0, 64.00, 20.00), (vx1, 64.00, 20.00), cg)
        for wx0, wx1 in ((vx0 - 0.16, vx0), (vx1, vx1 + 0.16)):
            nb.add_box(wx0, wx1, 60.00, 64.00, 15.805, 18.25, cg)
            nb.add_quad((wx0, 56.00, 15.805), (wx0, 60.00, 15.805), (wx0, 60.00, 18.45), (wx0, 56.00, 16.20), cw)
            nb.add_quad((wx1, 56.00, 16.20), (wx1, 60.00, 18.45), (wx1, 60.00, 15.805), (wx1, 56.00, 15.805), cw)

        nb.add_quad((vx0, 67.23, 24.40), (vx1, 67.23, 24.40), (vx1, 77.40, 24.00), (vx0, 77.40, 24.00), cf)
        nb.add_quad((vx1, 71.88, 27.20), (vx0, 71.88, 27.20), (vx0, 77.40, 31.00), (vx1, 77.40, 31.00), cg)
        for wx0, wx1 in ((vx0 - 0.16, vx0), (vx1, vx1 + 0.16)):
            nb.add_box(wx0, wx1, 71.88, 77.40, 24.005, 27.30, cg)
            nb.add_quad((wx0, 67.23, 24.005), (wx0, 71.88, 24.005), (wx0, 71.88, 27.60), (wx0, 67.23, 24.40), cw)
            nb.add_quad((wx1, 67.23, 24.40), (wx1, 71.88, 27.60), (wx1, 71.88, 24.005), (wx1, 67.23, 24.005), cw)

    # Fascia lips + soffits + Tier-3 Top Glazed Media Ribbon & Acoustic Spandrel closing cleanly into Roof (NO blank red wall!)
    nb.add_box(-58.00, 58.00, 52.45, 52.85, 13.52, 14.48, cg)
    nb.add_box(-58.00, 58.00, 62.65, 63.05, 20.62, 21.58, cg)
    for i in range(len(x_pts) - 1):
        xa, xb = x_pts[i], x_pts[i + 1]
        mid_x = 0.5 * (xa + xb)
        if not any(abs(mid_x - vx) < 1.25 for vx in VOM_XS_NORTH):
            nb.add_quad((xb, 40.0, 0.50), (xa, 40.0, 0.50), (xa, 52.8, 7.60), (xb, 52.8, 7.60), cd)
            nb.add_quad((xb, 52.8, 13.52), (xa, 52.8, 13.52), (xa, 64.0, 19.80), (xb, 64.0, 19.80), cd)
            nb.add_quad((xb, 63.0, 20.62), (xa, 63.0, 20.62), (xa, 81.6, 33.40), (xb, 81.6, 33.40), cd)

    # Rear T3 walkway + dark acoustic upper wall + glazed press gallery ribbon Z=34.4..40.5
    nb.add_box(-58.00, 58.00, 81.55, 82.40, 34.25, 34.60, cg)
    nb.add_box(-58.00, 58.00, 81.80, 82.25, 34.60, 37.20, gl)
    nb.add_box(-58.00, 58.00, 81.75, 82.30, 37.20, 40.60, ac)
    for mx in range(-56, 58, 4):
        nb.add_box(mx - 0.08, mx + 0.08, 81.72, 82.26, 34.50, 37.30, sd)
    nb.build(col)

    # 2. 102 Rows of Contoured GPU-Instanced Seats (`MANCHESTER UNITED` on Tier 2 rows 19..25 ABOVE T2 vomitories)
    bitmap_mu = build_text_mask_grid("MANCHESTER UNITED", col_scale=2, gap_cols=2, space_cols=4)
    n_mu_cols = len(bitmap_mu)
    n_x_cols = int(round((57.75 - (-57.75)) / SEAT_LAT_PITCH))
    mu_start_idx = (n_x_cols - n_mu_cols) // 2

    red_pts, white_pts = [], []
    tiers = [
        (n_t1, 40.00, n_t1_dr, 1.20, n_t1_dz, range(8, 19), False),
        (n_t2, 52.80, n_t2_dr, 14.40, n_t2_dz, range(8, 18), True),
        (n_t3, 63.00, n_t3_dr, 21.50, n_t3_dz, range(10, 21), False),
    ]
    for n_rows, r0, dr, z0, dz, vom_rows, has_mu_text in tiers:
        for r in range(n_rows):
            py = r0 + (r + 0.44) * dr
            pz = z0 + (r + 1) * dz
            in_vom_row = r in vom_rows
            t2_row_from_top = 24 - r  # T2 rows 18..24 -> cleanly ABOVE T2 vomitory (r=8..17) & IN FRONT of T3 overhang!
            for ci in range(n_x_cols):
                px = -57.75 + (ci + 0.5) * SEAT_LAT_PITCH
                if abs(px) > 57.65:
                    continue
                if any(abs(px - ax) < AISLE_SEAT_EXCLUSION for ax in VOM_XS_NORTH):
                    continue
                if in_vom_row and any(abs(px - vx) < 1.42 for vx in VOM_XS_NORTH):
                    continue
                if has_mu_text and is_letter_pixel(bitmap_mu, ci - mu_start_idx, t2_row_from_top):
                    white_pts.append((px, py, pz))
                else:
                    red_pts.append((px, py, pz))

    create_gn_seat_emitter(col, "North_Seats_Red", red_pts, heroes["Hero_Seat_Red"], gn_tree, sock_map, base_rot_z=math.pi)
    create_gn_seat_emitter(col, "North_Seats_White", white_pts, heroes["Hero_Seat_White"], gn_tree, sock_map, base_rot_z=math.pi)
    normalize_collection(col)
    print(f"[02_North_Stand] 102 rows -> red={len(red_pts)}, white={len(white_pts)}, total={len(red_pts)+len(white_pts)}")
    return len(red_pts), len(white_pts)


def rebuild_south_terracing_and_seats(mats, heroes, gn_tree, sock_map):
    col = bpy.data.collections["03_South_Stand"]
    remove_objects(["South_Terracing", "South_Seats_Red", "South_Seats_White"])

    sb = FastMeshBuilder("South_Terracing")
    cg = mats["concrete_grey"]
    cd = mats["concrete_dark"]
    ys = mats["yellow_safety"]
    bs = mats["brushed_steel"]
    sd = mats["dark_steel"]
    cf = mats["concourse_floor"]

    sb.add_box(-55.45, -2.50, -40.17, -39.83, 0.00, 1.20, cg)
    sb.add_box(2.50, 58.00, -40.17, -39.83, 0.00, 1.20, cg)

    x_pts = [-58.00, -55.45]
    for vx in VOM_XS_SOUTH:
        x_pts.extend([vx - 1.25, vx - 0.70, vx + 0.70, vx + 1.25])
    x_pts = sorted(set(x_pts + [-3.60, -2.50, 2.50, 3.60, 58.00]))

    s_n = 48
    s_dr, s_dz = (57.60 - 40.00) / s_n, (11.10 - 1.20) / s_n

    for i in range(len(x_pts) - 1):
        xa, xb = x_pts[i], x_pts[i + 1]
        mid_x = 0.5 * (xa + xb)
        is_aisle = any(abs(mid_x - ax) < 0.70 for ax in VOM_XS_SOUTH)
        in_vom = any(abs(mid_x - vx) < 1.25 for vx in VOM_XS_SOUTH)
        in_1910 = abs(mid_x) < 2.50
        in_stairs = 2.50 <= abs(mid_x) <= 3.60
        in_sw_hood = mid_x < -55.45

        def p_s(r, z, _xa=xa, _xb=xb):
            return ((_xb, -r, z), (_xa, -r, z))

        ym = ys if is_aisle else None
        if in_sw_hood:
            add_stepped_strip(sb, p_s, 40.00 + 10 * s_dr, 1.20 + 10 * s_dz, s_dr, s_dz, s_n - 10, cg, cg, ym)
        elif in_1910:
            add_stepped_strip(sb, p_s, 40.00 + 13 * s_dr, 1.20 + 13 * s_dz, s_dr, s_dz, s_n - 13, cg, cg, ym)
        elif in_stairs:
            add_stepped_strip(sb, p_s, 39.85, 0.05, (57.60 - 39.85) / 48.0, (11.10 - 0.05) / 48.0, 48, cd, cg, ys)
        elif in_vom:
            add_stepped_strip(sb, p_s, 40.00, 1.20, s_dr, s_dz, 9, cg, cg, ym)
            add_stepped_strip(sb, p_s, 40.00 + 22 * s_dr, 1.20 + 22 * s_dz, s_dr, s_dz, s_n - 22, cg, cg, ym)
        else:
            add_stepped_strip(sb, p_s, 40.00, 1.20, s_dr, s_dz, s_n, cg, cg, ym)

    sb.add_box(-58.00, -55.45, -44.00, -40.00, 3.15, 3.45, cg)
    sb.add_quad((-55.45, -40.0, 1.20), (-55.45, -44.0, 3.45), (-55.45, -40.0, 3.45), (-55.45, -40.0, 3.15), cg)

    for vx in VOM_XS_SOUTH:
        vx0, vx1 = vx - 1.25, vx + 1.25
        sb.add_quad((vx1, -43.30, 3.00), (vx0, -43.30, 3.00), (vx0, -50.98, 2.652), (vx1, -50.98, 2.652), cf)
        sb.add_box(vx0 - 0.16, vx1 + 0.16, -50.98, -48.07, 5.30, 5.70, cg)
        for wx0, wx1 in ((vx0 - 0.16, vx0), (vx1, vx1 + 0.16)):
            sb.add_box(wx0, wx1, -50.98, -48.07, 2.656, 5.35, sd)
            sb.add_quad((wx0, -43.30, 3.00), (wx1, -43.30, 3.00), (wx1, -48.07, 5.70), (wx0, -48.07, 5.70), cg)
            sb.add_quad((wx0, -43.30, 2.656), (wx0, -48.07, 2.656), (wx0, -48.07, 5.70), (wx0, -43.30, 3.00), sd)
            sb.add_quad((wx1, -43.30, 3.00), (wx1, -48.07, 5.70), (wx1, -48.07, 2.656), (wx1, -43.30, 2.656), sd)
            sb.add_cylinder((0.5 * (wx0 + wx1), -43.30, 3.85), (0.5 * (wx0 + wx1), -48.07, 6.55), 0.04, 6, bs)

    for i in range(len(x_pts) - 1):
        xa, xb = x_pts[i], x_pts[i + 1]
        mid_x = 0.5 * (xa + xb)
        if any(abs(mid_x - vx) < 1.25 for vx in VOM_XS_SOUTH):
            continue
        if mid_x < -55.45:
            sb.add_quad((xb, -44.0, 2.95), (xa, -44.0, 2.95), (xa, -57.6, 10.60), (xb, -57.6, 10.60), cd)
        elif abs(mid_x) < 2.50:
            sb.add_quad((xb, -44.8, 3.65), (xa, -44.8, 3.65), (xa, -57.6, 10.60), (xb, -57.6, 10.60), cd)
        else:
            sb.add_quad((xb, -40.0, 0.70), (xa, -40.0, 0.70), (xa, -57.6, 10.60), (xb, -57.6, 10.60), cd)

    sb.add_box(-2.50, 2.50, -44.80, -40.20, 3.62, 3.90, cg)
    sb.add_box(-2.50, 58.00, -62.00, -44.00, -0.35, 0.00, cg)
    sb.add_box(-58.00, -2.50, -62.00, -58.00, -0.35, 0.00, cg)
    for gx0, gx1 in ((-65.00, -64.40), (64.40, 65.00)):
        sb.add_box(gx0, gx1, -62.00, -56.40, 12.60, 28.00, cg)
        sb.add_box(gx0, gx1, -62.00, -61.20, 0.00, 12.60, mats["brick"])
    sb.build(col)

    bm_mu = build_text_mask_grid("MU", col_scale=2, gap_cols=2, space_cols=4)
    bm_fc = build_text_mask_grid("FC", col_scale=2, gap_cols=2, space_cols=4)
    n_x_cols = int(round((57.75 - (-57.75)) / SEAT_LAT_PITCH))
    mu_center_x, fc_center_x = 22.5, -22.5

    red_pts, white_pts = [], []
    for r in range(s_n):
        py = -(40.00 + (r + 0.44) * s_dr)
        pz = 1.20 + (r + 1) * s_dz
        in_vom_row = 9 <= r <= 21
        row_from_top = 37 - r
        for ci in range(n_x_cols):
            px = -57.75 + (ci + 0.5) * SEAT_LAT_PITCH
            if abs(px) > 57.65:
                continue
            if abs(px) < 3.85 and (r < 13 or abs(px) >= 2.30):
                continue
            if px < -55.35 and r < 10:
                continue
            if any(abs(px - ax) < AISLE_SEAT_EXCLUSION for ax in VOM_XS_SOUTH):
                continue
            if in_vom_row and any(abs(px - vx) < 1.42 for vx in VOM_XS_SOUTH):
                continue

            is_w = False
            if 0 <= row_from_top < 7:
                mu_col = int(round((mu_center_x + 0.5 * len(bm_mu) * SEAT_LAT_PITCH - px) / SEAT_LAT_PITCH))
                fc_col = int(round((fc_center_x + 0.5 * len(bm_fc) * SEAT_LAT_PITCH - px) / SEAT_LAT_PITCH))
                if is_letter_pixel(bm_mu, mu_col, row_from_top) or is_letter_pixel(bm_fc, fc_col, row_from_top):
                    is_w = True
            (white_pts if is_w else red_pts).append((px, py, pz))

    create_gn_seat_emitter(col, "South_Seats_Red", red_pts, heroes["Hero_Seat_Red"], gn_tree, sock_map, base_rot_z=0.0)
    create_gn_seat_emitter(col, "South_Seats_White", white_pts, heroes["Hero_Seat_White"], gn_tree, sock_map, base_rot_z=0.0)
    normalize_collection(col)
    print(f"[03_South_Stand] 48 rows -> red={len(red_pts)}, white={len(white_pts)}, total={len(red_pts)+len(white_pts)}")
    return len(red_pts), len(white_pts)


def build_seamless_nw_ne_quadrants_and_scoreboards(col, mats):
    """
    Replaces misaligned v1 `Quadrants_Terracing` & `Quadrant_NW_NE_Enclosure` AND removes the
    inaccurate East Stand Giant Screen, then builds:
    1. True seamless 3-tier quarter-elliptical NW & NE Quadrant seating bowls (`piv = (+-58.00, 40.00)`):
       - Tier 1 (`18` curved steps): docks seamlessly West/East T1 (`Z=1.2..7.5`) <-> North T1 (`Z=1.2..8.4`).
       - Tier 2 (`22` curved steps): docks seamlessly West/East T2 (`Z=10.5..19.47`) <-> North T2 (`Z=14.4..20.7`).
       - Tier 3 (`24` curved steps): sweeps cleanly from upper West/East corner edge (`Z=21.5..34.4`) into North T3 (`Z=21.5..34.4`),
         backed by curved acoustic cladding + glazed concourse gallery (`Z=34.4..40.5`) so ZERO grey corner void remains!
    2. Compact angled NW & NE Corner LED Scoreboards (`Corner_Scoreboards_NW_NE`) suspended under the quadrant roofs.
    """
    remove_objects([
        "Quadrants_Terracing",
        "Quadrant_NW_NE_Enclosure",
        "Corner_Scoreboards_NW_NE",
    ])

    # Remove the inaccurate East Stand Giant Screen (`X > 78.5, |Y| < 9.5, 18 < Z < 26.5`) from West_East_Features_Towers
    wef = bpy.data.objects.get("West_East_Features_Towers")
    if wef and wef.type == "MESH":
        bm_f = bmesh.new()
        bm_f.from_mesh(wef.data)
        mw_f = wef.matrix_world
        del_scr = [
            f for f in bm_f.faces
            if (mw_f @ f.calc_center_median()).x > 78.0
            and abs((mw_f @ f.calc_center_median()).y) < 9.5
            and 17.8 < (mw_f @ f.calc_center_median()).z < 26.5
        ]
        if del_scr:
            bmesh.ops.delete(bm_f, geom=del_scr, context="FACES")
            bm_f.normal_update()
            bm_f.to_mesh(wef.data)
            wef.data.update()
        bm_f.free()
        print(f"Removed {len(del_scr)} faces of inaccurate East Stand Giant Screen.")

    cg = mats["concrete_grey"]
    cd = mats["concrete_dark"]
    ys = mats["yellow_safety"]
    gl = mats["glass_dark"]
    ac = mats["acoustic_dark"]
    br = mats["brick"]
    sd = mats["dark_steel"]
    sc = mats["sb_screen"]
    lr = mats["sb_led_red"]

    qb = FastMeshBuilder("Quadrants_Terracing")
    eb = FastMeshBuilder("Quadrant_NW_NE_Enclosure")

    n_seg = 14
    t1_n, t2_n, t3_n = 18, 22, 24
    c_pts, c_rots = [], []

    # Quarter-ellipse params per quadrant (`a = 0` is West/East `Y=40.0`, `a = 1` is North `|X|=58.0`)
    for q_name, px0, py0, t_start, t_end, is_nw in (
        ("NW", -58.00, 40.00, 180.0, 90.0, True),
        ("NE", 58.00, 40.00, 0.0, 90.0, False),
    ):
        def ell_pt(rx, ry, th_deg, z, _px=px0, _py=py0):
            th = math.radians(th_deg)
            return (_px + rx * math.cos(th), _py + ry * math.sin(th), z)

        # Tier-1 (`rx: 0..10.8, ry: 0..12.8`, Z_we=1.2..7.5 -> Z_n=1.2..8.4)
        # Tier-2 (`rx: 10.8..26.75, ry: 12.8..24.0`, Z_we=10.5..19.47 -> Z_n=14.4..20.7)
        # Tier-3 (`rx: 20.5..29.0, ry: 23.0..41.6`, Z_we=21.5..34.4 -> Z_n=21.5..34.4, tapering gently into West/East upper corner at a->0)
        tier_defs = [
            (t1_n, (0.0, 10.80), (0.0, 12.80), (1.20, 7.50), (1.20, 8.40), 0.50),
            (t2_n, (10.80, 26.75), (12.80, 24.00), (10.50, 19.47), (14.40, 20.70), 9.70),
            (t3_n, (21.00, 29.50), (23.00, 41.60), (20.80, 31.80), (21.50, 34.40), 20.00),
        ]

        # Toe wall Z=0..1.20 along front quadrant rim
        for j in range(n_seg):
            ta = t_start + (t_end - t_start) * (j / n_seg)
            tb = t_start + (t_end - t_start) * ((j + 1) / n_seg)
            p_f0, p_f1 = ell_pt(0.0, 0.0, ta, 0.0), ell_pt(0.0, 0.0, tb, 0.0)
            p_b0, p_b1 = ell_pt(0.25, 0.25, ta, 1.20), ell_pt(0.25, 0.25, tb, 1.20)
            if is_nw:
                qb.add_quad(p_f1, p_f0, p_b0, p_b1, cg)
            else:
                qb.add_quad(p_f0, p_f1, p_b1, p_b0, cg)

        # Curved concrete tiers + radial yellow stair sector (center wedge j in 6..7)
        for ti, (n_s, (rx0, rx1), (ry0, ry1), (zw0, zw1), (zn0, zn1), z_sof0) in enumerate(tier_defs):
            for j in range(n_seg):
                ta = t_start + (t_end - t_start) * (j / n_seg)
                tb = t_start + (t_end - t_start) * ((j + 1) / n_seg)
                t_mid = 0.5 * (ta + tb)
                aa = abs(t_mid - (180.0 if is_nw else 0.0)) / 90.0
                # Center radial stair aisle around j==6..7 (|t_mid - 45/135| < 5 deg)
                is_stair_seg = (j == 6)
                t_mat = ys if is_stair_seg else cg

                for s in range(n_s):
                    u0, u1 = s / n_s, (s + 1) / n_s
                    rxa, rxb = rx0 + (rx1 - rx0) * u0, rx0 + (rx1 - rx0) * u1
                    rya, ryb = ry0 + (ry1 - ry0) * u0, ry0 + (ry1 - ry0) * u1
                    za = (zw0 + (zw1 - zw0) * u0) * (1.0 - aa) + (zn0 + (zn1 - zn0) * u0) * aa
                    zb = (zw0 + (zw1 - zw0) * u1) * (1.0 - aa) + (zn0 + (zn1 - zn0) * u1) * aa

                    q_f0 = ell_pt(rxa, rya, ta, za)
                    q_f1 = ell_pt(rxa, rya, tb, za)
                    q_r0 = ell_pt(rxa, rya, ta, zb)
                    q_r1 = ell_pt(rxa, rya, tb, zb)
                    q_t0 = ell_pt(rxb, ryb, ta, zb)
                    q_t1 = ell_pt(rxb, ryb, tb, zb)
                    if is_nw:
                        qb.add_quad(q_f1, q_f0, q_r0, q_r1, cg)
                        qb.add_quad(q_r1, q_r0, q_t0, q_t1, t_mat)
                    else:
                        qb.add_quad(q_f0, q_f1, q_r1, q_r0, cg)
                        qb.add_quad(q_r0, q_r1, q_t1, q_t0, t_mat)

                    # Populate GPU-instanced curved seats cleanly on this step tread (skip yellow stair seg!)
                    if not is_stair_seg and s >= 0:
                        um = (s + 0.44) / n_s
                        rxm = rx0 + (rx1 - rx0) * um
                        rym = ry0 + (ry1 - ry0) * um
                        # Arc length across sector [ta..tb]
                        avg_r = 0.5 * (rxm + rym)
                        arc_len = abs(math.radians(tb - ta)) * max(0.5, avg_r)
                        n_arc = max(1, int(arc_len / SEAT_LAT_PITCH))
                        for k in range(n_arc):
                            tu = (k + 0.5) / n_arc
                            th_d = ta + (tb - ta) * tu
                            a_loc = abs(th_d - (180.0 if is_nw else 0.0)) / 90.0
                            pz = (zw0 + (zw1 - zw0) * u1) * (1.0 - a_loc) + (zn0 + (zn1 - zn0) * u1) * a_loc
                            th_rad = math.radians(th_d)
                            px = px0 + rxm * math.cos(th_rad)
                            py = py0 + rym * math.sin(th_rad)
                            # Keep strict margin away from yellow stair sector borders & stand joins
                            stair_t0 = t_start + (t_end - t_start) * (6 / n_seg)
                            stair_t1 = t_start + (t_end - t_start) * (7 / n_seg)
                            if min(abs(th_d - stair_t0), abs(th_d - stair_t1)) * (math.pi / 180.0) * max(1.0, avg_r) < 0.25:
                                continue
                            # Inward normal on ellipse points smoothly toward pitch interior
                            nx = -(math.cos(th_rad) / max(0.6, rxm))
                            ny = -(math.sin(th_rad) / max(0.6, rym))
                            rot_z = math.atan2(ny, nx) - 0.5 * math.pi
                            c_pts.append((px, py, pz))
                            c_rots.append((0.0, 0.0, rot_z))

                # Tier soffit underside + fascia lip + curved outer enclosure wall (brick + glazed media + dark acoustic)
                s_p0 = ell_pt(rx0, ry0, ta, z_sof0)
                s_p1 = ell_pt(rx0, ry0, tb, z_sof0)
                z_sof1 = (zw1 * (1.0 - aa) + zn1 * aa) - 0.90
                s_q0 = ell_pt(rx1, ry1, ta, z_sof1)
                s_q1 = ell_pt(rx1, ry1, tb, z_sof1)
                if is_nw:
                    qb.add_quad(s_p0, s_p1, s_q1, s_q0, cd)
                else:
                    qb.add_quad(s_p1, s_p0, s_q0, s_q1, cd)

                # Front fascia beam for Tier 2 & Tier 3
                if ti >= 1:
                    f_bot = z_sof0
                    f_top = zw0 * (1.0 - aa) + zn0 * aa
                    f0 = ell_pt(rx0 - 0.3, ry0 - 0.3, ta, f_bot)
                    f1 = ell_pt(rx0 - 0.3, ry0 - 0.3, tb, f_bot)
                    f2 = ell_pt(rx0 - 0.3, ry0 - 0.3, tb, f_top)
                    f3 = ell_pt(rx0 - 0.3, ry0 - 0.3, ta, f_top)
                    if is_nw:
                        qb.add_quad(f1, f0, f3, f2, cg)
                    else:
                        qb.add_quad(f0, f1, f2, f3, cg)

            # Curved Quadrant Enclosure Walls closing seamlessly to Roof (`Z=0..40.6`, ZERO grey corner void!)
            # Outer perimeter ellipse matches West/East outer wall |X|=88.0 (rx=30.0) & North wall Y=82.2 (ry=42.2)
            for j in range(n_seg):
                ta = t_start + (t_end - t_start) * (j / n_seg)
                tb = t_start + (t_end - t_start) * ((j + 1) / n_seg)
                # Brick ground & mid-hull (Z=0..22), Executive Glass Ribbon (Z=22..37), Dark Acoustic top (Z=34.4..40.6)
                for z0, z1, emat, rx_e, ry_e in (
                    (0.0, 21.0, br, 30.0, 42.2),
                    (21.0, 34.4, gl, 29.8, 41.9),
                    (34.4, 37.2, gl, 29.6, 41.7),
                    (37.2, 40.6, ac, 29.8, 42.0),
                ):
                    o0 = ell_pt(rx_e, ry_e, ta, z0)
                    o1 = ell_pt(rx_e, ry_e, tb, z0)
                    o2 = ell_pt(rx_e, ry_e, tb, z1)
                    o3 = ell_pt(rx_e, ry_e, ta, z1)
                    i0 = ell_pt(rx_e - 0.5, ry_e - 0.5, ta, z0)
                    i1 = ell_pt(rx_e - 0.5, ry_e - 0.5, tb, z0)
                    i2 = ell_pt(rx_e - 0.5, ry_e - 0.5, tb, z1)
                    i3 = ell_pt(rx_e - 0.5, ry_e - 0.5, ta, z1)
                    if is_nw:
                        eb.add_quad(o0, o1, o2, o3, emat)
                        eb.add_quad(i1, i0, i3, i2, emat)
                    else:
                        eb.add_quad(o1, o0, o3, o2, emat)
                        eb.add_quad(i0, i1, i2, i3, emat)

    qb.build(col)
    eb.build(col)

    # Compact Angled NW & NE Corner LED Scoreboards suspended at Z=32.5m cleanly above Tier-3 under Roof Canopy
    sb_b = FastMeshBuilder("Corner_Scoreboards_NW_NE")
    for s_sign in (-1.0, 1.0):
        cx, cy, cz = s_sign * 71.0, 52.5, 32.5
        # Local frame: forward toward pitch center (0, 0)
        to_pitch = Vector((-cx, -cy, 0.0)).normalized()
        right = Vector((-to_pitch.y, to_pitch.x, 0.0))  # Right vector when facing scoreboard front
        w_h, h_h, d_h = 4.4, 2.1, 0.35

        def sb_pt(u_r, u_f, u_z):
            p = Vector((cx, cy, cz)) + right * u_r + to_pitch * u_f + Vector((0, 0, u_z))
            return (p.x, p.y, p.z)

        # Outer steel cabinet box
        corners = [
            sb_pt(-w_h, -d_h, -h_h), sb_pt(w_h, -d_h, -h_h), sb_pt(w_h, d_h, -h_h), sb_pt(-w_h, d_h, -h_h),
            sb_pt(-w_h, -d_h, h_h), sb_pt(w_h, -d_h, h_h), sb_pt(w_h, d_h, h_h), sb_pt(-w_h, d_h, h_h),
        ]
        sb_b.add_quad(corners[0], corners[3], corners[2], corners[1], sd)
        sb_b.add_quad(corners[4], corners[5], corners[6], corners[7], sd)
        sb_b.add_quad(corners[0], corners[1], corners[5], corners[4], sd)
        sb_b.add_quad(corners[2], corners[3], corners[7], corners[6], sc)  # LED face facing pitch!
        sb_b.add_quad(corners[3], corners[0], corners[4], corners[7], sd)
        sb_b.add_quad(corners[1], corners[2], corners[6], corners[5], sd)

        # Red glowing top/bottom bezel strips + twin steel roof hanger struts up to roof truss (Z=39.5)
        for z_bar in (-h_h - 0.14, h_h + 0.14):
            b_pts = [
                sb_pt(-w_h - 0.15, d_h + 0.02, z_bar - 0.10), sb_pt(w_h + 0.15, d_h + 0.02, z_bar - 0.10),
                sb_pt(w_h + 0.15, d_h + 0.02, z_bar + 0.10), sb_pt(-w_h - 0.15, d_h + 0.02, z_bar + 0.10),
            ]
            sb_b.add_quad(b_pts[0], b_pts[1], b_pts[2], b_pts[3], lr)
        for u_strut in (-2.8, 2.8):
            p_bot = sb_pt(u_strut, 0.0, h_h)
            p_top = sb_pt(u_strut, -0.3, 6.8)
            sb_b.add_cylinder(p_bot, p_top, 0.10, 6, sd)

    sb_b.build(col)
    print(f"Built seamless NW & NE 3-Tier Quadrants ({len(c_pts)} curved seats) + 2 Corner Scoreboards (East Giant Screen removed).")
    return c_pts, c_rots


def rebuild_west_east_and_corners_seats(mats, heroes, gn_tree, sock_map):
    col = bpy.data.collections["04_West_East_Stands"]
    remove_objects([
        "West_East_Seats_Red",
        "West_East_Seats_White",
        "Corner_Seats_Red",
        "West_Seats_Red",
        "West_Seats_White",
        "East_Seats_Red",
        "East_Seats_White",
        "Quadrants_Corners_Seats_Red",
    ])

    cg = mats["concrete_grey"]
    ys = mats["yellow_safety"]
    gl = mats["glass_dark"]
    ac = mats["acoustic_dark"]
    sd = mats["dark_steel"]

    wet = bpy.data.objects["West_East_Terracing"]
    mat_names = [m.name if m else "" for m in wet.data.materials]
    step_mats = {i for i, mn in enumerate(mat_names) if mn in ("MAT_Concrete_Grey", "MAT_Yellow_Safety")}
    bm_w = bmesh.new()
    bm_w.from_mesh(wet.data)
    mw_w = wet.matrix_world

    del_faces = []
    for f in bm_w.faces:
        wc = mw_w @ f.calc_center_median()
        ax = abs(wc.x)
        if f.material_index not in step_mats or abs(wc.y) > 39.38:
            continue
        # Fix upper bound: 19.65 clears ALL T2 steps (up to 19.47) cleanly with zero re-run duplicates!
        in_t1_steps = (57.95 <= ax <= 68.85) and (1.15 <= wc.z <= 7.65)
        in_t2_steps = (68.78 <= ax <= 84.78) and (10.20 <= wc.z <= 19.65)
        if in_t1_steps and any(abs(wc.y - vy) < 1.42 for vy in AISLE_YS_WE) and (ax >= 65.15 and wc.z <= 5.60):
            continue
        if in_t2_steps and any(abs(wc.y - vy) < 1.42 for vy in AISLE_YS_WE) and (ax >= 76.2 and wc.z <= 15.15):
            continue
        if in_t1_steps or in_t2_steps:
            del_faces.append(f)

    if del_faces:
        bmesh.ops.delete(bm_w, geom=del_faces, context="FACES")
    bm_w.normal_update()
    bm_w.to_mesh(wet.data)
    wet.data.update()
    bm_w.free()

    t1_n, t2_n = 34, 55
    t1_dr, t1_dz = (68.80 - 58.00) / t1_n, (7.50 - 1.20) / t1_n
    t2_dr, t2_dz = (84.75 - 68.80) / t2_n, (19.47 - 10.50) / t2_n

    wb = FastMeshBuilder("West_East_Steps_Tmp")
    y_pts = [-39.35]
    for vy in AISLE_YS_WE:
        y_pts.extend([vy - 1.25, vy - 0.70, vy + 0.70, vy + 1.25])
    y_pts = sorted(set(y_pts + [-35.80, 39.35]))

    for x_sign in (-1.0, 1.0):
        for i in range(len(y_pts) - 1):
            ya, yb = y_pts[i], y_pts[i + 1]
            mid_y = 0.5 * (ya + yb)
            is_aisle = any(abs(mid_y - ay) < 0.70 for ay in AISLE_YS_WE)
            in_vom = any(abs(mid_y - vy) < 1.25 for vy in AISLE_YS_WE)
            ym = ys if is_aisle else None
            in_sw_cut = (x_sign < 0.0 and yb <= -35.75)

            def p_we(r, z, _xs=x_sign, _ya=ya, _yb=yb):
                if _xs < 0.0:
                    return ((-r, _ya, z), (-r, _yb, z))
                return ((r, _yb, z), (r, _ya, z))

            if in_sw_cut:
                add_stepped_strip(wb, p_we, 58.00 + 14 * t1_dr, 1.20 + 14 * t1_dz, t1_dr, t1_dz, t1_n - 14, cg, cg, ym)
            elif in_vom:
                add_stepped_strip(wb, p_we, 58.00, 1.20, t1_dr, t1_dz, 10, cg, cg, ym)
                add_stepped_strip(wb, p_we, 58.00 + 23 * t1_dr, 1.20 + 23 * t1_dz, t1_dr, t1_dz, t1_n - 23, cg, cg, ym)
            else:
                add_stepped_strip(wb, p_we, 58.00, 1.20, t1_dr, t1_dz, t1_n, cg, cg, ym)

            if in_vom:
                add_stepped_strip(wb, p_we, 68.80, 10.50, t2_dr, t2_dz, 12, cg, cg, ym)
                add_stepped_strip(wb, p_we, 68.80 + 26 * t2_dr, 10.50 + 26 * t2_dz, t2_dr, t2_dz, t2_n - 26, cg, cg, ym)
            else:
                add_stepped_strip(wb, p_we, 68.80, 10.50, t2_dr, t2_dz, t2_n, cg, cg, ym)

        # Sleek dark glazed gallery & dark acoustic cladding replacing bare grey rear wall (|X|=84.7..87.2, Z=19.5..36.0)
        gx0, gx1 = (-87.20, -84.70) if x_sign < 0 else (84.70, 87.20)
        wb.add_box(gx0, gx1, -39.8, 39.8, 19.45, 23.20, gl)
        wb.add_box(gx0, gx1, -39.8, 39.8, 23.20, 36.10, ac)
        for my in range(-36, 40, 4):
            mx0, mx1 = (-84.74, -84.58) if x_sign < 0 else (84.58, 84.74)
            wb.add_box(mx0, mx1, my - 0.08, my + 0.08, 19.45, 36.05, sd)

    tmp_steps = wb.build(col)
    bm_target = bmesh.new()
    bm_target.from_mesh(wet.data)
    bm_src = bmesh.new()
    bm_src.from_mesh(tmp_steps.data)
    mat_index_map = {}
    for s_idx, smat in enumerate(tmp_steps.data.materials):
        if smat is None:
            continue
        t_idx = next((ti for ti, tm in enumerate(wet.data.materials) if tm == smat), -1)
        if t_idx < 0:
            wet.data.materials.append(smat)
            t_idx = len(wet.data.materials) - 1
        mat_index_map[s_idx] = t_idx

    vmap = {v.index: bm_target.verts.new(v.co) for v in bm_src.verts}
    bm_target.verts.ensure_lookup_table()
    for f in bm_src.faces:
        nf = bm_target.faces.new([vmap[v.index] for v in f.verts])
        nf.material_index = mat_index_map.get(f.material_index, 0)
    bm_target.normal_update()
    bm_target.to_mesh(wet.data)
    wet.data.update()
    bm_target.free()
    bm_src.free()
    remove_objects(["West_East_Steps_Tmp"])

    # West ("STRETFORD END") & East ("MUFC" continuous center-to-wings) 89 rows per side
    bm_se = build_text_mask_grid("STRETFORD END", col_scale=1, gap_cols=1, space_cols=3)
    bm_mu = build_text_mask_grid("MU", col_scale=2, gap_cols=2, space_cols=4)
    bm_fc = build_text_mask_grid("FC", col_scale=2, gap_cols=2, space_cols=4)

    n_y_cols = int(round((39.15 - (-39.15)) / SEAT_LAT_PITCH))
    se_start_col = (n_y_cols - len(bm_se)) // 2

    def build_we_side(side_sign):
        r_pts, w_pts = [], []
        for tier_idx, (n_r, r0, dr, z0, dz, vom_range) in enumerate((
            (t1_n, 58.00, t1_dr, 1.20, t1_dz, range(10, 23)),
            (t2_n, 68.80, t2_dr, 10.50, t2_dz, range(12, 26)),
        )):
            for r in range(n_r):
                px = side_sign * (r0 + (r + 0.44) * dr)
                pz = z0 + (r + 1) * dz
                in_vom_row = r in vom_range
                t2_row_from_top = 39 - r
                for ci in range(n_y_cols):
                    py = -39.15 + (ci + 0.5) * SEAT_LAT_PITCH
                    if abs(py) > 39.05:
                        continue
                    if any(abs(py - ay) < AISLE_SEAT_EXCLUSION for ay in AISLE_YS_WE):
                        continue
                    if in_vom_row and any(abs(py - vy) < 1.42 for vy in AISLE_YS_WE):
                        continue
                    if side_sign < 0 and tier_idx == 0 and py <= -35.65 and r < 14:
                        continue

                    is_w = False
                    if tier_idx == 1 and 0 <= t2_row_from_top < 7:
                        if side_sign < 0:
                            if is_letter_pixel(bm_se, ci - se_start_col, t2_row_from_top):
                                is_w = True
                        else:
                            mu_c = int(round((22.5 + 0.5 * len(bm_mu) * SEAT_LAT_PITCH - py) / SEAT_LAT_PITCH))
                            fc_c = int(round((-22.5 + 0.5 * len(bm_fc) * SEAT_LAT_PITCH - py) / SEAT_LAT_PITCH))
                            if is_letter_pixel(bm_mu, mu_c, t2_row_from_top) or is_letter_pixel(bm_fc, fc_c, t2_row_from_top):
                                is_w = True
                    (w_pts if is_w else r_pts).append((px, py, pz))
        return r_pts, w_pts

    w_red, w_white = build_we_side(-1.0)
    e_red, e_white = build_we_side(1.0)

    create_gn_seat_emitter(col, "West_Seats_Red", w_red, heroes["Hero_Seat_Red"], gn_tree, sock_map, base_rot_z=-0.5 * math.pi)
    create_gn_seat_emitter(col, "West_Seats_White", w_white, heroes["Hero_Seat_White"], gn_tree, sock_map, base_rot_z=-0.5 * math.pi)
    create_gn_seat_emitter(col, "East_Seats_Red", e_red, heroes["Hero_Seat_Red"], gn_tree, sock_map, base_rot_z=0.5 * math.pi)
    create_gn_seat_emitter(col, "East_Seats_White", e_white, heroes["Hero_Seat_White"], gn_tree, sock_map, base_rot_z=0.5 * math.pi)

    # Rebuild NW/NE 3-tier Quadrants + East Screen removal + Corner Scoreboards
    corner_pts, corner_rots = build_seamless_nw_ne_quadrants_and_scoreboards(col, mats)

    # Corner_SW & Corner_SE curved seats matching exact step formula
    c_steps = 18
    for px0, py0, t_start, t_end, is_sw in (
        (-58.00, -40.00, 180.0, 270.0, True),
        (58.00, -40.00, 270.0, 360.0, False),
    ):
        for s in range(1, c_steps):
            rx = ((s + 0.44) / c_steps) * 11.20
            ry = ((s + 0.44) / c_steps) * 17.60
            approx_r = 0.5 * (rx + ry)
            arc_tot = 0.5 * math.pi * approx_r
            n_c = max(3, int(arc_tot / SEAT_LAT_PITCH))
            for k in range(n_c):
                th_deg = t_start + (k + 0.5) * (t_end - t_start) / n_c
                if abs(th_deg - 0.5 * (t_start + t_end)) < 2.6:
                    continue
                th = math.radians(th_deg)
                x = px0 + rx * math.cos(th)
                y = py0 + ry * math.sin(th)
                a = abs(th_deg - 270.0) / 90.0
                z_top = 11.10 + (7.50 - 11.10) * a
                pz = 1.20 + (s / c_steps) * (z_top - 1.20)
                if is_sw:
                    s_d, t_d = diag_coords(x, y)
                    if abs(t_d) < 3.4 and pz < 4.5:
                        continue
                if (not is_sw) and (302.0 <= th_deg <= 322.0) and s < 8:
                    continue
                nx = -(math.cos(th) / max(0.5, rx))
                ny = -(math.sin(th) / max(0.5, ry))
                rot_z = math.atan2(ny, nx) - 0.5 * math.pi
                corner_pts.append((x, y, pz))
                corner_rots.append((0.0, 0.0, rot_z))

    create_gn_seat_emitter(
        col,
        "Quadrants_Corners_Seats_Red",
        corner_pts,
        heroes["Hero_Seat_Red"],
        gn_tree,
        sock_map,
        base_rot_z=0.0,
        rot_vecs=corner_rots,
    )

    normalize_collection(col)
    print(f"[04_West_East_Stands] West 89r: {len(w_red)}+{len(w_white)}, East 89r: {len(e_red)}+{len(e_white)}, NW/NE/SW/SE curved: {len(corner_pts)}")
    return len(w_red), len(w_white), len(e_red), len(e_white), len(corner_pts)


def compact_gpu_instancing_glb(glb_path):
    with open(glb_path, "rb") as f:
        magic, version, length = struct.unpack("<III", f.read(12))
        assert magic == 0x46546C67 and version == 2
        json_len, json_type = struct.unpack("<II", f.read(8))
        assert json_type == 0x4E4F534A
        gltf = json.loads(f.read(json_len).decode("utf-8"))
        bin_hdr = f.read(8)
        if not bin_hdr:
            return
        bin_len, bin_type = struct.unpack("<II", bin_hdr)
        assert bin_type == 0x004E4942
        old_bin = f.read(bin_len)

    accessors = gltf.get("accessors", [])
    bvs = gltf.get("bufferViews", [])
    drop_acc = set()

    for nd in gltf.get("nodes", []):
        ext = nd.get("extensions", {}).get("EXT_mesh_gpu_instancing")
        if not ext:
            continue
        attrs = ext.get("attributes", {})
        if "SCALE" in attrs:
            ai = attrs["SCALE"]
            acc = accessors[ai]
            bv = bvs[acc["bufferView"]]
            off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
            stride = bv.get("byteStride") or 12
            is_id = all(
                abs(sx - 1.0) <= 1e-4 and abs(sy - 1.0) <= 1e-4 and abs(sz - 1.0) <= 1e-4
                for sx, sy, sz in (struct.unpack_from("<3f", old_bin, off + i * stride) for i in range(acc["count"]))
            )
            if is_id:
                del attrs["SCALE"]
                drop_acc.add(ai)

        if "ROTATION" in attrs:
            ai = attrs["ROTATION"]
            acc = accessors[ai]
            bv = bvs[acc["bufferView"]]
            off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
            stride = bv.get("byteStride") or 16
            is_id = all(
                abs(rx) <= 1e-4 and abs(ry) <= 1e-4 and abs(rz) <= 1e-4 and abs(abs(rw) - 1.0) <= 1e-4
                for rx, ry, rz, rw in (struct.unpack_from("<4f", old_bin, off + i * stride) for i in range(acc["count"]))
            )
            if is_id:
                del attrs["ROTATION"]
                drop_acc.add(ai)

    if not drop_acc:
        return

    used_bv = set()
    for i, acc in enumerate(accessors):
        if i not in drop_acc and "bufferView" in acc:
            used_bv.add(acc["bufferView"])
    for img in gltf.get("images", []):
        if "bufferView" in img:
            used_bv.add(img["bufferView"])
    for m in gltf.get("meshes", []):
        for p in m.get("primitives", []):
            dr = p.get("extensions", {}).get("KHR_draco_mesh_compression")
            if dr and "bufferView" in dr:
                used_bv.add(dr["bufferView"])

    new_bin = bytearray()
    bv_map = {}
    new_bvs = []
    for bv_idx, bv in enumerate(bvs):
        if bv_idx not in used_bv:
            continue
        while len(new_bin) % 4 != 0:
            new_bin.append(0)
        new_off = len(new_bin)
        old_off = bv.get("byteOffset", 0)
        old_len = bv["byteLength"]
        new_bin.extend(old_bin[old_off : old_off + old_len])
        nbv = dict(bv)
        nbv["byteOffset"] = new_off
        bv_map[bv_idx] = len(new_bvs)
        new_bvs.append(nbv)

    while len(new_bin) % 4 != 0:
        new_bin.append(0)

    acc_map = {}
    new_accs = []
    for i, acc in enumerate(accessors):
        if i in drop_acc:
            continue
        nacc = dict(acc)
        if "bufferView" in nacc:
            nacc["bufferView"] = bv_map[nacc["bufferView"]]
        acc_map[i] = len(new_accs)
        new_accs.append(nacc)

    def remap_dict(d):
        return {k: acc_map[v] for k, v in d.items() if v in acc_map}

    for nd in gltf.get("nodes", []):
        ext = nd.get("extensions", {}).get("EXT_mesh_gpu_instancing")
        if ext and "attributes" in ext:
            ext["attributes"] = remap_dict(ext["attributes"])
    for m in gltf.get("meshes", []):
        for p in m.get("primitives", []):
            if "attributes" in p:
                p["attributes"] = remap_dict(p["attributes"])
            if "indices" in p and p["indices"] in acc_map:
                p["indices"] = acc_map[p["indices"]]
    for sk in gltf.get("skins", []):
        if "inverseBindMatrices" in sk and sk["inverseBindMatrices"] in acc_map:
            sk["inverseBindMatrices"] = acc_map[sk["inverseBindMatrices"]]
    for anim in gltf.get("animations", []):
        for s in anim.get("samplers", []):
            if s.get("input") in acc_map:
                s["input"] = acc_map[s["input"]]
            if s.get("output") in acc_map:
                s["output"] = acc_map[s["output"]]
    for img in gltf.get("images", []):
        if "bufferView" in img:
            img["bufferView"] = bv_map[img["bufferView"]]
    for m in gltf.get("meshes", []):
        for p in m.get("primitives", []):
            dr = p.get("extensions", {}).get("KHR_draco_mesh_compression")
            if dr and "bufferView" in dr:
                dr["bufferView"] = bv_map[dr["bufferView"]]

    gltf["accessors"] = new_accs
    gltf["bufferViews"] = new_bvs
    if gltf.get("buffers"):
        gltf["buffers"][0]["byteLength"] = len(new_bin)

    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4 != 0:
        json_bytes += b" "

    total_len = 12 + 8 + len(json_bytes) + 8 + len(new_bin)
    with open(glb_path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total_len))
        f.write(struct.pack("<II", len(json_bytes), 0x4E4F534A))
        f.write(json_bytes)
        f.write(struct.pack("<II", len(new_bin), 0x004E4942))
        f.write(new_bin)


def export_stand_glb(col_name, filepath):
    col = bpy.data.collections[col_name]
    hidden_state = {}
    unique_tris = 0
    for o in col.all_objects:
        if o is None:
            continue
        hidden_state[o] = (o.hide_viewport, o.hide_render)
        if o.name.startswith("COL_"):
            o.hide_viewport = False
            o.hide_render = False
        if o.type == "MESH" and not o.name.startswith("COL_"):
            gn_mod = next((m for m in o.modifiers if m.type == "NODES"), None)
            if gn_mod is None:
                o.data.calc_loop_triangles()
                unique_tris += len(o.data.loop_triangles)

    for o in col.all_objects:
        if o and o.type == "MESH" and any(m.type == "NODES" for m in o.modifiers):
            hero_name = "Hero_Seat_White" if "White" in o.name else "Hero_Seat_Red"
            h_obj = bpy.data.objects.get(hero_name)
            if h_obj and h_obj.type == "MESH":
                h_obj.data.calc_loop_triangles()
                unique_tris += len(h_obj.data.loop_triangles)

    bpy.context.view_layer.update()
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format="GLB",
        collection=col_name,
        use_selection=False,
        export_gn_mesh=True,
        export_gpu_instances=True,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
    )
    compact_gpu_instancing_glb(filepath)

    for o, (hv, hr) in hidden_state.items():
        o.hide_viewport, o.hide_render = hv, hr
    bpy.context.view_layer.update()

    with open(filepath, "rb") as f:
        f.seek(12)
        jl = struct.unpack("<I", f.read(4))[0]
        f.seek(20)
        gltf = json.loads(f.read(jl).decode("utf-8"))
    inst_cnt = 0
    for nd in gltf.get("nodes", []):
        ext = nd.get("extensions", {}).get("EXT_mesh_gpu_instancing")
        if ext and ext.get("attributes"):
            first_ai = next(iter(ext["attributes"].values()))
            inst_cnt += gltf["accessors"][first_ai]["count"]
    assert "EXT_mesh_gpu_instancing" in gltf.get("extensionsUsed", []) and inst_cnt > 0, (
        f"Missing EXT_mesh_gpu_instancing in {filepath} (inst_cnt={inst_cnt})"
    )

    sz_kb = os.path.getsize(filepath) / 1024.0
    print(f"EXPORTED {filepath} -> {sz_kb:.1f} KB | unique_tris={unique_tris} | glb_instances={inst_cnt:,} (budget <= 150,000)")
    return sz_kb, unique_tris


def main():
    if os.path.normcase(os.path.normpath(bpy.data.filepath or "")) != os.path.normcase(os.path.normpath(UPGRADE_V2)):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    if "--export-only" not in sys.argv:
        base_mats = ensure_step3_materials()
        mats = ensure_v3_materials(base_mats)

        heroes = ensure_assets_and_hero_seats(mats)
        gn_tree, sock_map = ensure_gn_stadium_seats_tree()

        nr, nw = rebuild_north_terracing_and_seats(mats, heroes, gn_tree, sock_map)
        sr, sw = rebuild_south_terracing_and_seats(mats, heroes, gn_tree, sock_map)
        wr, ww, er, ew, cr = rebuild_west_east_and_corners_seats(mats, heroes, gn_tree, sock_map)

        grand_total = nr + nw + sr + sw + wr + ww + er + ew + cr
        print(f"=== V3.1 UPGRADED SEAT SUMMARY ===")
        print(f"  North (102 rows):          {nr + nw:,} ({nr:,} red + {nw:,} white 'MANCHESTER UNITED')")
        print(f"  West  (89 rows):           {wr + ww:,} ({wr:,} red + {ww:,} white 'STRETFORD END')")
        print(f"  East  (89 rows):           {er + ew:,} ({er:,} red + {ew:,} white 'MUFC')")
        print(f"  South (48 rows):           {sr + sw:,} ({sr:,} red + {sw:,} white 'MUFC')")
        print(f"  NW/NE/SW/SE Quadrants:     {cr:,}")
        print(f"  GRAND TOTAL SEATS:         {grand_total:,}")

        bpy.context.view_layer.update()
        bpy.ops.wm.save_as_mainfile(filepath=UPGRADE_V2)

    if "--no-export" not in sys.argv:
        export_stand_glb("02_North_Stand", EXPORT_NORTH)
        export_stand_glb("03_South_Stand", EXPORT_SOUTH)
        export_stand_glb("04_West_East_Stands", EXPORT_WE)
    print("V3.1 UPGRADE COMPLETE!")


if __name__ == "__main__":
    main()
