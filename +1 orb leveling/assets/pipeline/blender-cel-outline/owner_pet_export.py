"""owner_pet_export.py (vault pipeline, 2026-11-16): export the owner's voxel pets (one .blend per pet: one armature,
meshes rigid-skinned to one bone each, flat-colour materials, optional "Idle | <Pet>" action) to Roblox.
- geometry: voxel_optimize (hidden faces inside other blocks removed, coplanar same-colour faces merged)
- colours: ONE small palette texture (one 8x8 cell per material, every face UV'd to its cell): exact colours, no bake
- pieces: one rigid mesh per bone (named after the bone), exported at global_scale 0.01 (1 m = 1 stud), no armature
- <Pet>_rig.json: piece centres, bone heads/parents, and the Idle clip (per sample: joint rotation quaternion about the
  bone head, relative to the parent piece, Blender armature axes) for the Studio rig script (OrbitPetsClient PetClip).
Usage (Blender, file open):  exec(open(".../owner_pet_export.py").read()); export_owner_pet("VoidGriffin", out_dir)
"""
import bpy, bmesh, json, os, math
from mathutils import Vector

HERE = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\pipeline\blender-cel-outline"

def _srgb(c):
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055

def _base_color(m):
    if m and m.use_nodes and m.node_tree:
        b = m.node_tree.nodes.get("Principled BSDF")
        if b:
            return tuple(b.inputs["Base Color"].default_value[:3]), (b.inputs["Emission Strength"].default_value
                if any(b.inputs["Emission Color"].default_value[:3]) else 0.0)
    return tuple(m.diffuse_color[:3]) if m else (1, 1, 1), 0.0

