"""
Crimson Magma Dragon Boss — Minecraft / Hytale (Blockbench) 3D Build & Rig (Iteration 2)
Built to match user's multi-view turnaround concept sheet 1:1.

Iter 2 Upgrades:
  - Fixed outer wing web gap (100% solid scalloped bat-wing membranes, swept back in Top view!)
  - Single cohesive V-chevron chest plate (removed stacked triple chest plates)
  - Wider, chunkier lyre-curved cream horns + sharper dense fangs + clean single glowing eyes
  - Angled gold-trimmed obsidian shoulder pauldrons hugging shoulders
  - Tapered wedge-shaped cream claws on all 4 feet + chunkier 3-pronged tail trident
  - Bottom studio bounce light so Bottom view reads clearly
"""
import os
import sys
import json
import math
import bmesh
import bpy
from mathutils import Vector, Matrix, Euler

OUT_DIR  = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\crimson_dragon_hytale"
TEX_DIR  = os.path.join(OUT_DIR, "textures")
REN_DIR  = os.path.join(OUT_DIR, "renders")
ANIM_DIR = os.path.join(OUT_DIR, "anim")
BOSSES_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\bosses"
os.makedirs(REN_DIR, exist_ok=True)
os.makedirs(ANIM_DIR, exist_ok=True)
os.makedirs(BOSSES_DIR, exist_ok=True)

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
    mat = bpy.data.materials.new(name="Mat_CrimsonDragon_Hytale")
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.58
    bsdf.inputs["Metallic"].default_value = 0.08
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25

    tex_alb = nodes.new("ShaderNodeTexImage")
    img_alb = bpy.data.images.load(os.path.join(TEX_DIR, "crimson_dragon_albedo.png"))
    img_alb.colorspace_settings.name = "sRGB"
    tex_alb.image = img_alb
    tex_alb.interpolation = "Closest"
    tex_alb.extension = "CLIP"
    links.new(tex_alb.outputs["Color"], bsdf.inputs["Base Color"])

    tex_emi = nodes.new("ShaderNodeTexImage")
    img_emi = bpy.data.images.load(os.path.join(TEX_DIR, "crimson_dragon_emit.png"))
    img_emi.colorspace_settings.name = "sRGB"
    tex_emi.image = img_emi
    tex_emi.interpolation = "Closest"
    tex_emi.extension = "CLIP"
    if "Emission Color" in bsdf.inputs:
        links.new(tex_emi.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.45

    return mat


def _set_quad_uv(face, uv_layer, tile_name, flip_u=False, flip_v=False, rot90=0, uv_sub=None):
    u0, v0, u1, v1 = UV_REG[tile_name]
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


def add_px_box(bm, uv_layer, center, size, rot_euler=(0, 0, 0), tile="crimson_magma", face_tiles=None, face_opts=None):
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
        ("bottom", (3, 2, 1, 0)),
    ]
    ft = face_tiles or {}
    fo = face_opts or {}
    for fname, idxs in face_defs:
        f = bm.faces.new([vs[i] for i in idxs])
        f.smooth = False
        opts = fo.get(fname, {})
        _set_quad_uv(
            f, uv_layer, ft.get(fname, tile),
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


def add_px_taper(bm, uv_layer, pts, radii, tile="horn_bone", sides=4, cap_ends=True, up_hint=Vector((0, 0, 1))):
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
            _set_quad_uv(f, uv_layer, tile)

    if cap_ends:
        f0 = bm.faces.new(list(reversed(rings[0])))
        f0.smooth = False
        _set_quad_uv(f0, uv_layer, tile)
        f1 = bm.faces.new(rings[-1])
        f1.smooth = False
        _set_quad_uv(f1, uv_layer, tile)


def add_px_limb(bm, uv_layer, p0, p1, w0, d0, w1=None, d1=None, front_hint=Vector((0, -1, 0)),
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
        _set_quad_uv(f, uv_layer, ft.get(fname, tile))
    f_bot = bm.faces.new([r0[3], r0[2], r0[1], r0[0]])
    f_bot.smooth = False
    _set_quad_uv(f_bot, uv_layer, ft.get("bottom", tile))
    f_top = bm.faces.new([r1[0], r1[1], r1[2], r1[3]])
    f_top.smooth = False
    _set_quad_uv(f_top, uv_layer, ft.get("top", tile))


def add_dorsal_spike(bm, uv_layer, base_pos, dir_vec, width=0.44, depth=0.52, height=0.82, tile="spine_purple"):
    d = Vector(dir_vec).normalized()
    base = Vector(base_pos)
    add_px_taper(
        bm, uv_layer,
        [base - d * 0.12, base + d * (height * 0.52), base + d * height],
        [(width * 0.56, depth * 0.56), (width * 0.36, depth * 0.38), (0.04, 0.05)],
        tile=tile, sides=4, cap_ends=True, up_hint=Vector((1, 0, 0)),
    )


def add_solid_tri_panel(bm, uv_layer, p_a, p_b, p_c, thickness=0.06, uv_a=(0.5, 1.0), uv_b=(0.0, 0.0), uv_c=(1.0, 0.0)):
    """Watertight solid triangular wing-web slab between 3 points."""
    pa, pb, pc = Vector(p_a), Vector(p_b), Vector(p_c)
    nv = (pb - pa).cross(pc - pa)
    if nv.length < 1e-6:
        return
    off = nv.normalized() * (thickness * 0.5)
    fa = [bm.verts.new(pa + off), bm.verts.new(pb + off), bm.verts.new(pc + off)]
    ba = [bm.verts.new(pa - off), bm.verts.new(pb - off), bm.verts.new(pc - off)]

    u0, v0, u1, v1 = UV_REG["wing_membrane"]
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
        _set_quad_uv(fs, uv_layer, "crimson_plain")


def add_scalloped_wing_panel(bm, uv_layer, p_apex, p_tip_a, p_tip_b, thickness=0.06, arch_rise=0.55, steps=5):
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

    u0, v0, u1, v1 = UV_REG["wing_membrane"]
    du, dv = u1 - u0, v1 - v0

    def uv_apex():
        return (u0 + du * 0.5, v1)

    def uv_bot(i):
        t = i / float(steps)
        arch_v = math.sin(math.pi * t) * 0.25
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
        _set_quad_uv(frim, uv_layer, "crimson_plain")

    f_side_a = bm.faces.new([vf_apex, vb_apex, vb_bot[0], vf_bot[0]])
    f_side_a.smooth = False
    _set_quad_uv(f_side_a, uv_layer, "crimson_plain")
    f_side_b = bm.faces.new([vf_apex, vf_bot[-1], vb_bot[-1], vb_apex])
    f_side_b.smooth = False
    _set_quad_uv(f_side_b, uv_layer, "crimson_plain")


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


# ------------------------------------------------------------------
# 1. TORSO (Single Cohesive V-Chevron Breastplate + Molten Belly + Dense Dorsal Crest)
# ------------------------------------------------------------------
def build_torso(mat):
    bm, uv = make_bm()

    # Main upper chest / ribcage block
    add_px_box(
        bm, uv,
        center=(0.0, -2.55, 4.05), size=(3.15, 2.55, 2.35),
        rot_euler=(math.radians(-14), 0, 0),
        tile="crimson_magma",
        face_tiles={"front": "chest_lava", "bottom": "belly_lava", "top": "obsidian_purple"},
    )
    # Single proud V-chevron breastplate shield (cleanly shows the 4 V ribs once!)
    add_px_box(
        bm, uv,
        center=(0.0, -3.72, 3.85), size=(2.25, 0.85, 2.15),
        rot_euler=(math.radians(-20), 0, 0),
        tile="crimson_plain",
        face_tiles={"front": "chest_lava", "bottom": "belly_lava"},
        face_opts={"front": {"uv_sub": (0.04, 0.02, 0.96, 0.98)}},
    )
    # Sculpted crimson pectoral side armor flanking the V-chest
    for s in (-1, 1):
        add_px_box(
            bm, uv,
            center=(s * 1.25, -3.45, 4.15), size=(0.75, 1.05, 1.65),
            rot_euler=(math.radians(-18), s * math.radians(-10), 0),
            tile="crimson_magma",
        )

    # Mid-belly / waist tapered block
    add_px_box(
        bm, uv,
        center=(0.0, -0.75, 3.62), size=(2.65, 2.30, 1.95),
        rot_euler=(math.radians(-5), 0, 0),
        tile="crimson_magma_b",
        face_tiles={"bottom": "belly_lava", "top": "obsidian_purple"},
    )
    # Pelvis / hip block
    add_px_box(
        bm, uv,
        center=(0.0, 0.95, 3.45), size=(2.55, 2.05, 1.85),
        rot_euler=(math.radians(8), 0, 0),
        tile="crimson_magma",
        face_tiles={"bottom": "belly_lava", "top": "obsidian_purple"},
    )

    # Dark Obsidian-Purple Dorsal Spine Ridge + Scapula Wing Mounts
    add_px_box(bm, uv, (0.0, -2.35, 5.18), (1.75, 2.10, 0.56), rot_euler=(math.radians(-12), 0, 0), tile="obsidian_purple")
    add_px_box(bm, uv, (0.0, -0.55, 4.65), (1.42, 2.00, 0.50), rot_euler=(math.radians(-4), 0, 0), tile="obsidian_purple")
    add_px_box(bm, uv, (0.0,  1.05, 4.38), (1.32, 1.65, 0.48), rot_euler=(math.radians(8), 0, 0), tile="obsidian_purple")

    for s in (-1, 1):
        add_px_box(bm, uv, (s * 1.48, -2.85, 4.10), (0.88, 1.45, 1.35), tile="obsidian_purple")
        add_px_box(bm, uv, (s * 1.15, -1.55, 5.05), (0.86, 1.12, 0.82),
                   rot_euler=(math.radians(-10), s * math.radians(15), 0), tile="obsidian_purple")

    # Denser chunkier dorsal spines along back
    for yy, zz, h_sp in [
        (-2.90, 5.42, 0.92),
        (-2.20, 5.26, 0.95),
        (-1.50, 5.06, 0.92),
        (-0.80, 4.88, 0.90),
        (-0.10, 4.74, 0.88),
        ( 0.60, 4.60, 0.84),
        ( 1.30, 4.46, 0.80),
    ]:
        add_dorsal_spike(bm, uv, (0.0, yy, zz), (0.0, 0.42, 0.90), width=0.48, depth=0.58, height=h_sp, tile="spine_purple")

    return [finish_bm("CrimsonDragon_torso", bm, mat)]


# ------------------------------------------------------------------
# 2. NECK
# ------------------------------------------------------------------
def build_neck(mat):
    bm, uv = make_bm()

    add_px_limb(
        bm, uv,
        p0=(0.0, -3.20, 4.55), p1=(0.0, -3.65, 5.90),
        w0=1.88, d0=1.78, w1=1.62, d1=1.55,
        front_hint=Vector((0, -1, 0.25)),
        tile="crimson_magma",
        face_tiles={"front": "chest_lava", "back": "obsidian_purple"},
        extend_a=0.35, extend_b=0.22,
    )
    add_px_limb(
        bm, uv,
        p0=(0.0, -3.65, 5.90), p1=(0.0, -3.95, 7.05),
        w0=1.62, d0=1.52, w1=1.48, d1=1.44,
        front_hint=Vector((0, -1, 0.15)),
        tile="crimson_magma_b",
        face_tiles={"front": "chest_lava", "back": "obsidian_purple"},
        extend_a=0.22, extend_b=0.32,
    )
    for s in (-1, 1):
        add_px_box(bm, uv, (s * 0.82, -3.62, 5.75), (0.38, 1.08, 1.38),
                   rot_euler=(math.radians(-16), 0, s * math.radians(10)), tile="crimson_magma")

    for yy, zz, dvec, hh in [
        (-2.72, 5.45, (0.0, 0.72, 0.68), 0.86),
        (-2.96, 6.08, (0.0, 0.78, 0.62), 0.86),
        (-3.20, 6.68, (0.0, 0.82, 0.56), 0.82),
    ]:
        add_dorsal_spike(bm, uv, (0.0, yy, zz), dvec, width=0.44, depth=0.52, height=hh, tile="spine_purple")

    return [finish_bm("CrimsonDragon_neck", bm, mat)]


# ------------------------------------------------------------------
# 3. HEAD & ARTICULATED JAW (Clean Single Glowing Eye + Wider Lyre Horns + Chunky Fangs)
# ------------------------------------------------------------------
def build_head_and_jaw(mat):
    bm, uv = make_bm()

    # Main cranium
    add_px_box(
        bm, uv,
        center=(0.0, -4.35, 6.95), size=(1.82, 1.70, 1.40),
        rot_euler=(math.radians(4), 0, 0),
        tile="crimson_magma",
        face_tiles={"top": "obsidian_purple", "back": "obsidian_purple", "bottom": "mouth_dark"},
    )
    add_px_box(bm, uv, (0.0, -4.40, 7.64), (1.64, 1.58, 0.38), tile="obsidian_purple")
    add_px_box(bm, uv, (0.0, -5.25, 7.40), (1.36, 1.18, 0.32), tile="obsidian_purple")

    # Extended upper snout (cleanly mapped to head_side WITHOUT duplicate 2D eye!)
    add_px_box(
        bm, uv,
        center=(0.0, -5.65, 6.86), size=(1.30, 1.40, 0.76),
        tile="crimson_plain",
        face_tiles={
            "front": "head_front",
            "left": "head_side",
            "right": "head_side",
            "top": "obsidian_purple",
            "bottom": "mouth_dark",
        },
        face_opts={
            "left": {"flip_u": False},
            "right": {"flip_u": True},
        },
    )
    add_px_box(
        bm, uv,
        center=(0.0, -6.25, 6.82), size=(1.10, 0.38, 0.56),
        tile="crimson_plain",
        face_tiles={"front": "head_front", "top": "obsidian_purple", "bottom": "mouth_dark"},
    )

    # Single fierce 3D glowing orange-yellow eye tucked cleanly under dark angry brow
    for s in (-1, 1):
        add_px_box(bm, uv, (s * 0.78, -5.06, 7.22), (0.46, 0.78, 0.26),
                   rot_euler=(math.radians(12), s * math.radians(-14), s * math.radians(10)),
                   tile="obsidian_purple")
        add_px_box(bm, uv, (s * 0.74, -5.06, 6.98), (0.34, 0.60, 0.28),
                   rot_euler=(0, 0, s * math.radians(12)),
                   tile="mouth_dark")
        add_px_box(bm, uv, (s * 0.80, -5.12, 6.97), (0.28, 0.42, 0.18),
                   rot_euler=(math.radians(8), 0, s * math.radians(18)),
                   tile="lava_core")

    # Cheek & jawline spiky frills
    for s in (-1, 1):
        add_px_box(bm, uv, (s * 0.96, -4.35, 6.80), (0.38, 0.96, 0.54),
                   rot_euler=(0, 0, s * math.radians(-16)), tile="crimson_magma")
        for idx, (dz, dy, slen) in enumerate([(0.34, 0.0, 0.76), (0.04, 0.10, 0.68), (-0.24, 0.18, 0.56)]):
            add_dorsal_spike(
                bm, uv,
                (s * 1.00, -4.02 + dy, 6.84 + dz),
                (s * 0.50, 0.84, 0.18 - idx * 0.10),
                width=0.30, depth=0.32, height=slen, tile="spine_purple"
            )

    # Chunkier, sharper Upper Teeth & Canine Fangs (matches Close-up 1!)
    for s in (-1, 1):
        # Big front canine fang
        add_px_taper(bm, uv,
                     [(s * 0.46, -6.12, 6.52), (s * 0.46, -6.14, 6.18)],
                     [0.13, 0.02], tile="tooth_white", sides=4)
        for ty, th in [(-5.82, 0.24), (-5.50, 0.24), (-5.18, 0.22), (-4.88, 0.20)]:
            add_px_taper(bm, uv,
                         [(s * 0.53, ty, 6.52), (s * 0.53, ty, 6.52 - th)],
                         [0.10, 0.018], tile="tooth_white", sides=4)
    for sx in (-0.22, 0.0, 0.22):
        add_px_taper(bm, uv,
                     [(sx, -6.28, 6.52), (sx, -6.28, 6.32)],
                     [0.085, 0.015], tile="tooth_white", sides=4)

    # Twin Wide Lyre-Curved Cream Horns (chunkier & flared outward like Front & Back close-up 2!)
    for s in (-1, 1):
        add_px_box(bm, uv, (s * 0.74, -4.02, 7.64), (0.60, 0.60, 0.46),
                   rot_euler=(math.radians(-15), s * math.radians(24), 0), tile="obsidian_purple")
        horn_pts = [
            (s * 0.76, -3.96, 7.68),
            (s * 1.38, -3.65, 7.98),
            (s * 1.76, -3.32, 8.54),
            (s * 1.66, -3.12, 9.06),
            (s * 1.34, -3.02, 9.44),
        ]
        horn_rad = [0.33, 0.29, 0.23, 0.16, 0.05]
        add_px_taper(bm, uv, horn_pts, horn_rad, tile="horn_bone", sides=4, up_hint=Vector((0, -1, 0)))

    # Central Head Crown Dark-Purple Spikes
    for yy, zz, dvec, hh in [
        (-4.85, 7.74, (0.0, 0.45, 0.90), 0.64),
        (-4.25, 7.78, (0.0, 0.60, 0.80), 0.80),
        (-3.68, 7.58, (0.0, 0.72, 0.68), 0.84),
    ]:
        add_dorsal_spike(bm, uv, (0.0, yy, zz), dvec, width=0.42, depth=0.48, height=hh, tile="spine_purple")

    head_obj = finish_bm("CrimsonDragon_head", bm, mat)

    # --- LOWER JAW ---
    bm_j, uv_j = make_bm()
    add_px_box(bm_j, uv_j, (0.0, -4.35, 6.26), (1.34, 0.75, 0.44), tile="crimson_magma")
    add_px_box(
        bm_j, uv_j,
        center=(0.0, -5.40, 6.04), size=(1.14, 1.74, 0.42),
        rot_euler=(math.radians(12), 0, 0),
        tile="crimson_plain",
        face_tiles={"top": "mouth_dark", "bottom": "belly_lava"},
    )
    add_px_box(
        bm_j, uv_j,
        center=(0.0, -6.14, 5.90), size=(0.96, 0.44, 0.44),
        rot_euler=(math.radians(14), 0, 0),
        tile="crimson_magma",
        face_tiles={"top": "mouth_dark"},
    )
    for s in (-1, 1):
        add_px_taper(bm_j, uv_j,
                     [(s * 0.40, -6.04, 6.08), (s * 0.40, -6.08, 6.38)],
                     [0.11, 0.018], tile="tooth_white", sides=4)
        for ty, th in [(-5.74, 0.22), (-5.42, 0.22), (-5.10, 0.20)]:
            add_px_taper(bm_j, uv_j,
                         [(s * 0.45, ty, 6.16), (s * 0.45, ty, 6.16 + th)],
                         [0.09, 0.015], tile="tooth_white", sides=4)
    jaw_obj = finish_bm("CrimsonDragon_jaw", bm_j, mat)

    return [head_obj], [jaw_obj]


# ------------------------------------------------------------------
# 4. WINGS (100% Solid Webs — Swept Back Crescent Silhouette in Top & Front!)
# ------------------------------------------------------------------
def build_wing(side, mat):
    bm, uv = make_bm()
    s = float(side)

    # Swept wide with forward-arched leading edge & crescent trailing edge (matches Top & Front!)
    p_sh   = Vector((s * 1.15, -1.55, 4.95))
    p_elb  = Vector((s * 2.65, -0.95, 6.65))
    p_wr   = Vector((s * 4.45, -1.65, 8.55))

    # Outer leading-edge finger curving wide, slightly forward-out, and steeply down
    p_o1   = Vector((s * 6.45, -1.25, 7.65))
    p_o2   = Vector((s * 7.85, -0.45, 5.35))
    p_otip = Vector((s * 8.25,  0.25, 2.35))

    # 3 interior fingers sweeping down & back for deep bat-wing camber
    p_f1m  = Vector((s * 5.90, -0.55, 5.55))
    p_f1t  = Vector((s * 6.45,  0.15, 2.55))

    p_f2m  = Vector((s * 4.75, -0.45, 5.75))
    p_f2t  = Vector((s * 4.85,  0.25, 2.95))

    p_f3m  = Vector((s * 3.55, -0.35, 5.95))
    p_f3t  = Vector((s * 3.25,  0.25, 3.55))

    p_flank = Vector((s * 1.45, 0.75, 3.65))

    # Wing Arm Struts
    add_px_limb(bm, uv, p_sh, p_elb, 0.58, 0.58, 0.50, 0.50, tile="crimson_magma",
                face_tiles={"top": "obsidian_purple", "front": "obsidian_purple"})
    add_px_limb(bm, uv, p_elb, p_wr, 0.50, 0.50, 0.46, 0.46, tile="crimson_magma",
                face_tiles={"top": "obsidian_purple", "front": "obsidian_purple"})

    for jp, jsz in ((p_sh, 0.68), (p_elb, 0.60), (p_wr, 0.64)):
        add_px_box(bm, uv, jp, (jsz, jsz, jsz), tile="obsidian_purple")

    # Wing wrist thumb-claw spike
    add_px_taper(bm, uv,
                 [p_wr + Vector((0, 0, 0.15)), p_wr + Vector((s * 0.12, -0.35, 0.72)), p_wr + Vector((s * 0.18, -0.55, 1.18))],
                 [0.19, 0.11, 0.02], tile="spine_purple", sides=4)

    # Outer leading-edge armored finger chain
    for a, b, wa, wb in ((p_wr, p_o1, 0.42, 0.35), (p_o1, p_o2, 0.35, 0.27), (p_o2, p_otip, 0.27, 0.13)):
        add_px_limb(bm, uv, a, b, wa, wa, wb, wb, tile="crimson_plain",
                    face_tiles={"top": "obsidian_purple", "front": "obsidian_purple"}, extend_a=0.10, extend_b=0.10)
    add_px_taper(bm, uv, [p_otip, p_otip + Vector((s * 0.18, 0.15, -0.58))], [0.13, 0.02], tile="spine_purple", sides=4)

    # Interior finger struts
    for mid_p, tip_p in ((p_f1m, p_f1t), (p_f2m, p_f2t), (p_f3m, p_f3t)):
        add_px_limb(bm, uv, p_wr, mid_p, 0.27, 0.27, 0.21, 0.21, tile="obsidian_purple", extend_a=0.08, extend_b=0.08)
        add_px_limb(bm, uv, mid_p, tip_p, 0.21, 0.21, 0.12, 0.12, tile="crimson_plain",
                    face_tiles={"front": "obsidian_purple"}, extend_a=0.08, extend_b=0.08)

    add_px_limb(bm, uv, p_elb, p_flank, 0.25, 0.25, 0.18, 0.18, tile="obsidian_purple", extend_a=0.08, extend_b=0.15)

    # 100% Solid Watertight Wing Webs (ZERO triangular gaps!)
    add_solid_tri_panel(bm, uv, p_wr, p_o1, p_f1m, thickness=0.06, uv_a=(0.1, 0.9), uv_b=(0.9, 0.9), uv_c=(0.5, 0.45))
    add_solid_tri_panel(bm, uv, p_o1, p_o2, p_f1m, thickness=0.06, uv_a=(0.9, 0.9), uv_b=(0.95, 0.45), uv_c=(0.5, 0.45))
    add_scalloped_wing_panel(bm, uv, p_o2, p_otip, p_f1t, thickness=0.06, arch_rise=0.58, steps=5)
    # Fill triangle between p_o2, p_f1t, p_f1m cleanly
    add_solid_tri_panel(bm, uv, p_o2, p_f1t, p_f1m, thickness=0.06, uv_a=(0.9, 0.5), uv_b=(0.5, 0.05), uv_c=(0.45, 0.5))

    add_scalloped_wing_panel(bm, uv, p_wr, p_f1t, p_f2t, thickness=0.06, arch_rise=0.72, steps=5)
    add_scalloped_wing_panel(bm, uv, p_wr, p_f2t, p_f3t, thickness=0.06, arch_rise=0.75, steps=5)
    add_scalloped_wing_panel(bm, uv, p_elb, p_f3t, p_flank, thickness=0.06, arch_rise=0.70, steps=5)
    add_solid_tri_panel(bm, uv, p_wr, p_elb, p_f3t, thickness=0.06, uv_a=(0.6, 0.95), uv_b=(0.1, 0.6), uv_c=(0.45, 0.1))

    tag = "wing_L" if side > 0 else "wing_R"
    return [finish_bm(f"CrimsonDragon_{tag}", bm, mat)]


# ------------------------------------------------------------------
# 5. FORELEGS (Angled Gold-Trimmed Pauldrons + Tapered Wedge Claws)
# ------------------------------------------------------------------
def build_foreleg(side, mat):
    bm, uv = make_bm()
    s = float(side)

    p_sh  = Vector((s * 2.02, -2.95, 4.25))
    p_elb = Vector((s * 2.38, -2.55, 2.55))
    p_wr  = Vector((s * 2.36, -3.25, 0.92))

    # --- ANGLED GOLD-TRIMMED OBSIDIAN PAULDRON (boldly visible from Front & 3/4!) ---
    p_rot = (math.radians(-6), s * math.radians(12), s * math.radians(-18))
    add_px_box(
        bm, uv,
        center=(s * 2.12, -3.02, 4.48), size=(1.12, 1.66, 1.42),
        rot_euler=p_rot,
        tile="crimson_magma",
    )
    add_px_box(
        bm, uv,
        center=(s * 2.48, -3.06, 4.58), size=(0.56, 1.58, 1.34),
        rot_euler=p_rot,
        tile="obsidian_purple",
        face_tiles={"left": "pauldron_rune", "right": "pauldron_rune", "top": "gold_trim"},
    )
    add_px_box(
        bm, uv,
        center=(s * 2.40, -3.06, 5.22), size=(0.76, 1.68, 0.22),
        rot_euler=p_rot,
        tile="gold_trim",
    )
    add_px_box(
        bm, uv,
        center=(s * 2.68, -3.12, 4.56), size=(0.28, 1.34, 1.18),
        rot_euler=p_rot,
        tile="pauldron_rune",
        face_tiles={"top": "gold_trim", "bottom": "gold_trim", "front": "gold_trim", "back": "gold_trim"},
    )

    add_px_limb(bm, uv, p_sh, p_elb, 1.18, 1.22, 1.08, 1.14, tile="crimson_magma",
                face_tiles={"back": "obsidian_purple"})
    add_px_box(bm, uv, p_elb + Vector((s * 0.14, 0.42, 0.10)), (0.86, 0.54, 0.68),
               rot_euler=(math.radians(15), 0, 0), tile="obsidian_purple")

    add_px_limb(bm, uv, p_elb, p_wr, 1.08, 1.12, 1.04, 1.06, tile="crimson_magma_b",
                face_tiles={"back": "obsidian_purple"})
    add_px_box(bm, uv, (s * 2.36, -3.22, 0.96), (1.16, 1.14, 0.34), tile="obsidian_purple")

    # Broad front paw planted cleanly on Z = 0.0
    add_px_box(bm, uv, (s * 2.36, -3.38, 0.44), (1.28, 1.24, 0.88), tile="crimson_magma",
               face_tiles={"bottom": "obsidian_purple"})

    # 3 Tapered Wedge Cream Claws sitting flush on Z = 0.0 (matches Close-up 6!)
    for cx_off, cl_len, cl_w in [(-0.42, 0.68, 0.30), (0.0, 0.78, 0.34), (0.42, 0.68, 0.30)]:
        cx = s * 2.36 + cx_off
        add_px_box(bm, uv, (cx, -3.96, 0.36), (cl_w + 0.04, 0.28, 0.50), tile="obsidian_purple")
        add_px_taper(
            bm, uv,
            [(cx, -4.02, 0.26), (cx, -4.02 - cl_len * 0.55, 0.22), (cx, -4.02 - cl_len, 0.12)],
            [(cl_w * 0.68, 0.30), (cl_w * 0.54, 0.22), (cl_w * 0.26, 0.12)],
            tile="claw_cream", sides=4, up_hint=Vector((0, 0, 1)),
        )

    tag = "foreleg_L" if side > 0 else "foreleg_R"
    return [finish_bm(f"CrimsonDragon_{tag}", bm, mat)]


# ------------------------------------------------------------------
# 6. HINDLEGS (Tapered Wedge Cream Claws)
# ------------------------------------------------------------------
def build_hindleg(side, mat):
    bm, uv = make_bm()
    s = float(side)

    p_hip  = Vector((s * 1.72, 0.85, 3.35))
    p_knee = Vector((s * 1.98, 0.15, 2.05))
    p_hock = Vector((s * 2.04, 1.48, 1.15))
    p_ank  = Vector((s * 2.02, 1.25, 0.55))

    add_px_box(bm, uv, (s * 1.52, 0.85, 3.35), (0.85, 1.55, 1.45), tile="obsidian_purple")
    add_px_limb(bm, uv, p_hip, p_knee, 1.22, 1.38, 1.06, 1.16, tile="crimson_magma",
                face_tiles={"back": "obsidian_purple"})
    add_px_box(bm, uv, p_knee + Vector((0, -0.32, 0.12)), (1.12, 0.62, 0.74),
               rot_euler=(math.radians(-15), 0, 0), tile="obsidian_purple")

    add_px_limb(bm, uv, p_knee, p_hock, 1.02, 1.12, 0.92, 0.96, tile="crimson_magma_b",
                face_tiles={"back": "obsidian_purple"})
    add_px_box(bm, uv, p_hock + Vector((0, 0.25, 0.05)), (0.98, 0.62, 0.56), tile="obsidian_purple")

    add_px_limb(bm, uv, p_hock, p_ank, 0.94, 0.94, 1.02, 1.04, tile="crimson_magma")
    add_px_box(bm, uv, (s * 2.02, 0.95, 0.42), (1.20, 1.22, 0.84), tile="crimson_magma",
               face_tiles={"bottom": "obsidian_purple"})

    for cx_off, cl_len, cl_w in [(-0.39, 0.64, 0.28), (0.0, 0.74, 0.32), (0.39, 0.64, 0.28)]:
        cx = s * 2.02 + cx_off
        add_px_box(bm, uv, (cx, 0.36, 0.34), (cl_w + 0.04, 0.26, 0.46), tile="obsidian_purple")
        add_px_taper(
            bm, uv,
            [(cx, 0.30, 0.24), (cx, 0.30 - cl_len * 0.55, 0.20), (cx, 0.30 - cl_len, 0.11)],
            [(cl_w * 0.68, 0.28), (cl_w * 0.54, 0.20), (cl_w * 0.26, 0.11)],
            tile="claw_cream", sides=4, up_hint=Vector((0, 0, 1)),
        )

    tag = "hindleg_L" if side > 0 else "hindleg_R"
    return [finish_bm(f"CrimsonDragon_{tag}", bm, mat)]


# ------------------------------------------------------------------
# 7. TAIL (Chunkier Dorsal Spikes + Wider 3-Pronged Dark-Purple Trident Mace)
# ------------------------------------------------------------------
def build_tail_segments(mat):
    out_groups = []
    segs = [
        ("tail_1", (0.0, 1.55, 3.25), (0.0, 3.70, 2.38), 1.85, 1.55, 1.32, 1.15, 3, False),
        ("tail_2", (0.0, 3.60, 2.40), (0.0, 5.95, 2.05), 1.34, 1.16, 0.92, 0.85, 4, False),
        ("tail_3", (0.0, 5.85, 2.06), (0.0, 7.85, 3.05), 0.94, 0.86, 0.56, 0.54, 3, True),
    ]
    for tag, p0, p1, w0, d0, w1, d1, n_sp, has_trident in segs:
        bm, uv = make_bm()
        p0v, p1v = Vector(p0), Vector(p1)
        add_px_box(bm, uv, p0v, (w0 * 0.88, 0.48, d0 * 0.88), tile="obsidian_purple")
        add_px_limb(
            bm, uv, p0v, p1v, w0, d0, w1, d1,
            front_hint=Vector((0, 0, -1)),
            tile="crimson_magma",
            face_tiles={"front": "tail_under", "back": "obsidian_purple"},
            extend_a=0.14, extend_b=0.12,
        )
        for k in range(n_sp):
            t = (k + 0.5) / float(n_sp)
            sp_pos = p0v.lerp(p1v, t) + Vector((0, 0, (d0 * (1 - t) + d1 * t) * 0.45))
            sp_h = 0.80 - (0.18 if tag == "tail_3" else 0.0)
            add_dorsal_spike(bm, uv, sp_pos, (0.0, 0.48, 0.86), width=0.36, depth=0.44, height=sp_h, tile="spine_purple")

        if has_trident:
            mace_c = p1v + Vector((0.0, 0.24, 0.12))
            add_px_box(bm, uv, mace_c, (1.02, 0.62, 0.72), rot_euler=(math.radians(15), 0, 0), tile="obsidian_purple")
            add_px_box(bm, uv, mace_c + Vector((0, 0.18, 0)), (0.38, 0.38, 0.38), tile="lava_core")

            # Central spear spike
            add_px_taper(
                bm, uv,
                [mace_c + Vector((0, 0.22, 0.05)), mace_c + Vector((0, 1.05, 0.24)), mace_c + Vector((0, 1.72, 0.40))],
                [(0.40, 0.40), (0.28, 0.28), (0.04, 0.04)],
                tile="spine_purple", sides=4, up_hint=Vector((1, 0, 0)),
            )
            # Wider flared left/right curved trident prongs
            for s in (-1, 1):
                p_pts = [
                    mace_c + Vector((s * 0.32, 0.05, 0.02)),
                    mace_c + Vector((s * 0.96, 0.28, 0.08)),
                    mace_c + Vector((s * 1.14, 0.92, 0.20)),
                    mace_c + Vector((s * 0.86, 1.38, 0.30)),
                ]
                add_px_taper(bm, uv, p_pts, [(0.28, 0.28), (0.25, 0.25), (0.18, 0.18), (0.04, 0.04)],
                             tile="spine_purple", sides=4, up_hint=Vector((0, 0, 1)))

        out_groups.append([finish_bm(f"CrimsonDragon_{tag}", bm, mat)])
    return out_groups


def build_r6_scale_dummy(mat):
    bm, uv = make_bm()
    s = 1.25
    cx, cy = 1.15, -6.40
    add_px_box(bm, uv, (cx - 0.11 * s, cy, 0.20 * s), (0.18 * s, 0.18 * s, 0.40 * s), tile="scale_dummy")
    add_px_box(bm, uv, (cx + 0.11 * s, cy, 0.20 * s), (0.18 * s, 0.18 * s, 0.40 * s), tile="scale_dummy")
    add_px_box(bm, uv, (cx,            cy, 0.60 * s), (0.40 * s, 0.20 * s, 0.40 * s), tile="scale_dummy")
    add_px_box(bm, uv, (cx - 0.29 * s, cy, 0.60 * s), (0.16 * s, 0.18 * s, 0.40 * s), tile="scale_dummy")
    add_px_box(bm, uv, (cx + 0.29 * s, cy, 0.60 * s), (0.16 * s, 0.18 * s, 0.40 * s), tile="scale_dummy")
    add_px_box(bm, uv, (cx,            cy, 0.91 * s), (0.22 * s, 0.22 * s, 0.22 * s), tile="scale_dummy")
    return finish_bm("Preview_R6_ScaleDummy", bm, mat)


# ------------------------------------------------------------------
# 8. RIGGING & IDLE BREATHING ANIMATION
# ------------------------------------------------------------------
def rig_dragon(bone_groups):
    arm_data = bpy.data.armatures.new("CrimsonDragon_Armature")
    arm_obj = bpy.data.objects.new("CrimsonDragon_Rig", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    def add_bone(bname, parent_name, h, t):
        b = arm_data.edit_bones.new(bname)
        b.head = Vector(h)
        b.tail = Vector(t)
        if parent_name:
            b.parent = arm_data.edit_bones[parent_name]

    add_bone("root",      None,     (0,  0.00, 0.00), (0,  0.00, 1.50))
    add_bone("torso",     "root",   (0, -0.75, 3.65), (0, -3.55, 4.15))
    add_bone("neck",      "torso",  (0, -3.20, 4.55), (0, -3.95, 7.05))
    add_bone("head",      "neck",   (0, -3.95, 7.05), (0, -6.22, 6.82))
    add_bone("jaw",       "head",   (0, -4.25, 6.28), (0, -6.12, 5.95))
    add_bone("wing_L",    "torso",  ( 1.15, -1.55, 4.95), ( 4.45, -1.65, 8.55))
    add_bone("wing_R",    "torso",  (-1.15, -1.55, 4.95), (-4.45, -1.65, 8.55))
    add_bone("foreleg_L", "torso",  ( 2.02, -2.95, 4.25), ( 2.36, -3.25, 0.10))
    add_bone("foreleg_R", "torso",  (-2.02, -2.95, 4.25), (-2.36, -3.25, 0.10))
    add_bone("hindleg_L", "torso",  ( 1.72,  0.85, 3.35), ( 2.02,  0.95, 0.10))
    add_bone("hindleg_R", "torso",  (-1.72,  0.85, 3.35), (-2.02,  0.95, 0.10))
    add_bone("tail_1",    "torso",  (0, 1.55, 3.25), (0, 3.65, 2.38))
    add_bone("tail_2",    "tail_1", (0, 3.65, 2.38), (0, 5.90, 2.05))
    add_bone("tail_3",    "tail_2", (0, 5.90, 2.05), (0, 7.85, 3.05))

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
        pb.location = (0, 0, 0)
        pb.rotation_euler = (0, 0, 0)
        pb.keyframe_insert("location", frame=0)
        pb.keyframe_insert("rotation_euler", frame=0)

    TAU = 2.0 * math.pi
    for f in range(1, n_frames + 2):
        scene.frame_set(f)
        ph = TAU * ((f - 1) / float(n_frames))
        heave = math.sin(ph) * 0.14

        pb_t = arm_obj.pose.bones["torso"]
        pb_t.location = (0, 0, heave)
        pb_t.rotation_euler = (math.radians(math.sin(ph) * 2.0), 0, 0)
        pb_t.keyframe_insert("location", frame=f)
        pb_t.keyframe_insert("rotation_euler", frame=f)

        for lname in ("foreleg_L", "foreleg_R", "hindleg_L", "hindleg_R"):
            pbl = arm_obj.pose.bones[lname]
            pbl.location = (0, 0, -heave * 0.92)
            pbl.rotation_euler = (math.radians(-math.sin(ph) * 1.5), 0, 0)
            pbl.keyframe_insert("location", frame=f)
            pbl.keyframe_insert("rotation_euler", frame=f)

        pb_n = arm_obj.pose.bones["neck"]
        pb_n.rotation_euler = (math.radians(-math.sin(ph - 0.25) * 4.0), 0, math.radians(math.sin(ph) * 2.5))
        pb_n.keyframe_insert("rotation_euler", frame=f)

        pb_h = arm_obj.pose.bones["head"]
        pb_h.rotation_euler = (math.radians(math.sin(ph - 0.45) * 4.5), 0, math.radians(-math.cos(ph) * 3.5))
        pb_h.keyframe_insert("rotation_euler", frame=f)

        pb_j = arm_obj.pose.bones["jaw"]
        pb_j.rotation_euler = (math.radians(1.5 + max(0.0, math.sin(ph - 0.35)) * 11.0), 0, 0)
        pb_j.keyframe_insert("rotation_euler", frame=f)

        for wname, sgn in (("wing_L", 1), ("wing_R", -1)):
            pb = arm_obj.pose.bones[wname]
            pb.rotation_euler = (math.radians(math.sin(ph - 0.4) * 4.5),
                                 math.radians(sgn * math.sin(ph - 0.2) * 7.5),
                                 math.radians(sgn * math.cos(ph) * 3.5))
            pb.keyframe_insert("rotation_euler", frame=f)

        for tname, lag, amp_z, amp_x in (("tail_1", 0.3, 6.0, 2.5), ("tail_2", 0.8, 10.0, 4.0), ("tail_3", 1.3, 14.0, 5.0)):
            pb = arm_obj.pose.bones[tname]
            pb.rotation_euler = (math.radians(math.sin(ph - lag) * amp_x), 0, math.radians(math.cos(ph - lag) * amp_z))
            pb.keyframe_insert("rotation_euler", frame=f)

    bpy.ops.object.mode_set(mode="OBJECT")


# ------------------------------------------------------------------
# 9. STUDIO LIGHTING, RENDERING & ROBLOX GLB EXPORT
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
    bg.inputs[0].default_value = srgb("#15141A")
    bg.inputs[1].default_value = 0.85

    def add_sun(name, energy, rot_deg, color):
        ld = bpy.data.lights.new(name=name, type="SUN")
        ld.energy = energy
        ld.color = color
        ld.angle = math.radians(20.0)
        lo = bpy.data.objects.new(name=name, object_data=ld)
        bpy.context.collection.objects.link(lo)
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        return lo

    add_sun("KeySun",    2.55, (42, -18,  36), (1.00, 0.97, 0.94))
    add_sun("FrontFill", 1.65, (64,   8, -18), (0.98, 0.96, 0.98))
    add_sun("BackRim",   1.50, (48,  14, 162), (1.00, 0.90, 0.80))
    add_sun("SideFill",  1.10, (50,  24, -95), (0.94, 0.97, 1.00))
    bot_sun = add_sun("BottomFill", 1.40, (175, 0, 0), (1.00, 0.92, 0.85))
    bot_sun.hide_render = True

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 60.0
    cam_obj = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj, bot_sun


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
    g_wl = build_wing( 1, mat)
    g_wr = build_wing(-1, mat)
    g_fl = build_foreleg( 1, mat)
    g_fr = build_foreleg(-1, mat)
    g_hl = build_hindleg( 1, mat)
    g_hr = build_hindleg(-1, mat)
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
    bpy.context.scene.frame_set(0)

    for o in bpy.context.scene.objects:
        o.select_set(o == arm_obj or o.parent == arm_obj)
    bpy.context.view_layer.objects.active = arm_obj

    glb_path = os.path.join(OUT_DIR, "CrimsonDragon_Hytale_rig.glb")
    glb_bosses_path = os.path.join(BOSSES_DIR, "CrimsonDragon_Hytale_rig.glb")
    for p in (glb_path, glb_bosses_path):
        bpy.ops.export_scene.gltf(
            filepath=p,
            use_selection=True,
            export_format="GLB",
            export_image_format="AUTO",
            export_yup=True,
            export_skins=True,
            export_animations=True,
        )
    print("GLB_OK ->", glb_path)

    dummy_obj = build_r6_scale_dummy(mat)
    cam, bot_sun = setup_studio(res=680)
    bpy.context.scene.frame_set(0)

    views = [
        ("view_front",      (  0.0, -30.5,  4.85), (0.0,  0.5,  4.65), 68.0, False, 0.0,   False),
        ("view_left_side",  (-30.5,   0.8,  4.85), (0.0,  1.2,  4.65), 68.0, False, 0.0,   False),
        ("view_back",       (  0.0,  32.5,  4.85), (0.0,  0.5,  4.65), 68.0, False, 0.0,   False),
        ("view_right_side", ( 30.5,   0.8,  4.85), (0.0,  1.2,  4.65), 68.0, False, 0.0,   False),
        ("view_q_fl",       (-21.5, -22.5,  6.40), (0.0,  0.6,  4.50), 54.0, True,  0.0,   False),
        ("view_q_fr",       ( 21.5, -22.5,  6.40), (0.0,  0.6,  4.50), 54.0, False, 0.0,   False),
        ("view_q_bl",       (-21.5,  23.5,  6.60), (0.0,  0.8,  4.50), 54.0, False, 0.0,   False),
        ("view_q_br",       ( 21.5,  23.5,  6.60), (0.0,  0.8,  4.50), 54.0, False, 0.0,   False),
        ("view_top",        (  0.0,   1.2, 35.00), (0.0,  1.2,  3.50), 66.0, False, 180.0, False),
        ("view_bottom",     (  0.0,   1.2,-29.00), (0.0,  1.2,  3.50), 66.0, False, 0.0,   True),
    ]
    for vname, cpos, ctgt, lens, show_d, roll, use_bot in views:
        dummy_obj.hide_render = not show_d
        bot_sun.hide_render = not use_bot
        point_camera(cam, cpos, ctgt, lens=lens, roll_deg=roll)
        bpy.context.scene.render.filepath = os.path.join(REN_DIR, f"{vname}.png")
        bpy.ops.render.render(write_still=True)

    bot_sun.hide_render = True
    dummy_obj.hide_render = True
    closeups = [
        ("c_head",     (-6.2, -9.8, 7.2), (0.0, -4.8, 6.9), 65.0),
        ("c_pauldron", ( 7.8, -5.8, 4.8), (2.4, -2.9, 4.5), 65.0),
        ("c_chest",    ( 0.0, -10.5, 4.1), (0.0, -3.7, 3.9), 65.0),
        ("c_foot",     ( 5.4, -7.2, 1.3), (2.3, -3.7, 0.4), 65.0),
        ("c_tail",     ( 6.8,  6.6, 3.0), (0.0,  6.8, 2.5), 62.0),
    ]
    for cname, cpos, ctgt, lens in closeups:
        point_camera(cam, cpos, ctgt, lens=lens)
        bpy.context.scene.render.filepath = os.path.join(REN_DIR, f"{cname}.png")
        bpy.ops.render.render(write_still=True)

    if render_idle:
        dummy_obj.hide_render = False
        bpy.context.scene.render.resolution_x = 1024
        bpy.context.scene.render.resolution_y = 1024
        point_camera(cam, (-21.5, -22.5, 6.40), (0.0, 0.6, 4.50), lens=54.0)
        bpy.context.scene.render.filepath = os.path.join(OUT_DIR, "CrimsonDragon_Hero_HD.png")
        bpy.ops.render.render(write_still=True)

        dummy_obj.hide_render = True
        bpy.context.scene.render.resolution_x = 560
        bpy.context.scene.render.resolution_y = 560
        for f in range(1, 61):
            bpy.context.scene.frame_set(f)
            bpy.context.scene.render.filepath = os.path.join(ANIM_DIR, f"idle_{f:03d}.png")
            bpy.ops.render.render(write_still=True)

    bpy.context.scene.frame_set(0)
    total_tris = sum(sum(max(1, len(p.vertices) - 2) for p in o.data.polygons) for o in all_meshes)
    print(f"CRIMSON_DRAGON_OK pieces={len(all_meshes)} total_tris={total_tris}")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "CrimsonDragon_Hytale.blend"))


if __name__ == "__main__":
    main()
