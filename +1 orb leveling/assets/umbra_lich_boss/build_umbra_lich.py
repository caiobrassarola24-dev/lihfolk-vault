"""
ULTRA-DETAILED +1 Loot to Forge Style Blockbench Voxel + Pixel-Art Umbra Lich / Reaper World Boss — Iteration 2!
Upgrades over Iter 1:
  1. Forward-Swept Diagonally Angled Spectral Scythe (staff gripped forward at Y=-1.82, crescent blade angled -34°
     sweeping dramatically across FRONT, LEFT SIDE, RIGHT SIDE, BACK, TOP & HERO 3/4 — NEVER flat edge-on!).
  2. Cleanly Parted Front Robe revealing BOTH sculpted Bone Skull Knee-Guards + Armored Bronze Shins + Central Cyan Rune Stole!
  3. Proud Outer-Mounted Glowing Cyan Rune Stoles on Back Mantle, Front Apron & Both Flanks (100% unobstructed in all 6 views!).
  4. True Pointed Gothic Necromancer Hood Cowl tapering cleanly into the back mantle (ZERO square block head in Back/Side!).
  5. Moody Dark Gothic Plum-Charcoal Robes blooming into glowing neon-violet ONLY along the jagged lower frayed tips +
     narrowed dark inner shadow core (ZERO bottom base ring peeking under hem!).
  6. Curved Sweeping Bone Shoulder Horn Arches + Darker Draped Tattered Shoulder Mantle (ZERO neon side stripes!).
  7. Deeper Screaming Lich Skull Maw + Curving Ribcage + Slimmer V-Clavicle Collar + Larger Menacing Splayed Left Claw Hand!
  8. R6 Roblox Scale Dummy positioned cleanly in open space beside the lower-right tattered hem!
"""
import os
import sys
import json
import math
import bmesh
import bpy
from mathutils import Vector, Matrix, Euler

OUT_DIR  = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\umbra_lich_boss"
TEX_DIR  = os.path.join(OUT_DIR, "textures")
REN_DIR  = os.path.join(OUT_DIR, "renders")
ANIM_DIR = os.path.join(OUT_DIR, "anim")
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
    mat = bpy.data.materials.new(name="Mat_UmbraLich_PixelArt")
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.58
    bsdf.inputs["Metallic"].default_value = 0.12
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.28

    tex_alb = nodes.new("ShaderNodeTexImage")
    img_alb = bpy.data.images.load(os.path.join(TEX_DIR, "umbra_lich_albedo.png"))
    img_alb.colorspace_settings.name = "sRGB"
    tex_alb.image = img_alb
    tex_alb.interpolation = "Closest"
    tex_alb.extension = "CLIP"
    links.new(tex_alb.outputs["Color"], bsdf.inputs["Base Color"])

    tex_emi = nodes.new("ShaderNodeTexImage")
    img_emi = bpy.data.images.load(os.path.join(TEX_DIR, "umbra_lich_emit.png"))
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


def add_px_box(bm, uv_layer, center, size, rot_euler=(0, 0, 0), tile="robe_dark", face_tiles=None, face_opts=None):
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
                    tile="bone_seg", face_tiles=None, extend_a=0.14, extend_b=0.14):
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
    a = p0 - dn * extend_a
    b = p1 + dn * extend_b
    f_h = Vector(front_hint).normalized()
    if abs(dn.dot(f_h)) > 0.94:
        f_h = Vector((1, 0, 0))
    right = f_h.cross(dn).normalized()
    front = dn.cross(right).normalized()
    if front.dot(f_h) < 0:
        front = -front
        right = -right

    def ring_verts(center, w, d):
        hw, hd = w * 0.5, d * 0.5
        return [
            bm.verts.new(center - right * hw + front * hd),
            bm.verts.new(center + right * hw + front * hd),
            bm.verts.new(center + right * hw - front * hd),
            bm.verts.new(center - right * hw - front * hd),
        ]

    rt = ring_verts(a, w0, d0)
    rb = ring_verts(b, w1, d1)
    ft = face_tiles or {}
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


def add_px_tatter_panel(bm, uv_layer, p_top, p_bot, w_top, w_bot, thick=0.14, out_dir=Vector((0, -1, 0)),
                        tile="robe_mid", point_tip=0.42):
    pt, pb = Vector(p_top), Vector(p_bot)
    down = (pb - pt)
    L = down.length
    if L < 1e-4:
        return
    dn = down / L
    od = Vector(out_dir).normalized()
    right = od.cross(dn).normalized()
    if right.length < 1e-4:
        right = Vector((1, 0, 0))
    out = dn.cross(right).normalized()
    if out.dot(od) < 0:
        out = -out
        right = -right

    ht = thick * 0.5
    p_mid = pb - dn * min(point_tip, L * 0.36)
    pts_2d = [
        pt - right * (w_top * 0.5),
        pt + right * (w_top * 0.5),
        p_mid + right * (w_bot * 0.5),
        pb,
        p_mid - right * (w_bot * 0.5),
    ]
    vf = [bm.verts.new(p + out * ht) for p in pts_2d]
    vb = [bm.verts.new(p - out * ht) for p in pts_2d]

    u0, v0, u1, v1 = UV_REG[tile]
    um = (u0 + u1) * 0.5
    vm = v0 + (v1 - v0) * 0.28

    def add_face(vs, uvs):
        try:
            f = bm.faces.new(vs)
            f.smooth = False
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv
        except ValueError:
            pass

    add_face([vf[4], vf[2], vf[1], vf[0]], [(u0, vm), (u1, vm), (u1, v1), (u0, v1)])
    add_face([vf[4], vf[3], vf[2]],        [(u0, vm), (um, v0), (u1, vm)])
    add_face([vb[0], vb[1], vb[2], vb[4]], [(u0, v1), (u1, v1), (u1, vm), (u0, vm)])
    add_face([vb[2], vb[3], vb[4]],        [(u1, vm), (um, v0), (u0, vm)])
    for i in range(5):
        j = (i + 1) % 5
        add_face([vf[i], vf[j], vb[j], vb[i]], [(u0, v0), (u1, v0), (u1, vm), (u0, vm)])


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
        if i == len(vpts) - 1 and max(rx, rz) < 0.020:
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


def add_px_gem(bm, uv_layer, center, rx, ry, rz, rot_euler=(0, 0, 0), tile="soul_crystal_purple"):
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


