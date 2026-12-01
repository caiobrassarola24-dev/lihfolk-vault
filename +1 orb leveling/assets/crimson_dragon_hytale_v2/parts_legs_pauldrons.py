"""
Sculptor B: Wide Splayed Muscular Forelegs & Hindlegs (Clean Z-Bend & Lengthened Wheelbase),
Convex-Wrapped Seamless Gold-Scrollwork Pauldrons, Aligned Foot Fissures & Flush Toe Cuffs
for CrimsonDragon_Hytale V3 Round 3.

Coordinate System (Blender):
  Front = -Y, Back = +Y, Left = +X, Right = -X, Up = +Z, Ground = Z=0.0
All geometry uses closed watertight quad primitives (nm=0, ngons=0, A15=0, min_Z=0.0000).
"""
import os
import sys
import math
from mathutils import Vector, Euler

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import voxel_kit as vk


def _shield_pt(origin, u_ax, v_ax, w_ax, u, v, w):
    return origin + u_ax * u + v_ax * v + w_ax * w


def _brick_uv_sub_for_dim(fw, fh, tile_name):
    """Wrap vk._auto_brick_uv_sub cleanly so custom polygons match uniform brick texel density."""
    if tile_name not in vk._BRICK_TILES:
        return None
    nu = max(1, min(4, int(round(fw / 0.38))))
    nv = max(1, min(4, int(round(fh / 0.38))))
    if nu == 4 and nv == 4:
        return None
    su0, su1 = vk._BRICK_SPANS[nu]
    sv0, sv1 = vk._BRICK_SPANS[nv]
    return (su0, sv0, su1, sv1)


