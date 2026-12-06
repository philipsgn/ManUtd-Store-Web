import bpy

LAYER_OFFSETS_Z = [
    (["00_Site_Context", "01_Pitch", "06_Exterior_Plaza"], 0.0),
    (["07_Stadium_Interiors"], 32.0),
    (["02_North_Stand", "03_South_Stand", "04_West_East_Stands"], 68.0),
    (["05_Roof_Trusses"], 108.0),
]

def _collect_objs_recursive(col, seen):
    for obj in col.objects:
        if obj.name not in seen:
            seen.add(obj.name)
            yield obj
    for child in col.children:
        yield from _collect_objs_recursive(child, seen)

def set_exploded_view(enable=True):
    """Non-destructively offset stadium collection layers along +Z for 4-layer QA inspection."""
    for col_names, dz in LAYER_OFFSETS_Z:
        seen = set()
        for cname in col_names:
            col = bpy.data.collections.get(cname)
            if col is None:
                continue
            for obj in _collect_objs_recursive(col, seen):
                if enable:
                    if "_orig_z" not in obj:
                        obj["_orig_z"] = float(obj.location.z)
                    obj.location.z = obj["_orig_z"] + dz
                else:
                    if "_orig_z" in obj:
                        obj.location.z = float(obj["_orig_z"])
                        del obj["_orig_z"]
    bpy.context.view_layer.update()

if __name__ == "__main__":
    set_exploded_view(True)
