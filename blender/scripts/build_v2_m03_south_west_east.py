"""
Clean Rebuild v2 — Module M03: 03_South_Stand & 04_West_East_Stands
Loads blender/scenes/old_trafford_v2_master.blend (preserves 01_Pitch & 02_North_Stand untouched),
clears ONLY 03_South_Stand and 04_West_East_Stands, and constructs:

1. 04_West_East_Stands (<= 25,000 tris):
   - West_Stand_Stretford (X[-95.0,-58.5], Y[-40.0,+40.0], Z[-0.35,+25.0]):
     Matches North_Corner_NW vertex-for-vertex at Y=+40.00 (Tier 1 + 2m VIP grid + Tier 2),
     with 3 hollow Vomitories, 'S T | R E | T F O | R D' (Tier 2) & 'E N D' (Tier 1) seat lettering,
     plus brick/silver West facade & dark-backed entrance portals.
   - East_Stand_Bowl (X[+58.5,+95.0], Y[-40.0,+40.0], Z[-0.35,+25.0]):
     Matches North_Corner_NE vertex-for-vertex at Y=+40.00, Wheelchair Accessible front deck,
     3 hollow Vomitories, overhead East LED Scoreboard, leaving East Plaza/Megastore ground open.
   - Corner_SW & Corner_SE:
     Smooth Tier-1 90-deg curved bowls joining West/East into South Stand:
     Corner_SW cuts a REAL 45-deg hollow tunnel aperture aligned with SEAM_SW_TUNNEL (-56.40,-37.90 -> -58.88,-40.38).
     Corner_SE leaves open Munich Memorial portal at (+70, -40, 0..4m).

2. 03_South_Stand (<= 20,000 tris):
   - South_Stand_Bowl (X[-58.5,+58.5], Y[-62.0,-40.0], Z[-0.35,+17.50]):
     Single-tier red bowl docked cleanly around M01 1910 Central Brick Tunnel & 2 Dugouts (X[-13,+13]),
     flanking concrete access stairs beside 1910 tunnel (ref_23), 4 hollow Vomitories,
     2m-mullioned Directors'/Press Box panoramic strip with interior 2-tier press desks & chairs,
     open central TV Studio window (X[-6,+6]), plus roof header at Z=+17.50m.
   - South_Exterior_And_Railway (Y=-62.0..-68.0, X[-62,+62]):
     Weathered brick facade, Munich rear portal arch, ballast bed, concrete sleepers & dual steel I-rails.

Saves master .blend and exports 03_south_stand.glb + 04_west_east_stands.glb (Draco, +Y Up).
"""

import math
import os
import sys
import bpy
from mathutils import Vector

SCRIPT_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from build_v2_m01_pitch import FastMeshBuilder, MASTER_BLEND, add_3d_text, add_empty, make_mat
from build_v2_m02_north_stand import (
    FONT_5X5,
    add_stepped_strip,
    clear_collection,
    ensure_m02_materials,
)

EXPORT_SOUTH = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\03_south_stand.glb"
EXPORT_WE = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\04_west_east_stands.glb"

FONT_5X5_WE = dict(FONT_5X5)
FONT_5X5_WE.update({
    "F": ["11111", "10000", "11110", "10000", "10000"],
    "O": ["01110", "10001", "10001", "10001", "01110"],
})


def ensure_m03_materials():
    mats = ensure_m02_materials()
    mats["oak_desk"] = make_mat("MAT_Press_Desk_Oak", (0.52, 0.36, 0.22), roughness=0.58)
    mats["ballast"] = make_mat("MAT_Railway_Ballast", (0.20, 0.19, 0.18), roughness=0.95)
    mats["glass_dark_press"] = make_mat("MAT_Glass_Press_Panoramic", (0.12, 0.19, 0.25), roughness=0.08, metallic=0.15, alpha=0.32)
    return mats


def paint_seat_word_along_y(mb, word, y_origin, col_step_w, step_r0, step_z0, step_dr, step_dz, row_start, x_sign, mat_white):
    """
    Paints uppercase 5x5 seat-mosaic text onto stepped tiers running along Y.
    x_sign = -1 for West Stand (reads -Y -> +Y, risers face +X toward pitch)
    x_sign = +1 for East Stand (reads +Y -> -Y, risers face -X toward pitch)
    """
    cols = []
    for ch in word:
        glyph = FONT_5X5_WE[ch]
        for cx in range(len(glyph[0])):
            cols.append([int(glyph[r][cx]) for r in range(5)])
        cols.append([0, 0, 0, 0, 0])
    dir_y = 1.0 if x_sign < 0 else -1.0
    for c_idx, bits in enumerate(cols[:-1]):
        ya = y_origin + dir_y * (c_idx * col_step_w)
        yb = y_origin + dir_y * ((c_idx + 0.90) * col_step_w)
        y0, y1 = min(ya, yb), max(ya, yb)
        for row_idx in range(5):
            if bits[4 - row_idx] == 1:
                s = row_start + row_idx
                rx0 = x_sign * (step_r0 + s * step_dr - 0.02)
                rx1 = x_sign * (step_r0 + (s + 1) * step_dr - 0.04)
                rz0 = step_z0 + s * step_dz + 0.01
                rz1 = step_z0 + (s + 1) * step_dz + 0.02
                if x_sign < 0:
                    mb.add_quad((rx0, y0, rz0), (rx0, y1, rz0), (rx0, y1, rz1), (rx0, y0, rz1), mat_white)
                    mb.add_quad((rx0, y0, rz1), (rx0, y1, rz1), (rx1, y1, rz1), (rx1, y0, rz1), mat_white)
                else:
                    mb.add_quad((rx0, y1, rz0), (rx0, y0, rz0), (rx0, y0, rz1), (rx0, y1, rz1), mat_white)
                    mb.add_quad((rx0, y1, rz1), (rx0, y0, rz1), (rx1, y0, rz1), (rx1, y1, rz1), mat_white)


