import bpy, os, time
from mathutils import Vector

root_07 = bpy.data.collections.get("07_Stadium_Interiors")
assert root_07 is not None, "Missing collection 07_Stadium_Interiors"

def world_bbox(objs):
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
    ("07_OB_Van_Loading_Bay", (32.0, 18.0, 5.5), 60000, ["COL_OB_Van_Bay", "SPAWN_ob_van_bay", "INT_ob_truck_1"]),
    ("07_Pitch_Pump_Room",    (14.0, 10.0, 4.0), 35000, ["COL_Pitch_Pump_Room", "SPAWN_pump_room", "INT_pump_manifold"]),
    ("07_Basement_Substation",(20.0, 14.0, 4.5), 50000, ["COL_Basement_Substation", "SPAWN_substation", "INT_backup_generators"]),
]

print("=== BANG DO BOUNDING BOX 07_Stadium_Interiors BATCH 2B (DO DUOC VS. SPEC) ===")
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

print("VERIFY METRICS BATCH 2B: PASS")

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

b2b_cols = {"07_OB_Van_Loading_Bay", "07_Pitch_Pump_Room", "07_Basement_Substation"}
saved_light_hide = {}
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        if not any(c.name in b2b_cols for c in o.users_collection):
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
    scene.eevee.taa_render_samples = 14

old_bg_color = None
old_bg_strength = None
if scene.world and scene.world.use_nodes:
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        old_bg_color = tuple(bg.inputs[0].default_value)
        old_bg_strength = bg.inputs[1].default_value
        bg.inputs[0].default_value = (0.06, 0.06, 0.07, 1.0)
        bg.inputs[1].default_value = 0.25

temp_lights = []
for lname, lloc, lenergy, lcolor in (
    ("_Tmp_OB_W", (7.0, -49.5, 2.2), 340.0, (0.98, 0.99, 1.0)),
    ("_Tmp_OB_E", (22.0, -49.5, 2.2), 340.0, (0.98, 0.99, 1.0)),
    ("_Tmp_PP_C", (37.5, -49.0, 0.8), 260.0, (0.98, 0.99, 1.0)),
    ("_Tmp_SS_W", (49.0, -54.0, 1.1), 280.0, (0.98, 0.99, 1.0)),
    ("_Tmp_SS_E", (59.5, -54.0, 1.1), 280.0, (1.0, 0.97, 0.92)),
):
    ld = bpy.data.lights.new(lname, type='POINT')
    ld.energy = lenergy; ld.color = lcolor; ld.use_shadow = False
    lo = bpy.data.objects.new(lname, ld); lo.location = lloc
    scene.collection.objects.link(lo)
    temp_lights.append(lo)

cam_data = bpy.data.cameras.new("_Verify_Cam_07B2B")
cam_data.clip_start = 0.1; cam_data.clip_end = 200.0
cam_obj = bpy.data.objects.new("_Verify_Cam_07B2B", cam_data)
scene.collection.objects.link(cam_obj)
old_cam = scene.camera
scene.camera = cam_obj

views = [
    ("07_batch2b_ob_van_bay.png",  Vector((1.8, -46.2, 1.55)),  Vector((18.0, -57.8, -0.45)), 18.0),
    ("07_batch2b_pump_room.png",   Vector((31.2, -46.8, -0.25)),Vector((39.5, -51.8, -0.95)), 18.0),
    ("07_batch2b_substation.png",  Vector((54.2, -60.1, 0.55)), Vector((54.6, -51.5, -0.85)), 17.0),
]

try:
    for fname, loc, target, lens in views:
        t0 = time.time()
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
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    for lo in temp_lights:
        ld = lo.data
        bpy.data.objects.remove(lo, do_unlink=True)
        bpy.data.lights.remove(ld)
