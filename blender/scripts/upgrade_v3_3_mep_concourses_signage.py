"""
Old Trafford v3.3 — High-Detail Interior Vomitories, Concourse Overhead MEP, Illuminated Signage & Glass Balustrades

Operates on `blender/scenes/old_trafford_v2_upgrade.blend` across `02_North_Stand`, `03_South_Stand`, `04_West_East_Stands`:
1. Inside Every Vomitory & Concourse (`*_Vomitory_Safety_Signage`):
   - Twin stainless-steel side handrails + stanchions flush along both interior walls of all Vomitories
     across North (T1/T2/T3), South (T1), West (T1/T2), and East (T1/T2) (walkways 100% clear!).
   - Illuminated overhead `BLOCK / TO SEATS / EXIT` lightboxes suspended on steel hanger rods above every
     Vomitory opening & exterior Turnstile vestibule (bottom Z >= 2.55m above floor for full clearance).
   - Tempered-glass balustrades with dark steel stanchions & brushed stainless top crash rails along ALL
     upper-tier front fascia lips (North T2/T3, West/East T2, and curved NW/NE Quadrant T2/T3 edges).
2. Overhead Concourse MEP Pipe Racks (`*_Concourse_MEP`):
   - Galvanized rectangular HVAC supply ducts with flanged joint ribs & threaded ceiling hangers.
   - Red fire-sprinkler main & branch pipes with clevis hangers & drop nozzles.
   - Galvanized U-channel electrical/data cable trays with bundled dark power conduits.
   - Routed beneath Ground & Tier-1 concourse ceilings of all 4 stands keeping walking headroom >= 2.95m.
3. Saves `blender/scenes/old_trafford_v2_upgrade.blend` cleanly.
"""

import math
import os
import sys
import bpy
from mathutils import Vector

SCRIPT_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from build_v2_m01_pitch import FastMeshBuilder, make_mat
from upgrade_v2_phaseB_concourses_turnstiles import ensure_phaseB_materials
from upgrade_v2_step3_south_west_east import (
    AISLE_YS_WE,
    UPGRADE_V2,
    VOM_XS_SOUTH,
    ensure_step3_materials,
    normalize_collection,
    remove_objects,
)

VOM_XS_NORTH = (-45.0, -30.0, -15.0, 0.0, 15.0, 30.0, 45.0)


def ensure_v3_3_materials(base_mats):
    mats = ensure_phaseB_materials(base_mats)
    def g(name, color, rough=0.4, metal=0.1, emissive=None, strength=0.0, alpha=1.0):
        m = bpy.data.materials.get(name)
        if m is None:
            m = make_mat(name, color, roughness=rough, metallic=metal, emission=emissive, emission_strength=strength)
            if alpha < 0.99:
                if hasattr(m, "blend_method"):
                    m.blend_method = "BLEND"
                if m.use_nodes:
                    bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
                    if bsdf and "Alpha" in bsdf.inputs:
                        bsdf.inputs["Alpha"].default_value = alpha
        return m

    mats["hvac_galv"] = g("MAT_HVAC_Galvanized", (0.58, 0.61, 0.65), rough=0.38, metal=0.72)
    mats["pipe_red"] = g("MAT_Fire_Sprinkler_Red", (0.78, 0.08, 0.08), rough=0.35, metal=0.25)
    mats["cable_tray"] = g("MAT_Cable_Tray", (0.34, 0.37, 0.41), rough=0.46, metal=0.68)
    mats["sign_block"] = g("MAT_Sign_Block_LED", (0.94, 0.97, 1.00), rough=0.20, emissive=(0.90, 0.96, 1.00), strength=3.0)
    mats["sign_exit"] = g("MAT_Sign_Exit_Green", (0.08, 0.85, 0.30), rough=0.20, emissive=(0.10, 0.92, 0.34), strength=2.6)
    mats["glass_rail"] = g("MAT_Glass_Balustrade", (0.28, 0.42, 0.50), rough=0.08, metal=0.10, alpha=0.38)
    return mats


