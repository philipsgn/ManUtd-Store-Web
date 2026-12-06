"""
Old Trafford v2 Phase B — Exterior Turnstiles, Walkable Fan Concourses & True Open Vomitories
Operates directly on `blender/scenes/old_trafford_v2_upgrade.blend` (preserving Phase A intact!):

1. `02_North_Stand` -> `public/models/stadium/02_north_stand.glb`:
   - Optimizes `North_Seats_Red` & `North_Seats_White` (`131k -> ~76k` tris) using crisp 14-tri L-chairs.
   - Rebuilds `North_Terracing` on exact v1 3-tier profile (T1/T2/T3) with ALL 21 Vomitories
     (`X = -45,-30,-15,0,+15,+30,+45`) physically punched OPEN (`0` fake dark steel backing walls),
     and omits any ground/mid slabs blocking the interior concourse volume.
   - Carves 4 real ground-floor openings (`Z = 0.00..3.60m`, `X[-50,-38],[-19,-7],[+7,+19],[+38,+50]`)
     through `North_Exterior_Facade` (preserving Sir Alex Ferguson statue bay & upper glazing/signage)
     and installs 4 detailed `North_Turnstile_Banks` (tripod gates + >=1.4m accessible lane + security lobby).
   - Builds `North_Concourse_Interior`: Ground Concourse (`Z=0.00m`), structural concrete columns,
     Concession Counter Alcoves, linear LED lighting, 4 Concrete Stairwells climbing `Z=0.00 -> +2.85m`
     into the continuous Tier-1 Vomitory Concourse Gallery (`Y=49.2..58.5, Z=+2.85m`) connecting straight
     through all 7 open Tier-1 Vomitories, plus Tier-2 (`+15.80m`) & Tier-3 (`+22.90m`) rear galleries & stairs.
   - Updates `COL_North_Exterior_Wall` to leave open entry portals at the 4 Turnstile Banks.

2. `04_West_East_Stands` & `06_Exterior_Plaza` & `00_Site_Context`:
   - Deletes ALL 20 dark steel vomitory bulkheads from `West_East_Terracing` (extending T1 outlets to
     `|X|=69.2` and T2 outlets to `|X|=82.0`) and deletes the 3 dark backing walls from `Corner_SE`
     (`theta=300..322.5`) SE Away portal.
   - Builds `West_East_Concourse_Interior`: continuous Ground (`Z=0.00m`), Tier-1 (`Z=+2.65m`), and Tier-2
     (`Z=+11.95m`) concourse galleries on BOTH West & East sides with columns, Concession Alcoves, and
     Concrete Stairwells (`Y=-22, 0, +22`), plus closed brick/glass West exterior perimeter walls & Turnstile
     Entry Banks (`Y[-18,-9]` & `[+15,+25]` on West; `[ -24,-14]` & `[+14,+24]` on East; `theta=300..322.5` on SE Away).
   - Punches open matching exterior lobby portals (`Y[-24,-14]` & `[+14,+24]`, `Z=0..3.6m`) through
     `East_Glass_Facade_Megastore` (`06_Exterior_Plaza`) and West turnstile bay `Y[-18,-9]` through
     `Site_West_Plaza_Murphy` (`00_Site_Context`) so fans walk unobstructed from exterior plazas right inside!

3. `03_South_Stand` -> `public/models/stadium/03_south_stand.glb`:
   - Removes all 6 dark steel vomitory bulkheads (`Y=-51.3..-50.9`) from `South_Terracing`.
   - Builds `South_Fan_Concourse` at `Z=+2.65m` (`X[-56,+56], Y[-60.6,-51.0]`, cleanly `0.71m` ABOVE
     Phase A back-of-house ceiling `Z=+1.94m` and below Tier-1 soffit `Z>=6.89m`!) with columns,
     3 Concession Counter Alcoves, LED strips, and East/West Concrete Stairwells down to `Z=0.00m`.

4. Saves `old_trafford_v2_upgrade.blend` and exports Draco `.glb` (`+Y Up`) verifying `< 150,000` tris/collection.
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
from upgrade_v2_phaseA_south_backofhouse import (
    ensure_phaseA_materials,
    export_collection_glb,
)

EXPORT_NORTH = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\02_north_stand.glb"
EXPORT_SOUTH = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\03_south_stand.glb"
EXPORT_WE = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\04_west_east_stands.glb"
EXPORT_PLAZA = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\06_exterior_plaza.glb"
EXPORT_SITE = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\00_site_context.glb"

VOM_XS_NORTH = (-45.0, -30.0, -15.0, 0.0, 15.0, 30.0, 45.0)


def ensure_phaseB_materials(base_mats):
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

    mats = ensure_phaseA_materials(base_mats)
    mats.update({
        "glass_dark": get_or_make("MAT_Glass_North_Dark", (0.10, 0.14, 0.19), roughness=0.14, metallic=0.15),
        "led_green": get_or_make("MAT_Turnstile_Green", (0.15, 0.92, 0.35), roughness=0.25, emission=(0.15, 0.92, 0.35), emission_strength=3.2),
        "concourse_floor": get_or_make("MAT_Concourse_Concrete", (0.28, 0.295, 0.315), roughness=0.78),
        "menu_glow": get_or_make("MAT_Concession_Menu", (0.95, 0.85, 0.65), roughness=0.30, emission=(0.95, 0.85, 0.62), emission_strength=2.8),
        "stair_tread": get_or_make("MAT_Concrete_Dark", (0.14, 0.15, 0.17), roughness=0.86),
    })
    return mats


def add_oriented_box(mb, origin, u_dir, v_dir, u0, u1, v0, v1, z0, z1, mat):
    """Adds a vertical Z-aligned prism in local orthonormal frame (u_dir, v_dir)."""
    o = Vector((origin[0], origin[1], 0.0))
    u = Vector((u_dir[0], u_dir[1], 0.0)).normalized()
    v = Vector((v_dir[0], v_dir[1], 0.0)).normalized()

    def p(su, sv, z):
        w = o + u * su + v * sv
        return (w.x, w.y, z)

    p000, p100, p110, p010 = p(u0, v0, z0), p(u1, v0, z0), p(u1, v1, z0), p(u0, v1, z0)
    p001, p101, p111, p011 = p(u0, v0, z1), p(u1, v0, z1), p(u1, v1, z1), p(u0, v1, z1)
    mb.add_quad(p000, p010, p110, p100, mat)  # Bottom
    mb.add_quad(p001, p101, p111, p011, mat)  # Top
    mb.add_quad(p000, p100, p101, p001, mat)  # Front -v
    mb.add_quad(p110, p010, p011, p111, mat)  # Back +v
    mb.add_quad(p010, p000, p001, p011, mat)  # Left -u
    mb.add_quad(p100, p110, p111, p101, mat)  # Right +u


def add_turnstile_bank(mb, center_xy, in_dir, right_dir, width, depth, z0, z_top, mats, n_gates=5):
    """
    Builds a real recessed Turnstile Entry Bank (walkable from outside `v = -depth/2` straight into
    concourse `v = +depth/2`):
    - Charcoal lobby cheeks + red top header + overhead ceiling light + concourse threshold mat
    - `n_gates` brushed-steel tripod turnstile cabinets spaced evenly on the left side, leaving a
      clear `>= 1.6m` accessible entry gate open lane on the right side (Rule 1 >= 1.2m!).
    """
    cw = mats["charcoal_wall"]
    ct = mats["ceiling_tile"]
    lw = mats["led_warm"]
    lr = mats["led_red"]
    lg = mats["led_green"]
    bs = mats["brushed_steel"]
    sd = mats["dark_steel"]
    ca = mats["crimson_accent"]
    cf = mats["concourse_floor"]

    hw = width * 0.5
    hd = depth * 0.5
    # Cheek side walls (flanking vestibule), overhead header & lit vestibule ceiling
    add_oriented_box(mb, center_xy, right_dir, in_dir, -hw, -hw + 0.28, -hd, hd, z0, z_top, cw)
    add_oriented_box(mb, center_xy, right_dir, in_dir, hw - 0.28, hw, -hd, hd, z0, z_top, cw)
    add_oriented_box(mb, center_xy, right_dir, in_dir, -hw, hw, -hd, hd, z_top - 0.35, z_top, ct)
    # Recessed fascia illuminated Manchester red header band facing outside
    add_oriented_box(mb, center_xy, right_dir, in_dir, -hw + 0.3, hw - 0.3, -hd - 0.05, -hd + 0.35, z_top - 0.58, z_top - 0.10, ca)
    add_oriented_box(mb, center_xy, right_dir, in_dir, -hw + 0.8, hw - 0.8, -0.30, 0.30, z_top - 0.38, z_top - 0.34, lw)
    # Flush vestibule paving pad
    add_oriented_box(mb, center_xy, right_dir, in_dir, -hw + 0.28, hw - 0.28, -hd, hd, z0 - 0.05, z0 + 0.01, cf)

    # Place `n_gates` turnstile islands across left part of vestibule, keeping last 1.8m completely open (accessible gate!)
    usable_w = width - 0.60 - 1.80
    step_u = usable_w / max(1, n_gates)
    u_start = -hw + 0.32
    for i in range(n_gates + 1):
        cu = u_start + i * step_u
        if i < n_gates:
            # Pedestal housing
            add_oriented_box(mb, center_xy, right_dir, in_dir, cu, cu + 0.22, -0.55, 0.55, z0, z0 + 0.96, bs)
            add_oriented_box(mb, center_xy, right_dir, in_dir, cu + 0.02, cu + 0.20, -0.50, -0.38, z0 + 0.96, z0 + 1.00, lg)
            # Angled brushed-steel tripod arm pointing into lane (clearly leaves >0.55m center clearance per turnstile + 1.8m wide lane!)
            lane_c = cu + 0.22 + 0.26
            o = Vector((center_xy[0], center_xy[1], 0.0))
            u = Vector((right_dir[0], right_dir[1], 0.0)).normalized()
            v = Vector((in_dir[0], in_dir[1], 0.0)).normalized()
            p0 = o + u * (cu + 0.21) + v * 0.0
            p1 = o + u * (lane_c + 0.06) + v * (-0.18)
            mb.add_cylinder((p0.x, p0.y, z0 + 0.78), (p1.x, p1.y, z0 + 0.64), 0.018, 6, sd)
        else:
            # Post separating tripod bank from accessible 1.8m open gate + wide accessible gate frame bar
            add_oriented_box(mb, center_xy, right_dir, in_dir, cu, cu + 0.18, -0.55, 0.55, z0, z0 + 1.02, bs)
            add_oriented_box(mb, center_xy, right_dir, in_dir, cu, cu + 0.18, -0.55, -0.45, z0 + 1.02, z0 + 1.06, lr)


def add_concession_alcove(mb, center_xy, out_dir, right_dir, width, depth, z0, z_top, mats):
    """Builds a recessed stadium Concession Counter Alcove facing `out_dir` inside the concourse."""
    cw = mats["charcoal_wall"]
    ca = mats["crimson_accent"]
    bs = mats["brushed_steel"]
    sd = mats["dark_steel"]
    mn = mats["menu_glow"]

    hw = width * 0.5
    # Back counter wall & cheek walls
    add_oriented_box(mb, center_xy, right_dir, out_dir, -hw, hw, -depth, -depth + 0.22, z0, z_top, cw)
    add_oriented_box(mb, center_xy, right_dir, out_dir, -hw, -hw + 0.22, -depth, 0.0, z0, z_top, cw)
    add_oriented_box(mb, center_xy, right_dir, out_dir, hw - 0.22, hw, -depth, 0.0, z0, z_top, cw)
    # Backlit menu board & crimson header fascia
    add_oriented_box(mb, center_xy, right_dir, out_dir, -hw + 0.4, hw - 0.4, -depth + 0.22, -depth + 0.28, z0 + 1.80, z0 + 2.55, mn)
    add_oriented_box(mb, center_xy, right_dir, out_dir, -hw + 0.2, hw - 0.2, -0.15, 0.05, z_top - 0.50, z_top, ca)
    # Front serving counter + brushed stainless counter top
    add_oriented_box(mb, center_xy, right_dir, out_dir, -hw + 0.22, hw - 0.22, -0.75, -0.10, z0, z0 + 0.92, sd)
    add_oriented_box(mb, center_xy, right_dir, out_dir, -hw + 0.22, hw - 0.22, -0.82, -0.02, z0 + 0.92, z0 + 0.98, bs)


def add_concrete_stairwell(mb, bot_xy, top_xy, width, z0, z1, mats):
    """Builds an open multi-step concrete staircase connecting z0 -> z1 with red & steel handrails."""
    cg = mats["concrete_grey"]
    st = mats["stair_tread"]
    bs = mats["brushed_steel"]
    ca = mats["crimson_accent"]

    b = Vector((bot_xy[0], bot_xy[1], 0.0))
    t = Vector((top_xy[0], top_xy[1], 0.0))
    fwd = (t - b).normalized()
    right = Vector((fwd.y, -fwd.x, 0.0)).normalized()
    hw = width * 0.5
    n_steps = max(8, int(round(abs(z1 - z0) / 0.19)))
    run_vec = t - b

    for i in range(n_steps):
        f0 = i / n_steps
        f1 = (i + 1) / n_steps
        za = z0 + (z1 - z0) * f0
        zb = z0 + (z1 - z0) * f1
        p0 = b + run_vec * f0
        p1 = b + run_vec * f1

        pa_l, pa_r = (p0 - right * hw), (p0 + right * hw)
        pb_l, pb_r = (p1 - right * hw), (p1 + right * hw)
        # Riser & Tread
        mb.add_quad((pa_l.x, pa_l.y, za), (pa_r.x, pa_r.y, za), (pa_r.x, pa_r.y, zb), (pa_l.x, pa_l.y, zb), st)
        mb.add_quad((pa_l.x, pa_l.y, zb), (pa_r.x, pa_r.y, zb), (pb_r.x, pb_r.y, zb), (pb_l.x, pb_l.y, zb), cg)

    # Sloped underside stringer soffit
    p0l, p0r = (b - right * hw), (b + right * hw)
    p1l, p1r = (t - right * hw), (t + right * hw)
    mb.add_quad((p0r.x, p0r.y, z0 - 0.22), (p0l.x, p0l.y, z0 - 0.22), (p1l.x, p1l.y, z1 - 0.22), (p1r.x, p1r.y, z1 - 0.22), st)
    # Side stringer kerbs + crimson handrails
    for side_v in (-right * (hw - 0.05), right * (hw - 0.05)):
        sb = b + side_v
        st_top = t + side_v
        mb.add_cylinder((sb.x, sb.y, z0 + 0.92), (st_top.x, st_top.y, z1 + 0.92), 0.032, 6, ca)
        for j in (0.0, 0.33, 0.66, 1.0):
            sp = b + run_vec * j + side_v
            sz = z0 + (z1 - z0) * j
            mb.add_cylinder((sp.x, sp.y, sz), (sp.x, sp.y, sz + 0.92), 0.025, 6, bs)


def optimize_north_seats_in_place(obj_name, vom_xs, mats):
    """
    Converts North Stand 24-tri double-box v1 seat islands into crisp 14-tri ergonomic L-chairs
    facing Pitch (-Y), reading source v1 mesh from MASTER_V1 for idempotency and trimming seats
    that intersect the opened Tier 1/2/3 Vomitory portals (`|X - vx| < 1.38`).
    """
    obj = bpy.data.objects.get(obj_name)
    if obj is None or obj.type != "MESH":
        return 0
    mw = obj.matrix_world.copy()

    def scan(md):
        bm = bmesh.new()
        bm.from_mesh(md)
        vis = set()
        pans = []
        keep = []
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
            mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            sz = mx - mn
            cx, cy = 0.5 * (mn.x + mx.x), 0.5 * (mn.y + mx.y)
            if abs(sz.x - 0.46) < 0.02 and abs(sz.y - 0.30) < 0.02 and abs(sz.z - 0.07) < 0.02:
                pans.append((cx, cy - 0.005, mn.z))
            elif abs(sz.x - 0.46) < 0.02 and abs(sz.y - 0.07) < 0.02 and abs(sz.z - 0.44) < 0.02:
                pass
            else:
                keep.append(isl)
        return bm, pans, keep

    tmp_mesh = None
    bm, pans, keep = scan(obj.data)
    if not pans and os.path.exists(MASTER_V1):
        bm.free()
        with bpy.data.libraries.load(MASTER_V1, link=False) as (df, dt):
            matches = [m for m in df.meshes if m == obj_name or m.startswith(obj_name + ".00")]
            dt.meshes = matches[:1]
        if dt.meshes:
            tmp_mesh = dt.meshes[0]
            bm, pans, keep = scan(tmp_mesh)

    if not pans:
        bm.free()
        if tmp_mesh:
            bpy.data.meshes.remove(tmp_mesh)
        return 0

    def in_open_vomitory(x, y):
        # T1 Y[43.1,48.1], T2 Y[55.9,60.1], T3 Y[66.1,70.3]
        in_y = (43.0 <= y <= 48.2) or (55.8 <= y <= 60.2) or (66.0 <= y <= 70.4)
        return in_y and any(abs(x - vx) < 1.38 for vx in vom_xs)

    mat = obj.data.materials[0] if obj.data.materials else mats["seat_red"]
    mb = FastMeshBuilder(obj.name + "_tmp")
    built = 0
    for cx, cy, pz0 in pans:
        if in_open_vomitory(cx, cy):
            continue
        add_l_chair(mb, cx, cy, pz0, 0.0, -1.0, mat, width=0.46, depth=0.31, back_t=0.07, pan_h=0.07, back_h=0.49)
        built += 1

    new_bm = bmesh.new()
    for p in mb.verts:
        new_bm.verts.new(p)
    new_bm.verts.ensure_lookup_table()
    for fverts in mb.faces:
        nf = new_bm.faces.new([new_bm.verts[i] for i in fverts])
        nf.material_index = 0
    for isl in keep:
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
    return built


def upgrade_north_stand_phaseB(mats):
    col = bpy.data.collections.get("02_North_Stand")
    assert col is not None, "Missing 02_North_Stand"

    remove_objects([
        "North_Terracing",
        "North_Turnstile_Banks",
        "North_Concourse_Interior",
        "COL_North_Exterior_Wall",
    ])

    cg = mats["concrete_grey"]
    cd = mats["concrete_dark"]
    ys = mats["yellow_safety"]
    bs = mats["brushed_steel"]
    sd = mats["dark_steel"]
    br = mats["brick"]
    gl = mats["glass_dark"]
    cw = mats["charcoal_wall"]
    cf = mats["concourse_floor"]
    ct = mats["ceiling_tile"]
    lw = mats["led_warm"]
    lwh = mats["led_white"]

    # 1. Rebuild `North_Terracing` on exact v1 3-tier profile WITH TRUE OPEN VOMITORIES (ZERO dark boxes!)
    #    T1 (Y=40.0..52.8, Z=1.20..8.40) -> open straight into Y=52.8 Tier-1 Concourse (Z=+2.85)
    #    T2 (Y=52.8..64.0, Z=14.40..20.70) -> open straight into Y=64.0 Tier-2 Concourse (Z=+15.80)
    #    T3 (Y=63.0..77.4, Z=21.50..29.60) -> open straight into Y=77.4 Tier-3 Concourse (Z=+22.90)
    nb = FastMeshBuilder("North_Terracing")
    nb.add_box(-65.00, 65.00, 39.83, 40.17, 0.00, 1.20, cg)

    x_pts = [-65.00]
    for vx in VOM_XS_NORTH:
        x_pts.extend([vx - 1.25, vx - 0.70, vx + 0.70, vx + 1.25])
    x_pts = sorted(set(x_pts + [65.00]))

    for i in range(len(x_pts) - 1):
        xa, xb = x_pts[i], x_pts[i + 1]
        mid_x = 0.5 * (xa + xb)
        is_aisle = any(abs(mid_x - ax) < 0.70 for ax in VOM_XS_NORTH)
        in_vom = any(abs(mid_x - vx) < 1.25 for vx in VOM_XS_NORTH)
        ym = ys if is_aisle else None

        def p_n(r, z, _xa=xa, _xb=xb):
            return ((_xa, r, z), (_xb, r, z))

        # Tier 1: steps 0..3 open, 4..9 vomitory portal (Y=43.2..48.0), 10..15 bridge OVER open tunnel!
        if in_vom:
            add_stepped_strip(nb, p_n, 40.00, 1.20, 0.80, 0.45, 4, cg, cg, ym)
            add_stepped_strip(nb, p_n, 48.00, 5.70, 0.80, 0.45, 6, cg, cg, ym)
        else:
            add_stepped_strip(nb, p_n, 40.00, 1.20, 0.80, 0.45, 16, cg, cg, ym)

        # Tier 2: steps 0..3 (Y=52.8..56.0), 4..8 portal (Y=56.0..60.0), 9..13 bridge OVER tunnel!
        if in_vom:
            add_stepped_strip(nb, p_n, 52.80, 14.40, 0.80, 0.45, 4, cg, cg, ym)
            add_stepped_strip(nb, p_n, 60.00, 18.45, 0.80, 0.45, 5, cg, cg, ym)
        else:
            add_stepped_strip(nb, p_n, 52.80, 14.40, 0.80, 0.45, 14, cg, cg, ym)

        # Tier 3: steps 0..3 (Y=63.0..66.2), 4..8 portal (Y=66.2..70.2), 9..17 bridge OVER tunnel!
        if in_vom:
            add_stepped_strip(nb, p_n, 63.00, 21.50, 0.80, 0.45, 4, cg, cg, ym)
            add_stepped_strip(nb, p_n, 70.20, 25.55, 0.80, 0.45, 9, cg, cg, ym)
        else:
            add_stepped_strip(nb, p_n, 63.00, 21.50, 0.80, 0.45, 18, cg, cg, ym)

    # True Open Vomitory Tunnels (NO dark backing wall!) + concrete soffits + handrails for T1, T2, T3
    for vx in VOM_XS_NORTH:
        vx0, vx1 = vx - 1.25, vx + 1.25
        # Tier 1 Vomitory tunnel: Y=43.2..52.60, Z=3.00 -> 2.852 (flush at Tier 1 Concourse Y=52.60, zero Z-fighting!)
        nb.add_quad((vx0, 43.2, 3.00), (vx1, 43.2, 3.00), (vx1, 52.60, 2.852), (vx0, 52.60, 2.852), cf)
        # Ceiling beam/soffit under steps 10..15 (Y=48.0..52.60, Z=5.30..7.50)
        nb.add_quad((vx1, 48.0, 5.40), (vx0, 48.0, 5.40), (vx0, 52.60, 7.60), (vx1, 52.60, 7.60), cg)
        for wx0, wx1 in ((vx0 - 0.16, vx0), (vx1, vx1 + 0.16)):
            nb.add_box(wx0, wx1, 48.0, 52.60, 2.856, 5.45, cg)
            # Cheek side wall closing wedge along steps 4..9
            nb.add_quad((wx0, 43.2, 2.856), (wx0, 48.0, 2.856), (wx0, 48.0, 5.70), (wx0, 43.2, 3.00), cw)
            nb.add_quad((wx1, 43.2, 3.00), (wx1, 48.0, 5.70), (wx1, 48.0, 2.856), (wx1, 43.2, 2.856), cw)
            nb.add_cylinder((0.5 * (wx0 + wx1), 43.2, 3.85), (0.5 * (wx0 + wx1), 48.0, 6.55), 0.04, 6, bs)
            nb.add_cylinder((0.5 * (wx0 + wx1), 48.0, 3.80), (0.5 * (wx0 + wx1), 52.8, 3.72), 0.04, 6, bs)

        # Tier 2 Vomitory tunnel: Y=56.0..64.0, Z=16.20 -> 15.80 (open out back!)
        nb.add_quad((vx0, 56.0, 16.20), (vx1, 56.0, 16.20), (vx1, 64.0, 15.80), (vx0, 64.0, 15.80), cf)
        nb.add_quad((vx1, 60.0, 18.20), (vx0, 60.0, 18.20), (vx0, 64.0, 20.00), (vx1, 64.0, 20.00), cg)
        for wx0, wx1 in ((vx0 - 0.16, vx0), (vx1, vx1 + 0.16)):
            nb.add_box(wx0, wx1, 60.0, 64.0, 15.80, 18.25, cg)
            nb.add_quad((wx0, 56.0, 15.80), (wx0, 60.0, 15.80), (wx0, 60.0, 18.45), (wx0, 56.0, 16.20), cw)
            nb.add_quad((wx1, 56.0, 16.20), (wx1, 60.0, 18.45), (wx1, 60.0, 15.80), (wx1, 56.0, 15.80), cw)

        # Tier 3 Vomitory tunnel: Y=66.2..77.4, Z=23.30 -> 22.90 (open out back!)
        nb.add_quad((vx0, 66.2, 23.30), (vx1, 66.2, 23.30), (vx1, 77.4, 22.90), (vx0, 77.4, 22.90), cf)
        nb.add_quad((vx1, 70.2, 25.30), (vx0, 70.2, 25.30), (vx0, 77.4, 28.80), (vx1, 77.4, 28.80), cg)
        for wx0, wx1 in ((vx0 - 0.16, vx0), (vx1, vx1 + 0.16)):
            nb.add_box(wx0, wx1, 70.2, 77.4, 22.90, 25.35, cg)
            nb.add_quad((wx0, 66.2, 22.90), (wx0, 70.2, 22.90), (wx0, 70.2, 25.55), (wx0, 66.2, 23.30), cw)
            nb.add_quad((wx1, 66.2, 23.30), (wx1, 70.2, 25.55), (wx1, 70.2, 22.90), (wx1, 66.2, 22.90), cw)

    # VIP/Tier-2/Tier-3 front fascia lips + Structural Tier Soffits split around Vomitories (0 blocked tunnels!)
    nb.add_box(-65.00, 65.00, 52.45, 52.85, 13.52, 14.48, cg)
    nb.add_box(-65.00, 65.00, 62.65, 63.05, 20.62, 21.58, cg)
    for i in range(len(x_pts) - 1):
        xa, xb = x_pts[i], x_pts[i + 1]
        mid_x = 0.5 * (xa + xb)
        in_vom = any(abs(mid_x - vx) < 1.25 for vx in VOM_XS_NORTH)
        if not in_vom:
            # Tier 1, Tier 2 & Tier 3 structural soffits ONLY between open Vomitory shafts!
            nb.add_quad((xb, 40.0, 0.50), (xa, 40.0, 0.50), (xa, 52.8, 7.60), (xb, 52.8, 7.60), cd)
            nb.add_quad((xb, 52.8, 13.52), (xa, 52.8, 13.52), (xa, 64.0, 19.80), (xb, 64.0, 19.80), cd)
            nb.add_quad((xb, 63.0, 20.62), (xa, 63.0, 20.62), (xa, 77.4, 28.80), (xb, 77.4, 28.80), cd)
    nb.add_box(-65.00, 65.00, 77.40, 81.85, 28.70, 29.60, cg)
    # Gable End Walls (West X=-65..-64.4, East X=+64.4..+65.0)
    nb.add_box(-65.00, -64.40, 40.00, 81.85, 0.00, 32.00, cg)
    nb.add_box(64.40, 65.00, 40.00, 81.85, 0.00, 32.00, cg)
    nb.build(col)

    # 2. Carve 4 Ground-Floor Exterior Turnstile Portals out of `North_Exterior_Facade` (Y=81.8..83.1, Z=0..6.5)
    nf = bpy.data.objects.get("North_Exterior_Facade")
    assert nf is not None, "Missing North_Exterior_Facade"
    bm_f = bmesh.new()
    bm_f.from_mesh(nf.data)
    mw_f = nf.matrix_world
    # Delete the 5 v1 solid ground blocks Z < 6.45 (keeping Sir Alex Canopy Z=6.0..6.6 at Y>82.6 & upper facade Z>=6.5 intact!)
    del_ground = [
        f for f in bm_f.faces
        if (mw_f @ f.calc_center_median()).z < 6.45 and (mw_f @ f.calc_center_median()).y < 83.20
    ]
    if del_ground:
        bmesh.ops.delete(bm_f, geom=del_ground, context="FACES")
    bm_f.normal_update()
    bm_f.to_mesh(nf.data)
    bm_f.free()
    nf.data.update()

    # Rebuild North Exterior Ground Wall WITH 4 real Walkable Recessed Turnstile Openings + Glazing Transoms!
    nt_b = FastMeshBuilder("North_Turnstile_Banks")
    turn_spans = [(-50.0, -38.0), (-19.0, -7.0), (7.0, 19.0), (38.0, 50.0)]
    solid_spans = [(-65.0, -50.0), (-38.0, -19.0), (-7.0, 7.0), (19.0, 38.0), (50.0, 65.0)]
    for x0, x1 in solid_spans:
        nt_b.add_box(x0, x1, 81.85, 83.05, 0.00, 6.50, br)
    for x0, x1 in turn_spans:
        # Upper brick wall & recessed security glass transom ABOVE the 3.60m open turnstile vestibule
        nt_b.add_box(x0, x1, 81.85, 83.05, 4.40, 6.50, br)
        nt_b.add_box(x0, x1, 82.25, 82.45, 3.60, 4.40, gl)
        add_turnstile_bank(nt_b, (0.5 * (x0 + x1), 82.45), (0.0, -1.0), (-1.0, 0.0), width=(x1 - x0), depth=2.0, z0=0.00, z_top=3.60, mats=mats, n_gates=5)
    nt_b.build(col)

    # 3. Build `North_Concourse_Interior`:
    #    - Ground Concourse (Y=58.5..81.85, Z=0.00..3.60) + columns + 4 Concession Alcoves + 4 Concrete Stairwells
    #    - Tier-1 Vomitory Concourse Gallery (Y=52.6..58.8, Z=+2.85..6.50) opening cleanly into ALL 7 Tier-1 Vomitories
    #    - Tier-2 Concourse Gallery (Y=64.0..71.5, Z=+15.80..19.20) + Tier-3 Gallery (Y=77.4..81.85, Z=+22.90..26.50)
    nc = FastMeshBuilder("North_Concourse_Interior")
    # Ground floor slab & acoustic ceiling over Ground Concourse (leaves Y=56.5..68.0 stairwell shaft holes open around staircases!)
    nc.add_box(-64.40, 64.40, 56.00, 83.50, -0.20, 0.00, cf)
    stair_xs = (-36.5, -20.5, 20.5, 36.5)  # 4 clean concrete stairwells flanking the 4 Turnstile Entry sightlines!
    ceil_x_segs = [-64.40]
    for sx in stair_xs:
        ceil_x_segs.extend([sx - 1.5, sx + 1.5])
    ceil_x_segs.append(64.40)
    for i in range(len(ceil_x_segs) - 1):
        xa, xb = ceil_x_segs[i], ceil_x_segs[i + 1]
        in_stair = any(abs(0.5 * (xa + xb) - sx) < 1.4 for sx in stair_xs)
        if not in_stair:
            nc.add_box(xa, xb, 58.60, 81.85, 3.60, 3.80, ct)
        else:
            nc.add_box(xa, xb, 68.20, 81.85, 3.60, 3.80, ct)
    # Recessed LED lighting strips down Ground Concourse
    for lx in (-44.0, -13.0, 0.0, 13.0, 44.0):
        nc.add_box(lx - 0.25, lx + 0.25, 60.00, 80.50, 3.56, 3.61, lw)

    # Structural concrete columns grid (2 rows: Y=64.0 & Y=73.5 — intentionally offset from Turnstile X=-13.0/-44.0 centerlines!)
    for col_y in (64.0, 73.5):
        for col_x in (-52.0, -39.0, -24.0, -8.5, 8.5, 24.0, 39.0, 52.0):
            nc.add_box(col_x - 0.32, col_x + 0.32, col_y - 0.32, col_y + 0.32, 0.00, 3.65, cg)

    # 4 Concession Counter Alcoves tucked neatly at Y=59.5 facing North (+Y) toward Turnstile arrivals!
    for ax in (-55.5, -28.0, 0.0, 28.0, 55.5):
        add_concession_alcove(nc, (ax, 59.50), (0.0, 1.0), (1.0, 0.0), width=6.0, depth=2.6, z0=0.00, z_top=3.55, mats=mats)

    # 4 Concrete Stairwells climbing Y=68.0 -> Y=58.5 (Z=0.00 -> +2.85m into Tier-1 Vomitory Concourse!)
    for sx in stair_xs:
        add_concrete_stairwell(nc, (sx, 68.00), (sx, 58.60), width=2.6, z0=0.00, z1=2.85, mats=mats)

    # Tier-1 Vomitory Concourse Gallery (X[-64.4, +64.4], Y[52.6, 58.6], Z_floor = +2.85, Z_ceil = +6.50)
    nc.add_box(-64.40, 64.40, 52.60, 58.65, 2.68, 2.85, cf)
    # Rear guardrail along Y=58.60 between the 4 stair landings
    for i in range(len(ceil_x_segs) - 1):
        xa, xb = ceil_x_segs[i], ceil_x_segs[i + 1]
        if not any(abs(0.5 * (xa + xb) - sx) < 1.4 for sx in stair_xs):
            nc.add_box(xa, xb, 58.55, 58.70, 2.85, 3.90, sd)
    # Gallery structural columns between the 7 Vomitories (X=-52.5, -37.5, -22.5, -7.5, +7.5, +22.5, +37.5, +52.5)
    for gx in (-52.5, -37.5, -22.5, -7.5, 7.5, 22.5, 37.5, 52.5):
        nc.add_box(gx - 0.28, gx + 0.28, 53.00, 53.56, 2.85, 7.40, cg)
        nc.add_box(gx - 0.28, gx + 0.28, 57.60, 58.16, 2.85, 7.40, cg)
    # Linear LED light troffer along Tier-1 Gallery ceiling (Y=55.5, Z=6.35)
    nc.add_box(-62.00, 62.00, 55.20, 55.80, 6.35, 6.45, lwh)
    nc.add_box(-64.40, 64.40, 52.60, 58.65, 6.45, 6.62, ct)

    # Tier-2 & Tier-3 Concourse Walkways + connecting side stairs (behind open T2/T3 Vomitories)
    nc.add_box(-64.40, 64.40, 64.00, 70.50, 15.62, 15.80, cf)
    nc.add_box(-64.40, 64.40, 77.40, 81.85, 22.72, 22.90, cf)
    nc.add_box(-64.40, 64.40, 70.40, 70.55, 15.80, 16.90, sd)  # T2 rear safety rail
    # End concrete stairwells linking Tier-1 -> Tier-2 -> Tier-3 along X=+-60.0
    for esx in (-60.0, 60.0):
        add_concrete_stairwell(nc, (esx, 58.60), (esx, 70.00), width=2.2, z0=2.85, z1=9.30, mats=mats)
        add_concrete_stairwell(nc, (esx, 70.00), (esx, 64.20), width=2.2, z0=9.30, z1=15.80, mats=mats)
        add_concrete_stairwell(nc, (esx, 70.50), (esx, 77.60), width=2.2, z0=15.80, z1=22.90, mats=mats)

    nc.build(col)

    # 4. Optimize North Stand Seats (24 -> 14 tris) keeping MANCHESTER UNITED clear & zero seats blocking open vomitories!
    nr = optimize_north_seats_in_place("North_Seats_Red", VOM_XS_NORTH, mats)
    nw = optimize_north_seats_in_place("North_Seats_White", VOM_XS_NORTH, mats)
    print(f"Optimized North Stand seats in-place -> {nr} red L-chairs, {nw} white L-chairs (MANCHESTER UNITED).")

    # 5. Update `COL_North_Exterior_Wall` with clean open Turnstile gaps (Z=0..3.60)
    cn = FastMeshBuilder("COL_North_Exterior_Wall")
    for x0, x1 in solid_spans:
        cn.add_box(x0, x1, 81.85, 83.35, 0.00, 45.00, cg)
    for x0, x1 in turn_spans:
        cn.add_box(x0, x1, 81.85, 83.35, 3.60, 45.00, cg)
    o_cn = cn.build(col)
    o_cn.display_type = "WIRE"
    o_cn.hide_render = True
    normalize_collection(col)


def upgrade_west_east_and_plaza_phaseB(mats):
    col_we = bpy.data.collections.get("04_West_East_Stands")
    col_plaza = bpy.data.collections.get("06_Exterior_Plaza")
    col_site = bpy.data.collections.get("00_Site_Context")
    assert col_we and col_plaza and col_site

    remove_objects([
        "West_East_Concourse_Interior",
        "West_East_Turnstile_Banks",
        "COL_Corner_SE",
    ])

    cg = mats["concrete_grey"]
    sd = mats["dark_steel"]
    br = mats["brick"]
    gl = mats["glass_dark"]
    cw = mats["charcoal_wall"]
    cf = mats["concourse_floor"]
    ct = mats["ceiling_tile"]
    lw = mats["led_warm"]
    lwh = mats["led_white"]

    # 1. Punch OPEN all 20 Vomitories & 4 Exterior Turnstile Portals in `West_East_Terracing`:
    #    - Remove ALL 20 dark steel vomitory bulkheads (`|X|=68.0..68.6` & `79.2..79.8`).
    #    - Carve the 20 Vomitory passages cleanly through the continuous Tier-1 & Tier-2 underside soffit sheets!
    #    - Carve Z < 3.60m openings cleanly through the |X|=87..88 rear perimeter walls for West & East Turnstiles!
    wet = bpy.data.objects.get("West_East_Terracing")
    assert wet is not None, "Missing West_East_Terracing"
    dark_idx = next((i for i, m in enumerate(wet.data.materials) if m and m.name == "MAT_Dark_Steel"), -1)
    cd_idx = next((i for i, m in enumerate(wet.data.materials) if m and m.name == "MAT_Concrete_Dark"), -1)
    bm_w = bmesh.new()
    bm_w.from_mesh(wet.data)
    mw_w = wet.matrix_world

    # Bisect Tier-1/2 soffit sheets & rear walls along vomitory and turnstile boundaries
    all_cuts_y = sorted({
        v_cut for vy in AISLE_YS_WE for v_cut in (vy - 1.25, vy + 1.25)
    } | {-24.0, -18.0, -14.0, -9.0, 14.0, 24.0})
    for cy in all_cuts_y:
        bmesh.ops.bisect_plane(bm_w, geom=list(bm_w.verts) + list(bm_w.edges) + list(bm_w.faces), plane_co=(0.0, cy, 2.0), plane_no=(0, 1, 0), clear_outer=False)
    bmesh.ops.bisect_plane(bm_w, geom=list(bm_w.verts) + list(bm_w.edges) + list(bm_w.faces), plane_co=(0.0, 0.0, 3.60), plane_no=(0, 0, 1), clear_outer=False)
    bmesh.ops.bisect_plane(bm_w, geom=list(bm_w.verts) + list(bm_w.edges) + list(bm_w.faces), plane_co=(0.0, 0.0, 0.01), plane_no=(0, 0, 1), clear_outer=False)

    del_bulk = []
    for f in bm_w.faces:
        wc = mw_w @ f.calc_center_median()
        ax = abs(wc.x)
        # (a) 20 Vomitory dark steel bulkheads
        if f.material_index == dark_idx and any(abs(wc.y - vy) < 1.45 for vy in AISLE_YS_WE):
            if (68.02 <= ax <= 68.58) or (79.22 <= ax <= 79.78):
                del_bulk.append(f)
                continue
        # (b) Sloped Tier-1 / Tier-2 concrete dark soffits cutting across the 20 Vomitory tunnels
        if f.material_index == cd_idx and any(abs(wc.y - vy) < 1.23 for vy in AISLE_YS_WE):
            if (58.0 <= ax <= 69.2 and wc.z < 5.60) or (69.2 <= ax <= 82.0 and 9.5 <= wc.z < 15.20):
                del_bulk.append(f)
                continue
        # (c) Exterior |X|=87..88 rear perimeter wall portals for West (Y[-18,-9],[14,24]) & East (Y[-24,-14],[14,24])
        if 86.9 <= ax <= 88.1 and 0.02 < wc.z < 3.59:
            in_w_turn = wc.x < 0 and ((-17.95 < wc.y < -9.05) or (14.05 < wc.y < 23.95))
            in_e_turn = wc.x > 0 and ((-23.95 < wc.y < -14.05) or (14.05 < wc.y < 23.95))
            if in_w_turn or in_e_turn:
                del_bulk.append(f)
    if del_bulk:
        bmesh.ops.delete(bm_w, geom=del_bulk, context="FACES")
        bm_w.normal_update()
        bm_w.to_mesh(wet.data)
        wet.data.update()
    bm_w.free()
    print(f"Opened {len(del_bulk)} faces in West_East_Terracing (20 vomitories + 4 exterior turnstiles).")

    # 2. Punch SE Away Portal in `Corner_SE` (`theta=300..322.5`, dark backing at `rx=24, ry=17.6`) OPEN!
    cse = bpy.data.objects.get("Corner_SE")
    if cse is not None and cse.type == "MESH":
        dark_se = next((i for i, m in enumerate(cse.data.materials) if m and m.name == "MAT_Dark_Steel"), -1)
        bm_se = bmesh.new()
        bm_se.from_mesh(cse.data)
        mw_se = cse.matrix_world
        # Delete the 3 dark backing walls & redundant Z=0 flat ground plate under SE portal vestibule
        del_se = [
            f for f in bm_se.faces
            if f.material_index == dark_se and (mw_se @ f.calc_center_median()).z < 4.0 and (mw_se @ f.calc_center_median()).y < -50.0
        ]
        if del_se:
            bmesh.ops.delete(bm_se, geom=del_se, context="FACES")
            bm_se.normal_update()
            bm_se.to_mesh(cse.data)
            cse.data.update()
        bm_se.free()

    # 3. Punch TWO East Turnstile Portals (`Y[-24,-14]` & `Y[+14,+24]`, `Z=0.0..3.60`) through `East_Glass_Facade_Megastore`!
    eg = bpy.data.objects.get("East_Glass_Facade_Megastore")
    assert eg is not None, "Missing East_Glass_Facade_Megastore"
    bm_e = bmesh.new()
    bm_e.from_mesh(eg.data)
    mw_e = eg.matrix_world
    low_e = [
        f for f in bm_e.faces
        if 87.9 <= (mw_e @ f.calc_center_median()).x <= 93.2
        and -30.5 <= (mw_e @ f.calc_center_median()).y <= 30.5
        and (mw_e @ f.calc_center_median()).z < 4.45
    ]
    if low_e:
        sub = set(low_e) | {e for f in low_e for e in f.edges} | {v for f in low_e for v in f.verts}
        for cut_y in (-24.0, -14.0, 14.0, 24.0):
            bmesh.ops.bisect_plane(bm_e, geom=list(bm_e.verts) + list(bm_e.edges) + list(bm_e.faces), plane_co=(90.0, cut_y, 2.0), plane_no=(0, 1, 0), clear_outer=False)
        bmesh.ops.bisect_plane(bm_e, geom=list(bm_e.verts) + list(bm_e.edges) + list(bm_e.faces), plane_co=(90.0, 0.0, 3.60), plane_no=(0, 0, 1), clear_outer=False)
        del_e = [
            f for f in bm_e.faces
            if 87.95 <= (mw_e @ f.calc_center_median()).x <= 93.10
            and 0.05 < (mw_e @ f.calc_center_median()).z < 3.59
            and ((-23.95 < (mw_e @ f.calc_center_median()).y < -14.05) or (14.05 < (mw_e @ f.calc_center_median()).y < 23.95))
        ]
        if del_e:
            bmesh.ops.delete(bm_e, geom=del_e, context="FACES")
            bm_e.normal_update()
            bm_e.to_mesh(eg.data)
            eg.data.update()
        print(f"Carved {len(del_e)} faces out of East_Glass_Facade_Megastore for 2 East Turnstile portals.")
    bm_e.free()

    # 4. Open West Turnstile South Portal (`Y[-18,-9]`, `Z=0.16..3.10`) through `Site_West_Plaza_Murphy` (in 00_Site_Context)!
    sw = bpy.data.objects.get("Site_West_Plaza_Murphy")
    if sw is not None and sw.type == "MESH":
        bm_sw = bmesh.new()
        bm_sw.from_mesh(sw.data)
        mw_sw = sw.matrix_world
        bmesh.ops.bisect_plane(bm_sw, geom=list(bm_sw.verts) + list(bm_sw.edges) + list(bm_sw.faces), plane_co=(-88.05, -18.0, 1.5), plane_no=(0, 1, 0), clear_outer=False)
        bmesh.ops.bisect_plane(bm_sw, geom=list(bm_sw.verts) + list(bm_sw.edges) + list(bm_sw.faces), plane_co=(-88.05, -9.0, 1.5), plane_no=(0, 1, 0), clear_outer=False)
        del_sw = [
            f for f in bm_sw.faces
            if -88.25 <= (mw_sw @ f.calc_center_median()).x <= -87.85
            and -17.95 < (mw_sw @ f.calc_center_median()).y < -9.05
            and 0.18 < (mw_sw @ f.calc_center_median()).z < 3.12
        ]
        if del_sw:
            bmesh.ops.delete(bm_sw, geom=del_sw, context="FACES")
            bm_sw.normal_update()
            bm_sw.to_mesh(sw.data)
            sw.data.update()
        bm_sw.free()

    # 5. Build West & East Fan Concourses (`West_East_Concourse_Interior`) + West/East/SE Turnstile Banks
    wc_b = FastMeshBuilder("West_East_Concourse_Interior")
    tb_b = FastMeshBuilder("West_East_Turnstile_Banks")

    for x_sign in (-1.0, 1.0):
        # Tier-1 Vomitory Concourse Gallery at |X|=68.2..77.5, Y[-38.0,+38.0], Z_floor=+2.65, Z_ceil=+6.50
        gx0, gx1 = (-77.50, -68.20) if x_sign < 0 else (68.20, 77.50)
        wc_b.add_box(gx0, gx1, -38.00, 38.00, 2.48, 2.65, cf)
        wc_b.add_box(gx0, gx1, -38.00, 38.00, 6.48, 6.65, ct)
        lx = x_sign * 72.80
        wc_b.add_box(lx - 0.25, lx + 0.25, -36.50, 36.50, 6.43, 6.49, lwh)

        # Extend Vomitory bridge slabs across |X|=68.2..69.2 (continuous floor, zero step!)
        for vy in AISLE_YS_WE:
            vx_a, vx_b = (x_sign * 68.20, x_sign * 69.20) if x_sign > 0 else (-69.20, -68.20)
            wc_b.add_box(vx_a, vx_b, vy - 1.25, vy + 1.25, 2.48, 2.65, cf)

        # Tier-2 Concourse Gallery behind Tier-2 Vomitories (`|X|=79.4..86.8, Z=+11.95`)
        tx0, tx1 = (-86.80, -79.40) if x_sign < 0 else (79.40, 86.80)
        wc_b.add_box(tx0, tx1, -38.00, 38.00, 11.78, 11.95, cf)
        wc_b.add_box(tx0, tx1, -38.00, 38.00, 15.60, 15.76, ct)
        # Rear guardrail along Tier-1 Gallery |X|=77.50 between stair landings
        stair_ys = (-22.0, 0.0, 22.0)
        rail_y_segs = [-38.0]
        for sy in stair_ys:
            rail_y_segs.extend([sy - 1.4, sy + 1.4])
        rail_y_segs.append(38.0)
        rx_a, rx_b = (x_sign * 77.42, x_sign * 77.56) if x_sign > 0 else (-77.56, -77.42)
        for i in range(len(rail_y_segs) - 1):
            ya, yb = rail_y_segs[i], rail_y_segs[i + 1]
            if not any(abs(0.5 * (ya + yb) - sy) < 1.3 for sy in stair_ys):
                wc_b.add_box(rx_a, rx_b, ya, yb, 2.65, 3.70, sd)

        # Ground Concourse (`|X|=77.5..87.5, Z=0.00..3.60`) + columns + 3 Concession Alcoves + 3 Concrete Stairwells
        for col_y in (-30.0, -15.0, 0.0, 15.0, 30.0):
            cx = x_sign * 79.80
            wc_b.add_box(cx - 0.30, cx + 0.30, col_y - 0.30, col_y + 0.30, 0.00, 3.65, cg)
            cx2 = x_sign * 71.00
            wc_b.add_box(cx2 - 0.28, cx2 + 0.28, col_y - 4.0, col_y - 3.44, 2.65, 6.50, cg)

        # Ground Ceiling over Ground Concourse (`|X|=77.5..87.5`, leaving holes above stairwells `Y[-23.5,-20.5]` etc.)
        gcx0, gcx1 = (-87.50, -77.50) if x_sign < 0 else (77.50, 87.50)
        for i in range(len(rail_y_segs) - 1):
            ya, yb = rail_y_segs[i], rail_y_segs[i + 1]
            if not any(abs(0.5 * (ya + yb) - sy) < 1.3 for sy in stair_ys):
                wc_b.add_box(gcx0, gcx1, ya, yb, 3.60, 3.78, ct)
        wc_b.add_box(x_sign * 83.20 - 0.25, x_sign * 83.20 + 0.25, -36.50, 36.50, 3.55, 3.60, lw)

        # 3 Concession Counter Alcoves tucked under T1 soffit facing outward toward Turnstiles
        for ay in (-29.5, 0.0, 29.5):
            # Note on East Y=0 is Megastore zone in 07_*, keep East ground alcoves clear at Y=-29.5, -5.5, +29.5!
            ay_adj = ay if x_sign < 0 else (-30.0 if ay < 0 else (30.0 if ay > 0 else -5.5))
            if x_sign > 0 and abs(ay) < 1.0:
                continue  # Leave Y[-8,+8] completely unobstructed for East Megastore entrance!
            add_concession_alcove(wc_b, (x_sign * 76.50, ay_adj), (x_sign, 0.0), (0.0, 1.0), width=5.4, depth=2.4, z0=0.00, z_top=3.55, mats=mats)

        # 3 Concrete Stairwells climbing |X|=85.2 -> |X|=77.5 (Z=0.00 -> +2.65m up to Tier-1 Gallery!)
        for sy in stair_ys:
            add_concrete_stairwell(wc_b, (x_sign * 85.20, sy), (x_sign * 77.50, sy), width=2.4, z0=0.00, z1=2.65, mats=mats)
            # Upper flight linking |X|=77.5 (Z=2.65) -> |X|=85.5 (Z=7.30) -> |X|=79.4 (Z=11.95)
            add_concrete_stairwell(wc_b, (x_sign * 77.50, sy + 2.8), (x_sign * 85.50, sy + 2.8), width=2.0, z0=2.65, z1=7.30, mats=mats)
            add_concrete_stairwell(wc_b, (x_sign * 85.50, sy - 2.6), (x_sign * 79.40, sy - 2.6), width=2.0, z0=7.30, z1=11.95, mats=mats)

        # Exterior Turnstile Entry Banks:
        #   West (X=-87.6..-85.8): brick facade closure + 2 recessed portals Y[-18,-9] & Y[+14,+24]
        #   East (X=+87.8..+90.6): 2 Turnstile Entry Banks inside carved East Glass Facade Y[-24,-14] & Y[+14,+24]
        if x_sign < 0:
            w_turns = [(-18.0, -9.0), (14.0, 24.0)]
            w_solids = [(-40.0, -18.0), (-9.0, 14.0), (24.0, 40.0)]
            for y0, y1 in w_solids:
                tb_b.add_box(-88.00, -87.00, y0, y1, 0.00, 9.60, br)
            for y0, y1 in w_turns:
                tb_b.add_box(-88.00, -87.00, y0, y1, 4.40, 9.60, br)
                tb_b.add_box(-87.70, -87.50, y0, y1, 3.60, 4.40, gl)
                add_turnstile_bank(tb_b, (-87.50, 0.5 * (y0 + y1)), (1.0, 0.0), (0.0, -1.0), width=(y1 - y0), depth=2.2, z0=0.00, z_top=3.60, mats=mats, n_gates=4)
        else:
            for y0, y1 in ((-24.0, -14.0), (14.0, 24.0)):
                add_turnstile_bank(tb_b, (89.20, 0.5 * (y0 + y1)), (-1.0, 0.0), (0.0, 1.0), width=(y1 - y0), depth=2.6, z0=0.00, z_top=3.60, mats=mats, n_gates=4)

    # SE Away Turnstile Entry Bank inside Corner_SE portal (theta ~ 311.25 deg, outer wall at (77.78, -56.54))
    th_se = math.radians(311.25)
    se_in = (-math.cos(th_se), -math.sin(th_se))
    se_right = (math.sin(th_se), -math.cos(th_se))
    add_turnstile_bank(tb_b, (76.40, -55.10), se_in, se_right, width=6.6, depth=3.6, z0=0.00, z_top=3.60, mats=mats, n_gates=3)
    # Connect Corner_SE Ground Concourse -> South Fan Concourse via SE Corner Stairwell (+68.0, -55.0 -> +56.0, -55.0, Z=0.00 -> +2.65)
    add_concrete_stairwell(wc_b, (68.00, -55.00), (56.00, -55.00), width=2.4, z0=0.00, z1=2.65, mats=mats)

    wc_b.build(col_we)
    tb_b.build(col_we)

    # Update COL_Corner_SE cleanly leaving SE Away Turnstile portal open
    c_se = FastMeshBuilder("COL_Corner_SE")
    c_se.add_box(58.0, 88.0, -62.0, -40.0, -0.40, 0.00, mats["concrete_dark"])
    c_se.add_quad((58.0, -40.0, 1.20), (58.0, -57.6, 11.10), (79.0, -52.0, 9.00), (69.2, -40.0, 7.50), mats["concrete_dark"])
    o_se = c_se.build(col_we)
    o_se.display_type = "WIRE"
    o_se.hide_render = True

    normalize_collection(col_we)
    normalize_collection(col_plaza)
    normalize_collection(col_site)


def upgrade_south_concourse_phaseB(mats):
    col_s = bpy.data.collections.get("03_South_Stand")
    assert col_s is not None, "Missing 03_South_Stand"
    remove_objects(["South_Fan_Concourse"])

    cg = mats["concrete_grey"]
    cf = mats["concourse_floor"]
    ct = mats["ceiling_tile"]
    lw = mats["led_warm"]
    lwh = mats["led_white"]

    # 1. Open ALL 6 South Vomitories (`Y=-51.3..-50.9` bulkheads + Tier-1 soffit sheet across Vomitories)
    st = bpy.data.objects.get("South_Terracing")
    assert st is not None, "Missing South_Terracing"
    dark_idx = next((i for i, m in enumerate(st.data.materials) if m and m.name == "MAT_Dark_Steel"), -1)
    cd_idx = next((i for i, m in enumerate(st.data.materials) if m and m.name == "MAT_Concrete_Dark"), -1)
    bm_s = bmesh.new()
    bm_s.from_mesh(st.data)
    mw_s = st.matrix_world
    for vx in VOM_XS_SOUTH:
        for cx in (vx - 1.25, vx + 1.25):
            bmesh.ops.bisect_plane(bm_s, geom=list(bm_s.verts) + list(bm_s.edges) + list(bm_s.faces), plane_co=(cx, -45.0, 4.0), plane_no=(1, 0, 0), clear_outer=False)
    del_bulk = []
    for f in bm_s.faces:
        wc = mw_s @ f.calc_center_median()
        in_vx = any(abs(wc.x - vx) < 1.24 for vx in VOM_XS_SOUTH)
        if f.material_index == dark_idx and any(abs(wc.x - vx) < 1.45 for vx in VOM_XS_SOUTH) and -51.35 <= wc.y <= -50.85:
            del_bulk.append(f)
        elif f.material_index == cd_idx and in_vx and -52.0 <= wc.y <= -40.0 and wc.z < 6.00:
            del_bulk.append(f)
    if del_bulk:
        bmesh.ops.delete(bm_s, geom=del_bulk, context="FACES")
        bm_s.normal_update()
        bm_s.to_mesh(st.data)
        st.data.update()
    bm_s.free()
    print(f"Opened {len(del_bulk)} faces in South_Terracing (6 open vomitories).")

    # 2. Build `South_Fan_Concourse` at Z=+2.65m (`Y[-60.6,-51.0], X[-56.0,+56.0]`)
    #    Cleanly 0.71m ABOVE Phase A BOH ceiling (+1.94m) and BELOW Tier-1 soffit (Z>=6.89m)!
    sc = FastMeshBuilder("South_Fan_Concourse")
    sc.add_box(-56.00, 56.00, -60.60, -51.00, 2.48, 2.65, cf)
    sc.add_box(-56.00, 56.00, -60.60, -51.00, 6.20, 6.38, ct)
    sc.add_box(-54.00, 54.00, -56.00, -55.40, 6.14, 6.21, lwh)

    # Structural columns & 3 Concession Counter Alcoves facing North (+Y) toward open Vomitories
    for sx in (-52.5, -37.5, -22.5, -7.5, 7.5, 22.5, 37.5, 52.5):
        sc.add_box(sx - 0.30, sx + 0.30, -52.20, -51.60, 2.65, 6.40, cg)
        sc.add_box(sx - 0.30, sx + 0.30, -59.60, -59.00, 2.65, 6.40, cg)
    for ax in (-22.5, 0.0, 22.5):
        add_concession_alcove(sc, (ax, -59.60), (0.0, 1.0), (1.0, 0.0), width=6.2, depth=2.2, z0=2.65, z_top=6.20, mats=mats)

    # Connect West Corner Ground Level (Z=0.00) up into South Concourse (Z=+2.65m) + SE landing bridge
    add_concrete_stairwell(sc, (-55.80, -60.00), (-49.00, -60.00), width=2.2, z0=0.00, z1=2.65, mats=mats)
    sc.add_box(55.50, 57.50, -56.40, -53.60, 2.48, 2.65, cf)

    sc.build(col_s)
    normalize_collection(col_s)


def main():
    if os.path.normcase(os.path.normpath(bpy.data.filepath or "")) != os.path.normcase(os.path.normpath(UPGRADE_V2)):
        bpy.ops.wm.open_mainfile(filepath=UPGRADE_V2)

    base_mats = ensure_step3_materials()
    mats = ensure_phaseB_materials(base_mats)

    upgrade_north_stand_phaseB(mats)
    upgrade_west_east_and_plaza_phaseB(mats)
    upgrade_south_concourse_phaseB(mats)

    bpy.ops.wm.save_as_mainfile(filepath=UPGRADE_V2)

    export_collection_glb("02_North_Stand", EXPORT_NORTH)
    export_collection_glb("03_South_Stand", EXPORT_SOUTH)
    export_collection_glb("04_West_East_Stands", EXPORT_WE)
    export_collection_glb("06_Exterior_Plaza", EXPORT_PLAZA)
    export_collection_glb("00_Site_Context", EXPORT_SITE)
    print("PHASE B BUILD COMPLETE!")


if __name__ == "__main__":
    main()