def add_hanging_chain(bm, uv_layer, pts, link_w=0.14, link_h=0.22):
    vpts = [Vector(p) for p in pts]
    for i in range(len(vpts) - 1):
        p0, p1 = vpts[i], vpts[i + 1]
        seg = p1 - p0
        n_links = max(1, int(round(seg.length / (link_h * 0.78))))
        tang = seg.normalized()
        right, up, fwd = _frame_from_dir(tang, Vector((0, 0, 1)))
        base_m = Matrix((right, fwd, up)).transposed().to_4x4()
        for k in range(n_links):
            tm = (k + 0.5) / float(n_links)
            pos = p0.lerp(p1, tm)
            twist = (math.pi * 0.5) if ((i + k) % 2 == 1) else 0.0
            rot_e = (base_m @ Matrix.Rotation(twist, 4, "Y")).to_euler("XYZ")
            add_px_box(bm, uv_layer, pos, (link_w, link_h, link_w * 0.65), rot_e, tile="chain_bronze")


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
# 1. MOODY GOTHIC TATTERED ROBE + PROUD CYAN RUNE STOLES + VISIBLE TWIN SKULL KNEES!
# ------------------------------------------------------------------
def build_lower_robe_and_knees(mat):
    bm, uv = make_bm()

    # Recessed Dark Shadowed Inner Bell Core (narrowed at Z=0.04 so ZERO rim ever peeks under jagged hem!)
    for z0, z1, rx0, ry0, y0, rx1, ry1, y1 in (
        (4.85, 3.05, 1.38, 1.28, 0.12, 1.88, 1.82, 0.45),
        (3.05, 1.40, 1.84, 1.78, 0.45, 2.32, 2.38, 0.90),
        (1.40, 0.08, 2.28, 2.32, 0.90, 2.55, 2.68, 1.25),
    ):
        n_s = 8
        r_top = [bm.verts.new((math.cos(a) * rx0, y0 + math.sin(a) * ry0, z0)) for a in [k * math.tau / n_s for k in range(n_s)]]
        r_bot = [bm.verts.new((math.cos(a) * rx1, y1 + math.sin(a) * ry1, z1)) for a in [k * math.tau / n_s for k in range(n_s)]]
        for k in range(n_s):
            kn = (k + 1) % n_s
            try:
                f = bm.faces.new([r_bot[k], r_bot[kn], r_top[kn], r_top[k]])
                f.smooth = False
                _set_quad_uv(f, uv, "void_core" if z1 < 1.5 else "robe_dark")
            except ValueError:
                pass

    def robe_pt(ang, z, r_base, train_boost):
        ca = math.cos(ang)  # +1 front (-Y), -1 back (+Y)
        sa = math.sin(ang)  # +1 right (+X), -1 left (-X)
        back_w = max(0.0, -ca) ** 1.35
        r_x = r_base * (1.0 + 0.15 * abs(sa))
        r_y = r_base * (1.0 + train_boost * back_w)
        x = sa * r_x
        y = -ca * r_y + back_w * (train_boost * 0.58)
        return Vector((x, y, z)), Vector((sa, -ca, 0.18)).normalized()

    # TIER 3 (Lowest sweeping jagged frayed violet hem, Z = 2.55 -> 0.0, parted cleanly around front knee window!)
    n3 = 20
    for k in range(n3):
        ang = (k + 0.5) * math.tau / n3
        if math.cos(ang) > 0.88:  # Keep dead-front clear for central cyan stole & twin skull greaves!
            continue
        p_t, od = robe_pt(ang, 2.55, 2.08, 0.42)
        p_b, _  = robe_pt(ang, 0.00 + (k % 2) * 0.14, 3.60, 0.55)
        add_px_tatter_panel(bm, uv, p_t, p_b, 0.94, 1.06, thick=0.16, out_dir=od,
                            tile="robe_tatter_violet", point_tip=0.76)

    # TIER 2 (Mid overlapping dark gothic purple cloak strips, cleanly parted over the Twin Skull Knees!)
    n2 = 16
    for k in range(n2):
        ang = k * math.tau / n2
        if math.cos(ang) > 0.72:  # Part front 44° window so BOTH Bone Skull Knee-Guards + Shins shine 100%!
            continue
        p_t, od = robe_pt(ang, 4.15, 1.50, 0.34)
        p_b, _  = robe_pt(ang, 1.05 + (k % 2) * 0.24, 2.98, 0.48)
        add_px_tatter_panel(bm, uv, p_t, p_b, 0.94, 1.02, thick=0.16, out_dir=od,
                            tile="robe_mid" if (k % 2 == 0) else "robe_tatter_violet", point_tip=0.64)

    # TIER 1 (Upper dark-plum waist skirt, parted neatly around front apron & knees!)
    n1 = 12
    for k in range(n1):
        ang = (k + 0.5) * math.tau / n1
        if math.cos(ang) > 0.65:
            continue
        p_t, od = robe_pt(ang, 5.05, 1.22, 0.22)
        p_b, _  = robe_pt(ang, 2.65 + (k % 2) * 0.20, 2.18, 0.40)
        add_px_tatter_panel(bm, uv, p_t, p_b, 0.90, 0.94, thick=0.16, out_dir=od,
                            tile="robe_dark" if (k % 2 == 0) else "robe_mid", point_tip=0.48)

    # --- PROUD OUTER-MOUNTED GLOWING CYAN NECROMANCER RUNE STOLES (100% VISIBLE & ZERO-CLIP IN ALL 6 VIEWS!) ---
    # 1) Front Center Apron Rune Stole hanging straight between the Twin Skull Knees!
    add_px_tatter_panel(bm, uv, (0.0, -1.26, 4.72), (0.0, -2.42, 0.38), 0.70, 0.78, thick=0.16,
                        out_dir=(0, -1, 0.22), tile="rune_stole_cyan", point_tip=0.62)
    # 2) Symmetrical Left & Right Flank Cyan Rune Stoles (proud outside mid-robe for SIDE, FRONT & BACK!)
    for sx in (-1, 1):
        add_px_tatter_panel(bm, uv, (sx * 1.66, -0.76, 4.25), (sx * 3.08, -0.98, 0.72), 0.66, 0.76, thick=0.16,
                            out_dir=(sx * 0.86, -0.50, 0.22), tile="rune_stole_cyan", point_tip=0.52)
        add_px_tatter_panel(bm, uv, (sx * 1.66,  1.52, 4.20), (sx * 3.08,  3.28, 0.68), 0.66, 0.78, thick=0.18,
                            out_dir=(sx * 0.64,  0.76, 0.26), tile="rune_stole_cyan", point_tip=0.56)

    # --- TWIN 100%-VISIBLE SCULPTED BONE SKULL KNEE-GUARDS & BRONZE-TRIMMED GREAVES! ---
    for sx in (-1, 1):
        # Dark slate-armored thigh emerging cleanly under the pelvic belt!
        add_px_limb_seg(bm, uv, (sx * 0.64, -0.74, 4.70), (sx * 0.84, -1.58, 3.22), 0.64, 0.64, 0.60, 0.60,
                        front_hint=(0, -1, 0), tile="robe_dark", extend_a=0.18, extend_b=0.14)
        # Ornate Bronze Thigh-Trim Panel flanking the front robe split!
        add_px_tatter_panel(bm, uv, (sx * 1.12, -1.04, 4.78), (sx * 1.88, -2.08, 1.05), 0.56, 0.68, thick=0.14,
                            out_dir=(sx * 0.45, -0.88, 0.20), tile="robe_hood_trim", point_tip=0.50)
        # HERO PIXEL-ART BONE SKULL KNEE-GUARD (`skull_knee` 100% unobstructed in FRONT & HERO 3/4!)
        add_px_box(bm, uv, (sx * 0.84, -1.72, 3.16), (0.68, 0.58, 0.80), (math.radians(-8), 0, sx * math.radians(-12)),
                   tile="bone_seg", face_tiles={"front": "skull_knee"})
        add_px_box(bm, uv, (sx * 0.84, -1.62, 3.58), (0.72, 0.54, 0.18), (math.radians(-6), 0, sx * math.radians(-12)), tile="bronze_trim")
        # Armored dark-slate shin greave with sleek bronze front trim descending cleanly into the shadowed robe base (Z=0.18)!
        add_px_limb_seg(bm, uv, (sx * 0.86, -1.62, 2.82), (sx * 0.96, -1.78, 0.42), 0.56, 0.56, 0.48, 0.52,
                        front_hint=(0, -1, 0), tile="robe_dark", face_tiles={"front": "robe_hood_trim"}, extend_a=0.14, extend_b=0.14)
        add_px_limb_seg(bm, uv, (sx * 0.86, -1.86, 2.74), (sx * 0.94, -1.96, 1.05), 0.24, 0.16, 0.18, 0.14,
                        front_hint=(0, -1, 0), tile="bronze_trim", extend_a=0.06, extend_b=0.06)
        add_px_box(bm, uv, (sx * 0.96, -1.84, 0.32), (0.58, 0.72, 0.42), (0, 0, sx * math.radians(-12)), tile="robe_dark")

    return [finish_bm("Lich_RobeAndKnees", bm, mat)]


