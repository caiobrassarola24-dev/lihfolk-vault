"""blockpet.py: block / voxel pets for +1 Orbit (project helper of the blender-cel-outline skill).

A pet is a list of boxes. Every box belongs to one bone and gets 100% weight on it, so each limb is a rigid piece.
The outline is the inverted hull from SKILL.md (duplicate, flipped normals, Displace along normals, black material
with backface culling) plus the same vertex groups and an Armature modifier, so it follows the body.

Conventions: 1 Blender unit = 1 stud (bake_export_fbx exports at 0.01), Z up, the pet FACES -Y, feet on z = 0.
"Left" = +X. Author one side and use mirror().

Usage inside Blender (execute_blender_code):
    import sys, importlib
    sys.path.append(r"<folder of this file>")
    import blockpet as bp; importlib.reload(bp)
    P = bp.P
    bones = {"Body": (None, (0, 0, 0.8)), "Head": ("Body", (0, -0.4, 1.2))}
    parts = [P("Body", "#5b7fe8", (1, 1.4, 0.8), (0, 0.25, 0.85)), *bp.eyes("Head", 0.36, 1.78, -1.375)]
    bp.build_pet("FrostWolf", bones, parts)
    bp.render_preview(["FrostWolf"], r"C:\\...\\FrostWolf.png")
    bp.export_pet("FrostWolf", r"C:\\...\\FrostWolf")      # baked FBX (pieces) + FrostWolf_Rig.luau
"""
import json
import math
import os

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

OUTLINE = 0.06  # Displace strength; a box corner moves OUTLINE / sqrt(3) on each axis
INK = "#1b1a2e"
WHITE = "#ffffff"
BLUSH = "#ff8fb1"


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _rgba(hexstr):
    h = hexstr.lstrip("#")
    return tuple(_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1.0,)


# Stud texture (lihfolk-stud-voxel pack look): None = flat colours (Normal Egg pets). Set it to
#   {"png": r"...\roblox_square_studs.png", "size": 0.5}
# to multiply every studded box by 2 x the default Roblox square-stud tile (8 x 8 studs per tile, 0.5 grey = no change),
# box-projected on one model-wide grid of exact square studs (size = stud width in studs). Eyes and decals stay plain.
STUD = None


def P(bone, color, size, pos, rot=None, outline=True, stud=True):
    """one box. rot = (x, y, z) degrees or a 3x3 Matrix. outline=False keeps it out of the hull (face details).
    stud=False keeps it plain when STUD is on (eyes, noses, glow)."""
    return {"bone": bone, "color": color, "size": tuple(size), "pos": tuple(pos), "rot": rot, "outline": outline,
            "stud": stud}


def _key(p):
    return p["color"] + ("|s" if STUD and p.get("stud", True) else "")


def _swap(name):
    if name.endswith("L"):
        return name[:-1] + "R"
    if name.endswith("R"):
        return name[:-1] + "L"
    return name


def mirror(parts, bones=True):
    """parts + their mirror across X (bone names ending in L <-> R when bones=True)."""
    out = list(parts)
    for p in parts:
        q = dict(p)
        x, y, z = p["pos"]
        q["pos"] = (-x, y, z)
        r = p["rot"]
        if isinstance(r, Matrix):
            m = Matrix.Diagonal((-1, 1, 1))
            q["rot"] = m @ r @ m
        elif r:
            q["rot"] = (r[0], -r[1], -r[2])
        if bones:
            q["bone"] = _swap(p["bone"])
        out.append(q)
    return out


def mirror_bones(bones):
    """{bone: (parent, pivot)} + the R twin of every bone that ends in L."""
    out = dict(bones)
    for name, (parent, piv) in bones.items():
        if name.endswith("L"):
            out[_swap(name)] = (_swap(parent) if parent and parent.endswith("L") else parent, (-piv[0], piv[1], piv[2]))
    return out