def _add_notched_shield_poly(
    bm, uv_layer, uv_reg, origin, u_ax, v_ax, w_ax,
    u_cols_top, u_cols_mid, u_cols_bot,
    v_top, v_mid, v_bot_outer, v_notch,
    w0, w1,
    outer_tile="pauldron_rune", inner_tile="crimson_plain", rim_tile="obsidian_purple",
    w1_col_offsets=None, w0_col_offsets=None,
    w1_bot_offset=0.0,
    uv_pad=0.06,
    brick_density_scale=False,
    wrap_fn=None,
):
    """
    Build the ENTIRE notched trapezoidal shield bay (or curved shoulder armor cuff)
    as ONE seamless 3x6 watertight quad mesh (zero internal seams, zero Z-fighting,
    nm=0, ngons=0). Supports convex wrap_fn(u, v) to hug rounded shoulder cuffs cleanly.
    """
    assert len(u_cols_top) == 6 and len(u_cols_mid) == 6 and len(u_cols_bot) == 6
    w1_off = w1_col_offsets or [0.0] * 6
    w0_off = w0_col_offsets or [0.0] * 6
    v_bots = [v_bot_outer, v_bot_outer, v_notch, v_notch, v_bot_outer, v_bot_outer]

    rows_uv = [
        [(u_cols_top[c], v_top) for c in range(6)],
        [(u_cols_mid[c], v_mid) for c in range(6)],
        [(u_cols_bot[c], v_bots[c]) for c in range(6)],
    ]

    p3 = lambda uu, vv, ww: _shield_pt(origin, u_ax, v_ax, w_ax, uu, vv, ww)
    v_back = []
    v_front = []
    for r_idx, row in enumerate(rows_uv):
        vb_row = []
        vf_row = []
        bot_off = w1_bot_offset if r_idx == 2 else 0.0
        for c_idx, (uu, vv) in enumerate(row):
            dw_wrap = wrap_fn(uu, vv) if wrap_fn is not None else 0.0
            vb_row.append(bm.verts.new(p3(uu, vv, w0 + w0_off[c_idx] + dw_wrap)))
            vf_row.append(bm.verts.new(p3(uu, vv, w1 + w1_off[c_idx] + bot_off + dw_wrap)))
        v_back.append(vb_row)
        v_front.append(vf_row)

    u_all = [pt[0] for row in rows_uv for pt in row]
    v_all = [pt[1] for row in rows_uv for pt in row]
    umin, umax = min(u_all), max(u_all)
    vmin, vmax = min(v_all), max(v_all)
    uspan = max(1e-4, umax - umin)
    vspan = max(1e-4, vmax - vmin)

    def map_uv_cap(face, uv_pts, tile_name):
        u0_t, v0_t, u1_t, v1_t = uv_reg[tile_name]
        du_t, dv_t = u1_t - u0_t, v1_t - v0_t
        for lp, (uu, vv) in zip(face.loops, uv_pts):
            un = (uu - umin) / uspan
            vn = (vv - vmin) / vspan
            if brick_density_scale and tile_name in vk._BRICK_TILES:
                sx = min(1.0, uspan / 1.52)
                sy = min(1.0, vspan / 1.52)
                su = 0.02 + un * sx * 0.96
                sv = 0.02 + vn * sy * 0.96
            else:
                su = uv_pad + un * (1.0 - 2.0 * uv_pad)
                sv = uv_pad + vn * (1.0 - 2.0 * uv_pad)
            lp[uv_layer].uv = (u0_t + du_t * su, v0_t + dv_t * sv)

    for r in range(2):
        for c in range(5):
            uv_quad = [
                rows_uv[r + 1][c],
                rows_uv[r + 1][c + 1],
                rows_uv[r][c + 1],
                rows_uv[r][c],
            ]
            ff = bm.faces.new([
                v_front[r + 1][c],
                v_front[r + 1][c + 1],
                v_front[r][c + 1],
                v_front[r][c],
            ])
            ff.smooth = False
            map_uv_cap(ff, uv_quad, outer_tile)

            fb = bm.faces.new([
                v_back[r][c],
                v_back[r][c + 1],
                v_back[r + 1][c + 1],
                v_back[r + 1][c],
            ])
            fb.smooth = False
            map_uv_cap(fb, list(reversed(uv_quad)), inner_tile)

    perim_idx = (
        [(2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (2, 5)]
        + [(1, 5), (0, 5), (0, 4), (0, 3), (0, 2), (0, 1), (0, 0), (1, 0)]
    )
    n_p = len(perim_idx)
    w_thick = max(0.08, w1 - w0)
    for k in range(n_p):
        r0, c0 = perim_idx[k]
        r1, c1 = perim_idx[(k + 1) % n_p]
        fside = bm.faces.new([
            v_back[r0][c0],
            v_back[r1][c1],
            v_front[r1][c1],
            v_front[r0][c0],
        ])
        fside.smooth = False
        edge_len = math.hypot(
            rows_uv[r1][c1][0] - rows_uv[r0][c0][0],
            rows_uv[r1][c1][1] - rows_uv[r0][c0][1],
        )
        vk.set_quad_uv(
            fside, uv_layer, uv_reg, rim_tile,
            uv_sub=_brick_uv_sub_for_dim(edge_len, w_thick, rim_tile),
        )


def _add_mitered_ribbon(
    bm, uv_layer, uv_reg, origin, u_ax, v_ax, w_ax,
    pts_uv, width, w0, w1, closed=False, tile="gold_trim", wrap_fn=None,
):
    """
    Watertight, cleanly mitered 3D extruded gold ribbon along a 2D polyline in (u, v).
    Follows optional convex wrap_fn(u, v) so metallic gold scrollwork seats flush onto
    the curved pauldron backing plate with zero seams.
    """
    n = len(pts_uv)
    assert n >= 2
    hw = width * 0.5
    p3 = lambda uu, vv, ww: _shield_pt(
        origin, u_ax, v_ax, w_ax, uu, vv, ww + (wrap_fn(uu, vv) if wrap_fn is not None else 0.0)
    )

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

    def make_ring(lu, lv, ru, rv):
        return [
            bm.verts.new(p3(ru, rv, w0)),
            bm.verts.new(p3(lu, lv, w0)),
            bm.verts.new(p3(lu, lv, w1)),
            bm.verts.new(p3(ru, rv, w1)),
        ]

    corner_rings = [make_ring(lu, lv, ru, rv) for (lu, lv), (ru, rv) in zip(left_pts, right_pts)]

    u0, v0, u1, v1 = uv_reg[tile]
    du_tile, dv_tile = u1 - u0, v1 - v0

    def set_ribbon_uv(face, u_a, u_b, v_a=0.06, v_b=0.94):
        uvs = [
            (u0 + du_tile * u_a, v0 + dv_tile * v_a),
            (u0 + du_tile * u_b, v0 + dv_tile * v_a),
            (u0 + du_tile * u_b, v0 + dv_tile * v_b),
            (u0 + du_tile * u_a, v0 + dv_tile * v_b),
        ]
        for lp, uvc in zip(face.loops, uvs):
            lp[uv_layer].uv = uvc

    seg_count = n if closed else (n - 1)
    target_step = max(width * 1.10, 0.065)

    for i in range(seg_count):
        j = (i + 1) % n
        seg_len = math.hypot(pts_uv[j][0] - pts_uv[i][0], pts_uv[j][1] - pts_uv[i][1])
        n_sub = max(1, int(round(seg_len / target_step)))

        seg_rings = [corner_rings[i]]
        lu0, lv0 = left_pts[i]
        lu1, lv1 = left_pts[j]
        ru0, rv0 = right_pts[i]
        ru1, rv1 = right_pts[j]
        for k in range(1, n_sub):
            t = k / float(n_sub)
            seg_rings.append(make_ring(
                lu0 + (lu1 - lu0) * t,
                lv0 + (lv1 - lv0) * t,
                ru0 + (ru1 - ru0) * t,
                rv0 + (rv1 - rv0) * t,
            ))
        seg_rings.append(corner_rings[j])

        for k in range(n_sub):
            r0 = seg_rings[k]
            r1 = seg_rings[k + 1]
            ua, ub = 0.14, 0.86

            ft = bm.faces.new([r0[3], r1[3], r1[2], r0[2]])
            ft.smooth = False
            set_ribbon_uv(ft, ua, ub, 0.10, 0.90)

            fb = bm.faces.new([r0[1], r1[1], r1[0], r0[0]])
            fb.smooth = False
            set_ribbon_uv(fb, ua, ub, 0.10, 0.90)

            fl = bm.faces.new([r0[2], r1[2], r1[1], r0[1]])
            fl.smooth = False
            set_ribbon_uv(fl, ua, ub, 0.06, 0.30)

            fr = bm.faces.new([r0[0], r1[0], r1[3], r0[3]])
            fr.smooth = False
            set_ribbon_uv(fr, ua, ub, 0.06, 0.30)

    if not closed:
        fc0 = bm.faces.new([corner_rings[0][0], corner_rings[0][3], corner_rings[0][2], corner_rings[0][1]])
        fc0.smooth = False
        set_ribbon_uv(fc0, 0.20, 0.80, 0.06, 0.30)
        fcn = bm.faces.new([corner_rings[-1][1], corner_rings[-1][2], corner_rings[-1][3], corner_rings[-1][0]])
        fcn.smooth = False
        set_ribbon_uv(fcn, 0.20, 0.80, 0.06, 0.30)


def _add_pauldron(bm, uv, uv_reg, s, p_sh):
    """
    Build flush convex-wrapped 3D gold-trimmed pauldron seated onto a cohesive sculpted
    crimson shoulder cuff (ZERO horizontal seam across purple backing plate, ZERO colliding
    protruding shoulder blocks!).
    """
    origin = p_sh + Vector((s * 0.44, 0.00, 0.14))
    rot = Euler((math.radians(-3.0), s * math.radians(-24.0), s * math.radians(-4.0)), "XYZ").to_matrix()
    u_ax = rot @ Vector((0.0, 1.0, 0.0))   # -u = front (-Y), +u = back (+Y)
    v_ax = rot @ Vector((0.0, 0.0, 1.0))   # +v = up (+Z)
    w_ax = rot @ Vector((s,   0.0, 0.0))   # +w = outward normal

    # Smooth convex shoulder-wrap function curving pauldron around shoulder dome
    def wrap_fn(uu, vv):
        return -0.11 * (uu * uu) - 0.05 * max(0.0, vv - 0.20)

    # 1. Cohesive Sculpted Crimson Shoulder Cuff Dome directly beneath the pauldron
    #    (wraps smoothly into upper arm with zero jutting square corners or colliding cubes!)
    _add_notched_shield_poly(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        u_cols_top=[-0.36, -0.20, -0.11, 0.11, 0.20, 0.36],
        u_cols_mid=[-0.88, -0.32, -0.17, 0.17, 0.32, 0.88],
        u_cols_bot=[-0.72, -0.28, -0.14, 0.14, 0.28, 0.72],
        v_top=0.68, v_mid=-0.16, v_bot_outer=-0.72, v_notch=-0.68,
        w0=-0.88, w1=-0.12,
        outer_tile="crimson_plain", inner_tile="crimson_plain", rim_tile="crimson_plain",
        w1_col_offsets=[-0.06, -0.02, 0.00, 0.00, -0.02, -0.06],
        w0_col_offsets=[ 0.06,  0.00, 0.00, 0.00,  0.00,  0.06],
        w1_bot_offset=-0.10,
        brick_density_scale=True,
        wrap_fn=wrap_fn,
    )

    # 2. Tier 1: Seamless Convex-Wrapped Dark-Purple Under-Mantle Rim
    _add_notched_shield_poly(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        u_cols_top=[-0.35, -0.20, -0.11, 0.11, 0.20, 0.35],
        u_cols_mid=[-0.92, -0.30, -0.16, 0.16, 0.30, 0.92],
        u_cols_bot=[-0.92, -0.25, -0.16, 0.16, 0.25, 0.92],
        v_top=0.74, v_mid=-0.14, v_bot_outer=-0.45, v_notch=-0.24,
        w0=-0.18, w1=0.015,
        outer_tile="obsidian_purple", inner_tile="obsidian_purple", rim_tile="obsidian_purple",
        brick_density_scale=True,
        wrap_fn=wrap_fn,
    )

    # 3. Tier 2: Single Unified Seamless Recessed Royal-Purple Shield Bay
    #    (NO stepped Tier 3 plateau -> ZERO horizontal seam across backing plate!)
    _add_notched_shield_poly(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        u_cols_top=[-0.29, -0.18, -0.10, 0.10, 0.18, 0.29],
        u_cols_mid=[-0.84, -0.28, -0.16, 0.16, 0.28, 0.84],
        u_cols_bot=[-0.84, -0.28, -0.17, 0.17, 0.28, 0.84],
        v_top=0.68, v_mid=-0.14, v_bot_outer=-0.40, v_notch=-0.18,
        w0=0.00, w1=0.065,
        outer_tile="pauldron_rune", inner_tile="obsidian_purple", rim_tile="obsidian_purple",
        uv_pad=0.07,
        wrap_fn=wrap_fn,
    )

    # 4. Crisp 3D Extruded Trapezoidal Metallic Gold Outer Frame (wrapped onto shield!)
    outer_loop = [
        (-0.27,  0.65),
        ( 0.27,  0.65),
        ( 0.80, -0.14),
        ( 0.80, -0.37),
        ( 0.28, -0.37),
        ( 0.18, -0.19),
        (-0.18, -0.19),
        (-0.28, -0.37),
        (-0.80, -0.37),
        (-0.80, -0.14),
    ]
    _add_mitered_ribbon(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        outer_loop, width=0.120, w0=0.04, w1=0.185, closed=True, tile="gold_trim", wrap_fn=wrap_fn,
    )

    # 5. Trapezoidal Upper Greek-Key Arch + Central Diamond Emblem + Crisp Bottom Spirals
    upper_arch = [
        (-0.14,  0.22),
        (-0.14,  0.12),
        (-0.33,  0.12),
        (-0.36,  0.23),
        (-0.19,  0.49),
        ( 0.19,  0.49),
        ( 0.36,  0.23),
        ( 0.33,  0.12),
        ( 0.14,  0.12),
        ( 0.14,  0.22),
    ]
    _add_mitered_ribbon(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        upper_arch, width=0.082, w0=0.05, w1=0.165, closed=False, tile="gold_trim", wrap_fn=wrap_fn,
    )
    _add_mitered_ribbon(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        [(0.0, 0.38), (0.075, 0.31), (0.0, 0.24), (-0.075, 0.31)],
        width=0.048, w0=0.05, w1=0.162, closed=True, tile="gold_trim", wrap_fn=wrap_fn,
    )
    _add_mitered_ribbon(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        [(-0.36, -0.01), (-0.64, -0.03), (-0.66, -0.26), (-0.42, -0.26), (-0.42, -0.14), (-0.52, -0.14)],
        width=0.070, w0=0.05, w1=0.162, closed=False, tile="gold_trim", wrap_fn=wrap_fn,
    )
    _add_mitered_ribbon(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        [(0.36, -0.01), (0.64, -0.03), (0.66, -0.26), (0.42, -0.26), (0.42, -0.14), (0.52, -0.14)],
        width=0.070, w0=0.05, w1=0.162, closed=False, tile="gold_trim", wrap_fn=wrap_fn,
    )


def _add_paw_toes(bm, uv, uv_reg, s, paw_cx, paw_cy, knuckle_dy, toe_specs, yaw_deg=8.0):
    """
    Build 3 wide splayed toes per foot in the paw's local rotated frame:
      - low recessed dark royal-purple inter-toe knuckle bar seated flush into the foot wall
      - thick flush sculpted crimson toe cuffs seated deep into the foot wall (ZERO side gaps!)
      - 3 stepped toasted-ivory claw_cream claws planted flat at exact Z=0.0000.
    """
    yaw_base = s * math.radians(yaw_deg)
    c_y, s_y = math.cos(yaw_base), math.sin(yaw_base)

    def paw_local(lx, ly):
        return (
            paw_cx + lx * c_y - ly * s_y,
            paw_cy + lx * s_y + ly * c_y,
        )

    # Recessed inter-toe shadow pad seated cleanly between toes & inside foot wall
    pad_span = abs(toe_specs[-1][0] - toe_specs[0][0]) + 0.14
    pad_cx, pad_cy = paw_local(0.0, knuckle_dy + 0.24)
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(pad_cx, pad_cy, 0.14),
        size=(pad_span, 0.34, 0.24),
        rot_euler=(0.0, 0.0, yaw_base),
        tile="obsidian_purple",
    )

    for dx_lat, cl_w, cl_len, cl_h, y_off, extra_yaw_deg in toe_specs:
        lx = s * dx_lat
        ly_kn = knuckle_dy + y_off
        toe_yaw = yaw_base + s * math.radians(extra_yaw_deg)

        # Flush dark royal-purple toe knuckle socket extending smoothly into foot wall
        kn_h = cl_h * 0.50
        kn_x, kn_y = paw_local(lx, ly_kn + 0.19)
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(kn_x, kn_y, kn_h * 0.50),
            size=(cl_w + 0.01, 0.36, kn_h),
            rot_euler=(0.0, 0.0, toe_yaw),
            tile="obsidian_purple",
        )

        # Thick crimson toe cuff seated flush onto knuckle & deep into foot wall (ZERO side gaps!)
        br_x, br_y = paw_local(lx, ly_kn + 0.25)
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(br_x, br_y, kn_h + 0.12),
            size=(cl_w + 0.05, 0.44, 0.30),
            rot_euler=(0.0, 0.0, toe_yaw),
            tile="crimson_plain",
        )

        # 2-tier stepped toasted-ivory wedge claw planted flat at exact Z=0.0000
        cl_x, cl_y = paw_local(lx, ly_kn)
        vk.add_stepped_claw(
            bm, uv, uv_reg,
            x=cl_x,
            y_base=cl_y,
            width=cl_w,
            length=cl_len,
            height=cl_h,
            tile="claw_cream",
            yaw_rad=toe_yaw,
        )


