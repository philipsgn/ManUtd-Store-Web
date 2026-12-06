"""
Clean Rebuild v2 — Module M01: 01_Pitch (Pitch Center (0,0,0), 1:1m)
Builds 01_Pitch inside a fresh master scene with all 8 root Collections,
shared PBR material library, 19-stripe 105x68m FIFA pitch, goals, runoff apron,
SE drainage manifold, LED perimeter boards with clean tunnel cutouts,
Historical 1910 Central Brick Tunnel (MUNICH TUNNEL / PLAYERS' TUNNEL 1910),
2 Technical Dugouts (16 seats), and SW Players' Tunnel Retractable Collar (SEAM_SW_TUNNEL).

Saves: blender/scenes/old_trafford_v2_master.blend
Exports ONLY 01_Pitch -> public/models/stadium/01_pitch.glb (Draco, +Y Up)
"""

import math
import os
import bpy
from mathutils import Matrix, Vector

MASTER_BLEND = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scenes\old_trafford_v2_master.blend"
EXPORT_GLB = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\public\models\stadium\01_pitch.glb"


# ---------------------------------------------------------------------------
# FastMeshBuilder & Material Library
# ---------------------------------------------------------------------------

class FastMeshBuilder:
    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.mat_indices = []
        self.mat_slots = []
        self._mat_map = {}

    def _slot(self, mat):
        if mat is None:
            return 0
        if mat.name not in self._mat_map:
            self._mat_map[mat.name] = len(self.mat_slots)
            self.mat_slots.append(mat)
        return self._mat_map[mat.name]

    def add_quad(self, p0, p1, p2, p3, mat=None):
        slot = self._slot(mat)
        idx = len(self.verts)
        self.verts.extend([tuple(p0), tuple(p1), tuple(p2), tuple(p3)])
        self.faces.append((idx, idx + 1, idx + 2, idx + 3))
        self.mat_indices.append(slot)

    def add_poly(self, pts, mat=None):
        slot = self._slot(mat)
        idx = len(self.verts)
        self.verts.extend([tuple(p) for p in pts])
        self.faces.append(tuple(range(idx, idx + len(pts))))
        self.mat_indices.append(slot)

    def add_box(self, x0, x1, y0, y1, z0, z1, mat=None):
        slot = self._slot(mat)
        idx = len(self.verts)
        self.verts.extend([
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ])
        quads = [
            (0, 3, 2, 1), (4, 5, 6, 7),
            (0, 1, 5, 4), (1, 2, 6, 5),
            (2, 3, 7, 6), (3, 0, 4, 7),
        ]
        for q in quads:
            self.faces.append((idx + q[0], idx + q[1], idx + q[2], idx + q[3]))
            self.mat_indices.append(slot)

    def add_oriented_box(self, p_start, p_end, width, height, mat=None):
        """Extrudes a rectangular prism from p_start to p_end with horizontal width and vertical height."""
        ps = Vector(p_start)
        pe = Vector(p_end)
        d = pe - ps
        length = d.length
        if length < 1e-5:
            return
        fwd = d.normalized()
        up_ref = Vector((0, 0, 1)) if abs(fwd.z) < 0.99 else Vector((1, 0, 0))
        right = fwd.cross(up_ref).normalized() * (width * 0.5)
        up = right.cross(fwd).normalized() * (height * 0.5)

        pts = [
            ps - right - up, ps + right - up, ps + right + up, ps - right + up,
            pe - right - up, pe + right - up, pe + right + up, pe - right + up,
        ]
        slot = self._slot(mat)
        idx = len(self.verts)
        self.verts.extend([(p.x, p.y, p.z) for p in pts])
        quads = [
            (0, 3, 2, 1), (4, 5, 6, 7),
            (0, 1, 5, 4), (1, 2, 6, 5),
            (2, 3, 7, 6), (3, 0, 4, 7),
        ]
        for q in quads:
            self.faces.append((idx + q[0], idx + q[1], idx + q[2], idx + q[3]))
            self.mat_indices.append(slot)

    def add_cylinder(self, p_start, p_end, radius, segs=8, mat=None, cap_ends=True):
        ps = Vector(p_start)
        pe = Vector(p_end)
        d = pe - ps
        if d.length < 1e-5:
            return
        fwd = d.normalized()
        up_ref = Vector((0, 0, 1)) if abs(fwd.z) < 0.99 else Vector((1, 0, 0))
        u = fwd.cross(up_ref).normalized() * radius
        v = u.cross(fwd).normalized() * radius

        slot = self._slot(mat)
        ring0 = []
        ring1 = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            offset = u * math.cos(a) + v * math.sin(a)
            ring0.append(ps + offset)
            ring1.append(pe + offset)

        idx = len(self.verts)
        self.verts.extend([(p.x, p.y, p.z) for p in ring0])
        self.verts.extend([(p.x, p.y, p.z) for p in ring1])
        for i in range(segs):
            j = (i + 1) % segs
            self.faces.append((idx + i, idx + j, idx + segs + j, idx + segs + i))
            self.mat_indices.append(slot)
        if cap_ends:
            self.faces.append(tuple(range(idx + segs - 1, idx - 1, -1)))
            self.mat_indices.append(slot)
            self.faces.append(tuple(range(idx + segs, idx + 2 * segs)))
            self.mat_indices.append(slot)

    def build(self, col, smooth=False):
        mesh = bpy.data.meshes.new(self.name + "_Mesh")
        mesh.from_pydata(self.verts, [], self.faces)
        for mat in self.mat_slots:
            mesh.materials.append(mat)
        if self.faces and self.mat_slots:
            mesh.polygons.foreach_set("material_index", self.mat_indices)
        if smooth and self.faces:
            mesh.polygons.foreach_set("use_smooth", [True] * len(self.faces))
        mesh.update(calc_edges=True)
        obj = bpy.data.objects.new(self.name, mesh)
        col.objects.link(obj)
        return obj


