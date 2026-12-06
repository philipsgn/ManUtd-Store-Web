"""
Clean Rebuild v2 — Module M02: 02_North_Stand (Sir Alex Ferguson Stand + Continuous NW/NE Curved Quadrants)
Loads blender/scenes/old_trafford_v2_master.blend (keeps 01_Pitch untouched), clears only 02_North_Stand,
builds:
1. Straight 3-tier North Stand bowl (X[-58.5, +58.5], Y[+40.0..+84.0], Z[-0.35..+35.0]) with:
   - Flush M01 <-> M02 toe parapet behind North LED wall
   - 5 REAL Hollow Vomitory cutouts (Tier 1 & Tier 2) at X = -30, -15, 0, +15, +30m opening to Concourse void
   - Yellow-striped walking aisles every 15m
   - Open Mid-Level Executive VIP Gallery bay at X[-9, +9] + LED fascia
   - Crisp white seat-pixel mosaic 'MANCHESTER UNITED' on upper Tier 2
2. Seamless 90-deg NW & NE Curved Quadrants swept from exact pivots C_NW=(-58.5,+40.0) and C_NE=(+58.5,+40.0)
   with 0.000m vertex match at X=+/-58.5 and clean M03 docking edge at Y=+40.0, plus 2 perforated red
   Spiral Stair Towers + elevated Skybridges (ref_09, ref_16).
3. Authentic North Exterior Facade at Y=+84.0 (ref_02, ref_24):
   - Open hollow Museum & Suite Lobby portals (X[-12.5,-2.5] & [+2.5,+12.5])
   - Curtain glass wall, twin corrugated silver semi-cylinders + steel tie struts, twin red columns,
     cantilevered entrance canopy, bronze Sir Alex Ferguson statue on granite plinth, & signage.

Saves master .blend and exports ONLY 02_North_Stand -> public/models/stadium/02_north_stand.glb (Draco, +Y Up).
"""

import math
import os
import sys
import bpy
from mathutils import Vector

SCRIPT_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from build_v2_m01_pitch import (
    FastMeshBuilder,
    MASTER_BLEND,
    add_3d_text,
    add_empty,
    make_mat,
)

EXPORT_GLB = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\02_north_stand.glb"