# ------------------------------------------------------------------
# 1. FORELEGS (Wide Bowed Lateral Splay, Flush Pauldrons, Aligned Foot Fissures)
# ------------------------------------------------------------------
def build_foreleg(side, mat, uv_reg):
    """Build left (+1) or right (-1) wide bowed muscular foreleg with flush wrapped pauldron."""
    bm, uv = vk.make_bm()
    s = float(side)
    spec = vk.SPEC["foreleg"]

    p_sh  = Vector((s * spec["sh"][0],  spec["sh"][1],  spec["sh"][2]))
    p_elb = Vector((s * spec["elb"][0], spec["elb"][1], spec["elb"][2]))
    p_wr  = Vector((s * spec["wr"][0],  spec["wr"][1],  spec["wr"][2]))
    p_paw = Vector((s * spec["paw"][0], spec["paw"][1], spec["paw"][2]))

    outer_box = "right" if s > 0 else "left"
    outer_limb = "left" if s > 0 else "right"
    inner_limb = "right" if s > 0 else "left"
    fwd_hint = Vector((0.0, -1.0, 0.0))

    # --- FLUSH CONVEX-WRAPPED GOLD-TRIMMED PAULDRON ---
    _add_pauldron(bm, uv, uv_reg, s, p_sh)

    # --- WIDE BOWED MUSCULAR UPPER ARM (tucked cleanly inside shoulder cuff) ---
    p_sh_arm = p_sh.lerp(p_elb, 0.36)
    arm_dir = (p_elb - p_sh_arm)
    vk.add_px_limb(
        bm, uv, uv_reg,
        p_sh_arm, p_elb, 0.96, 1.06, 1.38, 1.32,
        front_hint=fwd_hint,
        tile="crimson_plain",
        face_tiles={"back": "crimson_plain", outer_limb: "crimson_magma_b", inner_limb: "crimson_plain"},
        extend_a=0.04, extend_b=0.10,
    )
    vk.add_px_box_along(
        bm, uv, uv_reg,
        center=p_sh_arm.lerp(p_elb, 0.62) + Vector((s * 0.04, 0.02, -0.02)),
        fwd_vec=arm_dir,
        size_w_l_h=(1.22, 0.66, 1.14),
        up_hint=fwd_hint,
        tile="crimson_plain",
        face_tiles={outer_limb: "crimson_magma_c", "top": "crimson_magma"},
    )
    vk.add_px_box_along(
        bm, uv, uv_reg,
        center=p_sh_arm.lerp(p_elb, 0.86) + Vector((s * 0.10, 0.06, 0.02)),
        fwd_vec=arm_dir,
        size_w_l_h=(1.36, 0.66, 1.22),
        up_hint=fwd_hint,
        tile="crimson_plain",
        face_tiles={outer_limb: "crimson_magma_b"},
    )

    # --- THICK FLARED FOREARM GAUNTLET & ELBOW SPUR (elb -> wr) ---
    fa_dir = (p_wr - p_elb)
    vk.add_px_limb(
        bm, uv, uv_reg,
        p_elb, p_wr, 1.38, 1.28, 1.24, 0.98,
        front_hint=fwd_hint,
        tile="crimson_plain",
        face_tiles={"front": "crimson_plain", "back": "crimson_plain", outer_limb: "crimson_magma_d"},
        extend_a=0.12, extend_b=-0.16,
    )
    vk.add_px_box_along(
        bm, uv, uv_reg,
        center=p_elb + Vector((0.0, 0.34, -0.02)),
        fwd_vec=fa_dir,
        size_w_l_h=(1.04, 0.66, 0.60),
        up_hint=fwd_hint,
        tile="obsidian_purple",
        face_tiles={"bottom": "spine_purple"},
    )
    vk.add_dorsal_spike(
        bm, uv, uv_reg,
        base_pos=(p_elb.x, p_elb.y + 0.48, p_elb.z + 0.02),
        dir_vec=(0.0, 0.78, 0.62),
        width=0.50, depth=0.50, height=0.62,
        tile="spine_purple",
    )

    # Flared dark obsidian-purple forearm bracer sleeve (crimson flanks stay visible on sides!)
    vk.add_px_box_along(
        bm, uv, uv_reg,
        center=p_elb.lerp(p_wr, 0.28) + Vector((s * 0.04, -0.14, 0.02)),
        fwd_vec=fa_dir,
        size_w_l_h=(1.28, 0.90, 1.08),
        up_hint=fwd_hint,
        tile="obsidian_purple",
    )
    vk.add_px_box_along(
        bm, uv, uv_reg,
        center=p_elb.lerp(p_wr, 0.42) + Vector((s * 0.02, -0.34, 0.04)),
        fwd_vec=fa_dir,
        size_w_l_h=(0.72, 0.90, 0.60),
        up_hint=fwd_hint,
        tile="obsidian_purple",
        face_tiles={"top": "spine_purple"},
    )
    vk.add_px_box_along(
        bm, uv, uv_reg,
        center=p_elb.lerp(p_wr, 0.60) + Vector((s * 0.02, -0.20, 0.00)),
        fwd_vec=fa_dir,
        size_w_l_h=(1.08, 0.54, 0.92),
        up_hint=fwd_hint,
        tile="obsidian_purple",
    )

    # --- ALIGNED CONTINUOUS WRIST/FOOT FISSURE & WIDE SPLAYED FORE PAW ---
    yaw_fore_deg = 8.0
    yaw_fore = s * math.radians(yaw_fore_deg)
    wrist_top = max(1.26, p_wr.z + 0.18)
    wrist_bot = 0.56
    wrist_mid = 0.5 * (wrist_top + wrist_bot)
    wrist_h = wrist_top - wrist_bot

    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_wr.x, p_wr.y - 0.02, wrist_mid),
        size=(1.46, 0.98, wrist_h),
        rot_euler=(math.radians(-2.0), 0.0, yaw_fore),
        tile="crimson_plain",
        face_tiles={"front": "crimson_magma_e", outer_box: "crimson_plain"},
        face_opts={"front": {"uv_sub": (0.25, 0.50, 0.75, 0.95)}},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_wr.x, p_wr.y - 0.05, 0.58),
        size=(1.50, 0.92, 0.54),
        rot_euler=(0.0, 0.0, yaw_fore),
        tile="crimson_plain",
        face_tiles={"front": "crimson_magma_e", "back": "crimson_plain", outer_box: "crimson_plain"},
        face_opts={"front": {"uv_sub": (0.25, 0.18, 0.75, 0.50)}},
    )

    # --- WIDE SPLAYED FORE PAW & 3 STEPPED TOASTED-IVORY CLAWS AT Z=0.0000 ---
    paw_cx = p_paw.x
    paw_cy = p_paw.y
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(paw_cx - math.sin(yaw_fore) * 0.06, paw_cy + 0.06 * math.cos(yaw_fore), 0.29),
        size=(1.74, 0.86, 0.58),
        rot_euler=(0.0, 0.0, yaw_fore),
        tile="crimson_plain",
        face_tiles={"front": "crimson_magma_e", "bottom": "crimson_plain", outer_box: "crimson_plain"},
        face_opts={"front": {"uv_sub": (0.25, 0.04, 0.75, 0.18)}},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(paw_cx - math.sin(yaw_fore) * 0.44, paw_cy + 0.44 * math.cos(yaw_fore), 0.24),
        size=(1.62, 0.46, 0.48),
        rot_euler=(0.0, 0.0, yaw_fore),
        tile="crimson_plain",
        face_tiles={"back": "crimson_magma_c"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(paw_cx + math.sin(yaw_fore) * 0.02, paw_cy - 0.02 * math.cos(yaw_fore), 0.49),
        size=(1.42, 0.60, 0.24),
        rot_euler=(0.0, 0.0, yaw_fore),
        tile="crimson_plain",
        face_tiles={"front": "crimson_plain"},
    )

    fore_toes = [
        (-0.62, 0.44, 0.82, 0.48,  0.03, -5.0),
        ( 0.00, 0.46, 0.86, 0.50, -0.02,  0.0),
        ( 0.62, 0.44, 0.82, 0.48,  0.03,  6.0),
    ]
    _add_paw_toes(
        bm, uv, uv_reg, s,
        paw_cx=paw_cx,
        paw_cy=paw_cy,
        knuckle_dy=-0.48,
        toe_specs=fore_toes,
        yaw_deg=yaw_fore_deg,
    )

    tag = "foreleg_L" if side > 0 else "foreleg_R"
    return [vk.finish_bm(f"CrimsonDragon_{tag}", bm, mat)]


