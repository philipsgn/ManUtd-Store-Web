import bpy, os, sys, time
from mathutils import Vector

SCRIPT_DIR = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\scripts"
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
from toggle_exploded_view import set_exploded_view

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
    ("08_Avatar_Visitor_175cm",     (0.60, 0.45, 1.75), 12000, ["COL_Visitor_175cm", "INT_avatar_eye"]),
    ("08_Dressing_Locker_Unit",     (0.90, 0.60, 2.10),  6000, ["COL_Locker_Unit", "INT_locker_unit"]),
    ("08_Dressing_Tactics_Table",   (2.00, 1.10, 0.85),  8000, ["COL_Tactics_Table", "INT_tactics_table_prop"]),
    ("08_Press_Podium",             (2.40, 0.90, 1.20),  8000, ["COL_Press_Podium", "INT_press_podium_prop"]),
    ("08_Press_Backdrop",           (4.50, 0.25, 2.60),  4000, ["COL_Press_Backdrop", "INT_press_backdrop"]),
    ("08_Megastore_Display_Scarf",  (0.80, 0.50, 1.40),  6000, ["COL_Display_Scarf", "INT_display_scarf"]),
    ("08_Megastore_Display_Jersey", (0.70, 0.50, 1.70), 10000, ["COL_Display_Jersey", "INT_display_jersey"]),
    ("08_Megastore_Display_Mug",    (0.50, 0.50, 1.10),  4000, ["COL_Display_Mug", "INT_display_mug"]),
]

print("=== BANG DO BOUNDING BOX BATCH 5B PROPS + AVATAR (DO DUOC VS. SPEC) ===")
for cname, spec, tri_limit, req_nodes in SPECS:
    col = bpy.data.collections.get(cname)
    assert col is not None, f"Missing sub-collection {cname}"
    dim, min_v, max_v = world_bbox(list(col.objects))
    tris = count_tris(col)
    neg_scales = [o.name for o in col.objects if min(o.scale) < 0]
    unapplied_scales = [o.name for o in col.objects if any(abs(s - 1.0) > 1e-4 for s in o.scale)]
    dup_names = [o.name for o in col.objects if ".00" in o.name]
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
    assert len(dup_names) == 0, f"{cname} duplicate .00x names: {dup_names}"
    assert len(missing_nodes) == 0, f"{cname} missing nodes: {missing_nodes}"

    col_bound = bpy.data.objects.get(req_nodes[0])
    if col_bound:
        col_bound.hide_render = True

print("VERIFY METRICS BATCH 5B: PASS")

ext_names = [
    "00_Site_Context", "01_Pitch", "02_North_Stand", "03_South_Stand",
    "04_West_East_Stands", "05_Roof_Trusses", "06_Exterior_Plaza", "07_Stadium_Interiors",
]
saved_col_hide = {}
for cn in ext_names + ["08_Heritage_Props"]:
    ec = bpy.data.collections.get(cn)
    if ec is not None:
        saved_col_hide[cn] = ec.hide_render

saved_light_hide = {}
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        saved_light_hide[o.name] = o.hide_render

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
        bg.inputs[0].default_value = (0.18, 0.21, 0.27, 1.0)
        bg.inputs[1].default_value = 0.72

temp_lights = []
def add_tmp(lname, lloc, lenergy, lcolor):
    ld = bpy.data.lights.new(lname, type='POINT')
    ld.energy = lenergy; ld.color = lcolor; ld.use_shadow = False
    lo = bpy.data.objects.new(lname, ld); lo.location = lloc
    scene.collection.objects.link(lo)
    temp_lights.append(lo)
    return lo

fill_av = add_tmp("_Tmp_B5B_Av", (-14.0, -135.5, 2.8), 380.0, (1.0, 0.96, 0.92))
fill_pr = add_tmp("_Tmp_B5B_Pr", (-3.0,  -135.8, 3.0), 420.0, (1.0, 0.96, 0.92))
fill_mg = add_tmp("_Tmp_B5B_Mg", (8.0,   -135.5, 2.6), 340.0, (1.0, 0.96, 0.92))