def make_mat(name, color, roughness=0.7, metallic=0.0, emission=None, emission_strength=0.0, alpha=1.0):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = alpha
        if emission is not None and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 0.99:
        mat.blend_method = 'BLEND' if hasattr(mat, 'blend_method') else mat.blend_method
        if hasattr(mat, 'surface_render_method'):
            mat.surface_render_method = 'BLENDED'
    return mat


def add_3d_text(col, name, body, loc, rot_euler, size, extrude, mat, align_x='CENTER', align_y='CENTER', resolution_u=2):
    curve = bpy.data.curves.new(name + "_Curve", type='FONT')
    curve.body = body
    curve.size = size
    curve.extrude = extrude
    curve.align_x = align_x
    curve.align_y = align_y
    curve.resolution_u = resolution_u
    txt_obj = bpy.data.objects.new(name + "_TxtTmp", curve)
    col.objects.link(txt_obj)
    txt_obj.location = loc
    txt_obj.rotation_euler = rot_euler
    bpy.context.view_layer.update()

    # Context-free depsgraph conversion so it never depends on active_object or VIEW_3D
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = txt_obj.evaluated_get(depsgraph)
    mesh = bpy.data.meshes.new_from_object(eval_obj, preserve_all_data_layers=False, depsgraph=depsgraph)
    mesh.name = name + "_Mesh"
    if mat:
        mesh.materials.clear()
        mesh.materials.append(mat)
    mesh_obj = bpy.data.objects.new(name, mesh)
    mesh_obj.location = loc
    mesh_obj.rotation_euler = rot_euler
    mesh_obj.scale = (1.0, 1.0, 1.0)
    col.objects.link(mesh_obj)
    bpy.data.objects.remove(txt_obj, do_unlink=True)
    bpy.data.curves.remove(curve)
    return mesh_obj


def add_empty(col, name, loc, display_size=1.0):
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_type = 'PLAIN_AXES'
    emp.empty_display_size = display_size
    emp.location = loc
    col.objects.link(emp)
    return emp


# ---------------------------------------------------------------------------
# Reset Master Scene & Build Module M01 (01_Pitch)
# ---------------------------------------------------------------------------

def clear_scene():
    # Clean scene without wm.read_factory_settings so the live Blender MCP addon socket stays intact
    if bpy.ops.object.mode_set.poll():
        bpy.ops.object.mode_set(mode='OBJECT')
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh)
    for curve in list(bpy.data.curves):
        bpy.data.curves.remove(curve)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)
    for cam in list(bpy.data.cameras):
        bpy.data.cameras.remove(cam)
    for light in list(bpy.data.lights):
        bpy.data.lights.remove(light)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = 'BLENDER_EEVEE'
    return scene


def create_root_collections(scene):
    names = [
        "00_Site_Context",
        "01_Pitch",
        "02_North_Stand",
        "03_South_Stand",
        "04_West_East_Stands",
        "05_Roof_Trusses",
        "06_Exterior_Plaza",
        "07_Stadium_Interiors",
    ]
    cols = {}
    for n in names:
        c = bpy.data.collections.new(n)
        scene.collection.children.link(c)
        cols[n] = c
    return cols


