import bpy, os, time
from mathutils import Vector

def world_bbox(objs):
    bpy.context.view_layer.update()
    min_v = Vector((float('inf'), float('inf'), float('inf')))
    max_v = Vector((float('-inf'), float('-inf'), float('-inf')))
    for obj in objs:
        if obj.type != 'MESH' or obj.name.startswith('COL_'):
            continue
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            min_v.x = min(min_v.x, wc.x); min_v.y = min(min_v.y, wc.y); min_v.z = min(min_v.z, wc.z)
            max_v.x = max(max_v.x, wc.x); max_v.y = max(max_v.y, wc.y); max_v.z = max(max_v.z, wc.z)
    return (max_v - min_v), min_v, max_v

def count_tris(collection):
    total = 0
    for obj in collection.objects:
        if obj.type == 'MESH' and not obj.name.startswith('COL_'):
            for poly in obj.data.polygons:
                total += max(1, len(poly.vertices) - 2)
    return total

SPECS = [
    ("07_Munich_Memorial_Hall", (14.0, 12.0, 4.0), 35000, ["COL_Munich_Memorial", "SPAWN_munich_memorial", "INT_munich_shrine"]),
    ("08_Munich_Clock_Plaque",  ( 2.2,  0.5, 2.5),  8000, ["COL_Munich_Clock_Plaque", "INT_munich_clock_plaque"]),
    ("08_Munich_Roll_Plaque",   ( 2.6,  0.4, 2.0),  6000, ["COL_Munich_Roll_Plaque", "INT_munich_roll"]),
    ("08_Trophy_League",        ( 0.9,  0.9, 1.1), 15000, ["COL_Trophy_League", "INT_trophy_league"]),
    ("08_Trophy_UCL",           ( 0.9,  0.9, 1.1), 15000, ["COL_Trophy_UCL", "INT_trophy_ucl"]),
    ("08_Trophy_FACup",         ( 0.9,  0.9, 1.1), 15000, ["COL_Trophy_FACup", "INT_trophy_facup"]),
    ("08_Plaque_1878",          ( 1.8,  0.4, 2.2),  5000, ["COL_Plaque_1878", "INT_plaque_1878"]),
    ("08_Plaque_1902",          ( 1.8,  0.4, 2.2),  5000, ["COL_Plaque_1902", "INT_plaque_1902"]),
    ("08_Plaque_1910",          ( 1.8,  0.4, 2.2),  5000, ["COL_Plaque_1910", "INT_plaque_1910"]),
    ("08_Plaque_1968",          ( 1.8,  0.4, 2.2),  5000, ["COL_Plaque_1968", "INT_plaque_1968"]),
    ("08_Plaque_1999",          ( 1.8,  0.4, 2.2),  5000, ["COL_Plaque_1999", "INT_plaque_1999"]),
]

print("=== BANG DO BOUNDING BOX BATCH 5A MUNICH + TROPHIES + HISTORY (DO DUOC VS. SPEC) ===")
for cname, spec, tri_limit, req_nodes in SPECS:
    col = bpy.data.collections.get(cname)
    assert col is not None, f"Missing sub-collection {cname}"
    dim, min_v, max_v = world_bbox(list(col.objects))
    tris = count_tris(col)
    neg_scales = [o.name for o in col.objects if min(o.scale) < 0]
    unapplied_scales = [o.name for o in col.objects if any(abs(s - 1.0) > 1e-4 for s in o.scale)]
    missing_nodes = [n for n in req_nodes if bpy.data.objects.get(n) is None]

    max_dev = 0.0
    parts = []
    for axis, val, s in zip(('X', 'Y', 'Z'), (dim.x, dim.y, dim.z), spec):
        dev = abs(val - s) / s * 100.0
        max_dev = max(max_dev, dev)
        parts.append(f"{axis}:{val:.3f}/{s:.3f}({dev:.2f}%)")

    print(f"[{cname}] Bounds=({min_v.x:.3f},{min_v.y:.3f},{min_v.z:.3f})->({max_v.x:.3f},{max_v.y:.3f},{max_v.z:.3f}) | " + ", ".join(parts) + f" | tris={tris}/{tri_limit} | max_dev={max_dev:.2f}%")
    assert max_dev <= 2.0, f"{cname} BBox deviation {max_dev:.2f}% exceeds 2%!"
    assert tris <= tri_limit, f"{cname} tris {tris} exceeds {tri_limit}!"
    assert len(neg_scales) == 0, f"{cname} negative scales: {neg_scales}"
    assert len(unapplied_scales) == 0, f"{cname} unapplied scales: {unapplied_scales}"
    assert len(missing_nodes) == 0, f"{cname} missing nodes: {missing_nodes}"

    col_bound = bpy.data.objects.get(req_nodes[0])
    if col_bound:
        col_bound.hide_render = True