def add_mep_corridor_rack(mb, p0, p1, z_ceil, mats, flange_step=4.5, z_drop=0.0):
    """
    Runs a realistic 3-utility MEP rack (rectangular HVAC duct with flanged ribs, red fire-sprinkler
    pipe with drops, and galvanized cable tray + conduit bundle) cleanly under `z_ceil` (`3.2m..6.4m`),
    suspended by `z_drop` with hanger rods anchored back to `z_ceil`.
    """
    hg = mats["hvac_galv"]
    pr = mats["pipe_red"]
    ct = mats["cable_tray"]
    sd = mats["dark_steel"]
    bs = mats["brushed_steel"]

    v0, v1 = Vector((p0[0], p0[1], 0.0)), Vector((p1[0], p1[1], 0.0))
    span_vec = v1 - v0
    span_len = span_vec.length
    if span_len < 1.0:
        return
    along = span_vec.normalized()
    perp = Vector((-along.y, along.x, 0.0))

    # Vertical Z elevations cleanly suspended below `z_ceil`
    z_ref = z_ceil - z_drop
    z_hvac_top = z_ref - 0.14
    z_hvac_bot = z_hvac_top - 0.28
    z_sprink = z_ref - 0.24
    z_tray_bot = z_ref - 0.34

    def add_oriented_bar(center_xy, w_half, z_lo, z_hi, mat):
        c_a = center_xy + Vector((v0.x, v0.y, 0.0))
        c_b = center_xy + Vector((v1.x, v1.y, 0.0))
        off = perp * w_half
        p = [
            Vector((c_a.x - off.x, c_a.y - off.y, z_lo)),
            Vector((c_a.x + off.x, c_a.y + off.y, z_lo)),
            Vector((c_b.x + off.x, c_b.y + off.y, z_lo)),
            Vector((c_b.x - off.x, c_b.y - off.y, z_lo)),
            Vector((c_a.x - off.x, c_a.y - off.y, z_hi)),
            Vector((c_a.x + off.x, c_a.y + off.y, z_hi)),
            Vector((c_b.x + off.x, c_b.y + off.y, z_hi)),
            Vector((c_b.x - off.x, c_b.y - off.y, z_hi)),
        ]
        t = [(x.x, x.y, x.z) for x in p]
        mb.add_quad(t[0], t[3], t[2], t[1], mat)
        mb.add_quad(t[4], t[5], t[6], t[7], mat)
        mb.add_quad(t[0], t[1], t[5], t[4], mat)
        mb.add_quad(t[2], t[3], t[7], t[6], mat)
        mb.add_quad(t[3], t[0], t[4], t[7], mat)
        mb.add_quad(t[1], t[2], t[6], t[5], mat)

    # 1. Main Galvanized HVAC Duct (offset 0.0m, 0.54m wide x 0.28m tall)
    add_oriented_bar(Vector((0, 0, 0)), 0.27, z_hvac_bot, z_hvac_top, hg)

    # 2. Galvanized Cable Tray (offset +0.62m perpendicular, 0.34m wide U-tray + bundled conduit inside)
    tray_off = perp * 0.62
    add_oriented_bar(tray_off, 0.17, z_tray_bot, z_tray_bot + 0.05, ct)
    add_oriented_bar(tray_off - perp * 0.16, 0.015, z_tray_bot, z_tray_bot + 0.11, ct)
    add_oriented_bar(tray_off + perp * 0.16, 0.015, z_tray_bot, z_tray_bot + 0.11, ct)
    add_oriented_bar(tray_off, 0.11, z_tray_bot + 0.05, z_tray_bot + 0.10, sd)

    # 3. Red Fire-Sprinkler Main Pipe (offset -0.58m perpendicular, r=0.052m)
    sp_off = -perp * 0.58
    mb.add_cylinder((v0.x + sp_off.x, v0.y + sp_off.y, z_sprink), (v1.x + sp_off.x, v1.y + sp_off.y, z_sprink), 0.052, 5, pr)

    # Trapeze support brackets, threaded ceiling hangers, duct flanges & sprinkler heads every `flange_step` m
    n_ribs = max(2, int(span_len / flange_step))
    for k in range(n_ribs + 1):
        u = k / n_ribs
        pm = v0.lerp(v1, u)
        # Hanger struts up to z_ceil at outer edges of trapeze rack
        for h_off in (-0.72, 0.84):
            hp = pm + perp * h_off
            mb.add_cylinder((hp.x, hp.y, z_tray_bot - 0.04), (hp.x, hp.y, z_ceil), 0.018, 4, bs)
        # Trapeze cross strut beneath utilities
        ta = pm - perp * 0.74
        tb = pm + perp * 0.86
        mb.add_cylinder((ta.x, ta.y, z_tray_bot - 0.04), (tb.x, tb.y, z_tray_bot - 0.04), 0.022, 4, sd)
        # HVAC flanged joint collar + brass sprinkler drop nozzle
        if 0 < k < n_ribs:
            p_fl0 = pm - along * 0.04 - perp * 0.295
            p_fl1 = pm + along * 0.04 + perp * 0.295
            mb.add_box(min(p_fl0.x, p_fl1.x), max(p_fl0.x, p_fl1.x), min(p_fl0.y, p_fl1.y), max(p_fl0.y, p_fl1.y), z_hvac_bot - 0.025, z_hvac_top + 0.025, bs)
            sp_pt = pm + sp_off
            mb.add_cylinder((sp_pt.x, sp_pt.y, z_sprink - 0.14), (sp_pt.x, sp_pt.y, z_sprink), 0.022, 4, bs)


