"""
Sculptor B: Forelegs, Hindlegs, Stepped 3D Mitered Gold-Spiral Pauldrons &
2-Tier Stepped Voxel Claws for CrimsonDragon_Hytale V2 (R3).

Coordinate System (Blender):
  Front = -Y, Back = +Y, Left = +X, Right = -X, Up = +Z, Ground = Z=0.0
All geometry uses closed watertight quad primitives (nm=0, ngons=0, A15=0).
"""
import os
import sys
import math
import bmesh
from mathutils import Vector, Matrix, Euler

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import voxel_kit as vk


def _add_prism8(bm, uv_layer, uv_reg, verts_8, tile="obsidian_purple", face_tiles=None, face_opts=None):
    """Add a closed 8-vertex, 6-quad-face watertight hexahedron."""
    vs = [bm.verts.new(p) for p in verts_8]
    face_defs = [
        ("bottom", (3, 2, 1, 0)),
        ("top",    (7, 6, 5, 4)),
        ("front",  (0, 1, 5, 4)),
        ("back",   (2, 3, 7, 6)),
        ("right",  (1, 2, 6, 5)),
        ("left",   (3, 0, 4, 7)),
    ]
    ft = face_tiles or {}
    fo = face_opts or {}
    for fname, idxs in face_defs:
        f = bm.faces.new([vs[i] for i in idxs])
        f.smooth = False
        opts = fo.get(fname, {})
        vk.set_quad_uv(
            f, uv_layer, uv_reg, ft.get(fname, tile),
            flip_u=opts.get("flip_u", False),
            flip_v=opts.get("flip_v", False),
            rot90=opts.get("rot90", 0),
            uv_sub=opts.get("uv_sub", None),
        )


def _shield_pt(origin, u_ax, v_ax, w_ax, u, v, w):
    return origin + u_ax * u + v_ax * v + w_ax * w


def _add_shield_trap(
    bm, uv_layer, uv_reg, origin, u_ax, v_ax, w_ax,
    v0, v1, u0_a, u0_b, u1_a, u1_b, w0, w1,
    tile="obsidian_purple", face_tiles=None, face_opts=None,
):
    """Watertight trapezoidal shield slab in local (u, v, w) pauldron frame."""
    p = lambda uu, vv, ww: _shield_pt(origin, u_ax, v_ax, w_ax, uu, vv, ww)
    verts_8 = [
        p(u0_a, v0, w0),
        p(u0_b, v0, w0),
        p(u0_b, v0, w1),
        p(u0_a, v0, w1),
        p(u1_a, v1, w0),
        p(u1_b, v1, w0),
        p(u1_b, v1, w1),
        p(u1_a, v1, w1),
    ]
    vs = [bm.verts.new(pt) for pt in verts_8]
    face_defs = [
        ("inner",   (0, 1, 5, 4)),
        ("outer",   (2, 3, 7, 6)),
        ("rear_e",  (1, 2, 6, 5)),
        ("front_e", (3, 0, 4, 7)),
        ("top",     (7, 6, 5, 4)),
        ("bottom",  (3, 2, 1, 0)),
    ]
    ft = face_tiles or {}
    fo = face_opts or {}
    for fname, idxs in face_defs:
        f = bm.faces.new([vs[i] for i in idxs])
        f.smooth = False
        opts = fo.get(fname, {})
        vk.set_quad_uv(
            f, uv_layer, uv_reg, ft.get(fname, tile),
            flip_u=opts.get("flip_u", False),
            flip_v=opts.get("flip_v", False),
            rot90=opts.get("rot90", 0),
            uv_sub=opts.get("uv_sub", None),
        )