# 5x5 Uppercase Seat-Pixel Bitmap Font (reads left-to-right when viewed from South pitch)
FONT_5X5 = {
    "A": ["01110", "10001", "11111", "10001", "10001"],
    "C": ["01111", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "11110", "10000", "11111"],
    "H": ["10001", "10001", "11111", "10001", "10001"],
    "I": ["111",   "010",   "010",   "010",   "111"],
    "M": ["10001", "11011", "10101", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001"],
    "R": ["11110", "10001", "11110", "10100", "10010"],
    "S": ["01111", "10000", "01110", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "01110"],
    " ": ["00",    "00",    "00",    "00",    "00"],
}


def clear_collection(col):
    for obj in list(col.objects):
        data = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        if data and data.users == 0:
            if isinstance(data, bpy.types.Mesh):
                bpy.data.meshes.remove(data)
            elif isinstance(data, bpy.types.Curve):
                bpy.data.curves.remove(data)


def ensure_m02_materials():
    return {
        "red": make_mat("MAT_ManUtd_Red", (0.78, 0.055, 0.04), roughness=0.36, metallic=0.12),
        "seat_red": make_mat("MAT_Seat_Red", (0.76, 0.055, 0.04), roughness=0.42, metallic=0.05),
        "seat_back_red": make_mat("MAT_Seat_Back_Red", (0.56, 0.038, 0.028), roughness=0.52, metallic=0.05),
        "seat_white": make_mat("MAT_Seat_White", (0.95, 0.95, 0.94), roughness=0.38, metallic=0.05),
        "concrete_dark": make_mat("MAT_Concrete_Dark", (0.14, 0.15, 0.17), roughness=0.86),
        "concrete_grey": make_mat("MAT_Concrete_Grey", (0.42, 0.43, 0.44), roughness=0.84),
        "concrete_step": make_mat("MAT_Concrete_Step", (0.58, 0.56, 0.52), roughness=0.82),
        "step_yellow": make_mat("MAT_Step_Yellow", (0.92, 0.72, 0.08), roughness=0.65),
        "brick": make_mat("MAT_Brick_Industrial", (0.34, 0.11, 0.075), roughness=0.88),
        "silver": make_mat("MAT_Silver_Cladding", (0.64, 0.67, 0.70), roughness=0.34, metallic=0.72),
        "louver": make_mat("MAT_Louver_Dark", (0.12, 0.13, 0.15), roughness=0.55, metallic=0.65),
        "steel_dark": make_mat("MAT_Dark_Steel", (0.08, 0.09, 0.11), roughness=0.38, metallic=0.80),
        "steel_brushed": make_mat("MAT_Brushed_Steel", (0.68, 0.70, 0.73), roughness=0.28, metallic=0.88),
        "glass_dark": make_mat("MAT_Glass_North_Dark", (0.14, 0.22, 0.28), roughness=0.08, metallic=0.15, alpha=0.42),
        "led_red": make_mat("MAT_LED_Ribbon_Red", (0.76, 0.05, 0.04), roughness=0.30, emission=(0.82, 0.06, 0.04), emission_strength=1.4),
        "led_white": make_mat("MAT_LED_Text_White", (0.95, 0.95, 0.95), roughness=0.25, emission=(0.95, 0.95, 0.95), emission_strength=1.6),
        "bronze": make_mat("MAT_Bronze_Statue", (0.28, 0.20, 0.12), roughness=0.42, metallic=0.82),
        "granite": make_mat("MAT_Granite_Plinth", (0.10, 0.10, 0.11), roughness=0.45, metallic=0.10),
        "white_fascia": make_mat("MAT_White_Canopy", (0.88, 0.88, 0.87), roughness=0.55),
    }


def add_stepped_strip(mb, p_fn, r0, z0, dr, dz, n_steps, mat_riser, mat_tread, rail_front=False, mat_rail=None):
    """Builds a stepped concrete riser + tread profile between two span endpoints returned by p_fn(r, z)."""
    for s in range(n_steps):
        ra = r0 + s * dr
        rb = ra + dr
        za = z0 + s * dz
        zb = za + dz
        # Vertical riser
        pa0, pa1 = p_fn(ra, za)
        pb0, pb1 = p_fn(ra, zb)
        mb.add_quad(pa0, pa1, pb1, pb0, mat_riser)
        # Horizontal tread
        pc0, pc1 = p_fn(rb, zb)
        mb.add_quad(pb0, pb1, pc1, pc0, mat_tread)


def build_north_straight_bowl(col, mats):
    """
    Straight 3-tier North Stand (X[-58.50, +58.50], Y[+40.00..+84.00], Z[-0.35..+35.00]).
    Includes hollow Tier 1 & Tier 2 Vomitory tunnels, yellow walking aisles, open Center VIP Gallery,
    and MANCHESTER UNITED white seat-pixel mosaic on Tier 2.
    """
    nb = FastMeshBuilder("North_Bowl_Tiers")

    # 1. Flush M01 <-> M02 Toe Wall behind North LED board (Y = 40.35..41.00, Z = -0.35..+1.05)
    nb.add_box(-58.50, 58.50, 40.35, 41.00, -0.35, 1.05, mats["concrete_dark"])
    # Front parapet steel guardrail
    nb.add_box(-58.50, 58.50, 40.88, 40.96, 1.05, 1.32, mats["steel_brushed"])

    # Partition X intervals cleanly around 7 yellow aisles (+/-45, +/-30, +/-15, 0) width 1.20m
    # Vomitory centers at X = -30, -15, 0, +15, +30 (opening width 2.80m centered on aisle!)
    vom_xs = (-30.0, -15.0, 0.0, 15.0, 30.0)
    aisle_xs = (-45.0, -30.0, -15.0, 0.0, 15.0, 30.0, 45.0)

    # Compute pure seat intervals vs aisle/vomitory intervals along X[-58.50, +58.50]
    # Aisle width = 1.20m ([ax-0.6, ax+0.6]), Vomitory bay width = 2.80m ([vx-1.4, vx+1.4])
    x_points = [-58.50]
    for ax in aisle_xs:
        if ax in vom_xs:
            x_points.extend([ax - 1.40, ax - 0.60, ax + 0.60, ax + 1.40])
        else:
            x_points.extend([ax - 0.60, ax + 0.60])
    x_points.append(58.50)

    # --- TIER 1: Y=41.00..65.00 (24m), Z=1.05..10.65 (9.60m), 24 steps (1.00m x 0.40m) ---
    t1_r0, t1_z0, t1_dr, t1_dz, t1_n = 41.00, 1.05, 1.00, 0.40, 24
    for i in range(len(x_points) - 1):
        xa, xb = x_points[i], x_points[i + 1]
        mid_x = 0.5 * (xa + xb)
        is_aisle = any(abs(mid_x - ax) < 0.60 for ax in aisle_xs)
        in_vom_zone = any(abs(mid_x - vx) < 1.40 for vx in vom_xs)

        def p_fn(y, z, _xa=xa, _xb=xb):
            return ((_xa, y, z), (_xb, y, z))

        if in_vom_zone:
            # Split Tier 1 below vomitory (steps 0..5 -> Y=41..47) and above vomitory (steps 12..23 -> Y=53..65)
            mat_t = mats["step_yellow"] if is_aisle else mats["seat_red"]
            mat_r = mats["concrete_step"] if is_aisle else mats["seat_back_red"]
            add_stepped_strip(nb, p_fn, t1_r0, t1_z0, t1_dr, t1_dz, 6, mat_r, mat_t)
            add_stepped_strip(nb, p_fn, t1_r0 + 12 * t1_dr, t1_z0 + 12 * t1_dz, t1_dr, t1_dz, 12, mat_r, mat_t)
        else:
            mat_t = mats["step_yellow"] if is_aisle else mats["seat_red"]
            mat_r = mats["concrete_step"] if is_aisle else mats["seat_back_red"]
            add_stepped_strip(nb, p_fn, t1_r0, t1_z0, t1_dr, t1_dz, t1_n, mat_r, mat_t)

    # 5 REAL Hollow Recessed Tier-1 Vomitory Tunnels opening cleanly into North Concourse void (no jutting boxes!)
    for vx in vom_xs:
        vx0, vx1 = vx - 1.40, vx + 1.40
        # Walkable tunnel floor sloping gently from step 6 mouth (Y=47.0, Z=3.45) back into Concourse (Y=55.5, Z=3.20)
        nb.add_quad((vx0, 47.0, 3.45), (vx1, 47.0, 3.45), (vx1, 55.5, 3.20), (vx0, 55.5, 3.20), mats["concrete_step"])
        # Sloped concrete cheek walls flanking approach Y=47..53 + steel safety rail along seat edge
        for wx0, wx1 in ((vx0 - 0.16, vx0), (vx1, vx1 + 0.16)):
            nb.add_quad((wx0, 47.0, 3.45), (wx1, 47.0, 3.45), (wx1, 53.0, 5.85), (wx0, 53.0, 5.85), mats["concrete_grey"])
            nb.add_quad((wx0, 47.0, 3.45), (wx0, 53.0, 5.85), (wx0, 53.0, 3.20), (wx0, 47.0, 3.20), mats["concrete_dark"])
            nb.add_quad((wx1, 47.0, 3.45), (wx1, 53.0, 5.85), (wx1, 53.0, 3.20), (wx1, 47.0, 3.20), mats["concrete_dark"])
            nb.add_box(wx0, wx1, 52.8, 55.5, 3.20, 6.05, mats["concrete_dark"])
            nb.add_cylinder((0.5 * (wx0 + wx1), 47.0, 4.30), (0.5 * (wx0 + wx1), 53.0, 6.70), 0.04, 6, mats["steel_brushed"])
            nb.add_cylinder((0.5 * (wx0 + wx1), 47.0, 3.45), (0.5 * (wx0 + wx1), 47.0, 4.30), 0.04, 6, mats["steel_brushed"])
            nb.add_cylinder((0.5 * (wx0 + wx1), 53.0, 5.85), (0.5 * (wx0 + wx1), 53.0, 6.70), 0.04, 6, mats["steel_brushed"])
        # Recessed tunnel portal lintel & soffit tucked strictly under step 12..15 (Y=52.8..55.5, Z=5.65..6.05)
        nb.add_box(vx0 - 0.16, vx1 + 0.16, 52.8, 55.5, 5.65, 6.05, mats["concrete_grey"])
        nb.add_box(vx0, vx1, 52.72, 52.85, 5.52, 5.72, mats["red"])

    # Tier 1 Structural Underside Soffit (leaves open Concourse undercroft Y=50..65, Z=0..5+)
    nb.add_quad((-58.50, 41.00, 0.25), (58.50, 41.00, 0.25), (58.50, 65.00, 9.85), (-58.50, 65.00, 9.85), mats["concrete_dark"])
    # Back parapet wall behind Tier 1 & below VIP level
    nb.add_box(-58.50, 58.50, 64.50, 65.20, 10.65, 11.40, mats["concrete_grey"])

    # --- MID-LEVEL EXECUTIVE VIP RIBBON & GLAZED BAY (Z = 10.65..15.00) ---
    # Glowing red LED ribbon beam projecting forward slightly at Y=61.3..61.6, Z=10.80..11.65
    nb.add_box(-58.50, 58.50, 61.35, 65.20, 10.65, 11.65, mats["concrete_dark"])
    nb.add_quad((-58.0, 61.33, 10.75), (58.0, 61.33, 10.75), (58.0, 61.33, 11.58), (-58.0, 61.33, 11.58), mats["led_red"])
    # Glazed VIP Box strip (Y=62.5, Z=11.65..14.15) — semi-transparent glass + mullions, left HOLLOW behind center [-9,+9] for M11!
    nb.add_quad((-58.50, 62.50, 11.65), (58.50, 62.50, 11.65), (58.50, 62.50, 14.15), (-58.50, 62.50, 14.15), mats["glass_dark"])
    for mx in range(-58, 59, 2):
        nb.add_box(mx - 0.05, mx + 0.05, 62.42, 62.58, 11.65, 14.15, mats["steel_dark"])
    nb.add_box(-58.50, 58.50, 62.42, 62.58, 12.84, 12.96, mats["steel_dark"])
    # VIP backing closure outside center open portal X[-9,+9]
    nb.add_box(-58.50, -9.00, 64.80, 65.30, 11.65, 14.15, mats["concrete_dark"])
    nb.add_box(9.00, 58.50, 64.80, 65.30, 11.65, 14.15, mats["concrete_dark"])
    # Overhang bullnose slab carrying Tier 2 (Y=61.50..76.50, Z=14.15..15.00)
    nb.add_box(-58.50, 58.50, 61.50, 65.50, 14.15, 15.00, mats["concrete_dark"])

    # --- TIER 2: Y=61.50..76.50 (15m), Z=15.00..24.60 (9.60m), 20 steps (0.75m x 0.48m) ---
    t2_r0, t2_z0, t2_dr, t2_dz, t2_n = 61.50, 15.00, 0.75, 0.48, 20
    for i in range(len(x_points) - 1):
        xa, xb = x_points[i], x_points[i + 1]
        mid_x = 0.5 * (xa + xb)
        is_aisle = any(abs(mid_x - ax) < 0.60 for ax in aisle_xs)
        in_vom_zone = any(abs(mid_x - vx) < 1.40 for vx in vom_xs)

        def p_fn2(y, z, _xa=xa, _xb=xb):
            return ((_xa, y, z), (_xb, y, z))

        if in_vom_zone:
            mat_t = mats["step_yellow"] if is_aisle else mats["seat_red"]
            mat_r = mats["concrete_step"] if is_aisle else mats["seat_back_red"]
            add_stepped_strip(nb, p_fn2, t2_r0, t2_z0, t2_dr, t2_dz, 6, mat_r, mat_t)
            add_stepped_strip(nb, p_fn2, t2_r0 + 11 * t2_dr, t2_z0 + 11 * t2_dz, t2_dr, t2_dz, 9, mat_r, mat_t)
        else:
            mat_t = mats["step_yellow"] if is_aisle else mats["seat_red"]
            mat_r = mats["concrete_step"] if is_aisle else mats["seat_back_red"]
            add_stepped_strip(nb, p_fn2, t2_r0, t2_z0, t2_dr, t2_dz, t2_n, mat_r, mat_t)

    # 5 Hollow Recessed Tier-2 Vomitory Tunnels (no jutting concrete caps)
    for vx in vom_xs:
        vx0, vx1 = vx - 1.40, vx + 1.40
        nb.add_quad((vx0, 66.0, 17.88), (vx1, 66.0, 17.88), (vx1, 71.5, 17.70), (vx0, 71.5, 17.70), mats["concrete_step"])
        nb.add_box(vx0 - 0.14, vx0, 69.3, 72.0, 17.70, 20.40, mats["concrete_dark"])
        nb.add_box(vx1, vx1 + 0.14, 69.3, 72.0, 17.70, 20.40, mats["concrete_dark"])
        nb.add_box(vx0 - 0.14, vx1 + 0.14, 69.3, 72.0, 20.05, 20.45, mats["concrete_grey"])

    # Tier 2 Seat-Mosaic White Lettering: shifted cleanly to top rows s=15..19 (well above Tier-2 vomitories!)
    # and packed strictly inside the 5 unobstructed 13.4m bays between yellow aisles (zero aisle cuts through letters!)
    def paint_word(word, x_origin, col_step_w):
        cols = []
        for ch in word:
            glyph = FONT_5X5[ch]
            for cx in range(len(glyph[0])):
                cols.append([int(glyph[r][cx]) for r in range(5)])
            cols.append([0, 0, 0, 0, 0])
        for c_idx, bits in enumerate(cols[:-1]):
            cx0 = x_origin + c_idx * col_step_w
            cx1 = cx0 + col_step_w * 0.90
            for row_idx in range(5):
                if bits[4 - row_idx] == 1:
                    step_s = 15 + row_idx
                    ry0 = t2_r0 + step_s * t2_dr - 0.02
                    ry1 = t2_r0 + (step_s + 1) * t2_dr - 0.04
                    rz0 = t2_z0 + step_s * t2_dz + 0.01
                    rz1 = t2_z0 + (step_s + 1) * t2_dz + 0.02
                    nb.add_quad((cx0, ry0, rz0), (cx1, ry0, rz0), (cx1, ry0, rz1), (cx0, ry0, rz1), mats["seat_white"])
                    nb.add_quad((cx0, ry0, rz1), (cx1, ry0, rz1), (cx1, ry1, rz1), (cx0, ry1, rz1), mats["seat_white"])

    paint_word("MAN",  -43.62, 0.72)
    paint_word("CHE",  -28.62, 0.72)
    paint_word("STER", -13.94, 0.56)
    paint_word("UNI",    1.80, 0.76)
    paint_word("TED",   16.38, 0.72)

    # Tier 2 Soffit + Upper Transition Beam
    nb.add_quad((-58.50, 61.50, 14.20), (58.50, 61.50, 14.20), (58.50, 76.50, 23.80), (-58.50, 76.50, 23.80), mats["concrete_dark"])
    nb.add_box(-58.50, 58.50, 71.50, 76.50, 24.40, 25.00, mats["concrete_grey"])

    # --- TIER 3: Y=71.50..83.50 (12m), Z=24.80..34.40 (9.60m), 16 steps (0.75m x 0.60m) ---
    t3_r0, t3_z0, t3_dr, t3_dz, t3_n = 71.50, 24.80, 0.75, 0.60, 16
    for i in range(len(x_points) - 1):
        xa, xb = x_points[i], x_points[i + 1]
        mid_x = 0.5 * (xa + xb)
        is_aisle = any(abs(mid_x - ax) < 0.60 for ax in aisle_xs)

        def p_fn3(y, z, _xa=xa, _xb=xb):
            return ((_xa, y, z), (_xb, y, z))

        mat_t = mats["step_yellow"] if is_aisle else mats["seat_red"]
        mat_r = mats["concrete_step"] if is_aisle else mats["seat_back_red"]
        add_stepped_strip(nb, p_fn3, t3_r0, t3_z0, t3_dr, t3_dz, t3_n, mat_r, mat_t)

    # Tier 3 Underside Soffit + Rear Roof Header Beam at exact Roof Datum Z = 35.00m
    nb.add_quad((-58.50, 71.50, 23.95), (58.50, 71.50, 23.95), (58.50, 83.50, 33.55), (-58.50, 83.50, 33.55), mats["concrete_dark"])
    nb.add_box(-58.50, 58.50, 83.40, 84.05, 34.00, 35.00, mats["concrete_grey"])

    nb.build(col)


def build_curved_corner(col, mats, name, pivot, theta_start_deg, theta_end_deg, tower_xy):
    """
    Sweeps the EXACT North Stand cross-section across 90 degrees around pivot (px, py)
    with 10 smooth angular facets:
    - NW Corner: pivot=(-58.5, +40.0), theta 90 deg (+Y North) -> 180 deg (-X West)
    - NE Corner: pivot=(+58.5, +40.0), theta 90 deg (+Y North) -> 0 deg (+X East)
    At Y=+40.00 (theta=180 / 0), Tier 1 & Tier 2 stay OPEN to dock with M03 West/East Stands,
    while Tier 3 (Z>24.6) closes cleanly with an angled silver/dark gable face (ref_03, ref_11).
    """
    cb = FastMeshBuilder(name)
    px, py = pivot
    n_seg = 10

    def pt_at(r, th_deg, z):
        th = math.radians(th_deg)
        return (px + r * math.cos(th), py + r * math.sin(th), z)

    for seg in range(n_seg):
        ta = theta_start_deg + (theta_end_deg - theta_start_deg) * seg / n_seg
        tb = theta_start_deg + (theta_end_deg - theta_start_deg) * (seg + 1) / n_seg
        # Keep consistent winding regardless of sweep direction (NW increases angle, NE decreases)
        if theta_end_deg < theta_start_deg:
            ta, tb = tb, ta

        # Toe Wall r=0.00..0.85, Z=-0.35..+1.05 + Steel Rail
        for r0, r1, z0, z1, m in (
            (0.00, 0.85, -0.35, 1.05, mats["concrete_dark"]),
            (0.75, 0.85, 1.05, 1.32, mats["steel_brushed"]),
        ):
            p00, p01 = pt_at(r0, ta, z0), pt_at(r0, tb, z0)
            p10, p11 = pt_at(r1, ta, z0), pt_at(r1, tb, z0)
            q00, q01 = pt_at(r0, ta, z1), pt_at(r0, tb, z1)
            q10, q11 = pt_at(r1, ta, z1), pt_at(r1, tb, z1)
            cb.add_quad(p00, p01, q01, q00, m)  # inner face toward pitch
            cb.add_quad(q00, q01, q11, q10, m)  # top face

        def p_arc(r, z, _ta=ta, _tb=tb):
            return (pt_at(r, _ta, z), pt_at(r, _tb, z))

        # Tier 1: r = 1.00..25.00 (aligns with Y = 41.00..65.00 at theta=90!), Z=1.05..10.65 (uniform red seats)
        add_stepped_strip(cb, p_arc, 1.00, 1.05, 1.00, 0.40, 24, mats["seat_back_red"], mats["seat_red"])

        # Tier 1 Underside + Back Parapet
        cb.add_quad(pt_at(1.00, ta, 0.25), pt_at(1.00, tb, 0.25), pt_at(25.00, tb, 9.85), pt_at(25.00, ta, 9.85), mats["concrete_dark"])

        # Mid VIP LED Ribbon & Glazing with matching transom + vertical mullions: r=21.35..25.20, Z=10.65..15.00
        cb.add_quad(pt_at(21.33, ta, 10.65), pt_at(21.33, tb, 10.65), pt_at(21.33, tb, 11.65), pt_at(21.33, ta, 11.65), mats["led_red"])
        cb.add_quad(pt_at(22.50, ta, 11.65), pt_at(22.50, tb, 11.65), pt_at(22.50, tb, 14.15), pt_at(22.50, ta, 14.15), mats["glass_dark"])
        cb.add_quad(pt_at(22.44, ta, 12.84), pt_at(22.44, tb, 12.84), pt_at(22.44, tb, 12.96), pt_at(22.44, ta, 12.96), mats["steel_dark"])
        for t_mul in (ta, 0.5 * (ta + tb)):
            cb.add_oriented_box(pt_at(22.46, t_mul, 11.65), pt_at(22.46, t_mul, 14.15), 0.10, 0.10, mats["steel_dark"])
        cb.add_quad(pt_at(21.50, ta, 14.15), pt_at(21.50, tb, 14.15), pt_at(21.50, tb, 15.00), pt_at(21.50, ta, 15.00), mats["concrete_dark"])
        cb.add_quad(pt_at(21.50, ta, 15.00), pt_at(21.50, tb, 15.00), pt_at(25.50, tb, 15.00), pt_at(25.50, ta, 15.00), mats["concrete_dark"])

        # Tier 2: r = 21.50..36.50, Z=15.00..24.60, 20 steps
        add_stepped_strip(cb, p_arc, 21.50, 15.00, 0.75, 0.48, 20, mats["seat_back_red"], mats["seat_red"])
        cb.add_quad(pt_at(21.50, ta, 14.20), pt_at(21.50, tb, 14.20), pt_at(36.50, tb, 23.80), pt_at(36.50, ta, 23.80), mats["concrete_dark"])

        # Tier 3: r = 31.50..43.50, Z=24.80..34.40, 16 steps + top beam Z=35.00
        add_stepped_strip(cb, p_arc, 31.50, 24.80, 0.75, 0.60, 16, mats["seat_back_red"], mats["seat_red"])
        cb.add_quad(pt_at(31.50, ta, 23.95), pt_at(31.50, tb, 23.95), pt_at(43.50, tb, 33.55), pt_at(43.50, ta, 33.55), mats["concrete_dark"])
        cb.add_quad(pt_at(43.40, ta, 34.40), pt_at(43.40, tb, 34.40), pt_at(44.05, tb, 35.00), pt_at(44.05, ta, 35.00), mats["concrete_grey"])
        cb.add_quad(pt_at(43.40, ta, 35.00), pt_at(43.40, tb, 35.00), pt_at(44.05, tb, 35.00), pt_at(44.05, ta, 35.00), mats["concrete_grey"])

        # Outer Curved Quadrant Facade (r = 44.00, Z = 0.0..35.0m: Brick -> Silver -> Red -> Dark Louver)
        for zb0, zb1, m in (
            (-0.35, 5.50, mats["brick"]),
            (5.50, 22.00, mats["silver"]),
            (22.00, 28.50, mats["red"]),
            (28.50, 35.00, mats["louver"]),
        ):
            cb.add_quad(pt_at(44.00, tb, zb0), pt_at(44.00, ta, zb0), pt_at(44.00, ta, zb1), pt_at(44.00, tb, zb1), m)

    # Uniform 1.20m-wide yellow stepped aisles along corner bisector rays (no wide wedges!)
    bisector_deg = 0.5 * (theta_start_deg + theta_end_deg)
    for ray_deg in (bisector_deg - 15.0, bisector_deg + 15.0):
        th = math.radians(ray_deg)
        rad_dir = Vector((math.cos(th), math.sin(th), 0.0))
        tan_dir = Vector((-rad_dir.y, rad_dir.x, 0.0)) * 0.55
        for r0, z0, dr, dz, n_s in ((1.00, 1.05, 1.00, 0.40, 24), (21.50, 15.00, 0.75, 0.48, 20), (31.50, 24.80, 0.75, 0.60, 16)):
            for s in range(n_s):
                ra, rb = r0 + s * dr, r0 + (s + 1) * dr - 0.02
                zs = z0 + (s + 1) * dz + 0.02
                pa = Vector((px, py, zs)) + rad_dir * ra
                pb = Vector((px, py, zs)) + rad_dir * rb
                cb.add_quad(tuple(pa - tan_dir), tuple(pa + tan_dir), tuple(pb + tan_dir), tuple(pb - tan_dir), mats["step_yellow"])

    # Sloped Tier-3 gable cap at Y=+40.00 (r=31.5..44.0 follows the actual seating rake, leaving Tier 1 & Tier 2 OPEN for M03!)
    cb.add_poly([
        pt_at(31.50, theta_end_deg, 24.60),
        pt_at(44.00, theta_end_deg, 24.60),
        pt_at(44.00, theta_end_deg, 35.00),
        pt_at(43.40, theta_end_deg, 34.40),
    ], mats["silver"])
    # Backing strip r=36.5..44.0 below Z=24.6 where 3-tier corner is deeper than 2-tier West/East stand backline
    p0, p1 = pt_at(36.50, theta_end_deg, -0.35), pt_at(44.00, theta_end_deg, -0.35)
    q0, q1 = pt_at(36.50, theta_end_deg, 24.60), pt_at(44.00, theta_end_deg, 24.60)
    cb.add_quad(p0, p1, q1, q0, mats["concrete_dark"])

    # Perforated Red Spiral Stair Tower + Skybridge Connector at NW/NE corner outer edge (ref_09, ref_16)
    tx, ty = tower_xy
    r_twr = 3.20
    # Red drum core (10-sided) rising from -0.35m to +29.5m
    n_twr = 10
    for k in range(n_twr):
        a0 = 2.0 * math.pi * k / n_twr
        a1 = 2.0 * math.pi * (k + 1) / n_twr
        x0, y0 = tx + r_twr * math.cos(a0), ty + r_twr * math.sin(a0)
        x1, y1 = tx + r_twr * math.cos(a1), ty + r_twr * math.sin(a1)
        cb.add_quad((x0, y0, -0.35), (x1, y1, -0.35), (x1, y1, 29.50), (x0, y0, 29.50), mats["red"])
        cb.add_quad((x0, y0, 29.50), (x1, y1, 29.50), (tx, ty, 29.50), (tx, ty, 29.50), mats["concrete_grey"])
    # External Concrete Helical Stair Ribbon around tower (3.5 turns from Z=0.5 to 26.0m)
    n_helix = 24
    for h in range(n_helix):
        t0, t1 = h / n_helix, (h + 1) / n_helix
        ha0, ha1 = t0 * 3.5 * 2.0 * math.pi, t1 * 3.5 * 2.0 * math.pi
        hz0, hz1 = 0.5 + t0 * 24.5, 0.5 + t1 * 24.5
        cb.add_quad(
            (tx + 3.15 * math.cos(ha0), ty + 3.15 * math.sin(ha0), hz0),
            (tx + 4.35 * math.cos(ha0), ty + 4.35 * math.sin(ha0), hz0),
            (tx + 4.35 * math.cos(ha1), ty + 4.35 * math.sin(ha1), hz1),
            (tx + 3.15 * math.cos(ha1), ty + 3.15 * math.sin(ha1), hz1),
            mats["concrete_step"],
        )
        cb.add_quad(
            (tx + 4.35 * math.cos(ha0), ty + 4.35 * math.sin(ha0), hz0),
            (tx + 4.35 * math.cos(ha1), ty + 4.35 * math.sin(ha1), hz1),
            (tx + 4.35 * math.cos(ha1), ty + 4.35 * math.sin(ha1), hz1 + 1.05),
            (tx + 4.35 * math.cos(ha0), ty + 4.35 * math.sin(ha0), hz0 + 1.05),
            mats["red"],
        )
    # Elevated Pedestrian Skybridge connecting tower into curved corner outer wall at Z=15.0..18.2m
    inward_dir = Vector((px - tx, py - ty, 0.0)).normalized()
    bridge_end = Vector((tx, ty, 16.5)) + inward_dir * 12.5
    cb.add_oriented_box((tx, ty, 16.5), (bridge_end.x, bridge_end.y, 16.5), 3.0, 3.0, mats["silver"])

    cb.build(col)


def build_north_exterior_facade(col, mats):
    """
    Authentic North Exterior Facade at Y=+84.00m (ref_02, ref_24):
    - Ground red-brick wings X[-58.5,-13.0] & [+13.0,+58.5] + Center pier [-2.5,+2.5]
    - Two OPEN glazed lobby portals X[-12.5,-2.5] & [+2.5,+12.5] (HOLLOW into Museum Atrium)
    - Dark curtain glass wall X[-20.5,+20.5], Z[5.5..22.0] with mullions
    - Twin semi-cylindrical silver cladding towers (X=+/-23.5) + horizontal pipe struts
    - Twin bright Manchester Red cylindrical structural columns (X=+/-16.5, Y=+84.4, Z=0..24m)
    - Upper Red Fascia 'SIR ALEX FERGUSON STAND' & louver attic up to Z=35.00m
    - Projecting entrance canopy & bronze Sir Alex Ferguson statue on granite plinth at (0, +86.8, +5.0)
    """
    fb = FastMeshBuilder("North_Exterior_Facade")

    # 1. Ground brick walls flanking OPEN Lobby Portals (Y = 83.60..84.20, Z = -0.35..+5.50)
    fb.add_box(-58.50, -13.50, 83.60, 84.20, -0.35, 5.50, mats["brick"])
    fb.add_box(13.50, 58.50, 83.60, 84.20, -0.35, 5.50, mats["brick"])
    fb.add_box(-4.00, 4.00, 83.60, 84.20, -0.35, 5.50, mats["brick"])
    # Headers above the two 3.80m-tall open lobby portals (wide enough to stay 100% clear of central canopy!)
    fb.add_box(-13.50, -4.00, 83.60, 84.20, 3.80, 5.50, mats["white_fascia"])
    fb.add_box(4.00, 13.50, 83.60, 84.20, 3.80, 5.50, mats["white_fascia"])
    # Dark-tinted glazed double entrance door banks inside both ground portals (Y = 83.60..83.85)
    for px0, px1 in ((-13.50, -4.00), (4.00, 13.50)):
        fb.add_quad((px0, 83.72, 0.0), (px1, 83.72, 0.0), (px1, 83.72, 3.80), (px0, 83.72, 3.80), mats["glass_dark"])
        fb.add_box(px0, px1, 83.68, 83.78, 2.35, 2.45, mats["steel_dark"])
        for k in range(5):
            mx = px0 + (px1 - px0) * k / 4.0
            fb.add_box(mx - 0.06, mx + 0.06, 83.66, 83.80, 0.0, 3.80, mats["steel_brushed"])
            if 0 < k < 4:
                fb.add_box(mx - 0.35, mx + 0.35, 83.78, 83.88, 1.02, 1.08, mats["steel_brushed"])

    # 2. Outer North Wings above ground up to Z=35.00m (X[-58.5,-26.5] and [+26.5,+58.5])
    for wx0, wx1 in ((-58.50, -26.50), (26.50, 58.50)):
        fb.add_box(wx0, wx1, 83.60, 84.10, 5.50, 22.00, mats["silver"])
        fb.add_box(wx0, wx1, 83.60, 84.15, 22.00, 28.50, mats["red"])
        fb.add_box(wx0, wx1, 83.60, 84.10, 28.50, 35.00, mats["louver"])

    # 3. Central Curtain Glass Atrium (X[-20.5,+20.5], Z=5.50..22.00) + Mullions
    fb.add_quad((-20.50, 83.95, 5.50), (20.50, 83.95, 5.50), (20.50, 83.95, 22.00), (-20.50, 83.95, 22.00), mats["glass_dark"])
    for mx in range(-20, 21, 2):
        fb.add_box(mx - 0.06, mx + 0.06, 83.90, 84.08, 5.50, 22.00, mats["steel_dark"])
    for mz in (8.5, 11.5, 14.5, 17.5, 20.5):
        fb.add_box(-20.50, 20.50, 83.90, 84.08, mz - 0.06, mz + 0.06, mats["steel_dark"])
    # Center upper red fascia + louver band connecting left & right wings at Z=22..35m
    fb.add_box(-26.50, 26.50, 83.60, 84.15, 22.00, 28.50, mats["red"])
    fb.add_box(-26.50, 26.50, 83.60, 84.10, 28.50, 35.00, mats["louver"])

    # 4. Twin Semi-Cylindrical Silver Corrugated Stair/Service Towers (X=+/-23.5, Y=+84.2, Z=5.5..34.5)
    for tx in (-23.50, 23.50):
        r_cyl = 3.20
        n_arc = 8
        for k in range(n_arc):
            a0 = math.pi * k / n_arc  # 0..180 deg (+Y outward North!)
            a1 = math.pi * (k + 1) / n_arc
            x0, y0 = tx + r_cyl * math.cos(a0), 84.15 + r_cyl * math.sin(a0)
            x1, y1 = tx + r_cyl * math.cos(a1), 84.15 + r_cyl * math.sin(a1)
            fb.add_quad((x0, y0, 5.50), (x1, y1, 5.50), (x1, y1, 22.00), (x0, y0, 22.00), mats["silver"])
            fb.add_quad((x0, y0, 22.00), (x1, y1, 22.00), (x1, y1, 34.50), (x0, y0, 34.50), mats["red"])
        # 3 Horizontal Steel Tie-Struts bracing tower inward toward glass bay (ref_02)
        sign_in = 1.0 if tx < 0 else -1.0
        for sz in (7.0, 15.0, 24.0):
            fb.add_cylinder((tx + sign_in * 2.5, 85.4, sz), (tx + sign_in * 7.0, 84.1, sz), 0.18, 6, mats["steel_brushed"])

    # 5. Twin Bright Manchester Red Structural Columns (ref_24) at X=+/-16.5, Y=+84.5, Z=0..24m
    for cx in (-16.50, 16.50):
        fb.add_cylinder((cx, 84.60, 0.0), (cx, 84.60, 24.00), 0.48, 8, mats["red"])

    # 6. Cantilevered White Entrance Canopy (X[-3.80,+3.80], Y=84.0..88.0, Z=4.45..5.00 centered on brick pier)
    fb.add_box(-3.80, 3.80, 84.00, 88.00, 4.45, 5.00, mats["white_fascia"])
    fb.add_oriented_box((-2.8, 84.0, 5.5), (-2.8, 87.2, 5.0), 0.14, 0.14, mats["steel_brushed"])
    fb.add_oriented_box((2.8, 84.0, 5.5), (2.8, 87.2, 5.0), 0.14, 0.14, mats["steel_brushed"])

    # 7. Sir Alex Ferguson Bronze Statue atop Black Granite Plinth (0.0, +86.8, +5.0..+8.2)
    gm = mats["granite"]
    bm = mats["bronze"]
    fb.add_box(-0.70, 0.70, 86.10, 87.50, 5.00, 6.15, gm)   # Black granite plinth
    fb.add_box(-0.26, -0.05, 86.68, 86.92, 6.15, 7.05, bm)  # Left leg
    fb.add_box(0.05, 0.26, 86.68, 86.92, 6.15, 7.05, bm)    # Right leg
    fb.add_box(-0.34, 0.34, 86.58, 87.02, 7.00, 7.82, bm)   # Overcoat torso
    fb.add_box(-0.42, 0.42, 86.72, 87.12, 7.25, 7.55, bm)   # Folded arms
    fb.add_cylinder((0.0, 86.80, 7.82), (0.0, 86.80, 8.20), 0.18, 8, bm)  # Sculpted head

    fb.build(col)

    # Recessed dark-lit interior lobby vestibule behind ground glass portals (prevents grey sky void; separate mesh preserves Facade 4.40m Y spec)
    vb = FastMeshBuilder("North_Lobby_Vestibule")
    vb.add_box(-14.20, 14.20, 77.50, 78.10, -0.35, 4.40, mats["concrete_dark"])   # Dark rear lobby backdrop wall
    vb.add_box(-14.20, -13.60, 77.50, 83.60, -0.35, 4.40, mats["concrete_dark"]) # West vestibule cheek wall
    vb.add_box(13.60, 14.20, 77.50, 83.60, -0.35, 4.40, mats["concrete_dark"])   # East vestibule cheek wall
    vb.add_box(-14.20, 14.20, 77.50, 83.60, -0.35, 0.00, mats["granite"])        # Dark granite lobby floor
    vb.add_box(-14.20, 14.20, 77.50, 83.60, 3.80, 4.40, mats["concrete_grey"])   # Lobby ceiling soffit
    vb.add_box(-12.00, 12.00, 80.20, 80.60, 3.74, 3.80, mats["led_white"])       # Subtle interior lobby ceiling light strip
    vb.build(col)

    # Architectural Signage (facing +Y North Plaza -> rot = (pi/2, 0, pi), resolution=2 for lean tris)
    add_3d_text(col, "Text_North_Stand_Main", "SIR ALEX FERGUSON STAND",
                (0.0, 84.20, 25.20), (math.pi * 0.5, 0.0, math.pi),
                size=1.65, extrude=0.06, mat=mats["led_white"])
    add_3d_text(col, "Text_North_Portal_Museum", "MUSEUM & TOUR CENTRE\nRED CAFE",
                (-8.75, 84.22, 4.65), (math.pi * 0.5, 0.0, math.pi),
                size=0.40, extrude=0.02, mat=mats["red"])
    add_3d_text(col, "Text_North_Portal_Suite", "MANCHESTER SUITE\n1878",
                (8.75, 84.22, 4.65), (math.pi * 0.5, 0.0, math.pi),
                size=0.40, extrude=0.02, mat=mats["red"])
    add_3d_text(col, "Text_North_Statue_Plaque", "SIR ALEX FERGUSON\nMANAGER 1986-2013",
                (0.0, 87.52, 5.65), (math.pi * 0.5, 0.0, math.pi),
                size=0.12, extrude=0.01, mat=mats["led_white"])


def build_north_colliders_and_markers(col, mats):
    cb = FastMeshBuilder("COL_North_Stand_Shell")
    m = mats["concrete_dark"]

    # Walkable concourse floor slab at Z=+3.20m behind Tier 1 & inside Museum Lobby Y[+70, +84] at Z=0.00
    cb.add_box(-58.5, 58.5, 52.0, 84.0, -0.40, 0.00, m)  # Ground atrium floor
    cb.add_box(-58.5, 58.5, 52.0, 70.0, 2.95, 3.20, m)   # Tier 1 Concourse slab at Z=3.20m
    # Exterior flanking walls & sloped lower seating deck collider (respecting hollow portals X[-13.5,-4.0] & [+4.0,+13.5])
    cb.add_box(-58.50, -13.50, 83.60, 84.20, -0.35, 5.50, m)
    cb.add_box(13.50, 58.50, 83.60, 84.20, -0.35, 5.50, m)
    cb.add_box(-4.00, 4.00, 83.60, 84.20, -0.35, 5.50, m)
    cb.add_quad((-58.50, 41.00, 1.05), (58.50, 41.00, 1.05), (58.50, 65.00, 10.65), (-58.50, 65.00, 10.65), m)

    col_obj = cb.build(col)
    col_obj.display_type = 'WIRE'
    col_obj.hide_render = True

    add_empty(col, "SPAWN_north_concourse", (0.0, 58.0, 3.20), 1.5)
    add_empty(col, "INT_statue_ferguson", (0.0, 86.80, 5.00), 1.2)


def main():
    if os.path.normpath(bpy.data.filepath or "") != os.path.normpath(MASTER_BLEND):
        bpy.ops.wm.open_mainfile(filepath=MASTER_BLEND)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = 'BLENDER_EEVEE'

    c02 = bpy.data.collections.get("02_North_Stand")
    if c02 is None:
        c02 = bpy.data.collections.new("02_North_Stand")
        scene.collection.children.link(c02)
    clear_collection(c02)

    mats = ensure_m02_materials()
    build_north_straight_bowl(c02, mats)
    build_curved_corner(c02, mats, "North_Corner_NW", (-58.50, 40.00), 90.0, 180.0, (-94.00, 74.00))
    build_curved_corner(c02, mats, "North_Corner_NE", (58.50, 40.00), 90.0, 0.0, (94.00, 74.00))
    build_north_exterior_facade(c02, mats)
    build_north_colliders_and_markers(c02, mats)

    bpy.ops.wm.save_as_mainfile(filepath=MASTER_BLEND)
    os.makedirs(os.path.dirname(EXPORT_GLB), exist_ok=True)
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == 'VIEW_3D'), win.screen.areas[0])
    region = next((r for r in area.regions if r.type == 'WINDOW'), area.regions[0])
    c02_objs = list(c02.objects)
    act = next((o for o in c02_objs if o.type == 'MESH'), c02_objs[0] if c02_objs else None)
    with bpy.context.temp_override(window=win, area=area, region=region, active_object=act, selected_objects=c02_objs):
        bpy.ops.export_scene.gltf(
            filepath=EXPORT_GLB,
            export_format='GLB',
            collection='02_North_Stand',
            export_yup=True,
            export_apply=True,
            export_draco_mesh_compression_enable=True,
            export_draco_mesh_compression_level=6,
        )
    size_kb = os.path.getsize(EXPORT_GLB) / 1024.0
    print(f"M02 BUILD DONE -> Master: {MASTER_BLEND} | Exported: {EXPORT_GLB} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