def build_west_and_east_side_stands(col, mats):
    """
    West_Stand_Stretford (X[-95.0,-58.5], Y[-40.0,+40.0]) & East_Stand_Bowl (X[+58.5,+95.0], Y[-40.0,+40.0]).
    Both dock vertex-for-vertex with M02 North_Corner_NW / North_Corner_NE at Y=+40.00!
    """
    aisle_ys = (-27.0, -14.0, 14.0, 27.0)
    vom_ys = (-27.0, 14.0, 27.0)
    y_points = [-40.00]
    for ay in aisle_ys:
        if ay in vom_ys:
            y_points.extend([ay - 1.40, ay - 0.60, ay + 0.60, ay + 1.40])
        else:
            y_points.extend([ay - 0.60, ay + 0.60])
    y_points.append(40.00)

    for obj_name, x_sign in (("West_Stand_Stretford", -1.0), ("East_Stand_Bowl", 1.0)):
        sb = FastMeshBuilder(obj_name)

        # 1. Toe concrete wall behind M01 West/East LED boards (West stops at Y=-36.50 cleanly for SW chamfer!)
        toe_y0 = -36.50 if x_sign < 0 else -40.00
        tx0, tx1 = (x_sign * 58.85, x_sign * 59.50) if x_sign > 0 else (-59.50, -58.85)
        sb.add_box(tx0, tx1, toe_y0, 40.00, -0.35, 1.05, mats["concrete_dark"])
        rx0, rx1 = (59.35, 59.45) if x_sign > 0 else (-59.45, -59.35)
        sb.add_box(rx0, rx1, toe_y0, 40.00, 1.05, 1.32, mats["steel_brushed"])

        # Wheelchair Deck strip on East Stand front edge (ref_07 / SPEC.md)
        if x_sign > 0:
            sb.add_box(59.50, 61.50, -36.0, 36.0, 0.90, 1.12, mats["concrete_step"])

        # 2. Tier 1: |X| = 59.50..83.50 (24m), Z=1.05..10.65 (24 steps x 1.00 x 0.40m)
        t1_r0, t1_z0, t1_dr, t1_dz, t1_n = 59.50, 1.05, 1.00, 0.40, 24
        for i in range(len(y_points) - 1):
            ya, yb = y_points[i], y_points[i + 1]
            mid_y = 0.5 * (ya + yb)
            is_aisle = any(abs(mid_y - ay) < 0.60 for ay in aisle_ys)
            in_vom = any(abs(mid_y - vy) < 1.40 for vy in vom_ys)

            def p_side1(r, z, _ya=ya, _yb=yb, _xs=x_sign):
                if _xs < 0:
                    return ((-r, _ya, z), (-r, _yb, z))
                return ((r, _yb, z), (r, _ya, z))

            mat_t = mats["step_yellow"] if is_aisle else mats["seat_red"]
            mat_r = mats["concrete_step"] if is_aisle else mats["seat_back_red"]
            if in_vom:
                add_stepped_strip(sb, p_side1, t1_r0, t1_z0, t1_dr, t1_dz, 6, mat_r, mat_t)
                add_stepped_strip(sb, p_side1, t1_r0 + 12 * t1_dr, t1_z0 + 12 * t1_dz, t1_dr, t1_dz, 12, mat_r, mat_t)
            else:
                add_stepped_strip(sb, p_side1, t1_r0, t1_z0, t1_dr, t1_dz, t1_n, mat_r, mat_t)

        # Tier-1 Recessed Hollow Vomitories (opening inward |X|=65.5..73.5)
        for vy in vom_ys:
            vy0, vy1 = vy - 1.40, vy + 1.40
            if x_sign < 0:
                sb.add_quad((-65.5, vy0, 3.45), (-65.5, vy1, 3.45), (-73.5, vy1, 3.20), (-73.5, vy0, 3.20), mats["concrete_step"])
                for wy0, wy1 in ((vy0 - 0.16, vy0), (vy1, vy1 + 0.16)):
                    sb.add_box(-73.5, -71.3, wy0, wy1, 3.20, 6.05, mats["concrete_dark"])
                    sb.add_quad((-65.5, wy0, 3.45), (-71.5, wy0, 5.85), (-71.5, wy1, 5.85), (-65.5, wy1, 3.45), mats["concrete_grey"])
                    sb.add_cylinder((-65.5, 0.5 * (wy0 + wy1), 4.30), (-71.5, 0.5 * (wy0 + wy1), 6.70), 0.04, 6, mats["steel_brushed"])
                sb.add_box(-73.5, -71.3, vy0 - 0.16, vy1 + 0.16, 5.65, 6.05, mats["concrete_grey"])
            else:
                sb.add_quad((65.5, vy1, 3.45), (65.5, vy0, 3.45), (73.5, vy0, 3.20), (73.5, vy1, 3.20), mats["concrete_step"])
                for wy0, wy1 in ((vy0 - 0.16, vy0), (vy1, vy1 + 0.16)):
                    sb.add_box(71.3, 73.5, wy0, wy1, 3.20, 6.05, mats["concrete_dark"])
                    sb.add_quad((65.5, wy1, 3.45), (71.5, wy1, 5.85), (71.5, wy0, 5.85), (65.5, wy0, 3.45), mats["concrete_grey"])
                    sb.add_cylinder((65.5, 0.5 * (wy0 + wy1), 4.30), (71.5, 0.5 * (wy0 + wy1), 6.70), 0.04, 6, mats["steel_brushed"])
                sb.add_box(71.3, 73.5, vy0 - 0.16, vy1 + 0.16, 5.65, 6.05, mats["concrete_grey"])

        # Tier-1 Soffit & Back Parapet
        if x_sign < 0:
            sb.add_quad((-59.50, 40.0, 0.25), (-59.50, -40.0, 0.25), (-83.50, -40.0, 9.85), (-83.50, 40.0, 9.85), mats["concrete_dark"])
            sb.add_box(-83.70, -83.00, -40.0, 40.0, 10.65, 11.40, mats["concrete_grey"])
        else:
            sb.add_quad((59.50, -40.0, 0.25), (59.50, 40.0, 0.25), (83.50, 40.0, 9.85), (83.50, -40.0, 9.85), mats["concrete_dark"])
            sb.add_box(83.00, 83.70, -40.0, 40.0, 10.65, 11.40, mats["concrete_grey"])

        # 3. Mid-Level VIP Ribbon + Consistent 2m Mullion Glazing Grid (|X|=79.83..84.00, Z=10.65..15.00)
        bx0, bx1 = (-83.70, -79.85) if x_sign < 0 else (79.85, 83.70)
        sb.add_box(bx0, bx1, -40.0, 40.0, 10.65, 11.65, mats["concrete_dark"])
        lx = x_sign * 79.83
        if x_sign < 0:
            sb.add_quad((lx, 39.5, 10.75), (lx, -39.5, 10.75), (lx, -39.5, 11.58), (lx, 39.5, 11.58), mats["led_red"])
            sb.add_quad((-81.00, 40.0, 11.65), (-81.00, -40.0, 11.65), (-81.00, -40.0, 14.15), (-81.00, 40.0, 14.15), mats["glass_dark"])
            sb.add_box(-81.08, -80.92, -40.0, 40.0, 12.84, 12.96, mats["steel_dark"])
        else:
            sb.add_quad((lx, -39.5, 10.75), (lx, 39.5, 10.75), (lx, 39.5, 11.58), (lx, -39.5, 11.58), mats["led_red"])
            sb.add_quad((81.00, -40.0, 11.65), (81.00, 40.0, 11.65), (81.00, 40.0, 14.15), (81.00, -40.0, 14.15), mats["glass_dark"])
            sb.add_box(80.92, 81.08, -40.0, 40.0, 12.84, 12.96, mats["steel_dark"])
        mx0, mx1 = (-81.08, -80.92) if x_sign < 0 else (80.92, 81.08)
        for my in range(-40, 41, 2):
            sb.add_box(mx0, mx1, max(-40.0, my - 0.05), min(40.0, my + 0.05), 11.65, 14.15, mats["steel_dark"])
        # Backing wall behind VIP strip + Tier-2 overhang bullnose slab (|X|=80.0..84.0, Z=14.15..15.00)
        vx_b0, vx_b1 = (-83.80, -83.30) if x_sign < 0 else (83.30, 83.80)
        sb.add_box(vx_b0, vx_b1, -40.0, 40.0, 11.65, 14.15, mats["concrete_dark"])
        ox0, ox1 = (-84.00, -80.00) if x_sign < 0 else (80.00, 84.00)
        sb.add_box(ox0, ox1, -40.0, 40.0, 14.15, 15.00, mats["concrete_dark"])

        # 4. Tier 2: |X| = 80.00..95.00 (15m), Z=15.00..24.60 (20 steps x 0.75 x 0.48m)
        t2_r0, t2_z0, t2_dr, t2_dz, t2_n = 80.00, 15.00, 0.75, 0.48, 20
        for i in range(len(y_points) - 1):
            ya, yb = y_points[i], y_points[i + 1]
            mid_y = 0.5 * (ya + yb)
            is_aisle = any(abs(mid_y - ay) < 0.60 for ay in aisle_ys)
            in_vom = any(abs(mid_y - vy) < 1.40 for vy in vom_ys)

            def p_side2(r, z, _ya=ya, _yb=yb, _xs=x_sign):
                if _xs < 0:
                    return ((-r, _ya, z), (-r, _yb, z))
                return ((r, _yb, z), (r, _ya, z))

            mat_t = mats["step_yellow"] if is_aisle else mats["seat_red"]
            mat_r = mats["concrete_step"] if is_aisle else mats["seat_back_red"]
            if in_vom:
                add_stepped_strip(sb, p_side2, t2_r0, t2_z0, t2_dr, t2_dz, 6, mat_r, mat_t)
                add_stepped_strip(sb, p_side2, t2_r0 + 11 * t2_dr, t2_z0 + 11 * t2_dz, t2_dr, t2_dz, 9, mat_r, mat_t)
            else:
                add_stepped_strip(sb, p_side2, t2_r0, t2_z0, t2_dr, t2_dz, t2_n, mat_r, mat_t)

        # Tier-2 Recessed Vomitories
        for vy in vom_ys:
            vy0, vy1 = vy - 1.40, vy + 1.40
            if x_sign < 0:
                sb.add_quad((-84.5, vy0, 17.88), (-84.5, vy1, 17.88), (-90.5, vy1, 17.70), (-90.5, vy0, 17.70), mats["concrete_step"])
                sb.add_box(-90.5, -87.8, vy0 - 0.14, vy0, 17.70, 20.40, mats["concrete_dark"])
                sb.add_box(-90.5, -87.8, vy1, vy1 + 0.14, 17.70, 20.40, mats["concrete_dark"])
                sb.add_box(-90.5, -87.8, vy0 - 0.14, vy1 + 0.14, 20.05, 20.45, mats["concrete_grey"])
            else:
                sb.add_quad((84.5, vy1, 17.88), (84.5, vy0, 17.88), (90.5, vy0, 17.70), (90.5, vy1, 17.70), mats["concrete_step"])
                sb.add_box(87.8, 90.5, vy0 - 0.14, vy0, 17.70, 20.40, mats["concrete_dark"])
                sb.add_box(87.8, 90.5, vy1, vy1 + 0.14, 17.70, 20.40, mats["concrete_dark"])
                sb.add_box(87.8, 90.5, vy0 - 0.14, vy1 + 0.14, 20.05, 20.45, mats["concrete_grey"])

        # Tier 2 Soffit + Rear Roof Header Beam at Roof Datum Z = 25.00m
        if x_sign < 0:
            sb.add_quad((-80.00, 40.0, 14.20), (-80.00, -40.0, 14.20), (-95.00, -40.0, 23.80), (-95.00, 40.0, 23.80), mats["concrete_dark"])
            sb.add_box(-95.00, -94.35, -40.0, 40.0, 24.00, 25.00, mats["concrete_grey"])
        else:
            sb.add_quad((80.00, -40.0, 14.20), (80.00, 40.0, 14.20), (95.00, 40.0, 23.80), (95.00, -40.0, 23.80), mats["concrete_dark"])
            sb.add_box(94.35, 95.00, -40.0, 40.0, 24.00, 25.00, mats["concrete_grey"])

        # 5. Stretford End Seat Lettering ("STRETFORD" Tier 2 + "END" Tier 1, zero aisle cuts!)
        if x_sign < 0:
            paint_seat_word_along_y(sb, "ST",  -37.5, 0.78, t2_r0, t2_z0, t2_dr, t2_dz, 14, -1.0, mats["seat_white"])
            paint_seat_word_along_y(sb, "RE",  -25.2, 0.85, t2_r0, t2_z0, t2_dr, t2_dz, 14, -1.0, mats["seat_white"])
            paint_seat_word_along_y(sb, "TFO",  -9.0, 1.02, t2_r0, t2_z0, t2_dr, t2_dz, 14, -1.0, mats["seat_white"])
            paint_seat_word_along_y(sb, "RD",   15.8, 0.85, t2_r0, t2_z0, t2_dr, t2_dz, 14, -1.0, mats["seat_white"])
            paint_seat_word_along_y(sb, "END",  -9.0, 1.02, t1_r0, t1_z0, t1_dr, t1_dz, 14, -1.0, mats["seat_white"])
        else:
            # East Stand LED Scoreboard mounted high on Tier 2 at (86.0, 0.0, 23.5)
            sb.add_box(85.75, 86.25, -8.20, 8.20, 22.30, 24.70, mats["steel_dark"])
            sb.add_quad((85.72, -7.80, 22.50), (85.72, 7.80, 22.50), (85.72, 7.80, 24.50), (85.72, -7.80, 24.50), mats["led_red"])
            sb.add_quad((85.70, -5.50, 23.10), (85.70, 5.50, 23.10), (85.70, 5.50, 23.90), (85.70, -5.50, 23.90), mats["led_white"])

        # 6. Rear Facades & South End Gables
        if x_sign < 0:
            # West Stand Rear Facade at X=-95.0 (brick skirt + 2 dark-backed lobby portals at Y[-10,-2] & [+2,+10] + silver upper wall + red trim)
            sb.add_box(-95.00, -94.40, -40.0, -10.5, -0.35, 5.50, mats["brick"])
            sb.add_box(-95.00, -94.40, 10.5, 40.0, -0.35, 5.50, mats["brick"])
            sb.add_box(-95.00, -94.40, -2.0, 2.0, -0.35, 5.50, mats["brick"])
            sb.add_box(-95.00, -94.40, -10.5, -2.0, 3.80, 5.50, mats["white_fascia"])
            sb.add_box(-95.00, -94.40, 2.0, 10.5, 3.80, 5.50, mats["white_fascia"])
            for py0, py1 in ((-10.5, -2.0), (2.0, 10.5)):
                sb.add_quad((-94.65, py1, 0.0), (-94.65, py0, 0.0), (-94.65, py0, 3.80), (-94.65, py1, 3.80), mats["glass_dark"])
                sb.add_box(-94.68, -94.56, py0, py1, 2.35, 2.45, mats["steel_dark"])
                # Dark interior lobby vestibule backing (keeps zero sky leak through West entrances)
                sb.add_box(-90.4, -89.8, py0 - 0.5, py1 + 0.5, -0.35, 4.20, mats["concrete_dark"])
                sb.add_box(-94.4, -90.4, py0 - 0.5, py1 + 0.5, -0.35, 0.00, mats["granite"])
                sb.add_box(-94.4, -90.4, py0 - 0.5, py1 + 0.5, 3.80, 4.20, mats["concrete_grey"])
            sb.add_box(-95.00, -94.40, -40.0, 40.0, 5.50, 19.50, mats["silver"])
            sb.add_box(-95.00, -94.35, -40.0, 40.0, 19.50, 25.00, mats["red"])
            # Ground floor slab + intermediate concourse slab + South return gable down to ground (no sky leaks)
            sb.add_box(-95.00, -59.50, -40.0, 40.0, -0.35, 0.00, mats["concrete_grey"])
            sb.add_box(-95.00, -83.00, -40.0, 40.0, 10.40, 10.65, mats["concrete_grey"])
            sb.add_box(-95.00, -83.50, -40.0, -39.40, -0.35, 5.50, mats["brick"])
            sb.add_box(-95.00, -83.50, -40.0, -39.40, 5.50, 10.65, mats["silver"])
            # South Tier-2 end gable cap at Y=-40.00 (X=-95.0..-80.0, Z=10.65..25.0)
            sb.add_poly([(-80.0, -40.0, 15.00), (-95.0, -40.0, 25.00), (-95.0, -40.0, 10.65), (-80.0, -40.0, 10.65)], mats["silver"])
        else:
            # East Stand keeps X=+95.0 ground floor Y[-12,+12] open for M10 Megastore & M05 Sloped Green Curtain Glass Facade!
            sb.add_box(94.40, 95.00, -40.0, -12.0, -0.35, 5.50, mats["brick"])
            sb.add_box(94.40, 95.00, 12.0, 40.0, -0.35, 5.50, mats["brick"])
            sb.add_box(94.40, 95.00, -40.0, -24.0, 5.50, 25.00, mats["silver"])
            sb.add_box(94.40, 95.00, 24.0, 40.0, 5.50, 25.00, mats["silver"])
            # Ground floor slab + intermediate concourse slab + South return gable down to ground (eliminates void behind M05/SE)
            sb.add_box(59.50, 95.00, -40.0, 40.0, -0.35, 0.00, mats["concrete_grey"])
            sb.add_box(83.00, 95.00, -40.0, 40.0, 10.40, 10.65, mats["concrete_grey"])
            sb.add_box(83.50, 95.00, -40.0, -39.40, -0.35, 5.50, mats["brick"])
            sb.add_box(83.50, 95.00, -40.0, -39.40, 5.50, 10.65, mats["silver"])
            sb.add_poly([(80.0, -40.0, 10.65), (95.0, -40.0, 10.65), (95.0, -40.0, 25.00), (80.0, -40.0, 15.00)], mats["silver"])

        sb.build(col)