def _add_mitered_ribbon(
    bm, uv_layer, uv_reg, origin, u_ax, v_ax, w_ax,
    pts_uv, width, w0, w1, closed=False, tile="gold_trim",
):
    """
    Build a watertight, cleanly mitered 3D extruded ribbon along a 2D polyline in (u, v).
    Zero protruding beam ends, zero overlapping corner triangles!
    """
    n = len(pts_uv)
    assert n >= 2
    hw = width * 0.5
    p3 = lambda uu, vv, ww: _shield_pt(origin, u_ax, v_ax, w_ax, uu, vv, ww)

    def seg_normal(a, b):
        du, dv = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(du, dv) or 1.0
        return (-dv / ln, du / ln)

    left_pts = []
    right_pts = []
    for i in range(n):
        cur = pts_uv[i]
        if closed:
            prv = pts_uv[(i - 1) % n]
            nxt = pts_uv[(i + 1) % n]
            n0 = seg_normal(prv, cur)
            n1 = seg_normal(cur, nxt)
        else:
            if i == 0:
                n0 = n1 = seg_normal(cur, pts_uv[1])
            elif i == n - 1:
                n0 = n1 = seg_normal(pts_uv[-2], cur)
            else:
                n0 = seg_normal(pts_uv[i - 1], cur)
                n1 = seg_normal(cur, pts_uv[i + 1])

        mx, my = n0[0] + n1[0], n0[1] + n1[1]
        ml = math.hypot(mx, my)
        if ml < 1e-5:
            mx, my = n0
        else:
            mx, my = mx / ml, my / ml
        denom = max(0.45, mx * n0[0] + my * n0[1])
        scale = min(1.85, hw / denom)
        left_pts.append((cur[0] + mx * scale, cur[1] + my * scale))
        right_pts.append((cur[0] - mx * scale, cur[1] - my * scale))

    # Create 4 vertices per station: (r_bot, l_bot, l_top, r_top)
    rings = []
    for (lu, lv), (ru, rv) in zip(left_pts, right_pts):
        rings.append([
            bm.verts.new(p3(ru, rv, w0)),
            bm.verts.new(p3(lu, lv, w0)),
            bm.verts.new(p3(lu, lv, w1)),
            bm.verts.new(p3(ru, rv, w1)),
        ])

    u0, v0, u1, v1 = uv_reg[tile]
    du, dv = u1 - u0, v1 - v0

    def set_ribbon_uv(face, v_a=0.0, v_b=1.0):
        uvs = [
            (u0 + du * 0.10, v0 + dv * v_a),
            (u0 + du * 0.90, v0 + dv * v_a),
            (u0 + du * 0.90, v0 + dv * v_b),
            (u0 + du * 0.10, v0 + dv * v_b),
        ]
        for lp, uvc in zip(face.loops, uvs):
            lp[uv_layer].uv = uvc

    seg_count = n if closed else (n - 1)
    for i in range(seg_count):
        r0 = rings[i]
        r1 = rings[(i + 1) % n]
        # Top (outer gold face: bronze edge at v=0 & v=1, bright gold center at v=0.5)
        ft = bm.faces.new([r0[3], r1[3], r1[2], r0[2]])
        ft.smooth = False
        set_ribbon_uv(ft, 0.04, 0.96)
        # Bottom (inner face)
        fb = bm.faces.new([r0[1], r1[1], r1[0], r0[0]])
        fb.smooth = False
        set_ribbon_uv(fb, 0.04, 0.96)
        # Outer bevel sides (bronze shaded)
        fl = bm.faces.new([r0[2], r1[2], r1[1], r0[1]])
        fl.smooth = False
        set_ribbon_uv(fl, 0.02, 0.24)
        fr = bm.faces.new([r0[0], r1[0], r1[3], r0[3]])
        fr.smooth = False
        set_ribbon_uv(fr, 0.02, 0.24)

    if not closed:
        fc0 = bm.faces.new([rings[0][0], rings[0][3], rings[0][2], rings[0][1]])
        fc0.smooth = False
        set_ribbon_uv(fc0, 0.02, 0.30)
        fcn = bm.faces.new([rings[-1][1], rings[-1][2], rings[-1][3], rings[-1][0]])
        fcn.smooth = False
        set_ribbon_uv(fcn, 0.02, 0.30)