def eyes(bone, x, z, y, s=0.3, cheek=True, frame=INK):
    """the house face: two square eyes (dark frame, white, pupil low and inward, white glint) + blush.
    x = eye centre offset, z = eye centre height, y = the head's front surface (most negative y)."""
    one = [
        P(bone, frame, (s + 0.08, 0.04, s * 1.15 + 0.08), (x, y - 0.02, z), outline=False, stud=False),
        P(bone, WHITE, (s, 0.06, s * 1.15), (x, y - 0.03, z), outline=False, stud=False),
        P(bone, "#14121f", (s * 0.55, 0.08, s * 0.72), (x - s * 0.14, y - 0.04, z - s * 0.12), outline=False, stud=False),
        P(bone, WHITE, (s * 0.2, 0.1, s * 0.2), (x - s * 0.02, y - 0.05, z + s * 0.1), outline=False, stud=False),
    ]
    if cheek:
        one.append(P(bone, BLUSH, (s * 0.7, 0.04, s * 0.36), (x + s * 0.55, y - 0.02, z - s * 1.05), outline=False,
                     stud=False))
    return mirror(one, bones=False)


def _material(pet, key):
    color, studded = key.split("|")[0], key.endswith("|s")
    name = "%s_%s%s" % (pet, color.lstrip("#"), "_stud" if studded else "")
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = _rgba(color)
    b.inputs["Roughness"].default_value = 1.0
    if studded and not any(n.type == 'TEX_IMAGE' for n in nt.nodes):
        img = bpy.data.images.get("roblox_square_studs.png") or bpy.data.images.load(STUD["png"])
        img.colorspace_settings.name = "Non-Color"
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        k = 1.0 / (8 * STUD["size"])  # 8 studs per tile
        mp.inputs["Scale"].default_value = (k, k, k)
        mp.inputs["Location"].default_value = (0.5 / 8, 0.5 / 8, 0.5 / 8)
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image, tx.projection, tx.interpolation = img, 'BOX', 'Linear'
        sc = nt.nodes.new("ShaderNodeVectorMath")
        sc.operation = 'SCALE'
        sc.inputs["Scale"].default_value = 2.0
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'
        mx.inputs["Factor"].default_value = 1.0
        mx.inputs[6].default_value = _rgba(color)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
        nt.links.new(tx.outputs["Color"], sc.inputs[0])
        nt.links.new(sc.outputs["Vector"], mx.inputs[7])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return mat


def _mesh(name, parts, group_index, mat_index, flip=False):
    bm = bmesh.new()
    dl = bm.verts.layers.deform.verify()
    for p in parts:
        verts = bmesh.ops.create_cube(bm, size=1.0)["verts"]
        r = p["rot"]
        if isinstance(r, Matrix):
            rm = r.to_4x4()
        elif r:
            rm = Euler([math.radians(a) for a in r]).to_matrix().to_4x4()
        else:
            rm = Matrix.Identity(4)
        sx, sy, sz = p["size"]
        bmesh.ops.transform(bm, matrix=Matrix.Translation(p["pos"]) @ rm @ Matrix.Diagonal((sx, sy, sz, 1)), verts=verts)
        gi = group_index[p["bone"]]
        faces = set()
        for v in verts:
            v[dl][gi] = 1.0
            faces.update(v.link_faces)
        for f in faces:
            f.material_index = mat_index.get(_key(p), 0)
    if flip:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def remove_pet(name):
    for suffix in ("_Outline", "", "_Rig"):
        ob = bpy.data.objects.get(name + suffix)
        if ob and ob.get("blockpet") == name:
            data = ob.data
            bpy.data.objects.remove(ob)
            if data.users == 0:
                (bpy.data.armatures if isinstance(data, bpy.types.Armature) else bpy.data.meshes).remove(data)
    for m in [m for m in bpy.data.materials if m.name.startswith(name + "_") and m.users == 0]:
        bpy.data.materials.remove(m)