def build_sw_and_se_corners(col, mats):
    """
    90-deg Tier-1 quarter-elliptical corners bridging West/East Stands vertex-for-vertex into South Stand:
    - West/East side (theta 180 / 360): rx=1..25m, Z=1.05..10.65m, rear wall rx=25.0m.
    - South side (theta 270):            ry=1..18.6m, Z=1.05..11.61m, rear wall ry=22.0m (Y=-62.0m).
    - Corner_SW around (-58.5, -40.0), theta 180 -> 270 deg:
      REAL HOLLOW 45-deg tunnel aperture aligned with SEAM_SW_TUNNEL (-56.40,-37.90 -> -58.88,-40.38).
    - Corner_SE around (+58.5, -40.0), theta 270 -> 360 deg:
      Continuous Tier 1 + open outer Munich Memorial portal at (+70,-40, 0..4m).
    """
    for name, px, py, t_start, t_end, is_sw in (
        ("Corner_SW", -58.50, -40.00, 180.0, 270.0, True),
        ("Corner_SE", 58.50, -40.00, 270.0, 360.0, False),
    ):
        cb = FastMeshBuilder(name)
        n_seg = 12

        def step_rx(s):
            return 1.00 + s * 1.00

        def step_ry(s):
            return 1.00 + s * (17.60 / 24.0)

        def step_z(s, th_deg):
            a = abs(th_deg - 270.0) / 90.0
            dz = 0.4400 + (0.4000 - 0.4400) * a
            return 1.05 + s * dz

        def soffit_z(s, th_deg):
            # Matches West/East Z=0.25..9.85 at a=1, South Z=0.25..10.80 at a=0
            a = abs(th_deg - 270.0) / 90.0
            z_back = 10.80 + (9.85 - 10.80) * a
            return 0.25 + (s / 24.0) * (z_back - 0.25)

        def wall_top_z(th_deg):
            a = abs(th_deg - 270.0) / 90.0
            return 11.61 + (11.40 - 11.61) * a

        def pt_ell(rx, ry, th_deg, z, _px=px, _py=py):
            th = math.radians(th_deg)
            return (_px + rx * math.cos(th), _py + ry * math.sin(th), z)

        def pt_step(s, th_deg, z_override=None):
            z = step_z(s, th_deg) if z_override is None else z_override
            return pt_ell(step_rx(s), step_ry(s), th_deg, z)

        def add_corner_steps(s_from, count, ta, tb):
            for k in range(count):
                s0 = s_from + k
                s1 = s0 + 1
                p00 = pt_step(s0, ta)
                p01 = pt_step(s0, tb)
                q00 = pt_step(s0, ta, step_z(s1, ta))
                q01 = pt_step(s0, tb, step_z(s1, tb))
                r00 = pt_step(s1, ta)
                r01 = pt_step(s1, tb)
                cb.add_quad(p00, p01, q01, q00, mats["seat_back_red"])
                cb.add_quad(q00, q01, r01, r00, mats["seat_red"])

        for seg in range(n_seg):
            ta = t_start + (t_end - t_start) * seg / n_seg
            tb = t_start + (t_end - t_start) * (seg + 1) / n_seg
            t_mid = 0.5 * (ta + tb)
            in_sw_cutout = is_sw and (207.0 <= t_mid <= 243.0)
            in_se_portal = (not is_sw) and (300.0 <= t_mid <= 326.0)

            if in_sw_cutout:
                # Leave steps s=0..8 COMPLETELY OPEN for 45-deg SEAM_SW_TUNNEL!
                # Overhead Tier-1 steps s=9..23 bridge cleanly above Z>=4.85m
                add_corner_steps(9, 15, ta, tb)
                # Tunnel ceiling soffit + throat lintel over 45-deg opening
                p_in_a, p_in_b = pt_step(0, ta, 3.55), pt_step(0, tb, 3.55)
                p_out_a, p_out_b = pt_step(9, ta, 4.15), pt_step(9, tb, 4.15)
                cb.add_quad(p_in_a, p_in_b, p_out_b, p_out_a, mats["concrete_grey"])
                cb.add_quad(p_in_a, p_in_b, pt_step(0, tb, step_z(9, tb)), pt_step(0, ta, step_z(9, ta)), mats["concrete_dark"])
                cb.add_quad(p_out_a, p_out_b, pt_step(24, tb, soffit_z(24, tb)), pt_step(24, ta, soffit_z(24, ta)), mats["concrete_dark"])
            else:
                # Front Toe Wall & Steel Rail (r=0..1m)
                for r0, r1, z0, z1, m in (
                    (0.00, 1.00, -0.35, 1.05, mats["concrete_dark"]),
                    (0.85, 0.95, 1.05, 1.32, mats["steel_brushed"]),
                ):
                    p00, p01 = pt_ell(r0, r0, ta, z0), pt_ell(r0, r0, tb, z0)
                    q00, q01 = pt_ell(r0, r0, ta, z1), pt_ell(r0, r0, tb, z1)
                    q10, q11 = pt_ell(r1, r1, ta, z1), pt_ell(r1, r1, tb, z1)
                    cb.add_quad(p00, p01, q01, q00, m)
                    cb.add_quad(q00, q01, q11, q10, m)

                add_corner_steps(0, 24, ta, tb)
                cb.add_quad(
                    pt_step(0, ta, soffit_z(0, ta)),
                    pt_step(0, tb, soffit_z(0, tb)),
                    pt_step(24, tb, soffit_z(24, tb)),
                    pt_step(24, ta, soffit_z(24, ta)),
                    mats["concrete_dark"],
                )

            # Outer Corner Wall along quarter-ellipse (rx=25.00m West/East, ry=22.00m South)
            wt_a, wt_b = wall_top_z(ta), wall_top_z(tb)
            cb.add_quad(
                pt_ell(25.00, 22.00, tb, 4.20),
                pt_ell(25.00, 22.00, ta, 4.20),
                pt_ell(25.00, 22.00, ta, wt_a),
                pt_ell(25.00, 22.00, tb, wt_b),
                mats["brick"],
            )
            if not (in_sw_cutout or in_se_portal):
                cb.add_quad(
                    pt_ell(25.00, 22.00, tb, -0.35),
                    pt_ell(25.00, 22.00, ta, -0.35),
                    pt_ell(25.00, 22.00, ta, 4.20),
                    pt_ell(25.00, 22.00, tb, 4.20),
                    mats["brick"],
                )
            elif in_se_portal:
                # 4m-deep recessed dark concrete alcove inside Munich SE Corner portal (keeps hollow recess with ZERO sky leak)
                cb.add_quad(
                    pt_ell(18.00, 15.80, tb, 0.00),
                    pt_ell(18.00, 15.80, ta, 0.00),
                    pt_ell(18.00, 15.80, ta, 4.20),
                    pt_ell(18.00, 15.80, tb, 4.20),
                    mats["concrete_dark"],
                )
                cb.add_quad(
                    pt_ell(18.00, 15.80, ta, 4.20),
                    pt_ell(18.00, 15.80, tb, 4.20),
                    pt_ell(25.00, 22.00, tb, 4.20),
                    pt_ell(25.00, 22.00, ta, 4.20),
                    mats["concrete_grey"],
                )
            # Corner ground concourse floor (Z=0.00)
            cb.add_quad(
                pt_ell(1.00, 1.00, ta, 0.00),
                pt_ell(1.00, 1.00, tb, 0.00),
                pt_ell(25.00, 22.00, tb, 0.00),
                pt_ell(25.00, 22.00, ta, 0.00),
                mats["concrete_grey"],
            )
            # Top parapet / walkway cap bridging s=24 (rx=25->24.4 inner trim on W/E, ry=18.6->22.0 on S) cleanly
            cb.add_quad(
                pt_ell(24.40, 18.60, ta, step_z(24, ta)),
                pt_ell(24.40, 18.60, tb, step_z(24, tb)),
                pt_ell(25.00, 22.00, tb, wt_b),
                pt_ell(25.00, 22.00, ta, wt_a),
                mats["concrete_grey"],
            )

        # Side cheek walls framing SE Munich portal alcove or SW 45-deg tunnel portal opening inside corners
        if is_sw:
            for th_side in (210.0, 240.0):
                cb.add_quad(
                    pt_step(0, th_side, 0.0),
                    pt_step(9, th_side, 0.0),
                    pt_step(9, th_side, 4.15),
                    pt_step(0, th_side, 3.55),
                    mats["concrete_dark"],
                )
        else:
            for th_side in (300.0, 322.5):
                cb.add_quad(
                    pt_ell(18.00, 15.80, th_side, 0.00),
                    pt_ell(25.00, 22.00, th_side, 0.00),
                    pt_ell(25.00, 22.00, th_side, 4.20),
                    pt_ell(18.00, 15.80, th_side, 4.20),
                    mats["concrete_dark"],
                )

        cb.build(col)