def export_owner_pet(pet, out_dir, step=2, cell=8):
    ns = {}
    exec(open(os.path.join(HERE, "voxel_optimize.py")).read(), ns)
    scene = bpy.context.scene
    rig = next(o for o in scene.objects if o.type == 'ARMATURE')
    meshes = [o for o in scene.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]
    os.makedirs(out_dir, exist_ok=True)
    report = {"pet": pet, "trisBefore": 0, "trisAfter": 0}
    # palette: one cell per material used
    mats = []
    for o in meshes:
        for s in o.material_slots:
            if s.material and s.material not in mats:
                mats.append(s.material)
    cols = math.ceil(math.sqrt(len(mats)))
    size = max(16, 1 << math.ceil(math.log2(cols * cell)))
    img = bpy.data.images.new(pet + "_Palette", size, size, alpha=False)
    px = [1.0] * (size * size * 4)
    uv_of, glow = {}, []
    for i, m in enumerate(mats):
        lin, emis = _base_color(m)
        if emis > 0:
            glow.append(m.name)
        cx, cy = (i % cols) * cell, (i // cols) * cell
        for y in range(cy, cy + cell):
            for x in range(cx, cx + cell):
                k = (y * size + x) * 4
                px[k:k + 4] = [_srgb(lin[0]), _srgb(lin[1]), _srgb(lin[2]), 1.0]  # byte image: store sRGB
        uv_of[m.name] = ((cx + cell / 2) / size, (cy + cell / 2) / size)
    img.pixels.foreach_set(px)
    tex_path = os.path.join(out_dir, pet + "_Palette.png")
    img.filepath_raw = tex_path
    img.file_format = 'PNG'
    img.save()
    pal = bpy.data.materials.new(pet + "_Palette")
    t = pal.node_tree.nodes.new('ShaderNodeTexImage')
    t.image = img
    t.interpolation = 'Closest'
    pal.node_tree.links.new(t.outputs["Color"], pal.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    # rest pose, optimised copies, one piece per bone
    prev = rig.data.pose_position
    rig.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    pieces, made = {}, []
    try:
        by_bone = {}
        for o in meshes:
            bone = max(o.vertex_groups, key=lambda g: sum(1 for v in o.data.vertices for w in v.groups if w.group == g.index)).name
            me = o.data.copy()
            c = bpy.data.objects.new("tmp_" + o.name, me)
            scene.collection.objects.link(c)
            c.matrix_world = o.matrix_world.copy()
            made.append(c)
            bm = bmesh.new(); bm.from_mesh(me)
            report["trisBefore"] += sum(len(f.verts) - 2 for f in bm.faces)
            bm.free()
            ns["optimize_object"](c)
            # faces -> palette cell
            uvl = me.uv_layers.new(name="Palette") if not me.uv_layers else me.uv_layers[0]
            me.uv_layers.active = uvl
            for p in me.polygons:
                m = o.material_slots[p.material_index].material if p.material_index < len(o.material_slots) else None
                u, v = uv_of.get(m.name if m else "", (0.5 / size, 0.5 / size))
                for li in p.loop_indices:
                    uvl.data[li].uv = (u, v)
            for l in [l for l in me.uv_layers if l != uvl]:
                me.uv_layers.remove(l)
            me.materials.clear(); me.materials.append(pal)
            me.polygons.foreach_set("material_index", [0] * len(me.polygons))
            me.transform(c.matrix_world); c.matrix_world.identity()
            by_bone.setdefault(bone, []).append(c)
        out_objs = []
        for bone, objs in by_bone.items():
            if len(objs) > 1:
                bpy.ops.object.select_all(action='DESELECT')
                for c in objs: c.select_set(True)
                bpy.context.view_layer.objects.active = objs[0]
                bpy.ops.object.join()
                for c in objs[1:]: made.remove(c)
            p = objs[0]
            p.name = bone; p.data.name = bone
            report["trisAfter"] += sum(len(f.vertices) - 2 for f in p.data.polygons)
            ws = [v.co for v in p.data.vertices]
            pieces[bone] = [(min(w[i] for w in ws) + max(w[i] for w in ws)) / 2 for i in range(3)]
            out_objs.append(p)
        bpy.ops.object.select_all(action='DESELECT')
        for p in out_objs: p.select_set(True)
        fbx = os.path.join(out_dir, pet + ".fbx")
        bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={'MESH'}, use_mesh_modifiers=False,
                                 mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, global_scale=0.01,
                                 path_mode='COPY', embed_textures=True)
        report["fbx"] = fbx
    finally:
        for c in made:
            me = c.data; bpy.data.objects.remove(c); bpy.data.meshes.remove(me)
        bpy.data.materials.remove(pal); bpy.data.images.remove(img)
        rig.data.pose_position = prev
        bpy.context.view_layer.update()
    # bones + clip
    bones = {b.name: {"parent": b.parent.name if b.parent else None, "head": list(rig.matrix_world @ b.head_local)}
             for b in rig.data.bones}
    def piece_parent(name):
        p = rig.data.bones[name].parent
        while p and p.name not in pieces: p = p.parent
        return p.name if p else None
    clip = None
    act = rig.animation_data.action if rig.animation_data else None
    if act:
        f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
        rest = {b.name: rig.matrix_world @ b.matrix_local for b in rig.data.bones}
        cur, frames, maxt = scene.frame_current, [], 0.0
        for f in range(f0, f1 + 1, step):
            scene.frame_set(f)
            W = {pb.name: (rig.matrix_world @ pb.matrix) @ rest[pb.name].inverted() for pb in rig.pose.bones}
            row = {}
            for b in pieces:
                pp = piece_parent(b)
                rel = (W[pp].inverted() @ W[b]) if pp else W[b]
                q = rel.to_quaternion()
                if q.w < 0: q.negate()
                h = Vector(bones[b]["head"])
                tp = rel @ h - h  # translation left after rotating about the joint
                maxt = max(maxt, tp.length)
                row[b] = [round(q.x, 5), round(q.y, 5), round(q.z, 5), round(tp.x, 5), round(tp.y, 5), round(tp.z, 5)]
            frames.append(row)
        scene.frame_set(cur)
        clip = {"action": act.name, "fps": scene.render.fps / step, "frames": frames, "maxTranslation": maxt}
    data = {"pet": pet, "pieces": pieces, "bones": bones, "pieceParent": {b: piece_parent(b) for b in pieces},
            "glow": glow, "clip": clip}
    with open(os.path.join(out_dir, pet + "_rig.json"), "w") as fh:
        json.dump(data, fh)
    report.update({"pieces": len(pieces), "materials": len(mats), "palette": size, "clipFrames": len(clip["frames"]) if clip else 0,
                   "clipMaxTranslation": clip["maxTranslation"] if clip else None})
    return report
