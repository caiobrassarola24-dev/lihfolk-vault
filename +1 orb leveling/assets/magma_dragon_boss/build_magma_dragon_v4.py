"""
ULTRA-DETAILED +1 Loot to Forge Style Blockbench Voxel + Pixel-Art Magma Dragon World Boss — V4.2 (Articulated Joints & Ligaments Upgrade!)
Upgrades over V4.1:
  ALL 10 Anatomical Joints & Ligaments Re-Engineered for 100% Seamless Structural Articulation:
   1. Foreleg Shoulder-to-Torso Deltoid Socket & Collarbone Bridge (deep socket plug -> zero gap even in Idle!).
   2. True 3-Layer Articulated Foreleg Elbow Socket (extended bicep+forearm beams locked into molten inner tendon
      core + layered front armor bridge + wrap-around bronze hinge collar + anchored elbow spur — zero V-gap!).
   3. Seamless Sloped Foreleg Wrist & Hindleg Ankle Joint Bridges (tapered carpal/tarsal armor + flush glowing
      tendon ring + sleek angled bronze cuff + sloping instep flowing cleanly into the 4 separated toes!).
   4. Re-Engineered Articulated Digitigrade Hindlegs (sculpted hip pelvis socket eliminating flat vertical hip cliff,
      true axis-aligned muscular thigh, full 3-layer knee socket & bronze kneecap, full hock/Achilles tendon joint!).
   5. Head-to-Neck Occipital Hood + Mandible Jaw-Hinge Condyle + Clavicle Neck-to-Chest Collar (seamless S-neck
      transition & true pivoting jaw hinge during Idle snarl!).
   6. Continuous Ventral Chest-to-Waist-to-Tail Spine & Sacrum Socket + Recessed Intervertebral Ball-Joint Plugs
      inside Tail1->Tail2->Tail3 pivots (zero seam crack even at ±15° tail sway!).
   7. Armored Back Scapula Wing-Socket Mounts + Solid Wing Knuckle Connectors at Elbow, Wrist & Finger Forks +
      Body-Anchored Wing Membrane Trailing Edge!
   8. Ribcage Collar & Sternum Clasp Alignment across all 5 proud segmented bone rib pairs!
   9. Obsidian Antler Pedicel Skull Sockets + Clean Branch Fork Joint Connectors!
  10. Embedded Ball-Socket Pivot Plugs across every single rigged bone boundary so all 60 Idle frames stay 100% watertight!
"""
import os
import sys
import json
import math
import bmesh
import bpy
from mathutils import Vector, Matrix, Euler

OUT_DIR  = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\magma_dragon_boss"
TEX_DIR  = os.path.join(OUT_DIR, "textures_v4")
REN_DIR  = os.path.join(OUT_DIR, "renders_v4")
ANIM_DIR = os.path.join(OUT_DIR, "anim_v4")
os.makedirs(REN_DIR, exist_ok=True)
os.makedirs(ANIM_DIR, exist_ok=True)

with open(os.path.join(TEX_DIR, "atlas_regions.json"), "r", encoding="utf-8") as _f:
    UV_REG = json.load(_f)