def build_south_stand(col, mats):
    """
    03_South_Stand (Sir Bobby Charlton Stand, X[-58.5,+58.5], Y[-68.0,-40.0], Z[-0.35,+17.50]):
    - Single-tier red raked bowl (Y=-41.0..-58.6, Z=1.05..11.61) notched cleanly behind M01 1910 Tunnel & Dugouts
    - Flanking concrete access stairs beside 1910 Tunnel (ref_23)
    - 4 hollow Vomitories (X=-45, -30, +30, +45)
    - Directors' & Press Box panoramic 2m-mullioned glass bay with 2-tier interior press desks + chairs
    - Open central TV Studio bay (X[-6,+6], Z=11.6..15.2)
    - Rear weathered brick wall + Munich tunnel rear portal + Dual-track Railway (Y=-63..-68)
    """
    sb = FastMeshBuilder("South_Stand_Bowl")
    aisle_xs = (-45.0, -30.0, -15.0, 15.0, 30.0, 45.0)
    vom_xs = (-45.0, -30.0, 30.0, 45.0)

    # Partition X[-58.5, +58.5] cleanly around aisles, vomitories & central 1910+Dugout zone [-13, -2.5], [-2.5, +2.5], [+2.5, +13]
    x_points = [-58.50]
    for ax in (-45.0, -30.0, -15.0):
        if ax in vom_xs:
            x_points.extend([ax - 1.40, ax - 0.60, ax + 0.60, ax + 1.40])
        else:
            x_points.extend([ax - 0.60, ax + 0.60])
    x_points.extend([-13.00, -3.70, -2.40, 2.40, 3.70, 13.00])
    for ax in (15.0, 30.0, 45.0):
        if ax in vom_xs:
            x_points.extend([ax - 1.40, ax - 0.60, ax + 0.60, ax + 1.40])
        else:
            x_points.extend([ax - 0.60, ax + 0.60])
    x_points.append(58.50)

    # 1. Front Toe Parapet OUTSIDE Central Dugout/1910 zone (leaves X[-13,+13] open for Dugouts & 1910 Brick Arch!)
    sb.add_box(-55.00, -13.00, -41.00, -40.35, -0.35, 1.05, mats["concrete_dark"])
    sb.add_box(13.00, 58.50, -41.00, -40.35, -0.35, 1.05, mats["concrete_dark"])
    sb.add_box(-55.00, -13.00, -40.95, -40.85, 1.05, 1.32, mats["steel_brushed"])
    sb.add_box(13.00, 58.50, -40.95, -40.85, 1.05, 1.32, mats["steel_brushed"])

    # 2. Single-Tier South Stand: Y = -41.00 -> -58.60 (22 steps x 0.80m deep x 0.48m high -> Z=1.05..11.61)
    # Note: along South Stand, going South means Y becomes MORE NEGATIVE (-r)!
    s_r0, s_z0, s_dr, s_dz, s_n = 41.00, 1.05, 0.80, 0.48, 22
    for i in range(len(x_points) - 1):
        xa, xb = x_points[i], x_points[i + 1]
        mid_x = 0.5 * (xa + xb)
        is_aisle = any(abs(mid_x - ax) < 0.60 for ax in aisle_xs)
        in_vom = any(abs(mid_x - vx) < 1.40 for vx in vom_xs)
        in_1910_center = abs(mid_x) < 2.40
        in_1910_stairs = 2.40 <= abs(mid_x) <= 3.70
        in_dugout_bay = 3.70 < abs(mid_x) < 13.00

        def p_south(r, z, _xa=xa, _xb=xb):
            return ((_xb, -r, z), (_xa, -r, z))

        mat_t = mats["step_yellow"] if is_aisle else mats["seat_red"]
        mat_r = mats["concrete_step"] if is_aisle else mats["seat_back_red"]

        if in_1910_center:
            # Leave lower steps s=0..6 OPEN cleanly over M01 1910 Brick Arch Tunnel (crowned at Z=3.58m), bridge steps s=7..21 cleanly above!
            add_stepped_strip(sb, p_south, s_r0 + 7 * s_dr, s_z0 + 7 * s_dz, s_dr, s_dz, s_n - 7, mat_r, mat_t)
        elif in_1910_stairs:
            # Ref_23 concrete stairs rising directly from pitch level behind dugouts (Y=-39.80 -> -58.60)
            add_stepped_strip(sb, p_south, 39.80, 0.09, 18.80 / 24.0, 0.48, 24, mats["concrete_dark"], mats["concrete_step"])
        elif in_dugout_bay:
            # Start seats strictly behind dugout canopy backs (s=3..21 -> Y=-43.4..-58.6, Z=2.49..11.61)
            add_stepped_strip(sb, p_south, s_r0 + 3 * s_dr, s_z0 + 3 * s_dz, s_dr, s_dz, s_n - 3, mat_r, mat_t)
            sb.add_box(xa, xb, -43.50, -43.20, -0.25, 2.49, mats["concrete_dark"])
        elif in_vom:
            add_stepped_strip(sb, p_south, s_r0, s_z0, s_dr, s_dz, 6, mat_r, mat_t)
            add_stepped_strip(sb, p_south, s_r0 + 12 * s_dr, s_z0 + 12 * s_dz, s_dr, s_dz, s_n - 12, mat_r, mat_t)
        else:
            add_stepped_strip(sb, p_south, s_r0, s_z0, s_dr, s_dz, s_n, mat_r, mat_t)

    # 4 Recessed Hollow Vomitories on South Stand (X=-45, -30, +30, +45)
    for vx in vom_xs:
        vx0, vx1 = vx - 1.40, vx + 1.40
        sb.add_quad((vx1, -45.8, 3.93), (vx0, -45.8, 3.93), (vx0, -53.5, 3.60), (vx1, -53.5, 3.60), mats["concrete_step"])
        for wx0, wx1 in ((vx0 - 0.16, vx0), (vx1, vx1 + 0.16)):
            sb.add_box(wx0, wx1, -53.5, -50.4, 3.60, 6.60, mats["concrete_dark"])
            sb.add_quad((wx0, -45.8, 3.93), (wx1, -45.8, 3.93), (wx1, -50.6, 6.81), (wx0, -50.6, 6.81), mats["concrete_grey"])
            sb.add_cylinder((0.5 * (wx0 + wx1), -45.8, 4.78), (0.5 * (wx0 + wx1), -50.6, 7.66), 0.04, 6, mats["steel_brushed"])
        sb.add_box(vx0 - 0.16, vx1 + 0.16, -53.5, -50.4, 6.20, 6.60, mats["concrete_grey"])

    # Soffits bridging cleanly around central 1910 tunnel throat (Y=-40.2..-46.6 left hollow at Z<3.6!)
    sb.add_quad((-13.0, -41.0, 0.25), (-58.5, -41.0, 0.25), (-58.5, -58.6, 10.80), (-13.0, -58.6, 10.80), mats["concrete_dark"])
    sb.add_quad((58.5, -41.0, 0.25), (13.0, -41.0, 0.25), (13.0, -58.6, 10.80), (58.5, -58.6, 10.80), mats["concrete_dark"])
    sb.add_quad((13.0, -46.6, 3.65), (-13.0, -46.6, 3.65), (-13.0, -58.6, 10.80), (13.0, -58.6, 10.80), mats["concrete_dark"])

    # 3. Directors' Box, Press Box & TV Studio Panoramic Strip (Y=-57.8..-62.0, Z=11.60..17.50)
    sb.add_box(-58.50, 58.50, -58.80, -57.70, 11.40, 12.15, mats["concrete_dark"])
    sb.add_quad((58.0, -57.68, 11.50), (-58.0, -57.68, 11.50), (-58.0, -57.68, 12.08), (58.0, -57.68, 12.08), mats["led_red"])
    # Consistent 2m mullioned panoramic glazing across full width (X[-58.5, +58.5], Z=12.15..15.10)
    sb.add_quad((58.5, -57.85, 12.15), (-58.5, -57.85, 12.15), (-58.5, -57.85, 15.10), (58.5, -57.85, 15.10), mats["glass_dark_press"])
    sb.add_box(-58.50, 58.50, -57.93, -57.77, 13.55, 13.67, mats["steel_dark"])
    for mx in range(-58, 59, 2):
        sb.add_box(mx - 0.05, mx + 0.05, -57.93, -57.77, 12.15, 15.10, mats["steel_dark"])

    # Interior 2-Tier Stepped Press Desks & Chairs behind panoramic glass (outside center TV bay X[-6,+6]) (ref_19 panel 2)
    sb.add_box(-58.0, 58.0, -62.0, -57.85, 11.40, 12.15, mats["concrete_grey"])  # Press floor
    for px0, px1 in ((-52.0, -7.0), (7.0, 52.0)):
        sb.add_box(px0, px1, -60.4, -58.3, 12.15, 12.85, mats["concrete_dark"])  # Lower riser
        sb.add_box(px0, px1, -59.0, -58.4, 12.85, 13.05, mats["oak_desk"])       # Front press desk
        sb.add_box(px0, px1, -61.8, -60.4, 12.15, 13.55, mats["concrete_dark"])  # Upper tier riser
        sb.add_box(px0, px1, -61.1, -60.5, 13.55, 13.75, mats["oak_desk"])       # Back press desk
    # Overhanging Commentary Gantry / Upper Box, Press Gable End Caps & Exact South Roof Datum Header Z = 17.50m
    sb.add_box(-58.50, -58.20, -61.80, -57.80, 11.40, 15.10, mats["silver"])
    sb.add_box(58.20, 58.50, -61.80, -57.80, 11.40, 15.10, mats["silver"])
    sb.add_box(-58.50, 58.50, -62.00, -57.20, 15.10, 17.50, mats["concrete_grey"])
    sb.add_box(-16.00, 16.00, -57.40, -55.80, 14.80, 16.90, mats["concrete_dark"])  # Iconic central TV Gantry overhang

    # South undercroft ground concourse slab + 5m-deep dark recessed portal alcoves behind central & Munich South portals (zero sky leak)
    sb.add_box(-58.50, 58.50, -62.00, -43.50, -0.35, 0.00, mats["concrete_grey"])
    for ax0, ax1 in ((-4.20, 4.20), (49.80, 58.50)):
        sb.add_box(ax0 - 0.30, ax0, -61.50, -56.50, 0.00, 4.00, mats["concrete_dark"])
        sb.add_box(ax1 if ax1 < 58.50 else 58.20, ax1 + 0.30 if ax1 < 58.50 else 58.50, -61.50, -56.50, 0.00, 4.00, mats["concrete_dark"])
        sb.add_box(ax0, ax1, -61.50, -56.50, 3.80, 4.10, mats["concrete_grey"])
        sb.add_box(ax0, ax1, -56.80, -56.30, 0.00, 4.00, mats["concrete_dark"])

    sb.build(col)

    # 4. South Exterior Brick Facade & Dual-Track Railway Corridor (Y=-62.0..-68.0, X[-62,+62])
    rb = FastMeshBuilder("South_Exterior_And_Railway")
    # South rear brick wall (-62.00..-61.40, Z=-0.35..+11.40, keeping Munich/OB portals uncluttered)
    rb.add_box(-58.50, -4.00, -62.00, -61.40, -0.35, 11.40, mats["brick"])
    rb.add_box(4.00, 50.00, -62.00, -61.40, -0.35, 11.40, mats["brick"])
    rb.add_box(50.00, 58.50, -62.00, -61.40, 3.80, 11.40, mats["brick"])     # Munich South portal lintel at X[50..58.5]
    rb.add_box(-4.00, 4.00, -62.00, -61.40, 3.80, 11.40, mats["brick"])      # Central underpass arch header
    rb.add_box(-58.50, 58.50, -62.00, -61.40, 11.40, 15.10, mats["silver"])  # Cantilevered upper media bay rear wall
    rb.add_box(-58.50, 58.50, -62.00, -61.40, 15.10, 17.50, mats["red"])     # Red South cornice fascia

    # Dual-track Railway along Y=-63.0..-68.0, X[-62.0, +62.0] (ref_06, ref_16)
    rb.add_box(-62.00, 62.00, -62.80, -62.45, -0.35, 1.35, mats["concrete_dark"])   # North railway track acoustic wall
    rb.add_box(-62.00, 62.00, -68.00, -62.80, -0.35, 0.00, mats["ballast"])         # Crushed ballast corridor bed
    for ty in (-64.20, -66.60):
        # 2 brushed steel I-rails per track + concrete sleepers every 1.5m
        rb.add_box(-62.00, 62.00, ty - 0.72, ty - 0.62, 0.05, 0.22, mats["steel_brushed"])
        rb.add_box(-62.00, 62.00, ty + 0.62, ty + 0.72, 0.05, 0.22, mats["steel_brushed"])
        for sx in range(-61, 62, 2):
            rb.add_box(sx - 0.14, sx + 0.14, ty - 1.05, ty + 1.05, -0.02, 0.06, mats["concrete_grey"])
    rb.build(col)


