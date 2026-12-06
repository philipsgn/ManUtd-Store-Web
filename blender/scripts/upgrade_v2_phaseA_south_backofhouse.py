"""
Old Trafford v2 Phase A — Walkable Sub-Stand Player & Back-of-House Circulation
Operates directly on `blender/scenes/old_trafford_v2_upgrade.blend`:

1. Hollows out sub-stand blocking geometry beneath `03_South_Stand` & `Corner_SW`:
   - Removes the `Z = -0.35..0.00` horizontal slab blocking the underground floor.
   - Replaces `Corner_SW`'s pinched sector cheeks with a full 3.8m+ diagonal-to-South portal throat
     aligned 1:1m to `SW_Corner_Tunnel`'s back mouth (`(-58.88, -40.38, 0.0)`), and removes its
     redundant `Z = 0.0` plate under Away Dressing / SW Ramp.
   - Re-builds `South_Terracing` front steps 0..4 behind `SW_Corner_Tunnel` (`X[-58.0, -55.6]`)
     as a concrete SW Tunnel Portal Hood (`Z = 2.90..3.15m`) so the ramp has >= 2.85m headroom.
   - Removes obstructing seats in `South_Seats_Red` on rows 0..3 above that tunnel hood (`X < -55.4`).

2. Builds seamless interconnected Back-of-House Architecture inside `03_South_Stand` (`Z = -1.50..+1.80`):
   - `South_SW_Tunnel_Ramp`: Continuous enclosed vestibule + 6.1 deg ramp descending from
     `SW_Corner_Tunnel` back throat (`(-58.88, -40.38, 0.0)`) smoothly down into the South N-S shaft
     (`X[-59.25, -55.65]`) ending flush in the Players' Corridor (`Y = -54.20, Z = -1.50`).
   - `South_Players_Corridor`: Enclosed 3.6m-wide E-W spine (`X[-65.00, -2.60], Y[-57.80, -54.20], Z[-1.50, +1.80]`)
     with framed OPEN doorways (`width >= 2.4m`, zero blocking walls/doors) into all 4 rooms.
   - `South_Rooms_BackOfHouse`: Real walled enclosures (floor `Z = -1.50`, ceiling `Z = +1.80`) for:
     * Away Dressing Room (`X[-73.50, -59.45], Y[-54.00, -43.20]`) — doorway `X[-63.20, -60.80]`
     * Home Dressing Room (`X[-53.20, -37.00], Y[-54.00, -43.20]`) — doorway `X[-46.30, -43.70]`
     * Mixed Zone (`X[-36.20, -20.00], Y[-54.00, -43.20]`) — dual doorways `X[-33.20, -30.80]` & `[-25.20, -22.80]`
     * Press Conference Room (`X[-18.60, -2.60], Y[-54.00, -43.20]`) — doorway `X[-11.80, -9.40]`

3. Reuses and precisely docks rich `v1` furnishings into each room (`03_South_Stand`),
   clearing South locker Bays 3 & 4 in front of the Home Dressing doorway and shifting
   Press Room by dZ = -0.30m (offsetting the center aisle camera) so every doorway is walkable.

4. Generates clean walkable `COL_*` floor/wall colliders leaving open portals & doorways (`>= 2.4m`),
   saves `old_trafford_v2_upgrade.blend`, and exports Draco `.glb` for `03_south_stand.glb` & `04_west_east_stands.glb`.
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

from build_v2_m01_pitch import FastMeshBuilder, make_mat
from upgrade_v2_step3_south_west_east import (
    AISLE_YS_WE,
    MASTER_V1,
    UPGRADE_V2,
    VOM_XS_SOUTH,
    add_l_chair,
    add_stepped_strip,
    ensure_step3_materials,
    normalize_collection,
    remove_objects,
)

EXPORT_SOUTH = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\03_south_stand.glb"
EXPORT_WE = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\04_west_east_stands.glb"

INV_SQRT2 = 1.0 / math.sqrt(2.0)


def diag_to_world(s, t, z):
    """Maps SW Tunnel diagonal frame (s into SW, t NW-to-SE) to World (X, Y, Z)."""
    return (-(s + t) * INV_SQRT2, -(s - t) * INV_SQRT2, z)


def ensure_phaseA_materials(base_mats):
    def get_or_make(name, base_color, roughness=0.75, metallic=0.0, emission=None, emission_strength=0.0):
        m = bpy.data.materials.get(name)
        if m is not None:
            return m
        return make_mat(
            name,
            base_color,
            roughness=roughness,
            metallic=metallic,
            emission=emission,
            emission_strength=emission_strength,
        )

    mats = dict(base_mats)
    mats.update({
        "rubber_floor": get_or_make("MAT_Rubber_Floor", (0.075, 0.08, 0.09), roughness=0.72),
        "charcoal_wall": get_or_make("MAT_BOH_Charcoal_Wall", (0.14, 0.15, 0.175), roughness=0.78),
        "upper_wall": get_or_make("MAT_White_Plaster", (0.82, 0.81, 0.79), roughness=0.82),
        "crimson_band": get_or_make("MAT_Crimson_WallPad", (0.58, 0.05, 0.055), roughness=0.55),
        "ceiling_tile": get_or_make("MAT_BOH_Ceiling", (0.20, 0.21, 0.23), roughness=0.80),
        "led_warm": get_or_make("MAT_LED_Warm", (1.0, 0.92, 0.78), roughness=0.25, emission=(1.0, 0.90, 0.74), emission_strength=4.5),
        "led_white": get_or_make("MAT_LED_White", (0.95, 0.97, 1.0), roughness=0.20, emission=(0.94, 0.97, 1.0), emission_strength=5.0),
        "led_red": get_or_make("MAT_LED_Red", (0.95, 0.12, 0.10), roughness=0.25, emission=(0.92, 0.10, 0.08), emission_strength=3.5),
        "door_frame": get_or_make("MAT_Black_Steel", (0.06, 0.065, 0.075), roughness=0.35, metallic=0.82),
        "crimson_accent": get_or_make("MAT_ManUtd_Red", (0.78, 0.055, 0.04), roughness=0.36, metallic=0.12),
    })
    return mats


def add_wall_with_openings(mb, y0, y1, x_start, x_end, z_bot, z_top, openings, mat_lower, mat_upper, mat_trim, mat_frame):
    """
    Builds a real multi-segment architectural wall running X=[x_start, x_end] along Y=[y0, y1]
    from z_bot to z_top with crisp framed rectangular OPEN doorways:
    `openings` = list of (ox0, ox1, oz_top) ordered left-to-right.
    """
    z_dado = z_bot + 1.45
    z_band_top = z_dado + 0.28
    cursor_x = x_start
    for ox0, ox1, oz_top in sorted(openings):
        if ox0 > cursor_x + 0.01:
            # Lower charcoal dado
            mb.add_box(cursor_x, ox0, y0, y1, z_bot, z_dado, mat_lower)
            # Red accent stripe band
            mb.add_box(cursor_x, ox0, y0 - 0.01, y1 + 0.01, z_dado, z_band_top, mat_trim)
            # Upper wall to ceiling
            mb.add_box(cursor_x, ox0, y0, y1, z_band_top, z_top, mat_upper)
        # Header transom above doorway
        if oz_top < z_top - 0.01:
            mb.add_box(ox0, ox1, y0, y1, oz_top, z_top, mat_upper)
        # Sleek steel architectural door frame jambs + lintel + threshold strip (NO solid door!)
        mb.add_box(ox0 - 0.06, ox0 + 0.06, y0 - 0.04, y1 + 0.04, z_bot, oz_top + 0.06, mat_frame)
        mb.add_box(ox1 - 0.06, ox1 + 0.06, y0 - 0.04, y1 + 0.04, z_bot, oz_top + 0.06, mat_frame)
        mb.add_box(ox0 - 0.06, ox1 + 0.06, y0 - 0.04, y1 + 0.04, oz_top, oz_top + 0.10, mat_frame)
        mb.add_box(ox0, ox1, y0 - 0.02, y1 + 0.02, z_bot, z_bot + 0.015, mat_frame)
        cursor_x = ox1
    if x_end > cursor_x + 0.01:
        mb.add_box(cursor_x, x_end, y0, y1, z_bot, z_dado, mat_lower)
        mb.add_box(cursor_x, x_end, y0 - 0.01, y1 + 0.01, z_dado, z_band_top, mat_trim)
        mb.add_box(cursor_x, x_end, y0, y1, z_band_top, z_top, mat_upper)


def add_solid_wall_x_const(mb, x0, x1, y_start, y_end, z_bot, z_top, mat_lower, mat_upper, mat_trim):
    z_dado = z_bot + 1.45
    z_band_top = z_dado + 0.28
    mb.add_box(x0, x1, y_start, y_end, z_bot, z_dado, mat_lower)
    mb.add_box(x0 - 0.01, x1 + 0.01, y_start, y_end, z_dado, z_band_top, mat_trim)
    mb.add_box(x0, x1, y_start, y_end, z_band_top, z_top, mat_upper)


def add_ceiling_with_led(mb, x0, x1, y0, y1, z_ceil, mat_ceil, mat_led, strip_xs=None, strip_ys=None, strip_len_dir="X"):
    """Builds room ceiling slab + recessed glowing LED troffers (slightly proud underneath at z_ceil - 0.02)."""
    mb.add_box(x0, x1, y0, y1, z_ceil, z_ceil + 0.14, mat_ceil)
    if strip_len_dir == "X" and strip_ys:
        for sy in strip_ys:
            mb.add_box(x0 + 0.8, x1 - 0.8, sy - 0.18, sy + 0.18, z_ceil - 0.02, z_ceil + 0.01, mat_led)
    elif strip_len_dir == "Y" and strip_xs:
        for sx in strip_xs:
            mb.add_box(sx - 0.18, sx + 0.18, y0 + 0.8, y1 - 0.8, z_ceil - 0.02, z_ceil + 0.01, mat_led)


def rebuild_south_terracing_and_seats_hollow(col_south, mats):
    """
    Rebuilds South_Terracing & South_Seats_Red from v2 Step 3 while:
    1. OMITTING the horizontal Z=-0.35..0.00 blocking slab inside the sub-stand volume so Z=-2.0..+1.8 is hollow.
    2. Carving the SW Tunnel interior ramp hood (`X[-58.0, -55.45]`, steps 0..4) with `Z_soffit >= 2.85m`,
       and keeping East side / rest of South Stand 100% intact!
    """
    remove_objects(["South_Terracing", "South_Seats_Red", "COL_South_Tier1_Ramp"])

    sb = FastMeshBuilder("South_Terracing")
    cg = mats["concrete_grey"]
    cd = mats["concrete_dark"]
    ys = mats["yellow_safety"]
    bs = mats["brushed_steel"]
    sd = mats["dark_steel"]

    # Front toe parapet wall: leave Central 1910 Tunnel ([-2.5, +2.5]) AND SW Tunnel transition (X < -55.45) open!
    sb.add_box(-55.45, -2.50, -40.17, -39.83, 0.00, 1.20, cg)
    sb.add_box(2.50, 58.00, -40.17, -39.83, 0.00, 1.20, cg)

    x_pts = [-58.00, -55.45]
    for vx in VOM_XS_SOUTH:
        x_pts.extend([vx - 1.25, vx - 0.70, vx + 0.70, vx + 1.25])
    x_pts = sorted(set(x_pts + [-3.60, -2.50, 2.50, 3.60, 58.00]))

    s_r0, s_z0, s_dr, s_dz, s_n = 40.00, 1.20, 0.80, 0.45, 22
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
            # Leave s=0..4 (Y>-43.60, Z<3.45m) elevated cleanly above SW Tunnel Ramp portal hood!
            add_stepped_strip(sb, p_s, s_r0 + 5 * s_dr, s_z0 + 5 * s_dz, s_dr, s_dz, s_n - 5, cg, cg, ym)
        elif in_1910:
            add_stepped_strip(sb, p_s, s_r0 + 6 * s_dr, s_z0 + 6 * s_dz, s_dr, s_dz, s_n - 6, cg, cg, ym)
        elif in_stairs:
            add_stepped_strip(sb, p_s, 39.85, 0.05, (57.60 - 39.85) / 24.0, (11.10 - 0.05) / 24.0, 24, cd, cg, ys)
        elif in_vom:
            add_stepped_strip(sb, p_s, s_r0, s_z0, s_dr, s_dz, 4, cg, cg, ym)
            add_stepped_strip(sb, p_s, s_r0 + 10 * s_dr, s_z0 + 10 * s_dz, s_dr, s_dz, s_n - 10, cg, cg, ym)
        else:
            add_stepped_strip(sb, p_s, s_r0, s_z0, s_dr, s_dz, s_n, cg, cg, ym)

    # Overhead SW Tunnel Portal Hood bridging Corner_SW canopy height (Z=3.20..3.45) smoothly into Step 5
    sb.add_box(-58.00, -55.45, -44.00, -40.00, 3.15, 3.45, cg)
    # Cheek closure slab between Y=-40.0..-44.0 along X=-55.45 down to ramp wall
    sb.add_quad((-55.45, -40.0, 1.20), (-55.45, -44.0, 3.45), (-55.45, -40.0, 3.45), (-55.45, -40.0, 3.15), cg)

    # 6 Recessed Vomitories (Phase B will punch them open; keep matching Step 3 geometry intact for now)
    for vx in VOM_XS_SOUTH:
        vx0, vx1 = vx - 1.25, vx + 1.25
        sb.add_quad((vx1, -43.2, 3.00), (vx0, -43.2, 3.00), (vx0, -51.0, 2.65), (vx1, -51.0, 2.65), cg)
        for wx0, wx1 in ((vx0 - 0.16, vx0), (vx1, vx1 + 0.16)):
            sb.add_box(wx0, wx1, -51.0, -48.0, 2.65, 5.70, sd)
            sb.add_quad((wx0, -43.2, 3.00), (wx1, -43.2, 3.00), (wx1, -48.0, 5.70), (wx0, -48.0, 5.70), cg)
            sb.add_quad((wx0, -43.2, 2.65), (wx0, -48.0, 2.65), (wx0, -48.0, 5.70), (wx0, -43.2, 3.00), sd)
            sb.add_quad((wx1, -43.2, 3.00), (wx1, -48.0, 5.70), (wx1, -48.0, 2.65), (wx1, -43.2, 2.65), sd)
            sb.add_cylinder((0.5 * (wx0 + wx1), -43.2, 3.85), (0.5 * (wx0 + wx1), -48.0, 6.55), 0.04, 6, bs)
        sb.add_box(vx0 - 0.16, vx1 + 0.16, -51.0, -48.0, 5.30, 5.70, cg)
        sb.add_box(vx0 - 0.16, vx1 + 0.16, -51.3, -50.9, 2.65, 5.70, sd)

    # Structural seating underside soffit:
    # Keep thin 0.45m structural stair soffit so Y=-43.2 sits at Z=2.35m (> +1.80m Phase A ceiling!)
    sb.add_quad((-2.5, -40.0, 0.70), (-55.45, -40.0, 0.70), (-55.45, -57.6, 10.60), (-2.5, -57.6, 10.60), cd)
    sb.add_quad((-55.45, -44.0, 2.95), (-58.0, -44.0, 2.95), (-58.0, -57.6, 10.60), (-55.45, -57.6, 10.60), cd)
    sb.add_quad((58.0, -40.0, 0.70), (2.5, -40.0, 0.70), (2.5, -57.6, 10.60), (58.0, -57.6, 10.60), cd)
    sb.add_quad((2.5, -44.8, 3.65), (-2.5, -44.8, 3.65), (-2.5, -57.6, 10.60), (2.5, -57.6, 10.60), cd)
    sb.add_box(-2.50, 2.50, -44.80, -40.20, 3.62, 3.90, cg)

    # ONLY put ground-level floor slab behind Phase A (-2.5..+58) and south of Players' Corridor (-62..-58.0)!
    # Leave X[-58.0, -2.5] Y[-58.0, -40.0] Z[-2.0, +1.80] 100% HOLLOW!
    sb.add_box(-2.50, 58.00, -62.00, -44.00, -0.35, 0.00, cg)
    sb.add_box(-58.00, -2.50, -62.00, -58.00, -0.35, 0.00, cg)

    # Upper Press/Media End Gables ONLY above Corner_SW/SE (Y=-62.0..-56.4, Z=12.60..28.0) + Brick Rear Return
    for gx0, gx1 in ((-65.00, -64.40), (64.40, 65.00)):
        sb.add_box(gx0, gx1, -62.00, -56.40, 12.60, 28.00, cg)
        sb.add_box(gx0, gx1, -62.00, -61.20, 0.00, 12.60, mats["brick"])

    sb.build(col_south)

    # Rebuild South_Seats_Red trimming rows 0..4 at X < -55.45 above SW Tunnel hood
    rm = mats["seat_red"]
    ss = FastMeshBuilder("South_Seats_Red")
    for row in range(22):
        y_center = -40.425 - row * 0.80
        z_seat = 1.77 + row * 0.45
        for ix in range(-58, 58):
            cx = ix + 0.5
            if cx < -55.45 and row < 5:
                continue  # Above SW Tunnel Portal Hood
            if abs(cx) < 3.65 and (row < 6 or abs(cx) >= 2.35):
                continue
            if any(abs(cx - ax) < 0.85 for ax in VOM_XS_SOUTH):
                continue
            if any(abs(cx - vx) < 1.40 for vx in VOM_XS_SOUTH) and (4 <= row <= 10):
                continue
            add_l_chair(ss, cx, y_center, z_seat, 0.0, 1.0, rm, width=0.46, depth=0.31, back_t=0.07, pan_h=0.07, back_h=0.49)
    ss.build(col_south)


def rebuild_corner_sw_hollow_throat(mats):
    """
    Rebuilds ONLY `Corner_SW` in `04_West_East_Stands` so that:
    1. Its old Z=0.00 flat ground plate no longer slices through Away Dressing / SW Tunnel Ramp.
    2. Its SW Tunnel throat (theta 196..254, s=0..8) omits any pinching cheek walls inside the
       walkable SW_Corner_Tunnel envelope so walking straight through (-58.88, -40.38) has
       ZERO blocking geometry!
    """
    col_we = bpy.data.collections.get("04_West_East_Stands")
    assert col_we is not None, "Missing 04_West_East_Stands"
    remove_objects(["Corner_SW", "COL_Corner_SW"])

    cg = mats["concrete_grey"]
    cd = mats["concrete_dark"]
    br = mats["brick"]

    cb = FastMeshBuilder("Corner_SW")
    n_seg = 12
    n_steps = 18
    px, py, t_start, t_end = -58.00, -40.00, 180.0, 270.0

    def step_rx(s):
        return (s / n_steps) * 11.20

    def step_ry(s):
        return (s / n_steps) * 17.60

    def step_z(s, th_deg):
        a = abs(th_deg - 270.0) / 90.0
        z_top = 11.10 + (7.50 - 11.10) * a
        return 1.20 + (s / n_steps) * (z_top - 1.20)

    def soffit_z(s, th_deg):
        a = abs(th_deg - 270.0) / 90.0
        z_top = 10.20 + (6.70 - 10.20) * a
        return 0.70 + (s / n_steps) * (z_top - 0.70)

    def wall_top_z(th_deg):
        a = abs(th_deg - 270.0) / 90.0
        return 12.20 + (12.00 - 12.20) * a

    def pt_ell(rx, ry, th_deg, z):
        th = math.radians(th_deg)
        return (px + rx * math.cos(th), py + ry * math.sin(th), z)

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
        # Wide open 60-deg cut around diagonal 225 so zero Corner_SW cheek/step hits the 45-deg vestibule!
        in_sw_cut = 195.0 <= t_mid <= 255.0

        if in_sw_cut:
            add_c_steps(8, n_steps - 8, ta, tb)
            p_in_a, p_in_b = pt_step(0, ta, 3.60), pt_step(0, tb, 3.60)
            p_out_a, p_out_b = pt_step(8, ta, 4.40), pt_step(8, tb, 4.40)
            cb.add_quad(p_in_a, p_in_b, p_out_b, p_out_a, cg)
            cb.add_quad(p_in_a, p_in_b, pt_step(0, tb, step_z(8, tb)), pt_step(0, ta, step_z(8, ta)), cd)
            cb.add_quad(p_out_a, p_out_b, pt_step(n_steps, tb, soffit_z(n_steps, tb)), pt_step(n_steps, ta, soffit_z(n_steps, ta)), cd)
        else:
            # Keep West toe parapet starting outside X < -60.4 so SW canopy back left corner (-60.20, -39.05) stays open
            if t_mid < 200.0:
                cb.add_quad(pt_ell(2.5, 0.5, ta, 0.0), pt_ell(2.5, 0.5, tb, 0.0), pt_ell(2.5, 0.5, tb, 1.20), pt_ell(2.5, 0.5, ta, 1.20), cg)
                add_c_steps(2, n_steps - 2, ta, tb)
                cb.add_quad(pt_step(2, ta, soffit_z(2, ta)), pt_step(2, tb, soffit_z(2, tb)),
                            pt_step(n_steps, tb, soffit_z(n_steps, tb)), pt_step(n_steps, ta, soffit_z(n_steps, ta)), cd)
            else:
                cb.add_quad(pt_ell(0.0, 0.0, ta, 0.0), pt_ell(0.0, 0.0, tb, 0.0), pt_ell(0.0, 0.0, tb, 1.20), pt_ell(0.0, 0.0, ta, 1.20), cg)
                add_c_steps(0, n_steps, ta, tb)
                cb.add_quad(pt_step(0, ta, soffit_z(0, ta)), pt_step(0, tb, soffit_z(0, tb)),
                            pt_step(n_steps, tb, soffit_z(n_steps, tb)), pt_step(n_steps, ta, soffit_z(n_steps, ta)), cd)

        # Brick exterior wall all around Corner_SW (X=-88..-58, Y=-62..-40 perimeter -> stays well outside Away Dressing X[-73.5,-59.5], Y[-54,-43]!)
        wt_a, wt_b = wall_top_z(ta), wall_top_z(tb)
        cb.add_quad(pt_ell(30.00, 22.00, tb, 0.00), pt_ell(30.00, 22.00, ta, 0.00),
                    pt_ell(30.00, 22.00, ta, wt_a), pt_ell(30.00, 22.00, tb, wt_b), br)

        # Flat upper walkway deck & parapet (NO Z=0.0 slab blocking underground!)
        cb.add_quad(pt_step(n_steps, ta), pt_step(n_steps, tb),
                    pt_ell(29.55, 21.55, tb, step_z(n_steps, tb)), pt_ell(29.55, 21.55, ta, step_z(n_steps, ta)), cg)
        cb.add_quad(pt_ell(29.55, 21.55, ta, step_z(n_steps, ta)), pt_ell(29.55, 21.55, tb, step_z(n_steps, tb)),
                    pt_ell(29.55, 21.55, tb, wt_b), pt_ell(29.55, 21.55, ta, wt_a), cg)
        cb.add_quad(pt_ell(29.55, 21.55, ta, wt_a), pt_ell(29.55, 21.55, tb, wt_b),
                    pt_ell(30.00, 22.00, tb, wt_b), pt_ell(30.00, 22.00, ta, wt_a), cg)

    # Outer cheek trim ONLY at wide edges theta=195 & 255 from step 3..8 (never near tunnel passage!)
    for th_side in (195.0, 255.0):
        cb.add_quad(pt_step(3, th_side, 1.8), pt_step(8, th_side, 3.0), pt_step(8, th_side, 4.40), pt_step(3, th_side, 3.85), cd)

    # Trim low corner faces intersecting the rectangular SW Tunnel vestibule box (X>=-60.5, Y>=-44.5, Z<3.45)
    cb_obj = cb.build(col_we)
    bm_c = bmesh.new()
    bm_c.from_mesh(cb_obj.data)
    # Bisect along X = -60.60 and Y = -44.20 on lower faces Z < 3.60 so nothing pokes into the vestibule!
    low_geom = []
    for f in bm_c.faces:
        if f.calc_center_median().z < 3.60 and any(v.co.x > -61.5 and v.co.y > -45.5 for v in f.verts):
            low_geom.append(f)
    if low_geom:
        sub = set(low_geom) | {e for f in low_geom for e in f.edges} | {v for f in low_geom for v in f.verts}
        bmesh.ops.bisect_plane(bm_c, geom=list(sub), plane_co=(-60.55, -42.0, 1.5), plane_no=(1, 0, 0), clear_outer=False)
        bmesh.ops.bisect_plane(bm_c, geom=list(bm_c.verts) + list(bm_c.edges) + list(bm_c.faces), plane_co=(-59.0, -44.20, 1.5), plane_no=(0, 1, 0), clear_outer=False)
        del_f = [
            f for f in bm_c.faces
            if f.calc_center_median().x > -60.54 and f.calc_center_median().y > -44.19 and f.calc_center_median().z < 3.45
        ]
        if del_f:
            bmesh.ops.delete(bm_c, geom=del_f, context="FACES")
        bm_c.normal_update()
        bm_c.to_mesh(cb_obj.data)
        cb_obj.data.update()
    bm_c.free()

    # Also trim West_East_Terracing front parapet & low step 0..3 inside SW canopy (X>=-60.6, Y<=-36.3, Z<3.45)
    wet = bpy.data.objects.get("West_East_Terracing")
    if wet is not None and wet.type == "MESH":
        bm_w = bmesh.new()
        bm_w.from_mesh(wet.data)
        mw_w = wet.matrix_world
        low_w = [
            f for f in bm_w.faces
            if (mw_w @ f.calc_center_median()).x > -62.5
            and (mw_w @ f.calc_center_median()).x < -57.5
            and (mw_w @ f.calc_center_median()).y < -30.5
            and (mw_w @ f.calc_center_median()).z < 3.45
        ]
        if low_w:
            sub_w = set(low_w) | {e for f in low_w for e in f.edges} | {v for f in low_w for v in f.verts}
            bmesh.ops.bisect_plane(bm_w, geom=list(sub_w), plane_co=(-59.0, -36.30, 1.5), plane_no=(0, -1, 0), clear_outer=False)
            del_w = [
                f for f in bm_w.faces
                if (mw_w @ f.calc_center_median()).x > -60.55
                and (mw_w @ f.calc_center_median()).x < -57.5
                and (mw_w @ f.calc_center_median()).y < -36.31
                and (mw_w @ f.calc_center_median()).z < 3.45
            ]
            if del_w:
                bmesh.ops.delete(bm_w, geom=del_w, context="FACES")
            bm_w.normal_update()
            bm_w.to_mesh(wet.data)
            wet.data.update()
        bm_w.free()

    # Trim any West_East_Seats_Red sitting inside SW canopy clearance (X<-57.5, X>-60.55, Y<-36.3, Z<3.45)
    wseats = bpy.data.objects.get("West_East_Seats_Red")
    if wseats is not None and wseats.type == "MESH":
        bm_s = bmesh.new()
        bm_s.from_mesh(wseats.data)
        mw_s = wseats.matrix_world
        del_s = [
            f for f in bm_s.faces
            if -60.6 <= (mw_s @ f.calc_center_median()).x <= -57.5
            and (mw_s @ f.calc_center_median()).y < -36.3
            and (mw_s @ f.calc_center_median()).z < 3.45
        ]
        if del_s:
            bmesh.ops.delete(bm_s, geom=del_s, context="FACES")
            bm_s.normal_update()
            bm_s.to_mesh(wseats.data)
            wseats.data.update()
        bm_s.free()

    # Walkable corner ground outside sub-stand rooms + tier collider leaving 45-deg SW Tunnel clear
    csw = FastMeshBuilder("COL_Corner_SW")
    csw.add_box(-86.0, -73.7, -62.0, -40.0, -0.40, 0.00, cd)
    csw.add_box(-73.7, -58.0, -62.0, -58.2, -0.40, 0.00, cd)
    for th0, th1 in ((180.0, 195.0), (255.0, 270.0)):
        csw.add_quad(pt_step(2, th0), pt_step(2, th1), pt_step(n_steps, th1), pt_step(n_steps, th0), cd)
    col_csw = csw.build(col_we)
    col_csw.display_type = "WIRE"
    col_csw.hide_render = True
    normalize_collection(col_we)


def build_sw_tunnel_ramp(col_south, mats):
    """
    Constructs `South_SW_Tunnel_Ramp`:
    Connects flush to SW_Corner_Tunnel back mouth (s=70.18, t in [11.20, 14.96], center (-58.88, -40.38, 0.0)),
    wraps cleanly through a chamfered diagonal-to-South vestibule down into the N-S enclosed shaft
    X in [-59.25, -55.65], descending linearly from Z=0.00m at s=70.18 down to Z=-1.50m at Y=-54.20.
    """
    mb = FastMeshBuilder("South_SW_Tunnel_Ramp")
    rf = mats["rubber_floor"]
    cw = mats["charcoal_wall"]
    uw = mats["upper_wall"]
    cb = mats["crimson_band"]
    ct = mats["ceiling_tile"]
    lw = mats["led_warm"]
    bs = mats["brushed_steel"]
    sd = mats["dark_steel"]

    # Centerline & cross-section stations (left_xy, right_xy, z_floor, z_ceil)
    # Station 0: Flush inside SW_Corner_Tunnel (s=69.50, slightly overlapping pitch threshold smoothly)
    # Station 1: Back mouth of SW_Corner_Tunnel (s=70.18, t=[11.20, 14.96]) -> R=(-57.54,-41.70), L=(-60.20,-39.05)
    # NOTE: Viewed looking SW (pitch -> tunnel), LEFT is East/SE side, RIGHT is West/NW side!
    # Wait: let's keep consistent Left-of-walk (East side) vs Right-of-walk (West side)!
    # At s=70.18: t=11.20 is East/SE corner (-57.54, -41.70); t=14.96 is West/NW corner (-60.20, -39.05).
    p_in_e = diag_to_world(69.80, 11.22, 0.0)
    p_in_w = diag_to_world(69.80, 14.94, 0.0)
    p_m_e = diag_to_world(70.18, 11.22, 0.0)    # (-57.56, -41.69)
    p_m_w = diag_to_world(70.18, 14.94, 0.0)    # (-60.19, -39.06)

    # Smooth Hermite-interpolated curved vestibule (no angle kink!) from 45-deg SW_Corner_Tunnel into X[-59.20, -55.65]
    def hermite_pt(p0, t0, p1, t1, u):
        h00 = 2 * u**3 - 3 * u**2 + 1
        h10 = u**3 - 2 * u**2 + u
        h01 = -2 * u**3 + 3 * u**2
        h11 = u**3 - u**2
        return (
            h00 * p0[0] + h10 * t0[0] + h01 * p1[0] + h11 * t1[0],
            h00 * p0[1] + h10 * t0[1] + h01 * p1[1] + h11 * t1[1],
        )

    stations = [
        (p_in_e[0], p_in_e[1], p_in_w[0], p_in_w[1], 0.00, 2.75),
        (p_m_e[0], p_m_e[1], p_m_w[0], p_m_w[1], 0.00, 2.75),
    ]
    n_arc = 5
    for k in range(1, n_arc + 1):
        u = k / n_arc
        # Blend from s=70.18 tangent (-1/sqrt(2), -1/sqrt(2)) cleanly into vertical South tangent (0, -1)
        ex, ey = hermite_pt((p_m_e[0], p_m_e[1]), (-1.2, -1.2), (-55.65, -45.60), (0.0, -3.5), u)
        wx, wy = hermite_pt((p_m_w[0], p_m_w[1]), (-0.9, -2.0), (-59.20, -45.60), (0.0, -4.5), u)
        # Keep West wall cleanly East of Away Dressing outer wall (-59.38) once South of Y=-42.6
        if wy < -42.50:
            wx = max(wx, -59.20)
        zf = -0.60 * u
        zc = 2.75 + (2.28 - 2.75) * u
        stations.append((ex, ey, wx, wy, zf, zc))

    stations.extend([
        (-55.65, -48.50, -59.20, -48.50, -0.90, 2.10),
        (-55.65, -51.40, -59.20, -51.40, -1.20, 1.94),
        (-55.65, -54.20, -59.20, -54.20, -1.50, 1.80),
    ])

    wall_t = 0.20
    for idx in range(len(stations) - 1):
        ex0, ey0, wx0, wy0, zf0, zc0 = stations[idx]
        ex1, ey1, wx1, wy1, zf1, zc1 = stations[idx + 1]

        # 1. Floor ramp slab (anti-slip dark rubber with subtle thickness below)
        mb.add_quad((wx0, wy0, zf0), (ex0, ey0, zf0), (ex1, ey1, zf1), (wx1, wy1, zf1), rf)
        mb.add_quad((ex0, ey0, zf0 - 0.18), (wx0, wy0, zf0 - 0.18), (wx1, wy1, zf1 - 0.18), (ex1, ey1, zf1 - 0.18), sd)

        # 2. Ceiling slab + center recessed LED linear strip (starting after pitch canopy s=70.18)
        if idx >= 1:
            mb.add_quad((ex0, ey0, zc0), (wx0, wy0, zc0), (wx1, wy1, zc1), (ex1, ey1, zc1), ct)
            mb.add_quad((wx0, wy0, zc0 + 0.18), (ex0, ey0, zc0 + 0.18), (ex1, ey1, zc1 + 0.18), (wx1, wy1, zc1 + 0.18), ct)
            # Central warm linear ceiling light strip
            cx0, cy0 = 0.5 * (ex0 + wx0), 0.5 * (ey0 + wy0)
            cx1, cy1 = 0.5 * (ex1 + wx1), 0.5 * (ey1 + wy1)
            dir_v = Vector((cx1 - cx0, cy1 - cy0, 0.0))
            if dir_v.length > 0.01:
                perp = Vector((-dir_v.y, dir_v.x, 0.0)).normalized() * 0.20
                mb.add_quad(
                    (cx0 + perp.x, cy0 + perp.y, zc0 - 0.02),
                    (cx0 - perp.x, cy0 - perp.y, zc0 - 0.02),
                    (cx1 - perp.x, cy1 - perp.y, zc1 - 0.02),
                    (cx1 + perp.x, cy1 + perp.y, zc1 - 0.02),
                    lw,
                )

            # 3. Left (East) & Right (West) solid thick walls with outward direction guaranteed away from centerline
            mid0 = Vector((cx0, cy0, 0.0))
            mid1 = Vector((cx1, cy1, 0.0))
            e_dir = Vector((ex1 - ex0, ey1 - ey0, 0.0)).normalized()
            e_out0 = Vector((-e_dir.y, e_dir.x, 0.0)).normalized()
            if e_out0.dot(Vector((ex0, ey0, 0.0)) - mid0) < 0:
                e_out0 = -e_out0
            w_dir = Vector((wx1 - wx0, wy1 - wy0, 0.0)).normalized()
            w_out0 = Vector((w_dir.y, -w_dir.x, 0.0)).normalized()
            if w_out0.dot(Vector((wx0, wy0, 0.0)) - mid0) < 0:
                w_out0 = -w_out0
            e_out = e_out0 * wall_t
            w_out = w_out0 * wall_t

            for side_pts, out_v, sign in (
                (((ex0, ey0), (ex1, ey1)), e_out, 1),
                (((wx0, wy0), (wx1, wy1)), w_out, -1),
            ):
                (p0x, p0y), (p1x, p1y) = side_pts
                zd0, zd1 = zf0 + 1.30, zf1 + 1.30
                zb0, zb1 = zd0 + 0.25, zd1 + 0.25
                # Inner visible face in 3 material bands (lower charcoal, red stripe, upper light grey)
                for za0, za1, zt0, zt1, mat in (
                    (zf0, zf1, zd0, zd1, cw),
                    (zd0, zd1, zb0, zb1, cb),
                    (zb0, zb1, zc0, zc1, uw),
                ):
                    if sign > 0:
                        mb.add_quad((p0x, p0y, za0), (p0x, p0y, zt0), (p1x, p1y, zt1), (p1x, p1y, za1), mat)
                    else:
                        mb.add_quad((p1x, p1y, za1), (p1x, p1y, zt1), (p0x, p0y, zt0), (p0x, p0y, za0), mat)
                # Outer wall face (so wall has solid thickness from cutaway views!)
                mb.add_quad(
                    (p0x + out_v.x, p0y + out_v.y, zf0 - 0.18),
                    (p1x + out_v.x, p1y + out_v.y, zf1 - 0.18),
                    (p1x + out_v.x, p1y + out_v.y, zc1 + 0.18),
                    (p0x + out_v.x, p0y + out_v.y, zc0 + 0.18),
                    sd,
                )

            # Stainless tubular handrail slightly inward from each wall
            e_in = -e_out.normalized() * 0.10
            w_in = -w_out.normalized() * 0.10
            mb.add_cylinder((ex0 + e_in.x, ey0 + e_in.y, zf0 + 0.92), (ex1 + e_in.x, ey1 + e_in.y, zf1 + 0.92), 0.032, 6, bs)
            mb.add_cylinder((wx0 + w_in.x, wy0 + w_in.y, zf0 + 0.92), (wx1 + w_in.x, wy1 + w_in.y, zf1 + 0.92), 0.032, 6, bs)

    mb.build(col_south)


def build_corridor_and_rooms(col_south, mats):
    """
    Constructs:
    - `South_Players_Corridor`: Enclosed spine X[-65.00, -2.60], Y[-57.80, -54.20], Z[-1.50, +1.80]
      with OPEN framed doorways along North wall Y[-54.20, -54.00] into:
        * Away Dressing Room: X[-63.20, -60.80] (2.4m wide x 2.5m tall)
        * SW Tunnel Ramp Shaft: X[-59.25, -55.65] (3.6m wide, open full ceiling height!)
        * Home Dressing Room: X[-46.30, -43.70] (2.6m wide x 2.5m tall)
        * Mixed Zone (West Door): X[-33.20, -30.80] (2.4m wide x 2.5m tall)
        * Mixed Zone (East Door): X[-25.20, -22.80] (2.4m wide x 2.5m tall)
        * Press Conference Room: X[-11.80, -9.40] (2.4m wide x 2.5m tall)
    - `South_Rooms_BackOfHouse`: Real walled enclosures (Z=-1.50..+1.80) for all 4 connected rooms.
    """
    rf = mats["rubber_floor"]
    cw = mats["charcoal_wall"]
    uw = mats["upper_wall"]
    cb = mats["crimson_band"]
    ct = mats["ceiling_tile"]
    lw = mats["led_warm"]
    lwh = mats["led_white"]
    lr = mats["led_red"]
    df = mats["door_frame"]
    ca = mats["crimson_accent"]
    bs = mats["brushed_steel"]
    od = mats["oak_desk"]
    sd = mats["dark_steel"]

    zf = -1.50
    zc = 1.80
    zd = 1.00  # Doorways 2.50m tall (-1.50 -> +1.00)

    # --- 1. South_Players_Corridor ---
    mc = FastMeshBuilder("South_Players_Corridor")
    # Continuous walkable corridor floor & ceiling
    mc.add_box(-65.00, -2.60, -57.80, -54.20, zf - 0.16, zf, rf)
    add_ceiling_with_led(mc, -65.00, -2.60, -57.80, -54.20, zc, ct, lw, strip_ys=[-56.00], strip_len_dir="X")

    # South corridor wall (Y=-58.02..-57.80), West end wall (X=-65.22..-65.00), East end wall (X=-2.60..-2.38)
    add_wall_with_openings(mc, -58.02, -57.80, -65.00, -2.60, zf, zc, [], cw, uw, cb, df)
    add_solid_wall_x_const(mc, -65.22, -65.00, -58.02, -54.20, zf, zc, cw, uw, cb)
    add_solid_wall_x_const(mc, -2.60, -2.38, -58.02, -54.20, zf, zc, cw, uw, cb)

    # North shared wall separating Corridor (Y=-54.20) from all 4 Rooms (Y=-54.00) + open SW Tunnel Ramp mouth!
    # Pass all 6 openings along Y=-54.20..-54.00 cleanly!
    north_openings = [
        (-63.20, -60.80, zd),   # Away Dressing Room doorway
        (-59.20, -55.65, zc),   # SW Tunnel Ramp arrival (full ceiling height opening!)
        (-46.30, -43.70, zd),   # Home Dressing Room wide double-doorway (2.6m)
        (-33.20, -30.80, zd),   # Mixed Zone West doorway
        (-25.20, -22.80, zd),   # Mixed Zone East doorway
        (-11.80, -9.40, zd),    # Press Conference Room doorway
    ]
    add_wall_with_openings(mc, -54.20, -54.00, -65.00, -2.60, zf, zc, north_openings, cw, uw, cb, df)

    # Structural pilasters along South corridor wall every 6m for visual rhythm & depth in Shots #1 & #2
    for px in (-62.0, -55.5, -49.5, -43.0, -36.5, -29.5, -21.5, -15.5, -7.5):
        mc.add_box(px - 0.14, px + 0.14, -57.80, -57.62, zf, zc, cw)
        mc.add_box(px - 0.16, px + 0.16, -57.62, -57.58, zf + 1.45, zf + 1.73, ca)

    # Illuminated transom header sign boxes above key room doorways on corridor side (generic architectural stripes/LED, Rule 4 safe)
    for sx0, sx1 in ((-45.9, -44.1), (-62.8, -61.2), (-32.8, -31.2), (-11.4, -9.8)):
        mc.add_box(sx0, sx1, -54.24, -54.20, zd + 0.18, zd + 0.48, lr)

    mc.build(col_south)

    # --- 2. South_Rooms_BackOfHouse (4 connected walled rooms) ---
    mr = FastMeshBuilder("South_Rooms_BackOfHouse")

    rooms_spec = [
        # (name, x0, x1, y0, y1, led_xs) — Away East outer wall (-59.58..-59.38) leaves 0.18m gap to Ramp W (-59.20)
        ("Away_Dressing", -73.50, -59.58, -54.00, -43.20, [-70.0, -66.5, -62.5]),
        ("Home_Dressing", -53.20, -37.00, -54.00, -43.20, [-49.5, -45.0, -40.5]),
        ("Mixed_Zone", -36.20, -20.00, -54.00, -43.20, [-32.5, -28.0, -23.5]),
        ("Press_Room", -18.60, -2.60, -54.00, -43.20, [-14.2, -10.6, -7.0]),
    ]

    for rname, rx0, rx1, ry0, ry1, lxs in rooms_spec:
        # Room floor slab + ceiling slab with crisp overhead linear LED troffers
        mr.add_box(rx0, rx1, ry0, ry1, zf - 0.16, zf, rf)
        add_ceiling_with_led(mr, rx0, rx1, ry0, ry1, zc, ct, lwh, strip_xs=lxs, strip_len_dir="Y")
        # North exterior-facing sub-stand wall (along Y=ry1..ry1+0.20, tucked cleanly under terrace step 4 soffit!)
        add_wall_with_openings(mr, ry1, ry1 + 0.20, rx0, rx1, zf, zc, [], cw, uw, cb, df)
        # West & East partition walls (plus return wall to Y=-54.20 corridor wall so zero corner gaps!)
        add_solid_wall_x_const(mr, rx0 - 0.20, rx0, ry0 - 0.20, ry1 + 0.20, zf, zc, cw, uw, cb)
        add_solid_wall_x_const(mr, rx1, rx1 + 0.20, ry0 - 0.20, ry1 + 0.20, zf, zc, cw, uw, cb)

    # Extra South wall wing closing Away Dressing West of corridor end (X in [-73.50, -65.00], Y in [-54.20, -54.00])
    add_wall_with_openings(mr, -54.20, -54.00, -73.50, -65.00, zf, zc, [], cw, uw, cb, df)

    # Interior Mixed Zone architectural buildout (media lane barrier + 3 broadcast interview booths + stepped backdrop)
    # Backdrop wall near North wall (generic crimson + dark geometric bays, zero crests/trademarks!)
    mr.add_box(-34.80, -21.40, -44.20, -43.90, zf, 1.35, sd)
    for bx in (-33.0, -29.0, -25.0):
        mr.add_box(bx - 1.40, bx + 1.40, -44.24, -44.20, zf + 0.45, 1.15, ca)
        mr.add_box(bx - 1.40, bx + 1.40, -44.26, -44.22, 1.18, 1.24, lwh)
        # Broadcast booth table
        mr.add_box(bx - 1.10, bx + 1.10, -46.10, -45.35, zf, zf + 0.85, cw)
        mr.add_box(bx - 1.15, bx + 1.15, -46.18, -45.30, zf + 0.85, zf + 0.93, od)
    # Brushed steel player walkthrough rail separating South corridor entry lane from media booths
    for rx_a, rx_b in ((-35.20, -33.40), (-30.60, -25.40), (-22.60, -20.80)):
        mr.add_cylinder((rx_a, -49.20, zf + 0.95), (rx_b, -49.20, zf + 0.95), 0.032, 6, bs)
        for px in (rx_a, 0.5 * (rx_a + rx_b), rx_b):
            mr.add_cylinder((px, -49.20, zf), (px, -49.20, zf + 0.95), 0.032, 6, bs)

    mr.build(col_south)


def _find_islands(bm, mw):
    vis = set()
    islands = []
    for f in bm.faces:
        if f.index in vis:
            continue
        st = [f]
        isl = []
        while st:
            x = st.pop()
            if x.index in vis:
                continue
            vis.add(x.index)
            isl.append(x)
            for e in x.edges:
                for lf in e.link_faces:
                    if lf.index not in vis:
                        st.append(lf)
        pts = [mw @ v.co for fc in isl for v in fc.verts]
        xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
        islands.append({
            "faces": isl,
            "verts": list({v for fc in isl for v in fc.verts}),
            "min": Vector((min(xs), min(ys), min(zs))),
            "max": Vector((max(xs), max(ys), max(zs))),
        })
    return islands


def clone_v1_prop_object(src_name, dst_name, col_south, transform_fn=None):
    src = bpy.data.objects.get(src_name)
    assert src is not None, f"Missing source v1 prop object {src_name}"
    mesh_copy = src.data.copy()
    mesh_copy.name = dst_name
    obj = bpy.data.objects.new(dst_name, mesh_copy)
    col_south.objects.link(obj)
    # Bake src.matrix_world into vertices so transform_fn works strictly in World coordinates
    mw = src.matrix_world.copy()
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    for v in bm.verts:
        v.co = mw @ v.co
    if transform_fn is not None:
        transform_fn(bm)
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    obj.location = (0.0, 0.0, 0.0)
    obj.rotation_euler = (0.0, 0.0, 0.0)
    obj.scale = (1.0, 1.0, 1.0)
    return obj


def dock_v1_furnishings(col_south):
    """
    Duplicates detailed v1 props into `03_South_Stand` with surgical adjustments so:
    - Home Dressing Room South Bay 3 & Bay 4 (`X in [-46.45, -43.55], Y < -53.0`) are removed -> 100% clear doorway!
    - Home Dressing Room North locker row (`Y_min > -43.0`) nudged dY = -1.10m to sit flush inside North wall `Y=-43.20`.
    - Home Dressing Room TV gantry top frame clamped to `Z <= +1.76m` under ceiling `Z = +1.80m`.
    - Away Dressing Room NE medical exam bed clamped clear of East wall `X = -59.45` (nudge -0.15m X if needed).
    - Mixed Zone gets `Players_Tunnel_Flash_Interview` rotated onto `Z = -1.50m` on its West side.
    - Press Room Props shifted dZ = -0.30m (floor `-1.20 -> -1.50`), center doorway aisle camera (`X[-11.2, -10.0], Y < -52.2`)
      shifted cleanly East by `+1.80m` so the `X[-11.8, -9.4]` doorway leads unobstructed to the center aisle!
    """
    prop_names = [
        "South_Props_Home_Lockers",
        "South_Props_Home_Island",
        "South_Props_Away_Dressing",
        "South_Props_Mixed_Zone_Flash",
        "South_Props_Press_Room",
    ]
    remove_objects(prop_names)

    # 1. Home Lockers: delete South Bays 3 & 4 in front of [-46.3, -43.7] doorway + nudge North row inside Y=-43.20
    def edit_home_lockers(bm):
        islands = _find_islands(bm, Matrix.Identity(4))
        del_faces = set()
        for isl in islands:
            mn, mx = isl["min"], isl["max"]
            cx = 0.5 * (mn.x + mx.x)
            if mx.y < -52.8 and -46.45 < cx < -43.55:
                for f in isl["faces"]:
                    del_faces.add(f)
            elif mn.y > -43.00:
                for v in isl["verts"]:
                    v.co.y -= 1.10
        if del_faces:
            bmesh.ops.delete(bm, geom=list(del_faces), context="FACES")

    clone_v1_prop_object("Dressing_Room_Lockers_24", "South_Props_Home_Lockers", col_south, edit_home_lockers)

    # 2. Home Island & East Screen: clamp top > +1.76 down to +1.76 so zero ceiling poke-through
    def edit_home_island(bm):
        for v in bm.verts:
            if v.co.z > 1.76:
                v.co.z = 1.76

    clone_v1_prop_object("Dressing_Room_Island_Screens", "South_Props_Home_Island", col_south, edit_home_island)

    # 3. Away Dressing Medical Props: ensure X <= -59.70 (0.12m clear of X=-59.58 wall)
    def edit_away_props(bm):
        for v in bm.verts:
            if v.co.x > -59.70:
                v.co.x = -59.70

    clone_v1_prop_object("Away_Dressing_Medical_Props", "South_Props_Away_Dressing", col_south, edit_away_props)

    # 4. Mixed Zone Flash Interview backdrop docked onto West/North side of Mixed Zone at Z=-1.50
    def edit_mixed_flash(bm):
        # Source bbox: X[-56.05,-53.18], Y[-42.35,-37.25], Z[-0.33, 2.52] (min Z=-0.33, ~2.85 tall)
        # Rotate +90 deg around Z so long axis aligns E-W along X[-35.0, -30.0], Y[-46.2, -43.6], Z floor = -1.50
        src_cx, src_cy, src_z0 = -54.60, -39.80, -0.33
        rot = Matrix.Rotation(math.radians(-90.0), 4, "Z")
        for v in bm.verts:
            p = Vector((v.co.x - src_cx, v.co.y - src_cy, v.co.z - src_z0))
            p = rot @ p
            v.co.x = p.x - 28.00
            v.co.y = p.y - 46.80
            v.co.z = max(-1.50, min(1.75, p.z - 1.50))

    clone_v1_prop_object("Players_Tunnel_Flash_Interview", "South_Props_Mixed_Zone_Flash", col_south, edit_mixed_flash)

    # 5. Press Conference Props: dZ = -0.30m + clear center aisle camera tripod at X[-11.2, -10.0], Y < -52.2
    def edit_press_props(bm):
        islands = _find_islands(bm, Matrix.Identity(4))
        for isl in islands:
            mn, mx = isl["min"], isl["max"]
            cx = 0.5 * (mn.x + mx.x)
            if mx.y < -52.0 and -11.4 < cx < -9.8:
                # Shift this single camera tripod East to X ~ -8.8 so the [-11.8,-9.4] doorway sightline is open
                for v in isl["verts"]:
                    v.co.x += 1.80
        for v in bm.verts:
            v.co.z -= 0.30

    clone_v1_prop_object("Press_Room_Seats_Podium_Cameras", "South_Props_Press_Room", col_south, edit_press_props)


def build_phaseA_colliders(col_south, mats):
    """
    Clean walkable Rapier mesh colliders for South Tier-1 seats + SW Ramp + Players' Corridor + 4 Room Floors/Walls.
    Leaves >= 2.4m gaps at ALL doorways and the SW Tunnel ramp entry!
    """
    col_names = [
        "COL_South_Tier1_Ramp",
        "COL_South_BOH_Floors",
        "COL_South_BOH_Walls",
    ]
    remove_objects(col_names)
    cg = mats["concrete_grey"]

    # 1. Updated Tier-1 Ramp Collider (trim above SW Tunnel hood too)
    cs = FastMeshBuilder("COL_South_Tier1_Ramp")
    cs.add_quad((-2.5, -40.0, 1.20), (-55.45, -40.0, 1.20), (-55.45, -57.6, 11.10), (-2.5, -57.6, 11.10), cg)
    cs.add_quad((-55.45, -44.0, 3.45), (-58.00, -44.0, 3.45), (-58.00, -57.6, 11.10), (-55.45, -57.6, 11.10), cg)
    cs.add_quad((58.0, -40.0, 1.20), (2.5, -40.0, 1.20), (2.5, -57.6, 11.10), (58.0, -57.6, 11.10), cg)
    o_cs = cs.build(col_south)
    o_cs.display_type = "WIRE"
    o_cs.hide_render = True

    # 2. Continuous Walkable Floors (SW Ramp -> Players' Corridor -> All 4 Rooms)
    cf = FastMeshBuilder("COL_South_BOH_Floors")
    # Match exact SW Tunnel Ramp smoothed Hermite curve stations!
    p_m_e = diag_to_world(70.18, 11.22, 0.0)
    p_m_w = diag_to_world(70.18, 14.94, 0.0)
    def _hp(p0, t0, p1, t1, u):
        h00, h10, h01, h11 = 2*u**3 - 3*u**2 + 1, u**3 - 2*u**2 + u, -2*u**3 + 3*u**2, u**3 - u**2
        return (h00*p0[0]+h10*t0[0]+h01*p1[0]+h11*t1[0], h00*p0[1]+h10*t0[1]+h01*p1[1]+h11*t1[1])
    ramp_sts = [(p_m_e[0], p_m_e[1], p_m_w[0], p_m_w[1], 0.0)]
    for k in range(1, 6):
        u = k / 5.0
        ex, ey = _hp((p_m_e[0], p_m_e[1]), (-1.2, -1.2), (-55.65, -45.60), (0.0, -3.5), u)
        wx, wy = _hp((p_m_w[0], p_m_w[1]), (-0.9, -2.0), (-59.20, -45.60), (0.0, -4.5), u)
        if wy < -42.50:
            wx = max(wx, -59.20)
        ramp_sts.append((ex, ey, wx, wy, -0.60 * u))
    ramp_sts.append((-55.65, -54.20, -59.20, -54.20, -1.50))
    for i in range(len(ramp_sts) - 1):
        ex0, ey0, wx0, wy0, z0 = ramp_sts[i]
        ex1, ey1, wx1, wy1, z1 = ramp_sts[i + 1]
        cf.add_quad((wx0, wy0, z0), (ex0, ey0, z0), (ex1, ey1, z1), (wx1, wy1, z1), cg)
    # Corridor + 4 Room Floors at Z=-1.50
    cf.add_box(-65.00, -2.60, -57.80, -54.00, -1.65, -1.50, cg)
    cf.add_box(-73.50, -59.58, -54.20, -43.20, -1.65, -1.50, cg)
    cf.add_box(-53.20, -37.00, -54.20, -43.20, -1.65, -1.50, cg)
    cf.add_box(-36.20, -20.00, -54.20, -43.20, -1.65, -1.50, cg)
    cf.add_box(-18.60, -2.60, -54.20, -43.20, -1.65, -1.50, cg)
    o_cf = cf.build(col_south)
    o_cf.display_type = "WIRE"
    o_cf.hide_render = True

    # 3. Walkable Wall Colliders (gaps left cleanly at all 6 openings on Y=-54.20..-54.00!)
    cw = FastMeshBuilder("COL_South_BOH_Walls")
    # Ramp East & West collider walls following smoothed curve
    for i in range(len(ramp_sts) - 1):
        ex0, ey0, wx0, wy0, z0 = ramp_sts[i]
        ex1, ey1, wx1, wy1, z1 = ramp_sts[i + 1]
        cw.add_quad((ex0, ey0, z0 - 0.3), (ex0, ey0, 2.8), (ex1, ey1, 2.8), (ex1, ey1, z1 - 0.3), cg)
        cw.add_quad((wx1, wy1, z1 - 0.3), (wx1, wy1, 2.8), (wx0, wy0, 2.8), (wx0, wy0, z0 - 0.3), cg)
    # Corridor South, West, East
    cw.add_box(-65.20, -2.40, -58.02, -57.80, -1.50, 1.80, cg)
    cw.add_box(-65.20, -65.00, -58.02, -54.00, -1.50, 1.80, cg)
    cw.add_box(-2.60, -2.40, -58.02, -54.00, -1.50, 1.80, cg)
    # Shared North wall segments leaving OPENings [-63.2,-60.8], [-59.20,-55.65], [-46.3,-43.7], [-33.2,-30.8], [-25.2,-22.8], [-11.8,-9.4]
    for sx0, sx1 in ((-73.50, -63.20), (-60.80, -59.20), (-55.65, -46.30), (-43.70, -33.20), (-30.80, -25.20), (-22.80, -11.80), (-9.40, -2.60)):
        cw.add_box(sx0, sx1, -54.20, -54.00, -1.50, 1.80, cg)
    # Room outer perimeter & partition walls
    for rx0, rx1 in ((-73.50, -59.58), (-53.20, -37.00), (-36.20, -20.00), (-18.60, -2.60)):
        cw.add_box(rx0, rx1, -43.20, -43.00, -1.50, 1.80, cg)
        cw.add_box(rx0 - 0.20, rx0, -54.20, -43.00, -1.50, 1.80, cg)
        cw.add_box(rx1, rx1 + 0.20, -54.20, -43.00, -1.50, 1.80, cg)
    o_cw = cw.build(col_south)
    o_cw.display_type = "WIRE"
    o_cw.hide_render = True


def export_collection_glb(col_name, out_path):
    col = bpy.data.collections.get(col_name)
    assert col is not None, f"Missing {col_name}"
    tris = 0
    objs = [o for o in col.all_objects if o.type == "MESH"]
    assert objs, f"No mesh objects in {col_name}"
    for o in objs:
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format="GLB",
        collection=col_name,
        export_yup=True,
        export_apply=True,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
    )
    kb = os.path.getsize(out_path) / 1024.0
    print(f"EXPORTED {out_path} -> {kb:.1f} KB, tris={tris} (budget <= 150,000)")
    assert tris <= 150000, f"Triangle budget exceeded in {col_name}: {tris}"
    return tris, kb


def main():
    base_mats = ensure_step3_materials()
    mats = ensure_phaseA_materials(base_mats)
    col_south = bpy.data.collections.get("03_South_Stand")
    assert col_south is not None, "Missing 03_South_Stand"

    # Remove previous Phase A objects cleanly for idempotency
    remove_objects([
        "South_SW_Tunnel_Ramp",
        "South_Players_Corridor",
        "South_Rooms_BackOfHouse",
    ])

    rebuild_south_terracing_and_seats_hollow(col_south, mats)
    rebuild_corner_sw_hollow_throat(mats)
    build_sw_tunnel_ramp(col_south, mats)
    build_corridor_and_rooms(col_south, mats)
    dock_v1_furnishings(col_south)
    build_phaseA_colliders(col_south, mats)
    normalize_collection(col_south)

    # Save working scene cleanly
    bpy.ops.wm.save_as_mainfile(filepath=UPGRADE_V2)

    export_collection_glb("03_South_Stand", EXPORT_SOUTH)
    export_collection_glb("04_West_East_Stands", EXPORT_WE)
    print("PHASE A BUILD COMPLETE!")


if __name__ == "__main__":
    main()