# ------------------------------------------------------------------
# 2. EXPOSED SKELETAL TORSO, CURVED RIBCAGE, BLAZING AMETHYST SOUL CRYSTAL,
#    DARK GOTHIC SHOULDER MANTLE, SWEEPING BONE SHOULDER HORNS & HANGING CHAINS
# ------------------------------------------------------------------
def build_torso_and_mantle(mat):
    bm, uv = make_bm()

    # Deep Shadowed Void Thoracic Core + Articulated Bone Spine
    add_px_box(bm, uv, (0.0, 0.05, 5.92), (1.76, 1.38, 2.28), (0, 0, 0), tile="void_core", face_tiles={"back": "robe_dark"})
    for zv in (4.85, 5.22, 5.58, 5.95, 6.32, 6.68, 7.04):
        add_px_box(bm, uv, (0.0, -0.34, zv), (0.44, 0.42, 0.28), (0, 0, 0), tile="bone_seg")
        add_px_box(bm, uv, (0.0, -0.34, zv + 0.16), (0.30, 0.30, 0.12), (0, 0, 0), tile="void_core")

    # Ornate Sculpted Pelvic Bone Belt Clasp
    add_px_box(bm, uv, (0.0, -0.82, 4.92), (1.42, 0.56, 0.54), (0, 0, 0), tile="bronze_trim")
    add_px_box(bm, uv, (0.0, -1.04, 4.96), (0.76, 0.36, 0.62), (0, 0, 0), tile="bone_seg", face_tiles={"front": "skull_knee"})
    for sx in (-1, 1):
        add_px_taper(bm, uv, [(sx * 0.28, -1.02, 5.05), (sx * 0.66, -1.06, 5.24), (sx * 0.88, -0.96, 5.44)], [0.14, 0.09, 0.015], "bone_seg", sides=4)
        add_px_box(bm, uv, (sx * 0.88, -0.86, 4.94), (0.42, 0.44, 0.42), (0, 0, 0), tile="bronze_rune_violet")

    # BLAZING 9-FACET AMETHYST-VIOLET SOUL CRYSTAL inside exposed ribcage!
    add_px_gem(bm, uv, (0.0, -0.94, 6.02), 0.40, 0.28, 0.66, (0, 0, 0), "soul_crystal_purple")
    add_px_gem(bm, uv, (0.0, -1.06, 6.02), 0.24, 0.22, 0.42, (0, 0, 0), "soul_crystal_purple")
    for dx, dz in ((-0.22, 0.20), (0.22, 0.20), (-0.22, -0.20), (0.22, -0.20)):
        add_px_gem(bm, uv, (dx, -0.92, 6.02 + dz), 0.12, 0.14, 0.18, (0, dx * 0.4, 0), "soul_crystal_purple")

    # Sleek V-Angled Bone Clavicles & 4 Pairs of Gracefully Upward-Arched Segmented Bone Ribs!
    for sx in (-1, 1):
        add_px_taper(bm, uv, [
            (sx * 0.18, -0.90, 6.72), (sx * 0.72, -0.86, 6.92), (sx * 1.32, -0.52, 7.08)
        ], [0.14, 0.16, 0.12], "bone_seg", sides=4)

        rib_specs = [
            (6.40, 6.72, -1.06, -0.28, 1.22, 0.125),
            (6.02, 6.32, -1.10, -0.26, 1.28, 0.130),
            (5.66, 5.92, -1.04, -0.28, 1.18, 0.120),
            (5.32, 5.54, -0.92, -0.30, 0.98, 0.108),
        ]
        for zi, zo, yi, yo, xm, th in rib_specs:
            rpts, rrads = [], []
            for st in range(6):
                t = st / 5.0
                ang = t * math.pi * 0.65
                px = sx * (0.34 + (xm - 0.34) * math.sin(ang * 1.1))
                py = yi + (yo - yi) * (1.0 - math.cos(ang))
                pz = zi + (zo - zi) * (t ** 1.1)
                rpts.append((px, py, pz))
                rrads.append((th * 0.55, th * 0.70) if st == 0 else (th, th * 1.05))
            add_px_taper(bm, uv, rpts, rrads, "bone_seg", sides=4)

    # --- DARK GOTHIC SLOPED SHOULDER MANTLE + SWEEPING ARCHED BONE HORNS + HEAVY HANGING CHAINS ---
    # Tapered Rear Cape Upper Yoke flowing smoothly down from the pointed cowl hood!
    add_px_limb_seg(bm, uv, (0.0, 0.42, 7.36), (0.0, 0.98, 5.88), 1.92, 0.88, 2.76, 1.16,
                    front_hint=(0, 1, 0), tile="robe_dark", extend_a=0.14, extend_b=0.16)
    for k in range(7):
        ang = math.radians(180 + (k - 3) * 24)
        ca, sa = math.cos(ang), math.sin(ang)
        p_t = Vector((sa * 1.48, -ca * 0.70 + 0.36, 7.18))
        p_b = Vector((sa * 2.46, -ca * 1.88 + 0.72, 4.78 + (k % 2) * 0.22))
        add_px_tatter_panel(bm, uv, p_t, p_b, 0.90, 0.98, thick=0.16,
                            out_dir=(sa, -ca, 0.32), tile="robe_dark" if (k % 2 == 0) else "robe_mid", point_tip=0.52)
    # HERO BACK CENTERPIECE CYAN RUNE BANNER (single unbroken pointed banner riding cleanly OVER the back cape mantle — matches Ref BACK & TOP!)
    add_px_tatter_panel(bm, uv, (0.0, 1.38, 7.26), (0.0, 3.02, 4.46), 0.86, 0.96, thick=0.18,
                        out_dir=(0, 1, 0.36), tile="rune_stole_cyan", point_tip=0.68)

    for sx in (-1, 1):
        add_px_box(bm, uv, (sx * 1.38, -0.25, 6.62), (0.98, 1.08, 1.04), (0, 0, 0), tile="void_core")

        # 3-Tier Moody Dark-Plum & Bronze-Edged Shoulder Mantle Pauldrons (NO bright neon purple side stripes!)
        for tier, (px, py, pz, sw, sd, sh, ry, tile_p) in enumerate((
            (1.48, -0.18, 7.22, 1.18, 1.62, 0.40, 18, "robe_hood_trim"),
            (1.94, -0.15, 6.72, 1.16, 1.66, 0.42, 28, "robe_dark"),
            (2.26, -0.12, 6.20, 1.08, 1.56, 0.40, 36, "robe_mid"),
        )):
            add_px_box(bm, uv, (sx * px, py, pz), (sw, sd, sh),
                       (math.radians(-6), sx * math.radians(ry), 0), tile=tile_p)

        add_px_box(bm, uv, (sx * 1.24, -0.78, 7.28), (0.56, 0.52, 0.46), (math.radians(-10), sx * math.radians(14), 0), tile="bronze_rune_violet")
        add_px_box(bm, uv, (sx * 1.72, -0.24, 7.42), (0.94, 1.34, 0.22), (0, sx * math.radians(22), 0), tile="bronze_trim")

        # ICONIC 3 SWEEPING CURVED BONE SHOULDER HORN ARCHES PER SIDE (4-point graceful rib-horn curve matching Top & Side!)
        horn_specs = [
            ((sx * 1.38, -0.66, 7.42), (sx * 1.78, -0.60, 7.98), (sx * 2.18, -0.34, 8.26), (sx * 2.34, -0.02, 8.10), 0.22),
            ((sx * 1.68, -0.12, 7.36), (sx * 2.24,  0.04, 7.86), (sx * 2.66,  0.34, 8.06), (sx * 2.78,  0.66, 7.82), 0.23),
            ((sx * 1.84,  0.42, 7.12), (sx * 2.40,  0.66, 7.52), (sx * 2.82,  0.98, 7.64), (sx * 2.90,  1.30, 7.36), 0.21),
        ]
        for h0, h1, h2, h3, hr in horn_specs:
            add_px_box(bm, uv, h0, (hr * 1.6, hr * 1.6, hr * 1.1), (0, sx * math.radians(22), 0), tile="bronze_trim")
            add_px_taper(bm, uv, [h0, h1, h2, h3], [hr, hr * 0.72, hr * 0.42, 0.015], "bone_seg", sides=4)

        # Heavy Forged-Bronze Hanging Chain Loops draped across shoulders & under arms!
        add_hanging_chain(bm, uv, [
            (sx * 1.26, -0.82, 7.12),
            (sx * 1.64, -0.96, 5.95),
            (sx * 1.92, -0.68, 4.92),
            (sx * 2.18,  0.22, 4.78),
            (sx * 1.88,  1.22, 5.55),
            (sx * 1.24,  1.26, 6.72),
        ], link_w=0.14, link_h=0.22)

    return [finish_bm("Lich_TorsoAndMantle", bm, mat)]


