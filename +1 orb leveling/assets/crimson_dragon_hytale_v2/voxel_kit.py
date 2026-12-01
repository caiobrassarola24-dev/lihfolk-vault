"""
Shared Coordinate Specification (SPEC) & Watertight Blockbench Voxel Geometry Kit
for CrimsonDragon_Hytale V2 (R3 Calibrated Polish to Reference Turnaround Sheet).

Coordinate System (Blender):
  Front = -Y, Back = +Y, Left = +X, Right = -X, Up = +Z, Ground = Z=0.0
  (glTF export converts Blender -Y -> Roblox -Z Front at 1 unit = 1 stud).
"""
import os
import json
import math
import bmesh
import bpy
from mathutils import Vector, Matrix, Euler

V2_DIR   = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\crimson_dragon_hytale_v2"
TEX_DIR  = os.path.join(V2_DIR, "textures")
REN_DIR  = os.path.join(V2_DIR, "renders")
ANIM_DIR = os.path.join(V2_DIR, "anim")
REF_DIR  = os.path.join(V2_DIR, "ref_crops")
BOSSES_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\bosses"
REF_IMG  = r"C:\Users\caiom\.gemini\antigravity\brain\b2bb9719-2570-48fa-8c2d-27be959501ca\.user_uploaded\media_1796075686762_aa3f488b.jpg"

# Calibrated R3 proportions (ground Z=0.0, elevated S-neck, broad bat-wings, low S-tail)
SPEC = {
    "bones": {
        "root":      (None,     (0.0,  0.00, 0.00), (0.0,  0.00, 1.40)),
        "torso":     ("root",   (0.0, -0.70, 2.75), (0.0, -3.20, 3.15)),
        "neck":      ("torso",  (0.0, -2.45, 3.40), (0.0, -4.30, 4.98)),
        "head":      ("neck",   (0.0, -4.30, 4.98), (0.0, -6.95, 5.08)),
        "jaw":       ("head",   (0.0, -4.55, 4.45), (0.0, -6.82, 4.05)),
        "wing_L":    ("torso",  ( 1.00, -0.80, 3.80), ( 3.75, -0.55, 6.78)),
        "wing_R":    ("torso",  (-1.00, -0.80, 3.80), (-3.75, -0.55, 6.78)),
        "foreleg_L": ("torso",  ( 1.82, -2.70, 3.55), ( 2.26, -3.22, 0.10)),
        "foreleg_R": ("torso",  (-1.82, -2.70, 3.55), (-2.26, -3.22, 0.10)),
        "hindleg_L": ("torso",  ( 1.65,  1.15, 2.95), ( 2.05,  1.32, 0.10)),
        "hindleg_R": ("torso",  (-1.65,  1.15, 2.95), (-2.05,  1.32, 0.10)),
        "tail_1":    ("torso",  (0.0,  1.75, 1.98), (0.0,  4.45, 1.14)),
        "tail_2":    ("tail_1", (0.0,  4.45, 1.14), (0.0,  7.05, 1.12)),
        "tail_3":    ("tail_2", (0.0,  7.05, 1.12), (0.0,  9.35, 1.38)),
    },
    "torso": {
        "chest_c":  (0.0, -2.55, 2.82),
        "chest_sz": (3.25, 2.50, 2.45),
        "waist_c":  (0.0, -0.50, 2.60),
        "waist_sz": (2.70, 2.15, 2.00),
        "hip_c":    (0.0,  1.25, 2.45),
        "hip_sz":   (2.35, 1.90, 1.80),
    },
    "neck": {
        "p0": (0.0, -2.45, 3.40),
        "p1": (0.0, -3.40, 4.22),
        "p2": (0.0, -4.30, 4.98),
    },
    "head": {
        "cranium_c": (0.0, -4.82, 5.18),
        "snout_c":   (0.0, -6.05, 5.04),
        "snout_tip_y": -6.95,
        "jaw_hinge": (0.0, -4.55, 4.45),
    },
    "foreleg": {
        "sh":  (1.82, -2.70, 3.55),
        "elb": (2.05, -2.35, 2.05),
        "wr":  (2.18, -3.08, 0.95),
        "paw": (2.26, -3.22, 0.38),
    },
    "hindleg": {
        "hip":  (1.65, 1.15, 2.95),
        "knee": (2.00, 0.35, 1.85),
        "hock": (2.08, 1.85, 1.05),
        "ank":  (2.06, 1.45, 0.55),
        "paw":  (2.08, 1.32, 0.38),
    },
    "wing": {
        "sh":    (1.00, -0.80, 3.80),
        "elb":   (2.50, -0.90, 5.30),
        "wr":    (3.75, -0.55, 6.78),
        "o1":    (6.25,  2.15, 6.38),
        "o2":    (7.75,  5.55, 4.95),
        "otip":  (8.40,  7.25, 1.25),
        "f1m":   (5.90,  2.95, 4.35),
        "f1t":   (6.35,  6.30, 1.68),
        "f2m":   (4.35,  2.40, 4.70),
        "f2t":   (4.50,  5.25, 2.20),
        "f3m":   (2.85,  1.65, 5.00),
        "f3t":   (2.75,  4.00, 2.80),
        "flank": (1.06,  1.85, 3.28),
    },
    "tail": [
        ("tail_1", (0.0, 1.75, 1.98), (0.0, 4.45, 1.14), 1.56, 1.44, 1.24, 1.16, 5, False),
        ("tail_2", (0.0, 4.45, 1.14), (0.0, 7.05, 1.12), 1.24, 1.16, 0.98, 0.94, 5, False),
        ("tail_3", (0.0, 7.05, 1.12), (0.0, 9.35, 1.38), 0.98, 0.94, 0.72, 0.72, 4, True),
    ],
}