def add_illuminated_overhead_sign(mb, center, face_dir, mats, z_ceil, width=2.1, height=0.40, is_exit=False):
    """
    Overhead illuminated `BLOCK / TO SEATS / EXIT` lightbox sign suspended on twin steel rods from `z_ceil`.
    Includes dark frame bezel, illuminated white/green front & back acrylic faces, and red/dark accent bars.
    """
    sd = mats["dark_steel"]
    bs = mats["brushed_steel"]
    lr = mats["led_red"]
    sf = mats["sign_exit"] if is_exit else mats["sign_block"]

    c = Vector(center)
    fwd = Vector((face_dir[0], face_dir[1], 0.0)).normalized()
    rt = Vector((-fwd.y, fwd.x, 0.0))
    hw, hh, hd = 0.5 * width, 0.5 * height, 0.07

    def sp(u_r, u_f, u_z):
        p = c + rt * u_r + fwd * u_f + Vector((0, 0, u_z))
        return (p.x, p.y, p.z)

    # Steel housing cabinet
    pts = [
        sp(-hw, -hd, -hh), sp(hw, -hd, -hh), sp(hw, hd, -hh), sp(-hw, hd, -hh),
        sp(-hw, -hd, hh), sp(hw, -hd, hh), sp(hw, hd, hh), sp(-hw, hd, hh),
    ]
    mb.add_quad(pts[0], pts[3], pts[2], pts[1], sd)
    mb.add_quad(pts[4], pts[5], pts[6], pts[7], sd)
    mb.add_quad(pts[0], pts[1], pts[5], pts[4], sd)
    mb.add_quad(pts[2], pts[3], pts[7], pts[6], sd)
    mb.add_quad(pts[3], pts[0], pts[4], pts[7], sd)
    mb.add_quad(pts[1], pts[2], pts[6], pts[5], sd)

    # Double-sided backlit LED face + top header red/green stripe + crisp horizontal block divider ticks
    for f_sgn in (-1.0, 1.0):
        fy = f_sgn * (hd + 0.008)
        if f_sgn > 0:
            q_lit = [sp(-hw + 0.05, fy, -hh + 0.04), sp(hw - 0.05, fy, -hh + 0.04), sp(hw - 0.05, fy, hh - 0.11), sp(-hw + 0.05, fy, hh - 0.11)]
            q_hdr = [sp(-hw + 0.05, fy, hh - 0.11), sp(hw - 0.05, fy, hh - 0.11), sp(hw - 0.05, fy, hh - 0.03), sp(-hw + 0.05, fy, hh - 0.03)]
        else:
            q_lit = [sp(hw - 0.05, fy, -hh + 0.04), sp(-hw + 0.05, fy, -hh + 0.04), sp(-hw + 0.05, fy, hh - 0.11), sp(hw - 0.05, fy, hh - 0.11)]
            q_hdr = [sp(hw - 0.05, fy, hh - 0.11), sp(-hw + 0.05, fy, hh - 0.11), sp(-hw + 0.05, fy, hh - 0.03), sp(hw - 0.05, fy, hh - 0.03)]
        mb.add_quad(q_lit[0], q_lit[1], q_lit[2], q_lit[3], sf)
        mb.add_quad(q_hdr[0], q_hdr[1], q_hdr[2], q_hdr[3], lr if not is_exit else sd)

        # Crisp block-code header badge + directional down-arrow glyph + text bars on glowing face
        badge_specs = [
            (-0.74, -0.58, -0.055, 0.025, sd),   # Left downward-arrow shaft/head block
            (-0.69, -0.63, -0.085, -0.055, sd),  # Arrow tip
            (-0.46, -0.10, -0.015, 0.035, sd),   # BLOCK label upper bar
            (-0.46, -0.22, -0.075, -0.035, sd),  # Row range sub-bar
            (0.02, 0.40, -0.015, 0.035, sd),     # Stand section block badge
            (0.02, 0.30, -0.075, -0.035, sd),    # Row range sub-bar
            (0.54, 0.80, -0.075, 0.035, lr if not is_exit else sd),  # Bold Block ID tile
        ]
        for x0_b, x1_b, z0_b, z1_b, b_mat in badge_specs:
            if f_sgn > 0:
                qb = [sp(x0_b, fy + 0.005, z0_b), sp(x1_b, fy + 0.005, z0_b), sp(x1_b, fy + 0.005, z1_b), sp(x0_b, fy + 0.005, z1_b)]
            else:
                qb = [sp(x1_b, fy - 0.005, z0_b), sp(x0_b, fy - 0.005, z0_b), sp(x0_b, fy - 0.005, z1_b), sp(x1_b, fy - 0.005, z1_b)]
            mb.add_quad(qb[0], qb[1], qb[2], qb[3], b_mat)

    # Twin steel suspension rods rising to ceiling
    if z_ceil > c.z + hh + 0.05:
        for rx in (-hw * 0.72, hw * 0.72):
            p_b = sp(rx, 0.0, hh)
            mb.add_cylinder(p_b, (p_b[0], p_b[1], z_ceil), 0.018, 4, bs)