def _add_pauldron(bm, uv, uv_reg, s):
    """
    Build curved 3-tier stepped dark-purple pauldron wrapped snugly against shoulder,
    with cleanly mitered burnished metallic gold outer frame & curved inner scroll runes.
    """
    origin = Vector((s * 2.08, -2.68, 3.74))
    rot = Euler((math.radians(-6.0), s * math.radians(-48.0), s * math.radians(-14.0)), "XYZ").to_matrix()
    u_ax = rot @ Vector((0.0, 1.0, 0.0))   # -u = front (-Y), +u = back (+Y)
    v_ax = rot @ Vector((0.0, 0.0, 1.0))   # +v = up (+Z)
    w_ax = rot @ Vector((s,   0.0, 0.0))   # +w = outward normal

    # 1. Tier 1: Curved stepped dark-purple lower backing shell wrapping shoulder
    _add_shield_trap(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        v0=-0.42, v1=0.66, u0_a=-0.84, u0_b=0.82, u1_a=-0.38, u1_b=0.36,
        w0=-0.42, w1=-0.16,
        tile="obsidian_purple",
        face_tiles={"inner": "crimson_plain"},
    )
    _add_shield_trap(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        v0=-0.52, v1=-0.16, u0_a=-0.88, u0_b=-0.18, u1_a=-0.88, u1_b=-0.16,
        w0=-0.32, w1=-0.14,
        tile="obsidian_purple",
    )
    _add_shield_trap(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        v0=-0.48, v1=-0.16, u0_a=0.16, u0_b=0.86, u1_a=0.14, u1_b=0.84,
        w0=-0.32, w1=-0.14,
        tile="obsidian_purple",
    )

    # 2. Tier 2: Main recessed royal-purple shield plate
    _add_shield_trap(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        v0=-0.20, v1=0.73, u0_a=-0.90, u0_b=0.88, u1_a=-0.32, u1_b=0.30,
        w0=-0.18, w1=0.04,
        tile="obsidian_purple",
        face_tiles={"outer": "pauldron_rune", "top": "gold_trim"},
    )
    _add_shield_trap(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        v0=-0.46, v1=-0.16, u0_a=-0.86, u0_b=-0.18, u1_a=-0.90, u1_b=-0.16,
        w0=-0.18, w1=0.04,
        tile="obsidian_purple",
        face_tiles={"outer": "pauldron_rune"},
    )
    _add_shield_trap(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        v0=-0.44, v1=-0.16, u0_a=0.18, u0_b=0.84, u1_a=0.16, u1_b=0.88,
        w0=-0.18, w1=0.04,
        tile="obsidian_purple",
        face_tiles={"outer": "pauldron_rune"},
    )
    _add_shield_trap(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        v0=-0.28, v1=-0.14, u0_a=-0.24, u0_b=0.24, u1_a=-0.28, u1_b=0.28,
        w0=-0.18, w1=0.03,
        tile="obsidian_purple",
        face_tiles={"outer": "pauldron_rune"},
    )

    # 3. Tier 3: Raised central stepped plum-purple dome inside upper shield bay
    _add_shield_trap(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        v0=0.02, v1=0.48, u0_a=-0.42, u0_b=0.40, u1_a=-0.18, u1_b=0.16,
        w0=0.02, w1=0.09,
        tile="obsidian_purple",
        face_tiles={"outer": "pauldron_rune"},
    )

    # 4. Cleanly Mitered 3D Metallic Gold Outer Frame (ZERO protruding bar ends!)
    outer_loop = [
        (-0.28,  0.71),
        ( 0.26,  0.71),
        ( 0.58,  0.34),
        ( 0.84, -0.08),
        ( 0.81, -0.43),
        ( 0.24, -0.32),
        ( 0.16, -0.17),
        (-0.16, -0.17),
        (-0.24, -0.34),
        (-0.84, -0.46),
        (-0.86, -0.10),
        (-0.58,  0.34),
    ]
    _add_mitered_ribbon(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        outer_loop, width=0.135, w0=0.03, w1=0.185, closed=True, tile="gold_trim",
    )

    # 5. Curved Upper Scroll Arch + Central Diamond Emblem + Symmetric Open Bottom C-Spirals
    upper_arch = [
        (-0.20,  0.24),
        (-0.20,  0.14),
        (-0.36,  0.14),
        (-0.38,  0.26),
        (-0.22,  0.46),
        ( 0.00,  0.53),
        ( 0.22,  0.46),
        ( 0.38,  0.26),
        ( 0.36,  0.14),
        ( 0.20,  0.14),
        ( 0.20,  0.24),
    ]
    _add_mitered_ribbon(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        upper_arch, width=0.092, w0=0.06, w1=0.165, closed=False, tile="gold_trim",
    )
    # Central small gold diamond rune stud inside upper arch
    _add_mitered_ribbon(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        [(0.0, 0.36), (0.09, 0.28), (0.0, 0.20), (-0.09, 0.28)],
        width=0.055, w0=0.06, w1=0.160, closed=True, tile="gold_trim",
    )
    # Front bottom open curled spiral
    _add_mitered_ribbon(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        [(-0.42, -0.03), (-0.66, -0.08), (-0.66, -0.29), (-0.48, -0.27), (-0.48, -0.17)],
        width=0.084, w0=0.03, w1=0.155, closed=False, tile="gold_trim",
    )
    # Rear bottom open curled spiral
    _add_mitered_ribbon(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        [(0.42, -0.03), (0.64, -0.07), (0.64, -0.26), (0.47, -0.24), (0.47, -0.15)],
        width=0.084, w0=0.03, w1=0.155, closed=False, tile="gold_trim",
    )


