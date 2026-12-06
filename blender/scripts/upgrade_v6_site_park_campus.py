"""
Batch 4 (Đợt 4) — Expand `00_Site_Context` with surrounding Campus Park, Pedestrian Walkways,
Low-Poly Tree Groves, Benches & Perimeter Lamp Posts without modifying the locked v5 master.

Opens:  blender/scenes/old_trafford_v5_final_master.blend (read-only)
Saves:  blender/scenes/old_trafford_v6_park_campus.blend
Exports: public/models/stadium/00_site_context.glb (Draco level 8, +Y Up, <= 92 KB)
"""

import os
import bpy
import bmesh
import math
import mathutils

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MASTER_BLEND = os.path.join(ROOT, "blender", "scenes", "old_trafford_v5_final_master.blend")
OUT_BLEND = os.path.join(ROOT, "blender", "scenes", "old_trafford_v6_park_campus.blend")
OUT_GLB = os.path.join(ROOT, "public", "models", "stadium", "00_site_context.glb")


def get_or_create_mat(name, base_color, roughness=0.88, metallic=0.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def add_box(bm, x0, x1, y0, y1, z0, z1, mat_idx=0):
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    cz = (z0 + z1) * 0.5
    sx = abs(x1 - x0)
    sy = abs(y1 - y0)
    sz = abs(z1 - z0)
    mat = mathutils.Matrix.Translation((cx, cy, cz)) @ mathutils.Matrix.Diagonal((sx, sy, sz, 1.0))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=mat)
    verts = ret["verts"]
    for f in bm.faces:
        if all(v in verts for v in f.verts):
            f.material_index = mat_idx


