"""Bake each object's look into one texture and export an FBX with embedded textures (for Roblox Studio).

Works on throwaway copies: the working scene, materials and modifiers are left untouched.
Rigged objects (an Armature modifier) export at rest pose.
- pieces=False: one mesh per object, skinned to its armature, armature in the same FBX.
- pieces=True (pets): all objects are joined, baked into ONE shared texture, then split into one rigid mesh per
  vertex group (bone), named after the bone. No armature in the FBX: rig it in Roblox with Motor6Ds.
  Returns "pieces": {bone: bounding-box centre (Blender coords)} for building the Roblox joints.
tint (optional, for mutation recolours): see _bake; the texture's alpha becomes a Roblox TintMask.
Exports at global_scale 0.01: Roblox reads Blender's FBX centimetres as studs (1 m came in as 100 studs).
Usage inside Blender:
    exec(open(".../bake_export_fbx.py").read())
    bake_export_fbx([bpy.data.objects["Sword"], bpy.data.objects["Sword_Outline"]], "/abs/path/Sword.fbx")
"""
import bmesh
import bpy
import os


def _unwrap(ob):
    vl = bpy.context.view_layer
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    vl.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT')  # unwrap one object at a time so each fills its own texture
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(island_margin=0.02)
    bpy.ops.object.mode_set(mode='OBJECT')


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _bake(ob, name, size, tex_dir, temp_mats, temp_imgs, tint=None):
    """bake ob's base colour into <name>.png and give ob one material using only that image.
    tint = {material name: ((r, g, b) sRGB texel, alpha)}: writes a TintMask texture instead. Listed materials bake as
    their texel colour with that alpha (1 = fully recoloured by SurfaceAppearance.Color, 0 = never); every other
    material keeps its colour with alpha 0."""
    img = bpy.data.images.new(name + "_Baked", size, size, alpha=bool(tint))
    temp_imgs.append(img)
    mats = {m for m in ob.data.materials if m}

    def bake_into(target):
        added = []
        for m in mats:
            n = m.node_tree.nodes.new('ShaderNodeTexImage')
            n.image = target
            m.node_tree.nodes.active = n
            added.append((m, n))
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, margin=8, use_clear=True)
        for m, n in added:
            m.node_tree.nodes.remove(n)

    if tint:
        bsdf = {m: m.node_tree.nodes["Principled BSDF"].inputs["Base Color"] for m in mats}
        saved = {m: tuple(i.default_value) for m, i in bsdf.items()}
        for m, i in bsdf.items():  # pass 1: colour (tinted materials -> their texel)
            if m.name in tint:
                i.default_value = [_lin(c) for c in tint[m.name][0]] + [1]
        bake_into(img)
        mask = bpy.data.images.new(name + "_Mask", size, size)
        temp_imgs.append(mask)
        for m, i in bsdf.items():  # pass 2: alpha as grey
            a = _lin(tint[m.name][1]) if m.name in tint else 0.0
            i.default_value = (a, a, a, 1)
        bake_into(mask)
        for m, i in bsdf.items():
            i.default_value = saved[m]
        import numpy as np
        px = np.empty(size * size * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        mk = np.empty(size * size * 4, dtype=np.float32)
        mask.pixels.foreach_get(mk)
        px[3::4] = np.clip(mk[0::4] / max(mk[0::4].max(), 1e-6), 0, 1)  # the bake loses ~2%: the fully tinted base must be exactly 1
        img.pixels.foreach_set(px)
        img.alpha_mode = 'STRAIGHT'
    else:
        bake_into(img)
    img.filepath_raw = os.path.join(tex_dir, name + ".png")
    img.file_format = 'PNG'
    img.save()
    mat = bpy.data.materials.new(name + "_Baked")
    temp_mats.append(mat)
    t = mat.node_tree.nodes.new('ShaderNodeTexImage')
    t.image = img
    mat.node_tree.links.new(t.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    ob.data.polygons.foreach_set("material_index", [0] * len(ob.data.polygons))
    for l in [l for l in ob.data.uv_layers if l.name != "BakeUV"]:
        ob.data.uv_layers.remove(l)
    return mat


def _split(ob, scene):
    """one new object per vertex group, holding the faces whose verts are in it (rigid skinning: one group each)"""
    groups = {vg.index: vg.name for vg in ob.vertex_groups}
    owner = {v.index: groups[max(v.groups, key=lambda g: g.weight).group] for v in ob.data.vertices if v.groups}
    out = []
    for gname in dict.fromkeys(owner.values()):
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if owner.get(v.index) != gname], context='VERTS')
        me = bpy.data.meshes.new(gname)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(ob.data.materials[0])
        p = bpy.data.objects.new(gname, me)
        p.matrix_world = ob.matrix_world.copy()
        scene.collection.objects.link(p)
        out.append(p)
    return out


