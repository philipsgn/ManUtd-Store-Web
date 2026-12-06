import bpy, os
from mathutils import Vector

col = bpy.data.collections.get("06_Exterior_Plaza")
assert col is not None, "Missing collection 06_Exterior_Plaza"

def world_bbox(objs):
    min_v = Vector((float('inf'), float('inf'), float('inf')))
    max_v = Vector((float('-inf'), float('-inf'), float('-inf')))
    for obj in objs:
        if obj.type != 'MESH' or obj.name.startswith('COL_'):
            continue
        for corner in obj.bound_box:
            wc = obj.matrix_world @ Vector(corner)
            min_v.x = min(min_v.x, wc.x)
            min_v.y = min(min_v.y, wc.y)
            min_v.z = min(min_v.z, wc.z)
            max_v.x = max(max_v.x, wc.x)
            max_v.y = max(max_v.y, wc.y)
            max_v.z = max(max_v.z, wc.z)
    return (max_v - min_v), min_v, max_v

def count_tris(collection):
    total = 0
    for obj in collection.objects:
        if obj.type == 'MESH' and not obj.name.startswith('COL_'):
            for poly in obj.data.polygons:
                total += max(1, len(poly.vertices) - 2)
    return total

dim, min_v, max_v = world_bbox(list(col.objects))
spec = (52.0, 90.0, 36.0)
print("=== BANG DO BOUNDING BOX 06_Exterior_Plaza (DO DUOC VS. SPEC) ===")
max_dev = 0.0
for axis, val, s in zip(('X', 'Y', 'Z'), (dim.x, dim.y, dim.z), spec):
    dev = abs(val - s) / s * 100.0
    max_dev = max(max_dev, dev)
    flag = " [LECH > 2%!]" if dev > 2.0 else " [OK]"
    print(f"- {axis}: {val:.3f}m vs {s:.3f}m ({dev:.2f}%){flag}")

tris = count_tris(col)
neg_scales = [o.name for o in col.objects if min(o.scale) < 0]
unapplied_scales = [o.name for o in col.objects if any(abs(s - 1.0) > 1e-4 for s in o.scale)]
required_nodes = [
    "East_Glass_Facade_Megastore",
    "Munich_Memorial_Clock_Tower",
    "East_Forecourt_Plaza",
    "Statues_Busby_Trinity",
    "COL_East_Plaza_Ground",
    "INT_munich_clock",
    "INT_statue_busby",
    "INT_statue_trinity",
    "SPAWN_megastore_ext",
    "SPAWN_east_plaza",
]
missing_nodes = [n for n in required_nodes if bpy.data.objects.get(n) is None]

print(f"- Bounds Min/Max: ({min_v.x:.3f}, {min_v.y:.3f}, {min_v.z:.3f}) -> ({max_v.x:.3f}, {max_v.y:.3f}, {max_v.z:.3f})")
print(f"- Total renderable triangles: {tris} (limit <= 150,000)")
print(f"- Negative scale objects: {neg_scales}")
print(f"- Unapplied scale objects: {unapplied_scales}")
print(f"- Missing required nodes: {missing_nodes}")
print(f"- Max spec deviation: {max_dev:.2f}%")

assert max_dev <= 2.0, f"BBox deviation {max_dev:.2f}% exceeds 2%!"
assert tris <= 150000, f"Triangle count {tris} exceeds 150,000!"
assert len(neg_scales) == 0, f"Negative scale objects: {neg_scales}"
assert len(missing_nodes) == 0, f"Missing nodes: {missing_nodes}"
print("VERIFY METRICS: PASS")

col_bounds = bpy.data.objects.get("COL_East_Plaza_Ground")
if col_bounds:
    col_bounds.hide_render = True

render_dir = r"c:\Users\TanPhat\Documents\DATA_ANALYST\manutd\blender\renders"
os.makedirs(render_dir, exist_ok=True)

scene = bpy.context.scene
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'

if not scene.world:
    w = bpy.data.worlds.new("OT_World")
    scene.world = w
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.55, 0.68, 0.85, 1.0)
    bg.inputs[1].default_value = 0.85

sun_obj = bpy.data.objects.get("_Verify_Sun")
if not sun_obj:
    sun_data = bpy.data.lights.new("_Verify_Sun", type='SUN')
    sun_data.energy = 3.2
    sun_data.angle = 0.08
    sun_obj = bpy.data.objects.new("_Verify_Sun", sun_data)
    # Sun angled from SE shining nicely across the East Plaza & Facade
    sun_obj.rotation_euler = (0.85, -0.35, -2.15)
    scene.collection.objects.link(sun_obj)

cam_data = bpy.data.cameras.new("_Verify_Cam_06")
cam_data.clip_start = 0.5
cam_data.clip_end = 1000.0
cam_obj = bpy.data.objects.new("_Verify_Cam_06", cam_data)
scene.collection.objects.link(cam_obj)
old_cam = scene.camera
scene.camera = cam_obj

views = [
    ("06_exterior_plaza_aerial.png", Vector((175.0, -78.0, 62.0)), Vector((102.0, -4.0, 14.0)), 30.0),
    ("06_exterior_plaza_eye_level.png", Vector((136.0, 6.0, 1.8)), Vector((90.0, 0.0, 14.0)), 26.0),
    ("06_exterior_plaza_closeup.png", Vector((114.0, -58.5, 7.5)), Vector((93.5, -39.5, 10.0)), 28.0),
]

for fname, loc, target, lens in views:
    cam_data.lens = lens
    cam_obj.location = loc
    direction = target - loc
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(render_dir, fname)
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {scene.render.filepath}")

scene.camera = old_cam
bpy.data.objects.remove(cam_obj, do_unlink=True)
bpy.data.cameras.remove(cam_data)
if sun_obj:
    sun_d = sun_obj.data
    bpy.data.objects.remove(sun_obj, do_unlink=True)
    bpy.data.lights.remove(sun_d)
