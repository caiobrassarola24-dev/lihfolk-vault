"""
1:1 Necromancer Lich Boss — Minecraft Mod / Hytale (Blockbench) Style matching user reference sheet!
Key features matched 1:1:
  - Unhooded skeletal skull + Dark Iron Crown with Greek meander bronze trim, green front gem & 4 curved iron horns.
  - Ribcage with thick curved bone ribs framing a central Neon Green Diamond Crystal in a bronze frame.
  - Angular tiered iron pauldrons with Neon Magenta runes & jagged purple spikes.
  - Wide-stanced heavy iron boots (with detailed sole in Bottom view), bronze greaves, pointed knee-guards,
    green-rune hip tassets & pointed center front stole.
  - Flowing multi-panel pixel-cutout tattered purple cape (Alpha MASK) reaching the ground with giant Neon Green
    trident rune on the back + shoulder-to-back iron chain & green brooch clasp.
  - Skeletal arms with green-rune cuffs, 5-finger articulated left claw hand, and right hand gripping the
    4-pronged Iron Claw Staff cradling a floating Neon Green polyhedral orb!
"""
import os
import json
import math
import bmesh
import bpy
from mathutils import Vector, Matrix, Euler

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\umbra_lich_hytale"
TEX_DIR = os.path.join(OUT_DIR, "textures")
REN_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(REN_DIR, exist_ok=True)

with open(os.path.join(TEX_DIR, "atlas_regions.json"), "r", encoding="utf-8") as f:
    UV_REG = json.load(f)

TILE_PX = {
    "skull_front":      (32, 32),
    "bone":             (64, 64),
    "bone_band":        (32, 32),
    "iron":             (64, 64),
    "cavity":           (32, 32),
    "bronze":           (64, 64),
    "meander":          (64, 16),
    "boot_sole":        (32, 32),
    "pauldron_rune":    (32, 32),
    "green_gem":        (32, 32),
    "mag_gem":          (32, 32),
    "green_rune_plate": (32, 32),
    "front_stole":      (32, 64),
    "cape_center":      (64, 96),
    "cape_side":        (64, 96),
    "cape_solid":       (64, 64),
    "chain":            (32, 32),
}

PX_PER_UNIT = 24.0