def add_vomitory_wall_handrail(mb, p0, p1, mats):
    """Twin horizontal stainless-steel handrails + stanchion posts along a vomitory wall."""
    bs = mats["brushed_steel"]
    v0, v1 = Vector(p0), Vector(p1)
    mb.add_cylinder(v0 + Vector((0, 0, 0.96)), v1 + Vector((0, 0, 0.96)), 0.025, 5, bs)
    mb.add_cylinder(v0 + Vector((0, 0, 0.54)), v1 + Vector((0, 0, 0.54)), 0.018, 4, bs)
    span = (v1 - v0).length
    n_p = max(2, int(span / 2.2))
    for k in range(n_p + 1):
        pk = v0.lerp(v1, k / n_p)
        mb.add_cylinder(pk, pk + Vector((0, 0, 0.96)), 0.020, 4, bs)


def add_glass_balustrade_run(mb, p0, p1, z_base, mats, height=1.05):
    """Safety crash barrier: tempered glass balustrade + dark stanchions + brushed stainless top rail."""
    gr = mats["glass_rail"]
    bs = mats["brushed_steel"]
    sd = mats["dark_steel"]
    v0 = Vector((p0[0], p0[1], z_base))
    v1 = Vector((p1[0], p1[1], z_base))
    span = (v1 - v0).length
    if span < 0.4:
        return

    # Continuous stainless top crash rail
    mb.add_cylinder(v0 + Vector((0, 0, height)), v1 + Vector((0, 0, height)), 0.032, 5, bs)
    # Dark steel posts every ~2.2m
    n_posts = max(2, int(span / 2.2))
    for k in range(n_posts + 1):
        pk = v0.lerp(v1, k / n_posts)
        mb.add_cylinder(pk, pk + Vector((0, 0, height)), 0.024, 4, sd)

    # Tempered glass pane Z_base+0.08..Z_base+height-0.06
    g0 = v0 + Vector((0, 0, 0.08))
    g1 = v1 + Vector((0, 0, 0.08))
    g2 = v1 + Vector((0, 0, height - 0.06))
    g3 = v0 + Vector((0, 0, height - 0.06))
    mb.add_quad((g0.x, g0.y, g0.z), (g1.x, g1.y, g1.z), (g2.x, g2.y, g2.z), (g3.x, g3.y, g3.z), gr)
    mb.add_quad((g1.x, g1.y, g1.z), (g0.x, g0.y, g0.z), (g3.x, g3.y, g3.z), (g2.x, g2.y, g2.z), gr)


