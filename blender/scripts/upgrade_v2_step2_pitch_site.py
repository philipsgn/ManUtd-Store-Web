"""
Old Trafford v2 Upgrade (on v1 Baseline) — Step 2: 01_Pitch + 00_Site_Context
Operates directly on `blender/scenes/old_trafford_v2_upgrade.blend` (created from v1 master):
1. Keeps v1 `Pitch_Turf`, `Pitch_Markings`, `Goal_West`, `Goal_East` (105x68m) untouched.
2. Upgrades `01_Pitch`:
   - Replaces `Pitch_Runoff` with full `117.0 x 80.0m` (`X[-58.5..+58.5]`, `Y[-40.0..+40.0]`) perimeter apron
     sealing the 0.83m gap to North/South stands completely.
   - Replaces `Perimeter_LED_Boards` (`+-57.80 x +-39.20m`) with clean symmetrical cutouts around
     the 45-deg SW Corner Tunnel and central South Dugouts + 1910 Brick Tunnel (`X[-13.0,+13.0]`).
   - Upgrades `South_Dugouts` (two 8-seat cantilevered crimson & plexiglass dugouts at `X[-12.5,-2.5]` & `[+2.5,+12.5]`)
     and adds `Pitch_1910_Central_Tunnel` at `X[-2.4,+2.4], Y[-40.20,-37.20], Z[0..3.58m]` with stone lintel
     `MUNICH TUNNEL / PLAYERS' TUNNEL 1910`.
   - Standardizes `SW_Corner_Tunnel` rotated `RotZ=-45 deg` at `(-56.40, -37.90, 0.0)` facing pitch center,
     ~3m corner-kick clearance, flush wall-tucked black scissor X-struts, clean 3.74m interior walkthrough.
   - Fixes broken v1 `COL_LED_North` (was stuck at `Y=0`!) and aligns all `COL_*` + markers
     (`SPAWN_stadium-hub`, `SPAWN_pitch_center`, `INT_sw_tunnel`, `INT_1910_tunnel`).
3. Fixes `00_Site_Context` overlaps WITHOUT deleting any v1 detail:
   - Splits Away Supporters Compound islands (`center_y > -60.0` & `center_x > 65.0`) out of
     `Site_South_Railway_AwayCompound` into `Site_Away_Compound` and translates `+33.0m` in +X
     (`X[98.96..131.00], Y[-58.50..-45.30]`), clearing SE Corner and Munich Clock Tower completely
     while keeping southern railway tracks aligned at `Y[-67.70..-60.30]`.
   - Translates `SPAWN_away_compound` from `(84.0,-55.0,0.15)` -> `(117.0,-55.0,0.15)`.
4. Removes any `.00x` suffixes / non-unit scales in `01_Pitch` & `00_Site_Context`, saves
   `old_trafford_v2_upgrade.blend`, and exports `01_pitch.glb` + `00_site_context.glb` (Draco, +Y Up).
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Matrix, Vector

SCRIPT_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from build_v2_m01_pitch import FastMeshBuilder, add_3d_text, add_empty, make_mat

UPGRADE_V2 = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scenes\old_trafford_v2_upgrade.blend"
EXPORT_PITCH = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\01_pitch.glb"
EXPORT_SITE = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\00_site_context.glb"


def ensure_step2_materials():
    return {
        "apron": make_mat("MAT_Pitch_Apron", (0.075, 0.235, 0.075), roughness=0.90),
        "concrete_dark": make_mat("MAT_Concrete_Dark", (0.14, 0.15, 0.17), roughness=0.86),
        "concrete_grey": make_mat("MAT_Concrete_Grey", (0.42, 0.43, 0.44), roughness=0.84),
        "concrete_step": make_mat("MAT_Concrete_Step", (0.58, 0.56, 0.52), roughness=0.82),
        "brick": make_mat("MAT_Brick_Industrial", (0.34, 0.11, 0.075), roughness=0.88),
        "stone_plaque": make_mat("MAT_Stone_Plaque", (0.76, 0.72, 0.65), roughness=0.78),
        "steel_dark": make_mat("MAT_Dark_Steel", (0.08, 0.09, 0.11), roughness=0.38, metallic=0.80),
        "steel_brushed": make_mat("MAT_Brushed_Steel", (0.68, 0.70, 0.73), roughness=0.28, metallic=0.88),
        "red": make_mat("MAT_ManUtd_Red", (0.78, 0.055, 0.04), roughness=0.36, metallic=0.12),
        "red_vinyl": make_mat("MAT_Red_Tunnel_Vinyl", (0.70, 0.045, 0.035), roughness=0.45, metallic=0.05),
        "led_red": make_mat("MAT_LED_Ribbon_Red", (0.76, 0.05, 0.04), roughness=0.30, emission=(0.82, 0.06, 0.04), emission_strength=1.4),
        "led_white": make_mat("MAT_LED_Text_White", (0.95, 0.95, 0.95), roughness=0.25, emission=(0.95, 0.95, 0.95), emission_strength=1.8),
        "plexiglass": make_mat("MAT_Glass_Plexiglass", (0.76, 0.85, 0.92), roughness=0.08, alpha=0.28),
        "gold_trim": make_mat("MAT_Gold_Accent", (0.82, 0.63, 0.18), roughness=0.28, metallic=0.85),
    }


def remove_objects(names):
    for name in names:
        obj = bpy.data.objects.get(name)
        if obj is not None:
            data = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            if data and getattr(data, "users", 0) == 0:
                if isinstance(data, bpy.types.Mesh):
                    bpy.data.meshes.remove(data)


def normalize_collection_names_and_transforms(col):
    """Ensure zero .00x suffixes and apply non-unit scales cleanly."""
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    region = next((r for r in area.regions if r.type == "WINDOW"), area.regions[0])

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
            with bpy.context.temp_override(window=win, area=area, region=region, active_object=obj, selected_objects=[obj]):
                bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)


def upgrade_pitch_collection(mats):
    col = bpy.data.collections.get("01_Pitch")
    assert col is not None, "Missing 01_Pitch collection in old_trafford_v2_upgrade.blend"

    # Keep v1 Pitch_Turf, Pitch_Markings, Goal_West, Goal_East untouched!
    # Remove replaced/broken v1 objects before rebuilding improved versions.
    remove_objects([
        "Pitch_Runoff",
        "Perimeter_LED_Boards",
        "South_Dugouts",
        "SW_Corner_Tunnel",
        "SW_Tunnel_Sign_Text",
        "Pitch_1910_Central_Tunnel",
        "Text_1910_Tunnel_Plaque",
        "Text_SW_Tunnel_Header",
        "COL_Pitch_Ground",
        "COL_LED_North",
        "COL_LED_South",
        "COL_LED_East",
        "COL_LED_West",
        "COL_Dugout_West",
        "COL_Dugout_East",
        "COL_SW_Tunnel_Wall_L",
        "COL_SW_Tunnel_Wall_R",
        "INT_sw_tunnel",
        "INT_1910_tunnel",
        "SPAWN_pitch_center",
    ])

    # 1. Pitch_Runoff: 117.0 x 80.0m (X[-58.5..+58.5], Y[-40.0..+40.0], Z=-0.35..0.00m)
    # Surrounds 105x68m Pitch_Turf seamlessly without z-fighting under turf and seals the 0.83m stand gap!
    apron = FastMeshBuilder("Pitch_Runoff")
    am = mats["apron"]
    dm = mats["concrete_dark"]
    cm = mats["concrete_grey"]
    apron.add_quad((-58.5, -40.0, -0.02), (58.5, -40.0, -0.02), (52.5, -34.0, -0.015), (-52.5, -34.0, -0.015), am)
    apron.add_quad((-52.5, 34.0, -0.015), (52.5, 34.0, -0.015), (58.5, 40.0, -0.02), (-58.5, 40.0, -0.02), am)
    apron.add_quad((-58.5, -40.0, -0.02), (-52.5, -34.0, -0.015), (-52.5, 34.0, -0.015), (-58.5, 40.0, -0.02), am)
    apron.add_quad((52.5, -34.0, -0.015), (58.5, -40.0, -0.02), (58.5, 40.0, -0.02), (52.5, 34.0, -0.015), am)
    # Outer vertical skirt around 117x80m apron down to -0.35m + subtle pitchside drainage grate strip
    apron.add_box(-58.5, 58.5, -40.0, -39.85, -0.35, -0.02, dm)
    apron.add_box(-58.5, 58.5, 39.85, 40.0, -0.35, -0.02, dm)
    apron.add_box(-58.5, -58.35, -40.0, 40.0, -0.35, -0.02, dm)
    apron.add_box(58.35, 58.5, -40.0, 40.0, -0.35, -0.02, dm)
    # Recessed concrete pad beneath 1910 Tunnel steps
    apron.add_box(-2.40, 2.40, -40.0, -36.80, -0.35, -0.03, cm)
    apron.build(col)

    # 2. Perimeter_LED_Boards (+-57.80 x +-39.20m) with clean symmetrical SW 45-deg gap & South central gap
    perim = FastMeshBuilder("Perimeter_LED_Boards")
    sd = mats["steel_dark"]
    led_r = mats["led_red"]
    led_w = mats["led_white"]

    # North LED run: X[-57.80, +57.80], Y[+39.20, +39.55]
    perim.add_box(-57.80, 57.80, 39.20, 39.55, -0.02, 0.65, sd)
    perim.add_quad((-57.60, 39.19, 0.05), (57.60, 39.19, 0.05), (57.60, 39.19, 0.62), (-57.60, 39.19, 0.62), led_r)
    for tx in range(-48, 52, 12):
        perim.add_quad((tx - 2.0, 39.18, 0.22), (tx + 2.0, 39.18, 0.22), (tx + 2.0, 39.18, 0.45), (tx - 2.0, 39.18, 0.45), led_w)

    # East LED run: X[+57.80, +58.15], Y[-39.20, +39.20]
    perim.add_box(57.80, 58.15, -39.20, 39.20, -0.02, 0.65, sd)
    perim.add_quad((57.79, 39.00, 0.05), (57.79, -39.00, 0.05), (57.79, -39.00, 0.62), (57.79, 39.00, 0.62), led_r)

    # West LED run: X[-58.15, -57.80], Y[-35.50, +39.20] (symmetrical 3.7m chamfer before (-57.80,-39.20))
    perim.add_box(-58.15, -57.80, -35.50, 39.20, -0.02, 0.65, sd)
    perim.add_quad((-57.79, -35.30, 0.05), (-57.79, 39.00, 0.05), (-57.79, 39.00, 0.62), (-57.79, -35.30, 0.62), led_r)

    # South LED runs split symmetrically for SW 45-deg tunnel (starts X=-54.10) & central Dugouts/1910 (X[-13.0,+13.0])
    perim.add_box(-54.10, -13.00, -39.55, -39.20, -0.02, 0.65, sd)
    perim.add_quad((-13.10, -39.19, 0.05), (-54.00, -39.19, 0.05), (-54.00, -39.19, 0.62), (-13.10, -39.19, 0.62), led_r)
    perim.add_box(13.00, 57.80, -39.55, -39.20, -0.02, 0.65, sd)
    perim.add_quad((57.60, -39.19, 0.05), (13.10, -39.19, 0.05), (13.10, -39.19, 0.62), (57.60, -39.19, 0.62), led_r)
    perim.build(col)

    # 3. Pitch_1910_Central_Tunnel: X[-2.4,+2.4], Y[-40.20,-37.20], Z[0..3.58m]
    mb = FastMeshBuilder("Pitch_1910_Central_Tunnel")
    bm = mats["brick"]
    sm = mats["stone_plaque"]
    st = mats["concrete_step"]
    rm = mats["red"]

    mb.add_box(-2.40, -1.40, -40.20, -37.20, -0.35, 3.45, bm)
    mb.add_box(1.40, 2.40, -40.20, -37.20, -0.35, 3.45, bm)
    mb.add_box(-2.40, -1.35, -40.20, -37.15, 3.45, 3.58, sm)
    mb.add_box(1.35, 2.40, -40.20, -37.15, 3.45, 3.58, sm)

    n_arch = 12
    r_in, r_out, spring_z = 1.40, 1.66, 1.25
    y_front, y_back = -37.20, -40.20
    for i in range(n_arch):
        a0, a1 = math.pi * i / n_arch, math.pi * (i + 1) / n_arch
        ix0, iz0 = -r_in * math.cos(a0), spring_z + r_in * math.sin(a0)
        ix1, iz1 = -r_in * math.cos(a1), spring_z + r_in * math.sin(a1)
        ox0, oz0 = -r_out * math.cos(a0), spring_z + r_out * math.sin(a0)
        ox1, oz1 = -r_out * math.cos(a1), spring_z + r_out * math.sin(a1)
        mb.add_quad((ix0, y_front, iz0), (ix1, y_front, iz1), (ix1, y_back, iz1), (ix0, y_back, iz0), bm)
        mb.add_quad((ix0, y_front, iz0), (ox0, y_front, oz0), (ox1, y_front, oz1), (ix1, y_front, iz1), bm)
        mb.add_quad(
            (ox0, y_front, oz0),
            (max(-1.40, min(1.40, ox0)), y_front, 3.45),
            (max(-1.40, min(1.40, ox1)), y_front, 3.45),
            (ox1, y_front, oz1),
            bm,
        )
    mb.add_box(-1.40, 1.40, y_back, y_front, 3.45, 3.58, sm)
    mb.add_box(-0.95, 0.95, y_front - 0.14, y_front + 0.08, 2.75, 3.28, sm)

    for s in range(6):
        sy1 = -37.20 - s * 0.50
        sy0 = sy1 - 0.50
        sz1 = -s * 0.20
        mb.add_box(-1.40, 1.40, sy0, sy1, sz1 - 0.25, sz1, st)
    mb.add_box(-1.40, 1.40, y_back, y_front, -1.30, -1.20, dm)

    for sx in (-2.42, 2.42):
        mb.add_cylinder((sx, -36.10, -0.15), (sx, -36.10, 0.92), 0.04, 6, rm)
        mb.add_cylinder((sx, -36.10, 0.92), (sx, -39.00, 2.05), 0.04, 6, rm)
        mb.add_cylinder((sx, -39.00, 0.90), (sx, -39.00, 2.05), 0.04, 6, rm)
    for sx in (-1.34, 1.34):
        mb.add_cylinder((sx, -37.25, 0.85), (sx, -40.10, 0.05), 0.03, 6, rm)
    for side in (-1.0, 1.0):
        hx, hy = side * 1.32, -37.85
        end_x, end_y = hx - side * 0.45, hy - 1.05
        mb.add_cylinder((hx, hy, -0.30), (hx, hy, 2.05), 0.035, 6, sd)
        mb.add_cylinder((end_x, end_y, -0.30), (end_x, end_y, 2.05), 0.03, 6, sd)
        mb.add_oriented_box((hx, hy, 0.15), (end_x, end_y, 0.15), 0.03, 0.05, sd)
        mb.add_oriented_box((hx, hy, 1.85), (end_x, end_y, 1.85), 0.03, 0.05, sd)
        for p in (0.25, 0.5, 0.75):
            mb.add_cylinder((hx + (end_x - hx) * p, hy + (end_y - hy) * p, 0.15),
                            (hx + (end_x - hx) * p, hy + (end_y - hy) * p, 2.02), 0.015, 5, sd)
    mb.build(col)

    add_3d_text(
        col,
        "Text_1910_Tunnel_Plaque",
        "MUNICH TUNNEL\nPLAYERS' TUNNEL 1910",
        (0.0, y_front + 0.095, 3.01),
        (math.pi * 0.5, 0.0, math.pi),
        size=0.145,
        extrude=0.015,
        mat=mats["steel_dark"],
    )

    # 4. South_Dugouts: X[-12.5,-2.5] & [+2.5,+12.5], Y[-39.75,-37.20], 8 crimson sport seats each + plexiglass
    db = FastMeshBuilder("South_Dugouts")
    gm = mats["plexiglass"]
    y_f, y_b, z_fl = -37.20, -39.75, -0.18
    for x_min, x_max in ((-12.50, -2.50), (2.50, 12.50)):
        db.add_box(x_min, x_max, y_b, y_f, z_fl - 0.17, z_fl, dm)
        db.add_box(x_min, x_max, y_b - 0.22, y_b, z_fl, 0.85, bm)
        db.add_box(x_min, x_min + 0.28, y_b, y_f, z_fl, 0.85, bm)
        db.add_box(x_max - 0.28, x_max, y_b, y_f, z_fl, 0.85, bm)
        inner_span = (x_max - x_min) - 1.4
        for i in range(8):
            sx = x_min + 0.7 + (i + 0.5) * (inner_span / 8.0)
            db.add_box(sx - 0.16, sx + 0.16, -39.15, -38.80, z_fl, z_fl + 0.28, sd)
            db.add_box(sx - 0.28, sx + 0.28, -39.25, -38.70, z_fl + 0.28, z_fl + 0.42, rm)
            db.add_box(sx - 0.27, sx + 0.27, -39.40, -39.21, z_fl + 0.42, z_fl + 1.08, rm)
            db.add_box(sx - 0.19, sx + 0.19, -39.37, -39.19, z_fl + 1.08, z_fl + 1.24, rm)
        arc_pts = [
            (y_b - 0.05, 0.85),
            (y_b - 0.05, 1.55),
            (y_b + 0.35, 1.98),
            (y_b + 1.15, 2.18),
            (y_f - 0.15, 2.15),
        ]
        rib_xs = [x_min + 0.14 + (x_max - x_min - 0.28) * k / 4.0 for k in range(5)]
        for rx in rib_xs:
            for k in range(len(arc_pts) - 1):
                db.add_oriented_box((rx, arc_pts[k][0], arc_pts[k][1]), (rx, arc_pts[k + 1][0], arc_pts[k + 1][1]), 0.07, 0.07, sd)
        for k in range(len(arc_pts) - 1):
            db.add_quad((x_min + 0.14, arc_pts[k][0], arc_pts[k][1]),
                        (x_max - 0.14, arc_pts[k][0], arc_pts[k][1]),
                        (x_max - 0.14, arc_pts[k + 1][0], arc_pts[k + 1][1]),
                        (x_min + 0.14, arc_pts[k + 1][0], arc_pts[k + 1][1]), gm)
        db.add_cylinder((x_min + 0.14, y_f - 0.15, 2.15), (x_max - 0.14, y_f - 0.15, 2.15), 0.045, 6, rm)
        db.add_quad((x_min + 0.16, y_b, 0.85), (x_min + 0.16, y_f - 0.15, 0.85),
                    (x_min + 0.16, y_f - 0.15, 2.15), (x_min + 0.16, y_b + 0.35, 1.98), gm)
        db.add_quad((x_max - 0.16, y_b, 0.85), (x_max - 0.16, y_f - 0.15, 0.85),
                    (x_max - 0.16, y_f - 0.15, 2.15), (x_max - 0.16, y_b + 0.35, 1.98), gm)
    db.build(col)

    # 5. SW_Corner_Tunnel: RotZ=-45 deg at (-56.40, -37.90, 0.0), flush wall-tucked scissor X-struts
    sb = FastMeshBuilder("SW_Corner_Tunnel")
    rv = mats["red_vinyl"]
    gt = mats["gold_trim"]
    x0, x1 = -2.25, 2.25
    xi0, xi1 = -1.87, 1.87
    yf, yb = 0.00, -3.50
    zf, zi, zo = 0.00, 2.65, 3.20

    sb.add_quad((x0, yb, zf), (x1, yb, zf), (x1, yf, zf), (x0, yf, zf), st)
    sb.add_box(x0, xi0, -0.35, yf, zf, zo, rm)
    sb.add_box(xi1, x1, -0.35, yf, zf, zo, rm)
    sb.add_box(xi0, xi1, -0.35, yf, zi, zo, rm)
    for sx in (x0 + 0.19, x1 - 0.19):
        sb.add_quad((sx - 0.10, yf + 0.01, 2.95), (sx, yf + 0.01, 2.83),
                    (sx + 0.10, yf + 0.01, 2.95), (sx, yf + 0.01, 3.07), gt)
        sb.add_quad((sx - 0.09, yf + 0.01, 2.05), (sx + 0.09, yf + 0.01, 2.05),
                    (sx + 0.09, yf + 0.01, 2.22), (sx - 0.09, yf + 0.01, 2.22), led_w)

    bay_len = (abs(yb - (-0.35))) / 4.0
    for b in range(4):
        yb0 = -0.35 - b * bay_len
        yb_m = yb0 - bay_len * 0.5
        yb1 = yb0 - bay_len
        sb.add_quad((x0 + 0.05, yb0, zf), (x0 + 0.05, yb_m, zf), (x0 + 0.15, yb_m, zi + 0.08), (x0 + 0.05, yb0, zi), rv)
        sb.add_quad((x0 + 0.15, yb_m, zf), (x0 + 0.05, yb1, zf), (x0 + 0.05, yb1, zi), (x0 + 0.15, yb_m, zi + 0.08), rv)
        sb.add_quad((x1 - 0.05, yb0, zf), (x1 - 0.05, yb_m, zf), (x1 - 0.15, yb_m, zi + 0.08), (x1 - 0.05, yb0, zi), rv)
        sb.add_quad((x1 - 0.15, yb_m, zf), (x1 - 0.05, yb1, zf), (x1 - 0.05, yb1, zi), (x1 - 0.15, yb_m, zi + 0.08), rv)
        sb.add_quad((x0 + 0.05, yb0, zi), (x1 - 0.05, yb0, zi), (x1 - 0.15, yb_m, zi + 0.12), (x0 + 0.15, yb_m, zi + 0.12), rv)
        sb.add_quad((x0 + 0.15, yb_m, zi + 0.12), (x1 - 0.15, yb_m, zi + 0.12), (x1 - 0.05, yb1, zi), (x0 + 0.05, yb1, zi), rv)
        for sx in (-2.06, 2.06):
            sb.add_oriented_box((sx, yb0 - 0.02, 0.25), (sx, yb1 + 0.02, 2.35), 0.025, 0.025, sd)
            sb.add_oriented_box((sx, yb0 - 0.02, 2.35), (sx, yb1 + 0.02, 0.25), 0.025, 0.025, sd)

    sw_obj = sb.build(col)
    sw_obj.location = (-56.40, -37.90, 0.0)
    sw_obj.rotation_euler = (0.0, 0.0, -math.pi * 0.25)
    sw_obj.scale = (1.0, 1.0, 1.0)

    k45 = math.sqrt(0.5)
    add_3d_text(
        col,
        "SW_Tunnel_Sign_Text",
        "MANCHESTER UNITED",
        (-56.40 + 0.015 * k45, -37.90 + 0.015 * k45, 2.92),
        (math.pi * 0.5, 0.0, 3.0 * math.pi * 0.25),
        size=0.27,
        extrude=0.015,
        mat=led_w,
    )

    # 6. Colliders (all properly positioned; fixes broken COL_LED_North at Y=0!)
    def make_col(name, builder):
        o = builder.build(col)
        o.display_type = "WIRE"
        o.hide_render = True
        return o

    c_g = FastMeshBuilder("COL_Pitch_Ground")
    c_g.add_box(-58.5, 58.5, -40.0, 40.0, -0.35, 0.00, dm)
    make_col("COL_Pitch_Ground", c_g)

    for cname, b_fn in (
        ("COL_LED_North", lambda b: b.add_box(-57.80, 57.80, 39.20, 39.55, -0.05, 0.65, dm)),
        ("COL_LED_East", lambda b: b.add_box(57.80, 58.15, -39.20, 39.20, -0.05, 0.65, dm)),
        ("COL_LED_West", lambda b: b.add_box(-58.15, -57.80, -35.50, 39.20, -0.05, 0.65, dm)),
        ("COL_LED_South", lambda b: (
            b.add_box(-54.10, -13.00, -39.55, -39.20, -0.05, 0.65, dm),
            b.add_box(13.00, 57.80, -39.55, -39.20, -0.05, 0.65, dm),
        )),
        ("COL_Dugout_West", lambda b: b.add_box(-12.50, -2.50, -39.75, -37.20, -0.35, 2.20, dm)),
        ("COL_Dugout_East", lambda b: b.add_box(2.50, 12.50, -39.75, -37.20, -0.35, 2.20, dm)),
    ):
        cb = FastMeshBuilder(cname)
        b_fn(cb)
        make_col(cname, cb)

    # Flank colliders for SW 45-deg tunnel leaving full 3.74m doorway walkable
    for cname, offset_perp in (("COL_SW_Tunnel_Wall_L", -2.06), ("COL_SW_Tunnel_Wall_R", 2.06)):
        cb = FastMeshBuilder(cname)
        # Local unit axis: forward NE = (k45, k45), right SE = (k45, -k45)
        ox = offset_perp * k45
        oy = -offset_perp * k45
        p0 = (-56.40 + ox, -37.90 + oy, 1.50)
        p1 = (-58.88 + ox, -40.38 + oy, 1.50)
        cb.add_oriented_box(p0, p1, 0.36, 3.00, dm)
        make_col(cname, cb)

    # 7. Markers
    if bpy.data.objects.get("SPAWN_stadium-hub") is None:
        add_empty(col, "SPAWN_stadium-hub", (0.0, -10.0, 0.0), 1.5)
    add_empty(col, "SPAWN_pitch_center", (0.0, 0.0, 0.0), 1.5)
    add_empty(col, "INT_sw_tunnel", (-56.40, -37.90, 0.0), 1.2)
    add_empty(col, "INT_1910_tunnel", (0.0, -37.20, 0.0), 1.2)

    normalize_collection_names_and_transforms(col)


def fix_site_context_overlaps():
    col = bpy.data.collections.get("00_Site_Context")
    assert col is not None, "Missing 00_Site_Context collection in old_trafford_v2_upgrade.blend"

    existing_away = bpy.data.objects.get("Site_Away_Compound")
    if existing_away is not None and existing_away.type == "MESH" and len(existing_away.data.vertices) > 0:
        mw_e = existing_away.matrix_world
        pts_e = [mw_e @ v.co for v in existing_away.data.vertices]
        cur_mn_x = min(p.x for p in pts_e)
        cur_mn_y = min(p.y for p in pts_e)
        dx = 102.96 - cur_mn_x
        dy = -59.70 - cur_mn_y
        if abs(dx) > 1e-3 or abs(dy) > 1e-3:
            for v in existing_away.data.vertices:
                v.co.x += dx
                v.co.y += dy
            existing_away.data.update()
            print(f"Repositioned existing Site_Away_Compound by ({dx:+.2f}, {dy:+.2f}) -> Min=({102.96:.2f}, {-59.70:.2f}).")
    else:
        rail_obj = bpy.data.objects.get("Site_South_Railway_AwayCompound")
        assert rail_obj is not None, "Missing Site_South_Railway_AwayCompound in 00_Site_Context"

        # Separate loose islands belonging to AwayCompound (center_y > -60.0 and center_x > 65.0)
        bm = bmesh.new()
        bm.from_mesh(rail_obj.data)
        mw = rail_obj.matrix_world

        visited = set()
        away_faces = []
        for f in bm.faces:
            if f.index in visited:
                continue
            stack = [f]
            island = []
            while stack:
                cur = stack.pop()
                if cur.index in visited:
                    continue
                visited.add(cur.index)
                island.append(cur)
                for e in cur.edges:
                    for lf in e.link_faces:
                        if lf.index not in visited:
                            stack.append(lf)
            pts = [mw @ v.co for face in island for v in face.verts]
            cx = sum(p.x for p in pts) / len(pts)
            cy = sum(p.y for p in pts) / len(pts)
            if cy > -60.0 and cx > 65.0:
                away_faces.extend(island)

        if away_faces:
            away_mesh = bpy.data.meshes.new("Site_Away_Compound")
            away_bm = bmesh.new()
            vmap = {}
            for f in away_faces:
                new_verts = []
                for v in f.verts:
                    nv = vmap.get(v.index)
                    if nv is None:
                        # Convert to world pos and translate +37.0m X, -1.2m Y (clean clearance from Clock Tower, East Plaza & Railway)
                        wp = mw @ v.co
                        nv = away_bm.verts.new((wp.x + 37.0, wp.y - 1.2, wp.z))
                        vmap[v.index] = nv
                    new_verts.append(nv)
                nf = away_bm.faces.new(new_verts)
                nf.material_index = f.material_index
            away_bm.normal_update()
            away_bm.to_mesh(away_mesh)
            away_bm.free()

            for mat in rail_obj.data.materials:
                away_mesh.materials.append(mat)
            away_obj = bpy.data.objects.new("Site_Away_Compound", away_mesh)
            col.objects.link(away_obj)

            # Delete moved faces from railway mesh & purge orphan vertices
            bmesh.ops.delete(bm, geom=away_faces, context="FACES")
            orphan_verts = [v for v in bm.verts if not v.link_faces]
            if orphan_verts:
                bmesh.ops.delete(bm, geom=orphan_verts, context="VERTS")
            bm.normal_update()
            bm.to_mesh(rail_obj.data)
            rail_obj.data.update()
            print(f"Moved {len(away_faces)} AwayCompound faces (+37.0m X, -1.2m Y) into Site_Away_Compound.")
        else:
            print("No overlapping AwayCompound faces found (already split or clean).")
        bm.free()

    # Keep SPAWN_away_compound synced with moved compound
    sp_away = bpy.data.objects.get("SPAWN_away_compound")
    if sp_away is not None:
        sp_away.location = (121.0, -56.2, 0.15)

    normalize_collection_names_and_transforms(col)


def export_collection(col_name, filepath):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    win = bpy.context.window_manager.windows[0]
    area = next((a for a in win.screen.areas if a.type == "VIEW_3D"), win.screen.areas[0])
    region = next((r for r in area.regions if r.type == "WINDOW"), area.regions[0])
    objs = list(bpy.data.collections[col_name].objects)
    act = next((o for o in objs if o.type == "MESH"), objs[0] if objs else None)
    with bpy.context.temp_override(window=win, area=area, region=region, active_object=act, selected_objects=objs):
        bpy.ops.export_scene.gltf(
            filepath=filepath,
            export_format="GLB",
            collection=col_name,
            export_yup=True,
            export_apply=True,
            export_draco_mesh_compression_enable=True,
            export_draco_mesh_compression_level=6,
        )


def main():
    if os.path.normpath(bpy.data.filepath or "") != os.path.normpath(UPGRADE_V2):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    mats = ensure_step2_materials()
    upgrade_pitch_collection(mats)
    fix_site_context_overlaps()

    bpy.ops.wm.save_as_mainfile(filepath=UPGRADE_V2)
    export_collection("01_Pitch", EXPORT_PITCH)
    export_collection("00_Site_Context", EXPORT_SITE)

    kb_p = os.path.getsize(EXPORT_PITCH) / 1024.0
    kb_s = os.path.getsize(EXPORT_SITE) / 1024.0
    print(f"STEP 2 DONE -> 01_pitch.glb ({kb_p:.1f} KB) | 00_site_context.glb ({kb_s:.1f} KB)")


if __name__ == "__main__":
    main()