print("VERIFY METRICS BATCH 5A: PASS")

ext_names = [
    "00_Site_Context", "01_Pitch", "02_North_Stand", "03_South_Stand",
    "04_West_East_Stands", "05_Roof_Trusses", "06_Exterior_Plaza",
]
saved_hide = {}
for en in ext_names:
    ec = bpy.data.collections.get(en)
    if ec is not None:
        saved_hide[en] = ec.hide_render
        ec.hide_render = True

saved_light_hide = {}
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        saved_light_hide[o.name] = o.hide_render
        o.hide_render = True

render_dir = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\renders"
os.makedirs(render_dir, exist_ok=True)

scene = bpy.context.scene
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'

old_taa = None
if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
    old_taa = scene.eevee.taa_render_samples
    scene.eevee.taa_render_samples = 10

old_bg_color = None
old_bg_strength = None
if scene.world and scene.world.use_nodes:
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        old_bg_color = tuple(bg.inputs[0].default_value)
        old_bg_strength = bg.inputs[1].default_value
        bg.inputs[0].default_value = (0.16, 0.18, 0.24, 1.0)
        bg.inputs[1].default_value = 0.65

temp_lights = []
def add_tmp(lname, lloc, lenergy, lcolor):
    ld = bpy.data.lights.new(lname, type='POINT')
    ld.energy = lenergy; ld.color = lcolor; ld.use_shadow = False
    lo = bpy.data.objects.new(lname, ld); lo.location = lloc
    scene.collection.objects.link(lo)
    temp_lights.append(lo)
    return lo

fill_mm = add_tmp("_Tmp_MM_Fill", (59.0, -40.5, 3.2), 240.0, (1.0, 0.90, 0.74))
fill_pr = add_tmp("_Tmp_Props_Fill", (-6.0, -130.5, 3.2), 680.0, (1.0, 0.96, 0.90))
fill_hi = add_tmp("_Tmp_Hist_Fill", (4.5, -130.5, 3.4), 720.0, (1.0, 0.96, 0.90))

cam_data = bpy.data.cameras.new("_Verify_Cam_08B5A")
cam_data.clip_start = 0.1; cam_data.clip_end = 200.0
cam_obj = bpy.data.objects.new("_Verify_Cam_08B5A", cam_data)
scene.collection.objects.link(cam_obj)
old_cam = scene.camera
scene.camera = cam_obj

views = [
    ("08_batch5a_munich_memorial.png", Vector((55.8, -44.8, 1.85)), Vector((59.6, -34.2, 1.55)), 18.0, {"07_Munich_Memorial_Hall"}, [fill_mm]),
    ("08_batch5a_munich_plaques.png",  Vector((-20.0, -129.8, 1.35)), Vector((-20.0, -125.0, 1.15)), 26.0, {"08_Munich_Clock_Plaque", "08_Munich_Roll_Plaque"}, [fill_pr]),
    ("08_batch5a_trophies.png",        Vector((-10.5, -130.6, 1.25)), Vector((-10.5, -125.0, 0.62)), 24.0, {"08_Trophy_League", "08_Trophy_UCL", "08_Trophy_FACup"}, [fill_pr]),
    ("08_batch5a_history_plaques.png", Vector((3.5, -138.2, 1.48)),   Vector((4.0, -125.0, 1.12)), 21.0, {"08_Plaque_1878", "08_Plaque_1902", "08_Plaque_1910", "08_Plaque_1968", "08_Plaque_1999"}, [fill_hi]),
]

try:
    for fname, loc, target, lens, active_cols, active_fills in views:
        t0 = time.time()
        for o in bpy.data.objects:
            if o.type == 'LIGHT':
                o.hide_render = not any(c.name in active_cols for c in o.users_collection)
        for f in active_fills:
            f.hide_render = False
        cam_data.lens = lens
        cam_obj.location = loc
        direction = target - loc
        cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(render_dir, fname)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered: {scene.render.filepath} ({time.time() - t0:.1f}s)")
finally:
    if old_taa is not None and hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = old_taa
    for en, val in saved_hide.items():
        ec = bpy.data.collections.get(en)
        if ec is not None: ec.hide_render = val
    for ln, val in saved_light_hide.items():
        lo = bpy.data.objects.get(ln)
        if lo is not None: lo.hide_render = val
    if old_bg_color is not None and scene.world and scene.world.use_nodes:
        bg = scene.world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = old_bg_color
            bg.inputs[1].default_value = old_bg_strength
    scene.camera = old_cam
    for tl in temp_lights:
        ld = tl.data
        bpy.data.objects.remove(tl, do_unlink=True)
        if ld and ld.users == 0:
            bpy.data.lights.remove(ld)
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    if cam_data.users == 0:
        bpy.data.cameras.remove(cam_data)