# ------------------------------------------------------------------
# 3. TRUE POINTED GOTHIC NECROMANCER COWL HOOD + DEEP SHADOWED SCREAMING LICH SKULL!
# ------------------------------------------------------------------
def build_head_and_jaw(mat):
    bm_h, uv_h = make_bm()

    # Seamless Neck Spine Plug into Torso
    add_px_limb_seg(bm_h, uv_h, (0.0, -0.28, 6.82), (0.0, -0.34, 7.64), 0.50, 0.50, 0.44, 0.46,
                    front_hint=(0, -1, 0), tile="bone_seg", extend_a=0.16, extend_b=0.16)

    # --- TRUE POINTED GOTHIC HOOD COWL (NO SQUARE BOX BACK!) ---
    # Deep dark shadowed interior cavity behind skull
    add_px_box(bm_h, uv_h, (0.0, -0.06, 7.72), (1.28, 1.20, 1.28), (math.radians(-6), 0, 0), tile="void_core")

    # Tapered Gothic Cowl Back Dome (wide at shoulders w=1.74 -> sharp pointed cowl peak w=0.46 at Z=8.72!)
    add_px_limb_seg(bm_h, uv_h, (0.0, 0.24, 7.18), (0.0, 0.14, 8.68), 1.72, 1.26, 0.48, 0.72,
                    front_hint=(0, -1, 0), tile="robe_dark", extend_a=0.14, extend_b=0.06)
    # Swept Pointed Gothic Hood Tail Peak curving neatly backward at top (`Z=8.72 -> 8.32, Y=+0.92`)!
    add_px_taper(bm_h, uv_h, [
        (0.0, -0.68, 8.54),
        (0.0,  0.12, 8.76),
        (0.0,  0.84, 8.46),
        (0.0,  1.26, 7.98),
    ], [(0.34, 0.24), (0.38, 0.28), (0.26, 0.22), (0.04, 0.04)], "robe_dark", sides=4)

    # Draped Pointed Gothic Cowl Side Arch Framing the Screaming Skull!
    for sx in (-1, 1):
        add_px_limb_seg(bm_h, uv_h, (sx * 0.36, -0.64, 8.52), (sx * 0.88, -0.56, 7.12), 0.38, 1.24, 0.44, 1.38,
                        front_hint=(0, -1, 0), tile="robe_dark", face_tiles={"front": "robe_hood_trim"}, extend_a=0.10, extend_b=0.14)
        add_px_limb_seg(bm_h, uv_h, (sx * 0.32, -0.94, 8.46), (sx * 0.84, -0.86, 7.18), 0.20, 0.24, 0.20, 0.24,
                        front_hint=(0, -1, 0), tile="bronze_trim", extend_a=0.08, extend_b=0.08)
    # Forged-Bronze Forehead Peak Rune Clasp
    add_px_box(bm_h, uv_h, (0.0, -0.94, 8.52), (0.44, 0.34, 0.42), (math.radians(-18), 0, 0), tile="bronze_rune_violet")

    # --- SCREAMING PIXEL-ART LICH SKULL IN DEEP SHADOW ---
    add_px_box(bm_h, uv_h, (0.0, -0.44, 7.94), (0.84, 0.88, 0.80), (math.radians(4), 0, 0),
               tile="bone_seg", face_tiles={"front": "lich_skull_front", "bottom": "void_core"})
    # Deep gaping void mouth cavity between upper & lower teeth!
    add_px_box(bm_h, uv_h, (0.0, -0.46, 7.30), (0.58, 0.62, 0.66), (0, 0, 0), tile="void_core")
    for sx in (-1, 1):
        add_px_box(bm_h, uv_h, (sx * 0.34, -0.46, 7.46), (0.20, 0.36, 0.34), (0, 0, 0), tile="bone_seg")

    obj_head = finish_bm("Lich_HeadAndHood", bm_h, mat)

    # --- ARTICULATED WIDE-OPEN SCREAMING LOWER JAW! ---
    bm_j, uv_j = make_bm()
    add_px_box(bm_j, uv_j, (0.0, -0.78, 7.02), (0.52, 0.34, 0.22), (math.radians(22), 0, 0), tile="bone_seg")
    for sx in (-1, 1):
        add_px_limb_seg(bm_j, uv_j, (sx * 0.24, -0.46, 7.48), (sx * 0.22, -0.76, 7.02), 0.16, 0.20, 0.14, 0.20,
                        front_hint=(0, -1, 0), tile="bone_seg", extend_a=0.10, extend_b=0.06)
    for tx in (-0.16, -0.08, 0.0, 0.08, 0.16):
        add_px_taper(bm_j, uv_j, [(tx, -0.84, 7.12), (tx, -0.86, 7.26)], [0.032, 0.006], "bone_seg", sides=4)
    obj_jaw = finish_bm("Lich_Jaw", bm_j, mat)

    return [obj_head], [obj_jaw]


