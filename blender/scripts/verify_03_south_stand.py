import bpy
from mathutils import Vector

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

def count_tris(col):
    total = 0
    for obj in col.objects:
        if obj.type == 'MESH' and not obj.name.startswith('COL_'):
            for poly in obj.data.polygons:
                total += max(1, len(poly.vertices) - 2)
    return total

col = bpy.data.collections.get("03_South_Stand")
assert col is not None, "Missing collection 03_South_Stand"

dim, min_v, max_v = world_bbox(list(col.objects))
# Spec: X = 130.0m, Y = 27.175m (-39.825m front wall to -67.0m railway), Z = 29.80m (-0.30m ballast to +29.50m gantry top)
spec = (130.0, 27.175, 29.80)
print("=== BANG DO BOUNDING BOX 03_South_Stand (DO DUOC VS. SPEC) ===")
max_dev = 0.0
for axis, val, s in zip(('X', 'Y', 'Z'), (dim.x, dim.y, dim.z), spec):
    dev = abs(val - s) / s * 100.0
    max_dev = max(max_dev, dev)
    flag = " [LECH > 2%!]" if dev > 2.0 else " [OK]"
    print(f"- {axis}: {val:.3f}m vs {s:.3f}m ({dev:.2f}%){flag}")

tris = count_tris(col)
neg_scales = [o.name for o in col.objects if min(o.scale) < 0]
print(f"- Bounds Min/Max: ({min_v.x:.2f}, {min_v.y:.2f}, {min_v.z:.2f}) -> ({max_v.x:.2f}, {max_v.y:.2f}, {max_v.z:.2f})")
print(f"- Total renderable triangles: {tris} (limit <= 150,000)")
print(f"- Negative scale objects: {neg_scales}")
print(f"- Max spec deviation: {max_dev:.2f}%")