def srgb(hex_str):
    h = hex_str.lstrip("#")
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    def to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (to_lin(r), to_lin(g), to_lin(b), 1.0)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_pixel_art_material():
    mat = bpy.data.materials.new(name="Mat_MagmaDragon_PixelArt")
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.56
    bsdf.inputs["Metallic"].default_value = 0.10
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.28

    tex_alb = nodes.new("ShaderNodeTexImage")
    img_alb = bpy.data.images.load(os.path.join(TEX_DIR, "magma_dragon_v4_albedo.png"))
    img_alb.colorspace_settings.name = "sRGB"
    tex_alb.image = img_alb
    tex_alb.interpolation = "Closest"
    tex_alb.extension = "CLIP"
    links.new(tex_alb.outputs["Color"], bsdf.inputs["Base Color"])

    tex_emi = nodes.new("ShaderNodeTexImage")
    img_emi = bpy.data.images.load(os.path.join(TEX_DIR, "magma_dragon_v4_emit.png"))
    img_emi.colorspace_settings.name = "sRGB"
    tex_emi.image = img_emi
    tex_emi.interpolation = "Closest"
    tex_emi.extension = "CLIP"
    if "Emission Color" in bsdf.inputs:
        links.new(tex_emi.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.85

    return mat


def _frame_from_dir(tang, up_hint=Vector((0, 0, 1))):
    t = tang.normalized()
    u = up_hint.normalized()
    if abs(t.dot(u)) > 0.96:
        u = Vector((1, 0, 0))
    right = t.cross(u).normalized()
    up = right.cross(t).normalized()
    return right, up, t


def _set_quad_uv(face, uv_layer, tile_name, flip_u=False, flip_v=False, rot90=0):
    u0, v0, u1, v1 = UV_REG[tile_name]
    if flip_u:
        u0, u1 = u1, u0
    if flip_v:
        v0, v1 = v1, v0
    uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    if rot90:
        r = rot90 % 4
        uvs = uvs[r:] + uvs[:r]
    for loop, uv in zip(face.loops, uvs):
        loop[uv_layer].uv = uv


def add_px_box(bm, uv_layer, center, size, rot_euler=(0, 0, 0), tile="basalt_plate", face_tiles=None, face_opts=None):
    hx, hy, hz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
    xf = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    local_v = [
        Vector((-hx, -hy, -hz)),  # 0: L F D
        Vector(( hx, -hy, -hz)),  # 1: R F D
        Vector(( hx,  hy, -hz)),  # 2: R B D
        Vector((-hx,  hy, -hz)),  # 3: L B D
        Vector((-hx, -hy,  hz)),  # 4: L F U
        Vector(( hx, -hy,  hz)),  # 5: R F U
        Vector(( hx,  hy,  hz)),  # 6: R B U
        Vector((-hx,  hy,  hz)),  # 7: L B U
    ]
    vs = [bm.verts.new(xf @ p) for p in local_v]

    face_defs = [
        ("front",  (0, 1, 5, 4)),
        ("back",   (2, 3, 7, 6)),
        ("right",  (1, 2, 6, 5)),
        ("left",   (3, 0, 4, 7)),
        ("top",    (7, 6, 5, 4)),
        ("bottom", (0, 1, 2, 3)),
    ]
    ft = face_tiles or {}
    fo = face_opts or {}
    for fname, idxs in face_defs:
        tname = ft.get(fname, tile)
        f = bm.faces.new([vs[i] for i in idxs])
        f.smooth = False
        opts = fo.get(fname, {})
        _set_quad_uv(f, uv_layer, tname,
                     flip_u=opts.get("flip_u", False),
                     flip_v=opts.get("flip_v", False),
                     rot90=opts.get("rot90", 0))


def add_px_limb_seg(bm, uv_layer, p0, p1, w0, d0, w1=None, d1=None, front_hint=Vector((0, -1, 0)),
                    tile="basalt_plate", face_tiles=None, extend_a=0.18, extend_b=0.18):
    """Tapered 4-sided Blockbench anatomical limb segment aligned EXACTLY from p0 -> p1 with deep socket overlap!
    Eliminates sharp corner gaps between connected limb segments!
    """
    p0, p1 = Vector(p0), Vector(p1)
    if w1 is None:
        w1 = w0
    if d1 is None:
        d1 = d0
    axis = (p1 - p0)
    L = axis.length
    if L < 1e-4:
        return
    dn = axis / L
    # Extend ends deeply into the adjacent joints so limbs NEVER separate at bends!
    a = p0 - dn * extend_a
    b = p1 + dn * extend_b
    f_h = Vector(front_hint).normalized()
    if abs(dn.dot(f_h)) > 0.94:
        f_h = Vector((1, 0, 0))
    right = f_h.cross(dn).normalized()
    front = dn.cross(right).normalized()
    # Ensure `front` points generally in `front_hint` direction
    if front.dot(f_h) < 0:
        front = -front
        right = -right

    def ring_verts(center, w, d):
        hw, hd = w * 0.5, d * 0.5
        return [
            bm.verts.new(center - right * hw + front * hd),  # 0: Left-Front
            bm.verts.new(center + right * hw + front * hd),  # 1: Right-Front
            bm.verts.new(center + right * hw - front * hd),  # 2: Right-Back
            bm.verts.new(center - right * hw - front * hd),  # 3: Left-Back
        ]

    # Top ring (at a -> p0) and Bottom ring (at b -> p1)
    rt = ring_verts(a, w0, d0)
    rb = ring_verts(b, w1, d1)
    ft = face_tiles or {}
    # Faces ordered (BL, BR, TR, TL) so texture top aligns toward p0 (proximal) and bottom toward p1 (distal)!
    quads = [
        ("front",  (rb[0], rb[1], rt[1], rt[0])),
        ("right",  (rb[1], rb[2], rt[2], rt[1])),
        ("back",   (rb[2], rb[3], rt[3], rt[2])),
        ("left",   (rb[3], rb[0], rt[0], rt[3])),
        ("top",    (rt[3], rt[2], rt[1], rt[0])),
        ("bottom", (rb[0], rb[1], rb[2], rb[3])),
    ]
    for fname, vs in quads:
        try:
            f = bm.faces.new(vs)
            f.smooth = False
            _set_quad_uv(f, uv_layer, ft.get(fname, tile))
        except ValueError:
            pass


def add_px_joint_socket(bm, uv_layer, center, r_xyz, rot_euler=(0, 0, 0), core_tile="basalt_dark", glow_lava=True):
    """Articulated beveled octagonal-like Blockbench joint socket (dark armored core + optional recessed molten tendon band!)."""
    rx, ry, rz = r_xyz
    # Main dark volcanic joint housing (rotated 45° inner tendon plug + aligned outer armor sleeve!)
    add_px_box(bm, uv_layer, center, (rx, ry, rz), rot_euler, tile=core_tile)
    if glow_lava:
        add_px_box(bm, uv_layer, center, (rx * 0.88, ry * 0.88, rz * 0.88),
                   (rot_euler[0] + math.radians(22), rot_euler[1], rot_euler[2]), tile="basalt_joint_lava")


def add_px_beam(bm, uv_layer, p0, p1, w0, h0, w1=None, h1=None, up_hint=(0, 0, 1), tile="basalt_plate", alt_tile=None, segs=3, gap=0.03):
    p0, p1 = Vector(p0), Vector(p1)
    if w1 is None:
        w1 = w0
    if h1 is None:
        h1 = h0
    tang = p1 - p0
    L = tang.length
    if L < 1e-4:
        return
    right, up, fwd = _frame_from_dir(tang, Vector(up_hint))
    rot_e = Matrix((right, fwd, up)).transposed().to_4x4().to_euler("XYZ")

    # Continuous dark inner spine rod connecting all segments so ZERO tiny sliver gaps appear between beam plates!
    add_px_box(bm, uv_layer, p0.lerp(p1, 0.5), (min(w0, w1) * 0.78, L * 1.04, min(h0, h1) * 0.78), rot_e, tile="basalt_dark")

    for k in range(segs):
        t0 = k / float(segs)
        t1 = (k + 1) / float(segs)
        tm = 0.5 * (t0 + t1)
        seg_len = L / float(segs) * (1.0 - gap)
        w = w0 + (w1 - w0) * tm
        h = h0 + (h1 - h0) * tm
        ctr = p0.lerp(p1, tm)
        t_use = alt_tile if (alt_tile is not None and (k % 2 == 1)) else tile
        add_px_box(bm, uv_layer, ctr, (w, seg_len, h), rot_e, tile=t_use)


def add_px_taper(bm, uv_layer, pts, radii, tile="bone_seg", sides=4, up_hint=Vector((0, 0, 1))):
    vpts = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(vpts):
        tang = (vpts[1] - vpts[0]) if i == 0 else ((vpts[-1] - vpts[-2]) if i == len(vpts) - 1 else (vpts[i + 1] - vpts[i - 1]))
        if tang.length < 1e-5:
            tang = Vector((0, 0, 1))
        right, up, _ = _frame_from_dir(tang, up_hint)
        r = radii[i]
        rx, rz = r if isinstance(r, tuple) else (r, r)
        if i == len(vpts) - 1 and max(rx, rz) < 0.022:
            rings.append([bm.verts.new(p)])
        else:
            ring = [bm.verts.new(p + right * (math.cos((k + 0.5) * math.tau / sides) * rx) + up * (math.sin((k + 0.5) * math.tau / sides) * rz)) for k in range(sides)]
            rings.append(ring)

    u0, v0, u1, v1 = UV_REG[tile]
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        if len(r1) == 1:
            for k in range(len(r0)):
                try:
                    f = bm.faces.new([r0[k], r0[(k + 1) % len(r0)], r1[0]])
                    f.smooth = False
                    for loop, uv in zip(f.loops, [(u0, v0), (u1, v0), ((u0 + u1) * 0.5, v1)]):
                        loop[uv_layer].uv = uv
                except ValueError:
                    pass
        else:
            for k in range(sides):
                kn = (k + 1) % sides
                try:
                    f = bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
                    f.smooth = False
                    _set_quad_uv(f, uv_layer, tile)
                except ValueError:
                    pass
    if len(rings[0]) >= 3:
        try:
            f = bm.faces.new(list(reversed(rings[0])))
            f.smooth = False
            for loop in f.loops:
                loop[uv_layer].uv = ((u0 + u1) * 0.5, (v0 + v1) * 0.5)
        except ValueError:
            pass


def add_px_gem(bm, uv_layer, center, rx, ry, rz, rot_euler=(0, 0, 0), tile="magma_crystal"):
    vl = [Vector((0,-ry,0)), Vector((0,ry,0)), Vector((-rx,0,0)), Vector((rx,0,0)), Vector((0,0,rz)), Vector((0,0,-rz))]
    xf = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    vs = [bm.verts.new(xf @ v) for v in vl]
    u0, v0, u1, v1 = UV_REG[tile]
    um, vm = (u0 + u1) * 0.5, (v0 + v1) * 0.5
    for a, b, c in ((0,4,2),(0,3,4),(0,2,5),(0,5,3),(1,2,4),(1,4,3),(1,5,2),(1,3,5)):
        try:
            f = bm.faces.new([vs[a], vs[b], vs[c]])
            f.smooth = False
            for loop, uv in zip(f.loops, [(um, v0), (u1, vm), (um, v1)]):
                loop[uv_layer].uv = uv
        except ValueError:
            pass


def add_bronze_rune_buckle(bm, uv_layer, pos, tang, up_hint, size_xyz):
    right, up, fwd = _frame_from_dir(Vector(tang), Vector(up_hint))
    rot_e = Matrix((right, fwd, up)).transposed().to_4x4().to_euler("XYZ")
    add_px_box(bm, uv_layer, pos, size_xyz, rot_e, tile="bronze_rune",
               face_tiles={"front": "bronze_trim", "back": "bronze_trim"})


def make_bm():
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    return bm, uv_layer


def finish_bm(name, bm, mat):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


# ------------------------------------------------------------------
# 1. SEAMLESS BLOCKBENCH TORSO + COLLARBONE, DELTOID, PELVIS & SCAPULA SOCKETS
# ------------------------------------------------------------------
def build_torso(mat):
    bm, uv = make_bm()

    # Main Sculpted Stepped V-Prow Chest
    add_px_box(bm, uv, (0.0, -3.96, 4.10), (1.72, 2.02, 2.08), (math.radians(-8), 0, 0),
               tile="basalt_plate", face_tiles={"front": "chest_plate", "top": "basalt_plate"})
    for sx in (-1, 1):
        add_px_box(bm, uv, (sx * 0.92, -3.52, 4.18), (1.18, 1.98, 2.04),
                   (math.radians(-6), sx * math.radians(8), sx * math.radians(24)),
                   tile="basalt_plate", face_tiles={"front": "basalt_vein_a"})

    # LIGAMENT FIX #5: Armored Clavicle / Neck-to-Chest Transition Collar (eliminates flat roof ledge above sternum!)
    add_px_box(bm, uv, (0.0, -4.16, 5.04), (1.94, 1.48, 0.56), (math.radians(24), 0, 0),
               tile="crimson_scale", face_tiles={"front": "throat_scales", "top": "basalt_plate"})
    add_px_box(bm, uv, (0.0, -4.34, 4.86), (1.82, 0.42, 0.30), (math.radians(18), 0, 0), tile="bronze_trim")

    # Tapered 3-Step Armored V-Keel (recessed cleanly behind Ribs 4 & 5!)
    add_px_box(bm, uv, (0.0, -3.70, 2.92), (1.62, 1.34, 0.84), (math.radians(14), 0, 0), tile="basalt_vein_b")
    add_px_box(bm, uv, (0.0, -3.56, 2.32), (1.10, 1.12, 0.68), (math.radians(20), 0, 0), tile="basalt_plate")
    add_px_box(bm, uv, (0.0, -3.42, 1.84), (0.64, 0.88, 0.52), (math.radians(26), 0, 0), tile="basalt_dark")

    # LIGAMENT FIX #6: Continuous Chest -> Abdominal Bridge -> Waist -> Pelvis -> Sacrum Tail-Root Socket!
    add_px_box(bm, uv, (0.0, -2.86, 4.12), (2.36, 1.56, 1.98), (math.radians(-2), 0, 0), tile="basalt_plate")
    add_px_box(bm, uv, (0.0, -1.78, 4.10), (2.18, 2.08, 1.86), (math.radians(4), 0, 0),
               tile="basalt_plate", face_tiles={"left": "basalt_vein_a", "right": "basalt_vein_a"})
    # Tapered Muscular Pelvis & Rear Sacrum Bridge sloping cleanly into Tail1!
    add_px_box(bm, uv, (0.0, -0.52, 3.94), (2.16, 1.72, 1.80), (math.radians(10), 0, 0),
               tile="basalt_plate", face_tiles={"left": "basalt_vein_b", "right": "basalt_vein_b"})
    add_px_limb_seg(bm, uv, (0.0, -0.45, 4.02), (0.0, 0.42, 3.48), 1.92, 1.66, 1.76, 1.56,
                    front_hint=(0, 0, 1), tile="basalt_plate", face_tiles={"bottom": "belly_ember"}, extend_a=0.25, extend_b=0.25)

    # Continuous glowing ventral belly-ember chain linking lower chest keel -> abdomen -> hips -> tail underside!
    add_px_limb_seg(bm, uv, (0.0, -3.30, 2.50), (0.0, -2.20, 3.10), 1.24, 0.42, 1.38, 0.44,
                    front_hint=(0, 0, -1), tile="belly_ember", extend_a=0.18, extend_b=0.18)
    add_px_limb_seg(bm, uv, (0.0, -2.20, 3.10), (0.0, -0.40, 3.05), 1.38, 0.44, 1.46, 0.46,
                    front_hint=(0, 0, -1), tile="belly_ember", extend_a=0.18, extend_b=0.22)

    # 11-Facet Blazing Pixel-Crystal Magma Heart
    add_px_gem(bm, uv, (0.0, -5.06, 4.02), 0.56, 0.32, 0.76, (math.radians(-10), 0, 0), "magma_crystal")
    add_px_gem(bm, uv, (0.0, -5.22, 4.02), 0.32, 0.26, 0.46, (math.radians(-10), 0, 0), "magma_crystal")
    for dx, dz in ((-0.30, 0.26), (0.30, 0.26), (-0.30, -0.26), (0.30, -0.26)):
        add_px_gem(bm, uv, (dx, -5.04, 4.02 + dz), 0.16, 0.18, 0.22, (math.radians(-10), dx * 0.45, 0), "magma_crystal")

    # Continuous Uninterrupted Forged-Bronze Pixel-Rune Dorsal Spine (Neck -> Back -> Sacrum!)
    back_verts = [
        (0.0, -2.92, 5.42),
        (0.0, -2.28, 5.34),
        (0.0, -1.64, 5.22),
        (0.0, -1.00, 5.10),
        (0.0, -0.36, 4.98),
        (0.0,  0.22, 4.62),  # Sacrum transition vertebra bridging smoothly into Tail1!
    ]
    for idx_v, pv in enumerate(back_verts):
        tang = Vector((0, 1, -0.45 if idx_v == 5 else (-0.12 if idx_v == 4 else -0.04)))
        add_bronze_rune_buckle(bm, uv, pv, tang, (0, 0, 1), (0.68, 0.48, 0.38))

    for sx in (-1, 1):
        # LIGAMENT FIX #1: Muscular Deltoid Shoulder Socket linking torso chest cleanly into foreleg upper arm!
        add_px_box(bm, uv, (sx * 1.48, -3.02, 4.28), (1.12, 1.56, 1.52),
                   (math.radians(-6), sx * math.radians(10), 0), tile="basalt_dark")
        add_px_box(bm, uv, (sx * 1.62, -2.98, 4.38), (0.96, 1.44, 1.38),
                   (math.radians(-8), sx * math.radians(14), 0), tile="basalt_plate")

        # LIGAMENT FIX #7: Armored Back Scapula Wing-Socket Mount (bolts the wing shoulder solidly to the spine!)
        add_px_box(bm, uv, (sx * 0.96, -2.14, 5.14), (0.86, 1.06, 0.88),
                   (math.radians(12), sx * math.radians(22), sx * math.radians(-18)), tile="basalt_dark")
        add_px_box(bm, uv, (sx * 1.08, -2.02, 5.24), (0.74, 0.78, 0.74),
                   (math.radians(14), sx * math.radians(28), sx * math.radians(-18)), tile="bronze_trim")

        # LIGAMENT FIX #4: Sculpted Pelvis Hip-Socket Transition (replaces flat vertical hip cliff in Back view!)
        add_px_limb_seg(bm, uv, (sx * 0.85, -0.52, 4.02), (sx * 1.52, -0.48, 3.84), 1.48, 1.58, 1.24, 1.38,
                        front_hint=(0, -1, 0), tile="basalt_plate", extend_a=0.18, extend_b=0.18)

        # 3-Tier Shingled Crimson Shoulder Pauldrons hugging tightly over the Deltoid Socket!
        for tier, (px, py, pz, sw, sl, sh, r_y) in enumerate((
            (1.62, -3.14, 4.98, 0.90, 1.68, 0.50, 16),
            (1.82, -3.00, 4.52, 0.86, 1.56, 0.48, 22),
            (1.96, -2.86, 4.06, 0.80, 1.40, 0.44, 26),
        )):
            t_p = "crimson_cracked" if tier == 1 else "crimson_scale"
            add_px_box(bm, uv, (sx * px, py, pz), (sw, sl, sh),
                       (math.radians(-6), sx * math.radians(r_y), sx * math.radians(-8)), tile=t_p)

        # Forged-Bronze Shoulder Crown + Anchored Scapula Socket + 2 Bone Shoulder Crest Spikes!
        add_px_box(bm, uv, (sx * 1.44, -3.16, 5.34), (0.70, 0.84, 0.36), (0, sx * math.radians(10), 0), tile="bronze_rune")
        add_px_taper(bm, uv, [(sx * 1.48, -3.18, 5.34), (sx * 1.78, -2.86, 5.82), (sx * 1.92, -2.48, 6.24)], [0.22, 0.13, 0.015], "bone_seg")
        add_px_taper(bm, uv, [(sx * 1.22, -2.64, 5.38), (sx * 1.46, -2.24, 5.86), (sx * 1.60, -1.82, 6.24)], [0.20, 0.12, 0.015], "bone_seg")

        # Clean Streamlined Horizontal-Layered Blockbench Flank Armor Plates hugging the torso smoothly!
        for fy, fz, fx, fw, fl, fh, ftile in (
            (-2.34, 4.28, 1.20, 0.30, 0.94, 0.64, "crimson_scale"),
            (-1.46, 4.18, 1.16, 0.30, 0.94, 0.62, "basalt_plate"),
            (-0.62, 4.08, 1.18, 0.30, 0.86, 0.60, "crimson_scale"),
            (-1.90, 3.60, 1.10, 0.28, 0.92, 0.54, "basalt_vein_a"),
            (-1.04, 3.52, 1.12, 0.28, 0.88, 0.54, "crimson_cracked"),
        ):
            add_px_box(bm, uv, (sx * fx, fy, fz), (fw, fl, fh), (math.radians(-6), sx * math.radians(10), 0), tile=ftile)

        # 3 HERO SMILE-CURVED SEGMENTED PIXEL-BONE RIBS (anchored solidly at BOTH sternum clasps & shoulder clasps!)
        rib_specs = [
            (4.56, 5.24, -5.26, -3.36, 1.76, 0.165),
            (4.02, 4.68, -5.34, -3.20, 1.86, 0.175),
            (3.44, 4.06, -5.18, -3.06, 1.70, 0.160),
        ]
        for zi, zo, yi, yo, xm, th in rib_specs:
            rpts, rrads = [], []
            for st in range(7):
                t = st / 6.0
                ang = t * math.pi * 0.62
                px = sx * (0.44 + (xm - 0.44) * math.sin(ang * 1.15))
                py = yi + (yo - yi) * (1.0 - math.cos(ang))
                pz = zi + (zo - zi) * (t ** 1.15)
                rpts.append((px, py, pz))
                if st == 0:
                    rrads.append((th * 0.30, th * 0.42))
                elif st == 6:
                    rrads.append((th * 0.52, th * 0.68))
                else:
                    b = 0.88 + 0.18 * math.sin(t * math.pi)
                    rrads.append((th * b * 0.90, th * b * 1.06))
            add_px_taper(bm, uv, rpts, rrads, "bone_seg", sides=4)
            for kn_i in (2, 4):
                p_kn = Vector(rpts[kn_i])
                tg_kn = (Vector(rpts[kn_i + 1]) - Vector(rpts[kn_i - 1])).normalized()
                rr_kn, ru_kn, rf_kn = _frame_from_dir(tg_kn, Vector((0, 0, 1)))
                re_kn = Matrix((rr_kn, rf_kn, ru_kn)).transposed().to_4x4().to_euler("XYZ")
                add_px_box(bm, uv, p_kn, (th * 2.15, 0.13, th * 2.25), re_kn, tile="bronze_trim")
            # Anchored outer shoulder clasp
            p_end = Vector(rpts[-1])
            tg_end = (Vector(rpts[-1]) - Vector(rpts[-2])).normalized()
            rr_e, ru_e, rf_e = _frame_from_dir(tg_end, Vector((0, 0, 1)))
            re_e = Matrix((rr_e, rf_e, ru_e)).transposed().to_4x4().to_euler("XYZ")
            add_px_box(bm, uv, p_end, (th * 2.45, 0.30, th * 2.55), re_e, tile="basalt_dark")

        # 2 PROUD LOWER V-CHEVRON KEEL RIBS + sternal clasp!
        for zi, zo, yi, yo, xm, th in (
            (2.88, 3.44, -4.96, -3.36, 1.42, 0.142),
            (2.34, 2.90, -4.60, -3.20, 1.08, 0.128),
        ):
            rpts_k = [
                (sx * 0.18, yi, zi),
                (sx * (xm * 0.56), yi + (yo - yi) * 0.28, zi + (zo - zi) * 0.36),
                (sx * (xm * 0.90), yi + (yo - yi) * 0.68, zi + (zo - zi) * 0.72),
                (sx * xm, yo, zo),
            ]
            add_px_taper(bm, uv, rpts_k, [(th * 0.45, th * 0.55), (th, th * 1.12), (th * 0.92, th * 1.05), (th * 0.45, th * 0.55)], "bone_seg", sides=4)

        if sx == 1:
            add_px_taper(bm, uv, [(0, -4.44, 2.40), (0, -4.08, 1.94), (0, -3.76, 1.56)], [0.24, 0.16, 0.015], "bone_seg", sides=4)

        # ICONIC GIANT CURVED REAR SHOULDER BONE BLADE anchored solidly into a forged bronze-basalt scapula boss!
        add_px_box(bm, uv, (sx * 1.38, -2.28, 5.20), (0.48, 0.56, 0.48), (math.radians(-16), sx * math.radians(18), 0), tile="bronze_trim")
        add_px_taper(bm, uv, [
            (sx * 1.36, -2.28, 5.24),
            (sx * 1.92, -1.64, 4.58),
            (sx * 2.00, -1.50, 3.82),
            (sx * 1.68, -1.70, 3.06),
        ], [(0.20, 0.28), (0.23, 0.33), (0.17, 0.25), (0.015, 0.015)], "bone_seg", sides=4)

        for pv in back_verts:
            add_px_taper(bm, uv, [
                (sx * 0.38, pv[1] - 0.05, pv[2] - 0.06),
                (sx * 0.46, pv[1] + 0.34, pv[2] + 0.44),
                (sx * 0.32, pv[1] + 0.82, pv[2] + 0.68),
            ], [0.18, 0.11, 0.015], "bone_seg", sides=4)

    return [finish_bm("Dragon_Torso", bm, mat)]


# ------------------------------------------------------------------
# 2. SEAMLESS ARTICULATED S-NECK (DEEP CHEST & SKULL PIVOT PLUGS!)
# ------------------------------------------------------------------
def build_neck(mat):
    bm, uv = make_bm()
    neck_pts = [
        Vector((0, -4.18, 4.78)),  # Extended slightly down into chest clavicle socket!
        Vector((0, -3.65, 5.65)),
        Vector((0, -3.45, 6.38)),
        Vector((0, -3.72, 6.98)),
        Vector((0, -4.32, 7.34)),  # Extended seamlessly into rear cranium socket!
    ]
    neck_w = [1.80, 1.56, 1.38, 1.24, 1.18]
    neck_d = [1.72, 1.48, 1.32, 1.18, 1.14]

    # Build S-neck with tapered interlocking `add_px_limb_seg` so EVERY neck bend is 100% seamless!
    for i in range(len(neck_pts) - 1):
        p0, p1 = neck_pts[i], neck_pts[i + 1]
        pm = p0.lerp(p1, 0.5)
        tang = (p1 - p0).normalized()
        dm = 0.5 * (neck_d[i] + neck_d[i + 1])
        wm = 0.5 * (neck_w[i] + neck_w[i + 1])
        add_px_limb_seg(
            bm, uv, p0, p1, neck_w[i], neck_d[i], neck_w[i + 1], neck_d[i + 1],
            front_hint=(0, -1, 0), tile="crimson_scale",
            face_tiles={
                "front": "throat_scales",
                "back":  "basalt_plate",
                "left":  "crimson_cracked" if (i % 2 == 0) else "crimson_scale",
                "right": "crimson_cracked" if (i % 2 == 0) else "crimson_scale",
            },
            extend_a=0.20, extend_b=0.20
        )
        # Intervertebral dark tendon plug at each neck curve joint!
        if i > 0:
            add_px_box(bm, uv, p0, (neck_w[i] * 0.94, neck_d[i] * 0.94, 0.36), (0, 0, 0), tile="basalt_dark")

        add_bronze_rune_buckle(bm, uv, pm + Vector((0, dm * 0.54, 0)), tang, (0, 1, 0.2), (0.50, 0.38, 0.32))

        for sub in (0.28, 0.78):
            ps = p0.lerp(p1, sub)
            bp = ps + Vector((0, dm * 0.52, 0))
            add_px_taper(bm, uv, [bp, bp + Vector((0, 0.44, 0.16)), bp + Vector((0, 0.80, 0.18))], [0.16, 0.095, 0.012], "crimson_scale", sides=4)
            for sx in (-1, 1):
                sp0 = ps + Vector((sx * wm * 0.48, dm * 0.28, 0))
                sp1 = sp0 + Vector((sx * 0.24, 0.60, -0.06))
                add_px_taper(bm, uv, [sp0, sp0.lerp(sp1, 0.5) + Vector((0, 0, 0.05)), sp1], [0.17, 0.10, 0.012], "crimson_scale", sides=4)

    return [finish_bm("Dragon_Neck", bm, mat)]


# ------------------------------------------------------------------
# 3. ICONIC PIXEL-ART DRAGON SKULL + OCCIPITAL HOOD + JAW HINGE CONDYLE + ANTLER SOCKETS
# ------------------------------------------------------------------
def build_head_and_jaw(mat):
    bm_h, uv_h = make_bm()

    # Main Dragon Cranium Box (ONE SINGLE wrap-around predatory pixel-art eye!)
    add_px_box(bm_h, uv_h, (0.0, -4.68, 7.42), (1.36, 1.38, 0.94), (math.radians(-4), 0, 0),
               tile="basalt_plate",
               face_tiles={
                   "right": "head_side",
                   "left":  "head_side",
                   "top":   "head_top",
                   "front": "cranium_front",
                   "back":  "crimson_scale",
                   "bottom": "basalt_dark",
               },
               face_opts={"left": {"flip_u": True}})

    # LIGAMENT FIX #5: Armored Occipital Neck Hood & Jaw-Hinge Condyle Socket connecting skull cleanly into S-neck & jaw!
    add_px_box(bm_h, uv_h, (0.0, -4.02, 7.36), (1.28, 0.72, 0.86), (math.radians(-16), 0, 0),
               tile="crimson_scale", face_tiles={"top": "crimson_scale", "back": "basalt_plate"})
    for sx in (-1, 1):
        # Armored Jaw-Hinge Condyle Capsule at the exact jaw bone pivot (Y=-4.35, Z=6.78) so jaw never floats when opening!
        add_px_box(bm_h, uv_h, (sx * 0.52, -4.32, 6.82), (0.38, 0.66, 0.54), (math.radians(-8), 0, 0), tile="basalt_dark")
        add_px_box(bm_h, uv_h, (sx * 0.64, -4.34, 6.84), (0.20, 0.42, 0.36), (0, 0, 0), tile="bronze_trim")

    # Tapered Snout Box overlapped cleanly into the cranium front!
    add_px_box(bm_h, uv_h, (0.0, -5.68, 7.20), (0.94, 1.20, 0.64), (math.radians(-6), 0, 0),
               tile="basalt_plate",
               face_tiles={
                   "front": "head_front",
                   "top":   "head_top",
                   "left":  "basalt_plate",
                   "right": "basalt_plate",
                   "bottom": "basalt_dark",
               })

    # Sleek 3D Angled Crimson Dragon-Scale V-Brow Ridges
    for sx in (-1, 1):
        add_px_box(bm_h, uv_h, (sx * 0.58, -4.88, 7.82), (0.38, 0.98, 0.24),
                   (math.radians(-14), sx * math.radians(-16), sx * math.radians(10)), tile="crimson_scale")

    add_px_taper(bm_h, uv_h, [(0, -4.42, 7.82), (0, -4.06, 8.36), (0, -3.70, 8.84)], [0.20, 0.11, 0.012], "obsidian_claw", sides=4)

    for sx in (-1, 1):
        for p0, p1, r0 in (
            ((sx * 0.60, -4.34, 7.36), (sx * 1.30, -3.86, 7.44), 0.13),
            ((sx * 0.62, -4.26, 7.08), (sx * 1.26, -3.80, 7.02), 0.12),
            ((sx * 0.56, -4.22, 6.80), (sx * 1.06, -3.78, 6.66), 0.10),
        ):
            add_px_taper(bm_h, uv_h, [p0, Vector(p0).lerp(Vector(p1), 0.55), p1], [r0, r0 * 0.50, 0.01], "bone_seg", sides=4)

        add_px_taper(bm_h, uv_h, [
            (sx * 0.35, -5.98, 6.90),
            (sx * 0.37, -6.04, 6.46),
            (sx * 0.33, -5.94, 5.98),
            (sx * 0.27, -5.78, 5.62),
        ], [0.105, 0.084, 0.050, 0.008], "ivory_fang", sides=4)
        add_px_taper(bm_h, uv_h, [
            (sx * 0.47, -5.50, 6.92),
            (sx * 0.50, -5.50, 6.52),
            (sx * 0.47, -5.46, 6.14),
            (sx * 0.43, -5.40, 5.84),
        ], [0.098, 0.080, 0.046, 0.008], "ivory_fang", sides=4)

        for ty in (-5.24, -5.02, -4.80, -4.58):
            add_px_taper(bm_h, uv_h, [(sx * 0.42, ty, 6.92), (sx * 0.43, ty, 6.68)], [0.048, 0.008], "ivory_fang", sides=4)
        for ix in (0.09, 0.20):
            add_px_taper(bm_h, uv_h, [(sx * ix, -6.14, 6.88), (sx * ix, -6.15, 6.66)], [0.038, 0.008], "ivory_fang", sides=4)

        # LIGAMENT FIX #9: Obsidian Antler Skull Pedicel Base Sockets + Solid Branch Fork Connectors!
        ant_main = [
            (sx * 0.42, -4.42, 7.82),
            (sx * 1.04, -3.94, 8.36),
            (sx * 1.64, -3.58, 8.60),
            (sx * 1.50, -2.90, 9.50),
            (sx * 0.64, -2.12, 10.30),
        ]
        # Anchored bronze-basalt skull pedicel collar at antler root!
        add_px_box(bm_h, uv_h, (sx * 0.44, -4.42, 7.84), (0.50, 0.52, 0.34), (math.radians(-16), sx * math.radians(-22), 0), tile="basalt_dark")
        for k in range(len(ant_main) - 2):
            r_a = 0.44 - k * 0.06
            r_b = 0.38 - k * 0.06
            add_px_beam(bm_h, uv_h, ant_main[k], ant_main[k + 1], r_a, r_a * 0.92, r_b, r_b * 0.92,
                        up_hint=(0, 0, 1), tile="obsidian_claw", alt_tile="basalt_plate", segs=2, gap=0.03)
            # Solid corner knuckle block at every antler bend/fork so zero V-notch opens!
            add_px_box(bm_h, uv_h, ant_main[k + 1], (r_b * 1.02, r_b * 1.02, r_b * 1.02), (0, 0, 0), tile="basalt_dark")
        add_px_taper(bm_h, uv_h, [ant_main[-2], ant_main[-1]], [0.18, 0.015], "obsidian_claw", sides=4)

        add_px_beam(bm_h, uv_h, ant_main[2], (sx * 2.04, -3.48, 8.86), 0.28, 0.26, 0.20, 0.20, tile="obsidian_claw", segs=1)
        add_px_box(bm_h, uv_h, (sx * 2.04, -3.48, 8.86), (0.22, 0.22, 0.22), (0, 0, 0), tile="basalt_dark")
        add_px_taper(bm_h, uv_h, [(sx * 2.04, -3.48, 8.86), (sx * 1.94, -3.34, 9.46)], [0.15, 0.015], "obsidian_claw", sides=4)

        add_px_beam(bm_h, uv_h, (sx * 0.80, -4.00, 8.28), (sx * 0.72, -3.58, 8.98), 0.26, 0.24, 0.18, 0.18, tile="obsidian_claw", segs=1)
        add_px_box(bm_h, uv_h, (sx * 0.72, -3.58, 8.98), (0.20, 0.20, 0.20), (0, 0, 0), tile="basalt_dark")
        add_px_taper(bm_h, uv_h, [(sx * 0.72, -3.58, 8.98), (sx * 0.22, -3.24, 9.54)], [0.14, 0.015], "obsidian_claw", sides=4)

        add_px_beam(bm_h, uv_h, (sx * 0.68, -4.16, 8.04), (sx * 1.14, -3.16, 8.22), 0.30, 0.26, 0.22, 0.20, tile="obsidian_claw", alt_tile="basalt_plate", segs=2)
        add_px_taper(bm_h, uv_h, [(sx * 1.14, -3.16, 8.22), (sx * 1.22, -2.42, 8.50), (sx * 1.00, -1.90, 9.00)], [0.16, 0.105, 0.015], "obsidian_claw", sides=4)

    obj_head = finish_bm("Dragon_Head", bm_h, mat)

    # Articulated Lower Jaw WITH ascending mandibular hinge rami plugging cleanly into the skull jaw-hinge socket!
    bm_j, uv_j = make_bm()
    add_px_box(bm_j, uv_j, (0.0, -5.02, 6.56), (0.82, 1.76, 0.36), (math.radians(-4), 0, 0),
               tile="jaw_side", face_tiles={"top": "basalt_joint_lava", "bottom": "bone_seg", "front": "bone_seg"})
    add_px_box(bm_j, uv_j, (0.0, -5.82, 6.50), (0.64, 0.42, 0.30), (math.radians(-6), 0, 0),
               tile="bone_seg", face_tiles={"top": "basalt_joint_lava"})
    # Ascending jaw-hinge rami on both sides plugging up into the cranium jaw condyle!
    for sx in (-1, 1):
        add_px_box(bm_j, uv_j, (sx * 0.38, -4.34, 6.76), (0.24, 0.48, 0.46), (math.radians(12), 0, 0), tile="bone_seg")
        for ty in (-5.72, -5.48, -5.24, -5.00, -4.76):
            add_px_taper(bm_j, uv_j, [(sx * 0.24, ty, 6.72), (sx * 0.25, ty, 6.92)], [0.038, 0.006], "ivory_fang", sides=4)
        add_px_taper(bm_j, uv_j, [(sx * 0.28, -4.55, 6.46), (sx * 0.34, -4.16, 6.24)], [0.11, 0.012], "bone_seg", sides=4)
    obj_jaw = finish_bm("Dragon_Jaw", bm_j, mat)

    return [obj_head], [obj_jaw]


# ------------------------------------------------------------------
# 4. COLOSSAL 3-BAY PIXEL-ART WINGS WITH SOLID KNUCKLE SOCKETS & BODY-ANCHORED MEMBRANE!
# ------------------------------------------------------------------
def build_wing(side, mat):
    s = side
    p_shldr = Vector((s * 0.92, -2.12, 5.20))  # Embedded cleanly inside the scapula socket mount!
    p_elbow = Vector((s * 2.25, -0.78, 6.62))
    p_wrist = Vector((s * 2.90, -1.25, 9.36))

    arch_pts = [
        p_wrist,
        Vector((s * 4.55,  0.18, 9.48)),
        Vector((s * 5.95,  1.58, 8.62)),
        Vector((s * 6.88,  2.92, 7.15)),
        Vector((s * 7.28,  3.88, 5.22)),
        Vector((s * 7.05,  4.38, 3.12)),
    ]
    f1_pts = [
        p_wrist + Vector((s * 0.12, 0.14, -0.18)),
        Vector((s * 3.76,  0.02, 8.12)),
        Vector((s * 4.18,  0.95, 6.50)),
        Vector((s * 4.35,  1.52, 5.24)),
        Vector((s * 4.28,  1.68, 4.48)),
    ]
    f2_pts = [
        Vector((s * 3.76,  0.02, 8.12)),
        Vector((s * 4.92,  1.24, 7.68)),
        Vector((s * 5.58,  2.35, 6.64)),
        Vector((s * 5.88,  3.12, 5.32)),
        Vector((s * 5.75,  3.52, 4.36)),
    ]
    # LIGAMENT FIX #7: Anchor trailing wing root firmly INSIDE the torso flank socket!
    p_hip_att = Vector((s * 1.05, -0.82, 4.58))

    bm, uv = make_bm()

    arm_pts = [
        p_shldr,
        p_shldr.lerp(p_elbow, 0.5) + Vector((0, 0.10, -0.05)),
        p_elbow,
        p_elbow.lerp(p_wrist, 0.5) + Vector((s * 0.14, 0.08, 0.04)),
        p_wrist,
    ]
    arm_w = [0.68, 0.60, 0.62, 0.56, 0.60]
    for i in range(len(arm_pts) - 1):
        add_px_beam(bm, uv, arm_pts[i], arm_pts[i + 1], arm_w[i], arm_w[i] * 0.92, arm_w[i + 1], arm_w[i + 1] * 0.92,
                    up_hint=(0, -1, 1), tile="basalt_plate", alt_tile="basalt_vein_b", segs=3)

    # Solid Knuckle Joint Connector Blocks flush with wing spar width + Forged-Bronze Wrist Joint Cap!
    add_px_box(bm, uv, p_shldr, (0.66, 0.66, 0.66), (0, 0, 0), tile="basalt_dark")
    add_px_box(bm, uv, p_elbow, (0.62, 0.62, 0.62), (0, 0, 0), tile="basalt_dark")
    add_px_box(bm, uv, p_wrist, (0.54, 0.54, 0.56), (0, 0, 0), tile="basalt_dark")
    add_bronze_rune_buckle(bm, uv, p_wrist, arch_pts[1] - p_wrist, (0, 0, 1), (0.60, 0.46, 0.60))
    add_px_box(bm, uv, f1_pts[1], (0.44, 0.44, 0.44), (0, 0, 0), tile="basalt_dark")

    arch_w = [0.54, 0.50, 0.44, 0.38, 0.30, 0.14]
    for i in range(len(arch_pts) - 2):
        add_px_beam(bm, uv, arch_pts[i], arch_pts[i + 1], arch_w[i], arch_w[i] * 1.05, arch_w[i + 1], arch_w[i + 1] * 1.05,
                    up_hint=(0, 0, 1), tile="basalt_plate", alt_tile="basalt_vein_a", segs=3)
    add_px_taper(bm, uv, [arch_pts[-2], arch_pts[-1]], [0.18, 0.015], "crimson_scale", sides=4)

    for f_pts, f_w in ((f1_pts, [0.38, 0.34, 0.28, 0.22]), (f2_pts, [0.34, 0.30, 0.26, 0.20])):
        for i in range(len(f_pts) - 2):
            add_px_beam(bm, uv, f_pts[i], f_pts[i + 1], f_w[i], f_w[i] * 0.92, f_w[i + 1], f_w[i + 1] * 0.92,
                        up_hint=(s, -0.4, 0.5), tile="basalt_plate", segs=3)
        add_px_taper(bm, uv, [f_pts[-2], f_pts[-1]], [0.16, 0.015], "crimson_scale", sides=4)

    for idx_b in (1, 2, 3):
        add_bronze_rune_buckle(bm, uv, arm_pts[idx_b], arm_pts[idx_b + 1] - arm_pts[idx_b - 1], (0, -1, 1), (0.70, 0.48, 0.70))
    for idx_b in (1, 2, 3, 4):
        sc = 1.06 - idx_b * 0.11
        add_bronze_rune_buckle(bm, uv, arch_pts[idx_b], arch_pts[idx_b + 1] - arch_pts[idx_b - 1], (0, 0, 1), (0.60 * sc, 0.44 * sc, 0.62 * sc))
    for f_pts, b_idxs in ((f1_pts, (1, 2, 3)), (f2_pts, (1, 2, 3))):
        for bi in b_idxs:
            sc = 0.96 - bi * 0.12
            add_bronze_rune_buckle(bm, uv, f_pts[bi], f_pts[bi + 1] - f_pts[bi - 1], (s, -0.4, 0.5), (0.46 * sc, 0.36 * sc, 0.46 * sc))

    add_px_taper(bm, uv, [
        p_elbow + Vector((-s * 0.12, -0.12, 0.22)),
        p_elbow + Vector((-s * 0.26, -0.68, 0.92)),
        p_elbow + Vector((-s * 0.38, -1.32, 1.48)),
    ], [0.28, 0.16, 0.015], "bone_seg", sides=4)
    add_px_taper(bm, uv, [p_wrist, p_wrist + Vector((-s * 0.18, -0.58, 0.24)), p_wrist + Vector((-s * 0.38, -1.16, 0.28))], [0.28, 0.16, 0.015], "bone_seg", sides=4)
    add_px_taper(bm, uv, [p_wrist + Vector((0, 0.05, -0.44)), p_wrist + Vector((-s * 0.10, -0.48, -0.34)), p_wrist + Vector((-s * 0.22, -0.94, -0.34))], [0.22, 0.12, 0.015], "bone_seg", sides=4)

    def build_pixel_wing_bay(chain_a, chain_b, tile_name="wing_bay_1", n_u=10, n_v=9, tatter_seed=1, scallop_h=1.25):
        def sample_ch(ch, t):
            ft = t * (len(ch) - 1)
            i0 = min(int(ft), len(ch) - 2)
            return ch[i0].lerp(ch[i0 + 1], ft - i0)

        grid_f, grid_b = [], []
        thick = 0.042
        mid_a, mid_b = sample_ch(chain_a, 0.5), sample_ch(chain_b, 0.5)
        bnorm = (mid_b - mid_a).cross(mid_a - chain_a[0])
        bnorm = bnorm.normalized() if bnorm.length > 1e-5 else Vector((0, 1, 0))

        for iv in range(n_v + 1):
            vf = iv / float(n_v)
            pa, pb = sample_ch(chain_a, vf), sample_ch(chain_b, vf)
            rf, rb = [], []
            for iu in range(n_u + 1):
                uf = iu / float(n_u)
                p = pa.lerp(pb, uf)
                if vf > 0.48:
                    we = (vf - 0.48) / 0.52
                    scallop = math.sin(uf * math.pi) * scallop_h * (we ** 1.35)
                    rip = (0.38 * math.sin(uf * math.pi * 5.0 + tatter_seed * 2.3) + 0.18 * math.cos(uf * math.pi * 9.0 + tatter_seed)) * (we ** 2.0) * math.sin(uf * math.pi)
                    p = p + Vector((0, 0, scallop + rip))
                billow = math.sin(uf * math.pi) * math.sin(vf * math.pi) * 0.12
                pc = p + bnorm * billow
                rf.append(bm.verts.new(pc + bnorm * thick))
                rb.append(bm.verts.new(pc - bnorm * thick))
            grid_f.append(rf); grid_b.append(rb)

        u0, v0, u1, v1 = UV_REG[tile_name]
        def map_uv(iu, iv):
            uf = iu / float(n_u)
            vf = iv / float(n_v)
            return (u0 + (u1 - u0) * uf, v1 - (v1 - v0) * vf)

        for iv in range(n_v):
            for iu in range(n_u):
                if iv == n_v - 1 and iu == n_u // 2 and tatter_seed in (1, 2):
                    continue
                uv_bl = map_uv(iu, iv + 1)
                uv_br = map_uv(iu + 1, iv + 1)
                uv_tr = map_uv(iu + 1, iv)
                uv_tl = map_uv(iu, iv)
                try:
                    ff = bm.faces.new([grid_f[iv][iu], grid_f[iv][iu + 1], grid_f[iv + 1][iu + 1], grid_f[iv + 1][iu]])
                    ff.smooth = False
                    for loop, uvp in zip(ff.loops, [uv_tl, uv_tr, uv_br, uv_bl]):
                        loop[uv].uv = uvp
                except ValueError:
                    pass
                try:
                    fb = bm.faces.new([grid_b[iv][iu], grid_b[iv + 1][iu], grid_b[iv + 1][iu + 1], grid_b[iv][iu + 1]])
                    fb.smooth = False
                    for loop, uvp in zip(fb.loops, [uv_tl, uv_bl, uv_br, uv_tr]):
                        loop[uv].uv = uvp
                except ValueError:
                    pass

        for iu in range(n_u):
            if iu == n_u // 2 and tatter_seed in (1, 2):
                continue
            try:
                fe = bm.faces.new([grid_f[n_v][iu], grid_f[n_v][iu + 1], grid_b[n_v][iu + 1], grid_b[n_v][iu]])
                fe.smooth = False
                _set_quad_uv(fe, uv, "basalt_dark")
            except ValueError:
                pass

    build_pixel_wing_bay(arch_pts[1:], f2_pts, tile_name="wing_bay_1", n_u=10, n_v=9, tatter_seed=1, scallop_h=1.28)
    build_pixel_wing_bay(f2_pts, f1_pts[1:],   tile_name="wing_bay_2", n_u=9,  n_v=9, tatter_seed=2, scallop_h=1.12)
    build_pixel_wing_bay(f1_pts, [p_wrist + Vector((-s * 0.05, 0.16, -0.36)), p_elbow, p_hip_att], tile_name="wing_bay_1", n_u=9, n_v=8, tatter_seed=3, scallop_h=0.88)
    build_pixel_wing_bay([p_wrist, arch_pts[1]], [p_wrist, f1_pts[1]], tile_name="crimson_scale", n_u=4, n_v=4, tatter_seed=4, scallop_h=0.0)

    return [finish_bm(f"Dragon_Wing_{'R' if s > 0 else 'L'}", bm, mat)]


# ------------------------------------------------------------------
# 5. SEAMLESS ARTICULATED FORE & HIND LEGS + SLOPING INSTEP 4-TOE PAWS
#    (ZERO elbow V-notch, ZERO wrist shelf, ZERO knee/hock gaps, ZERO flat hip cliff!)
# ------------------------------------------------------------------
def add_blockbench_paw(bm, uv, paw_center, scale=1.0, yaw_deg=0.0):
    pc = Vector(paw_center)
    rot_z = Matrix.Rotation(math.radians(yaw_deg), 4, "Z")
    def xf(pt):
        return pc + (rot_z @ Vector(pt)) * scale

    # Grounded basalt heel + sloped instep bridge flowing cleanly from ankle cuff into all 4 separated toes!
    add_px_box(bm, uv, xf((0.0, 0.24, 0.46)), (1.66 * scale, 1.32 * scale, 0.92 * scale), (0, 0, math.radians(yaw_deg)),
               tile="basalt_plate", face_tiles={"bottom": "basalt_dark"})
    # Sloped carpal/tarsal instep armor plate seamlessly linking the ankle cuff to the 4 toe knuckles!
    add_px_box(bm, uv, xf((0.0, -0.02, 0.84)), (1.58 * scale, 1.18 * scale, 0.46 * scale),
               (math.radians(-16), 0, math.radians(yaw_deg)), tile="basalt_plate")

    toe_specs = [(-0.70, -0.22, 16.0, 0.88), (-0.23, -0.38, 5.0, 1.06), (0.23, -0.38, -5.0, 1.06), (0.70, -0.22, -16.0, 0.88)]
    for tx, ty, sp_deg, lsc in toe_specs:
        t_ang = math.radians(yaw_deg + sp_deg)
        dir_f = Vector((-math.sin(t_ang), -math.cos(t_ang), 0.0))
        kp = xf((tx, ty, 0.58))

        add_px_box(bm, uv, kp + dir_f * (-0.06 * scale) + Vector((0, 0, -0.18 * scale)),
                   (0.42 * scale, 0.72 * scale, 0.78 * scale), (0, 0, t_ang), tile="basalt_plate")
        add_px_box(bm, uv, kp + Vector((0, 0, 0.30 * scale)),
                   (0.44 * scale, 0.56 * scale, 0.22 * scale), (math.radians(-14), 0, t_ang),
                   tile="bronze_trim", face_tiles={"top": "bronze_rune"})

        c0 = kp + dir_f * (0.22 * scale) + Vector((0, 0, 0.18 * scale))
        c1 = kp + dir_f * (0.68 * scale * lsc) + Vector((0, 0, 0.05 * scale))
        c2 = kp + dir_f * (0.98 * scale * lsc) + Vector((0, 0, -0.28 * scale))
        c3 = kp + dir_f * (1.08 * scale * lsc) + Vector((0, 0, -0.58 * scale))
        add_px_taper(bm, uv, [c0, c1, c2, c3],
                     [(0.22 * scale, 0.34 * scale), (0.19 * scale, 0.28 * scale), (0.12 * scale, 0.18 * scale), (0.018, 0.018)],
                     "obsidian_claw", sides=4)


def build_foreleg(side, mat):
    s = side
    p_shldr = Vector((s * 1.84, -2.95, 4.42))
    p_elbow = Vector((s * 2.15, -2.55, 3.00))
    p_wrist = Vector((s * 2.58, -4.18, 1.38))
    p_paw   = Vector((s * 2.72, -4.58, 0.00))

    bm, uv = make_bm()

    # LIGAMENT FIX #1: Deep Deltoid Shoulder Socket Plug (extends into torso chest so Idle heave NEVER opens a gap!)
    add_px_limb_seg(bm, uv, (s * 1.28, -3.02, 4.38), p_shldr, 1.38, 1.44, 1.38, 1.42,
                    front_hint=(0, -1, 0), tile="basalt_dark", extend_a=0.22, extend_b=0.18)

    # LIGAMENT FIX #2: True Tapered Axis-Aligned Upper Arm (`p_shldr -> p_elbow`) extended deeply into BOTH shoulder & elbow sockets!
    add_px_limb_seg(bm, uv, p_shldr, p_elbow, 1.42, 1.44, 1.36, 1.38,
                    front_hint=(0, -1, 0), tile="basalt_plate",
                    face_tiles={"left": "basalt_vein_b", "right": "basalt_vein_b"},
                    extend_a=0.30, extend_b=0.32)

    # True 3-Layer Articulated Elbow Socket (dark tendon joint + subtle inner lava fold + wrap-around bronze hinge guard!)
    add_px_joint_socket(bm, uv, p_elbow, (1.32, 1.34, 1.18), (math.radians(-18), 0, 0), core_tile="basalt_dark", glow_lava=True)
    # Front inner-elbow armored tendon bridge eliminating any V-notch crease!
    add_px_box(bm, uv, p_elbow + Vector((0, -0.34, -0.18)), (1.28, 0.72, 0.76), (math.radians(32), 0, 0),
               tile="basalt_dark", face_tiles={"front": "basalt_joint_lava"})

    # True Tapered Axis-Aligned Crimson Forearm Gauntlet (`p_elbow -> p_wrist`) — seamless flow into elbow & wrist!
    add_px_limb_seg(bm, uv, p_elbow, p_wrist, 1.44, 1.38, 1.54, 1.44,
                    front_hint=(0, -1, 0.45), tile="crimson_scale",
                    face_tiles={"front": "forearm_front", "back": "basalt_plate",
                                "left": "crimson_cracked", "right": "crimson_cracked"},
                    extend_a=0.28, extend_b=0.26)
    # Clean Axis-Aligned Upper-Gauntlet Armored Collar flush with the exact forearm slope!
    add_px_limb_seg(bm, uv, p_elbow.lerp(p_wrist, 0.04), p_elbow.lerp(p_wrist, 0.28), 1.54, 1.48, 1.58, 1.50,
                    front_hint=(0, -1, 0.45), tile="crimson_scale",
                    face_tiles={"front": "crimson_scale", "back": "basalt_plate"},
                    extend_a=0.04, extend_b=0.04)

    # LIGAMENT FIX #3: Seamless Tapered Wrist Joint Bridge (p_wrist -> paw instep!) + Flush Glowing Tendon Ring + Tailored Bronze Cuff!
    yaw_lo = s * math.radians(-8)
    add_px_limb_seg(bm, uv, p_wrist + Vector((0, 0.08, 0.14)), (p_paw.x, p_paw.y + 0.06, 0.72),
                    1.50, 1.38, 1.56, 1.34, front_hint=(0, -1, 0), tile="basalt_dark", extend_a=0.14, extend_b=0.18)
    add_px_box(bm, uv, (p_wrist.x, p_wrist.y - 0.06, 1.06), (1.54, 1.36, 0.22), (math.radians(-16), 0, yaw_lo), tile="basalt_joint_lava")
    add_px_box(bm, uv, (p_wrist.x, p_wrist.y - 0.04, 1.28), (1.64, 1.42, 0.28), (math.radians(-18), 0, yaw_lo),
               tile="bronze_trim", face_tiles={"front": "bronze_rune"})

    # Wrap-Around Forged-Bronze Elbow Hinge Collar + Solidly Anchored Curved Bone Elbow Spur!
    add_px_box(bm, uv, p_elbow + Vector((s * 0.14, 0.38, 0.10)), (1.36, 0.76, 0.72),
               (math.radians(-22), s * math.radians(10), 0), tile="bronze_trim", face_tiles={"back": "bronze_rune"})
    add_px_taper(bm, uv, [p_elbow + Vector((s * 0.16, 0.36, 0.14)), p_elbow + Vector((s * 0.34, 0.94, 0.64)), p_elbow + Vector((s * 0.40, 1.34, 1.08))], [0.28, 0.16, 0.015], "bone_seg", sides=4)

    add_blockbench_paw(bm, uv, p_paw, scale=1.08, yaw_deg=s * -8.0)
    return [finish_bm(f"Dragon_Foreleg_{'R' if s > 0 else 'L'}", bm, mat)]


def build_hindleg(side, mat):
    s = side
    p_hip  = Vector((s * 1.50, -0.45, 3.84))
    p_knee = Vector((s * 1.78, -0.35, 2.54))
    p_hock = Vector((s * 1.96,  0.86, 1.84))
    p_ank  = Vector((s * 2.00,  0.58, 1.10))
    p_paw  = Vector((s * 2.02,  0.55, 0.00))

    bm, uv = make_bm()

    # LIGAMENT FIX #4: Deep Hip-Socket Ball Plug extending smoothly into pelvis (ZERO flat boxy cliff in Back view!)
    add_px_limb_seg(bm, uv, (s * 0.95, -0.48, 3.92), p_hip, 1.40, 1.54, 1.34, 1.50,
                    front_hint=(0, -1, 0), tile="basalt_dark", extend_a=0.22, extend_b=0.18)

    # True Tapered Axis-Aligned Muscular Thigh (`p_hip -> p_knee`) + Layered Crimson Outer Armor Plate!
    add_px_limb_seg(bm, uv, p_hip, p_knee, 1.36, 1.52, 1.24, 1.26,
                    front_hint=(0, -1, 0), tile="basalt_plate",
                    face_tiles={"left": "basalt_vein_a", "right": "basalt_vein_a"},
                    extend_a=0.28, extend_b=0.30)
    add_px_box(bm, uv, p_hip.lerp(p_knee, 0.35) + Vector((s * 0.56, -0.02, 0.02)), (0.34, 1.06, 0.86),
               (math.radians(-10), s * math.radians(10), 0), tile="crimson_scale")
    add_px_box(bm, uv, p_hip.lerp(p_knee, 0.78) + Vector((s * 0.52, 0.06, 0.0)), (0.30, 0.88, 0.64),
               (math.radians(-16), s * math.radians(10), 0), tile="basalt_plate")

    # Full 3-Layer Articulated Knee Socket (`p_knee`) — ZERO triangular gap between thigh & shin!
    add_px_joint_socket(bm, uv, p_knee, (1.18, 1.24, 1.12), (math.radians(-14), 0, 0), core_tile="basalt_dark", glow_lava=True)
    # Recessed molten inner-knee tendon pit facing backward into the bend!
    add_px_box(bm, uv, p_knee + Vector((0, 0.36, -0.18)), (1.02, 0.64, 0.60), (math.radians(-28), 0, 0), tile="basalt_joint_lava")
    # Forged-Bronze Patella Kneecap Guard wrapping the front of the knee seamlessly!
    add_px_box(bm, uv, p_knee + Vector((s * 0.06, -0.52, 0.08)), (0.94, 0.48, 0.74), (math.radians(16), 0, 0),
               tile="bronze_trim", face_tiles={"front": "bronze_rune"})

    # True Tapered Axis-Aligned Upper Shin (`p_knee -> p_hock`) extended deeply into BOTH knee & hock!
    add_px_limb_seg(bm, uv, p_knee, p_hock, 1.16, 1.12, 1.04, 0.98,
                    front_hint=(0, -0.5, -1), tile="basalt_plate",
                    face_tiles={"left": "basalt_vein_b", "right": "basalt_vein_b"},
                    extend_a=0.28, extend_b=0.28)

    # Full Articulated Hock / Achilles Socket (`p_hock`) — ZERO gap between upper shin & lower metatarsal!
    add_px_joint_socket(bm, uv, p_hock, (1.02, 1.06, 0.98), (math.radians(-22), 0, 0), core_tile="basalt_dark", glow_lava=False)
    add_px_box(bm, uv, p_hock + Vector((s * 0.06, 0.44, 0.06)), (0.86, 0.54, 0.62), (math.radians(-26), 0, 0),
               tile="bronze_trim", face_tiles={"back": "bronze_rune"})

    # True Tapered Axis-Aligned Lower Metatarsal Shin (`p_hock -> p_ank -> paw instep`)!
    add_px_limb_seg(bm, uv, p_hock, (p_paw.x, p_paw.y + 0.06, 0.68), 1.04, 1.00, 1.32, 1.24,
                    front_hint=(0, -1, 0), tile="basalt_plate",
                    face_tiles={"front": "crimson_cracked"},
                    extend_a=0.24, extend_b=0.18)

    # Flush Ankle Lava Tendon Ring + Sleek Angled Forged-Bronze Ankle Cuff!
    yaw_h = s * math.radians(-5)
    add_px_box(bm, uv, (p_ank.x, p_ank.y - 0.06, 0.94), (1.36, 1.26, 0.20), (math.radians(-8), 0, yaw_h), tile="basalt_joint_lava")
    add_px_box(bm, uv, (p_ank.x, p_ank.y - 0.04, 1.16), (1.46, 1.36, 0.26), (math.radians(-8), 0, yaw_h),
               tile="bronze_trim", face_tiles={"front": "bronze_rune"})

    add_blockbench_paw(bm, uv, p_paw, scale=0.92, yaw_deg=s * -5.0)
    return [finish_bm(f"Dragon_Hindleg_{'R' if s > 0 else 'L'}", bm, mat)]


# ------------------------------------------------------------------
# 6. ARTICULATED BLOCKBENCH CURLED TAIL WITH INTERVERTEBRAL BALL-JOINT PLUGS!
# ------------------------------------------------------------------
def build_tail_segments(mat):
    pts = [
        (0.15, 3.68, 1.10),  # 0 (embeds deeply into sacrum pelvis socket!)
        (0.95, 2.88, 0.96),  # 1
        (1.82, 2.22, 0.84),  # 2 (Tail1 -> Tail2 pivot!)
        (2.70, 1.72, 0.74),  # 3
        (3.60, 1.48, 0.65),  # 4
        (4.42, 1.48, 0.60),  # 5 (Tail2 -> Tail3 pivot!)
        (5.08, 1.68, 0.58),  # 6
        (5.64, 1.94, 0.54),  # 7
    ]
    seg_defs = [
        ("Tail1", 0, 2, False),
        ("Tail2", 2, 5, False),
        ("Tail3", 5, 7, True),
    ]
    out_groups = []
    for tag, i0, i1, has_mace in seg_defs:
        bm, uv = make_bm()

        # LIGAMENT FIX #6: Embedded Intervertebral Ball-Joint Socket Plug at the exact proximal pivot of every tail section!
        # Ensures ±15° Idle tail sway NEVER opens a seam crack between Tail1, Tail2 & Tail3!
        p_piv = Vector((0, pts[i0][0], pts[i0][1]))
        r_piv = pts[i0][2]
        add_px_box(bm, uv, p_piv, (r_piv * 1.62, r_piv * 1.48, r_piv * 1.50), (0, 0, 0), tile="basalt_dark")

        for i in range(i0, i1):
            p0 = Vector((0, pts[i][0], pts[i][1]))
            p1 = Vector((0, pts[i + 1][0], pts[i + 1][1]))
            pm = p0.lerp(p1, 0.5)
            rm = (pts[i][2] + pts[i + 1][2]) * 0.5
            tang = (p1 - p0).normalized()
            seg_l = (p1 - p0).length
            right_t, up_t, fwd_t = _frame_from_dir(tang, Vector((0, 0, 1)))
            rot_t = Matrix((right_t, fwd_t, up_t)).transposed().to_4x4().to_euler("XYZ")

            # Tapered interlocking Blockbench tail segment flowing cleanly from r0 -> r1!
            add_px_limb_seg(bm, uv, p0, p1, pts[i][2] * 1.82, pts[i][2] * 1.68,
                            pts[i + 1][2] * 1.82, pts[i + 1][2] * 1.68,
                            front_hint=up_t, tile="basalt_plate" if (i % 2 == 0) else "basalt_vein_a",
                            face_tiles={"back": "belly_ember"}, extend_a=0.18, extend_b=0.18)

            add_bronze_rune_buckle(bm, uv, pm + up_t * (rm * 0.94), tang, up_t, (rm * 0.80, seg_l * 0.60, 0.38))

            for sx in (-1, 1):
                add_px_box(bm, uv, pm + Vector((sx * rm * 0.90, 0.0, 0.04)), (0.28, seg_l * 0.78, rm * 0.88),
                           rot_t, tile="crimson_cracked" if (i % 2 == 0) else "crimson_scale")
                sp0 = pm + Vector((sx * rm * 0.68, -0.04, rm * 0.54))
                sp1 = sp0 + Vector((sx * 0.36, 0.42, 0.46))
                sp2 = sp0 + Vector((sx * 0.50, 0.86, 0.68))
                sc_r = rm / 0.85
                add_px_taper(bm, uv, [sp0, sp1, sp2], [0.18 * sc_r, 0.11 * sc_r, 0.015], "bone_seg", sides=4)

        if has_mace:
            pb = Vector((0, pts[6][0], pts[6][1]))
            pt = Vector((0, pts[7][0], pts[7][1]))
            md = (pt - pb).normalized()
            mp = math.atan2(md.z, md.y)

            # Armored Bronze-Basalt Mace Collar Socket locking the blazing 11-shard crystal mace onto the tail tip!
            add_px_box(bm, uv, pt, (1.12, 0.84, 1.12), (mp, 0, 0), tile="basalt_dark")
            for rt, rd, sl in ((0.02, 0.56, 1.24), (0.58, 0.64, 1.05)):
                rc = pb.lerp(pt, rt)
                for ka in (0, 60, 120, 180, 240, 300):
                    a = math.radians(ka)
                    ov = Vector((math.sin(a), 0.0, math.cos(a)))
                    add_px_taper(bm, uv, [rc + ov * (rd * 0.55), rc + ov * (rd * 1.15) + md * (sl * 0.35), rc + ov * (rd * 1.54) + md * (sl * 1.00)],
                                 [0.21, 0.125, 0.015], "bone_seg", sides=4)

            mc = pt + md * 0.48
            add_px_gem(bm, uv, mc, 0.68, 1.28, 0.72, (mp, 0, 0), "magma_crystal")
            add_px_gem(bm, uv, mc + md * 0.32, 0.46, 1.18, 0.48, (mp, 0, 0), "magma_crystal")
            for dx, dz, tx, tz in (
                (0, 0.46, 0.44, 0), (0, -0.46, -0.44, 0),
                (0.44, 0, 0, -0.44), (-0.44, 0, 0, 0.44),
                (0.32, 0.32, 0.28, -0.28), (-0.32, 0.32, 0.28, 0.28),
                (0.32, -0.32, -0.28, -0.28), (-0.32, -0.32, -0.28, 0.28),
            ):
                add_px_gem(bm, uv, mc + Vector((dx, 0, dz)), 0.24, 0.74, 0.26, (mp + tx, 0, tz), "magma_crystal")

        out_groups.append([finish_bm(f"Dragon_{tag}", bm, mat)])
    return out_groups


def build_r6_scale_dummy(mat):
    bm, uv = make_bm()
    s = 1.22
    cx, cy = 0.85, -6.15
    add_px_box(bm, uv, (cx - 0.11 * s, cy, 0.20 * s), (0.18 * s, 0.18 * s, 0.40 * s), (0, 0, 0), "scale_dummy")
    add_px_box(bm, uv, (cx + 0.11 * s, cy, 0.20 * s), (0.18 * s, 0.18 * s, 0.40 * s), (0, 0, 0), "scale_dummy")
    add_px_box(bm, uv, (cx,            cy, 0.60 * s), (0.40 * s, 0.20 * s, 0.40 * s), (0, 0, 0), "scale_dummy")
    add_px_box(bm, uv, (cx - 0.29 * s, cy, 0.60 * s), (0.16 * s, 0.18 * s, 0.40 * s), (0, 0, 0), "scale_dummy")
    add_px_box(bm, uv, (cx + 0.29 * s, cy, 0.60 * s), (0.16 * s, 0.18 * s, 0.40 * s), (0, 0, 0), "scale_dummy")
    add_px_box(bm, uv, (cx,            cy, 0.91 * s), (0.22 * s, 0.22 * s, 0.22 * s), (0, 0, 0), "scale_dummy")
    return finish_bm("Preview_R6_ScaleDummy", bm, mat)


# ------------------------------------------------------------------
# 7. RIGGING & BREATHING IDLE ANIMATION
# ------------------------------------------------------------------
def rig_dragon(bone_groups):
    arm_data = bpy.data.armatures.new("MagmaDragonBoss_V4_Rig")
    arm_obj = bpy.data.objects.new("MagmaDragonBoss_V4_Rig", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    def add_bone(bname, parent_name, h, t):
        b = arm_data.edit_bones.new(bname)
        b.head = Vector(h); b.tail = Vector(t)
        if parent_name:
            b.parent = arm_data.edit_bones[parent_name]

    add_bone("root",      None,     (0,  0.00, 0.00), (0,  0.00, 1.50))
    add_bone("torso",     "root",   (0, -1.80, 4.05), (0, -4.15, 4.05))
    add_bone("neck",      "torso",  (0, -4.18, 4.92), (0, -4.25, 7.28))
    add_bone("head",      "neck",   (0, -4.25, 7.28), (0, -6.22, 7.10))
    add_bone("jaw",       "head",   (0, -4.34, 6.78), (0, -5.88, 6.50))  # Exact mandibular condyle pivot!
    add_bone("wing_L",    "torso",  (-0.92, -2.12, 5.20), (-5.20, 2.50, 8.20))
    add_bone("wing_R",    "torso",  ( 0.92, -2.12, 5.20), ( 5.20, 2.50, 8.20))
    add_bone("foreleg_L", "torso",  (-1.84, -2.95, 4.42), (-2.72, -4.58, 0.10))
    add_bone("foreleg_R", "torso",  ( 1.84, -2.95, 4.42), ( 2.72, -4.58, 0.10))
    add_bone("hindleg_L", "torso",  (-1.50, -0.45, 3.84), (-2.02,  0.55, 0.10))
    add_bone("hindleg_R", "torso",  ( 1.50, -0.45, 3.84), ( 2.02,  0.55, 0.10))
    add_bone("tail_1",    "torso",  (0, 0.15, 3.68), (0, 1.82, 2.22))
    add_bone("tail_2",    "tail_1", (0, 1.82, 2.22), (0, 4.42, 1.48))
    add_bone("tail_3",    "tail_2", (0, 4.42, 1.48), (0, 6.20, 2.05))

    bpy.ops.object.mode_set(mode="OBJECT")

    all_meshes = []
    for objs, bname in bone_groups:
        for obj in objs:
            bpy.ops.object.select_all(action="DESELECT")
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            vg = obj.vertex_groups.new(name=bname)
            vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
            obj.parent = arm_obj
            mod = obj.modifiers.new(name="Armature", type="ARMATURE")
            mod.object = arm_obj
            all_meshes.append(obj)
    return arm_obj, all_meshes


def animate_boss_idle(arm_obj, n_frames=60):
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = n_frames

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    scene.frame_set(0)
    for pb in arm_obj.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0)
        pb.keyframe_insert("location", frame=0); pb.keyframe_insert("rotation_euler", frame=0)

    TAU = 2.0 * math.pi
    for f in range(1, n_frames + 2):
        scene.frame_set(f)
        ph = TAU * ((f - 1) / float(n_frames))
        heave = math.sin(ph) * 0.16

        pb_torso = arm_obj.pose.bones["torso"]
        pb_torso.location = (0, 0, heave)
        pb_torso.rotation_euler = (math.radians(math.sin(ph) * 2.2), 0, 0)
        pb_torso.keyframe_insert("location", frame=f); pb_torso.keyframe_insert("rotation_euler", frame=f)

        for lname in ("foreleg_L", "foreleg_R", "hindleg_L", "hindleg_R"):
            pbl = arm_obj.pose.bones[lname]
            pbl.location = (0, 0, -heave * 0.94)
            pbl.rotation_euler = (math.radians(-math.sin(ph) * 1.8), 0, 0)
            pbl.keyframe_insert("location", frame=f); pbl.keyframe_insert("rotation_euler", frame=f)

        pb_neck = arm_obj.pose.bones["neck"]
        pb_neck.rotation_euler = (math.radians(-math.sin(ph - 0.25) * 4.8), 0, math.radians(math.sin(ph) * 3.2))
        pb_neck.keyframe_insert("rotation_euler", frame=f)

        pb_head = arm_obj.pose.bones["head"]
        pb_head.rotation_euler = (math.radians(math.sin(ph - 0.45) * 5.2), 0, math.radians(-math.cos(ph) * 4.2))
        pb_head.keyframe_insert("rotation_euler", frame=f)

        pb_jaw = arm_obj.pose.bones["jaw"]
        pb_jaw.rotation_euler = (math.radians(2.0 + max(0.0, math.sin(ph - 0.35)) * 14.0), 0, 0)
        pb_jaw.keyframe_insert("rotation_euler", frame=f)

        for wname, sgn in (("wing_L", -1), ("wing_R", 1)):
            pb = arm_obj.pose.bones[wname]
            pb.rotation_euler = (math.radians(math.sin(ph - 0.4) * 5.0), math.radians(sgn * math.sin(ph - 0.2) * 8.5), math.radians(sgn * math.cos(ph) * 4.0))
            pb.keyframe_insert("rotation_euler", frame=f)

        for tname, lag, amp_z, amp_x in (("tail_1", 0.3, 6.5, 3.0), ("tail_2", 0.8, 11.0, 4.5), ("tail_3", 1.3, 15.0, 6.0)):
            pb = arm_obj.pose.bones[tname]
            pb.rotation_euler = (math.radians(math.sin(ph - lag) * amp_x), 0, math.radians(math.cos(ph - lag) * amp_z))
            pb.keyframe_insert("rotation_euler", frame=f)

    bpy.ops.object.mode_set(mode="OBJECT")


# ------------------------------------------------------------------
# 8. CRISP +1 LOOT TO FORGE SHOWCASE STUDIO LIGHTING & RENDERER
# ------------------------------------------------------------------
def setup_studio(res=680):
    scene = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except Exception:
            pass
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False

    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.22

    world = bpy.data.worlds.new("World")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = srgb("#141419")
    bg.inputs[1].default_value = 0.78

    def add_sun(name, energy, rot_deg, color):
        ld = bpy.data.lights.new(name=name, type="SUN")
        ld.energy = energy; ld.color = color; ld.angle = math.radians(20.0)
        lo = bpy.data.objects.new(name=name, object_data=ld)
        bpy.context.collection.objects.link(lo)
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        return lo

    add_sun("KeySun",    2.40, (42, -18,  36), (1.00, 0.97, 0.94))
    add_sun("FrontFill", 1.55, (64,   8, -18), (0.98, 0.96, 0.98))
    add_sun("BackRim",   1.40, (48,  14, 162), (1.00, 0.90, 0.80))
    add_sun("SideFill",  0.95, (50,  24, -95), (0.94, 0.97, 1.00))

    for lname, loc, en in (("HeartBounce", (0.0, -5.85, 4.02), 80.0), ("MaceBounce", (0.0, 6.85, 2.22), 65.0)):
        ld = bpy.data.lights.new(name=lname, type="POINT")
        ld.energy = en; ld.color = (1.0, 0.44, 0.06); ld.shadow_soft_size = 0.85
        lo = bpy.data.objects.new(name=lname, object_data=ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 60.0
    cam_obj = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj


def point_camera(cam_obj, pos, target, lens=60.0, roll_deg=0.0):
    cam_obj.data.lens = lens
    cam_obj.location = Vector(pos)
    q = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y")
    if abs(roll_deg) > 1e-3:
        q = q @ Euler((0, 0, math.radians(roll_deg)), "XYZ").to_quaternion()
    cam_obj.rotation_euler = q.to_euler()


def main():
    render_idle = ("idle" in sys.argv)
    reset_scene()
    mat = make_pixel_art_material()

    g_torso = build_torso(mat)
    g_neck  = build_neck(mat)
    g_head, g_jaw = build_head_and_jaw(mat)
    g_wl = build_wing(-1, mat)
    g_wr = build_wing( 1, mat)
    g_fl = build_foreleg(-1, mat)
    g_fr = build_foreleg( 1, mat)
    g_hl = build_hindleg(-1, mat)
    g_hr = build_hindleg( 1, mat)
    g_tails = build_tail_segments(mat)

    bone_groups = [
        (g_torso,    "torso"),
        (g_neck,     "neck"),
        (g_head,     "head"),
        (g_jaw,      "jaw"),
        (g_wl,       "wing_L"),
        (g_wr,       "wing_R"),
        (g_fl,       "foreleg_L"),
        (g_fr,       "foreleg_R"),
        (g_hl,       "hindleg_L"),
        (g_hr,       "hindleg_R"),
        (g_tails[0], "tail_1"),
        (g_tails[1], "tail_2"),
        (g_tails[2], "tail_3"),
    ]
    arm_obj, all_meshes = rig_dragon(bone_groups)
    animate_boss_idle(arm_obj, n_frames=60)

    dummy_obj = build_r6_scale_dummy(mat)
    cam = setup_studio(res=680)

    bpy.context.scene.frame_set(0)
    views = [
        ("view_front",      (  0.0, -28.5,  5.05), (0.0,  0.0,  5.05), 68.0, False, 0.0),
        ("view_left_side",  ( 28.5,   0.0,  5.05), (0.0,  0.0,  5.05), 68.0, False, 0.0),
        ("view_back",       (  0.0,  28.5,  5.05), (0.0,  0.0,  5.05), 68.0, False, 0.0),
        ("view_right_side", (-28.5,   0.0,  5.05), (0.0,  0.0,  5.05), 68.0, False, 0.0),
        ("view_top",        (  0.0,   0.0, 32.00), (0.0,  0.0,  3.50), 66.0, False, 180.0),
        ("view_hero_34",    ( 19.6, -20.8,  5.80), (0.2,  0.15, 4.70), 53.0, True,  0.0),
    ]
    for vname, cpos, ctgt, lens, show_d, roll in views:
        dummy_obj.hide_render = not show_d
        point_camera(cam, cpos, ctgt, lens=lens, roll_deg=roll)
        bpy.context.scene.render.filepath = os.path.join(REN_DIR, f"{vname}.png")
        bpy.ops.render.render(write_still=True)

    dummy_obj.hide_render = True
    point_camera(cam, (7.5, -13.5, 6.20), (0.0, -4.5, 5.55), lens=65.0)
    bpy.context.scene.render.filepath = os.path.join(REN_DIR, "closeup_head_chest.png")
    bpy.ops.render.render(write_still=True)

    if render_idle:
        dummy_obj.hide_render = False
        bpy.context.scene.frame_set(0)
        bpy.context.scene.render.resolution_x = 1024
        bpy.context.scene.render.resolution_y = 1024
        point_camera(cam, (20.4, -21.6, 5.85), (0.2, 0.15, 4.75), lens=50.0)
        bpy.context.scene.render.filepath = os.path.join(OUT_DIR, "MagmaDragon_V4_Hero_HD.png")
        bpy.ops.render.render(write_still=True)

        bpy.context.scene.render.resolution_x = 560
        bpy.context.scene.render.resolution_y = 560
        for f in range(1, 61):
            bpy.context.scene.frame_set(f)
            bpy.context.scene.render.filepath = os.path.join(ANIM_DIR, f"idle_{f:03d}.png")
            bpy.ops.render.render(write_still=True)

    dummy_obj.hide_render = False
    point_camera(cam, (19.6, -20.8, 5.80), (0.2, 0.15, 4.70), lens=53.0)
    bpy.context.scene.frame_set(0)

    total_tris = sum(sum(max(1, len(p.vertices) - 2) for p in o.data.polygons) for o in all_meshes)
    print(f"MagmaDragonBoss V4.2 (Upgraded Ligaments & Joints) complete! Meshes={len(all_meshes)}, Total Tris={total_tris}")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "MagmaDragonBoss_V4.blend"))


if __name__ == "__main__":
    main()