def link_obj_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def main():
    bpy.ops.wm.open_mainfile(filepath=MASTER_BLEND)
    col = bpy.data.collections.get("00_Site_Context")
    if col is None:
        raise RuntimeError("Missing 00_Site_Context collection in master blend!")

    # Clean any prior Park_* objects in case of re-run
    for obj in list(col.objects):
        if obj.name.startswith("Park_") or obj.name == "COL_Park_Ground":
            bpy.data.objects.remove(obj, do_unlink=True)

    mat_lawn = get_or_create_mat("MAT_Park_Lawn", (0.075, 0.27, 0.105), roughness=0.90)
    mat_walk = get_or_create_mat("MAT_Park_Walkway", (0.34, 0.32, 0.29), roughness=0.86)
    mat_trunk = get_or_create_mat("MAT_Tree_Trunk", (0.19, 0.11, 0.06), roughness=0.92)
    mat_leaf_a = get_or_create_mat("MAT_Tree_Foliage_A", (0.055, 0.24, 0.085), roughness=0.88)
    mat_leaf_b = get_or_create_mat("MAT_Tree_Foliage_B", (0.095, 0.31, 0.11), roughness=0.88)
    mat_bench = get_or_create_mat("MAT_Park_Bench", (0.28, 0.16, 0.08), roughness=0.80)
    mat_lamp = get_or_create_mat("MAT_Park_Lamp_Post", (0.12, 0.14, 0.17), roughness=0.40, metallic=0.75)

    # 1. Park Lawns & Landscaped Campus Strips (batched single mesh)
    bm_lawns = bmesh.new()
    lawn_rects = [
        # West Wharfside Park (west of Stretford End & Jimmy Murphy Plaza)
        (-136.0, -99.5, -58.0, 82.0, -0.05, 0.09),
        # South Campus Railway Parkland (south of railway fence Y=-67.7)
        (-136.0, 158.0, -108.0, -69.5, -0.05, 0.09),
        # East Boulevard Verge & Fan Approach Park (east of East Plaza X=140)
        (141.5, 168.0, -68.0, 84.0, -0.05, 0.09),
        # North-West Canal Park Pocket
        (-136.0, -108.5, 82.0, 118.0, -0.05, 0.09),
        # North-East Canal Promenade Verge
        (139.0, 168.0, 84.0, 118.0, -0.05, 0.09),
    ]
    for x0, x1, y0, y1, z0, z1 in lawn_rects:
        add_box(bm_lawns, x0, x1, y0, y1, z0, z1, mat_idx=0)

    # 2. Campus Pedestrian Park Walkways (proud Z=0.07..0.13)
    walk_rects = [
        # West Park Spine + cross path to Jimmy Murphy Plaza
        (-118.0, -113.5, -56.0, 80.0, 0.07, 0.13),
        (-113.5, -98.0, -3.0, 3.0, 0.07, 0.13),
        (-113.5, -98.0, 32.0, 36.5, 0.07, 0.13),
        # South Park Boulevard Path + connector toward West & East approaches
        (-132.0, 154.0, -88.0, -83.5, 0.07, 0.13),
        (-118.0, -113.5, -83.5, -56.0, 0.07, 0.13),
        (147.0, 151.5, -83.5, 82.0, 0.07, 0.13),
        # East Park Promenade Connector to East Forecourt Plaza
        (140.0, 147.0, -3.5, 3.5, 0.07, 0.13),
        # North-West & North-East Canal Towpaths
        (-132.0, -108.0, 108.0, 112.5, 0.07, 0.13),
        (139.0, 162.0, 108.0, 112.5, 0.07, 0.13),
    ]
    for x0, x1, y0, y1, z0, z1 in walk_rects:
        add_box(bm_lawns, x0, x1, y0, y1, z0, z1, mat_idx=1)

    mesh_ground = bpy.data.meshes.new("Park_Campus_Ground_Mesh")
    bm_lawns.to_mesh(mesh_ground)
    bm_lawns.free()
    obj_ground = bpy.data.objects.new("Park_Lawns_And_Walkways", mesh_ground)
    obj_ground.data.materials.append(mat_lawn)
    obj_ground.data.materials.append(mat_walk)
    link_obj_to_collection(obj_ground, col)

    # 3. Park Ground Collider for walkable exterior lawns
    bm_col = bmesh.new()
    add_box(bm_col, -136.0, 168.0, -108.0, 120.0, -0.50, 0.10, 0)
    mesh_col = bpy.data.meshes.new("COL_Park_Ground_Mesh")
    bm_col.to_mesh(mesh_col)
    bm_col.free()
    obj_col = bpy.data.objects.new("COL_Park_Ground", mesh_col)
    obj_col.display_type = "WIRE"
    link_obj_to_collection(obj_col, col)

    # 4. Low-Poly Stylized Park Trees (2 batched meshes: Trunks + Dual-Shade Canopies)
    tree_spots = [
        # West Wharfside Park grove (X ~ -125, -105)
        *[(-126.0, y, 1.05 + (i % 3) * 0.12) for i, y in enumerate(range(-50, 82, 16))],
        *[(-105.5, y, 0.95 + (i % 2) * 0.15) for i, y in enumerate(range(-46, 76, 18))],
        # South Campus Park tree avenue (Y ~ -76, -96)
        *[(x, -76.0, 1.0 + (i % 3) * 0.10) for i, x in enumerate(range(-124, 152, 22))],
        *[(x, -96.5, 1.08 + (i % 2) * 0.12) for i, x in enumerate(range(-114, 148, 24))],
        # East Boulevard approach trees (X ~ 158)
        *[(158.0, y, 1.02 + (i % 3) * 0.10) for i, y in enumerate(range(-52, 84, 17))],
        # East Forecourt perimeter planters (edge trees outside main walkway X=138.8)
        (138.8, -32.0, 0.90), (138.8, -18.0, 0.92), (138.8, 18.0, 0.92), (138.8, 32.0, 0.90),
        # North-West & North-East canal-side trees
        (-124.0, 96.0, 1.05), (-115.0, 100.0, 0.95), (-128.0, 114.5, 1.00),
        (146.0, 96.0, 1.05), (156.0, 100.0, 0.98), (150.0, 114.5, 1.02),
    ]

    bm_trees = bmesh.new()
    for idx, (tx, ty, sc) in enumerate(tree_spots):
        trunk_h = 3.6 * sc
        trunk_mat = mathutils.Matrix.Translation((tx, ty, 0.09 + trunk_h * 0.5))
        ret_t = bmesh.ops.create_cone(
            bm_trees,
            cap_ends=True,
            cap_tris=True,
            segments=6,
            radius1=0.34 * sc,
            radius2=0.22 * sc,
            depth=trunk_h,
            matrix=trunk_mat,
        )
        t_verts = ret_t["verts"]
        for f in bm_trees.faces:
            if all(v in t_verts for v in f.verts):
                f.material_index = 0

        leaf_mat_idx = 1 if (idx % 2 == 0) else 2
        canopy_pos_1 = (tx, ty, 0.09 + trunk_h + 1.45 * sc)
        ret_c1 = bmesh.ops.create_icosphere(
            bm_trees,
            subdivisions=1,
            radius=2.15 * sc,
            matrix=mathutils.Matrix.Translation(canopy_pos_1)
            @ mathutils.Matrix.Diagonal((1.0, 1.0, 0.88, 1.0)),
        )
        c1_verts = ret_c1["verts"]
        for f in bm_trees.faces:
            if all(v in c1_verts for v in f.verts):
                f.material_index = leaf_mat_idx

    mesh_trees = bpy.data.meshes.new("Park_Trees_Mesh")
    bm_trees.to_mesh(mesh_trees)
    bm_trees.free()
    obj_trees = bpy.data.objects.new("Park_Trees_Campus", mesh_trees)
    obj_trees.data.materials.append(mat_trunk)
    obj_trees.data.materials.append(mat_leaf_a)
    obj_trees.data.materials.append(mat_leaf_b)
    link_obj_to_collection(obj_trees, col)

    # 5. Park Benches & Lamp Posts (batched into 1 lightweight mesh)
    bm_props = bmesh.new()
    bench_coords = [
        (-112.6, -34.0, 0.0), (-112.6, -12.0, 0.0), (-112.6, 12.0, 0.0), (-112.6, 52.0, 0.0),
        (-70.0, -82.7, math.pi * 0.5), (-10.0, -82.7, math.pi * 0.5),
        (50.0, -82.7, math.pi * 0.5), (110.0, -82.7, math.pi * 0.5),
        (146.1, -24.0, 0.0), (146.1, 24.0, 0.0), (146.1, 60.0, 0.0),
    ]
    for bx, by, ang in bench_coords:
        dx = 0.35 if abs(ang) < 0.1 else 1.0
        dy = 1.0 if abs(ang) < 0.1 else 0.35
        add_box(bm_props, bx - dx, bx + dx, by - dy, by + dy, 0.12, 0.55, mat_idx=0)

    lamp_coords = [
        (-118.4, -44.0), (-118.4, -14.0), (-118.4, 16.0), (-118.4, 46.0), (-118.4, 74.0),
        (-90.0, -88.4), (-30.0, -88.4), (30.0, -88.4), (90.0, -88.4), (138.0, -88.4),
        (152.0, -32.0), (152.0, 12.0), (152.0, 48.0), (152.0, 76.0),
    ]
    for lx, ly in lamp_coords:
        add_box(bm_props, lx - 0.12, lx + 0.12, ly - 0.12, ly + 0.12, 0.10, 4.6, mat_idx=1)
        add_box(bm_props, lx - 0.35, lx + 0.35, ly - 0.18, ly + 0.18, 4.55, 4.78, mat_idx=1)

    mesh_props = bpy.data.meshes.new("Park_Benches_Lamps_Mesh")
    bm_props.to_mesh(mesh_props)
    bm_props.free()
    obj_props = bpy.data.objects.new("Park_Benches_And_Lamps", mesh_props)
    obj_props.data.materials.append(mat_bench)
    obj_props.data.materials.append(mat_lamp)
    link_obj_to_collection(obj_props, col)

    # Apply transforms and validate scales
    bpy.ops.object.select_all(action="DESELECT")
    bad_scales = []
    for o in col.objects:
        if o.type == "MESH":
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
            o.select_set(False)
            if any(abs(s - 1.0) > 1e-4 for s in o.scale):
                bad_scales.append((o.name, tuple(o.scale)))

    # Save branched v6 .blend (never touching v5_final_master.blend)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)

    # Export ONLY 00_Site_Context to 00_site_context.glb
    bpy.ops.object.select_all(action="DESELECT")
    total_tris = 0
    for o in col.objects:
        if o.type == "MESH":
            o.select_set(True)
            total_tris += sum(max(0, len(p.vertices) - 2) for p in o.data.polygons)

    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=8,
        export_materials="EXPORT",
    )

    size_kb = os.path.getsize(OUT_GLB) / 1024.0
    print(f"[v6_site] Saved {OUT_BLEND}")
    print(f"[v6_site] Exported {OUT_GLB}: {size_kb:.1f} KB, tris={total_tris}, bad_scales={bad_scales}")
    if bad_scales:
        raise RuntimeError(f"Non-unit scales found: {bad_scales}")
    if size_kb > 92.0:
        raise RuntimeError(f"00_site_context.glb exceeded 92 KB safety budget: {size_kb:.1f} KB")


if __name__ == "__main__":
    main()