# ------------------------------------------------------------------
# 4. ARTICULATED SKELETAL ARMS + FORWARD-SWEPT DIAGONAL SPECTRAL SCYTHE (VISIBLE IN ALL 6 VIEWS!)
# ------------------------------------------------------------------
def build_right_arm_and_scythe(mat):
    """Right arm (-X) reaching forward to grip the towering Spectral Scythe — blade swept diagonally at -34° so ALL 6 VIEWS shine!"""
    p_sh = Vector((-1.58, -0.25, 6.45))
    p_el = Vector((-2.35, -0.58, 5.45))
    p_wr = Vector((-2.50, -1.68, 5.46))

    bm_u, uv_u = make_bm()
    add_px_limb_seg(bm_u, uv_u, (-1.08, -0.24, 6.52), p_sh, 0.84, 0.88, 0.80, 0.84,
                    front_hint=(0, -1, 0), tile="void_core", extend_a=0.16, extend_b=0.14)
    add_px_limb_seg(bm_u, uv_u, p_sh, p_el, 0.88, 0.92, 0.72, 0.76,
                    front_hint=(0, -1, 0), tile="robe_dark", face_tiles={"front": "robe_hood_trim"}, extend_a=0.20, extend_b=0.16)
    add_px_tatter_panel(bm_u, uv_u, p_el + Vector((0, 0.18, 0.25)), p_el + Vector((-0.18, 0.42, -1.25)),
                        0.68, 0.76, thick=0.14, out_dir=(-0.7, 0.7, 0), tile="robe_mid", point_tip=0.45)
    add_px_box(bm_u, uv_u, p_el, (0.58, 0.62, 0.58), (0, 0, 0), tile="bronze_trim")
    obj_up = finish_bm("Lich_ArmR_Upper", bm_u, mat)

    bm_l, uv_l = make_bm()
    add_px_box(bm_l, uv_l, p_el, (0.50, 0.50, 0.50), (0, 0, 0), tile="bone_seg")
    add_px_limb_seg(bm_l, uv_l, p_el + Vector((0, 0,  0.10)), p_wr + Vector((0, 0,  0.08)), 0.18, 0.18, 0.16, 0.16, front_hint=(0, 0, 1), tile="bone_seg", extend_a=0.12, extend_b=0.12)
    add_px_limb_seg(bm_l, uv_l, p_el + Vector((0, 0, -0.10)), p_wr + Vector((0, 0, -0.08)), 0.18, 0.18, 0.16, 0.16, front_hint=(0, 0, 1), tile="bone_seg", extend_a=0.12, extend_b=0.12)
    add_px_box(bm_l, uv_l, p_el.lerp(p_wr, 0.76), (0.42, 0.46, 0.44), (0, 0, math.radians(-14)), tile="bronze_rune_violet")

    # Skeletal Gripping Hand wrapped tightly around the forward-held Scythe Staff!
    staff_grip = Vector((-2.58, -1.78, 5.46))
    add_px_box(bm_l, uv_l, p_wr, (0.38, 0.42, 0.48), (0, 0, 0), tile="bone_seg")
    for kz in (-0.18, -0.06, 0.06, 0.18):
        fp0 = staff_grip + Vector(( 0.16, -0.14, kz))
        fp1 = staff_grip + Vector((-0.02, -0.26, kz))
        fp2 = staff_grip + Vector((-0.24, -0.16, kz))
        fp3 = staff_grip + Vector((-0.20,  0.08, kz))
        add_px_taper(bm_l, uv_l, [fp0, fp1, fp2, fp3], [0.068, 0.064, 0.056, 0.044], "bone_seg", sides=4)
    add_px_taper(bm_l, uv_l, [
        staff_grip + Vector((0.14, -0.12, 0.24)),
        staff_grip + Vector((-0.08, -0.22, 0.30)),
        staff_grip + Vector((-0.22, -0.06, 0.26)),
    ], [0.072, 0.062, 0.046], "bone_seg", sides=4)

    # === COLOSSAL FORWARD-HELD & DIAGONALLY SWEPT SPECTRAL SCYTHE! ===
    p_st_bot = Vector((-2.72, -1.68, 0.04))
    p_st_top = Vector((-2.48, -1.86, 8.24))
    add_px_limb_seg(bm_l, uv_l, p_st_bot, p_st_top, 0.34, 0.34, 0.38, 0.38,
                    front_hint=(0, -1, 0), tile="staff_dark", extend_a=0.04, extend_b=0.14)
    add_px_box(bm_l, uv_l, p_st_bot + Vector((0, 0, 0.20)), (0.44, 0.44, 0.40), (0, 0, 0), tile="bronze_trim")
    for tf in (0.14, 0.34, 0.56, 0.78, 0.90):
        pb = p_st_bot.lerp(p_st_top, tf)
        add_px_box(bm_l, uv_l, pb, (0.46, 0.46, 0.36), (0, 0, 0), tile="bronze_rune_cyan")

    # Local Scythe Head Frame rotated +24° around Z: Rear Spur aims forward-left, Main Crescent sweeps BACKWARD OVER THE HOOD (EXACT match to Ref Side, Front & Back!)
    scythe_yaw = math.radians(24.0)
    rot_sc = Matrix.Rotation(scythe_yaw, 4, "Z")
    p_head = p_st_top + rot_sc @ Vector((-0.14, 0.0, 0.14))
    def sc_pt(local_xyz):
        return p_head + (rot_sc @ Vector(local_xyz))

    # Ornate Forged-Bronze Scythe Head Mount + HUGE BLAZING CYAN RUNE GEM + Bone Collar Brackets!
    add_px_box(bm_l, uv_l, p_head, (0.98, 0.68, 0.98), (0, math.radians(-26), scythe_yaw), tile="bronze_rune_cyan")
    add_px_box(bm_l, uv_l, sc_pt((0.36, 0.0, 0.34)), (0.64, 0.56, 0.58), (0, math.radians(-14), scythe_yaw), tile="bronze_trim")
    add_px_taper(bm_l, uv_l, [
        sc_pt((-0.52, 0.0, -0.24)),
        sc_pt((-0.34, 0.0,  0.54)),
        sc_pt(( 0.46, 0.0,  0.98)),
        sc_pt(( 1.32, 0.0,  1.24)),
    ], [0.16, 0.22, 0.16, 0.03], "bone_seg", sides=4)
    # Dangling bronze chain beneath scythe head!
    add_hanging_chain(bm_l, uv_l, [
        sc_pt((-0.58, 0.0, -0.26)),
        sc_pt((-0.62, 0.0, -1.08)),
        sc_pt((-0.58, 0.0, -1.94)),
    ], link_w=0.14, link_h=0.22)

    # Rear Violet-to-Magenta Curved Spectral Spur Blade
    spur_spine = [sc_pt(p) for p in ((-0.26, 0.0, 0.22), (-0.94, 0.0, 0.02), (-1.42, 0.0, -0.56), (-1.62, 0.0, -1.36), (-1.54, 0.0, -1.98))]
    spur_edge  = [sc_pt(p) for p in ((-0.32, 0.0, -0.34), (-0.78, 0.0, -0.52), (-1.08, 0.0, -0.96), (-1.36, 0.0, -1.52), (-1.54, 0.0, -1.98))]
    b_norm = (rot_sc @ Vector((0, 1, 0))).normalized()
    _add_spectral_blade_ribbon(bm_l, uv_l, spur_spine, spur_edge, b_norm, tile="scythe_spur", spine_thick=0.22)

    # COLOSSAL ARCHING CRESCENT SPECTRAL SCYTHE BLADE (sweeping diagonally over the hood in ALL 6 VIEWS!)
    n_arc = 14
    blade_spine, blade_edge = [], []
    for i in range(n_arc + 1):
        t = i / float(n_arc)
        ang = math.radians(146.0 - t * 116.0)
        # Local arc origin relative to p_head
        cx, cz = 2.74, -1.50
        rx_out, rz_out = 3.12, 3.15
        sx_l = cx + math.cos(ang) * rx_out
        sz_l = cz + math.sin(ang) * rz_out
        bw = (1.12 * (1.0 - t ** 1.65)) if i < n_arc else 0.0
        notch = -0.10 if (i in (3, 6, 9)) else 0.0
        ex_l = cx + math.cos(ang) * (rx_out - bw - notch)
        ez_l = cz + math.sin(ang) * (rz_out - bw - notch)
        y_sweep = -math.sin(t * math.pi) * 0.30
        blade_spine.append(sc_pt((sx_l, y_sweep, sz_l)))
        blade_edge.append(sc_pt((ex_l, y_sweep, ez_l)))

    _add_spectral_blade_ribbon(bm_l, uv_l, blade_spine, blade_edge, b_norm, tile="scythe_blade", spine_thick=0.26)

    obj_lo = finish_bm("Lich_ArmR_LowerAndScythe", bm_l, mat)
    return [obj_up], [obj_lo]