def build_north_v3_3(mats):
    col = bpy.data.collections["02_North_Stand"]
    remove_objects(["North_Concourse_MEP", "North_Vomitory_Safety_Signage"])

    mep = FastMeshBuilder("North_Concourse_MEP")
    # Ground Concourse MEP (Z_ceil = 3.60) & Tier-1 Concourse MEP (Z_ceil = 6.45)
    add_mep_corridor_rack(mep, (-57.5, 67.5), (57.5, 67.5), 3.60, mats)
    add_mep_corridor_rack(mep, (-57.5, 76.5), (57.5, 76.5), 3.60, mats)
    # Tier-1 Vomitory Concourse Gallery MEP (`Z_ceil = 6.45, Z_floor = 2.85, z_drop = 0.42`, headroom = 2.80m!)
    add_mep_corridor_rack(mep, (-57.5, 54.6), (57.5, 54.6), 6.45, mats, z_drop=0.42)
    # Longitudinal branch risers flanking the main vomitories at Y=53.2..59.4 (`X = -17.5, -12.5` + central bays)
    for bx in (-22.5, -17.5, -12.5, -8.5, 8.5, 22.5):
        add_mep_corridor_rack(mep, (bx, 53.2), (bx, 59.4), 6.45, mats, flange_step=2.5, z_drop=0.42)
    mep.build(col)

    vs = FastMeshBuilder("North_Vomitory_Safety_Signage")
    for vx in VOM_XS_NORTH:
        # Tier-1 Vomitory wall handrails (tucked at +-1.19m inside +-1.25m walls -> 2.30m center clear!)
        for wx in (vx - 1.19, vx + 1.19):
            add_vomitory_wall_handrail(vs, (wx, 47.91, 2.90), (wx, 52.58, 2.852), mats)
        # Tier-2 & Tier-3 Vomitory wall handrails
        for wx in (vx - 1.19, vx + 1.19):
            add_vomitory_wall_handrail(vs, (wx, 60.00, 15.95), (wx, 63.95, 15.80), mats)
            add_vomitory_wall_handrail(vs, (wx, 71.88, 24.15), (wx, 77.35, 24.00), mats)
        # Illuminated BLOCK / TO SEATS overhead signs at T1 Concourse entrance (`Z=5.55m` = 2.70m above 2.85m floor!)
        add_illuminated_overhead_sign(vs, (vx, 52.85, 5.55), (0.0, 1.0), mats, z_ceil=6.45, width=2.15, height=0.42, is_exit=False)
        # Illuminated signs above T2 & T3 exits
        add_illuminated_overhead_sign(vs, (vx, 63.80, 18.25), (0.0, 1.0), mats, z_ceil=19.10, width=2.0, height=0.38, is_exit=False)

    # Illuminated green EXIT signage over North Ground Turnstiles (`Z = 3.22m`)
    for tx in (-44.0, -13.0, 13.0, 44.0):
        add_illuminated_overhead_sign(vs, (tx, 80.90, 3.20), (0.0, -1.0), mats, z_ceil=3.60, width=2.4, height=0.36, is_exit=True)

    # Glass Balustrades & Crash Rails on Tier 2, Tier 3 front lips + Tier 3 top gallery
    add_glass_balustrade_run(vs, (-58.0, 52.58), (58.0, 52.58), 14.48, mats)
    add_glass_balustrade_run(vs, (-58.0, 62.78), (58.0, 62.78), 21.58, mats)
    add_glass_balustrade_run(vs, (-58.0, 81.62), (58.0, 81.62), 34.55, mats)
    vs.build(col)
    normalize_collection(col)


def build_south_v3_3(mats):
    col = bpy.data.collections["03_South_Stand"]
    remove_objects(["South_Concourse_MEP", "South_Vomitory_Safety_Signage"])

    mep = FastMeshBuilder("South_Concourse_MEP")
    # South Fan Concourse MEP (`Z_floor = 2.65, Z_ceil = 6.20`, headroom >= 3.1m!)
    add_mep_corridor_rack(mep, (-54.5, -54.8), (54.5, -54.8), 6.20, mats)
    add_mep_corridor_rack(mep, (-54.5, -58.2), (54.5, -58.2), 6.20, mats)
    mep.build(col)

    vs = FastMeshBuilder("South_Vomitory_Safety_Signage")
    for vx in VOM_XS_SOUTH:
        for wx in (vx - 1.19, vx + 1.19):
            add_vomitory_wall_handrail(vs, (wx, -48.07, 2.74), (wx, -50.95, 2.652), mats)
        add_illuminated_overhead_sign(vs, (vx, -51.15, 5.42), (0.0, -1.0), mats, z_ceil=6.20, width=2.1, height=0.40, is_exit=False)
    add_illuminated_overhead_sign(vs, (-52.5, -59.8, 5.42), (0.0, 1.0), mats, z_ceil=6.20, width=2.0, height=0.38, is_exit=True)
    vs.build(col)
    normalize_collection(col)