def _add_paw_toes(bm, uv, uv_reg, s, paw_x_abs, knuckle_y, toe_specs, yaw_deg=-8.0):
    """
    Build 3 cleanly spaced toes per foot with:
      - symmetrical stepped dark royal-purple armored knuckle sockets (NO harsh black blocks!)
      - layered crimson toe scale bridges tucked cleanly inside paw width (NO outer ankle slab!)
      - 2-tier stepped toasted-ivory claws seated flat at Z=0.0, splayed subtly outward.
    """
    yaw = s * math.radians(yaw_deg)
    c_y, s_y = math.cos(yaw), math.sin(yaw)

    for dx, cl_w, cl_len, cl_h, y_off in toe_specs:
        # Rotate toe center slightly outward around paw center
        rx = dx * c_y - y_off * s_y
        ry = dx * s_y + y_off * c_y
        tx = s * paw_x_abs + rx
        ty_kn = knuckle_y + ry

        # Stepped crimson upper toe scale bridge (flush within knuckle collar, zero overhang!)
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(tx, ty_kn + 0.24, 0.44),
            size=(cl_w - 0.02, 0.48, 0.34),
            rot_euler=(math.radians(12), 0.0, yaw),
            tile="crimson_magma",
            face_tiles={"left": "crimson_plain", "right": "crimson_plain"},
        )
        # Symmetrical stepped dark royal-purple armored knuckle socket collar seated at Z=0.0
        kn_h = cl_h + 0.07
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(tx, ty_kn + 0.02, kn_h * 0.50),
            size=(cl_w + 0.05, 0.28, kn_h),
            rot_euler=(0.0, 0.0, yaw),
            tile="obsidian_purple",
            face_tiles={"top": "spine_purple"},
        )
        # 2-tier stepped toasted-ivory claw planted flat at Z=0.0
        claw_base_x = tx + s_y * 0.04
        claw_base_y = ty_kn - c_y * 0.04
        vk.add_stepped_claw(
            bm, uv, uv_reg,
            x=claw_base_x,
            y_base=claw_base_y,
            width=cl_w,
            length=cl_len,
            height=cl_h,
            tile="claw_cream",
            yaw_rad=yaw,
        )