def _add_spectral_blade_ribbon(bm, uv_layer, spine_pts, edge_pts, b_norm, tile="scythe_blade", spine_thick=0.24):
    n = len(spine_pts) - 1
    u0, v0, u1, v1 = UV_REG[tile]
    sf = [bm.verts.new(p - b_norm * (spine_thick * 0.5)) for p in spine_pts]
    sb = [bm.verts.new(p + b_norm * (spine_thick * 0.5)) for p in spine_pts]
    mf = [bm.verts.new(spine_pts[i].lerp(edge_pts[i], 0.38) - b_norm * (spine_thick * 0.36 * (1.0 - 0.65 * i / n))) for i in range(n + 1)]
    mb = [bm.verts.new(spine_pts[i].lerp(edge_pts[i], 0.38) + b_norm * (spine_thick * 0.36 * (1.0 - 0.65 * i / n))) for i in range(n + 1)]
    eg = [bm.verts.new(p) for p in edge_pts]

    vm = v0 + (v1 - v0) * 0.62

    def quad(vs, uvs):
        try:
            f = bm.faces.new(vs)
            f.smooth = False
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv
        except ValueError:
            pass

    for i in range(n):
        ua = u0 + (u1 - u0) * (i / float(n))
        ub = u0 + (u1 - u0) * ((i + 1) / float(n))
        quad([sf[i], sf[i+1], sb[i+1], sb[i]], [(ua, v1), (ub, v1), (ub, v1 - (v1 - v0) * 0.14), (ua, v1 - (v1 - v0) * 0.14)])
        quad([mf[i], mf[i+1], sf[i+1], sf[i]], [(ua, vm), (ub, vm), (ub, v1), (ua, v1)])
        if i < n - 1:
            quad([eg[i], eg[i+1], mf[i+1], mf[i]], [(ua, v0), (ub, v0), (ub, vm), (ua, vm)])
            quad([mb[i], mb[i+1], eg[i+1], eg[i]], [(ua, vm), (ub, vm), (ub, v0), (ua, v0)])
        else:
            quad([eg[i], eg[i+1], mf[i]], [(ua, v0), (ub, v0), (ua, vm)])
            quad([mb[i], eg[i+1], eg[i]], [(ua, vm), (ub, v0), (ua, v0)])
        quad([sb[i], sb[i+1], mb[i+1], mb[i]], [(ua, v1), (ub, v1), (ub, vm), (ua, vm)])

    quad([sb[0], sf[0], mf[0], eg[0]], [(u0, v1), (u0, v1), (u0, vm), (u0, v0)])


