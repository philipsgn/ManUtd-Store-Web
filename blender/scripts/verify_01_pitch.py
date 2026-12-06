import bpy
import bmesh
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

pitch_col = bpy.data.collections.get("01_Pitch")
assert pitch_col is not None, "Missing collection 01_Pitch"

specs = [
    ("Pitch_Turf (X x Y)", [bpy.data.objects["Pitch_Turf"]], (105.0, 68.0, None)),
    ("Pitch_Runoff Outer (X x Y)", [bpy.data.objects["Pitch_Runoff"]], (115.0, 78.0, None)),
    ("Goal_West (Depth x Width x Height)", [bpy.data.objects["Goal_West"]], (2.12, 7.56, 2.56)),
    ("Goal_East (Depth x Width x Height)", [bpy.data.objects["Goal_East"]], (2.12, 7.56, 2.56)),
]

print("=== BANG DO BOUNDING BOX (DO DUOC VS. SPEC) ===")
max_dev = 0.0
for label, objs, spec in specs:
    dim, _, _ = world_bbox(objs)
    checks = []
    for axis, val, s in zip(('X', 'Y', 'Z'), (dim.x, dim.y, dim.z), spec):
        if s is not None:
            dev = abs(val - s) / s * 100.0
            max_dev = max(max_dev, dev)
            flag = " [LECH > 2%!]" if dev > 2.0 else " [OK]"
            checks.append(f"{axis}: {val:.3f}m vs {s:.3f}m ({dev:.2f}%){flag}")
    print(f"- {label}: " + " | ".join(checks))

col_dim, col_min, col_max = world_bbox(list(pitch_col.objects))
tris = count_tris(pitch_col)
neg_scales = [o.name for o in pitch_col.objects if min(o.scale) < 0]
print(f"- Collection 01_Pitch total bounds: {col_dim.x:.2f} x {col_dim.y:.2f} x {col_dim.z:.2f} m")
print(f"- Total renderable triangles: {tris} (limit <= 150,000)")
print(f"- Negative scale objects: {neg_scales}")
print(f"- Max spec deviation: {max_dev:.2f}%")