def make_material():
    mat = bpy.data.materials.new(name="Mat_NecroLich_Hytale")
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.60
    bsdf.inputs["Metallic"].default_value = 0.08
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25

    tex_alb = nodes.new("ShaderNodeTexImage")
    img_alb = bpy.data.images.load(os.path.join(TEX_DIR, "lich_hytale_albedo.png"))
    img_alb.colorspace_settings.name = "sRGB"
    tex_alb.image = img_alb
    tex_alb.interpolation = "Closest"
    tex_alb.extension = "CLIP"
    links.new(tex_alb.outputs["Color"], bsdf.inputs["Base Color"])

    # Hard binary alpha cutout (Alpha >= 0.5 -> opaque, < 0.5 -> transparent) for jagged cape tips!
    math_gt = nodes.new("ShaderNodeMath")
    math_gt.operation = "GREATER_THAN"
    math_gt.inputs[1].default_value = 0.5
    links.new(tex_alb.outputs["Alpha"], math_gt.outputs[0]) if False else links.new(tex_alb.outputs["Alpha"], math_gt.inputs[0])
    links.new(math_gt.outputs["Value"], bsdf.inputs["Alpha"])

    tex_emi = nodes.new("ShaderNodeTexImage")
    img_emi = bpy.data.images.load(os.path.join(TEX_DIR, "lich_hytale_emit.png"))
    img_emi.colorspace_settings.name = "sRGB"
    tex_emi.image = img_emi
    tex_emi.interpolation = "Closest"
    tex_emi.extension = "CLIP"
    if "Emission Color" in bsdf.inputs:
        links.new(tex_emi.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.85

    # Alpha clip settings for Blender 4.x / 5.x & glTF MASK export
    for attr, val in [("blend_method", "CLIP"), ("alpha_threshold", 0.5)]:
        if hasattr(mat, attr):
            setattr(mat, attr, val)
    return mat


def _set_uv_uniform(face, uv_layer, tile_name, face_w, face_h, stretch_uv=False, flip_u=False, flip_v=False):
    u0, v0, u1, v1 = UV_REG[tile_name]
    if not stretch_uv:
        tw, th = TILE_PX[tile_name]
        fu = min(1.0, max(0.08, (face_w * PX_PER_UNIT) / tw))
        fv = min(1.0, max(0.08, (face_h * PX_PER_UNIT) / th))
        du = (u1 - u0) * fu
        dv = (v1 - v0) * fv
        cu = 0.5 * (u0 + u1)
        cv = 0.5 * (v0 + v1)
        u0, u1 = cu - du * 0.5, cu + du * 0.5
        v0, v1 = cv - dv * 0.5, cv + dv * 0.5
    if flip_u:
        u0, u1 = u1, u0
    if flip_v:
        v0, v1 = v1, v0
    uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for loop, uv in zip(face.loops, uvs):
        loop[uv_layer].uv = uv


def add_box(bm, uv_layer, center, size, rot_euler=(0, 0, 0), tile="iron", face_tiles=None, stretch_faces=()):
    sx, sy, sz = size
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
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
    fdefs = [
        ("front",  (0, 1, 5, 4), sx, sz),
        ("back",   (2, 3, 7, 6), sx, sz),
        ("right",  (1, 2, 6, 5), sy, sz),
        ("left",   (3, 0, 4, 7), sy, sz),
        ("top",    (4, 5, 6, 7), sx, sy),
        ("bottom", (3, 2, 1, 0), sx, sy),
    ]
    for fname, idxs, fw, fh in fdefs:
        f = bm.faces.new([vs[i] for i in idxs])
        tname = (face_tiles or {}).get(fname, tile)
        _set_uv_uniform(f, uv_layer, tname, fw, fh, stretch_uv=(fname in stretch_faces))


def add_cape_sheet(bm, uv_layer, center, width_top, width_bot, height, rot_euler=(0, 0, 0), tile="cape_side", thickness=0.04):
    """Tapered double-sided Blockbench cape ribbon (narrow at shoulders, flared jagged at bottom!)."""
    htx, hbx = width_top * 0.5, width_bot * 0.5
    hy, hz = thickness * 0.5, height * 0.5
    xf = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    v0 = bm.verts.new(xf @ Vector((-hbx, -hy, -hz)))
    v1 = bm.verts.new(xf @ Vector(( hbx, -hy, -hz)))
    v2 = bm.verts.new(xf @ Vector(( htx, -hy,  hz)))
    v3 = bm.verts.new(xf @ Vector((-htx, -hy,  hz)))
    v4 = bm.verts.new(xf @ Vector(( hbx,  hy, -hz)))
    v5 = bm.verts.new(xf @ Vector((-hbx,  hy, -hz)))
    v6 = bm.verts.new(xf @ Vector((-htx,  hy,  hz)))
    v7 = bm.verts.new(xf @ Vector(( htx,  hy,  hz)))
    f_front = bm.faces.new([v0, v1, v2, v3])
    f_back  = bm.faces.new([v4, v5, v6, v7])
    _set_uv_uniform(f_front, uv_layer, tile, width_bot, height, stretch_uv=True)
    _set_uv_uniform(f_back,  uv_layer, tile, width_bot, height, stretch_uv=True, flip_u=True)


def add_segment(bm, uv_layer, p0, p1, w, d, tile="bone", stretch=False, face_tiles=None):
    v0, v1 = Vector(p0), Vector(p1)
    diff = v1 - v0
    length = diff.length
    if length < 1e-4:
        return
    center = (v0 + v1) * 0.5
    rot = diff.normalized().to_track_quat('Z', 'Y').to_euler('XYZ')
    add_box(bm, uv_layer, center, (w, d, length), rot, tile=tile, face_tiles=face_tiles,
            stretch_faces=("front", "back", "left", "right") if stretch else ())


def add_chain(bm, uv_layer, p0, p1, sag=0.25, steps=6, thickness=0.14):
    a, b = Vector(p0), Vector(p1)
    pts = []
    for i in range(steps + 1):
        t = i / steps
        p = a.lerp(b, t)
        p.z -= sag * 4.0 * t * (1.0 - t)
        pts.append(p)
    for i, (q0, q1) in enumerate(zip(pts, pts[1:])):
        w = thickness if (i % 2 == 0) else thickness * 0.72
        d = thickness * 0.72 if (i % 2 == 0) else thickness
        add_segment(bm, uv_layer, q0, q1, w, d, tile="chain", stretch=True)


# ==============================================================================
# BONE HIERARCHY (10 bones — sturdy Boss Necromancer proportions matching ref!)
# ==============================================================================
# Reference proportions: Total height ~ 4.85 units (feet at Z=0, crown top at Z=4.85),
# broad shoulders spanning X = +-1.65, wide sturdy stance feet at X = +-0.58.
BONES = [
    ("root",     None,       (0.0,   0.0, 0.0),  (0.0,  0.0, 1.85)),
    ("torso",    "root",     (0.0,   0.0, 1.95), (0.0,  0.0, 3.65)),
    ("head",     "torso",    (0.0,   0.0, 3.68), (0.0,  0.0, 4.90)),
    ("jaw",      "head",     (0.0,  -0.06, 3.74), (0.0, -0.52, 3.66)),
    ("armR",     "torso",    (-1.26, 0.0, 3.45), (-1.66, -0.06, 2.55)),
    ("forearmR", "armR",     (-1.66, -0.06, 2.55), (-1.82, -0.68, 2.15)),
    ("staff",    "forearmR", (-1.82, -0.68, 2.15), (-1.82, -0.68, 4.65)),
    ("armL",     "torso",    (1.26,  0.0, 3.45), (1.72,  0.0, 2.55)),
    ("forearmL", "armL",     (1.72,  0.0, 2.55), (2.06, -0.64, 2.15)),
]


def build_part_mesh(name, build_fn, mat):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    build_fn(bm, uv_layer)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def build_root_legs_and_cape(bm, uv):
    """Wide-stanced armored iron boots, green-rune tassets, front stole, belt & trailing jagged purple cape!"""
    # 1. Heavy Armored Legs & Boots (matching Front, Side & Bottom sole!)
    for sx in (-1, 1):
        px = sx * 0.58
        # Heavy boot block + sole detail on bottom!
        add_box(bm, uv, (px, -0.08, 0.24), (0.64, 0.96, 0.48), tile="iron",
                face_tiles={"bottom": "boot_sole"}, stretch_faces=("bottom",))
        # Bronze boot cuff & toe plate
        add_box(bm, uv, (px, -0.44, 0.20), (0.56, 0.28, 0.34), tile="bronze")
        add_box(bm, uv, (px, -0.04, 0.56), (0.56, 0.68, 0.16), tile="bronze")
        # Lower shin armor + green rune detail
        add_box(bm, uv, (px, 0.0, 0.98), (0.52, 0.58, 0.72), tile="iron",
                face_tiles={"front": "green_rune_plate"}, stretch_faces=("front",))
        # Pointed Knee-Guard with green accent
        add_box(bm, uv, (px, -0.32, 1.38), (0.48, 0.26, 0.42), (math.radians(-10), 0, 0), tile="iron",
                face_tiles={"front": "green_rune_plate"}, stretch_faces=("front",))
        add_box(bm, uv, (px, -0.36, 1.62), (0.28, 0.16, 0.18), tile="bronze")
        # Upper thigh
        add_box(bm, uv, (px, 0.02, 1.66), (0.48, 0.54, 0.52), tile="iron")

    # 2. Pelvis / Belt + Front Green Diamond Buckle + Pointed Front Stole & Side Tassets
    add_box(bm, uv, (0.0, 0.02, 1.98), (1.46, 0.92, 0.32), tile="iron",
            face_tiles={"front": "meander", "back": "meander"}, stretch_faces=("front", "back"))
    # Bronze buckle + neon green diamond gem
    add_box(bm, uv, (0.0, -0.48, 1.98), (0.42, 0.18, 0.38), tile="bronze")
    add_box(bm, uv, (0.0, -0.54, 1.98), (0.24, 0.12, 0.24), (0, math.radians(45), 0), tile="green_gem", stretch_faces=("front",))

    # Center Pointed Front Tabard / Stole with Neon Green Trident Rune
    add_box(bm, uv, (0.0, -0.50, 1.24), (0.46, 0.14, 1.16), (math.radians(8), 0, 0),
            tile="front_stole", stretch_faces=("front", "back"))
    add_box(bm, uv, (0.0, -0.56, 0.60), (0.28, 0.14, 0.26), (math.radians(8), math.radians(45), 0), tile="bronze")

    # Flanking Angled Hip Tassets (iron plates + bronze trim + green rune!)
    for sx in (-1, 1):
        add_box(bm, uv, (sx * 0.72, -0.36, 1.38), (0.58, 0.18, 0.96),
                (math.radians(10), math.radians(sx * -14), math.radians(sx * 12)),
                tile="green_rune_plate", stretch_faces=("front", "back"))
        add_box(bm, uv, (sx * 0.94, 0.06, 1.44), (0.20, 0.76, 0.88),
                (math.radians(2), math.radians(sx * -22), 0),
                tile="iron", face_tiles={"left": "green_rune_plate", "right": "green_rune_plate"}, stretch_faces=("left", "right"))

    # 3. Flowing Multi-Panel Tapered Jagged Purple Cape (narrow at shoulder collar, flaring wide to ground!)
    # Upper back shoulder yoke (dark purple tucked cleanly under pauldrons)
    add_box(bm, uv, (0.0, 0.56, 3.05), (1.42, 0.24, 0.72), (math.radians(-22), 0, 0), tile="cape_solid")

    # 7 Overlapping Tapered Jagged Cape Ribbons arranged in a dramatic wide ground-sweeping fan!
    # Center long panel with glowing Neon Green Trident Rune (slanted cleanly down to Y=1.95, Z=0.08!)
    add_cape_sheet(bm, uv, (0.0, 1.30, 1.66), width_top=1.08, width_bot=1.84, height=3.40,
                   rot_euler=(math.radians(-30), 0, 0), tile="cape_center")
    # Inner Left & Right tapered ribbons
    for sx in (-1, 1):
        add_cape_sheet(bm, uv, (sx * 0.88, 1.12, 1.56), width_top=0.78, width_bot=1.52, height=3.22,
                       rot_euler=(math.radians(-26), math.radians(sx * -10), math.radians(sx * -18)),
                       tile="cape_side")
        # Outer sweeping side cape wings (tapered at top so NO square block sticks out past shoulders!)
        add_cape_sheet(bm, uv, (sx * 1.48, 0.78, 1.44), width_top=0.52, width_bot=1.34, height=2.92,
                       rot_euler=(math.radians(-20), math.radians(sx * -16), math.radians(sx * -34)),
                       tile="cape_side")
        # Mid-layer jagged shoulder-cape overlaps
        add_cape_sheet(bm, uv, (sx * 0.68, 0.96, 2.28), width_top=0.64, width_bot=1.18, height=1.80,
                       rot_euler=(math.radians(-30), math.radians(sx * -8), math.radians(sx * -16)),
                       tile="cape_side")


def build_torso(bm, uv):
    """Skeletal Spine & Ribcage over Dark Iron Core + Big Chest Green Diamond + Pauldrons + Back Chain."""
    # Dark Iron Back & Core Armor
    add_box(bm, uv, (0.0, 0.14, 2.82), (1.36, 0.68, 1.46), tile="iron")
    # Bronze collar with Greek meander trim
    add_box(bm, uv, (0.0, 0.0, 3.56), (1.42, 0.86, 0.24), tile="meander", stretch_faces=("front", "back", "left", "right"))

    # Upper Back Clasp + Green Gem + Catenary Iron Chain proudly ON TOP of upper cape (100% visible in Back view!)
    add_box(bm, uv, (0.0, 0.72, 3.24), (0.44, 0.22, 0.44), (0, math.radians(45), 0), tile="bronze")
    add_box(bm, uv, (0.0, 0.80, 3.24), (0.26, 0.16, 0.26), (0, math.radians(45), 0), tile="green_gem", stretch_faces=("back",))
    for sx in (-1, 1):
        add_chain(bm, uv, (sx * 1.24, 0.54, 3.58), (sx * 0.20, 0.76, 3.28), sag=0.14, steps=6, thickness=0.14)

    # Articulated Spine + 3 Pairs of Thick Curved Bone Ribs!
    for zv in (2.28, 2.62, 2.96, 3.30):
        add_box(bm, uv, (0.0, -0.06, zv), (0.38, 0.44, 0.24), tile="bone_band")
    for i, zr in enumerate((2.46, 2.86, 3.26)):
        rw = 0.68 + (1 if i == 1 else 0) * 0.12
        for sx in (-1, 1):
            add_box(bm, uv, (sx * (rw * 0.66), -0.22, zr), (rw, 0.24, 0.20),
                    (0, math.radians(sx * -8), math.radians(sx * -22)), tile="bone")
            add_box(bm, uv, (sx * (rw * 0.48), -0.44, zr - 0.04), (0.46, 0.20, 0.18),
                    (0, math.radians(sx * -10), math.radians(sx * 24)), tile="bone")

    # Iconic Big Glowing GREEN Diamond Gem in Square Bronze Frame on Chest!
    add_box(bm, uv, (0.0, -0.44, 2.94), (0.58, 0.22, 0.58), (0, math.radians(45), 0), tile="bronze")
    add_box(bm, uv, (0.0, -0.50, 2.94), (0.40, 0.22, 0.40), (0, math.radians(45), 0), tile="green_gem",
            stretch_faces=("front", "back", "left", "right", "top", "bottom"))

    # Bone Clavicles & Neck
    add_box(bm, uv, (0.0, -0.06, 3.66), (0.38, 0.38, 0.36), tile="bone_band")
    for sx in (-1, 1):
        add_box(bm, uv, (sx * 0.54, -0.24, 3.52), (0.82, 0.22, 0.20),
                (0, math.radians(sx * 14), math.radians(sx * -10)), tile="bone")

    # Broad Angular Iron Pauldrons with Bronze Trim, Neon MAGENTA Runes & Jagged Purple Spikes!
    for sx in (-1, 1):
        # Main sloped upper pauldron shell
        add_box(bm, uv, (sx * 1.18, 0.0, 3.64), (0.98, 1.24, 0.34),
                (0, math.radians(sx * -16), 0), tile="iron",
                face_tiles={"front": "pauldron_rune", "back": "pauldron_rune"}, stretch_faces=("front", "back"))
        # Outer lower tiered pauldron flare
        add_box(bm, uv, (sx * 1.48, 0.0, 3.34), (0.86, 1.12, 0.28),
                (0, math.radians(sx * -32), 0), tile="iron",
                face_tiles={"front": "pauldron_rune", "back": "pauldron_rune"}, stretch_faces=("front", "back"))
        # Bronze edge bars
        add_box(bm, uv, (sx * 1.20, -0.60, 3.68), (0.92, 0.14, 0.20), (0, math.radians(sx * -16), 0), tile="bronze")
        add_box(bm, uv, (sx * 1.20,  0.60, 3.68), (0.92, 0.14, 0.20), (0, math.radians(sx * -16), 0), tile="bronze")

        # Jagged Tapered Neon-Magenta / Dark-Iron Pauldron Spikes (clean pointed spikes, no glowing white cubes!)
        for ox, oy, oz, ang, h, w in [
            (1.06, 0.04, 4.02, -16, 0.54, 0.22),
            (1.38, 0.12, 3.92, -30, 0.66, 0.24),
            (1.66, 0.20, 3.66, -46, 0.52, 0.20),
        ]:
            add_box(bm, uv, (sx * ox, oy, oz), (w, 0.28, h),
                    (0, math.radians(sx * ang), 0), tile="iron")
            add_box(bm, uv, (sx * ox + sx * 0.05, oy, oz + h * 0.34), (w * 0.68, 0.18, h * 0.46),
                    (0, math.radians(sx * ang), 0), tile="mag_gem", stretch_faces=("front", "back", "left", "right"))


def build_head(bm, uv):
    """Unhooded Fierce Skeletal Skull + Dark Iron Crown with Greek Meander Trim, Green Gem & 4 Curved Iron Horns!"""
    # Main Skull Cube
    add_box(bm, uv, (0.0, -0.06, 4.18), (0.88, 0.88, 0.82), tile="bone",
            face_tiles={"front": "skull_front"}, stretch_faces=("front",))
    # 3D Cheekbones & Brow Slant
    for sx in (-1, 1):
        add_box(bm, uv, (sx * 0.24, -0.48, 4.38), (0.34, 0.14, 0.12),
                (0, math.radians(sx * -18), math.radians(sx * 8)), tile="bone")
        add_box(bm, uv, (sx * 0.34, -0.42, 3.94), (0.24, 0.22, 0.22), tile="bone")

    # Dark Iron Crown Ring with Greek Meander Bronze Band!
    add_box(bm, uv, (0.0, -0.04, 4.62), (0.98, 0.98, 0.26), tile="meander",
            stretch_faces=("front", "back", "left", "right"))
    # Upper dark iron crown rim
    add_box(bm, uv, (0.0, -0.04, 4.78), (0.94, 0.94, 0.14), tile="iron")

    # Front Center Bronze Frame + Neon Green Diamond Gem!
    add_box(bm, uv, (0.0, -0.52, 4.72), (0.38, 0.18, 0.40), tile="bronze")
    add_box(bm, uv, (0.0, -0.58, 4.72), (0.24, 0.12, 0.26), (0, math.radians(45), 0), tile="green_gem", stretch_faces=("front",))

    # Crown Iron Spikes & 2 Tall Curved Iron Side Horns (matching Close-up 1 & Front/Back/Top!)
    for sx in (-1, 1):
        # Tall curved side crown horns
        h_pts = [
            (sx * 0.48, -0.04, 4.76),
            (sx * 0.64, -0.04, 5.02),
            (sx * 0.58, -0.04, 5.34),
            (sx * 0.44, -0.04, 5.50),
        ]
        for idx, (a, b) in enumerate(zip(h_pts, h_pts[1:])):
            s = 0.20 - idx * 0.03
            add_segment(bm, uv, a, b, s, s, tile="iron")
        # Front smaller spikes flanking green gem
        add_box(bm, uv, (sx * 0.30, -0.44, 5.00), (0.16, 0.16, 0.34), tile="iron")
        # Back crown spikes
        add_box(bm, uv, (sx * 0.34,  0.42, 4.98), (0.16, 0.16, 0.32), tile="iron")
    add_box(bm, uv, (0.0, 0.44, 5.02), (0.18, 0.16, 0.38), tile="iron")


def build_jaw(bm, uv):
    """Articulated Skeletal Lower Jaw leaving crisp dark mouth opening with Fanged Teeth!"""
    add_box(bm, uv, (0.0, -0.26, 3.62), (0.58, 0.52, 0.16), (math.radians(8), 0, 0), tile="bone")
    add_box(bm, uv, (0.0, -0.22, 3.74), (0.50, 0.40, 0.12), tile="cavity")
    for tx, th in [(-0.20, 0.13), (-0.07, 0.09), (0.07, 0.09), (0.20, 0.13)]:
        add_box(bm, uv, (tx, -0.48, 3.72 + th * 0.35), (0.08, 0.08, th), tile="bone")


def build_arm_r(bm, uv):
    add_segment(bm, uv, (-1.26, 0.0, 3.38), (-1.66, -0.06, 2.58), 0.28, 0.28, tile="bone")
    add_box(bm, uv, (-1.66, -0.06, 2.58), (0.34, 0.34, 0.20), tile="iron")


def build_forearm_r(bm, uv):
    add_segment(bm, uv, (-1.66, -0.06, 2.58), (-1.82, -0.66, 2.18), 0.26, 0.26, tile="bone")
    # Green-rune iron cuff with bronze rims!
    add_box(bm, uv, (-1.74, -0.42, 2.34), (0.38, 0.38, 0.32), (math.radians(55), 0, 0),
            tile="green_rune_plate", stretch_faces=("front", "back", "left", "right"))
    # Skeletal grip hand around staff
    add_box(bm, uv, (-1.82, -0.68, 2.16), (0.34, 0.38, 0.34), tile="bone")


def build_staff(bm, uv):
    """Iconic 4-Pronged Iron Claw Necromancer Staff with Floating Neon Green Polyhedral Orb!"""
    p_bot = Vector((-1.86, -0.68, 0.08))
    p_top = Vector((-1.80, -0.68, 3.88))
    add_segment(bm, uv, p_bot, p_top, 0.18, 0.18, tile="iron")

    # Pommel & bronze grip rings
    add_box(bm, uv, p_bot + Vector((0, 0, 0.08)), (0.28, 0.28, 0.22), tile="bronze")
    for t in (0.14, 0.42, 0.78, 0.96):
        p = p_bot.lerp(p_top, t)
        add_box(bm, uv, p, (0.32, 0.32, 0.20), tile="bronze")
    # Ornate bronze collar crown below staff cage
    add_box(bm, uv, p_top + Vector((0, 0, 0.12)), (0.46, 0.46, 0.24), tile="bronze")

    # Floating Neon Green Polyhedral Soul Orb (centered at Z = 4.38!)
    orb_c = p_top + Vector((0.0, 0.0, 0.52))
    add_box(bm, uv, orb_c, (0.46, 0.46, 0.46), (math.radians(35), math.radians(45), 0), tile="green_gem",
            stretch_faces=("front", "back", "left", "right", "top", "bottom"))
    add_box(bm, uv, orb_c, (0.36, 0.36, 0.56), (0, 0, math.radians(45)), tile="green_gem",
            stretch_faces=("front", "back", "left", "right", "top", "bottom"))

    # 4 Curved Iron Claw Prongs cradling the floating green orb (matching Close-up 3!)
    for ang_deg in (0, 90, 180, 270):
        rad = math.radians(ang_deg + 45)
        dx, dy = math.cos(rad), math.sin(rad)
        c_pts = [
            p_top + Vector((dx * 0.18, dy * 0.18, 0.18)),
            p_top + Vector((dx * 0.48, dy * 0.48, 0.42)),
            p_top + Vector((dx * 0.50, dy * 0.50, 0.78)),
            p_top + Vector((dx * 0.26, dy * 0.26, 0.96)),
        ]
        for idx, (a, b) in enumerate(zip(c_pts, c_pts[1:])):
            s = 0.16 - idx * 0.025
            add_segment(bm, uv, a, b, s, s, tile="iron")


def build_arm_l(bm, uv):
    add_segment(bm, uv, (1.26, 0.0, 3.38), (1.72, 0.0, 2.58), 0.28, 0.28, tile="bone")
    add_box(bm, uv, (1.72, 0.0, 2.58), (0.34, 0.34, 0.20), tile="iron")


def build_forearm_l(bm, uv):
    add_segment(bm, uv, (1.72, 0.0, 2.58), (2.04, -0.62, 2.18), 0.26, 0.26, tile="bone")
    # Green-rune iron cuff!
    add_box(bm, uv, (1.90, -0.34, 2.36), (0.38, 0.38, 0.32), (math.radians(48), math.radians(-22), 0),
            tile="green_rune_plate", stretch_faces=("front", "back", "left", "right"))

    # Menacing 5-Finger Articulated Skeletal Claw Hand (2 phalanges each, matching Close-up 4!)
    palm = Vector((2.08, -0.66, 2.14))
    add_box(bm, uv, palm, (0.34, 0.38, 0.28), (math.radians(24), math.radians(-18), math.radians(-10)), tile="bone")
    fingers = [
        # (start_off, mid_off, tip_off)
        (Vector((-0.10, -0.18, -0.06)), Vector((-0.26, -0.34, -0.14)), Vector((-0.22, -0.44, -0.32))),  # thumb
        (Vector(( 0.02, -0.22, -0.04)), Vector(( 0.04, -0.44, -0.08)), Vector(( 0.00, -0.56, -0.26))),  # index
        (Vector(( 0.12, -0.20, -0.02)), Vector(( 0.20, -0.44, -0.04)), Vector(( 0.16, -0.58, -0.24))),  # middle
        (Vector(( 0.18, -0.14,  0.00)), Vector(( 0.32, -0.34, -0.04)), Vector(( 0.28, -0.46, -0.22))),  # ring
        (Vector(( 0.20, -0.04,  0.02)), Vector(( 0.34, -0.20, -0.04)), Vector(( 0.32, -0.30, -0.20))),  # pinky
    ]
    for s_off, m_off, t_off in fingers:
        p0 = palm + s_off
        p1 = palm + m_off
        p2 = palm + t_off
        add_segment(bm, uv, p0, p1, 0.10, 0.10, tile="bone")
        add_segment(bm, uv, p1, p2, 0.08, 0.08, tile="bone")


BUILDERS = {
    "root":     build_root_legs_and_cape,
    "torso":    build_torso,
    "head":     build_head,
    "jaw":      build_jaw,
    "armR":     build_arm_r,
    "forearmR": build_forearm_r,
    "staff":    build_staff,
    "armL":     build_arm_l,
    "forearmL": build_forearm_l,
}


def assemble_and_export():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    mat = make_material()

    arm_d = bpy.data.armatures.new("UmbraLich_Armature")
    arm = bpy.data.objects.new("UmbraLich_Rig", arm_d)
    sc.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for bname, par, h, t in BONES:
        eb = arm_d.edit_bones.new(bname)
        eb.head = Vector(h)
        eb.tail = Vector(t)
        if par:
            eb.parent = arm_d.edit_bones[par]
    bpy.ops.object.mode_set(mode="OBJECT")

    total_tris = 0
    for bname, _, _, _ in BONES:
        ob = build_part_mesh(f"Lich_{bname}", BUILDERS[bname], mat)
        ob.parent = arm
        vg = ob.vertex_groups.new(name=bname)
        vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
        mod = ob.modifiers.new("Armature", "ARMATURE")
        mod.object = arm
        total_tris += sum(len(p.vertices) - 2 for p in ob.data.polygons)

    print(f"NECRO_LICH_OK pieces={len(BONES)} total_tris={total_tris}")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "UmbraLich_Hytale.blend"))

    for o in sc.objects:
        o.select_set(o == arm or o.parent == arm)
    bpy.context.view_layer.objects.active = arm
    glb_path = os.path.join(OUT_DIR, "UmbraLich_Hytale_rig.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        use_selection=True,
        export_format="GLB",
        export_image_format="AUTO",
        export_yup=True,
        export_skins=True,
    )
    print("GLB_OK ->", glb_path)

    ENG = "BLENDER_EEVEE" if "BLENDER_EEVEE" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE_NEXT"
    sc.render.engine = ENG
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x = sc.render.resolution_y = 900
    sc.world = sc.world or bpy.data.worlds.new("W")
    sc.world.color = (0.10, 0.09, 0.13)

    for nm, e, rot, an in (
        ("Key", 2.8, (50, 0, -25), 22),
        ("Fill", 1.5, (60, 0, 75), 40),
        ("Rim", 2.2, (55, 0, 165), 28),
    ):
        L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, "SUN"))
        sc.collection.objects.link(L)
        L.data.energy = e
        L.data.angle = math.radians(an)
        L.rotation_euler = tuple(math.radians(v) for v in rot)

    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam

    cen = Vector((0.0, 0.15, 2.70))
    views = [
        ("front",   cen, 11.4,   0,  5),
        ("sideL",   cen, 11.4, -90,  5),
        ("back",    cen, 11.4, 180,  5),
        ("sideR",   cen, 11.4,  90,  5),
        ("q_fl",    cen, 11.2, -36, 12),
        ("q_fr",    cen, 11.2,  36, 12),
        ("q_bl",    cen, 11.2, -144, 14),
        ("q_br",    cen, 11.2,  144, 14),
        ("top",     cen, 12.0,   0, 88),
        ("bottom",  cen, 12.0,   0, -88),
        ("c_head",  Vector((0.0, -0.06, 4.42)), 3.2, 0, 4),
        ("c_chest", Vector((0.0, -0.35, 2.94)), 2.8, 0, 4),
        ("c_staff", Vector((-1.80, -0.68, 4.25)), 2.4, -20, 6),
        ("c_hand",  Vector((1.85, -0.35, 2.15)), 2.6, 40, 22),
    ]
    for vname, tgt, dist, az, el in views:
        dv = Vector((
            math.cos(math.radians(el)) * math.sin(math.radians(az)),
            -math.cos(math.radians(el)) * math.cos(math.radians(az)),
            math.sin(math.radians(el)),
        ))
        cam.location = tgt + dv * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 50
        sc.render.filepath = os.path.join(REN_DIR, f"NecroLich_{vname}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    assemble_and_export()