def build_m03_colliders_and_markers(c_south, c_we, mats):
    m = mats["concrete_dark"]

    # Collider for 04_West_East_Stands
    cw = FastMeshBuilder("COL_West_East_Shell")
    cw.add_box(-95.0, -59.5, -40.0, 40.0, -0.40, 0.00, m)  # West ground floor undercroft
    cw.add_box(59.5, 95.0, -40.0, 40.0, -0.40, 0.00, m)    # East ground floor undercroft
    cw.add_quad((-59.5, -40.0, 1.05), (-59.5, 40.0, 1.05), (-83.5, 40.0, 10.65), (-83.5, -40.0, 10.65), m)
    cw.add_quad((59.5, 40.0, 1.05), (59.5, -40.0, 1.05), (83.5, -40.0, 10.65), (83.5, 40.0, 10.65), m)
    w_obj = cw.build(c_we)
    w_obj.display_type = 'WIRE'
    w_obj.hide_render = True
    add_empty(c_we, "SPAWN_stretford_end", (-62.0, 0.0, 1.05), 1.5)
    add_empty(c_we, "INT_east_scoreboard", (86.0, 0.0, 23.50), 1.2)

    # Collider for 03_South_Stand
    cs = FastMeshBuilder("COL_South_Stand_Shell")
    cs.add_box(-58.5, 58.5, -62.0, -40.0, -0.40, 0.00, m)  # South undercroft floor
    cs.add_quad((-13.0, -41.0, 1.05), (-58.5, -41.0, 1.05), (-58.5, -58.6, 11.61), (-13.0, -58.6, 11.61), m)
    cs.add_quad((58.5, -41.0, 1.05), (13.0, -41.0, 1.05), (13.0, -58.6, 11.61), (58.5, -58.6, 11.61), m)
    s_obj = cs.build(c_south)
    s_obj.display_type = 'WIRE'
    s_obj.hide_render = True
    add_empty(c_south, "SPAWN_south_concourse", (0.0, -52.0, 0.0), 1.5)
    add_empty(c_south, "INT_munich_tunnel", (55.0, -62.0, 0.0), 1.2)