def build_left_arm_and_claw(mat):
    """Left arm (+X) reaching forward & outward with HUGE MENACING SPLAYED 5-FINGER SKELETAL CLAW HAND!"""
    p_sh = Vector((1.58, -0.25, 6.45))
    p_el = Vector((2.64, -0.34, 5.26))
    p_wr = Vector((3.16, -0.98, 4.32))

    bm_u, uv_u = make_bm()
    add_px_limb_seg(bm_u, uv_u, (1.08, -0.24, 6.52), p_sh, 0.84, 0.88, 0.80, 0.84,
                    front_hint=(0, -1, 0), tile="void_core", extend_a=0.16, extend_b=0.14)
    add_px_limb_seg(bm_u, uv_u, p_sh, p_el, 0.92, 0.96, 0.74, 0.78,
                    front_hint=(0, -1, 0), tile="robe_dark", face_tiles={"front": "robe_hood_trim"}, extend_a=0.20, extend_b=0.16)
    add_px_tatter_panel(bm_u, uv_u, p_el + Vector((0, 0.16, 0.25)), p_el + Vector((0.18, 0.46, -1.35)),
                        0.72, 0.82, thick=0.14, out_dir=(0.7, 0.7, 0), tile="robe_mid", point_tip=0.48)
    add_px_box(bm_u, uv_u, p_el, (0.60, 0.62, 0.58), (0, 0, 0), tile="bronze_trim")
    obj_up = finish_bm("Lich_ArmL_Upper", bm_u, mat)

    bm_l, uv_l = make_bm()
    add_px_box(bm_l, uv_l, p_el, (0.50, 0.50, 0.50), (0, 0, 0), tile="bone_seg")
    add_px_limb_seg(bm_l, uv_l, p_el + Vector((-0.08, 0, 0)), p_wr + Vector((-0.08, 0, 0)), 0.19, 0.19, 0.17, 0.17, front_hint=(0, -1, 0), tile="bone_seg", extend_a=0.12, extend_b=0.14)
    add_px_limb_seg(bm_l, uv_l, p_el + Vector(( 0.10, 0, 0)), p_wr + Vector(( 0.10, 0, 0)), 0.19, 0.19, 0.17, 0.17, front_hint=(0, -1, 0), tile="bone_seg", extend_a=0.12, extend_b=0.14)
    p_mid = p_el.lerp(p_wr, 0.58)
    add_px_box(bm_l, uv_l, p_mid, (0.50, 0.50, 0.54), (math.radians(-18), math.radians(-18), 0), tile="bronze_rune_violet")
    add_px_box(bm_l, uv_l, p_wr, (0.48, 0.46, 0.38), (math.radians(-12), math.radians(-16), 0), tile="bronze_trim")
    obj_lo = finish_bm("Lich_ArmL_Lower", bm_l, mat)

    # HUGE MENACING OUTSTRETCHED 5-FINGER SKELETAL CLAW HAND (+18% bolder & splayed forward!)
    bm_c, uv_c = make_bm()
    p_palm = p_wr + Vector((0.22, -0.22, -0.32))
    add_px_limb_seg(bm_c, uv_c, p_wr, p_palm, 0.48, 0.38, 0.74, 0.36, front_hint=(0, -1, 0), tile="bone_seg", extend_a=0.10, extend_b=0.10)
    add_px_box(bm_c, uv_c, p_palm + Vector((0.06, -0.02, 0.04)), (0.68, 0.32, 0.48), (math.radians(-18), math.radians(-20), 0), tile="bronze_trim")

    finger_specs = [
        ((-0.28, -0.22, -0.20), -0.18, -0.52, 1.06),
        ((-0.06, -0.18, -0.24),  0.18, -0.44, 1.24),
        (( 0.18, -0.10, -0.22),  0.42, -0.24, 1.14),
        (( 0.36,  0.02, -0.16),  0.58,  0.02, 0.96),
    ]
    for (bx, by, bz), sx_f, sy_f, lsc in finger_specs:
        f0 = p_palm + Vector((bx, by, bz))
        f1 = f0 + Vector((sx_f * 0.58, sy_f * 0.58, -0.46 * lsc))
        f2 = f1 + Vector((sx_f * 0.34 - 0.12, sy_f * 0.24 - 0.16, -0.48 * lsc))
        f3 = f2 + Vector((-0.28, -0.20, -0.38 * lsc))
        add_px_box(bm_c, uv_c, f0, (0.19, 0.19, 0.19), (0, 0, 0), tile="bronze_trim")
        add_px_box(bm_c, uv_c, f1, (0.16, 0.16, 0.16), (0, 0, 0), tile="bone_seg")
        add_px_taper(bm_c, uv_c, [f0, f1, f2, f3], [0.108, 0.092, 0.066, 0.015], "bone_seg", sides=4)

    th0 = p_palm + Vector((-0.34, -0.24, 0.08))
    th1 = th0 + Vector((-0.40, -0.44, -0.26))
    th2 = th1 + Vector((-0.30, -0.26, -0.40))
    add_px_box(bm_c, uv_c, th0, (0.19, 0.19, 0.19), (0, 0, 0), tile="bronze_trim")
    add_px_taper(bm_c, uv_c, [th0, th1, th2], [0.112, 0.082, 0.016], "bone_seg", sides=4)

    obj_claw = finish_bm("Lich_ClawL", bm_c, mat)
    return [obj_up], [obj_lo], [obj_claw]


def build_r6_scale_dummy(mat):
    bm, uv = make_bm()
    s = 1.15
    cx, cy = 3.22, -2.55  # Clearly visible in open foreground beside lower-right tattered hem!
    add_px_box(bm, uv, (cx - 0.11 * s, cy, 0.20 * s), (0.18 * s, 0.18 * s, 0.40 * s), (0, 0, 0), "scale_dummy")
    add_px_box(bm, uv, (cx + 0.11 * s, cy, 0.20 * s), (0.18 * s, 0.18 * s, 0.40 * s), (0, 0, 0), "scale_dummy")
    add_px_box(bm, uv, (cx,            cy, 0.60 * s), (0.40 * s, 0.20 * s, 0.40 * s), (0, 0, 0), "scale_dummy")
    add_px_box(bm, uv, (cx - 0.29 * s, cy, 0.60 * s), (0.16 * s, 0.18 * s, 0.40 * s), (0, 0, 0), "scale_dummy")
    add_px_box(bm, uv, (cx + 0.29 * s, cy, 0.60 * s), (0.16 * s, 0.18 * s, 0.40 * s), (0, 0, 0), "scale_dummy")
    add_px_box(bm, uv, (cx,            cy, 0.91 * s), (0.22 * s, 0.22 * s, 0.22 * s), (0, 0, 0), "scale_dummy")
    return finish_bm("Preview_R6_ScaleDummy", bm, mat)