def _centre(p):
    """world-space bounding-box centre: Roblox puts a MeshPart's Position here"""
    ws = [p.matrix_world @ v.co for v in p.data.vertices]
    return tuple((min(w[i] for w in ws) + max(w[i] for w in ws)) / 2 for i in range(3))


def bake_export_fbx(objs, fbx_path, size=1024, pieces=False, tint=None):
    scene, vl = bpy.context.scene, bpy.context.view_layer
    prev_mode = bpy.context.mode
    prev_sel, prev_active = list(bpy.context.selected_objects), vl.objects.active
    prev_engine, prev_samples = scene.render.engine, scene.cycles.samples
    if prev_mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    tex_dir = os.path.join(os.path.dirname(fbx_path), "textures")
    os.makedirs(tex_dir, exist_ok=True)

    arms = {o: next((m.object for m in o.modifiers if m.type == 'ARMATURE' and m.object), None) for o in objs}
    prev_pose = {a: a.data.pose_position for a in set(arms.values()) if a}
    for a in prev_pose:
        a.data.pose_position = 'REST'
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    pairs = []  # (original, copy, export name)
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)  # modifiers applied
        name = o.name
        o.name = name + "__orig"  # free the name so the export keeps it
        c = bpy.data.objects.new(name, me)
        for vg in o.vertex_groups:
            c.vertex_groups.new(name=vg.name)
        scene.collection.objects.link(c)
        if arms[o] and not pieces:
            c.parent = arms[o]
            c.modifiers.new("Armature", 'ARMATURE').object = arms[o]
        c.matrix_world = o.matrix_world.copy()
        if not any(me.materials):
            me.materials.clear()
            me.materials.append(bpy.data.materials.new(name + "_Plain"))
        pairs.append((o, c, name))

    temp_mats, temp_imgs, extra = [], [], []
    export, result = [c for _, c, _ in pairs], {"fbx": fbx_path}
    try:
        scene.render.engine, scene.cycles.samples = 'CYCLES', 4
        if pieces:  # join everything so all pieces share one texture
            bpy.ops.object.select_all(action='DESELECT')
            for c in export:
                c.select_set(True)
            vl.objects.active = export[0]
            bpy.ops.object.join()
            joined, name = export[0], pairs[0][2]
            pairs = [(o, c if i == 0 else None, n) for i, (o, c, n) in enumerate(pairs)]  # join deleted the others
            joined.data.uv_layers.active = joined.data.uv_layers.new(name="BakeUV")
            _unwrap(joined)
            _bake(joined, name, size, tex_dir, temp_mats, temp_imgs, tint)
            export = extra = _split(joined, scene)
            result["textures"] = [os.path.join(tex_dir, name + ".png")]
            result["pieces"] = {p.name: _centre(p) for p in export}
        else:
            for _, c, name in pairs:
                c.data.uv_layers.active = c.data.uv_layers.new(name="BakeUV")  # fresh non-overlapping UVs
                _unwrap(c)
                _bake(c, name, size, tex_dir, temp_mats, temp_imgs, tint)
            result["textures"] = [os.path.join(tex_dir, n + ".png") for _, _, n in pairs]

        bpy.ops.object.select_all(action='DESELECT')
        for c in export:
            c.select_set(True)
        if not pieces:
            for a in prev_pose:
                a.select_set(True)
        bpy.ops.export_scene.fbx(filepath=fbx_path, use_selection=True, object_types={'MESH', 'ARMATURE'},
                                 use_mesh_modifiers=False, mesh_smooth_type='FACE',
                                 add_leaf_bones=False, bake_anim=False,
                                 global_scale=0.01,  # Roblox reads Blender's FBX centimetres as studs: 1 m came in as 100 studs
                                 path_mode='COPY', embed_textures=True)
    finally:
        for o, c, name in pairs:
            if c:
                me = c.data
                bpy.data.objects.remove(c)
                bpy.data.meshes.remove(me)
            o.name = name
        for p in extra:
            me = p.data
            bpy.data.objects.remove(p)
            bpy.data.meshes.remove(me)
        for m in temp_mats + [m for m in bpy.data.materials if m.name.endswith("_Plain") and m.users == 0]:
            bpy.data.materials.remove(m)
        for i in temp_imgs:
            bpy.data.images.remove(i)
        for a, p in prev_pose.items():
            a.data.pose_position = p
        scene.render.engine, scene.cycles.samples = prev_engine, prev_samples
        bpy.ops.object.select_all(action='DESELECT')
        for o in prev_sel:
            o.select_set(True)
        vl.objects.active = prev_active
        if prev_mode == 'EDIT_MESH':
            bpy.ops.object.mode_set(mode='EDIT')
    return result