def build_materials():
    return {
        "grass_dark": make_mat("MAT_Pitch_Grass_Dark", (0.085, 0.285, 0.085), roughness=0.88),
        "grass_light": make_mat("MAT_Pitch_Grass_Light", (0.125, 0.365, 0.115), roughness=0.86),
        "apron": make_mat("MAT_Pitch_Apron", (0.075, 0.235, 0.075), roughness=0.90),
        "line_white": make_mat("MAT_Pitch_Line_White", (0.94, 0.96, 0.93), roughness=0.62),
        "goal_post": make_mat("MAT_Goal_Post_White", (0.93, 0.93, 0.93), roughness=0.25, metallic=0.25),
        "goal_net": make_mat("MAT_Goal_Net", (0.90, 0.92, 0.92), roughness=0.80, alpha=0.35),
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


def build_pitch_turf_and_lines(col, mats):
    # 1. Exact 105.0 x 68.0 m Pitch Turf (19 stripes along X)
    turf = FastMeshBuilder("Pitch_Turf")
    n_stripes = 19
    dx = 105.0 / n_stripes
    for i in range(n_stripes):
        x0 = -52.5 + i * dx
        x1 = x0 + dx
        m = mats["grass_dark"] if i % 2 == 0 else mats["grass_light"]
        turf.add_quad((x0, -34.0, 0.0), (x1, -34.0, 0.0), (x1, 34.0, 0.0), (x0, 34.0, 0.0), m)
    turf.build(col)

    # 2. Crisp FIFA White Markings at Z = +0.008 m
    lines = FastMeshBuilder("Pitch_Lines")
    lz = 0.008
    w = 0.12
    wm = mats["line_white"]

    def rect_border(x0, x1, y0, y1):
        lines.add_quad((x0 - w * 0.5, y0 - w * 0.5, lz), (x1 + w * 0.5, y0 - w * 0.5, lz), (x1 + w * 0.5, y0 + w * 0.5, lz), (x0 - w * 0.5, y0 + w * 0.5, lz), wm)
        lines.add_quad((x0 - w * 0.5, y1 - w * 0.5, lz), (x1 + w * 0.5, y1 - w * 0.5, lz), (x1 + w * 0.5, y1 + w * 0.5, lz), (x0 - w * 0.5, y1 + w * 0.5, lz), wm)
        lines.add_quad((x0 - w * 0.5, y0 + w * 0.5, lz), (x0 + w * 0.5, y0 + w * 0.5, lz), (x0 + w * 0.5, y1 - w * 0.5, lz), (x0 - w * 0.5, y1 - w * 0.5, lz), wm)
        lines.add_quad((x1 - w * 0.5, y0 + w * 0.5, lz), (x1 + w * 0.5, y0 + w * 0.5, lz), (x1 + w * 0.5, y1 - w * 0.5, lz), (x1 - w * 0.5, y1 - w * 0.5, lz), wm)

    def arc_ring(cx, cy, r_in, r_out, a0, a1, segs):
        for i in range(segs):
            t0 = a0 + (a1 - a0) * i / segs
            t1 = a0 + (a1 - a0) * (i + 1) / segs
            p0 = (cx + r_in * math.cos(t0), cy + r_in * math.sin(t0), lz)
            p1 = (cx + r_out * math.cos(t0), cy + r_out * math.sin(t0), lz)
            p2 = (cx + r_out * math.cos(t1), cy + r_out * math.sin(t1), lz)
            p3 = (cx + r_in * math.cos(t1), cy + r_in * math.sin(t1), lz)
            lines.add_quad(p0, p1, p2, p3, wm)

    def disc(cx, cy, r, segs=16):
        pts = [(cx + r * math.cos(2.0 * math.pi * i / segs), cy + r * math.sin(2.0 * math.pi * i / segs), lz) for i in range(segs)]
        lines.add_poly(pts, wm)

    # Outer pitch border + Halfway line
    rect_border(-52.5, 52.5, -34.0, 34.0)
    lines.add_quad((-w * 0.5, -34.0, lz), (w * 0.5, -34.0, lz), (w * 0.5, 34.0, lz), (-w * 0.5, 34.0, lz), wm)
    arc_ring(0.0, 0.0, 9.15 - w * 0.5, 9.15 + w * 0.5, 0.0, 2.0 * math.pi, 48)
    disc(0.0, 0.0, 0.25, 14)

    # Penalty areas, 6-yard boxes, penalty spots & arcs
    for sign in (-1.0, 1.0):
        gx = sign * 52.5
        px16 = gx - sign * 16.5
        px6 = gx - sign * 5.5
        x_lo, x_hi = min(gx, px16), max(gx, px16)
        lines.add_quad((x_lo, -20.16 - w * 0.5, lz), (x_hi, -20.16 - w * 0.5, lz), (x_hi, -20.16 + w * 0.5, lz), (x_lo, -20.16 + w * 0.5, lz), wm)
        lines.add_quad((x_lo, 20.16 - w * 0.5, lz), (x_hi, 20.16 - w * 0.5, lz), (x_hi, 20.16 + w * 0.5, lz), (x_lo, 20.16 + w * 0.5, lz), wm)
        lines.add_quad((px16 - w * 0.5, -20.16, lz), (px16 + w * 0.5, -20.16, lz), (px16 + w * 0.5, 20.16, lz), (px16 - w * 0.5, 20.16, lz), wm)

        x6_lo, x6_hi = min(gx, px6), max(gx, px6)
        lines.add_quad((x6_lo, -9.16 - w * 0.5, lz), (x6_hi, -9.16 - w * 0.5, lz), (x6_hi, -9.16 + w * 0.5, lz), (x6_lo, -9.16 + w * 0.5, lz), wm)
        lines.add_quad((x6_lo, 9.16 - w * 0.5, lz), (x6_hi, 9.16 - w * 0.5, lz), (x6_hi, 9.16 + w * 0.5, lz), (x6_lo, 9.16 + w * 0.5, lz), wm)
        lines.add_quad((px6 - w * 0.5, -9.16, lz), (px6 + w * 0.5, -9.16, lz), (px6 + w * 0.5, 9.16, lz), (px6 - w * 0.5, 9.16, lz), wm)

        pspot_x = gx - sign * 11.0
        disc(pspot_x, 0.0, 0.22, 12)
        half_ang = math.acos(5.5 / 9.15)  # ~0.925 rad outside 16.5m box
        base_ang = 0.0 if sign < 0 else math.pi
        arc_ring(pspot_x, 0.0, 9.15 - w * 0.5, 9.15 + w * 0.5, base_ang - half_ang, base_ang + half_ang, 18)

    # 4 Corner Arcs
    arc_ring(-52.5, -34.0, 1.0 - w * 0.5, 1.0 + w * 0.5, 0.0, math.pi * 0.5, 8)
    arc_ring(52.5, -34.0, 1.0 - w * 0.5, 1.0 + w * 0.5, math.pi * 0.5, math.pi, 8)
    arc_ring(52.5, 34.0, 1.0 - w * 0.5, 1.0 + w * 0.5, math.pi, math.pi * 1.5, 8)
    arc_ring(-52.5, 34.0, 1.0 - w * 0.5, 1.0 + w * 0.5, math.pi * 1.5, math.pi * 2.0, 8)

    # 4 Corner Flags
    for cx in (-52.5, 52.5):
        for cy in (-34.0, 34.0):
            lines.add_cylinder((cx, cy, 0.0), (cx, cy, 1.52), 0.025, 6, wm)
            flag_dir = -1.0 if cx > 0 else 1.0
            lines.add_quad((cx, cy, 1.18), (cx + flag_dir * 0.38, cy, 1.24), (cx + flag_dir * 0.38, cy, 1.50), (cx, cy, 1.50), mats["red"])

    lines.build(col)


def build_goals(col, mats):
    for name, sign in (("Goal_West", -1.0), ("Goal_East", 1.0)):
        gb = FastMeshBuilder(name)
        gx = sign * 52.5
        bx = sign * 54.5
        post_y = 3.72  # 3.66 inner + 0.06 radius
        top_z = 2.50   # 2.44 clear height + 0.06 radius
        r = 0.06
        pm = mats["goal_post"]
        nm = mats["goal_net"]

        # Front posts & crossbar
        gb.add_cylinder((gx, -post_y, 0.0), (gx, -post_y, top_z), r, 8, pm)
        gb.add_cylinder((gx, post_y, 0.0), (gx, post_y, top_z), r, 8, pm)
        gb.add_cylinder((gx, -post_y - r, top_z), (gx, post_y + r, top_z), r, 8, pm)
        # Ground frame & stanchions
        gb.add_cylinder((gx, -post_y, 0.04), (bx, -post_y, 0.04), 0.035, 6, pm)
        gb.add_cylinder((gx, post_y, 0.04), (bx, post_y, 0.04), 0.035, 6, pm)
        gb.add_cylinder((bx, -post_y, 0.04), (bx, post_y, 0.04), 0.035, 6, pm)
        gb.add_cylinder((bx, -post_y, 0.04), (bx - sign * 0.25, -post_y, top_z), 0.03, 6, pm)
        gb.add_cylinder((bx, post_y, 0.04), (bx - sign * 0.25, post_y, top_z), 0.03, 6, pm)
        gb.add_cylinder((gx, -post_y, top_z), (bx - sign * 0.25, -post_y, top_z), 0.03, 6, pm)
        gb.add_cylinder((gx, post_y, top_z), (bx - sign * 0.25, post_y, top_z), 0.03, 6, pm)

        # Semi-transparent net panels (back, top, left, right)
        top_bx = bx - sign * 0.25
        gb.add_quad((bx, -post_y, 0.04), (bx, post_y, 0.04), (top_bx, post_y, top_z), (top_bx, -post_y, top_z), nm)
        gb.add_quad((gx, -post_y, top_z), (gx, post_y, top_z), (top_bx, post_y, top_z), (top_bx, -post_y, top_z), nm)
        gb.add_quad((gx, -post_y, 0.04), (bx, -post_y, 0.04), (top_bx, -post_y, top_z), (gx, -post_y, top_z), nm)
        gb.add_quad((gx, post_y, 0.04), (bx, post_y, 0.04), (top_bx, post_y, top_z), (gx, post_y, top_z), nm)

        gb.build(col, smooth=True)


def build_runoff_and_perimeter(col, mats):
    # 1. Perimeter Apron 117.0 x 80.0 m sloping cleanly from (52.5, 34.0, Z=0) to (58.5, 40.0, Z=-0.35)
    # Kept flat at Z=0.0 around SW Tunnel & 1910 Tunnel mouth so threshold transition is flush
    apron = FastMeshBuilder("Pitch_Runoff_Apron")
    am = mats["apron"]
    cm = mats["concrete_grey"]
    dm = mats["concrete_dark"]

    # 4 smooth trapezoidal outer strips around 105x68 pitch (outer corners at +/-58.5, +/-40.0, Z=-0.35)
    # North strip:
    apron.add_quad((-52.5, 34.0, 0.0), (52.5, 34.0, 0.0), (58.5, 40.0, -0.35), (-58.5, 40.0, -0.35), am)
    # West strip (stops symmetrically at Y=-36.50m for 45-degree SW tunnel chamfer):
    apron.add_quad((-58.5, -36.50, -0.15), (-52.5, -34.0, 0.0), (-52.5, 34.0, 0.0), (-58.5, 40.0, -0.35), am)
    # East strip:
    apron.add_quad((52.5, -34.0, 0.0), (58.5, -40.0, -0.35), (58.5, 40.0, -0.35), (52.5, 34.0, 0.0), am)
    # South strip split cleanly so SEAM_SW_TUNNEL (45-deg at (-56.40,-37.90)) opens symmetrically along chamfer (-58.5,-36.5)<->(-55.0,-40.0)
    # Segment A: Symmetrical green perimeter turf around SW corner flag up to 45-deg chamfer + hidden corner base under collar floor
    apron.add_poly([(-52.5, -34.0, 0.0), (-58.5, -36.50, -0.15), (-56.75, -38.25, -0.04)], am)
    apron.add_poly([(-52.5, -34.0, 0.0), (-56.75, -38.25, -0.04), (-55.00, -40.00, -0.15)], am)
    apron.add_poly([(-58.5, -36.50, -0.15), (-58.5, -40.00, -0.35), (-55.00, -40.00, -0.15)], am)
    # Segment B: Symmetrical SW Chamfer to West Dugout (-55.00..-13.0)
    apron.add_quad((-52.5, -34.0, 0.0), (-13.0, -34.0, 0.0), (-13.0, -40.0, -0.20), (-55.00, -40.0, -0.15), am)
    # Segment C: Dugouts & 1910 Tunnel paved forecourt (-13.0..+13.0), split cleanly around tunnel pit Y[-40.0..-36.8], X[-1.4..+1.4]
    apron.add_quad((-13.0, -34.0, 0.0), (13.0, -34.0, 0.0), (13.0, -36.8, -0.05), (-13.0, -36.8, -0.05), cm)
    apron.add_quad((-13.0, -36.8, -0.05), (-1.4, -36.8, -0.05), (-1.4, -40.0, -0.15), (-13.0, -40.0, -0.15), cm)
    apron.add_quad((1.4, -36.8, -0.05), (13.0, -36.8, -0.05), (13.0, -40.0, -0.15), (1.4, -40.0, -0.15), cm)
    # Segment D: East Dugout to SE Corner (+13.0..+52.5)
    apron.add_quad((13.0, -34.0, 0.0), (52.5, -34.0, 0.0), (58.5, -40.0, -0.35), (13.0, -40.0, -0.20), am)

    # Recessed perimeter drainage trench & stainless U-manifold inspection pipes along SE (ref_18)
    apron.add_box(16.0, 44.0, -37.6, -37.0, -0.24, -0.10, dm)
    apron.add_box(16.2, 43.8, -37.55, -37.05, -0.10, -0.07, mats["steel_brushed"])
    for mx in (22.0, 27.0, 32.0, 37.0):
        apron.add_cylinder((mx, -38.6, -0.22), (mx, -38.6, 0.65), 0.06, 6, mats["steel_brushed"])
        apron.add_cylinder((mx + 1.2, -38.6, -0.22), (mx + 1.2, -38.6, 0.65), 0.06, 6, mats["steel_brushed"])
        apron.add_cylinder((mx, -38.6, 0.65), (mx + 1.2, -38.6, 0.65), 0.06, 6, mats["steel_brushed"])
    apron.build(col)

    # 2. Stand Toe Wall & LED Perimeter Boards (seam locked cleanly at X=+/-58.5, Y=+/-40.0)
    perim = FastMeshBuilder("Pitch_Perimeter_Walls")
    led_r = mats["led_red"]
    led_w = mats["led_white"]
    sd = mats["steel_dark"]

    def add_board_run(x0, x1, y0, y1, z0=-0.35, z1=0.72):
        # Structural concrete toe base + thin glowing LED front fascia facing pitch
        perim.add_box(x0, x1, y0, y1, z0, z1, sd)

    # North boundary (full uninterrupted X[-58.5,+58.5], Y[+40.0,+40.35])
    add_board_run(-58.5, 58.5, 40.0, 40.35)
    perim.add_quad((-55.0, 39.98, 0.05), (55.0, 39.98, 0.05), (55.0, 39.98, 0.70), (-55.0, 39.98, 0.70), led_r)
    # White geometric accent ticks along North LED board (non-copyrighted architectural rhythm)
    for tx in range(-48, 52, 12):
        perim.add_quad((tx - 2.0, 39.97, 0.25), (tx + 2.0, 39.97, 0.25), (tx + 2.0, 39.97, 0.50), (tx - 2.0, 39.97, 0.50), led_w)

    # West boundary (symmetrical 3.5m SW corner chamfer stopping at Y=-36.50m)
    add_board_run(-58.85, -58.5, -36.50, 40.0)
    perim.add_quad((-58.48, -36.0, 0.05), (-58.48, 37.0, 0.05), (-58.48, 37.0, 0.70), (-58.48, -36.0, 0.70), led_r)

    # East boundary (X[+58.5,+58.85], Y[-40.0,+40.0])
    add_board_run(58.5, 58.85, -40.0, 40.0)
    perim.add_quad((58.48, 37.0, 0.05), (58.48, -37.0, 0.05), (58.48, -37.0, 0.70), (58.48, 37.0, 0.70), led_r)

    # South boundary split around symmetrical SW 45-deg chamfer (starts at X=-55.00m) and 1910+Dugouts (X[-13.0,+13.0])
    add_board_run(-55.00, -13.0, -40.35, -40.0)
    perim.add_quad((-14.0, -39.98, 0.05), (-54.5, -39.98, 0.05), (-54.5, -39.98, 0.70), (-14.0, -39.98, 0.70), led_r)
    add_board_run(13.0, 58.5, -40.35, -40.0)
    perim.add_quad((55.0, -39.98, 0.05), (14.0, -39.98, 0.05), (14.0, -39.98, 0.70), (55.0, -39.98, 0.70), led_r)

    perim.build(col)


def build_1910_central_tunnel(col, mats):
    """
    Historical 1910 Central Brick Arch Tunnel (ref_22 / ref_23) at (0, -39.5, 0):
    - Brick wing walls X = +/-1.40..+/-2.30, Y = -36.8..-40.2, Z = -0.35..+3.25
    - True semicircular vaulted brick arch (inner r=1.40m, springline Z=1.50m, crown Z=2.90m)
    - Dressed stone lintel plaque reading 'MUNICH TUNNEL / PLAYERS\' TUNNEL 1910'
    - Descending concrete steps Z=0.0..-1.20m + red tubular handrails + open black wrought-iron double gates
    """
    mb = FastMeshBuilder("Pitch_1910_Central_Tunnel")
    bm = mats["brick"]
    sm = mats["stone_plaque"]
    cm = mats["concrete_step"]
    dm = mats["concrete_dark"]
    sd = mats["steel_dark"]
    rm = mats["red"]

    # Flanking brick wing walls extending forward to Y=-36.8 with stepped retaining end
    mb.add_box(-2.30, -1.40, -40.20, -36.80, -0.35, 3.45, bm)
    mb.add_box(1.40, 2.30, -40.20, -36.80, -0.35, 3.45, bm)
    # Stone coping caps on top of wing walls
    mb.add_box(-2.38, -1.35, -40.25, -36.75, 3.45, 3.58, sm)
    mb.add_box(1.35, 2.38, -40.25, -36.75, 3.45, 3.58, sm)

    # Semicircular brick arch vault & spandrel wall above springline Z=1.25 up to 3.45 (crown Z=2.65m)
    n_arch = 12
    r_in = 1.40
    r_out = 1.66
    spring_z = 1.25
    y_front = -37.20
    y_back = -40.20
    for i in range(n_arch):
        a0 = math.pi * i / n_arch
        a1 = math.pi * (i + 1) / n_arch
        ix0, iz0 = -r_in * math.cos(a0), spring_z + r_in * math.sin(a0)
        ix1, iz1 = -r_in * math.cos(a1), spring_z + r_in * math.sin(a1)
        ox0, oz0 = -r_out * math.cos(a0), spring_z + r_out * math.sin(a0)
        ox1, oz1 = -r_out * math.cos(a1), spring_z + r_out * math.sin(a1)

        # Arch vault soffit & front face & spandrel fill to Z=3.45
        mb.add_quad((ix0, y_front, iz0), (ix1, y_front, iz1), (ix1, y_back, iz1), (ix0, y_back, iz0), bm)
        mb.add_quad((ix0, y_front, iz0), (ox0, y_front, oz0), (ox1, y_front, oz1), (ix1, y_front, iz1), bm)
        # Spandrel brick infill from r_out up to Z=3.45
        mb.add_quad((ox0, y_front, oz0), (max(-1.40, min(1.40, ox0)), y_front, 3.45),
                    (max(-1.40, min(1.40, ox1)), y_front, 3.45), (ox1, y_front, oz1), bm)
    # Stone spandrel top parapet wall
    mb.add_box(-1.40, 1.40, y_back, y_front, 3.45, 3.58, sm)

    # Dressed stone plaque frame cleanly ABOVE arch crown (Z = 2.75..3.28)
    mb.add_box(-0.95, 0.95, y_front - 0.14, y_front + 0.08, 2.75, 3.28, sm)

    # Descending steps inside central tunnel (Y = -36.8..-40.2, Z = 0.0..-1.20)
    n_steps = 6
    for s in range(n_steps):
        sy1 = -36.80 - s * 0.52
        sy0 = sy1 - 0.52
        sz1 = -s * 0.20
        sz0 = sz1 - 0.25
        mb.add_box(-1.40, 1.40, sy0, sy1, sz0, sz1, cm)

    # Dark back vestibule side walls at SEAM_1910_CENTRAL_TUNNEL (leaves clear opening at Y=-40.2)
    mb.add_box(-1.40, 1.40, y_back, y_front, -1.30, -1.20, dm)

    # Red tubular steel handrails flanking tunnel entry & steps (ref_23)
    for sx in (-2.42, 2.42):
        mb.add_cylinder((sx, -35.80, -0.15), (sx, -35.80, 0.92), 0.04, 6, rm)
        mb.add_cylinder((sx, -35.80, 0.92), (sx, -38.80, 2.05), 0.04, 6, rm)
        mb.add_cylinder((sx, -38.80, 0.90), (sx, -38.80, 2.05), 0.04, 6, rm)
    for sx in (-1.34, 1.34):
        mb.add_cylinder((sx, -36.90, 0.85), (sx, -39.90, 0.05), 0.03, 6, rm)

    # Open black wrought-iron double gates folded back slightly inside vault
    for side in (-1.0, 1.0):
        hx = side * 1.32
        hy = -37.85
        # Gate swung open inward ~65 degrees
        end_x = hx - side * 0.45
        end_y = hy - 1.05
        mb.add_cylinder((hx, hy, -0.30), (hx, hy, 2.05), 0.035, 6, sd)
        mb.add_cylinder((end_x, end_y, -0.30), (end_x, end_y, 2.05), 0.03, 6, sd)
        mb.add_oriented_box((hx, hy, 0.15), (end_x, end_y, 0.15), 0.03, 0.05, sd)
        mb.add_oriented_box((hx, hy, 1.85), (end_x, end_y, 1.85), 0.03, 0.05, sd)
        for p in (0.25, 0.5, 0.75):
            bx = hx + (end_x - hx) * p
            by = hy + (end_y - hy) * p
            mb.add_cylinder((bx, by, 0.15), (bx, by, 2.02), 0.015, 5, sd)

    mb.build(col)

    # Stone tablet wording (non-copyrighted architectural title per ref_23)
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


def build_dugouts(col, mats):
    """2 Technical Dugouts flanking 1910 Tunnel: X[-12.5,-2.5] and X[+2.5,+12.5], Y[-36.5..-39.5]."""
    bm = mats["brick"]
    dm = mats["concrete_dark"]
    sd = mats["steel_dark"]
    rm = mats["red"]
    gm = mats["plexiglass"]

    for name, x_min, x_max in (("Dugout_West", -12.5, -2.5), ("Dugout_East", 2.5, 12.5)):
        db = FastMeshBuilder(name)
        y_front = -36.50
        y_back = -39.50
        z_floor = -0.22

        # Floor slab & low red-brick back + end retaining walls (ref_07 / ref_23)
        db.add_box(x_min, x_max, y_back, y_front, z_floor - 0.15, z_floor, dm)
        db.add_box(x_min, x_max, y_back - 0.25, y_back, z_floor, 0.85, bm)
        db.add_box(x_min, x_min + 0.28, y_back, y_front, z_floor, 0.85, bm)
        db.add_box(x_max - 0.28, x_max, y_back, y_front, z_floor, 0.85, bm)

        # 8 Red Sport Bucket Seats inside each dugout (placed cleanly inside X[x_min+0.7, x_max-0.7])
        inner_span = (x_max - x_min) - 1.4
        for i in range(8):
            sx = x_min + 0.7 + (i + 0.5) * (inner_span / 8.0)
            # Pedestal, seat cushion, reclined backrest, headrest
            db.add_box(sx - 0.16, sx + 0.16, -38.90, -38.55, z_floor, z_floor + 0.28, sd)
            db.add_box(sx - 0.28, sx + 0.28, -39.00, -38.45, z_floor + 0.28, z_floor + 0.42, rm)
            db.add_box(sx - 0.27, sx + 0.27, -39.15, -38.96, z_floor + 0.42, z_floor + 1.08, rm)
            db.add_box(sx - 0.19, sx + 0.19, -39.12, -38.94, z_floor + 1.08, z_floor + 1.24, rm)

        # Curved dark-steel canopy ribs + translucent plexiglass roof & upper rear panel
        n_ribs = 5
        rib_xs = [x_min + 0.14 + (x_max - x_min - 0.28) * k / (n_ribs - 1) for k in range(n_ribs)]
        arc_pts = [
            (y_back - 0.05, 0.85),
            (y_back - 0.05, 1.55),
            (y_back + 0.35, 1.98),
            (y_back + 1.20, 2.18),
            (y_front - 0.15, 2.15),
        ]
        for rx in rib_xs:
            for p_idx in range(len(arc_pts) - 1):
                y0, z0 = arc_pts[p_idx]
                y1, z1 = arc_pts[p_idx + 1]
                db.add_oriented_box((rx, y0, z0), (rx, y1, z1), 0.07, 0.07, sd)
        # Longitudinal front header & back purlins + curved plexiglass skin
        for p_idx in range(len(arc_pts) - 1):
            y0, z0 = arc_pts[p_idx]
            y1, z1 = arc_pts[p_idx + 1]
            db.add_quad((x_min + 0.14, y0, z0), (x_max - 0.14, y0, z0), (x_max - 0.14, y1, z1), (x_min + 0.14, y1, z1), gm)
        db.add_cylinder((x_min + 0.14, y_front - 0.15, 2.15), (x_max - 0.14, y_front - 0.15, 2.15), 0.045, 6, rm)
        # End glazing caps
        db.add_quad((x_min + 0.16, y_back, 0.85), (x_min + 0.16, y_front - 0.15, 0.85),
                    (x_min + 0.16, y_front - 0.15, 2.15), (x_min + 0.16, y_back + 0.35, 1.98), gm)
        db.add_quad((x_max - 0.16, y_back, 0.85), (x_max - 0.16, y_front - 0.15, 0.85),
                    (x_max - 0.16, y_front - 0.15, 2.15), (x_max - 0.16, y_back + 0.35, 1.98), gm)

        db.build(col)


def build_sw_tunnel_collar(col, mats):
    """
    SEAM_SW_TUNNEL rotated -45 deg around +Z so forward exit axis points NE (+0.7071, +0.7071)
    toward Pitch Center (0,0,0), centered at (-56.40, -37.90, 0.0) across the symmetrical
    3.5m South/West corner chamfer.
    Local dimensions: X[-2.25,+2.25] (4.50m wide) x Y[-3.50,0.0] (3.50m deep) x Z[0.0,3.20] (3.20m high).
    Scissor X-struts sit strictly flush at local X=+/-2.06 inside accordion side walls behind
    0.38m steel front jambs (0% silhouette encroachment into the 3.74m clear central walkway).
    """
    sb = FastMeshBuilder("Pitch_SW_Tunnel_Collar")
    rm = mats["red"]
    rv = mats["red_vinyl"]
    sd = mats["steel_dark"]
    cm = mats["concrete_step"]
    gt = mats["gold_trim"]
    wm = mats["led_white"]

    x0, x1 = -2.25, 2.25
    xi0, xi1 = -1.87, 1.87  # 0.38m front portal jambs -> 3.74m clear doorway
    y_front = 0.00
    y_back = -3.50
    z_floor = 0.00
    z_in_top = 2.65
    z_out_top = 3.20

    # Clean flat tunnel floor quad at local Z=0.00 (Y[-3.50, 0.0]; apron sits <= -0.02m below)
    sb.add_quad((x0, y_back, z_floor), (x1, y_back, z_floor), (x1, y_front, z_floor), (x0, y_front, z_floor), cm)

    # Front rigid steel portal box arch (local Y = -0.35 .. 0.00)
    sb.add_box(x0, xi0, -0.35, y_front, z_floor, z_out_top, rm)
    sb.add_box(xi1, x1, -0.35, y_front, z_floor, z_out_top, rm)
    sb.add_box(xi0, xi1, -0.35, y_front, z_in_top, z_out_top, rm)

    # Neutral geometric corner shield diamond accents (replacing copyrighted crest/Adidas per Rule 4)
    for sx in (x0 + 0.19, x1 - 0.19):
        sz = 2.95
        sb.add_quad((sx - 0.10, y_front + 0.01, sz), (sx, y_front + 0.01, sz - 0.12),
                    (sx + 0.10, y_front + 0.01, sz), (sx, y_front + 0.01, sz + 0.12), gt)
        sb.add_quad((sx - 0.09, y_front + 0.01, 2.05), (sx + 0.09, y_front + 0.01, 2.05),
                    (sx + 0.09, y_front + 0.01, 2.22), (sx - 0.09, y_front + 0.01, 2.22), wm)

    # Pleated red vinyl accordion tunnel roof & walls (4 bays from local Y=-0.35 back to -3.50)
    n_bays = 4
    bay_len = (abs(y_back - (-0.35))) / n_bays
    for b in range(n_bays):
        yb0 = -0.35 - b * bay_len
        yb_mid = yb0 - bay_len * 0.5
        yb1 = yb0 - bay_len
        sb.add_quad((x0 + 0.05, yb0, z_floor), (x0 + 0.05, yb_mid, z_floor), (x0 + 0.15, yb_mid, z_in_top + 0.08), (x0 + 0.05, yb0, z_in_top), rv)
        sb.add_quad((x0 + 0.15, yb_mid, z_floor), (x0 + 0.05, yb1, z_floor), (x0 + 0.05, yb1, z_in_top), (x0 + 0.15, yb_mid, z_in_top + 0.08), rv)
        sb.add_quad((x1 - 0.05, yb0, z_floor), (x1 - 0.05, yb_mid, z_floor), (x1 - 0.15, yb_mid, z_in_top + 0.08), (x1 - 0.05, yb0, z_in_top), rv)
        sb.add_quad((x1 - 0.15, yb_mid, z_floor), (x1 - 0.05, yb1, z_floor), (x1 - 0.05, yb1, z_in_top), (x1 - 0.15, yb_mid, z_in_top + 0.08), rv)
        sb.add_quad((x0 + 0.05, yb0, z_in_top), (x1 - 0.05, yb0, z_in_top), (x1 - 0.15, yb_mid, z_in_top + 0.12), (x0 + 0.15, yb_mid, z_in_top + 0.12), rv)
        sb.add_quad((x0 + 0.15, yb_mid, z_in_top + 0.12), (x1 - 0.15, yb_mid, z_in_top + 0.12), (x1 - 0.05, yb1, z_in_top), (x0 + 0.05, yb1, z_in_top), rv)
        # Thin black scissor X-frame embedded flush against left/right accordion walls (X=+/-2.06, behind +/-1.87 jambs)
        for sx in (-2.06, 2.06):
            sb.add_oriented_box((sx, yb0 - 0.02, 0.25), (sx, yb1 + 0.02, 2.35), 0.025, 0.025, sd)
            sb.add_oriented_box((sx, yb0 - 0.02, 2.35), (sx, yb1 + 0.02, 0.25), 0.025, 0.025, sd)

    sw_obj = sb.build(col)
    sw_obj.location = (-56.40, -37.90, 0.0)
    sw_obj.rotation_euler = (0.0, 0.0, -math.pi * 0.25)  # -45 deg -> local +Y points NE toward (0,0,0)
    sw_obj.scale = (1.0, 1.0, 1.0)

    # Architectural wording MANCHESTER UNITED flush on 45-deg rotated portal fascia facing NE toward pitch center
    k45 = math.sqrt(0.5)
    add_3d_text(
        col,
        "Text_SW_Tunnel_Header",
        "MANCHESTER UNITED",
        (-56.40 + 0.015 * k45, -37.90 + 0.015 * k45, 2.92),
        (math.pi * 0.5, 0.0, 3.0 * math.pi * 0.25),
        size=0.27,
        extrude=0.015,
        mat=mats["led_white"],
    )


def build_colliders_and_markers(col, mats):
    # Ground collider matching pitch Z=0.00 + runoff perimeter + 45-deg SW tunnel dock (hidden in render)
    cb = FastMeshBuilder("COL_Pitch_Ground")
    m = mats["concrete_dark"]
    cb.add_box(-52.5, 52.5, -34.0, 34.0, -0.45, 0.00, m)
    cb.add_quad((-52.5, 34.0, 0.0), (52.5, 34.0, 0.0), (58.5, 40.0, -0.35), (-58.5, 40.0, -0.35), m)
    cb.add_quad((-58.5, -36.50, -0.15), (-52.5, -34.0, 0.0), (-52.5, 34.0, 0.0), (-58.5, 40.0, -0.35), m)
    cb.add_quad((52.5, -34.0, 0.0), (58.5, -40.0, -0.35), (58.5, 40.0, -0.35), (52.5, 34.0, 0.0), m)
    cb.add_poly([(-52.5, -34.0, 0.0), (-58.5, -36.50, -0.15), (-56.75, -38.25, -0.04)], m)
    cb.add_poly([(-52.5, -34.0, 0.0), (-56.75, -38.25, -0.04), (-55.00, -40.00, -0.15)], m)
    cb.add_quad((-52.5, -34.0, 0.0), (52.5, -34.0, 0.0), (58.5, -40.0, -0.35), (-55.00, -40.00, -0.15), m)
    # Continuous 45-deg tunnel floor slab collider from front (-56.40,-37.90) back to SEAM_SW_TUNNEL (-58.88,-40.38)
    cb.add_oriented_box((-56.20, -37.70, -0.22), (-59.05, -40.55, -0.22), 4.50, 0.44, m)
    col_obj = cb.build(col)
    col_obj.display_type = 'WIRE'
    col_obj.hide_render = True

    add_empty(col, "SPAWN_pitch_center", (0.0, -10.0, 0.0), 1.5)
    add_empty(col, "INT_sw_tunnel", (-56.40, -37.90, 0.0), 1.2)
    add_empty(col, "INT_1910_tunnel", (0.0, -39.5, 0.0), 1.2)


def main():
    scene = clear_scene()
    cols = create_root_collections(scene)
    c01 = cols["01_Pitch"]
    mats = build_materials()

    build_pitch_turf_and_lines(c01, mats)
    build_goals(c01, mats)
    build_runoff_and_perimeter(c01, mats)
    build_1910_central_tunnel(c01, mats)
    build_dugouts(c01, mats)
    build_sw_tunnel_collar(c01, mats)
    build_colliders_and_markers(c01, mats)

    os.makedirs(os.path.dirname(MASTER_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=MASTER_BLEND)

    os.makedirs(os.path.dirname(EXPORT_GLB), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=EXPORT_GLB,
        export_format='GLB',
        collection='01_Pitch',
        export_yup=True,
        export_apply=True,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
    )
    size_kb = os.path.getsize(EXPORT_GLB) / 1024.0
    print(f"M01 BUILD DONE -> Master: {MASTER_BLEND} | Exported: {EXPORT_GLB} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