def export_collection(col_name, filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == 'VIEW_3D'), win.screen.areas[0])
    region = next((r for r in area.regions if r.type == 'WINDOW'), area.regions[0])
    objs = list(bpy.data.collections[col_name].objects)
    act = next((o for o in objs if o.type == 'MESH'), objs[0] if objs else None)
    with bpy.context.temp_override(window=win, area=area, region=region, active_object=act, selected_objects=objs):
        bpy.ops.export_scene.gltf(
            filepath=filepath,
            export_format='GLB',
            collection=col_name,
            export_yup=True,
            export_apply=True,
            export_draco_mesh_compression_enable=True,
            export_draco_mesh_compression_level=6,
        )


def main():
    if os.path.normpath(bpy.data.filepath or "") != os.path.normpath(MASTER_BLEND):
        bpy.ops.wm.open_mainfile(filepath=MASTER_BLEND)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = 'BLENDER_EEVEE'

    c_south = bpy.data.collections.get("03_South_Stand")
    if c_south is None:
        c_south = bpy.data.collections.new("03_South_Stand")
        scene.collection.children.link(c_south)
    c_we = bpy.data.collections.get("04_West_East_Stands")
    if c_we is None:
        c_we = bpy.data.collections.new("04_West_East_Stands")
        scene.collection.children.link(c_we)

    clear_collection(c_south)
    clear_collection(c_we)

    mats = ensure_m03_materials()
    build_west_and_east_side_stands(c_we, mats)
    build_sw_and_se_corners(c_we, mats)
    build_south_stand(c_south, mats)
    build_m03_colliders_and_markers(c_south, c_we, mats)

    bpy.ops.wm.save_as_mainfile(filepath=MASTER_BLEND)
    export_collection("03_South_Stand", EXPORT_SOUTH)
    export_collection("04_West_East_Stands", EXPORT_WE)

    kb_s = os.path.getsize(EXPORT_SOUTH) / 1024.0
    kb_we = os.path.getsize(EXPORT_WE) / 1024.0
    print(f"M03 BUILD DONE -> 03_south_stand.glb ({kb_s:.1f} KB) | 04_west_east_stands.glb ({kb_we:.1f} KB)")


if __name__ == "__main__":
    main()