def load_uv_reg():
    with open(os.path.join(TEX_DIR, "atlas_regions.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def srgb(hex_str):
    h = hex_str.lstrip("#")
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    def to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (to_lin(r), to_lin(g), to_lin(b), 1.0)


def make_pixel_art_material():
    mat = bpy.data.materials.new(name="Mat_CrimsonDragon_Hytale")
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.74
    bsdf.inputs["Metallic"].default_value = 0.08
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.12

    tex_alb = nodes.new("ShaderNodeTexImage")
    img_alb = bpy.data.images.load(os.path.join(TEX_DIR, "albedo.png"))
    img_alb.colorspace_settings.name = "sRGB"
    tex_alb.image = img_alb
    tex_alb.interpolation = "Closest"
    tex_alb.extension = "CLIP"
    links.new(tex_alb.outputs["Color"], bsdf.inputs["Base Color"])

    tex_emi = nodes.new("ShaderNodeTexImage")
    img_emi = bpy.data.images.load(os.path.join(TEX_DIR, "emit.png"))
    img_emi.colorspace_settings.name = "sRGB"
    tex_emi.image = img_emi
    tex_emi.interpolation = "Closest"
    tex_emi.extension = "CLIP"
    if "Emission Color" in bsdf.inputs:
        links.new(tex_emi.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.05

    return mat


def make_bm():
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    return bm, uv


def finish_bm(name, bm, mat):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def set_quad_uv(face, uv_layer, uv_reg, tile_name, flip_u=False, flip_v=False, rot90=0, uv_sub=None):
    u0, v0, u1, v1 = uv_reg[tile_name]
    if uv_sub is not None:
        su0, sv0, su1, sv1 = uv_sub
        du, dv = u1 - u0, v1 - v0
        u0, u1 = u0 + du * su0, u0 + du * su1
        v0, v1 = v0 + dv * sv0, v0 + dv * sv1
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


def add_px_box(bm, uv_layer, uv_reg, center, size, rot_euler=(0, 0, 0), tile="crimson_magma", face_tiles=None, face_opts=None):
    hx, hy, hz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
    xf = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    local_v = [
        Vector((-hx, -hy, -hz)),  # 0
        Vector(( hx, -hy, -hz)),  # 1
        Vector(( hx,  hy, -hz)),  # 2
        Vector((-hx,  hy, -hz)),  # 3
        Vector((-hx, -hy,  hz)),  # 4
        Vector(( hx, -hy,  hz)),  # 5
        Vector(( hx,  hy,  hz)),  # 6
        Vector((-hx,  hy,  hz)),  # 7
    ]
    vs = [bm.verts.new(xf @ p) for p in local_v]
    face_defs = [
        ("front",  (0, 1, 5, 4)),
        ("back",   (2, 3, 7, 6)),
        ("right",  (1, 2, 6, 5)),
        ("left",   (3, 0, 4, 7)),
        ("top",    (7, 6, 5, 4)),
        ("bottom", (3, 2, 1, 0)),
    ]
    ft = face_tiles or {}
    fo = face_opts or {}
    for fname, idxs in face_defs:
        f = bm.faces.new([vs[i] for i in idxs])
        f.smooth = False
        opts = fo.get(fname, {})
        set_quad_uv(
            f, uv_layer, uv_reg, ft.get(fname, tile),
            flip_u=opts.get("flip_u", False),
            flip_v=opts.get("flip_v", False),
            rot90=opts.get("rot90", 0),
            uv_sub=opts.get("uv_sub", None),
        )


def _frame_from_dir(tang, up_hint=Vector((0, 0, 1))):
    t = tang.normalized()
    u = up_hint.normalized()
    if abs(t.dot(u)) > 0.96:
        u = Vector((1, 0, 0))
    right = t.cross(u).normalized()
    up = right.cross(t).normalized()
    return right, up, t


def add_px_box_along(bm, uv_layer, uv_reg, center, fwd_vec, size_w_l_h, up_hint=Vector((0, 0, 1)),
                     tile="crimson_plain", face_tiles=None, face_opts=None):
    """Symmetric coaxial box aligned along fwd_vec (local +Y = fwd, +X = right, +Z = up)."""
    c = Vector(center)
    r, u, t = _frame_from_dir(Vector(fwd_vec), up_hint=up_hint)
    hw, hl, hh = size_w_l_h[0] * 0.5, size_w_l_h[1] * 0.5, size_w_l_h[2] * 0.5
    local_v = [
        c - r * hw - t * hl - u * hh,  # 0
        c + r * hw - t * hl - u * hh,  # 1
        c + r * hw + t * hl - u * hh,  # 2
        c - r * hw + t * hl - u * hh,  # 3
        c - r * hw - t * hl + u * hh,  # 4
        c + r * hw - t * hl + u * hh,  # 5
        c + r * hw + t * hl + u * hh,  # 6
        c - r * hw + t * hl + u * hh,  # 7
    ]
    vs = [bm.verts.new(p) for p in local_v]
    face_defs = [
        ("front",  (0, 1, 5, 4)),
        ("back",   (2, 3, 7, 6)),
        ("right",  (1, 2, 6, 5)),
        ("left",   (3, 0, 4, 7)),
        ("top",    (7, 6, 5, 4)),
        ("bottom", (3, 2, 1, 0)),
    ]
    ft = face_tiles or {}
    fo = face_opts or {}
    for fname, idxs in face_defs:
        f = bm.faces.new([vs[i] for i in idxs])
        f.smooth = False
        opts = fo.get(fname, {})
        set_quad_uv(
            f, uv_layer, uv_reg, ft.get(fname, tile),
            flip_u=opts.get("flip_u", False),
            flip_v=opts.get("flip_v", False),
            rot90=opts.get("rot90", 0),
            uv_sub=opts.get("uv_sub", None),
        )


def add_px_taper(bm, uv_layer, uv_reg, pts, radii, tile="horn_bone", sides=4, cap_ends=True, up_hint=Vector((0, 0, 1))):
    rings = []
    n_pts = len(pts)
    for i, p in enumerate(pts):
        p = Vector(p)
        if i == 0:
            tang = Vector(pts[1]) - p
        elif i == n_pts - 1:
            tang = p - Vector(pts[-2])
        else:
            tang = Vector(pts[i + 1]) - Vector(pts[i - 1])
        r, u, _ = _frame_from_dir(tang, up_hint=up_hint)
        rad = radii[i]
        rx, rz = (rad[0], rad[1]) if isinstance(rad, (tuple, list)) else (rad, rad)
        ring = []
        for s in range(sides):
            ang = (s + 0.5) * (2.0 * math.pi / sides)
            ring.append(bm.verts.new(p + r * (math.cos(ang) * rx) + u * (math.sin(ang) * rz)))
        rings.append(ring)

    for i in range(n_pts - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(sides):
            sn = (s + 1) % sides
            f = bm.faces.new([r0[s], r0[sn], r1[sn], r1[s]])
            f.smooth = False
            set_quad_uv(f, uv_layer, uv_reg, tile)

    if cap_ends:
        f0 = bm.faces.new(list(reversed(rings[0])))
        f0.smooth = False
        set_quad_uv(f0, uv_layer, uv_reg, tile)
        f1 = bm.faces.new(rings[-1])
        f1.smooth = False
        set_quad_uv(f1, uv_layer, uv_reg, tile)


def add_px_limb(bm, uv_layer, uv_reg, p0, p1, w0, d0, w1=None, d1=None, front_hint=Vector((0, -1, 0)),
                tile="crimson_magma", face_tiles=None, extend_a=0.14, extend_b=0.14):
    p0, p1 = Vector(p0), Vector(p1)
    if w1 is None:
        w1 = w0
    if d1 is None:
        d1 = d0
    axis = (p1 - p0)
    if axis.length < 1e-5:
        return
    t = axis.normalized()
    a_p = p0 - t * extend_a
    b_p = p1 + t * extend_b
    fh = front_hint.normalized()
    if abs(t.dot(fh)) > 0.96:
        fh = Vector((1, 0, 0))
    right = t.cross(fh).normalized()
    front = right.cross(t).normalized()

    def make_ring(c, w, d):
        hw, hd = w * 0.5, d * 0.5
        return [
            bm.verts.new(c - right * hw + front * hd),
            bm.verts.new(c + right * hw + front * hd),
            bm.verts.new(c + right * hw - front * hd),
            bm.verts.new(c - right * hw - front * hd),
        ]

    r0 = make_ring(a_p, w0, d0)
    r1 = make_ring(b_p, w1, d1)
    ft = face_tiles or {}
    fdefs = [
        ("front", (0, 1, 1, 0)),
        ("right", (1, 2, 2, 1)),
        ("back",  (2, 3, 3, 2)),
        ("left",  (3, 0, 0, 3)),
    ]
    for fname, (i0, i1, j1, j0) in fdefs:
        f = bm.faces.new([r0[i0], r0[i1], r1[j1], r1[j0]])
        f.smooth = False
        set_quad_uv(f, uv_layer, uv_reg, ft.get(fname, tile))
    f_bot = bm.faces.new([r0[3], r0[2], r0[1], r0[0]])
    f_bot.smooth = False
    set_quad_uv(f_bot, uv_layer, uv_reg, ft.get("bottom", tile))
    f_top = bm.faces.new([r1[0], r1[1], r1[2], r1[3]])
    f_top.smooth = False
    set_quad_uv(f_top, uv_layer, uv_reg, ft.get("top", tile))


def add_dorsal_spike(bm, uv_layer, uv_reg, base_pos, dir_vec, width=0.44, depth=0.52, height=0.82, tile="spine_purple"):
    d = Vector(dir_vec).normalized()
    base = Vector(base_pos)
    add_px_taper(
        bm, uv_layer, uv_reg,
        [base - d * 0.14, base + d * (height * 0.45), base + d * (height * 0.80), base + d * height],
        [(width * 0.58, depth * 0.58), (width * 0.42, depth * 0.44), (width * 0.22, depth * 0.24), (0.04, 0.05)],
        tile=tile, sides=4, cap_ends=True, up_hint=Vector((1, 0, 0)),
    )


def add_stepped_claw(bm, uv_layer, uv_reg, x, y_base, width=0.40, length=0.68, height=0.50,
                     tile="claw_cream", yaw_rad=0.0):
    """
    2-tier stepped Hytale voxel claw seated flat at Z=0.0 (never negative).
    Distinct upper proximal block tier + crisp lower front claw tip tier.
    """
    # Station list: (dy, half_width, z_bottom, z_top)
    stations = [
        ( length * 0.14, width * 0.50, 0.00, height),
        (-length * 0.40, width * 0.46, 0.00, height * 0.82),
        (-length * 0.44, width * 0.40, 0.04, height * 0.58),
        (-length * 0.84, width * 0.32, 0.00, height * 0.44),
        (-length * 1.00, width * 0.22, 0.00, height * 0.18),
    ]
    c_rot = math.cos(yaw_rad)
    s_rot = math.sin(yaw_rad)
    rings = []
    for dy, hw, zb, zt in stations:
        pts_local = [(-hw, dy, zb), (hw, dy, zb), (hw, dy, zt), (-hw, dy, zt)]
        ring = []
        for lx, ly, lz in pts_local:
            wx = x + lx * c_rot - ly * s_rot
            wy = y_base + lx * s_rot + ly * c_rot
            ring.append(bm.verts.new(Vector((wx, wy, lz))))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(4):
            sn = (s + 1) % 4
            f = bm.faces.new([r0[s], r0[sn], r1[sn], r1[s]])
            f.smooth = False
            set_quad_uv(f, uv_layer, uv_reg, tile)
    f_back = bm.faces.new(list(reversed(rings[0])))
    f_back.smooth = False
    set_quad_uv(f_back, uv_layer, uv_reg, tile)
    f_tip = bm.faces.new(rings[-1])
    f_tip.smooth = False
    set_quad_uv(f_tip, uv_layer, uv_reg, tile)


def add_solid_tri_panel(bm, uv_layer, uv_reg, p_a, p_b, p_c, thickness=0.08, uv_a=(0.5, 1.0), uv_b=(0.0, 0.0), uv_c=(1.0, 0.0)):
    pa, pb, pc = Vector(p_a), Vector(p_b), Vector(p_c)
    nv = (pb - pa).cross(pc - pa)
    if nv.length < 1e-6:
        return
    off = nv.normalized() * (thickness * 0.5)
    fa = [bm.verts.new(pa + off), bm.verts.new(pb + off), bm.verts.new(pc + off)]
    ba = [bm.verts.new(pa - off), bm.verts.new(pb - off), bm.verts.new(pc - off)]

    u0, v0, u1, v1 = uv_reg["wing_membrane"]
    du, dv = u1 - u0, v1 - v0
    uv_pts = [(u0 + du * u, v0 + dv * v) for (u, v) in (uv_a, uv_b, uv_c)]

    ff = bm.faces.new([fa[0], fa[1], fa[2]])
    ff.smooth = False
    for lp, uvc in zip(ff.loops, uv_pts):
        lp[uv_layer].uv = uvc

    fb = bm.faces.new([ba[0], ba[2], ba[1]])
    fb.smooth = False
    for lp, uvc in zip(fb.loops, [uv_pts[0], uv_pts[2], uv_pts[1]]):
        lp[uv_layer].uv = uvc

    for i in range(3):
        j = (i + 1) % 3
        fs = bm.faces.new([fa[i], ba[i], ba[j], fa[j]])
        fs.smooth = False
        set_quad_uv(fs, uv_layer, uv_reg, "crimson_plain")


def add_scalloped_wing_panel(
    bm, uv_layer, uv_reg, p_apex, p_tip_a, p_tip_b,
    thickness=0.09, arch_rise=1.18, steps=10, rim_tile="obsidian_purple",
):
    p_apex = Vector(p_apex)
    p_a = Vector(p_tip_a)
    p_b = Vector(p_tip_b)
    n_vec = (p_a - p_apex).cross(p_b - p_apex)
    if n_vec.length < 1e-6:
        return
    off = n_vec.normalized() * (thickness * 0.5)

    bot_pts = []
    mid_dir = (p_apex - (p_a + p_b) * 0.5).normalized()
    for i in range(steps + 1):
        t = i / float(steps)
        lin = p_a.lerp(p_b, t)
        arch = math.sin(math.pi * t) * arch_rise
        bot_pts.append(lin + mid_dir * arch)

    vf_apex = bm.verts.new(p_apex + off)
    vb_apex = bm.verts.new(p_apex - off)
    vf_bot = [bm.verts.new(pt + off) for pt in bot_pts]
    vb_bot = [bm.verts.new(pt - off) for pt in bot_pts]

    u0, v0, u1, v1 = uv_reg["wing_membrane"]
    du, dv = u1 - u0, v1 - v0

    def uv_apex():
        return (u0 + du * 0.5, v1)

    def uv_bot(i):
        t = i / float(steps)
        arch_v = math.sin(math.pi * t) * 0.28
        return (u0 + du * t, v0 + dv * arch_v)

    for i in range(steps):
        ff = bm.faces.new([vf_apex, vf_bot[i], vf_bot[i + 1]])
        ff.smooth = False
        for lp, uv_c in zip(ff.loops, [uv_apex(), uv_bot(i), uv_bot(i + 1)]):
            lp[uv_layer].uv = uv_c

        fb = bm.faces.new([vb_apex, vb_bot[i + 1], vb_bot[i]])
        fb.smooth = False
        for lp, uv_c in zip(fb.loops, [uv_apex(), uv_bot(i + 1), uv_bot(i)]):
            lp[uv_layer].uv = uv_c

        frim = bm.faces.new([vf_bot[i], vb_bot[i], vb_bot[i + 1], vf_bot[i + 1]])
        frim.smooth = False
        set_quad_uv(frim, uv_layer, uv_reg, rim_tile)

    f_side_a = bm.faces.new([vf_apex, vb_apex, vb_bot[0], vf_bot[0]])
    f_side_a.smooth = False
    set_quad_uv(f_side_a, uv_layer, uv_reg, "crimson_plain")
    f_side_b = bm.faces.new([vf_apex, vf_bot[-1], vb_bot[-1], vb_apex])
    f_side_b.smooth = False
    set_quad_uv(f_side_b, uv_layer, uv_reg, "crimson_plain")