# ------------------------------------------------------------------
# 5. RIGGING & SINISTER NECROMANCER IDLE ANIMATION
# ------------------------------------------------------------------
def rig_lich(bone_groups):
    arm_data = bpy.data.armatures.new("UmbraLichBoss_Rig")
    arm_obj = bpy.data.objects.new("UmbraLichBoss_Rig", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    def add_bone(bname, parent_name, h, t):
        b = arm_data.edit_bones.new(bname)
        b.head = Vector(h); b.tail = Vector(t)
        if parent_name:
            b.parent = arm_data.edit_bones[parent_name]

    add_bone("root",       None,         (0.0,  0.00, 0.00), (0.0,  0.00, 1.50))
    add_bone("robe_lower", "root",       (0.0,  0.00, 0.00), (0.0,  0.00, 4.75))
    add_bone("torso",      "robe_lower", (0.0, -0.15, 4.85), (0.0, -0.25, 7.15))
    add_bone("head",       "torso",      (0.0, -0.34, 7.25), (0.0, -0.44, 8.35))
    add_bone("jaw",        "head",       (0.0, -0.46, 7.48), (0.0, -0.82, 7.02))
    add_bone("arm_R_up",   "torso",      (-1.58, -0.25, 6.45), (-2.35, -0.58, 5.45))
    add_bone("arm_R_lo",   "arm_R_up",   (-2.35, -0.58, 5.45), (-2.50, -1.68, 5.46))
    add_bone("arm_L_up",   "torso",      ( 1.58, -0.25, 6.45), ( 2.64, -0.34, 5.26))
    add_bone("arm_L_lo",   "arm_L_up",   ( 2.64, -0.34, 5.26), ( 3.16, -0.98, 4.32))
    add_bone("claw_L",     "arm_L_lo",   ( 3.16, -0.98, 4.32), ( 3.40, -1.24, 3.25))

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


def animate_lich_idle(arm_obj, n_frames=60):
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

        pb_robe = arm_obj.pose.bones["robe_lower"]
        pb_robe.rotation_euler = (math.radians(math.sin(ph) * 1.2), math.radians(math.cos(ph) * 1.0), 0)
        pb_robe.keyframe_insert("rotation_euler", frame=f)

        pb_t = arm_obj.pose.bones["torso"]
        pb_t.location = (0, 0, math.sin(ph) * 0.14)
        pb_t.rotation_euler = (math.radians(math.sin(ph) * 2.4), math.radians(math.cos(ph) * 1.6), math.radians(math.sin(ph) * 2.0))
        pb_t.keyframe_insert("location", frame=f); pb_t.keyframe_insert("rotation_euler", frame=f)

        pb_h = arm_obj.pose.bones["head"]
        pb_h.rotation_euler = (math.radians(-math.sin(ph - 0.3) * 3.8), math.radians(math.sin(ph) * 2.5), math.radians(math.cos(ph) * 5.2))
        pb_h.keyframe_insert("rotation_euler", frame=f)

        pb_j = arm_obj.pose.bones["jaw"]
        pb_j.rotation_euler = (math.radians(max(0.0, math.sin(ph - 0.3)) * 12.0), 0, 0)
        pb_j.keyframe_insert("rotation_euler", frame=f)

        pb_ru = arm_obj.pose.bones["arm_R_up"]
        pb_ru.rotation_euler = (math.radians(math.sin(ph - 0.2) * 2.5), math.radians(math.cos(ph) * 1.6), 0)
        pb_ru.keyframe_insert("rotation_euler", frame=f)

        pb_rl = arm_obj.pose.bones["arm_R_lo"]
        pb_rl.rotation_euler = (math.radians(-math.sin(ph - 0.2) * 3.2), math.radians(-math.cos(ph) * 2.0), 0)
        pb_rl.keyframe_insert("rotation_euler", frame=f)

        pb_lu = arm_obj.pose.bones["arm_L_up"]
        pb_lu.rotation_euler = (math.radians(-math.sin(ph - 0.3) * 4.5), math.radians(math.sin(ph) * 4.2), 0)
        pb_lu.keyframe_insert("rotation_euler", frame=f)

        pb_ll = arm_obj.pose.bones["arm_L_lo"]
        pb_ll.rotation_euler = (math.radians(math.sin(ph - 0.6) * 6.0), 0, math.radians(-math.cos(ph) * 4.0))
        pb_ll.keyframe_insert("rotation_euler", frame=f)

        pb_cl = arm_obj.pose.bones["claw_L"]
        pb_cl.rotation_euler = (math.radians(math.sin(ph - 0.9) * 11.0), math.radians(math.cos(ph - 0.5) * 6.0), 0)
        pb_cl.keyframe_insert("rotation_euler", frame=f)

    bpy.ops.object.mode_set(mode="OBJECT")


# ------------------------------------------------------------------
# 6. STUDIO LIGHTING & RENDERER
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
    bg.inputs[1].default_value = 0.78

    def add_sun(name, energy, rot_deg, color):
        ld = bpy.data.lights.new(name=name, type="SUN")
        ld.energy = energy; ld.color = color; ld.angle = math.radians(20.0)
        lo = bpy.data.objects.new(name=name, object_data=ld)
        bpy.context.collection.objects.link(lo)
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        return lo

    add_sun("KeySun",    2.30, (42, -18,  34), (1.00, 0.97, 1.00))
    add_sun("FrontFill", 1.50, (64,   8, -18), (0.96, 0.96, 1.00))
    add_sun("BackRim",   1.40, (46,  14, 162), (0.92, 0.84, 1.00))
    add_sun("SideFill",  0.90, (50,  24, -95), (0.88, 0.98, 1.00))

    for lname, loc, col, en in (
        ("SoulBounce",   (0.0, -1.95, 6.02), (0.68, 0.20, 1.00), 65.0),
        ("ScytheBounce", (-0.5, -2.55, 9.20), (0.20, 0.95, 0.90), 55.0),
    ):
        ld = bpy.data.lights.new(name=lname, type="POINT")
        ld.energy = en; ld.color = col; ld.shadow_soft_size = 0.90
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

    g_robe  = build_lower_robe_and_knees(mat)
    g_torso = build_torso_and_mantle(mat)
    g_head, g_jaw = build_head_and_jaw(mat)
    g_ru, g_rl = build_right_arm_and_scythe(mat)
    g_lu, g_ll, g_cl = build_left_arm_and_claw(mat)

    bone_groups = [
        (g_robe,  "robe_lower"),
        (g_torso, "torso"),
        (g_head,  "head"),
        (g_jaw,   "jaw"),
        (g_ru,    "arm_R_up"),
        (g_rl,    "arm_R_lo"),
        (g_lu,    "arm_L_up"),
        (g_ll,    "arm_L_lo"),
        (g_cl,    "claw_L"),
    ]
    arm_obj, all_meshes = rig_lich(bone_groups)
    animate_lich_idle(arm_obj, n_frames=60)

    dummy_obj = build_r6_scale_dummy(mat)
    cam = setup_studio(res=680)

    bpy.context.scene.frame_set(0)
    views = [
        ("view_front",      (  0.0, -26.5,  5.00), (-0.1,  0.0,  5.00), 66.0, False, 0.0),
        ("view_left_side",  ( 26.5,   0.4,  5.00), ( 0.0,  0.4,  5.00), 66.0, False, 0.0),
        ("view_back",       (  0.0,  26.5,  5.00), (-0.1,  0.2,  5.00), 66.0, False, 0.0),
        ("view_right_side", (-26.5,   0.4,  5.00), ( 0.0,  0.4,  5.00), 66.0, False, 0.0),
        ("view_top",        (  0.0,   0.3, 29.00), ( 0.0,  0.3,  4.50), 64.0, False, 0.0),
        ("view_hero_34",    ( 10.8, -24.5,  5.35), ( 0.1, -0.1,  4.95), 58.0, True,  0.0),
    ]
    for vname, cpos, ctgt, lens, show_d, roll in views:
        dummy_obj.hide_render = not show_d
        point_camera(cam, cpos, ctgt, lens=lens, roll_deg=roll)
        bpy.context.scene.render.filepath = os.path.join(REN_DIR, f"{vname}.png")
        bpy.ops.render.render(write_still=True)

    dummy_obj.hide_render = True
    point_camera(cam, (3.6, -12.2, 7.25), (-0.25, -0.45, 6.95), lens=65.0)
    bpy.context.scene.render.filepath = os.path.join(REN_DIR, "closeup_head_chest.png")
    bpy.ops.render.render(write_still=True)

    if render_idle:
        dummy_obj.hide_render = False
        bpy.context.scene.frame_set(0)
        bpy.context.scene.render.resolution_x = 1024
        bpy.context.scene.render.resolution_y = 1024
        point_camera(cam, (11.2, -25.4, 5.40), (0.1, -0.1, 4.95), lens=55.0)
        bpy.context.scene.render.filepath = os.path.join(OUT_DIR, "UmbraLich_Hero_HD.png")
        bpy.ops.render.render(write_still=True)

        bpy.context.scene.render.resolution_x = 560
        bpy.context.scene.render.resolution_y = 560
        for f in range(1, 61):
            bpy.context.scene.frame_set(f)
            bpy.context.scene.render.filepath = os.path.join(ANIM_DIR, f"idle_{f:03d}.png")
            bpy.ops.render.render(write_still=True)

    dummy_obj.hide_render = False
    point_camera(cam, (10.8, -24.5, 5.35), (0.1, -0.1, 4.95), lens=58.0)
    bpy.context.scene.frame_set(0)

    total_tris = sum(sum(max(1, len(p.vertices) - 2) for p in o.data.polygons) for o in all_meshes)
    print(f"UmbraLichBoss Iter2 (+1 Loot to Forge Pixel-Art) complete! Meshes={len(all_meshes)}, Total Tris={total_tris}")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "UmbraLichBoss.blend"))


if __name__ == "__main__":
    main()