# ------------------------------------------------------------------
# 2. HINDLEGS (Wide Splayed Muscular Haunches, Clean Backward Z-Bend, Wide Paws)
# ------------------------------------------------------------------
def build_hindleg(side, mat, uv_reg):
    """Build left (+1) or right (-1) wide splayed muscular crimson-scaled hindleg."""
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
    fwd_hint = Vector((0.0, -1.0, 0.0))

    # --- WIDE HIP SOCKET & MUSCULAR SPLAYED THIGH HAUNCH (hip -> knee) ---
    thigh_dir = (p_knee - p_hip)
    vk.add_px_box_along(
        bm, uv, uv_reg,
        center=p_hip.lerp(p_knee, 0.14) + Vector((s * -0.04, 0.04, 0.04)),
        fwd_vec=thigh_dir,
        size_w_l_h=(1.36, 1.16, 1.40),
        up_hint=Vector((0.0, 1.0, 0.0)),
        tile="crimson_plain",
        face_tiles={"top": "crimson_magma_d", outer_limb: "crimson_magma", "bottom": "crimson_plain"},
    )
    vk.add_px_limb(
        bm, uv, uv_reg,
        p_hip, p_knee, 1.48, 1.66, 1.30, 1.40,
        front_hint=fwd_hint,
        tile="crimson_plain",
        face_tiles={"back": "crimson_plain", outer_limb: "crimson_magma_e"},
        extend_a=0.14, extend_b=0.12,
    )
    vk.add_px_box_along(
        bm, uv, uv_reg,
        center=p_hip.lerp(p_knee, 0.44) + Vector((s * 0.22, 0.14, 0.04)),
        fwd_vec=thigh_dir,
        size_w_l_h=(1.58, 1.56, 1.54),
        up_hint=Vector((0.0, 1.0, 0.0)),
        tile="crimson_plain",
        face_tiles={"top": "crimson_magma_c", outer_limb: "crimson_magma_b", "bottom": "crimson_plain"},
    )
    vk.add_px_box_along(
        bm, uv, uv_reg,
        center=p_hip.lerp(p_knee, 0.80) + Vector((s * 0.16, 0.04, 0.00)),
        fwd_vec=thigh_dir,
        size_w_l_h=(1.42, 1.00, 1.26),
        up_hint=Vector((0.0, 1.0, 0.0)),
        tile="crimson_plain",
        face_tiles={"top": "crimson_magma", outer_limb: "crimson_magma_c"},
    )

    # --- DARK ROYAL-PURPLE KNEE GUARD ---
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_knee.x, p_knee.y - 0.30, p_knee.z - 0.06),
        size=(1.16, 0.68, 0.76),
        rot_euler=(math.radians(-16.0), 0.0, 0.0),
        tile="obsidian_purple",
        face_tiles={"top": "spine_purple", "front": "spine_purple"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_knee.x, p_knee.y - 0.46, p_knee.z + 0.08),
        size=(0.76, 0.44, 0.42),
        rot_euler=(math.radians(-26.0), 0.0, 0.0),
        tile="spine_purple",
    )

    # --- CLEAN BACKWARD-SWEPT Z-BEND SHIN (knee -> hock) & COMPACT HOCK GUARD ---
    shin_dir = (p_hock - p_knee)
    vk.add_px_limb(
        bm, uv, uv_reg,
        p_knee, p_hock, 1.28, 1.34, 1.22, 1.16,
        front_hint=fwd_hint,
        tile="crimson_plain",
        face_tiles={"front": "crimson_magma_f", "back": "crimson_plain", outer_limb: "crimson_magma"},
        extend_a=0.10, extend_b=0.10,
    )
    vk.add_px_box_along(
        bm, uv, uv_reg,
        center=p_knee.lerp(p_hock, 0.56) + Vector((s * 0.06, 0.02, 0.00)),
        fwd_vec=shin_dir,
        size_w_l_h=(1.30, 1.12, 0.96),
        up_hint=fwd_hint,
        tile="crimson_plain",
        face_tiles={outer_limb: "crimson_magma", "bottom": "crimson_magma_d"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_hock.x, p_hock.y - 0.06, p_hock.z),
        size=(1.22, 0.86, 0.74),
        rot_euler=(math.radians(10.0), 0.0, 0.0),
        tile="crimson_plain",
        face_tiles={"back": "crimson_magma_d", outer_box: "crimson_magma_b"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_hock.x, p_hock.y + 0.24, p_hock.z + 0.04),
        size=(0.58, 0.44, 0.58),
        rot_euler=(math.radians(12.0), 0.0, 0.0),
        tile="obsidian_purple",
        face_tiles={"top": "spine_purple", "back": "obsidian_purple"},
    )
    vk.add_dorsal_spike(
        bm, uv, uv_reg,
        base_pos=(p_hock.x, p_hock.y + 0.36, p_hock.z + 0.08),
        dir_vec=(0.0, 0.84, 0.54),
        width=0.46, depth=0.48, height=0.60,
        tile="spine_purple",
    )

    # --- CLEAN CRIMSON ANKLE (hock -> ank) & WIDE SPLAYED HIND PAW AT Z=0.0000 ---
    yaw_hind_deg = 8.0
    yaw_hind = s * math.radians(yaw_hind_deg)

    vk.add_px_limb(
        bm, uv, uv_reg,
        p_hock, p_ank, 1.16, 0.98, 1.20, 0.94,
        front_hint=fwd_hint,
        tile="crimson_plain",
        face_tiles={outer_limb: "crimson_magma_d", "back": "crimson_plain"},
        extend_a=0.06, extend_b=0.02,
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_ank.x, p_ank.y - 0.06, 0.62),
        size=(1.28, 0.88, 0.54),
        rot_euler=(math.radians(-4.0), 0.0, yaw_hind),
        tile="crimson_plain",
        face_tiles={"front": "crimson_magma_e", outer_box: "crimson_plain", "back": "crimson_magma_c"},
        face_opts={"front": {"uv_sub": (0.25, 0.18, 0.75, 0.50)}},
    )

    paw_cx = p_paw.x
    paw_cy = p_paw.y
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(paw_cx - math.sin(yaw_hind) * 0.06, paw_cy + 0.06 * math.cos(yaw_hind), 0.28),
        size=(1.54, 0.82, 0.56),
        rot_euler=(0.0, 0.0, yaw_hind),
        tile="crimson_plain",
        face_tiles={"front": "crimson_magma_e", "bottom": "crimson_plain", outer_box: "crimson_plain"},
        face_opts={"front": {"uv_sub": (0.25, 0.04, 0.75, 0.18)}},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(paw_cx - math.sin(yaw_hind) * 0.42, paw_cy + 0.42 * math.cos(yaw_hind), 0.23),
        size=(1.42, 0.46, 0.46),
        rot_euler=(0.0, 0.0, yaw_hind),
        tile="crimson_plain",
        face_tiles={"back": "crimson_magma_c"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(paw_cx + math.sin(yaw_hind) * 0.02, paw_cy - 0.02 * math.cos(yaw_hind), 0.48),
        size=(1.26, 0.54, 0.24),
        rot_euler=(0.0, 0.0, yaw_hind),
        tile="crimson_plain",
        face_tiles={"front": "crimson_plain"},
    )

    hind_toes = [
        (-0.54, 0.39, 0.76, 0.46,  0.03, -5.0),
        ( 0.00, 0.41, 0.80, 0.48, -0.02,  0.0),
        ( 0.54, 0.39, 0.76, 0.46,  0.03,  6.0),
    ]
    _add_paw_toes(
        bm, uv, uv_reg, s,
        paw_cx=paw_cx,
        paw_cy=paw_cy,
        knuckle_dy=-0.46,
        toe_specs=hind_toes,
        yaw_deg=yaw_hind_deg,
    )

    tag = "hindleg_L" if side > 0 else "hindleg_R"
    return [vk.finish_bm(f"CrimsonDragon_{tag}", bm, mat)]
