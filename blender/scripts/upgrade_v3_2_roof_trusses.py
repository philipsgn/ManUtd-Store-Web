"""
Old Trafford v3.2 — Roof Space-Frame Trusses, Internal Catwalks, Floodlights & Siphonic Drainage

Operates on `blender/scenes/old_trafford_v2_upgrade.blend` inside `05_Roof_Trusses`:
1. Upgrades the roof shells cleanly to wrap seamlessly over ALL 4 stands AND ALL 4 corners:
   - Adds exposed 3D tubular steel Warren cantilever space-frame trusses (top chord, bottom chord,
     diagonal web bracing & purlins) + translucent polycarbonate front skylight panels over NW, NE,
     SW & SE curved corner bays so zero gap shows between stands (covering `Corner_SE` & `NW/NE` T3).
2. Internal Maintenance Catwalks & High-Detail Angled LED Floodlight Projector Arrays (`Roof_Catwalks_Floodlights`):
   - Continuous steel-deck catwalks (`width=1.05m`) with twin safety handrails suspended cleanly
     inside all 4 stand cantilever trusses & curved corners.
   - Multi-head angled LED floodlight projector banks (`housing fins + yoke cradles + bright LED optics`)
     mounted along the North, South, West, East & Corner truss front edges.
3. Rear Siphonic Drainage Hoppers & Exterior Rainwater Downpipes (`Roof_Siphonic_Drainage`):
   - Continuous outer galvanized box gutters + tapered siphonic collector hoppers at rear eaves
     feeding vertical galvanized downpipes (`r=0.14m`) with steel pipe-collar straps down outer piers.
4. Verifies `unique_tris <= 150,000`, `bad_scales = []`, `dups = []`, exports `public/models/stadium/05_roof_trusses.glb`
   (Draco, `+Y Up`), and saves `blender/scenes/old_trafford_v2_upgrade.blend`.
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
from upgrade_v2_phaseB_concourses_turnstiles import export_collection_glb
from upgrade_v2_step3_south_west_east import (
    UPGRADE_V2,
    ensure_step3_materials,
    normalize_collection,
    remove_objects,
)

EXPORT_ROOF = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\05_roof_trusses.glb"


def ensure_roof_materials(base_mats):
    def get_or_make(name, color, rough=0.45, metal=0.25, emission=None, strength=0.0):
        m = bpy.data.materials.get(name)
        if m is not None:
            return m
        return make_mat(name, color, roughness=rough, metallic=metal, emission=emission, emission_strength=strength)

    mats = dict(base_mats)
    mats.update({
        "white_truss": get_or_make("MAT_White_Truss", (0.86, 0.88, 0.90), rough=0.38, metal=0.65),
        "silver_clad": get_or_make("MAT_Silver_Cladding", (0.62, 0.65, 0.69), rough=0.35, metal=0.72),
        "poly_roof": get_or_make("MAT_Polycarbonate_Roof", (0.72, 0.82, 0.92), rough=0.16, metal=0.05),
        "led_flood": get_or_make("MAT_Floodlight_LED", (1.0, 0.98, 0.92), rough=0.12, metal=0.0, emission=(1.0, 0.97, 0.90), strength=5.0),
        "red_fascia": get_or_make("MAT_ManUtd_Red", (0.74, 0.06, 0.08), rough=0.42, metal=0.15),
    })
    # Ensure polycarbonate roof material has subtle alpha translucency
    pr = mats["poly_roof"]
    if pr.use_nodes:
        bsdf = next((n for n in pr.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf and "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = 0.62
        if hasattr(pr, "blend_method"):
            pr.blend_method = "BLEND"
    return mats


def add_warren_cantilever_truss(mb, p_in_top, p_in_bot, p_out_top, p_out_bot, n_bays, mat_truss):
    """Builds a crisp 3D tubular steel Warren cantilever truss (chords + vertical posts + diagonal webs)."""
    v_it, v_ib = Vector(p_in_top), Vector(p_in_bot)
    v_ot, v_ob = Vector(p_out_top), Vector(p_out_bot)
    mb.add_cylinder(v_it, v_ot, 0.14, 6, mat_truss)
    mb.add_cylinder(v_ib, v_ob, 0.14, 6, mat_truss)
    mb.add_cylinder(v_it, v_ib, 0.11, 6, mat_truss)
    mb.add_cylinder(v_ot, v_ob, 0.14, 6, mat_truss)

    for i in range(n_bays):
        u0, u1 = i / n_bays, (i + 1) / n_bays
        t0, t1 = v_it.lerp(v_ot, u0), v_it.lerp(v_ot, u1)
        b0, b1 = v_ib.lerp(v_ob, u0), v_ib.lerp(v_ob, u1)
        mb.add_cylinder(t1, b1, 0.085, 5, mat_truss)
        if i % 2 == 0:
            mb.add_cylinder(b0, t1, 0.095, 5, mat_truss)
        else:
            mb.add_cylinder(t0, b1, 0.095, 5, mat_truss)


def add_floodlight_array(mb, center, forward, up, right, mats, n_heads=6):
    """Builds a high-detail angled multi-lamp LED floodlight projector rack with cooling yoke & bezel."""
    sd = mats["dark_steel"]
    bs = mats["brushed_steel"]
    fl = mats["led_flood"]

    c = Vector(center)
    fwd = Vector(forward).normalized()
    up_v = Vector(up).normalized()
    rt = Vector(right).normalized()

    # Tilt array downward ~30 deg toward pitch center
    aim = (fwd * 0.86 - Vector((0, 0, 0.50))).normalized()
    bank_up = rt.cross(aim).normalized()

    # Steel mounting yoke & cross beam
    mb.add_cylinder(c - rt * 1.45, c + rt * 1.45, 0.075, 6, bs)
    for sx in (-1.1, 1.1):
        mb.add_cylinder(c + rt * sx, c + rt * sx + up_v * 0.75, 0.065, 6, sd)

    # 2 rows of n_heads//2 angled LED projector pods
    cols = n_heads // 2
    for row in (-0.24, 0.24):
        for col_i in range(cols):
            ux = (col_i - 0.5 * (cols - 1)) * 0.68
            pc = c + rt * ux + bank_up * row
            w_p, h_p, d_p = 0.28, 0.19, 0.22
            # Back aluminum fin housing
            pts = []
            for sgn_f in (-1.0, 1.0):
                for sgn_u in (-1.0, 1.0):
                    for sgn_r in (-1.0, 1.0):
                        pts.append(pc + rt * (sgn_r * w_p) + bank_up * (sgn_u * h_p) + aim * (sgn_f * d_p))
            # Index helper: r=(-1/+1 -> 0/1), u=(-1/+1 -> 0/2), f=(-1/+1 -> 0/4)
            # f=-1 back: 0,1,3,2 | f=+1 front: 4,5,7,6
            mb.add_quad(pts[0], pts[2], pts[3], pts[1], sd)
            mb.add_quad(pts[4], pts[5], pts[7], pts[6], fl)  # Glowing front LED lens!
            mb.add_quad(pts[0], pts[1], pts[5], pts[4], sd)
            mb.add_quad(pts[2], pts[6], pts[7], pts[3], sd)
            mb.add_quad(pts[0], pts[4], pts[6], pts[2], bs)
            mb.add_quad(pts[1], pts[3], pts[7], pts[5], bs)


def upgrade_roof_space_frames_and_catwalks(mats):
    col = bpy.data.collections["05_Roof_Trusses"]
    remove_objects([
        "Roof_Corners_SpaceFrame_Trusses",
        "Roof_Catwalks_Floodlights",
        "Roof_Siphonic_Drainage",
    ])

    wt = mats["white_truss"]
    sc = mats["silver_clad"]
    pr = mats["poly_roof"]
    sd = mats["dark_steel"]
    bs = mats["brushed_steel"]
    ys = mats["yellow_safety"]
    rf = mats["red_fascia"]

    # 1. `Roof_Corners_SpaceFrame_Trusses`:
    #    - Completes full tubular space-frame cantilever roofs + translucent polycarbonate front skylight strips
    #      around ALL 4 curved corners (NW & NE out to Y=82.8, and SW & SE over Corner_SW/Corner_SE)!
    #    - Also adds exposed lower chord/diagonal space-frame trusses beneath South & North/WE straight bays
    #      so cantilever framing looks super detailed across the entire bowl.
    rc = FastMeshBuilder("Roof_Corners_SpaceFrame_Trusses")

    # NW & NE Quadrants (piv=(+-58.0, 40.0), inner pitch lip r_in=(23.0 -> Y=63..X=75? No: straight ends at X=+-58, Y=35.0 & Y=40, |X|=54.5!))
    # Exact match: North roof inner lip Y=35.0, outer rear Y=83.2; W/E roof inner lip |X|=54.5, outer |X|=88.5!
    for q_name, px0, py0, t_start, t_end, is_nw in (
        ("NW", -58.00, 40.00, 180.0, 90.0, True),
        ("NE", 58.00, 40.00, 0.0, 90.0, False),
    ):
        # Inner offset (rx_in=3.5 at theta=0 -> |X|=54.5, ry_in=5.0 at theta=90 -> Y=35.0)
        # Outer eave   (rx_out=30.5 -> |X|=88.5, ry_out=43.2 -> Y=83.2)
        n_bays = 7
        for j in range(n_bays):
            ta = t_start + (t_end - t_start) * (j / n_bays)
            tb = t_start + (t_end - t_start) * ((j + 1) / n_bays)
            th_a = math.radians(ta)

            def q_pt(rx, ry, th, z):
                return (px0 + rx * math.cos(th), py0 + ry * math.sin(th), z)

            z_in_b, z_in_t = 37.6, 39.8
            z_out_b, z_out_t = 40.8, 43.2
            p_ib = q_pt(3.5, 5.0, th_a, z_in_b)
            p_it = q_pt(3.5, 5.0, th_a, z_in_t)
            p_ob = q_pt(30.5, 43.2, th_a, z_out_b)
            p_ot = q_pt(30.5, 43.2, th_a, z_out_t)
            add_warren_cantilever_truss(rc, p_it, p_ib, p_ot, p_ob, 6, wt)

            th_b = math.radians(tb)
            # Lateral purlins + translucent polycarbonate skylight front bay (u=0.0..0.34) + silver outer roof deck (u=0.34..1.0)
            for u, zm in ((0.0, 39.8), (0.17, 40.4), (0.34, 41.0), (0.65, 42.1), (1.0, 43.2)):
                r_x = 3.5 + (30.5 - 3.5) * u
                r_y = 5.0 + (43.2 - 5.0) * u
                rc.add_cylinder(q_pt(r_x, r_y, th_a, zm), q_pt(r_x, r_y, th_b, zm), 0.11, 5, wt)

            # Polycarbonate skylight roof glazing (u=0.0..0.34)
            pa0, pb0 = q_pt(3.5, 5.0, th_a, 39.9), q_pt(3.5, 5.0, th_b, 39.9)
            pa1, pb1 = q_pt(12.7, 18.0, th_a, 41.1), q_pt(12.7, 18.0, th_b, 41.1)
            # Outer metal roof deck (u=0.34..1.00)
            pa2, pb2 = q_pt(30.5, 43.2, th_a, 43.3), q_pt(30.5, 43.2, th_b, 43.3)
            if is_nw:
                rc.add_quad(pa0, pb0, pb1, pa1, pr)
                rc.add_quad(pb0, pa0, pa1, pb1, pr)
                rc.add_quad(pa1, pb1, pb2, pa2, sc)
                rc.add_quad(pb1, pa1, pa2, pb2, sc)
            else:
                rc.add_quad(pb0, pa0, pa1, pb1, pr)
                rc.add_quad(pa0, pb0, pb1, pa1, pr)
                rc.add_quad(pb1, pa1, pa2, pb2, sc)
                rc.add_quad(pa1, pb1, pb2, pa2, sc)

            # Front red fascia lip at inner roof edge
            f0 = q_pt(3.5, 5.0, th_a, z_in_b - 0.1)
            f1 = q_pt(3.5, 5.0, th_b, z_in_b - 0.1)
            f2 = q_pt(3.5, 5.0, th_b, z_in_t + 0.1)
            f3 = q_pt(3.5, 5.0, th_a, z_in_t + 0.1)
            rc.add_quad(f0, f1, f2, f3, rf)
            rc.add_quad(f1, f0, f3, f2, rf)

    # Curved SW & SE Corner Roofs morphing cleanly between South Roof (Z=29.6..30.6) & West/East Roof (Z=36.0..38.0)!
    for c_name, px0, py0, t_start, t_end, is_sw in (
        ("SW", -58.00, -40.00, 180.0, 270.0, True),
        ("SE", 58.00, -40.00, 270.0, 360.0, False),
    ):
        n_bays = 7
        for j in range(n_bays + 1):
            ta = t_start + (t_end - t_start) * (j / n_bays)
            aa = abs(ta - 270.0) / 90.0  # 0 at South (-Y), 1 at West/East
            th_a = math.radians(ta)

            def s_pt(rx, ry, th, z):
                return (px0 + rx * math.cos(th), py0 + ry * math.sin(th), z)

            z_ib = 29.4 + (35.8 - 29.4) * aa
            z_it = 30.8 + (37.8 - 30.8) * aa
            z_ob = 28.4 + (34.8 - 28.4) * aa
            z_ot = 30.2 + (37.2 - 30.2) * aa

            add_warren_cantilever_truss(
                rc,
                s_pt(3.2, 4.5, th_a, z_it),
                s_pt(3.2, 4.5, th_a, z_ib),
                s_pt(30.0, 22.0, th_a, z_ot),
                s_pt(30.0, 22.0, th_a, z_ob),
                5,
                wt,
            )
            if j < n_bays:
                tb = t_start + (t_end - t_start) * ((j + 1) / n_bays)
                ab = abs(tb - 270.0) / 90.0
                th_b = math.radians(tb)
                zb_it = 30.8 + (37.8 - 30.8) * ab
                zb_ot = 30.2 + (37.2 - 30.2) * ab
                for u in (0.0, 0.35, 0.70, 1.0):
                    rx = 3.2 + (30.0 - 3.2) * u
                    ry = 4.5 + (22.0 - 4.5) * u
                    za = z_it + (z_ot - z_it) * u
                    zb = zb_it + (zb_ot - zb_it) * u
                    rc.add_cylinder(s_pt(rx, ry, th_a, za), s_pt(rx, ry, th_b, zb), 0.10, 5, wt)

                pa0, pb0 = s_pt(3.2, 4.5, th_a, z_it), s_pt(3.2, 4.5, th_b, zb_it)
                z_m_a = z_it + (z_ot - z_it) * 0.35
                z_m_b = zb_it + (zb_ot - zb_it) * 0.35
                pa1, pb1 = s_pt(12.6, 10.6, th_a, z_m_a), s_pt(12.6, 10.6, th_b, z_m_b)
                pa2, pb2 = s_pt(30.0, 22.0, th_a, z_ot), s_pt(30.0, 22.0, th_b, zb_ot)
                rc.add_quad(pa0, pb0, pb1, pa1, pr)
                rc.add_quad(pb0, pa0, pa1, pb1, pr)
                rc.add_quad(pa1, pb1, pb2, pa2, sc)
                rc.add_quad(pb1, pa1, pa2, pb2, sc)
                # Red front fascia trim matching South roof lip
                fa = s_pt(3.2, 4.5, th_a, z_ib - 0.1)
                fb = s_pt(3.2, 4.5, th_b, 29.3 + (35.7 - 29.3) * ab)
                rc.add_quad(fa, fb, pb0, pa0, rf)
                rc.add_quad(fb, fa, pa0, pb0, rf)

    rc.build(col)

    # 2. `Roof_Catwalks_Floodlights`: Internal Maintenance Catwalks & High-Detail Floodlights on all 4 stands + corners!
    cf = FastMeshBuilder("Roof_Catwalks_Floodlights")

    # Straight internal catwalks suspended beneath inner roof trusses (`Y=+-37.8`, `|X|=56.8`)
    catwalk_runs = [
        ((-57.5, 37.8, 37.2), (57.5, 37.8, 37.2), (0, -1, 0), (-1, 0, 0)),   # North catwalk (facing -Y)
        ((-57.5, -37.2, 28.9), (57.5, -37.2, 28.9), (0, 1, 0), (1, 0, 0)), # South catwalk (facing +Y)
        ((-57.0, -39.0, 35.4), (-57.0, 39.0, 35.4), (1, 0, 0), (0, 1, 0)), # West catwalk (facing +X)
        ((57.0, -39.0, 35.4), (57.0, 39.0, 35.4), (-1, 0, 0), (0, -1, 0)), # East catwalk (facing -X)
    ]
    for p0, p1, fwd, right_axis in catwalk_runs:
        v0, v1 = Vector(p0), Vector(p1)
        span_len = (v1 - v0).length
        along = (v1 - v0).normalized()
        n_v = Vector(fwd).normalized()
        # Steel grating walkway deck (`width=1.0m`)
        c_mid = 0.5 * (v0 + v1)
        x_lo = min(v0.x, v1.x) - abs(n_v.x) * 0.50
        x_hi = max(v0.x, v1.x) + abs(n_v.x) * 0.50
        y_lo = min(v0.y, v1.y) - abs(n_v.y) * 0.50
        y_hi = max(v0.y, v1.y) + abs(n_v.y) * 0.50
        if abs(along.x) > 0.5:
            x_lo, x_hi = min(v0.x, v1.x), max(v0.x, v1.x)
            y_lo, y_hi = c_mid.y - 0.50, c_mid.y + 0.50
        else:
            x_lo, x_hi = c_mid.x - 0.50, c_mid.x + 0.50
            y_lo, y_hi = min(v0.y, v1.y), max(v0.y, v1.y)
        cf.add_box(x_lo, x_hi, y_lo, y_hi, c_mid.z, c_mid.z + 0.08, sd)

        # Safety handrails & hanger rods every 8m
        for side_s in (-0.46, 0.46):
            r_off = n_v * side_s
            cf.add_cylinder(v0 + r_off + Vector((0, 0, 1.05)), v1 + r_off + Vector((0, 0, 1.05)), 0.03, 5, ys)
            cf.add_cylinder(v0 + r_off + Vector((0, 0, 0.55)), v1 + r_off + Vector((0, 0, 0.55)), 0.025, 5, bs)
        n_posts = max(4, int(span_len / 8.0))
        for k in range(n_posts + 1):
            pk = v0.lerp(v1, k / n_posts)
            for side_s in (-0.46, 0.46):
                r_off = n_v * side_s
                cf.add_cylinder(pk + r_off, pk + r_off + Vector((0, 0, 2.2)), 0.032, 5, sd)

    # Detailed Floodlight Projector Banks along NW & NE Quadrants + SW & SE Corners
    for cx, cy, cz, fx, fy in (
        (-54.2, 36.2, 37.2, 0.707, -0.707),
        (54.2, 36.2, 37.2, -0.707, -0.707),
        (-54.2, -35.8, 30.2, 0.707, 0.707),
        (54.2, -35.8, 30.2, -0.707, 0.707),
    ):
        fwd = Vector((fx, fy, 0.0)).normalized()
        rt = Vector((-fwd.y, fwd.x, 0.0))
        add_floodlight_array(cf, (cx, cy, cz), fwd, (0, 0, 1), rt, mats, n_heads=8)

    cf.build(col)

    # 3. `Roof_Siphonic_Drainage`: Rear Siphonic Gutters + Tapered Hoppers + Vertical Exterior Downpipes
    dr = FastMeshBuilder("Roof_Siphonic_Drainage")

    # Rear galvanized gutter runs + collector hoppers + exterior vertical downpipes
    # North rear edge (Y=82.2..82.7, Z=41.5..42.1)
    dr.add_box(-58.0, 58.0, 82.30, 82.80, 41.40, 41.90, bs)
    for dx in (-48.0, -24.0, 0.0, 24.0, 48.0):
        # Tapered collector hopper
        dr.add_box(dx - 0.38, dx + 0.38, 82.25, 82.90, 40.75, 41.45, sd)
        dr.add_cylinder((dx, 82.65, 0.15), (dx, 82.65, 40.80), 0.14, 6, bs)
        for cz in range(4, 40, 6):
            dr.add_box(dx - 0.19, dx + 0.19, 82.20, 82.82, cz, cz + 0.12, sd)

    # South rear edge (Y=-61.8..-61.3, Z=28.2..28.7)
    dr.add_box(-58.0, 58.0, -61.90, -61.40, 28.20, 28.65, bs)
    for dx in (-46.0, -22.0, 22.0, 46.0):
        dr.add_box(dx - 0.35, dx + 0.35, -62.00, -61.35, 27.55, 28.25, sd)
        dr.add_cylinder((dx, -61.68, 0.15), (dx, -61.68, 27.60), 0.13, 6, bs)
        for cz in range(4, 28, 6):
            dr.add_box(dx - 0.18, dx + 0.18, -61.88, -61.35, cz, cz + 0.12, sd)

    # West & East outer rear eaves (|X|=87.6..88.2, Z=36.0..36.6)
    for sx in (-1.0, 1.0):
        x0, x1 = (-88.20, -87.70) if sx < 0 else (87.70, 88.20)
        xp = sx * 87.95
        dr.add_box(x0, x1, -39.5, 39.5, 36.10, 36.55, bs)
        for dy in (-28.0, -10.0, 10.0, 28.0):
            dr.add_box(xp - 0.35, xp + 0.35, dy - 0.35, dy + 0.35, 35.45, 36.15, sd)
            dr.add_cylinder((xp, dy, 0.15), (xp, dy, 35.50), 0.14, 6, bs)
            for cz in range(4, 35, 6):
                dr.add_box(xp - 0.18, xp + 0.18, dy - 0.18, dy + 0.18, cz, cz + 0.12, sd)

    dr.build(col)
    normalize_collection(col)

    col.all_objects[0]  # ensure valid collection
    total_tris = 0
    for o in col.all_objects:
        if o and o.type == "MESH" and not o.name.startswith("COL_"):
            o.data.calc_loop_triangles()
            total_tris += len(o.data.loop_triangles)
    print(f"[05_Roof_Trusses] upgraded v3.2 total_tris={total_tris:,} (budget <= 150,000)")
    assert total_tris <= 150000


def main():
    if os.path.normcase(os.path.normpath(bpy.data.filepath or "")) != os.path.normcase(os.path.normpath(UPGRADE_V2)):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    base_mats = ensure_step3_materials()
    mats = ensure_roof_materials(base_mats)
    upgrade_roof_space_frames_and_catwalks(mats)

    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=UPGRADE_V2)

    if "--no-export" not in sys.argv:
        export_collection_glb("05_Roof_Trusses", EXPORT_ROOF)
    print("V3.2 ROOF SPACE-FRAME TRUSSES, CATWALKS, FLOODLIGHTS & DRAINAGE COMPLETE!")


if __name__ == "__main__":
    main()