cam_data = bpy.data.cameras.new("_Verify_Cam_08B5B")
cam_data.clip_start = 0.1; cam_data.clip_end = 1200.0
cam_obj = bpy.data.objects.new("_Verify_Cam_08B5B", cam_data)
scene.collection.objects.link(cam_obj)
old_cam = scene.camera
scene.camera = cam_obj

prop_shots = [
    ("08_batch5b_avatar_dressing.png",   Vector((-14.0, -141.0, 1.55)), Vector((-14.0, -132.0, 0.95)), 22.0, {"08_Avatar_Visitor_175cm", "08_Dressing_Locker_Unit", "08_Dressing_Tactics_Table"}, [fill_av]),
    ("08_batch5b_press_set.png",         Vector((-2.8,  -138.2, 1.50)), Vector((-2.5,  -132.0, 1.15)), 24.0, {"08_Press_Podium", "08_Press_Backdrop"}, [fill_pr]),
    ("08_batch5b_megastore_displays.png",Vector((8.0,   -138.8, 1.25)), Vector((8.0,   -132.0, 0.78)), 22.0, {"08_Megastore_Display_Scarf", "08_Megastore_Display_Jersey", "08_Megastore_Display_Mug"}, [fill_mg]),
]

saved_sub08_hide = {}
c08_root = bpy.data.collections.get("08_Heritage_Props")
if c08_root:
    for sc in c08_root.children:
        saved_sub08_hide[sc.name] = sc.hide_render

try:
    # Render 3 Prop Shots cleanly isolated
    for en in ext_names:
        ec = bpy.data.collections.get(en)
        if ec: ec.hide_render = True
    if c08_root: c08_root.hide_render = False

    for fname, loc, target, lens, active_cols, active_fills in prop_shots:
        t0 = time.time()
        if c08_root:
            for sc in c08_root.children:
                sc.hide_render = (sc.name not in active_cols)
        for o in bpy.data.objects:
            if o.type == 'LIGHT':
                o.hide_render = not any(c.name in active_cols for c in o.users_collection)
        for f in active_fills:
            f.hide_render = False
        cam_data.lens = lens
        cam_obj.location = loc
        cam_obj.rotation_euler = (target - loc).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(render_dir, fname)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered: {scene.render.filepath} ({time.time() - t0:.1f}s)")

    # Render 4th Shot: Exploded 4-Layer Architectural Diagram (00..07 visible, 08 hidden, Sun active!)
    t0 = time.time()
    for en in ext_names:
        ec = bpy.data.collections.get(en)
        if ec: ec.hide_render = False
    if c08_root: c08_root.hide_render = True
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith("COL_"):
            o.hide_render = True
        if o.type == 'LIGHT':
            o.hide_render = not (o.name == "SUN_Overcast_Matchday")
    if scene.world and scene.world.use_nodes:
        bg = scene.world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.58, 0.64, 0.72, 1.0)
            bg.inputs[1].default_value = 1.05
    set_exploded_view(True)
    cam_data.lens = 28.0
    ex_loc = Vector((245.0, -255.0, 215.0))
    ex_tgt = Vector((0.0, 0.0, 52.0))
    cam_obj.location = ex_loc
    cam_obj.rotation_euler = (ex_tgt - ex_loc).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(render_dir, "08_batch5b_exploded_4layer.png")
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {scene.render.filepath} ({time.time() - t0:.1f}s)")
finally:
    set_exploded_view(False)
    for sn, val in saved_sub08_hide.items():
        sc = bpy.data.collections.get(sn)
        if sc is not None: sc.hide_render = val
    if old_taa is not None and hasattr(scene, "eevee"):
        scene.eevee.taa_render_samples = old_taa
    for cn, val in saved_col_hide.items():
        ec = bpy.data.collections.get(cn)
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