def build_pet(name, bones, parts, outline=OUTLINE, location=(0, 0, 0), collection="Pets"):
    """bones = {bone: (parent or None, pivot)}; parts = [P(...)]. Rebuilds the pet if it already exists."""
    for p in parts:
        if p["bone"] not in bones:
            raise ValueError("part on unknown bone " + p["bone"])
    remove_pet(name)
    scene, vl = bpy.context.scene, bpy.context.view_layer
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    coll = bpy.data.collections.get(collection)
    if not coll:
        coll = bpy.data.collections.new(collection)
        scene.collection.children.link(coll)

    # rig: one bone per piece, head on the joint
    arm = bpy.data.objects.new(name + "_Rig", bpy.data.armatures.new(name + "_Rig"))
    arm["blockpet"] = name
    coll.objects.link(arm)
    bpy.ops.object.select_all(action='DESELECT')
    vl.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for bname, (_, piv) in bones.items():
        eb = arm.data.edit_bones.new(bname)
        eb.head = piv
        eb.tail = (piv[0], piv[1], piv[2] + 0.25)
    for bname, (parent, _) in bones.items():
        if parent:
            arm.data.edit_bones[bname].parent = arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.show_in_front = True
    arm.data.display_type = 'STICK'

    group_index = {b: i for i, b in enumerate(bones)}
    colors = list(dict.fromkeys(_key(p) for p in parts))
    mat_index = {c: i for i, c in enumerate(colors)}

    body = bpy.data.objects.new(name, _mesh(name, parts, group_index, mat_index))
    body["blockpet"] = name
    for c in colors:
        body.data.materials.append(_material(name, c))
    coll.objects.link(body)

    # inverted hull (SKILL.md steps 1-5), built from the parts that take an outline
    hull = bpy.data.objects.new(name + "_Outline", _mesh(name + "_Outline", [p for p in parts if p["outline"]],
                                                           group_index, {}, flip=True))
    hull["blockpet"] = name
    coll.objects.link(hull)
    mat = bpy.data.materials.get(name + "_OutlineMat") or bpy.data.materials.new(name + "_OutlineMat")
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.0
    mat.use_backface_culling = True
    hull.data.materials.append(mat)

    for ob in (body, hull):
        for bname in bones:
            ob.vertex_groups.new(name=bname)
        ob.modifiers.new("Armature", 'ARMATURE').object = arm
    d = hull.modifiers.new("Fatten", 'DISPLACE')
    d.direction, d.mid_level, d.strength = 'NORMAL', 0.0, -outline  # negative: normals are flipped
    body.parent = arm
    hull.parent = body
    hull.visible_shadow = False
    arm.location = location
    vl.update()
    return check_pet(name)


def check_pet(name):
    body, hull, arm = (bpy.data.objects[name + s] for s in ("", "_Outline", "_Rig"))
    me = body.data
    zs = [v.co.z for v in me.vertices]
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    unweighted = sum(1 for v in me.vertices if len(v.groups) != 1)
    used = {body.vertex_groups[v.groups[0].group].name for v in me.vertices if v.groups}
    # X symmetry of the silhouette: every vertex has a twin at -x (rounded to 1 mm)
    key = {(round(v.co.x, 3), round(v.co.y, 3), round(v.co.z, 3)) for v in me.vertices}
    lonely = sum(1 for (x, y, z) in key if (round(-x, 3), y, z) not in key)
    dg = bpy.context.evaluated_depsgraph_get()
    hz = [v.co for v in hull.evaluated_get(dg).data.vertices]
    return {
        "name": name, "boxes": len(me.polygons) // 6, "tris": len(me.polygons) * 2 + len(hull.data.polygons) * 2,
        "size": [round(max(a) - min(a), 2) for a in (xs, ys, zs)], "min_z": round(min(zs), 3),
        "bones": len(arm.data.bones), "empty_bones": sorted(set(b.name for b in arm.data.bones) - used),
        "bad_weights": unweighted, "asymmetric_verts": lonely, "materials": len(me.materials),
        "hull_grows": round(max(c.x for c in hz) - max(xs), 3),
    }