# ------------------------------------------------------------------
# 1. FORELEGS (Tucked Shoulders, Muscular Limbs, Splayed Toes)
# ------------------------------------------------------------------
def build_foreleg(side, mat, uv_reg):
    """Build left (+1) or right (-1) muscular foreleg with wrapped mitered pauldron."""
    bm, uv = vk.make_bm()
    s = float(side)
    spec = vk.SPEC["foreleg"]

    p_sh  = Vector((s * spec["sh"][0],  spec["sh"][1],  spec["sh"][2]))
    p_elb = Vector((s * spec["elb"][0], spec["elb"][1], spec["elb"][2]))
    p_wr  = Vector((s * spec["wr"][0],  spec["wr"][1],  spec["wr"][2]))
    p_paw = Vector((s * spec["paw"][0], spec["paw"][1], spec["paw"][2]))

    outer_box = "right" if s > 0 else "left"
    inner_box = "left" if s > 0 else "right"
    outer_limb = "left" if s > 0 else "right"
    inner_limb = "right" if s > 0 else "left"

    # --- WRAPPED 3-TIER STEPPED GOLD-SPIRAL PAULDRON ---
    _add_pauldron(bm, uv, uv_reg, s)

    # --- SHOULDER SOCKET & TUCKED UPPER ARM (sh -> elb, tucked cleanly inside pauldron) ---
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 1.50, -2.66, 3.12),
        size=(0.76, 1.06, 1.12),
        tile="crimson_magma",
        face_tiles={"top": "obsidian_purple", inner_box: "crimson_plain"},
    )
    vk.add_px_limb(
        bm, uv, uv_reg,
        p_sh, p_elb, 0.90, 1.02, 1.04, 1.12,
        tile="crimson_magma_b",
        face_tiles={"back": "obsidian_purple", inner_limb: "crimson_plain"},
        extend_a=0.02, extend_b=0.14,
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 1.82, -2.64, 2.66),
        size=(0.68, 0.84, 0.72),
        rot_euler=(math.radians(14), s * math.radians(-4), 0.0),
        tile="crimson_magma_c",
        face_opts={outer_box: {"flip_u": (s < 0)}},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 1.98, -2.52, 2.26),
        size=(0.82, 0.92, 0.66),
        rot_euler=(math.radians(14), s * math.radians(-4), 0.0),
        tile="crimson_magma",
    )

    # --- ELBOW SPUR & FORWARD-ANGLED FOREARM GAUNTLET (elb -> wr) ---
    vk.add_px_limb(
        bm, uv, uv_reg,
        p_elb, p_wr, 1.04, 1.08, 1.04, 1.06,
        tile="crimson_magma_d",
        face_tiles={"front": "crimson_magma", "back": "obsidian_purple", outer_limb: "crimson_magma"},
        extend_a=0.14, extend_b=0.06,
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.08, -1.96, 2.18),
        size=(0.90, 0.68, 0.70),
        rot_euler=(math.radians(22), 0.0, 0.0),
        tile="obsidian_purple",
        face_tiles={"top": "spine_purple", "back": "spine_purple"},
    )
    vk.add_dorsal_spike(
        bm, uv, uv_reg,
        base_pos=(s * 2.08, -1.82, 2.34),
        dir_vec=(0.0, 0.72, 0.69),
        width=0.50, depth=0.50, height=0.62,
        tile="spine_purple",
    )
    # 3 Flush shingled dark-purple forearm bracer plates (tucked neatly inside leg silhouette!)
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.10, -2.56, 1.92),
        size=(1.08, 0.92, 0.56),
        rot_euler=(math.radians(24), 0.0, 0.0),
        tile="obsidian_purple",
    )
    for dx_f, dz_f, w_f, d_f, h_f, ry_f, rz_f in [
        (-0.28, 0.00, 0.40, 0.54, 0.82, -6.0, -6.0),
        ( 0.00, 0.08, 0.44, 0.60, 0.90,  0.0,  0.0),
        ( 0.28, -0.02, 0.40, 0.56, 0.80, 8.0,  8.0),
    ]:
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * (2.10 + dx_f), -2.86, 1.86 + dz_f),
            size=(w_f, d_f, h_f),
            rot_euler=(math.radians(24), s * math.radians(ry_f), s * math.radians(rz_f)),
            tile="obsidian_purple",
            face_tiles={"top": "spine_purple", "front": "spine_purple"},
        )

    # --- LOWER FOREARM MAGMA PLATES & CLEAN WRIST CUFF (flush, zero poking side edges!) ---
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.16, -2.96, 1.28),
        size=(1.06, 0.90, 0.72),
        rot_euler=(math.radians(16), 0.0, 0.0),
        tile="crimson_magma_e",
        face_tiles={"back": "obsidian_purple", outer_box: "crimson_magma_b"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.22, -3.06, 0.88),
        size=(1.12, 0.84, 0.54),
        rot_euler=(math.radians(10), 0.0, 0.0),
        tile="crimson_magma",
        face_tiles={"back": "obsidian_purple", "front": "crimson_magma_f"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.22, -2.68, 0.82),
        size=(1.12, 0.52, 0.48),
        tile="obsidian_purple",
    )

    # --- CLEAN INTEGRATED FORE PAW & SPACED 2-TIER CLAWS AT Z=0.0 ---
    yaw_fore = s * math.radians(-8.0)
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_paw.x, -3.16, 0.32),
        size=(1.44, 1.04, 0.64),
        rot_euler=(0.0, 0.0, yaw_fore),
        tile="crimson_magma",
        face_tiles={"bottom": "crimson_magma", "back": "obsidian_purple", outer_box: "crimson_magma_b"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_paw.x - math.sin(yaw_fore) * 0.52, -2.62, 0.25),
        size=(1.38, 0.42, 0.50),
        rot_euler=(0.0, 0.0, yaw_fore),
        tile="obsidian_purple",
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_paw.x + math.sin(yaw_fore) * 0.12, -3.28, 0.56),
        size=(1.18, 0.64, 0.34),
        rot_euler=(math.radians(12), 0.0, yaw_fore),
        tile="crimson_magma_c",
        face_tiles={"front": "crimson_magma"},
    )

    fore_toes = [
        (-0.56, 0.38, 0.68, 0.48,  0.04),
        ( 0.00, 0.42, 0.76, 0.54, -0.04),
        ( 0.56, 0.38, 0.68, 0.48,  0.04),
    ]
    _add_paw_toes(bm, uv, uv_reg, s, spec["paw"][0], knuckle_y=-3.76, toe_specs=fore_toes, yaw_deg=-8.0)

    tag = "foreleg_L" if side > 0 else "foreleg_R"
    return [vk.finish_bm(f"CrimsonDragon_{tag}", bm, mat)]


