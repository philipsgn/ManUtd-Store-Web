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
    ("07_Family_Lounge_Events",      (32.0, 18.0,  4.8),  70000, ["COL_Family_Lounge_Events", "SPAWN_family_lounge", "SPAWN_manchester_suite", "INT_manchester_bar"]),
    ("07_Concourse_Corridors",       (110.0, 4.2,  3.8), 150000, ["COL_Concourse_Corridors", "SPAWN_concourse_north", "SPAWN_vomitory_140", "INT_concession_kiosk"]),
    ("07_Concrete_Stairs_Circulation", (30.0, 16.0, 18.0), 75000, ["COL_Concrete_Stairs_Circulation", "SPAWN_stretford_upper", "SPAWN_concrete_stairs", "INT_statue_denis_law", "INT_ramp_block205"]),
]

print("=== BANG DO BOUNDING BOX 07_Stadium_Interiors BATCH 4B (DO DUOC VS. SPEC) ===")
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

print("VERIFY METRICS BATCH 4B: PASS")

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

b4b_cols = {"07_Family_Lounge_Events", "07_Concourse_Corridors", "07_Concrete_Stairs_Circulation"}
saved_light_hide = {}
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        if not any(c.name in b4b_cols for c in o.users_collection):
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
        bg.inputs[1].default_value = 0.55

temp_lights = []
for lname, lloc, lenergy, lcolor in (
    ("_Tmp_MS_C",  (-21.0, 65.0, 17.6), 360.0, (1.0, 0.92, 0.80)),
    ("_Tmp_FL_C",  (-37.0, 62.5, 17.6), 280.0, (1.0, 0.94, 0.86)),
    ("_Tmp_CC_C1", (-37.0, 46.1, 5.85), 220.0, (1.0, 0.96, 0.90)),
    ("_Tmp_CC_C2", (-29.0, 46.1, 5.85), 200.0, (1.0, 0.96, 0.90)),
    ("_Tmp_CS_C",  (-73.0, -5.0, 7.50), 420.0, (0.98, 0.98, 1.0)),
    ("_Tmp_DL_C",  (-72.0,  1.2, 13.4), 320.0, (1.0, 0.95, 0.86)),
):
    ld = bpy.data.lights.new(lname, type='POINT')
    ld.energy = lenergy; ld.color = lcolor; ld.use_shadow = False
    lo = bpy.data.objects.new(lname, ld); lo.location = lloc
    scene.collection.objects.link(lo)
    temp_lights.append(lo)

cam_data = bpy.data.cameras.new("_Verify_Cam_07B4B")
cam_data.clip_start = 0.1; cam_data.clip_end = 250.0
cam_obj = bpy.data.objects.new("_Verify_Cam_07B4B", cam_data)
scene.collection.objects.link(cam_obj)
old_cam = scene.camera
scene.camera = cam_obj

views = [
    ("07_batch4b_family_lounge.png",   Vector((-29.2, 57.1, 16.55)), Vector((-14.0, 66.8, 15.10)), 17.0),
    ("07_batch4b_concourse.png",       Vector((-42.5, 45.85, 4.90)), Vector((-28.0, 46.25, 4.85)), 18.0),
    ("07_batch4b_concrete_stairs.png", Vector((-69.5, -1.6,  5.20)), Vector((-87.5,  1.8,  8.40)), 17.0),
    ("07_batch4b_denis_law_upper.png", Vector((-63.3,  2.8, 12.15)), Vector((-78.2, -0.3, 11.65)), 20.0),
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
    for tl in temp_lights:
        ld = tl.data
        bpy.data.objects.remove(tl, do_unlink=True)
        if ld and ld.users == 0:
            bpy.data.lights.remove(ld)
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    if cam_data.users == 0:
        bpy.data.cameras.remove(cam_data)
