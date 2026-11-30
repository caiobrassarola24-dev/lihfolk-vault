"""
High-Detail 1:1 Sculpted Necromancer Lich Boss — Minecraft Mod / Hytale (Blockbench) Style
Matching reference turnaround & detail sheet: media_1796075665512_ed389282.jpg

Key 1:1 Sculpted Upgrades (R5):
  - 100% Opaque Solid 3D Geometry (zero 2D alpha-cutout planes — Roblox Studio safe, zero alpha sorting glitches).
  - REAL 3D Stepped Voxel Cape: multi-tier overlapping columns of thick stepped 3D blocks sweeping from
    shoulders (z=3.40) to the ground (z=0.02, y=2.35) and flaring wide to |x|=2.35, with vivid purple->magenta
    stepped tips and a 3D-raised glowing green Necromancer Tree/Trident rune down the central spine.
  - 3D Sculpted Skull & Crown: recessed dark eye sockets + glowing inset green eyes, furrowed 3D brow arches,
    sculpted cheekbones, dark triangular nasal cavity, 5 individual 3D upper & 5 lower teeth, octagonal iron
    crown with Greek meander bronze trim, purple domed inner cap, 3D bronze bezel + faceted 3D emerald
    octahedron, 2 thick curved 4-segment side horns + 7 stepped crown towers.
  - 3D Ribcage & Chest Gem: 3 pairs of 3-segment curved bone ribs over dark iron core + green vertical side vents,
    3D beveled bronze diamond frame with rivets cradling a true 3D faceted emerald octahedron, V-collar with
    meander trim, back iron chain + octagonal bronze brooch & 3D emerald gem.
  - Multi-Tier Framed Pauldrons: A-sloped shields with physical 3D raised bronze borders, neon magenta runes,
    angled iron + magenta ridge spikes, and dark green moss under-collar fringes.
  - 3D Sculpted 4-Pronged Staff & 5-Finger Claw Hand: crenellated bronze staff collar, 4 riveted curved iron
    claws around a 16-facet 3D emerald crystal; wrist cuff with bronze rims + green U-rune, 5 metacarpal bars
    and 5 articulated 3-phalanx fingers.
  - 3D Recessed Double-Frame Boot Soles matching Bottom view.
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
    "bone":          (64, 64),
    "bone_band":     (32, 32),
    "tooth":         (32, 32),
    "iron":          (64, 64),
    "iron_plate":    (64, 64),
    "cavity":        (32, 32),
    "bronze":        (64, 64),
    "meander":       (64, 16),
    "boot_sole":     (32, 32),
    "green_gem":     (32, 32),
    "green_glow":    (32, 32),
    "eye_green":     (16, 16),
    "pauldron_rune": (48, 48),
    "mag_gem":       (32, 32),
    "cuff_rune":     (32, 32),
    "tasset_rune":   (32, 48),
    "front_stole":   (32, 64),
    "cape_dark":     (64, 64),
    "cape_grad":     (64, 96),
    "cape_tip":      (32, 32),
    "crown_dome":    (32, 32),
    "chain":         (32, 32),
    "moss_trim":     (32, 32),
}

PX_PER_UNIT = 28.0


def make_material():
    mat = bpy.data.materials.new(name="Mat_NecroLich_Hytale")
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.62
    bsdf.inputs["Metallic"].default_value = 0.10
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.28

    tex_alb = nodes.new("ShaderNodeTexImage")
    img_alb = bpy.data.images.load(os.path.join(TEX_DIR, "lich_hytale_albedo.png"))
    img_alb.colorspace_settings.name = "sRGB"
    tex_alb.image = img_alb
    tex_alb.interpolation = "Closest"
    tex_alb.extension = "CLIP"
    links.new(tex_alb.outputs["Color"], bsdf.inputs["Base Color"])

    tex_emi = nodes.new("ShaderNodeTexImage")
    img_emi = bpy.data.images.load(os.path.join(TEX_DIR, "lich_hytale_emit.png"))
    img_emi.colorspace_settings.name = "sRGB"
    tex_emi.image = img_emi
    tex_emi.interpolation = "Closest"
    tex_emi.extension = "CLIP"
    if "Emission Color" in bsdf.inputs:
        links.new(tex_emi.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.12

    return mat


def _set_uv_poly(face, uv_layer, tile_name, face_w, face_h, stretch_uv=False, flip_u=False, flip_v=False, v_sub=None):
    u0, v0, u1, v1 = UV_REG[tile_name]
    if v_sub is not None:
        # Sub-band vertically inside tile (0=bottom, 1=top)
        va, vb = v_sub
        dv_tot = v1 - v0
        v0, v1 = v0 + dv_tot * va, v0 + dv_tot * vb
    elif not stretch_uv:
        tw, th = TILE_PX[tile_name]
        fu = min(1.0, max(0.10, (face_w * PX_PER_UNIT) / tw))
        fv = min(1.0, max(0.10, (face_h * PX_PER_UNIT) / th))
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

    n = len(face.loops)
    if n == 4:
        uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    elif n == 3:
        uvs = [(u0, v0), (u1, v0), (0.5 * (u0 + u1), v1)]
    else:
        cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        ru, rv = 0.5 * (u1 - u0), 0.5 * (v1 - v0)
        uvs = [(cu + ru * math.cos(2 * math.pi * i / n), cv + rv * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for loop, uv in zip(face.loops, uvs):
        loop[uv_layer].uv = uv


def add_box(bm, uv_layer, center, size, rot_euler=(0, 0, 0), tile="iron", face_tiles=None, stretch_faces=(), v_sub=None):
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
        _set_uv_poly(f, uv_layer, tname, fw, fh, stretch_uv=(fname in stretch_faces), v_sub=v_sub)


def add_tapered_box(bm, uv_layer, center, bot_size, top_size, height, rot_euler=(0, 0, 0), tile="iron",
                    face_tiles=None, stretch_faces=()):
    bx, by = bot_size[0] * 0.5, bot_size[1] * 0.5
    tx, ty = top_size[0] * 0.5, top_size[1] * 0.5
    hz = height * 0.5
    xf = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    local_v = [
        Vector((-bx, -by, -hz)), Vector(( bx, -by, -hz)), Vector(( bx,  by, -hz)), Vector((-bx,  by, -hz)),
        Vector((-tx, -ty,  hz)), Vector(( tx, -ty,  hz)), Vector(( tx,  ty,  hz)), Vector((-tx,  ty,  hz)),
    ]
    vs = [bm.verts.new(xf @ p) for p in local_v]
    fdefs = [
        ("front",  (0, 1, 5, 4), (bx + tx), height),
        ("back",   (2, 3, 7, 6), (bx + tx), height),
        ("right",  (1, 2, 6, 5), (by + ty), height),
        ("left",   (3, 0, 4, 7), (by + ty), height),
        ("top",    (4, 5, 6, 7), tx * 2, ty * 2),
        ("bottom", (3, 2, 1, 0), bx * 2, by * 2),
    ]
    for fname, idxs, fw, fh in fdefs:
        f = bm.faces.new([vs[i] for i in idxs])
        tname = (face_tiles or {}).get(fname, tile)
        _set_uv_poly(f, uv_layer, tname, fw, fh, stretch_uv=(fname in stretch_faces))


def add_octahedron(bm, uv_layer, center, rx, ry, rz, rot_euler=(0, 0, 0), tile="green_gem"):
    """True 8-face 3D faceted crystal/gem (reads unmistakably as a cut emerald in every angle!)."""
    xf = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    pts = [
        Vector((0, 0,  rz)),  # 0 top
        Vector((0, 0, -rz)),  # 1 bot
        Vector(( rx,  0, 0)), # 2 +X
        Vector(( 0, -ry, 0)), # 3 -Y (front)
        Vector((-rx,  0, 0)), # 4 -X
        Vector(( 0,  ry, 0)), # 5 +Y (back)
    ]
    vs = [bm.verts.new(xf @ p) for p in pts]
    tris = [
        (0, 3, 2), (0, 4, 3), (0, 5, 4), (0, 2, 5),
        (1, 2, 3), (1, 3, 4), (1, 4, 5), (1, 5, 2),
    ]
    u0, v0, u1, v1 = UV_REG[tile]
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    # Assign distinct quadrant UVs so each facet catches the emerald shading contrast!
    quad_uvs = [
        [(cu, v1), (u0, cv), (cu, cv)],
        [(cu, v1), (u1, cv), (cu, cv)],
        [(cu, v1), (u0, v0), (cu, cv)],
        [(cu, v1), (u1, v0), (cu, cv)],
        [(cu, v0), (u0, cv), (cu, cv)],
        [(cu, v0), (u1, cv), (cu, cv)],
        [(cu, v0), (u0, v0), (cu, cv)],
        [(cu, v0), (u1, v0), (cu, cv)],
    ]
    for tri, quv in zip(tris, quad_uvs):
        f = bm.faces.new([vs[i] for i in tri])
        for loop, uv in zip(f.loops, quv):
            loop[uv_layer].uv = uv


def add_faceted_crystal(bm, uv_layer, center, rx, ry, rz, rot_euler=(0, 0, 0), tile="green_gem"):
    """16-facet 3D octagonal bipyramid emerald crystal (for the iconic Necromancer Staff orb!)."""
    xf = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    n = 8
    v_top = bm.verts.new(xf @ Vector((0, 0,  rz)))
    v_bot = bm.verts.new(xf @ Vector((0, 0, -rz)))
    ring_u = []
    ring_l = []
    for i in range(n):
        a = (i / n) * 2.0 * math.pi + math.pi / n
        ring_u.append(bm.verts.new(xf @ Vector((math.cos(a) * rx * 0.92, math.sin(a) * ry * 0.92,  rz * 0.34))))
        ring_l.append(bm.verts.new(xf @ Vector((math.cos(a) * rx * 0.92, math.sin(a) * ry * 0.92, -rz * 0.34))))
    u0, v0, u1, v1 = UV_REG[tile]
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    for i in range(n):
        j = (i + 1) % n
        f_top = bm.faces.new([v_top, ring_u[i], ring_u[j]])
        f_mid = bm.faces.new([ring_u[i], ring_l[i], ring_l[j], ring_u[j]])
        f_bot = bm.faces.new([v_bot, ring_l[j], ring_l[i]])
        # Alternate light/medium/dark quadrants across facets for gem sparkle
        if i % 2 == 0:
            tu, tv = (u0, cu), (cv, v1)
        else:
            tu, tv = (cu, u1), (v0, cv)
        for loop, uv in zip(f_top.loops, [(cu, v1), (tu[0], tv[0]), (tu[1], tv[0])]):
            loop[uv_layer].uv = uv
        for loop, uv in zip(f_mid.loops, [(tu[0], tv[1]), (tu[0], tv[0]), (tu[1], tv[0]), (tu[1], tv[1])]):
            loop[uv_layer].uv = uv
        for loop, uv in zip(f_bot.loops, [(cu, v0), (tu[1], tv[0]), (tu[0], tv[0])]):
            loop[uv_layer].uv = uv


def add_framed_plate(bm, uv_layer, center, size, rot_euler=(0, 0, 0), inner_tile="pauldron_rune",
                     frame_tile="bronze", side_tile="iron", border=0.075, rim_thick=0.045,
                     rune_faces=("front", "top"), rivets=True):
    """Sculpted armor plate with PHYSICAL 3D raised bronze rim rails & corner rivets!"""
    sx, sy, sz = size
    xf = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()

    def local_box(lpos, lsize, tile, f_tiles=None, s_faces=()):
        hx, hy, hz = lsize[0] * 0.5, lsize[1] * 0.5, lsize[2] * 0.5
        lp = Vector(lpos)
        lv = [
            Vector((-hx, -hy, -hz)), Vector(( hx, -hy, -hz)), Vector(( hx,  hy, -hz)), Vector((-hx,  hy, -hz)),
            Vector((-hx, -hy,  hz)), Vector(( hx, -hy,  hz)), Vector(( hx,  hy,  hz)), Vector((-hx,  hy,  hz)),
        ]
        vs = [bm.verts.new(xf @ (lp + p)) for p in lv]
        fdefs = [
            ("front",  (0, 1, 5, 4), lsize[0], lsize[2]),
            ("back",   (2, 3, 7, 6), lsize[0], lsize[2]),
            ("right",  (1, 2, 6, 5), lsize[1], lsize[2]),
            ("left",   (3, 0, 4, 7), lsize[1], lsize[2]),
            ("top",    (4, 5, 6, 7), lsize[0], lsize[1]),
            ("bottom", (3, 2, 1, 0), lsize[0], lsize[1]),
        ]
        for fname, idxs, fw, fh in fdefs:
            f = bm.faces.new([vs[i] for i in idxs])
            tname = (f_tiles or {}).get(fname, tile)
            _set_uv_poly(f, uv_layer, tname, fw, fh, stretch_uv=(fname in s_faces))

    ft = {f: inner_tile for f in rune_faces}
    local_box((0, 0, 0), (sx, sy, sz), side_tile, f_tiles=ft, s_faces=rune_faces)

    # Raised bronze perimeter rails around the dominant face (top if flat-horizontal, else front)
    if "top" in rune_faces and sz <= min(sx, sy):
        oz = sz * 0.5 + rim_thick * 0.35
        local_box((0, -sy * 0.5 + border * 0.5, oz), (sx + 0.02, border, rim_thick), frame_tile)
        local_box((0,  sy * 0.5 - border * 0.5, oz), (sx + 0.02, border, rim_thick), frame_tile)
        local_box((-sx * 0.5 + border * 0.5, 0, oz), (border, sy - border * 1.4, rim_thick), frame_tile)
        local_box(( sx * 0.5 - border * 0.5, 0, oz), (border, sy - border * 1.4, rim_thick), frame_tile)
        if rivets:
            for rx in (-sx * 0.5 + border * 0.5, sx * 0.5 - border * 0.5):
                for ry in (-sy * 0.5 + border * 0.5, sy * 0.5 - border * 0.5):
                    local_box((rx, ry, oz + rim_thick * 0.35), (border * 0.85, border * 0.85, rim_thick * 0.7), frame_tile)
    else:
        oy = -sy * 0.5 - rim_thick * 0.35
        local_box((0, oy,  sz * 0.5 - border * 0.5), (sx + 0.02, rim_thick, border), frame_tile)
        local_box((0, oy, -sz * 0.5 + border * 0.5), (sx + 0.02, rim_thick, border), frame_tile)
        local_box((-sx * 0.5 + border * 0.5, oy, 0), (border, rim_thick, sz - border * 1.4), frame_tile)
        local_box(( sx * 0.5 - border * 0.5, oy, 0), (border, rim_thick, sz - border * 1.4), frame_tile)
        if rivets:
            for rx in (-sx * 0.5 + border * 0.5, sx * 0.5 - border * 0.5):
                for rz in (-sz * 0.5 + border * 0.5, sz * 0.5 - border * 0.5):
                    local_box((rx, oy - rim_thick * 0.35, rz), (border * 0.85, rim_thick * 0.7, border * 0.85), frame_tile)


def add_segment(bm, uv_layer, p0, p1, w, d, tile="bone", stretch=False, face_tiles=None, v_sub=None):
    v0, v1 = Vector(p0), Vector(p1)
    diff = v1 - v0
    length = diff.length
    if length < 1e-4:
        return
    center = (v0 + v1) * 0.5
    rot = diff.normalized().to_track_quat('Z', 'Y').to_euler('XYZ')
    add_box(bm, uv_layer, center, (w, d, length), rot, tile=tile, face_tiles=face_tiles,
            stretch_faces=("front", "back", "left", "right") if stretch else (), v_sub=v_sub)


def add_chain(bm, uv_layer, p0, p1, sag=0.18, steps=8, thickness=0.12):
    """3D interlocking oval-block iron chain links."""
    a, b = Vector(p0), Vector(p1)
    pts = []
    for i in range(steps + 1):
        t = i / steps
        p = a.lerp(b, t)
        p.z -= sag * 4.0 * t * (1.0 - t)
        pts.append(p)
    for i, (q0, q1) in enumerate(zip(pts, pts[1:])):
        w = thickness * 1.15 if (i % 2 == 0) else thickness * 0.65
        d = thickness * 0.65 if (i % 2 == 0) else thickness * 1.15
        add_segment(bm, uv_layer, q0, q1, w, d, tile="iron_plate")
        # Bronze tiny link pin
        mid = q0.lerp(q1, 0.5)
        add_box(bm, uv_layer, mid, (thickness * 0.45, thickness * 0.45, thickness * 0.45), tile="bronze")


def add_stepped_cape_strip(bm, uv_layer, p_top, p_bot, w_top, w_bot, thick=0.11, steps=10,
                           tip_ratio=0.30, arch_y=0.0, taper_start=0.58):
    """
    REAL 3D Stepped Ragged Voxel Cape Tail!
    Upper portion flows as dark obsidian-violet folds; lower 42% stair-steps sharply into a pointed
    ragged voxel tail with vivid purple->magenta glowing stepped teeth and real air gaps between strips!
    """
    a, b = Vector(p_top), Vector(p_bot)
    for i in range(steps):
        t0 = i / steps
        t1 = (i + 1) / steps
        tm = 0.5 * (t0 + t1)
        q0 = a.lerp(b, t0)
        q1 = a.lerp(b, t1)
        q0.y += math.sin(t0 * math.pi) * arch_y
        q1.y += math.sin(t1 * math.pi) * arch_y

        # Dramatic voxel-stepped taper along the lower ragged tail!
        if tm < taper_start:
            seg_w = w_top * (1.0 - tm / taper_start) + w_bot * (tm / taper_start)
            seg_th = thick
        else:
            u = (tm - taper_start) / max(1e-4, 1.0 - taper_start)
            # Crisp discrete voxel steps down to a sharp tip (1.0 -> 0.72 -> 0.48 -> 0.28)
            seg_w = w_bot * max(0.26, 1.0 - u * 0.76)
            seg_th = thick * max(0.68, 1.0 - u * 0.30)

        q0_ov = q0.lerp(q1, -0.05) if i > 0 else q0
        q1_ov = q0.lerp(q1, 1.05) if i < steps - 1 else q1

        if tm >= 1.0 - tip_ratio:
            tile = "cape_tip"
            v_sub = None
        elif tm < 0.45:
            tile = "cape_dark"
            v_sub = None
        else:
            tile = "cape_grad"
            v_hi = max(0.05, 1.0 - (t0 - 0.35) * 1.45)
            v_lo = max(0.0, 1.0 - (t1 - 0.35) * 1.45)
            v_sub = (min(0.95, v_lo), min(1.0, v_hi))

        add_segment(bm, uv_layer, q0_ov, q1_ov, seg_w, seg_th, tile=tile, v_sub=v_sub)


def add_cape_back_trident_rune(bm, uv_layer):
    """
    Crisp, bold glowing Emerald Necromancer Tree/Trident Rune cleanly embedded on central back cape!
    """
    p_top = Vector((0.0, 0.64, 3.30))
    p_bot = Vector((0.0, 2.52, 0.04))
    cape_dir = (p_bot - p_top).normalized()
    cape_norm = Vector((0.0, -cape_dir.z, cape_dir.y)).normalized()
    rot_x = math.atan2(p_bot.y - p_top.y, p_top.z - p_bot.z)

    def rune_vox(rx, t_along, sx=0.095, sz=0.105, proud=0.052):
        p = p_top.lerp(p_bot, t_along)
        p.y += math.sin(t_along * math.pi) * 0.14
        p.x = rx
        p += cape_norm * proud
        add_box(bm, uv_layer, p, (sx, 0.048, sz), (rot_x, 0, 0), tile="green_glow",
                stretch_faces=("front", "back", "top", "bottom"))

    # 1. Bold Top Diamond Eye (t = 0.24..0.32)
    rune_vox(0.0, 0.24, 0.11, 0.11)
    rune_vox(-0.10, 0.28, 0.10, 0.11)
    rune_vox( 0.10, 0.28, 0.10, 0.11)
    rune_vox(0.0, 0.32, 0.11, 0.11)

    # 2. Central Vertical Glowing Spine (t = 0.37..0.73)
    for k in range(11):
        t = 0.37 + k * 0.036
        rune_vox(0.0, t, 0.095, 0.13)

    # 3. Bold Wide Sweeping Trident Branches (matching Back view!)
    for sx in (-1, 1):
        for ox, dt in [
            (0.12, 0.50), (0.23, 0.46), (0.34, 0.41), (0.45, 0.35), (0.53, 0.30),
        ]:
            rune_vox(sx * ox, dt, 0.10, 0.11)
        # Inner short upward prongs
        rune_vox(sx * 0.18, 0.39, 0.085, 0.10)
        # Lower chevron branches
        rune_vox(sx * 0.13, 0.60, 0.095, 0.10)
        rune_vox(sx * 0.25, 0.55, 0.095, 0.10)
        rune_vox(sx * 0.18, 0.68, 0.08, 0.085)


# ==============================================================================
# BONE HIERARCHY (9 bones — clean rigid weights for Roblox Animation)
# ==============================================================================
BONES = [
    ("root",     None,       (0.0,   0.0, 0.0),  (0.0,  0.0, 1.85)),
    ("torso",    "root",     (0.0,   0.0, 1.95), (0.0,  0.0, 3.65)),
    ("head",     "torso",    (0.0,   0.0, 3.68), (0.0,  0.0, 5.05)),
    ("jaw",      "head",     (0.0,  -0.06, 3.74), (0.0, -0.52, 3.66)),
    ("armR",     "torso",    (-1.32, 0.0, 3.45), (-1.88, -0.06, 2.55)),
    ("forearmR", "armR",     (-1.88, -0.06, 2.55), (-2.04, -0.64, 2.22)),
    ("staff",    "forearmR", (-2.04, -0.64, 2.22), (-2.04, -0.64, 5.10)),
    ("armL",     "torso",    (1.32,  0.0, 3.45), (1.92,  0.0, 2.55)),
    ("forearmL", "armL",     (1.92,  0.0, 2.55), (2.28, -0.64, 2.20)),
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
    """Heavy boots with 3D recessed soles + framed tassets + 100% 3D stepped multi-layer cape!"""
    # 1. WIDE-STANCED LEGS & HEAVY ARMORED BOOTS (matching Front, Side & Bottom views!)
    for sx in (-1, 1):
        px = sx * 0.66
        ang_z = math.radians(sx * -9)
        xf_leg = Matrix.Translation(Vector((px, -0.06, 0.0))) @ Euler((0, 0, ang_z), "XYZ").to_matrix().to_4x4()

        def leg_box(lpos, lsize, lrot=(0, 0, 0), tile="iron", face_tiles=None, stretch_faces=()):
            p_w = xf_leg @ Vector(lpos)
            r_w = (lrot[0], lrot[1], lrot[2] + ang_z)
            add_box(bm, uv, p_w, lsize, r_w, tile=tile, face_tiles=face_tiles, stretch_faces=stretch_faces)

        # REAL 3D RECESSED DOUBLE-FRAME BOOT SOLE (Bottom view 1:1!)
        # Outer raised iron tread perimeter (z=0.00..0.06)
        leg_box((0.0, -0.49, 0.03), (0.68, 0.12, 0.06), tile="iron_plate")
        leg_box((0.0,  0.47, 0.03), (0.68, 0.12, 0.06), tile="iron_plate")
        leg_box((-0.28, -0.01, 0.03), (0.12, 0.86, 0.06), tile="iron_plate")
        leg_box(( 0.28, -0.01, 0.03), (0.12, 0.86, 0.06), tile="iron_plate")
        # Inner recessed channel + center raised sole pad
        leg_box((0.0, -0.01, 0.07), (0.52, 0.88, 0.06), tile="cavity")
        leg_box((0.0, -0.01, 0.035), (0.34, 0.64, 0.05), tile="boot_sole", stretch_faces=("bottom",))

        # Main heavy iron boot body
        leg_box((0.0, -0.01, 0.27), (0.68, 1.04, 0.42), tile="iron_plate")
        # Armored toe cap with bronze front lip & side rivets
        leg_box((0.0, -0.51, 0.16), (0.60, 0.16, 0.22), tile="bronze")
        leg_box((0.0, -0.46, 0.34), (0.56, 0.22, 0.14), (math.radians(16), 0, 0), tile="iron_plate")
        # Bronze ankle collar band (chunky 3D stepped cuff)
        leg_box((0.0, 0.02, 0.54), (0.66, 0.78, 0.16), tile="bronze")
        leg_box((0.0, 0.02, 0.62), (0.60, 0.72, 0.08), tile="iron")

        # Shin Greave with Glowing Green Rune + 3D Bronze Side Rails
        leg_box((0.0, 0.02, 0.90), (0.54, 0.62, 0.56), tile="iron_plate",
                face_tiles={"front": "tasset_rune"}, stretch_faces=("front",))
        for rx in (-0.25, 0.25):
            leg_box((rx, -0.29, 0.90), (0.08, 0.08, 0.54), tile="bronze")

        # Pointed V-Shaped 3D Knee-Guard sitting cleanly BELOW tassets (zero clipping!)
        leg_box((0.0, -0.34, 1.24), (0.48, 0.20, 0.36), (math.radians(-8), 0, 0), tile="iron_plate",
                face_tiles={"front": "tasset_rune"}, stretch_faces=("front",))
        leg_box((0.0, -0.38, 1.42), (0.30, 0.14, 0.12), (math.radians(-8), 0, 0), tile="bronze")
        leg_box((0.0, -0.38, 1.06), (0.34, 0.14, 0.09), (math.radians(-8), 0, 0), tile="bronze")
        add_octahedron(bm, uv, xf_leg @ Vector((0.0, -0.45, 1.25)), 0.085, 0.065, 0.10, (0, 0, ang_z), tile="green_gem")

        # Upper Thigh Armor
        leg_box((0.0, 0.04, 1.62), (0.52, 0.58, 0.56), tile="iron")

    # 2. PELVIS BELT + 3D BRONZE DIAMOND BUCKLE & EMERALD OCTAHEDRON
    add_box(bm, uv, (0.0, 0.02, 1.98), (1.56, 0.96, 0.34), tile="iron",
            face_tiles={"front": "meander", "back": "meander", "left": "meander", "right": "meander"},
            stretch_faces=("front", "back", "left", "right"))
    # Upper & lower 3D bronze belt rims
    add_box(bm, uv, (0.0, 0.02, 2.15), (1.60, 1.00, 0.07), tile="bronze")
    add_box(bm, uv, (0.0, 0.02, 1.81), (1.60, 1.00, 0.07), tile="bronze")
    # Center Diamond Buckle
    add_box(bm, uv, (0.0, -0.49, 1.98), (0.44, 0.16, 0.44), (0, math.radians(45), 0), tile="bronze")
    add_box(bm, uv, (0.0, -0.53, 1.98), (0.30, 0.12, 0.30), (0, math.radians(45), 0), tile="cavity")
    add_octahedron(bm, uv, (0.0, -0.57, 1.98), 0.16, 0.11, 0.18, tile="green_gem")

    # 3. POINTED FRONT TABARD / STOLE WITH 3D BRONZE RAILS + TRIDENT RUNE
    add_framed_plate(bm, uv, (0.0, -0.53, 1.24), (0.48, 0.14, 1.12), (math.radians(8), 0, 0),
                     inner_tile="front_stole", frame_tile="bronze", border=0.065, rim_thick=0.045,
                     rune_faces=("front",), rivets=True)
    # Pointed Diamond Tip at bottom of front stole
    add_box(bm, uv, (0.0, -0.60, 0.62), (0.30, 0.14, 0.30), (math.radians(8), math.radians(45), 0), tile="bronze")
    add_box(bm, uv, (0.0, -0.62, 0.62), (0.18, 0.14, 0.18), (math.radians(8), math.radians(45), 0), tile="iron_plate")

    # 4. FLANKING ANGLED SHIELD TASSETS WITH 3D BRONZE FRAMES & GREEN RUNES (clean clearance over knees!)
    for sx in (-1, 1):
        add_framed_plate(bm, uv, (sx * 0.72, -0.48, 1.50), (0.54, 0.14, 0.78),
                         (math.radians(16), math.radians(sx * -18), math.radians(sx * 16)),
                         inner_tile="tasset_rune", frame_tile="bronze", border=0.06, rim_thick=0.04,
                         rune_faces=("front",), rivets=True)
        add_framed_plate(bm, uv, (sx * 1.00, 0.04, 1.48), (0.16, 0.72, 0.84),
                         (math.radians(2), math.radians(sx * -24), 0),
                         inner_tile="tasset_rune", frame_tile="bronze", border=0.06, rim_thick=0.04,
                         rune_faces=("left" if sx == -1 else "right",), rivets=False)

    # 5. 100% REAL 3D STEPPED RAGGED VOXEL CAPE (DRAMATIC JAGGED TAILS & WIDE WING FLARE!)
    add_box(bm, uv, (0.0, 0.54, 3.24), (1.56, 0.26, 0.42), (math.radians(-24), 0, 0), tile="cape_dark")

    # LAYER A: FULL-LENGTH GROUND-SWEEPING RAGGED VOXEL TAILS (real stepped V-notches & air gaps!)
    add_stepped_cape_strip(bm, uv, (0.0, 0.64, 3.30), (0.0, 2.52, 0.04), 0.38, 0.46, thick=0.12, steps=12, tip_ratio=0.28, arch_y=0.14, taper_start=0.58)

    lower_half_strips = [
        # (x_top, y_top, z_top,  x_bot, y_bot, z_bot,  w_t,  w_b,  steps, tip_r, arch, taper)
        (0.28, 0.63, 3.30,  0.42, 2.38, 0.44,  0.30, 0.36,   9, 0.30, 0.14, 0.52),  # deep jagged V-notch!
        (0.50, 0.61, 3.28,  0.78, 2.42, 0.04,  0.30, 0.38,  12, 0.30, 0.13, 0.55),  # long ground tail
        (0.70, 0.56, 3.26,  1.16, 2.18, 0.52,  0.26, 0.32,   8, 0.34, 0.12, 0.48),  # deep ragged air notch!
        (0.88, 0.50, 3.24,  1.52, 2.06, 0.05,  0.28, 0.36,  12, 0.32, 0.12, 0.54),  # sweeping outer ground point
        (1.06, 0.44, 3.20,  1.88, 1.72, 0.48,  0.25, 0.30,   8, 0.36, 0.10, 0.46),  # wide ragged notch
        (1.22, 0.36, 3.14,  2.26, 1.38, 0.08,  0.26, 0.32,  11, 0.35, 0.09, 0.52),  # dramatic wide cape wing!
        (1.36, 0.26, 3.06,  2.66, 0.88, 0.26,  0.24, 0.28,   9, 0.38, 0.08, 0.46),  # outermost ragged spiked wing!
    ]
    for sx in (-1, 1):
        for xt, yt, zt, xb, yb, zb, wt, wb, st, tr, ay, tp in lower_half_strips:
            add_stepped_cape_strip(
                bm, uv,
                (sx * xt, yt, zt), (sx * xb, yb, zb),
                wt, wb, thick=0.11, steps=st, tip_ratio=tr, arch_y=ay, taper_start=tp
            )

    # LAYER B: OVERLAPPING UPPER TATTED MANTLE (gives dramatic stepped side-profile & Close-up 4 layers!)
    upper_half_strips = [
        (0.58, 0.68, 3.34,  0.96, 1.88, 1.34,  0.28, 0.32,  7, 0.36, 0.10, 0.45),
        (0.86, 0.60, 3.30,  1.42, 1.66, 1.04,  0.28, 0.32,  7, 0.36, 0.09, 0.45),
        (1.12, 0.48, 3.24,  1.88, 1.32, 1.38,  0.25, 0.28,  6, 0.38, 0.08, 0.42),
        (1.32, 0.36, 3.14,  2.30, 0.90, 1.24,  0.22, 0.26,  6, 0.40, 0.07, 0.40),
    ]
    for sx in (-1, 1):
        for xt, yt, zt, xb, yb, zb, wt, wb, st, tr, ay, tp in upper_half_strips:
            add_stepped_cape_strip(
                bm, uv,
                (sx * xt, yt, zt), (sx * xb, yb, zb),
                wt, wb, thick=0.10, steps=st, tip_ratio=tr, arch_y=ay, taper_start=tp
            )

    # 3D Raised Glowing Green Necromancer Tree/Trident Rune down the central back cape!
    add_cape_back_trident_rune(bm, uv)


def build_torso(bm, uv):
    """Sculpted Ribcage, 3D Bronze Diamond & Emerald Gem, V-Collar, Tapered Dragon-Wing Pauldrons & Back Chain!"""
    # 1. Dark Forged Iron Inner Chest/Back Core + Subtle Recessed Green Side Vents (Close-up 2!)
    add_box(bm, uv, (0.0, 0.14, 2.82), (1.38, 0.70, 1.48), tile="iron_plate")
    for sx in (-1, 1):
        # Subtle recessed vertical glowing emerald slits deep behind the ribs
        add_box(bm, uv, (sx * 0.62, -0.14, 2.86), (0.08, 0.10, 0.84), (0, math.radians(sx * -8), 0), tile="green_glow")
        add_box(bm, uv, (sx * 0.66, -0.10, 2.86), (0.14, 0.16, 0.98), (0, math.radians(sx * -8), 0), tile="cavity")

    # 2. V-Shaped Armored Collar with Bronze Greek Meander Trim (Close-up 2!)
    add_box(bm, uv, (0.0, 0.04, 3.58), (1.46, 0.88, 0.24), tile="meander",
            stretch_faces=("front", "back", "left", "right"))
    for sx in (-1, 1):
        add_box(bm, uv, (sx * 0.56, -0.26, 3.48), (0.86, 0.22, 0.24),
                (math.radians(8), math.radians(sx * 24), math.radians(sx * -14)), tile="iron_plate")
        add_box(bm, uv, (sx * 0.56, -0.36, 3.52), (0.86, 0.08, 0.14),
                (math.radians(8), math.radians(sx * 24), math.radians(sx * -14)), tile="meander",
                stretch_faces=("front", "top"))

    # 3. UPPER BACK BROOCH CLASP + 3D EMERALD GEM + INTERLOCKING IRON CHAIN (proudly OUTSIDE cape yoke!)
    add_box(bm, uv, (0.0, 0.82, 3.38), (0.48, 0.20, 0.48), (0, math.radians(45), 0), tile="bronze")
    add_box(bm, uv, (0.0, 0.88, 3.38), (0.32, 0.14, 0.32), (0, math.radians(45), 0), tile="cavity")
    add_octahedron(bm, uv, (0.0, 0.93, 3.38), 0.17, 0.12, 0.19, tile="green_gem")
    for sx in (-1, 1):
        add_chain(bm, uv, (sx * 1.24, 0.64, 3.60), (sx * 0.22, 0.88, 3.42), sag=0.14, steps=7, thickness=0.12)

    # 4. 3D ARTICULATED SPINE + 3 PAIRS OF 3-SEGMENT CURVED BONE RIBS (Close-up 2!)
    for zv in (2.26, 2.54, 2.82, 3.10, 3.38):
        add_box(bm, uv, (0.0, -0.08, zv), (0.36, 0.44, 0.20), tile="bone_band")

    rib_specs = [
        (3.26, 0.84, 0.19),
        (2.86, 0.90, 0.20),
        (2.46, 0.78, 0.18),
    ]
    for zr, rw, rh in rib_specs:
        for sx in (-1, 1):
            p_back = Vector((sx * (rw * 0.86),  0.04, zr + 0.04))
            p_side = Vector((sx * (rw * 0.92), -0.30, zr))
            p_mid  = Vector((sx * (rw * 0.58), -0.46, zr - 0.05))
            p_in   = Vector((sx * 0.22,        -0.44, zr - 0.02))
            add_segment(bm, uv, p_back, p_side, rh, rh * 1.05, tile="bone")
            add_segment(bm, uv, p_side, p_mid,  rh * 1.05, rh * 0.95, tile="bone")
            add_segment(bm, uv, p_mid,  p_in,   rh * 0.95, rh * 0.90, tile="bone")

    # 5. ICONIC CHEST 3D BEVELED BRONZE DIAMOND FRAME + TRUE 3D FACETED EMERALD OCTAHEDRON
    c_chest = Vector((0.0, -0.46, 2.94))
    add_box(bm, uv, c_chest, (0.66, 0.22, 0.66), (0, math.radians(45), 0), tile="bronze")
    add_box(bm, uv, c_chest + Vector((0, -0.06, 0)), (0.54, 0.16, 0.54), (0, math.radians(45), 0), tile="cavity")
    for dx, dz in [(0, 0.44), (0, -0.44), (-0.44, 0), (0.44, 0)]:
        add_box(bm, uv, c_chest + Vector((dx, -0.08, dz)), (0.11, 0.11, 0.11), (0, math.radians(45), 0), tile="bronze")
    add_octahedron(bm, uv, c_chest + Vector((0, -0.10, 0)), 0.30, 0.20, 0.34, tile="green_gem")

    # Neck Bone Column
    add_box(bm, uv, (0.0, -0.06, 3.68), (0.38, 0.38, 0.36), tile="bone_band")

    # 6. TAPERED TRAPEZOIDAL POINTED GOTHIC DRAGON-WING PAULDRONS (Front, Top, Side, Back & Close-up 1/2!)
    for sx in (-1, 1):
        # Inner main shoulder plate (broad near neck, tapered trapezoid outward in Top view!)
        add_framed_plate(
            bm, uv, (sx * 1.18, 0.0, 3.68), (0.88, 1.24, 0.28),
            (math.radians(8), math.radians(sx * -22), 0),
            inner_tile="pauldron_rune", frame_tile="bronze", side_tile="iron_plate",
            border=0.10, rim_thick=0.055, rune_faces=("top", "front", "back"), rivets=True
        )
        # Mid tapered shield tier (narrower in Y -> creates sharp V-taper silhouette in Top view!)
        add_framed_plate(
            bm, uv, (sx * 1.66, 0.02, 3.44), (0.66, 0.90, 0.24),
            (math.radians(6), math.radians(sx * -34), math.radians(sx * -6)),
            inner_tile="pauldron_rune", frame_tile="bronze", side_tile="iron_plate",
            border=0.085, rim_thick=0.05, rune_faces=("top", "front", "back"), rivets=True
        )
        # Outer sharp pointed wing tip cap (tapers to angular point at |x|=2.08!)
        add_tapered_box(
            bm, uv, (sx * 2.02, 0.04, 3.16), (0.50, 0.56), (0.18, 0.24), 0.34,
            (math.radians(6), math.radians(sx * -128), 0), tile="iron_plate"
        )
        add_box(bm, uv, (sx * 1.94, -0.22, 3.24), (0.40, 0.08, 0.12),
                (math.radians(6), math.radians(sx * -42), math.radians(sx * -22)), tile="bronze")
        add_box(bm, uv, (sx * 1.94,  0.26, 3.24), (0.40, 0.08, 0.12),
                (math.radians(6), math.radians(sx * -42), math.radians(sx *  22)), tile="bronze")

        # Curved Stepped Gothic Dragon-Ridge Spikes sweeping upward-outward along upper ridge!
        spike_defs = [
            (0.96,  0.00, 3.96, -12,   -8,  0.54, 0.22),
            (1.30,  0.06, 3.88, -26,  -12,  0.68, 0.24),
            (1.66,  0.10, 3.68, -42,  -14,  0.60, 0.20),
            (1.94,  0.14, 3.44, -58,  -14,  0.46, 0.16),
        ]
        for ox, oy, oz, ay, ax, sh, sw in spike_defs:
            rot_s = (math.radians(ax), math.radians(sx * ay), 0)
            add_box(bm, uv, (sx * ox, oy, oz - sh * 0.28), (sw * 1.12, sw * 1.12, 0.09), rot_s, tile="bronze")
            add_tapered_box(bm, uv, (sx * ox, oy, oz), (sw, sw * 1.05), (sw * 0.32, sw * 0.38), sh, rot_s, tile="iron")
            add_tapered_box(bm, uv, (sx * (ox + 0.03), oy - 0.03, oz + 0.05),
                            (sw * 0.52, sw * 0.58), (sw * 0.20, sw * 0.22), sh * 0.62, rot_s,
                            tile="mag_gem", stretch_faces=("front", "back", "left", "right"))

        # Subtle Dark Shadowed Moss Under-Collar Fringes tucked under Pauldrons (Close-up 2 & Side!)
        for fy, fz, fl in [(-0.36, 3.16, 0.36), (-0.10, 3.10, 0.42), (0.16, 3.12, 0.38), (0.40, 3.18, 0.32)]:
            add_box(bm, uv, (sx * 0.98, fy, fz), (0.12, 0.16, fl),
                    (math.radians(fy * 14), math.radians(sx * -16), 0), tile="moss_trim")


def build_head(bm, uv):
    """3D Sculpted Fierce Skeletal Skull (real recessed eye sockets, brows, nose, teeth!) + Octagonal Iron Crown!"""
    # 1. SKULL CRANIUM CORE
    add_box(bm, uv, (0.0, 0.02, 4.26), (0.86, 0.76, 0.78), tile="bone")
    add_box(bm, uv, (0.0, -0.02, 4.30), (0.92, 0.58, 0.64), tile="bone")
    # Dark interior backing behind eye sockets & triangular nasal cavity
    add_box(bm, uv, (0.0, -0.34, 4.18), (0.76, 0.16, 0.54), tile="cavity")

    # 2. 3D SCULPTED FACIAL ANATOMY (Close-up 1 — 1:1!)
    add_box(bm, uv, (0.0, -0.44, 4.54), (0.86, 0.16, 0.20), tile="bone")
    for sx in (-1, 1):
        # Fierce furrowed angled brow arches
        add_box(bm, uv, (sx * 0.24, -0.50, 4.42), (0.36, 0.16, 0.12),
                (0, math.radians(sx * -18), math.radians(sx * 6)), tile="bone")
        add_box(bm, uv, (sx * 0.40, -0.44, 4.22), (0.14, 0.18, 0.34), tile="bone")
        add_box(bm, uv, (sx * 0.33, -0.46, 4.04), (0.28, 0.20, 0.15),
                (0, math.radians(sx * 12), math.radians(sx * -10)), tile="bone")
        # Glowing recessed 3D emerald eyes
        add_box(bm, uv, (sx * 0.22, -0.39, 4.26), (0.18, 0.08, 0.13), tile="eye_green",
                stretch_faces=("front",))

    # Nasal bridge + distinct dark triangular nasal cavity
    add_box(bm, uv, (0.0, -0.48, 4.32), (0.11, 0.14, 0.20), tile="bone")
    for sx in (-1, 1):
        add_box(bm, uv, (sx * 0.13, -0.46, 4.10), (0.09, 0.12, 0.16),
                (0, math.radians(sx * 20), 0), tile="bone")

    # Upper Maxilla + 5 Individual 3D Ivory Upper Teeth (leaving dark snarling gap above jaw!)
    add_box(bm, uv, (0.0, -0.46, 3.96), (0.60, 0.16, 0.11), tile="bone")
    for tx, th in [(-0.22, 0.12), (-0.11, 0.095), (0.0, 0.105), (0.11, 0.095), (0.22, 0.12)]:
        add_box(bm, uv, (tx, -0.49, 3.90 - th * 0.42), (0.07, 0.085, th), tile="tooth")

    # 3. 3D OCTAGONAL IRON CROWN — ZERO GEM CLIPPING + WIDE CURVED SIDE HORNS!
    add_box(bm, uv, (0.0, -0.02, 4.70), (1.04, 1.04, 0.26), tile="meander",
            stretch_faces=("front", "back", "left", "right"))
    add_box(bm, uv, (0.0, -0.02, 4.70), (1.00, 1.00, 0.24), (0, 0, math.radians(45)), tile="meander",
            stretch_faces=("front", "back", "left", "right"))
    add_box(bm, uv, (0.0, -0.02, 4.56), (1.08, 1.08, 0.07), tile="bronze")
    add_box(bm, uv, (0.0, -0.02, 4.84), (1.06, 1.06, 0.08), tile="bronze")
    add_box(bm, uv, (0.0, -0.02, 4.90), (0.92, 0.92, 0.10), tile="iron_plate")
    add_box(bm, uv, (0.0, -0.02, 4.96), (0.74, 0.74, 0.14), tile="crown_dome", stretch_faces=("top",))
    add_box(bm, uv, (0.0, -0.02, 5.04), (0.50, 0.50, 0.10), tile="crown_dome", stretch_faces=("top",))

    # Front Centerpiece: Cleanly Forward Bronze Bezel + Unobstructed 3D Emerald Octahedron!
    add_box(bm, uv, (0.0, -0.58, 4.78), (0.44, 0.16, 0.44), tile="bronze")
    add_box(bm, uv, (0.0, -0.63, 4.78), (0.30, 0.12, 0.30), tile="cavity")
    add_octahedron(bm, uv, (0.0, -0.68, 4.78), 0.17, 0.12, 0.20, tile="green_gem")
    # Tall Center Crown Spire behind gem
    add_tapered_box(bm, uv, (0.0, -0.46, 5.16), (0.24, 0.18), (0.10, 0.10), 0.44, tile="iron_plate")
    add_box(bm, uv, (0.0, -0.52, 5.10), (0.08, 0.08, 0.28), tile="bronze")

    # 2 WIDE THICK CURVED IRON SIDE HORNS + 6 STEPPED CROWN TOWERS (Close-up 1 & Top 1:1!)
    for sx in (-1, 1):
        add_box(bm, uv, (sx * 0.56, -0.06, 4.82), (0.24, 0.28, 0.22), tile="bronze")
        h_pts = [
            (sx * 0.56, -0.06, 4.82),
            (sx * 0.88, -0.06, 4.94),
            (sx * 0.96, -0.06, 5.28),
            (sx * 0.90, -0.06, 5.56),
            (sx * 0.78, -0.06, 5.66),
        ]
        for idx, (a, b) in enumerate(zip(h_pts, h_pts[1:])):
            s = 0.22 - idx * 0.03
            add_segment(bm, uv, a, b, s, s, tile="iron_plate")

        # Flanking front & rear crown spires with bronze vertical inlays
        add_tapered_box(bm, uv, (sx * 0.36, -0.44, 5.10), (0.18, 0.18), (0.10, 0.10), 0.40, tile="iron_plate")
        add_box(bm, uv, (sx * 0.36, -0.50, 5.08), (0.06, 0.06, 0.26), tile="bronze")
        add_tapered_box(bm, uv, (sx * 0.38,  0.42, 5.08), (0.18, 0.18), (0.10, 0.10), 0.36, tile="iron_plate")
        add_box(bm, uv, (sx * 0.38,  0.48, 5.06), (0.06, 0.06, 0.24), tile="bronze")

    add_tapered_box(bm, uv, (0.0, 0.48, 5.12), (0.22, 0.18), (0.12, 0.10), 0.42, tile="iron_plate")
    add_box(bm, uv, (0.0, 0.54, 5.10), (0.08, 0.06, 0.26), tile="bronze")


def build_jaw(bm, uv):
    """3D Sculpted U-Shaped Skeletal Lower Jaw with Crisp Dark Snarling Mouth Gap & 5 Lower Teeth!"""
    add_box(bm, uv, (0.0, -0.40, 3.60), (0.50, 0.20, 0.14), (math.radians(8), 0, 0), tile="bone")
    add_box(bm, uv, (0.0, -0.46, 3.56), (0.34, 0.14, 0.13), (math.radians(8), 0, 0), tile="bone")
    for sx in (-1, 1):
        add_box(bm, uv, (sx * 0.26, -0.22, 3.70), (0.12, 0.36, 0.22), (math.radians(16), 0, 0), tile="bone")
    add_box(bm, uv, (0.0, -0.24, 3.74), (0.44, 0.36, 0.22), tile="cavity")
    for tx, th in [(-0.20, 0.105), (-0.10, 0.08), (0.0, 0.085), (0.10, 0.08), (0.20, 0.105)]:
        add_box(bm, uv, (tx, -0.46, 3.66 + th * 0.42), (0.068, 0.075, th), tile="tooth")


def build_arm_r(bm, uv):
    add_segment(bm, uv, (-1.30, 0.0, 3.38), (-1.88, -0.06, 2.58), 0.28, 0.28, tile="bone")
    # Knobby bone humerus ends & armored elbow guard
    add_box(bm, uv, (-1.88, -0.06, 2.58), (0.36, 0.36, 0.24), tile="iron_plate")
    add_box(bm, uv, (-1.88, -0.06, 2.58), (0.40, 0.40, 0.08), tile="bronze")


def build_forearm_r(bm, uv):
    p_elb = Vector((-1.88, -0.06, 2.58))
    p_wri = Vector((-2.04, -0.62, 2.22))
    add_segment(bm, uv, p_elb, p_wri, 0.25, 0.25, tile="bone")

    # Beveled Iron Wrist Cuff with 3D Bronze Rims + Emerald Spiral/U-Rune!
    cuff_c = p_elb.lerp(p_wri, 0.62)
    cuff_rot = (p_wri - p_elb).normalized().to_track_quat('Z', 'Y').to_euler('XYZ')
    add_box(bm, uv, cuff_c, (0.38, 0.38, 0.34), cuff_rot, tile="cuff_rune",
            stretch_faces=("front", "back", "left", "right"))
    dir_v = (p_wri - p_elb).normalized()
    add_box(bm, uv, cuff_c - dir_v * 0.17, (0.44, 0.44, 0.08), cuff_rot, tile="bronze")
    add_box(bm, uv, cuff_c + dir_v * 0.17, (0.44, 0.44, 0.08), cuff_rot, tile="bronze")

    # Sculpted Skeletal Hand Gripping Staff Shaft (4 wrapped bony fingers + thumb!)
    add_box(bm, uv, (-2.04, -0.52, 2.22), (0.28, 0.22, 0.28), tile="bone")
    for fz in (2.33, 2.25, 2.17, 2.09):
        add_box(bm, uv, (-2.04, -0.68, fz), (0.34, 0.28, 0.065), tile="bone")
    add_box(bm, uv, (-1.90, -0.64, 2.34), (0.14, 0.24, 0.09), (0, math.radians(-20), 0), tile="bone")


def build_staff(bm, uv):
    """4-Pronged Necromancer Staff with Crenellated Bronze Collar, Riveted Iron Claws & 16-Facet Emerald Crystal!"""
    p_bot = Vector((-2.06, -0.64, 0.04))
    p_top = Vector((-2.02, -0.64, 4.08))
    # Octagonal-feel chunky dark iron shaft
    add_segment(bm, uv, p_bot, p_top, 0.18, 0.18, tile="iron_plate")
    add_segment(bm, uv, p_bot, p_top, 0.16, 0.16, tile="iron")

    # Bottom bronze spike/ferrule & decorative shaft rings
    add_box(bm, uv, p_bot + Vector((0, 0, 0.08)), (0.28, 0.28, 0.22), tile="bronze")
    for t in (0.16, 0.44, 0.68, 0.88):
        p = p_bot.lerp(p_top, t)
        add_box(bm, uv, p, (0.28, 0.28, 0.14), tile="bronze")
        add_box(bm, uv, p + Vector((0, 0, 0.09)), (0.24, 0.24, 0.05), tile="iron")

    # 3D CRENELLATED / NOTCHED BRONZE COLLAR UNDER CLAW HEAD (Close-up 3 — 1:1!)
    add_box(bm, uv, p_top + Vector((0, 0, 0.04)), (0.42, 0.42, 0.14), tile="bronze")
    add_box(bm, uv, p_top + Vector((0, 0, 0.18)), (0.38, 0.38, 0.16), tile="iron_plate")
    add_box(bm, uv, p_top + Vector((0, 0, 0.28)), (0.46, 0.46, 0.12), tile="bronze")
    # 4 vertical raised bronze battlement lugs around the notched collar
    for ang_deg in (0, 90, 180, 270):
        rad = math.radians(ang_deg)
        lx, ly = math.cos(rad) * 0.20, math.sin(rad) * 0.20
        add_box(bm, uv, p_top + Vector((lx, ly, 0.16)), (0.13, 0.13, 0.26), tile="bronze")

    # FLOATING 16-FACET 3D POLYHEDRAL EMERALD CRYSTAL (chunky cut jewel matching Close-up 3!)
    orb_c = p_top + Vector((0.0, 0.0, 0.64))
    add_faceted_crystal(bm, uv, orb_c, 0.32, 0.32, 0.34, (math.radians(10), math.radians(-8), 0), tile="green_gem")

    # 4 MULTI-SEGMENT CURVED IRON CLAWS WITH BRONZE RIVETS (Close-up 3 1:1!)
    for ang_deg in (45, 135, 225, 315):
        rad = math.radians(ang_deg)
        dx, dy = math.cos(rad), math.sin(rad)
        c_pts = [
            p_top + Vector((dx * 0.18, dy * 0.18, 0.28)),
            p_top + Vector((dx * 0.50, dy * 0.50, 0.46)),
            p_top + Vector((dx * 0.56, dy * 0.56, 0.78)),
            p_top + Vector((dx * 0.42, dy * 0.42, 1.04)),
            p_top + Vector((dx * 0.22, dy * 0.22, 1.12)),
        ]
        for idx, (a, b) in enumerate(zip(c_pts, c_pts[1:])):
            s = 0.18 - idx * 0.024
            add_segment(bm, uv, a, b, s, s * 1.15, tile="iron_plate")
        add_box(bm, uv, c_pts[1] + Vector((dx * 0.05, dy * 0.05, 0)), (0.09, 0.09, 0.09), tile="bronze")
        add_box(bm, uv, c_pts[2] + Vector((dx * 0.05, dy * 0.05, 0)), (0.08, 0.08, 0.08), tile="bronze")


def build_arm_l(bm, uv):
    add_segment(bm, uv, (1.30, 0.0, 3.38), (1.92, 0.0, 2.58), 0.28, 0.28, tile="bone")
    add_box(bm, uv, (1.92, 0.0, 2.58), (0.36, 0.36, 0.24), tile="iron_plate")
    add_box(bm, uv, (1.92, 0.0, 2.58), (0.40, 0.40, 0.08), tile="bronze")


def build_forearm_l(bm, uv):
    """Sculpted Left Forearm, Bronze-Rimmed Emerald Rune Cuff, 5 Metacarpals & 5x3 Articulated Claw Fingers (Close-up 4!)"""
    p_elb = Vector((1.92, 0.0, 2.58))
    p_wri = Vector((2.28, -0.62, 2.20))
    add_segment(bm, uv, p_elb, p_wri, 0.25, 0.25, tile="bone")

    # Thick Beveled Iron Wrist Cuff with 3D Bronze Rims + Emerald Spiral/U-Rune (Close-up 4!)
    cuff_c = p_elb.lerp(p_wri, 0.62)
    dir_v = (p_wri - p_elb).normalized()
    cuff_rot = dir_v.to_track_quat('Z', 'Y').to_euler('XYZ')
    add_box(bm, uv, cuff_c, (0.38, 0.38, 0.36), cuff_rot, tile="cuff_rune",
            stretch_faces=("front", "back", "left", "right"))
    add_box(bm, uv, cuff_c - dir_v * 0.18, (0.44, 0.44, 0.085), cuff_rot, tile="bronze")
    add_box(bm, uv, cuff_c + dir_v * 0.18, (0.44, 0.44, 0.085), cuff_rot, tile="bronze")

    # Wrist Carpal Block + 5 Distinct 3D Dorsal Metacarpal Bone Bars + 5 Articulated 3-Phalanx Fingers!
    wrist = Vector((2.32, -0.66, 2.18))
    add_box(bm, uv, wrist, (0.28, 0.22, 0.22), (math.radians(24), math.radians(-18), math.radians(-10)), tile="bone_band")

    # Each finger: (knuckle_offset, proximal_joint, middle_joint, hooked_tip) relative to wrist
    fingers = [
        # Thumb (inner-downward spread)
        (Vector((-0.08, -0.10, -0.06)), Vector((-0.20, -0.22, -0.10)), Vector((-0.28, -0.32, -0.20)), Vector((-0.24, -0.38, -0.34))),
        # Index finger
        (Vector(( 0.00, -0.22, -0.02)), Vector(( 0.02, -0.36, -0.04)), Vector(( 0.00, -0.48, -0.14)), Vector((-0.04, -0.52, -0.30))),
        # Middle finger (longest)
        (Vector(( 0.10, -0.22,  0.00)), Vector(( 0.18, -0.38, -0.01)), Vector(( 0.18, -0.52, -0.12)), Vector(( 0.14, -0.56, -0.30))),
        # Ring finger
        (Vector(( 0.18, -0.16,  0.00)), Vector(( 0.28, -0.30, -0.02)), Vector(( 0.30, -0.42, -0.14)), Vector(( 0.26, -0.46, -0.30))),
        # Pinky finger
        (Vector(( 0.22, -0.06, -0.02)), Vector(( 0.34, -0.16, -0.05)), Vector(( 0.36, -0.26, -0.16)), Vector(( 0.32, -0.30, -0.28))),
    ]
    for k_off, p_off, m_off, t_off in fingers:
        pk = wrist + k_off
        pp = wrist + p_off
        pm = wrist + m_off
        pt = wrist + t_off
        # Metacarpal bone bar from wrist to knuckle
        add_segment(bm, uv, wrist, pk, 0.075, 0.085, tile="bone")
        # Knuckle joint cube
        add_box(bm, uv, pk, (0.095, 0.095, 0.095), tile="bone_band")
        # 3 Curved Phalanges (Proximal -> Middle -> Hooked Claw Tip)
        add_segment(bm, uv, pk, pp, 0.088, 0.088, tile="bone")
        add_segment(bm, uv, pp, pm, 0.078, 0.078, tile="bone")
        add_segment(bm, uv, pm, pt, 0.064, 0.064, tile="tooth")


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
    piece_stats = []
    for bname, _, _, _ in BONES:
        ob = build_part_mesh(f"Lich_{bname}", BUILDERS[bname], mat)
        ob.parent = arm
        vg = ob.vertex_groups.new(name=bname)
        vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
        mod = ob.modifiers.new("Armature", "ARMATURE")
        mod.object = arm
        ptris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        total_tris += ptris
        piece_stats.append(f"{bname}={ptris}")

    print(f"SCULPT_LICH_OK pieces={len(BONES)} total_tris={total_tris} ({', '.join(piece_stats)})")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "UmbraLich_Hytale.blend"))

    # Export clean GLB (armature + 9 meshes ONLY — no ground plane or lights!)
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

    # Studio Render Setup (matching reference moody dark charcoal studio + soft floor contact shadow!)
    ENG = "BLENDER_EEVEE" if "BLENDER_EEVEE" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE_NEXT"
    sc.render.engine = ENG
    sc.view_settings.view_transform = "Standard"
    sc.world = sc.world or bpy.data.worlds.new("W")
    sc.world.color = (0.042, 0.040, 0.056)

    # Matte dark charcoal studio ground plane for contact shadow (hidden in Top/Bottom/Closeups!)
    bpy.ops.mesh.primitive_plane_add(size=28.0, location=(0.0, 0.5, 0.0))
    floor = bpy.context.active_object
    floor.name = "StudioFloor"
    fmat = bpy.data.materials.new("Mat_StudioFloor")
    fbsdf = fmat.node_tree.nodes.get("Principled BSDF")
    fbsdf.inputs["Base Color"].default_value = (0.022, 0.020, 0.030, 1.0)
    fbsdf.inputs["Roughness"].default_value = 0.94
    if "Specular IOR Level" in fbsdf.inputs:
        fbsdf.inputs["Specular IOR Level"].default_value = 0.05
    floor.data.materials.append(fmat)

    for nm, e, rot, an in (
        ("Key",  3.0, (46, 0, -28), 20),
        ("Fill", 1.3, (58, 0,  72), 45),
        ("Rim",  2.2, (50, 0, 162), 26),
    ):
        L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, "SUN"))
        sc.collection.objects.link(L)
        L.data.energy = e
        L.data.angle = math.radians(an)
        L.rotation_euler = tuple(math.radians(v) for v in rot)

    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam

    cen = Vector((0.0, 0.40, 2.75))
    # (name, target, dist, az, el, res_x, res_y, lens)
    # Exact panel aspect ratios matching reference 14-panel sheet -> ZERO top/bottom cropping!
    views = [
        ("front",     cen, 16.5,    0,   4, 1024, 520, 50),
        ("sideL",     cen, 16.5,  -90,   4, 1024, 520, 50),
        ("back",      cen, 16.5,  180,   4, 1024, 520, 50),
        ("sideR",     cen, 16.5,   90,   4, 1024, 520, 50),
        ("q_fl",      cen, 16.5,  -32,  10, 1024, 520, 50),
        ("q_fr",      cen, 16.5,   32,  10, 1024, 520, 50),
        ("q_bl",      cen, 16.5, -144,  12, 1024, 520, 50),
        ("q_br",      cen, 16.5,  144,  12, 1024, 520, 50),
        ("top",       Vector((0.0, 0.35, 2.6)), 14.2,    0,  89, 1200, 440, 50),
        ("bottom",    Vector((0.0, 0.35, 2.6)), 14.2,    0, -89, 1200, 440, 50),
        ("c_head",    Vector((0.0, -0.10, 4.55)),  4.0,    0,   4,  900, 540, 52),
        ("c_chest",   Vector((0.0, -0.36, 2.96)),  3.4,    0,   4,  900, 540, 52),
        ("c_staff",   Vector((-2.02, -0.64, 4.62)), 3.2, -18,   6,  900, 540, 52),
        ("c_hand",    Vector((2.15, -0.58, 2.02)), 3.0,  -36,  14,  900, 540, 52),
        ("q_fl_hero", cen, 11.2,  -32,  12, 1024, 1024, 50),
    ]
    for vname, tgt, dist, az, el, rx, ry, lens in views:
        sc.render.resolution_x = rx
        sc.render.resolution_y = ry
        floor.hide_render = (vname in ("bottom", "top", "c_head", "c_chest", "c_staff", "c_hand"))
        dv = Vector((
            math.cos(math.radians(el)) * math.sin(math.radians(az)),
            -math.cos(math.radians(el)) * math.cos(math.radians(az)),
            math.sin(math.radians(el)),
        ))
        cam.location = tgt + dv * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        sc.render.filepath = os.path.join(REN_DIR, f"NecroLich_{vname}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    assemble_and_export()
