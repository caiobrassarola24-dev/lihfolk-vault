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

# Calibrated V3 R3 proportions (H~8.65, Ground Z=0.0, Front=-Y, Back=+Y)
SPEC = {
    "bones": {
        "root":      (None,     (0.0,  0.00, 0.00), (0.0,  0.00, 1.40)),
        "torso":     ("root",   (0.0, -0.50, 3.25), (0.0, -3.10, 3.60)),
        "neck":      ("torso",  (0.0, -2.35, 4.10), (0.0, -4.85, 6.02)),
        "head":      ("neck",   (0.0, -4.85, 6.02), (0.0, -7.45, 5.95)),
        "jaw":       ("head",   (0.0, -5.12, 5.38), (0.0, -7.25, 4.82)),
        "wing_L":    ("torso",  ( 1.35, -1.65, 5.20), ( 3.95, -1.15, 8.12)),
        "wing_R":    ("torso",  (-1.35, -1.65, 5.20), (-3.95, -1.15, 8.12)),
        "foreleg_L": ("torso",  ( 2.15, -3.10, 4.45), ( 2.74, -3.72, 0.10)),
        "foreleg_R": ("torso",  (-2.15, -3.10, 4.45), (-2.74, -3.72, 0.10)),
        "hindleg_L": ("torso",  ( 2.05,  1.30, 3.25), ( 2.28,  1.25, 0.10)),
        "hindleg_R": ("torso",  (-2.05,  1.30, 3.25), (-2.28,  1.25, 0.10)),
        "tail_1":    ("torso",  (0.0,  1.95, 2.55), (0.0,  4.10, 1.08)),
        "tail_2":    ("tail_1", (0.0,  4.10, 1.08), (0.0,  6.15, 0.96)),
        "tail_3":    ("tail_2", (0.0,  6.15, 0.96), (0.0,  8.15, 1.78)),
    },
    "torso": {
        "chest_c":  (0.0, -2.55, 3.35),
        "chest_sz": (3.85, 2.60, 2.85),
        "waist_c":  (0.0, -0.45, 3.22),
        "waist_sz": (2.75, 2.35, 2.05),
        "hip_c":    (0.0,  1.45, 3.05),
        "hip_sz":   (2.75, 2.05, 1.95),
    },
    "neck": {
        "p0": (0.0, -2.35, 4.10),
        "p1": (0.0, -3.45, 4.45),
        "p2": (0.0, -4.45, 5.40),
        "p3": (0.0, -4.95, 6.08),
    },
    "head": {
        "cranium_c":   (0.0, -5.35, 6.22),
        "snout_c":     (0.0, -6.58, 5.95),
        "snout_tip_y": -7.45,
        "jaw_hinge":   (0.0, -5.12, 5.38),
    },
    "foreleg": {
        "sh":  (2.15, -3.10, 4.45),
        "elb": (3.12, -2.48, 2.48),
        "wr":  (2.74, -3.55, 1.15),
        "paw": (2.74, -3.72, 0.42),
    },
    "hindleg": {
        "hip":  (2.05,  1.30, 3.25),
        "knee": (2.98,  0.35, 2.02),
        "hock": (2.88,  2.38, 1.24),
        "ank":  (2.42,  1.62, 0.72),
        "paw":  (2.28,  1.25, 0.40),
    },
    "wing": {
        "sh":    ( 1.35, -1.65, 5.20),
        "elb":   ( 2.65, -1.75, 6.42),
        "wr":    ( 3.95, -1.15, 8.12),
        "o1":    ( 6.00,  0.75, 7.05),
        "o2":    ( 7.75,  2.85, 5.12),
        "otip":  ( 8.40,  4.75, 1.42),
        "f1m":   ( 5.75,  2.15, 7.12),
        "f1t":   ( 6.65,  4.25, 2.22),
        "f2m":   ( 4.55,  2.05, 7.75),
        "f2t":   ( 4.95,  3.30, 3.18),
        "f3m":   ( 3.20,  1.25, 6.95),
        "f3t":   ( 3.40,  2.20, 3.75),
        "flank": ( 1.45,  1.45, 3.85),
    },
    "tail": [
        ("tail_1", (0.0, 1.95, 2.55), (0.0, 4.10, 1.08), 2.05, 1.78, 1.42, 1.26, 5, False),
        ("tail_2", (0.0, 4.10, 1.08), (0.0, 6.15, 0.96), 1.42, 1.26, 1.02, 0.94, 5, False),
        ("tail_3", (0.0, 6.15, 0.96), (0.0, 8.15, 1.78), 1.02, 0.94, 0.70, 0.66, 4, True),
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
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.80

    def load_tex(fname, cspace="sRGB"):
        t = nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(os.path.join(TEX_DIR, fname))
        img.colorspace_settings.name = cspace
        t.image = img
        t.interpolation = "Closest"
        t.extension = "CLIP"
        return t

    tex_alb = load_tex("albedo.png", "sRGB")
    links.new(tex_alb.outputs["Color"], bsdf.inputs["Base Color"])

    tex_emi = load_tex("emit.png", "sRGB")
    if "Emission Color" in bsdf.inputs:
        links.new(tex_emi.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.05

    met_path = os.path.join(TEX_DIR, "metallic.png")
    if os.path.exists(met_path):
        tex_met = load_tex("metallic.png", "Non-Color")
        links.new(tex_met.outputs["Color"], bsdf.inputs["Metallic"])
    else:
        bsdf.inputs["Metallic"].default_value = 0.08

    rgh_path = os.path.join(TEX_DIR, "roughness.png")
    if os.path.exists(rgh_path):
        tex_rgh = load_tex("roughness.png", "Non-Color")
        links.new(tex_rgh.outputs["Color"], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = 0.72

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


_BRICK_TILES = {
    "crimson_plain",
    "crimson_magma",
    "crimson_magma_b",
    "crimson_magma_c",
    "crimson_magma_d",
    "crimson_magma_e",
    "crimson_magma_f",
    "obsidian_purple",
}

_BRICK_SPANS = {
    1: (0.25, 0.50),
    2: (0.25, 0.75),
    3: (0.00, 0.75),
    4: (0.00, 1.00),
}


def _auto_brick_uv_sub(fw, fh, tile_name, rot90=0):
    """Snap face UVs to whole 16px bricks at uniform ~42 px/stud texel density."""
    if tile_name not in _BRICK_TILES:
        return None
    if rot90 % 2 == 1:
        fw, fh = fh, fw
    nu = max(1, min(4, int(round(fw / 0.38))))
    nv = max(1, min(4, int(round(fh / 0.38))))
    if nu == 4 and nv == 4:
        return None
    su0, su1 = _BRICK_SPANS[nu]
    sv0, sv1 = _BRICK_SPANS[nv]
    return (su0, sv0, su1, sv1)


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
        ("front",  (0, 1, 5, 4), size[0], size[2]),
        ("back",   (2, 3, 7, 6), size[0], size[2]),
        ("right",  (1, 2, 6, 5), size[1], size[2]),
        ("left",   (3, 0, 4, 7), size[1], size[2]),
        ("top",    (7, 6, 5, 4), size[0], size[1]),
        ("bottom", (3, 2, 1, 0), size[0], size[1]),
    ]
    ft = face_tiles or {}
    fo = face_opts or {}
    for fname, idxs, fw, fh in face_defs:
        f = bm.faces.new([vs[i] for i in idxs])
        f.smooth = False
        opts = fo.get(fname, {})
        t_use = ft.get(fname, tile)
        r90 = opts.get("rot90", 0)
        uv_sub = opts.get("uv_sub", None)
        if uv_sub is None:
            uv_sub = _auto_brick_uv_sub(fw, fh, t_use, r90)
        set_quad_uv(
            f, uv_layer, uv_reg, t_use,
            flip_u=opts.get("flip_u", False),
            flip_v=opts.get("flip_v", False),
            rot90=r90,
            uv_sub=uv_sub,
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
        ("front",  (0, 1, 5, 4), size_w_l_h[0], size_w_l_h[2]),
        ("back",   (2, 3, 7, 6), size_w_l_h[0], size_w_l_h[2]),
        ("right",  (1, 2, 6, 5), size_w_l_h[1], size_w_l_h[2]),
        ("left",   (3, 0, 4, 7), size_w_l_h[1], size_w_l_h[2]),
        ("top",    (7, 6, 5, 4), size_w_l_h[0], size_w_l_h[1]),
        ("bottom", (3, 2, 1, 0), size_w_l_h[0], size_w_l_h[1]),
    ]
    ft = face_tiles or {}
    fo = face_opts or {}
    for fname, idxs, fw, fh in face_defs:
        f = bm.faces.new([vs[i] for i in idxs])
        f.smooth = False
        opts = fo.get(fname, {})
        t_use = ft.get(fname, tile)
        r90 = opts.get("rot90", 0)
        uv_sub = opts.get("uv_sub", None)
        if uv_sub is None:
            uv_sub = _auto_brick_uv_sub(fw, fh, t_use, r90)
        set_quad_uv(
            f, uv_layer, uv_reg, t_use,
            flip_u=opts.get("flip_u", False),
            flip_v=opts.get("flip_v", False),
            rot90=r90,
            uv_sub=uv_sub,
        )


def add_px_taper(bm, uv_layer, uv_reg, pts, radii, tile="horn_bone", sides=4, cap_ends=True, up_hint=Vector((0, 0, 1)), continuous_v=False):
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

    denom = float(max(1, n_pts - 1))
    for i in range(n_pts - 1):
        r0, r1 = rings[i], rings[i + 1]
        uv_sub = (0.04, i / denom, 0.96, (i + 1) / denom) if continuous_v else None
        for s in range(sides):
            sn = (s + 1) % sides
            f = bm.faces.new([r0[s], r0[sn], r1[sn], r1[s]])
            f.smooth = False
            set_quad_uv(f, uv_layer, uv_reg, tile, uv_sub=uv_sub)

    if cap_ends:
        f0 = bm.faces.new(list(reversed(rings[0])))
        f0.smooth = False
        set_quad_uv(f0, uv_layer, uv_reg, tile, uv_sub=(0.15, 0.05, 0.85, 0.25) if continuous_v else None)
        f1 = bm.faces.new(rings[-1])
        f1.smooth = False
        set_quad_uv(f1, uv_layer, uv_reg, tile, uv_sub=(0.15, 0.75, 0.85, 0.95) if continuous_v else None)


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
    seg_len = (b_p - a_p).length
    w_avg = 0.5 * (w0 + w1)
    d_avg = 0.5 * (d0 + d1)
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
        ("front", (0, 1, 1, 0), w_avg, seg_len),
        ("right", (1, 2, 2, 1), d_avg, seg_len),
        ("back",  (2, 3, 3, 2), w_avg, seg_len),
        ("left",  (3, 0, 0, 3), d_avg, seg_len),
    ]
    for fname, (i0, i1, j1, j0), fw, fh_face in fdefs:
        f = bm.faces.new([r0[i0], r0[i1], r1[j1], r1[j0]])
        f.smooth = False
        t_use = ft.get(fname, tile)
        set_quad_uv(f, uv_layer, uv_reg, t_use, uv_sub=_auto_brick_uv_sub(fw, fh_face, t_use))
    f_bot = bm.faces.new([r0[3], r0[2], r0[1], r0[0]])
    f_bot.smooth = False
    t_bot = ft.get("bottom", tile)
    set_quad_uv(f_bot, uv_layer, uv_reg, t_bot, uv_sub=_auto_brick_uv_sub(w0, d0, t_bot))
    f_top = bm.faces.new([r1[0], r1[1], r1[2], r1[3]])
    f_top.smooth = False
    t_top = ft.get("top", tile)
    set_quad_uv(f_top, uv_layer, uv_reg, t_top, uv_sub=_auto_brick_uv_sub(w1, d1, t_top))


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

    n_seg = len(rings) - 1
    for i in range(n_seg):
        r0, r1 = rings[i], rings[i + 1]
        va, vb = i / float(n_seg), (i + 1) / float(n_seg)
        for s in range(4):
            sn = (s + 1) % 4
            f = bm.faces.new([r0[s], r0[sn], r1[sn], r1[s]])
            f.smooth = False
            set_quad_uv(f, uv_layer, uv_reg, tile, uv_sub=(0.06, va, 0.94, vb))
    f_back = bm.faces.new(list(reversed(rings[0])))
    f_back.smooth = False
    set_quad_uv(f_back, uv_layer, uv_reg, tile, uv_sub=(0.10, 0.06, 0.90, 0.25))
    f_tip = bm.faces.new(rings[-1])
    f_tip.smooth = False
    set_quad_uv(f_tip, uv_layer, uv_reg, tile, uv_sub=(0.10, 0.78, 0.90, 0.94))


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