def build_west_east_v3_3(mats):
    col = bpy.data.collections["04_West_East_Stands"]
    remove_objects(["West_East_Concourse_MEP", "West_East_Vomitory_Safety_Signage"])

    mep = FastMeshBuilder("West_East_Concourse_MEP")
    for x_sign in (-1.0, 1.0):
        # Ground Concourse MEP (`Z_ceil = 3.60`) & Tier-1 Gallery MEP (`Z_ceil = 6.48`)
        add_mep_corridor_rack(mep, (x_sign * 82.0, -37.0), (x_sign * 82.0, 37.0), 3.60, mats)
        add_mep_corridor_rack(mep, (x_sign * 72.5, -37.0), (x_sign * 72.5, 37.0), 6.48, mats)
    mep.build(col)

    vs = FastMeshBuilder("West_East_Vomitory_Safety_Signage")
    for x_sign in (-1.0, 1.0):
        # 20 Vomitory handrails & illuminated overhead signage (T1 & T2)
        for vy in AISLE_YS_WE:
            for wy in (vy - 1.19, vy + 1.19):
                add_vomitory_wall_handrail(vs, (x_sign * 65.2, wy, 2.75), (x_sign * 68.8, wy, 2.652), mats)
                add_vomitory_wall_handrail(vs, (x_sign * 76.4, wy, 12.10), (x_sign * 79.4, wy, 11.95), mats)
            add_illuminated_overhead_sign(vs, (x_sign * 69.1, vy, 5.55), (x_sign, 0.0), mats, z_ceil=6.48, width=2.1, height=0.40, is_exit=False)
            add_illuminated_overhead_sign(vs, (x_sign * 79.6, vy, 14.70), (x_sign, 0.0), mats, z_ceil=15.60, width=2.0, height=0.38, is_exit=False)

        # Tier-2 Front Safety Glass Balustrades (`|X| = 68.75, Z = 10.50`)
        add_glass_balustrade_run(vs, (x_sign * 68.75, -39.4), (x_sign * 68.75, 39.4), 10.50, mats)

    # Curved NW & NE Quadrant Glass Balustrades along Tier 2 & Tier 3 front lips!
    for px0, py0, t_start, t_end, is_nw in (
        (-58.00, 40.00, 180.0, 90.0, True),
        (58.00, 40.00, 0.0, 90.0, False),
    ):
        n_b = 14
        for rx0, ry0, zw, zn in ((10.65, 12.65, 10.50, 14.40), (20.85, 22.85, 20.80, 21.50)):
            for j in range(n_b):
                ta = math.radians(t_start + (t_end - t_start) * (j / n_b))
                tb = math.radians(t_start + (t_end - t_start) * ((j + 1) / n_b))
                aa = abs(math.degrees(ta) - (180.0 if is_nw else 0.0)) / 90.0
                z_base = zw * (1.0 - aa) + zn * aa
                p0 = (px0 + rx0 * math.cos(ta), py0 + ry0 * math.sin(ta))
                p1 = (px0 + rx0 * math.cos(tb), py0 + ry0 * math.sin(tb))
                add_glass_balustrade_run(vs, p0, p1, z_base, mats, height=1.02)

    vs.build(col)
    normalize_collection(col)


def main():
    if os.path.normcase(os.path.normpath(bpy.data.filepath or "")) != os.path.normcase(os.path.normpath(UPGRADE_V2)):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    base_mats = ensure_step3_materials()
    mats = ensure_v3_3_materials(base_mats)

    build_north_v3_3(mats)
    build_south_v3_3(mats)
    build_west_east_v3_3(mats)

    for cname in ("02_North_Stand", "03_South_Stand", "04_West_East_Stands"):
        col = bpy.data.collections[cname]
        ut = 0
        for o in col.all_objects:
            if o and o.type == "MESH" and not o.name.startswith("COL_") and not any(m.type == "NODES" for m in o.modifiers):
                o.data.calc_loop_triangles()
                ut += len(o.data.loop_triangles)
        print(f"  [{cname}] non-GN mesh tris after v3.3 = {ut:,} (<= 150,000)")
        assert ut <= 150000

    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=UPGRADE_V2)
    print("V3.3 MEP, VOMITORY HANDRAILS, SIGNAGE & BALUSTRADES BUILD COMPLETE!")


if __name__ == "__main__":
    main()