# ------------------------------------------------------------------
# 2. HINDLEGS (Muscular Back-Angled Thighs, Forward Shins, Splayed Paws)
# ------------------------------------------------------------------
def build_hindleg(side, mat, uv_reg):
    """Build left (+1) or right (-1) thick muscular digitigrade hindleg."""
    bm, uv = vk.make_bm()
    s = float(side)
    spec = vk.SPEC["hindleg"]

    p_hip  = Vector((s * spec["hip"][0],  spec["hip"][1],  spec["hip"][2]))
    p_knee = Vector((s * spec["knee"][0], spec["knee"][1], spec["knee"][2]))
    p_hock = Vector((s * spec["hock"][0], spec["hock"][1], spec["hock"][2]))
    p_ank  = Vector((s * spec["ank"][0],  spec["ank"][1],  spec["ank"][2]))
    p_paw  = Vector((s * spec["paw"][0],  spec["paw"][1],  spec["paw"][2]))

    outer_box = "right" if s > 0 else "left"
    outer_limb = "left" if s > 0 else "right"

    # --- HIP SOCKET & MUSCULAR BACK-ANGLED THIGH HAUNCH (hip -> knee) ---
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 1.44, 1.20, 2.66),
        size=(1.10, 1.48, 1.28),
        tile="crimson_magma",
        face_tiles={"top": "crimson_plain", "back": "crimson_magma_d"},
    )
    # Sculpted muscular upper thigh mass sweeping outward/backward
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 1.88, 1.26, 2.98),
        size=(1.04, 1.46, 0.74),
        rot_euler=(math.radians(-12), s * math.radians(-10), 0.0),
        tile="crimson_magma_b",
        face_tiles={"top": "crimson_plain"},
    )
    vk.add_px_limb(
        bm, uv, uv_reg,
        p_hip, p_knee, 1.22, 1.54, 1.12, 1.32,
        tile="crimson_magma",
        face_tiles={"back": "crimson_plain", outer_limb: "crimson_magma_e"},
        extend_a=0.14, extend_b=0.14,
    )
    # Rounded muscular outer thigh haunch (replaces flat vertical rectangular thigh board!)
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.04, 0.96, 2.40),
        size=(0.96, 1.38, 1.08),
        rot_euler=(math.radians(-26), s * math.radians(-8), s * math.radians(-6)),
        tile="crimson_magma_c",
        face_tiles={"top": "crimson_plain", outer_box: "crimson_magma"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.04, 0.72, 1.96),
        size=(0.94, 1.02, 0.70),
        rot_euler=(math.radians(-20), 0.0, 0.0),
        tile="crimson_magma_b",
    )

    # --- DARK ROYAL-PURPLE KNEE GUARD ---
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.00, 0.28, 1.82),
        size=(1.16, 0.80, 0.80),
        rot_euler=(math.radians(-16), 0.0, 0.0),
        tile="obsidian_purple",
        face_tiles={"top": "spine_purple", "front": "spine_purple"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.00, 0.14, 2.02),
        size=(0.78, 0.48, 0.44),
        rot_euler=(math.radians(-28), 0.0, 0.0),
        tile="spine_purple",
    )

    # --- THICK FORWARD-ANGLED SHIN (knee -> hock) & HOCK SPUR ---
    vk.add_px_limb(
        bm, uv, uv_reg,
        p_knee, p_hock, 1.12, 1.24, 1.06, 1.14,
        tile="crimson_magma_f",
        face_tiles={"front": "crimson_magma", "back": "obsidian_purple"},
        extend_a=0.10, extend_b=0.12,
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.04, 1.22, 1.40),
        size=(0.98, 0.96, 0.72),
        rot_euler=(math.radians(28), 0.0, 0.0),
        tile="crimson_magma",
        face_tiles={"back": "obsidian_purple"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.08, 1.96, 1.06),
        size=(1.08, 0.74, 0.68),
        rot_euler=(math.radians(12), 0.0, 0.0),
        tile="obsidian_purple",
        face_tiles={"top": "spine_purple", "back": "spine_purple"},
    )
    vk.add_dorsal_spike(
        bm, uv, uv_reg,
        base_pos=(s * 2.08, 2.18, 1.14),
        dir_vec=(0.0, 0.82, 0.57),
        width=0.50, depth=0.52, height=0.60,
        tile="spine_purple",
    )

    # --- THICK ANKLE CUFF (hock -> ank) & SPLAYED HIND PAW AT Z=0.0 ---
    vk.add_px_limb(
        bm, uv, uv_reg,
        p_hock, p_ank, 1.04, 1.08, 1.12, 1.10,
        tile="crimson_magma_d",
        face_tiles={"back": "obsidian_purple"},
        extend_a=0.10, extend_b=0.10,
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.08, 1.62, 0.66),
        size=(1.16, 0.70, 0.46),
        rot_euler=(math.radians(-12), 0.0, 0.0),
        tile="obsidian_purple",
    )

    yaw_hind = s * math.radians(-10.0)
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_paw.x, 1.38, 0.31),
        size=(1.36, 1.00, 0.62),
        rot_euler=(0.0, 0.0, yaw_hind),
        tile="crimson_magma",
        face_tiles={"bottom": "crimson_magma", "back": "obsidian_purple", outer_box: "crimson_magma_b"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_paw.x - math.sin(yaw_hind) * 0.50, 1.88, 0.24),
        size=(1.30, 0.42, 0.48),
        rot_euler=(0.0, 0.0, yaw_hind),
        tile="obsidian_purple",
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_paw.x + math.sin(yaw_hind) * 0.14, 1.22, 0.60),
        size=(1.24, 0.70, 0.36),
        rot_euler=(math.radians(16), 0.0, yaw_hind),
        tile="crimson_magma_e",
        face_tiles={"front": "crimson_magma"},
    )

    hind_toes = [
        (-0.50, 0.36, 0.62, 0.45,  0.04),
        ( 0.00, 0.40, 0.70, 0.50, -0.04),
        ( 0.50, 0.36, 0.62, 0.45,  0.04),
    ]
    _add_paw_toes(bm, uv, uv_reg, s, spec["paw"][0], knuckle_y=0.78, toe_specs=hind_toes, yaw_deg=-10.0)

    tag = "hindleg_L" if side > 0 else "hindleg_R"
    return [vk.finish_bm(f"CrimsonDragon_{tag}", bm, mat)]