def render_preview(names, path, res=(1000, 1000), yaw=35, pitch=20, margin=1.15, background="#25203f"):
    """EEVEE still of the listed pets only (other pets hidden from the render), 3/4 view from the front."""
    scene = bpy.context.scene
    hidden = {}
    for ob in scene.objects:
        if ob.type in {'MESH', 'ARMATURE'}:
            hidden[ob] = ob.hide_render
            ob.hide_render = ob.get("blockpet") not in names
    pts = []
    for n in names:
        ob = bpy.data.objects[n]
        pts += [ob.matrix_world @ v.co for v in ob.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    centre = (lo + hi) / 2

    cam_data = bpy.data.cameras.get("BlockPetCam") or bpy.data.cameras.new("BlockPetCam")
    cam = bpy.data.objects.get("BlockPetCam") or bpy.data.objects.new("BlockPetCam", cam_data)
    if cam.name not in scene.collection.objects:
        scene.collection.objects.link(cam)
    cam_data.type = 'ORTHO'
    direction = Vector((math.sin(math.radians(yaw)) * math.cos(math.radians(pitch)),
                        -math.cos(math.radians(yaw)) * math.cos(math.radians(pitch)), math.sin(math.radians(pitch))))
    cam.location = centre + direction * 30
    cam.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    inv = cam.matrix_world.inverted()
    corners = [inv @ Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
    w = max(c.x for c in corners) - min(c.x for c in corners)
    h = max(c.y for c in corners) - min(c.y for c in corners)
    if res[0] >= res[1]:  # ortho_scale spans the longer side of the image
        cam_data.ortho_scale = max(w, h * res[0] / res[1]) * margin
    else:
        cam_data.ortho_scale = max(h, w * res[1] / res[0]) * margin

    sun = bpy.data.objects.get("BlockPetSun")
    if not sun:
        sun = bpy.data.objects.new("BlockPetSun", bpy.data.lights.new("BlockPetSun", 'SUN'))
        scene.collection.objects.link(sun)
    sun.data.energy = 2.5
    sun.rotation_euler = (math.radians(50), 0, math.radians(yaw + 25))
    world = bpy.data.worlds.get("BlockPetWorld") or bpy.data.worlds.new("BlockPetWorld")
    if not world.node_tree:
        world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (1, 1, 1, 1)
    bg.inputs["Strength"].default_value = 0.9

    saved = (scene.camera, scene.world, scene.render.resolution_x, scene.render.resolution_y, scene.render.filepath,
             scene.render.film_transparent, scene.render.engine, scene.view_settings.view_transform)
    others = {ob: ob.hide_render for ob in scene.objects if ob.type == 'LIGHT' and ob is not sun}
    for ob in others:
        ob.hide_render = True
    try:
        scene.camera, scene.world = cam, world
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.render.film_transparent = True
        scene.render.engine = 'BLENDER_EEVEE'
        scene.view_settings.view_transform = 'Standard'
        scene.render.image_settings.file_format = 'PNG'
        scene.render.image_settings.color_mode = 'RGBA'
        scene.render.filepath = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        bpy.ops.render.render(write_still=True)
    finally:
        (scene.camera, scene.world, scene.render.resolution_x, scene.render.resolution_y, scene.render.filepath,
         scene.render.film_transparent, scene.render.engine, scene.view_settings.view_transform) = saved
        for ob, h in hidden.items():
            ob.hide_render = h
        for ob, h in others.items():
            ob.hide_render = h
    return path


_RIG_LUAU = '''-- %(name)s_Rig.luau: run in the Studio Command Bar with the imported %(name)s model selected.
-- Written by blockpet.py. Fits Blender -> Roblox axes, scale and offset from the piece centres, then adds an invisible
-- anchored HumanoidRootPart, one Motor6D "<Bone>Joint" per piece and an AnimationController + Animator.
local PIECES = %(pieces)s
local BONES = %(bones)s
local ROOT_BONE = "%(root)s"

local model = game:GetService("Selection"):Get()[1]
assert(model and model:IsA("Model"), "Select the imported %(name)s model first")
local parts = {}
for name in PIECES do
	local part = model:FindFirstChild(name, true)
	assert(part and part:IsA("BasePart"), "Missing piece " .. name)
	parts[name] = part
end

-- best signed axis permutation + uniform scale + offset (least squares on the piece centres)
local best
for _, perm in {{1, 2, 3}, {1, 3, 2}, {2, 1, 3}, {2, 3, 1}, {3, 1, 2}, {3, 2, 1}} do
	for sx = -1, 1, 2 do for sy = -1, 1, 2 do for sz = -1, 1, 2 do
		local function map(v)
			return Vector3.new(sx * v[perm[1]], sy * v[perm[2]], sz * v[perm[3]])
		end
		local n, meanB, meanR = 0, Vector3.zero, Vector3.zero
		for name, centre in PIECES do
			n += 1
			meanB += map(centre)
			meanR += parts[name].Position
		end
		meanB /= n
		meanR /= n
		local num, den = 0, 0
		for name, centre in PIECES do
			local b, r = map(centre) - meanB, parts[name].Position - meanR
			num += b:Dot(r)
			den += b:Dot(b)
		end
		local scale = den > 0 and num / den or 1
		local err = 0
		for name, centre in PIECES do
			err = math.max(err, ((map(centre) - meanB) * scale + meanR - parts[name].Position).Magnitude)
		end
		if scale > 0 and (not best or err < best.err) then
			best = {map = map, scale = scale, meanB = meanB, meanR = meanR, err = err}
		end
	end end end
end
local function toWorld(v)
	return (best.map(v) - best.meanB) * best.scale + best.meanR
end
local function toDirection(v)
	return best.map(v).Unit
end

local old = model:FindFirstChild("HumanoidRootPart")
if old then old:Destroy() end
for _, d in model:GetDescendants() do
	if d:IsA("Motor6D") or d:IsA("WeldConstraint") or d:IsA("Weld") then d:Destroy() end
end

local front, up = toDirection({0, -1, 0}), toDirection({0, 0, 1})
local frame = CFrame.lookAlong(Vector3.zero, front, up)
local root = Instance.new("Part")
root.Name = "HumanoidRootPart"
root.Size = Vector3.new(1, 1, 1)
root.Transparency = 1
root.Anchored = true
root.CanCollide = false
root.CanQuery = false
root.CanTouch = false
root.CFrame = frame + toWorld(BONES[ROOT_BONE].pivot)
root.Parent = model
model.PrimaryPart = root

for name, bone in BONES do
	local part = parts[name]
	if part then
		part.Anchored = false
		part.CanCollide = false
		part.Massless = true
		local parentPart, up_ = root, bone.parent
		while up_ do
			if parts[up_] then parentPart = parts[up_] break end
			up_ = BONES[up_].parent
		end
		local joint = frame + toWorld(bone.pivot)
		local motor = Instance.new("Motor6D")
		motor.Name = name .. "Joint"
		motor.Part0 = parentPart
		motor.Part1 = part
		motor.C0 = parentPart.CFrame:ToObjectSpace(joint)
		motor.C1 = part.CFrame:ToObjectSpace(joint)
		motor.Parent = parentPart
	end
end

local controller = model:FindFirstChildOfClass("AnimationController") or Instance.new("AnimationController")
controller.Parent = model
if not controller:FindFirstChildOfClass("Animator") then
	Instance.new("Animator").Parent = controller
end
print(string.format("%(name)s rig: fit error %%.3f studs, scale %%.3f, %%d pieces", best.err, best.scale, #model:GetDescendants()))
'''


def _lua_vec(v):
    return "{%.4f, %.4f, %.4f}" % tuple(v)


def export_pet(name, out_dir, size=1024):
    """baked FBX in separate pieces (SKILL.md: pets) + <name>_Rig.luau + <name>_rig.json, with the pet at the origin."""
    import importlib
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.append(here)
    import bake_export_fbx as bx
    importlib.reload(bx)
    body, hull, arm = (bpy.data.objects[name + s] for s in ("", "_Outline", "_Rig"))
    os.makedirs(out_dir, exist_ok=True)
    saved = arm.location.copy()
    arm.location = (0, 0, 0)
    bpy.context.view_layer.update()
    try:
        res = bx.bake_export_fbx([body, hull], os.path.join(out_dir, name + ".fbx"), size=size, pieces=True)
    finally:
        arm.location = saved
        bpy.context.view_layer.update()
    bones = {b.name: (b.parent.name if b.parent else None, tuple(b.head_local)) for b in arm.data.bones}
    root = next(n for n, (parent, _) in bones.items() if parent is None)
    pieces = "{\n" + "".join('\t%s = %s,\n' % (n, _lua_vec(c)) for n, c in res["pieces"].items()) + "}"
    lua_bones = "{\n" + "".join('\t%s = {parent = %s, pivot = %s},\n' % (n, '"%s"' % p if p else "nil", _lua_vec(piv))
                                  for n, (p, piv) in bones.items()) + "}"
    rig_path = os.path.join(out_dir, name + "_Rig.luau")
    with open(rig_path, "w", encoding="utf-8") as f:
        f.write(_RIG_LUAU % {"name": name, "pieces": pieces, "bones": lua_bones, "root": root})
    with open(os.path.join(out_dir, name + "_rig.json"), "w", encoding="utf-8") as f:
        json.dump({"pieces": res["pieces"], "bones": bones}, f, indent=1)
    res["rig_script"] = rig_path
    return res


def outline_gaps(parts, outline=OUTLINE, keep=0.6):
    """parts without their own outline (decals, strips) must stay inside the outlined boxes, or they cover the black
    line. Returns the parts that stick out more than (1 - keep) of the outline width (axis-aligned check)."""
    reach = outline / math.sqrt(3)  # how far the hull grows past each face of a box
    allowed = reach * (1 - keep)

    def box(p):
        return [(p["pos"][i] - p["size"][i] / 2, p["pos"][i] + p["size"][i] / 2) for i in range(3)]

    solid = [box(p) for p in parts if p["outline"]]
    bad = []
    for p in parts:
        if p["outline"] or p["rot"]:
            continue
        b = box(p)
        inside = any(all(b[i][0] >= s[i][0] - allowed and b[i][1] <= s[i][1] + allowed for i in range(3)) for s in solid)
        if not inside:
            bad.append({"color": p["color"], "pos": [round(v, 3) for v in p["pos"]]})
    return bad


def build_prop(name, parts, outline=OUTLINE, location=(0, 0, 0), collection="Props"):
    """a static block model (weapon, prop): <name> + <name>_Outline (inverted hull), no armature.
    Same parts format as build_pet; every part's bone is ignored (one vertex group "Main")."""
    remove_pet(name)
    scene = bpy.context.scene
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    coll = bpy.data.collections.get(collection)
    if not coll:
        coll = bpy.data.collections.new(collection)
        scene.collection.children.link(coll)
    parts = [dict(p, bone="Main") for p in parts]
    colors = list(dict.fromkeys(_key(p) for p in parts))
    mat_index = {c: i for i, c in enumerate(colors)}
    body = bpy.data.objects.new(name, _mesh(name, parts, {"Main": 0}, mat_index))
    body["blockpet"] = name
    for c in colors:
        body.data.materials.append(_material(name, c))
    coll.objects.link(body)
    hull = bpy.data.objects.new(name + "_Outline", _mesh(name + "_Outline", [p for p in parts if p["outline"]],
                                                         {"Main": 0}, {}, flip=True))
    hull["blockpet"] = name
    coll.objects.link(hull)
    mat = bpy.data.materials.get(name + "_OutlineMat") or bpy.data.materials.new(name + "_OutlineMat")
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.0
    mat.use_backface_culling = True
    hull.data.materials.append(mat)
    d = hull.modifiers.new("Fatten", 'DISPLACE')
    d.direction, d.mid_level, d.strength = 'NORMAL', 0.0, -outline
    hull.parent = body
    hull.visible_shadow = False
    body.location = location
    bpy.context.view_layer.update()
    me = body.data
    zs, xs, ys = ([v.co[i] for v in me.vertices] for i in (2, 0, 1))
    return {"name": name, "boxes": len(me.polygons) // 6, "tris": len(me.polygons) * 2 + len(hull.data.polygons) * 2,
            "size": [round(max(a) - min(a), 2) for a in (xs, ys, zs)], "materials": len(me.materials),
            "outline_gaps": outline_gaps(parts, outline)}
