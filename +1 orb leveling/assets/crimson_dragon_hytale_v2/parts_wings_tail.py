"""
Sculptor C: Broad Horizontally-Flared Arched Crescent Bat-Wings (Uniform Voronoi UV Coverage
Across All 4 Bays + Thickened Finger Struts + Lit Upper Arm + Deep Concave Scallops)
& Low-Swooping S-Curve Tail + Wide Chunky 3-Pronged Obsidian Trident for CrimsonDragon_Hytale V3 R3.

Exports:
  - build_wing(side, mat, uv_reg) -> [CrimsonDragon_wing_L / CrimsonDragon_wing_R]
  - build_tail_segments(mat, uv_reg) -> [[CrimsonDragon_tail_1], [CrimsonDragon_tail_2], [CrimsonDragon_tail_3]]

All geometry uses closed watertight quad/tri primitives (nm=0, ngons=0, uv_oob=0, A15=0).
"""
import os
import sys
import math
from mathutils import Vector

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import voxel_kit as vk


def _add_segmented_wing_bone(
    bm, uv_layer, uv_reg, p0, p1, w0, d0, w1=None, d1=None,
    front_hint=Vector((0.0, 0.0, 1.0)),
    tiles=("crimson_plain",), face_tiles=None,
    extend_a=0.04, extend_b=0.04, max_seg_len=0.72,
):
    """
    Build a watertight tapered rectangular wing strut subdivided into <= 0.72 stud segments
    so crimson scale bricks stay crisp and square (~42 px/stud, ZERO stretched longitudinal lines).
    """
    p0, p1 = Vector(p0), Vector(p1)
    if w1 is None:
        w1 = w0
    if d1 is None:
        d1 = d0
    axis = p1 - p0
    if axis.length < 1e-5:
        return
    t = axis.normalized()
    a_p = p0 - t * extend_a
    b_p = p1 + t * extend_b
    total_len = (b_p - a_p).length

    fh = Vector(front_hint).normalized()
    if abs(t.dot(fh)) > 0.96:
        fh = Vector((1.0, 0.0, 0.0))
    right = t.cross(fh).normalized()
    front = right.cross(t).normalized()

    n_seg = max(1, int(math.ceil(total_len / max_seg_len)))
    seg_len = total_len / float(n_seg)

    def make_ring(c, w, d):
        hw, hd = w * 0.5, d * 0.5
        return [
            bm.verts.new(c - right * hw + front * hd),
            bm.verts.new(c + right * hw + front * hd),
            bm.verts.new(c + right * hw - front * hd),
            bm.verts.new(c - right * hw - front * hd),
        ]

    rings = []
    w_vals = []
    d_vals = []
    for k in range(n_seg + 1):
        u = k / float(n_seg)
        c = a_p.lerp(b_p, u)
        wk = w0 * (1.0 - u) + w1 * u
        dk = d0 * (1.0 - u) + d1 * u
        rings.append(make_ring(c, wk, dk))
        w_vals.append(wk)
        d_vals.append(dk)

    ft = face_tiles or {}

    def brick_sub_stagger(fw, fh_face, k_seg, f_idx):
        nu = max(1, min(4, int(round(fw / 0.38))))
        nv = max(1, min(4, int(round(fh_face / 0.38))))
        if nu == 4 and nv == 4:
            return None
        du = nu * 0.25
        dv = nv * 0.25
        max_u_steps = max(1, 5 - nu)
        max_v_steps = max(1, 5 - nv)
        su0 = 0.25 * ((k_seg + f_idx) % max_u_steps)
        sv0 = 0.25 * (k_seg % max_v_steps)
        return (su0, sv0, su0 + du, sv0 + dv)

    for k in range(n_seg):
        r0, r1 = rings[k], rings[k + 1]
        w_avg = 0.5 * (w_vals[k] + w_vals[k + 1])
        d_avg = 0.5 * (d_vals[k] + d_vals[k + 1])
        base_tile = tiles[k % len(tiles)]
        fdefs = [
            ("front", (0, 1, 1, 0), w_avg, seg_len),
            ("right", (1, 2, 2, 1), d_avg, seg_len),
            ("back",  (2, 3, 3, 2), w_avg, seg_len),
            ("left",  (3, 0, 0, 3), d_avg, seg_len),
        ]
        for f_idx, (fname, (i0, i1, j1, j0), fw, fh_face) in enumerate(fdefs):
            f = bm.faces.new([r0[i0], r0[i1], r1[j1], r1[j0]])
            f.smooth = False
            t_use = ft.get(fname, base_tile)
            uv_sub = brick_sub_stagger(fw, fh_face, k, f_idx) if t_use in vk._BRICK_TILES else None
            vk.set_quad_uv(f, uv_layer, uv_reg, t_use, uv_sub=uv_sub)

    f_bot = bm.faces.new([rings[0][3], rings[0][2], rings[0][1], rings[0][0]])
    f_bot.smooth = False
    t_bot = ft.get("bottom", tiles[0])
    vk.set_quad_uv(f_bot, uv_layer, uv_reg, t_bot, uv_sub=vk._auto_brick_uv_sub(w0, d0, t_bot))

    f_top = bm.faces.new([rings[-1][0], rings[-1][1], rings[-1][2], rings[-1][3]])
    f_top.smooth = False
    t_top = ft.get("top", tiles[-1])
    vk.set_quad_uv(f_top, uv_layer, uv_reg, t_top, uv_sub=vk._auto_brick_uv_sub(w1, d1, t_top))


def _build_welded_wing_membrane(
    bm, uv_layer, uv_reg, side,
    p_sh, p_elb, p_wr, p_o1, p_o2, p_otip,
    p_f1m, p_f1t, p_f2m, p_f2t, p_f3m, p_f3t, p_flank,
    thickness=0.090,
):
    """
    Build the ENTIRE 4-bay scalloped wing membrane as ONE single welded, watertight
    double-sided manifold sheet with flat-pattern geodesic UV layout so ALL 4 bays
    (including outermost Bay 1!) render crisp polygonal Voronoi cells & magma veins
    with zero UV collapse or stretched straight stripes.
    """
    s = float(side)

    def make_arc(pa, pb, pull_target, arch_rise, xy_scoop=(0.0, 0.0), n_interior=9):
        mid_dir = (pull_target - (pa + pb) * 0.5).normalized()
        scoop_v = Vector((s * xy_scoop[0], xy_scoop[1], 0.0))
        pts = []
        for i in range(1, n_interior + 1):
            t = i / float(n_interior + 1)
            lin = pa.lerp(pb, t)
            sin_t = math.sin(math.pi * t)
            pts.append(lin + mid_dir * (sin_t * arch_rise) + scoop_v * sin_t)
        return pts

    # Deep concave scalloped arcs pulling BOTH upward (+Z) AND forward-inward (-Y/-X) without crossing leading bone!
    s1 = make_arc(p_otip, p_f1t, p_f1m.lerp(p_o2, 0.42), arch_rise=1.28, xy_scoop=(-0.12, -0.55), n_interior=9)
    s2 = make_arc(p_f1t,  p_f2t, p_f1m.lerp(p_f2m, 0.50), arch_rise=1.35, xy_scoop=(-0.18, -1.05), n_interior=9)
    s3 = make_arc(p_f2t,  p_f3t, p_f2m.lerp(p_f3m, 0.50), arch_rise=1.22, xy_scoop=(-0.12, -0.95), n_interior=9)
    s4 = make_arc(p_f3t,  p_flank, p_elb.lerp(p_f3m, 0.45), arch_rise=1.02, xy_scoop=(-0.06, -0.55), n_interior=9)

    pts = [
        p_sh, p_elb, p_wr, p_o1, p_o2, p_otip,    # 0..5
        p_f1m, p_f1t, p_f2m, p_f2t, p_f3m, p_f3t, # 6..11
        p_flank,                                   # 12
    ]
    A, B, C, D, E, F, M1, T1, M2, T2, M3, T3, K = range(13)

    off_s1 = len(pts); pts.extend(s1)
    off_s2 = len(pts); pts.extend(s2)
    off_s3 = len(pts); pts.extend(s3)
    off_s4 = len(pts); pts.extend(s4)

    S1 = [off_s1 + i for i in range(9)]
    S2 = [off_s2 + i for i in range(9)]
    S3 = [off_s3 + i for i in range(9)]
    S4 = [off_s4 + i for i in range(9)]

    tris = []
    # Bay 4 (Inner shoulder/elbow bay: A-B-C-M3-T3-S4-K)
    tris.append((A, B, K))
    tris.append((B, C, M3))
    tris.append((B, M3, S4[4]))
    seq4 = [T3] + S4[:5]
    for i in range(len(seq4) - 1):
        tris.append((M3, seq4[i], seq4[i + 1]))
    seq4b = S4[4:] + [K]
    for i in range(len(seq4b) - 1):
        tris.append((B, seq4b[i], seq4b[i + 1]))

    # Bay 3 (C-M2-T2-S3-T3-M3)
    tris.append((C, M2, M3))
    tris.append((M3, M2, S3[4]))
    seq3a = [T2] + S3[:5]
    for i in range(len(seq3a) - 1):
        tris.append((M2, seq3a[i], seq3a[i + 1]))
    seq3b = S3[4:] + [T3]
    for i in range(len(seq3b) - 1):
        tris.append((M3, seq3b[i], seq3b[i + 1]))

    # Bay 2 (C-M1-T1-S2-T2-M2)
    tris.append((C, M1, M2))
    tris.append((M2, M1, S2[4]))
    seq2a = [T1] + S2[:5]
    for i in range(len(seq2a) - 1):
        tris.append((M1, seq2a[i], seq2a[i + 1]))
    seq2b = S2[4:] + [T2]
    for i in range(len(seq2b) - 1):
        tris.append((M2, seq2b[i], seq2b[i + 1]))

    # Bay 1 (Outer crescent bay: C-D-E-F-S1-T1-M1)
    tris.append((C, D, M1))
    tris.append((D, E, M1))
    tris.append((M1, E, S1[4]))
    seq1a = [F] + S1[:5]
    for i in range(len(seq1a) - 1):
        tris.append((E, seq1a[i], seq1a[i + 1]))
    seq1b = S1[4:] + [T1]
    for i in range(len(seq1b) - 1):
        tris.append((M1, seq1b[i], seq1b[i + 1]))

    # Smoothly average per-vertex normals aligned with the horizontal-dome canopy normal
    dome_hint = Vector((s * 0.10, 0.36, 0.92)).normalized()
    v_norms = [Vector((0.0, 0.0, 0.0)) for _ in pts]
    for ia, ib, ic in tris:
        fn = (pts[ib] - pts[ia]).cross(pts[ic] - pts[ia])
        if fn.length > 1e-8:
            fn.normalize()
            if fn.dot(dome_hint) < 0.0:
                fn = -fn
            v_norms[ia] += fn
            v_norms[ib] += fn
            v_norms[ic] += fn
    for i in range(len(v_norms)):
        if v_norms[i].length < 1e-8:
            v_norms[i] = dome_hint.copy()
        v_norms[i].normalize()

    oriented_tris = []
    for ia, ib, ic in tris:
        fn = (pts[ib] - pts[ia]).cross(pts[ic] - pts[ia])
        avg_n = v_norms[ia] + v_norms[ib] + v_norms[ic]
        if fn.dot(avg_n) >= 0.0:
            oriented_tris.append((ia, ib, ic))
        else:
            oriented_tris.append((ia, ic, ib))

    # Flat-pattern unfolded UV layout preserving proportional 3D area across ALL 4 bays
    # (guarantees outermost Bay 1 C-D-E-F-T1-M1 covers ~35% of wing_membrane cleanly!)
    anchor_uv2d = {
        A:  (0.05, 0.48),
        K:  (0.08, 0.09),
        B:  (0.20, 0.72),
        C:  (0.38, 0.93),
        M3: (0.31, 0.56),
        T3: (0.28, 0.22),
        M2: (0.48, 0.62),
        T2: (0.46, 0.16),
        M1: (0.64, 0.66),
        T1: (0.69, 0.12),
        D:  (0.62, 0.92),
        E:  (0.84, 0.78),
        F:  (0.95, 0.18),
    }

    uv2d = [None] * len(pts)
    for k_idx, xy in anchor_uv2d.items():
        uv2d[k_idx] = xy

    def interp_arc_uv(idx_list, idx_a, idx_b, pull_xy, lift=0.14):
        ax, ay = anchor_uv2d[idx_a]
        bx, by = anchor_uv2d[idx_b]
        mx, my = 0.5 * (ax + bx), 0.5 * (ay + by)
        dx, dy = pull_xy[0] - mx, pull_xy[1] - my
        ln = math.hypot(dx, dy) or 1.0
        dx, dy = dx / ln, dy / ln
        n_i = len(idx_list)
        for j, vid in enumerate(idx_list):
            t = (j + 1) / float(n_i + 1)
            arch = math.sin(math.pi * t) * lift
            uv2d[vid] = (
                ax + (bx - ax) * t + dx * arch,
                ay + (by - ay) * t + dy * arch,
            )

    interp_arc_uv(S1, F,  T1, anchor_uv2d[M1], lift=0.15)
    interp_arc_uv(S2, T1, T2, anchor_uv2d[M2], lift=0.16)
    interp_arc_uv(S3, T2, T3, anchor_uv2d[M3], lift=0.14)
    interp_arc_uv(S4, T3, K,  anchor_uv2d[B],  lift=0.13)

    u0, v0, u1, v1 = uv_reg["wing_membrane"]
    du, dv = u1 - u0, v1 - v0
    disk_uvs = [
        (u0 + du * max(0.02, min(0.98, ux)), v0 + dv * max(0.02, min(0.98, vy)))
        for ux, vy in uv2d
    ]

    ht = thickness * 0.5
    vf = [bm.verts.new(p + n * ht) for p, n in zip(pts, v_norms)]
    vb = [bm.verts.new(p - n * ht) for p, n in zip(pts, v_norms)]

    for ia, ib, ic in oriented_tris:
        ff = bm.faces.new([vf[ia], vf[ib], vf[ic]])
        ff.smooth = False
        for lp, idx in zip(ff.loops, (ia, ib, ic)):
            lp[uv_layer].uv = disk_uvs[idx]

        fb = bm.faces.new([vb[ia], vb[ic], vb[ib]])
        fb.smooth = False
        for lp, idx in zip(fb.loops, (ia, ic, ib)):
            lp[uv_layer].uv = disk_uvs[idx]

    perim = [A, B, C, D, E, F] + S1 + [T1] + S2 + [T2] + S3 + [T3] + S4 + [K]
    scallop_set = set()
    scallop_chain = [F] + S1 + [T1] + S2 + [T2] + S3 + [T3] + S4 + [K]
    for i in range(len(scallop_chain) - 1):
        scallop_set.add((scallop_chain[i], scallop_chain[i + 1]))

    n_perim = len(perim)
    for i in range(n_perim):
        p_a = perim[i]
        p_b = perim[(i + 1) % n_perim]
        frim = bm.faces.new([vf[p_a], vb[p_a], vb[p_b], vf[p_b]])
        frim.smooth = False
        tile = "obsidian_purple" if (p_a, p_b) in scallop_set else "crimson_plain"
        vk.set_quad_uv(frim, uv_layer, uv_reg, tile)


# ----------------------------------------------------------------------
# 1. BROAD ARCHED CRESCENT BAT-WINGS (V3 R3)
# ----------------------------------------------------------------------
def build_wing(side, mat, uv_reg):
    bm, uv = vk.make_bm()
    s = float(side)
    w = vk.SPEC["wing"]

    def pt(key):
        x, y, z = w[key]
        return Vector((s * x, y, z))

    p_sh    = pt("sh")
    p_elb   = pt("elb")
    p_wr    = pt("wr")
    p_o1    = pt("o1")
    p_o2    = pt("o2")
    p_otip  = pt("otip")
    p_f1m   = pt("f1m")
    p_f1t   = pt("f1t")
    p_f2m   = pt("f2m")
    p_f2t   = pt("f2t")
    p_f3m   = pt("f3m")
    p_f3t   = pt("f3t")
    p_flank = pt("flank")

    def add_bone(pa, pb, wa, wb, tiles=("crimson_plain",), face_tiles=None,
                 extend_a=0.04, extend_b=0.04, front_hint=Vector((0.0, 0.0, 1.0))):
        _add_segmented_wing_bone(
            bm, uv, uv_reg, pa, pb, wa, wa * 0.92, wb, wb * 0.92,
            front_hint=front_hint,
            tiles=tiles, face_tiles=face_tiles,
            extend_a=extend_a, extend_b=extend_b, max_seg_len=0.72,
        )

    def add_cuff(center, fwd_dir, w_l_h, tile="crimson_plain", face_tiles=None):
        vk.add_px_box_along(
            bm, uv, uv_reg, center, fwd_dir, w_l_h,
            up_hint=Vector((0.0, 0.0, 1.0)), tile=tile, face_tiles=face_tiles,
        )

    # --- Recessed Shoulder Joint & Lit Upper Wing Arm (sh -> elb -> wr) ---
    # front_hint=(0,-1,0) aligns broad scale faces forward/outward so sh->elb catches light cleanly!
    add_cuff(
        p_sh, p_elb - p_sh, (0.64, 0.58, 0.58),
        tile="crimson_plain", face_tiles={"top": "obsidian_purple"},
    )
    add_bone(
        p_sh, p_elb, 0.58, 0.52,
        tiles=("crimson_plain", "crimson_magma", "crimson_plain"),
        extend_a=0.16, extend_b=0.06,
        front_hint=Vector((0.0, -1.0, 0.0)),
    )

    t_elb = (p_elb - p_sh).normalized() + (p_wr - p_elb).normalized()
    add_cuff(
        p_elb, t_elb, (0.62, 0.58, 0.56),
        tile="crimson_plain", face_tiles={"bottom": "obsidian_purple", "back": "obsidian_purple"},
    )
    add_bone(
        p_elb, p_wr, 0.54, 0.48,
        tiles=("crimson_plain", "crimson_magma_b", "crimson_plain"),
        extend_a=0.06, extend_b=0.05,
        front_hint=Vector((0.0, -1.0, 0.0)),
    )

    # --- Sleek 2-Tier Stepped Purple/Crimson Wrist Plate + Upward Claw Spike ---
    t_wr = ((p_wr - p_elb).normalized() + (p_o1 - p_wr).normalized()).normalized()
    add_cuff(
        p_wr, t_wr, (0.64, 0.72, 0.50),
        tile="crimson_plain", face_tiles={"top": "obsidian_purple", "back": "obsidian_purple"},
    )
    add_cuff(
        p_wr + Vector((s * -0.04, -0.10, 0.12)), t_wr, (0.50, 0.52, 0.36),
        tile="crimson_plain", face_tiles={"top": "obsidian_purple", "front": "obsidian_purple"},
    )
    add_cuff(
        p_wr + Vector((s * -0.02, -0.04, 0.28)), t_wr, (0.46, 0.56, 0.24),
        tile="obsidian_purple", face_tiles={"top": "spine_purple", "front": "spine_purple"},
    )
    wr_x, wr_y, wr_z = w["wr"]
    vk.add_px_taper(
        bm, uv, uv_reg,
        [
            p_wr + Vector((s * -0.04, -0.10, 0.14)),
            p_wr + Vector((s * -0.06, -0.18, 0.22)),
            Vector((s * (wr_x - 0.10), wr_y - 0.22, wr_z + 0.22)),
        ],
        [(0.16, 0.18), (0.10, 0.12), (0.030, 0.034)],
        tile="spine_purple", sides=4, up_hint=Vector((0.0, -1.0, 0.0)),
    )

    # --- Broad Arched Crescent Leading Wing Edge (wr -> o1 -> o2 -> otip) ---
    add_bone(
        p_wr, p_o1, 0.48, 0.42,
        tiles=("crimson_plain", "crimson_plain", "crimson_magma_c", "crimson_plain"),
        extend_a=0.05, extend_b=0.05,
    )
    add_cuff(
        p_o1, (p_o1 - p_wr).normalized() + (p_o2 - p_o1).normalized(),
        (0.52, 0.54, 0.48), tile="crimson_plain",
        face_tiles={"top": "obsidian_purple", "back": "obsidian_purple"},
    )
    add_bone(
        p_o1, p_o2, 0.42, 0.34,
        tiles=("crimson_plain", "crimson_magma", "crimson_plain"),
        extend_a=0.05, extend_b=0.05,
    )
    add_cuff(
        p_o2, (p_o2 - p_o1).normalized() + (p_otip - p_o2).normalized(),
        (0.46, 0.48, 0.42), tile="crimson_plain",
        face_tiles={"top": "obsidian_purple", "back": "obsidian_purple"},
    )
    add_bone(
        p_o2, p_otip, 0.34, 0.24,
        tiles=("crimson_plain",),
        extend_a=0.05, extend_b=0.04,
    )

    # Bold dark-purple outer wingtip claw cap & downward spur (~85% drape)
    t_otip = (p_otip - p_o2).normalized()
    add_cuff(
        p_otip, t_otip, (0.36, 0.38, 0.34),
        tile="obsidian_purple", face_tiles={"top": "spine_purple", "front": "spine_purple"},
    )
    vk.add_px_taper(
        bm, uv, uv_reg,
        [
            p_otip,
            p_otip + Vector((s * 0.03, 0.12, -0.26)),
            p_otip + Vector((s * 0.05, 0.20, -0.52)),
        ],
        [(0.18, 0.19), (0.11, 0.12), (0.032, 0.035)],
        tile="spine_purple", sides=4, up_hint=Vector((0.0, -1.0, 0.0)),
    )

    # --- Thickened Segmented Interior Finger Struts (f1, f2, f3) + Dark-Purple Armored Joints & Spurs ---
    fingers = [
        (p_f1m, p_f1t, 0.44, 0.36, 0.28, (s * 0.04, 0.14, -0.46)),
        (p_f2m, p_f2t, 0.42, 0.34, 0.26, (s * 0.02, 0.14, -0.42)),
        (p_f3m, p_f3t, 0.38, 0.30, 0.24, (0.0,      0.12, -0.36)),
    ]
    for mid_p, tip_p, w_top, w_mid, w_tip, spur_off in fingers:
        add_bone(
            p_wr, mid_p, w_top, w_mid,
            tiles=("crimson_plain", "crimson_plain", "crimson_magma_d", "crimson_plain"),
            extend_a=0.03, extend_b=0.04,
        )
        t_fm = ((mid_p - p_wr).normalized() + (tip_p - mid_p).normalized()).normalized()
        # Chunky dark-purple armored finger knuckle cuff
        add_cuff(
            mid_p, t_fm, (w_mid + 0.10, w_mid + 0.14, w_mid + 0.10),
            tile="obsidian_purple", face_tiles={"top": "spine_purple", "back": "spine_purple"},
        )
        add_bone(
            mid_p, tip_p, w_mid, w_tip,
            tiles=("crimson_plain", "crimson_magma_c", "crimson_plain"),
            extend_a=0.04, extend_b=0.03,
        )
        # Bold dark-purple finger claw cap & spur
        add_cuff(
            tip_p, (tip_p - mid_p).normalized(), (w_tip + 0.11, w_tip + 0.14, w_tip + 0.11),
            tile="obsidian_purple", face_tiles={"top": "spine_purple", "front": "spine_purple"},
        )
        vk.add_px_taper(
            bm, uv, uv_reg,
            [tip_p, tip_p + Vector(spur_off) * 0.50, tip_p + Vector(spur_off)],
            [(w_tip * 0.80, w_tip * 0.84), (w_tip * 0.50, w_tip * 0.52), (0.032, 0.036)],
            tile="spine_purple", sides=4, up_hint=Vector((0.0, -1.0, 0.0)),
        )

    # --- SINGLE WELDED SEAMLESS WATERTIGHT WING MEMBRANE ---
    _build_welded_wing_membrane(
        bm, uv, uv_reg, side,
        p_sh, p_elb, p_wr, p_o1, p_o2, p_otip,
        p_f1m, p_f1t, p_f2m, p_f2t, p_f3m, p_f3t, p_flank,
        thickness=0.090,
    )

    tag = "wing_L" if side > 0 else "wing_R"
    return [vk.finish_bm(f"CrimsonDragon_{tag}", bm, mat)]


# ----------------------------------------------------------------------
# 2. LOW-SWOOPING S-CURVE TAIL + CLEAN SCALES + WIDE CHUNKY 3-PRONGED TRIDENT
# ----------------------------------------------------------------------
_RING_UV_PATTERN = [
    ("crimson_plain",   0, False),
    ("crimson_magma",   0, False),
    ("crimson_plain",   1, True),
    ("crimson_magma_c", 0, False),
    ("crimson_plain",   2, True),
    ("crimson_magma_b", 1, False),
    ("crimson_plain",   3, False),
    ("crimson_magma_d", 1, True),
    ("crimson_plain",   2, False),
    ("crimson_magma_f", 3, True),
    ("crimson_plain",   0, False),
    ("crimson_magma",   2, True),
    ("crimson_plain",   1, False),
    ("crimson_magma_b", 3, False),
]


def _apply_tail_ring_uvs(bm, uv_layer, uv_reg, face_start_idx, tile_name, rot90=0, flip_u=False, va=1.0, vb=0.0):
    """Apply uniform-texel crimson scale bricks on lateral faces & continuous scute slice on underside."""
    bm.faces.ensure_lookup_table()
    v_lo, v_hi = min(va, vb), max(va, vb)
    for f in bm.faces[face_start_idx:]:
        if abs(f.normal.x) > 0.65:
            vk.set_quad_uv(f, uv_layer, uv_reg, tile_name, flip_u=flip_u, rot90=rot90, uv_sub=(0.0, 0.0, 0.75, 0.75))
        elif f.normal.z < -0.55:
            vk.set_quad_uv(f, uv_layer, uv_reg, "tail_under", flip_v=True, uv_sub=(0.0, v_lo, 1.0, v_hi))


def _add_faceted_blade_curve(
    bm, uv_layer, uv_reg, stations,
    mirror_x=False,
    top_tile="obsidian_purple", edge_tile="obsidian_purple", bot_tile="obsidian_purple",
    cap_tile="obsidian_purple",
):
    """
    Build a watertight, tangent-aligned 6-sided faceted voxel blade along curved 3D stations:
      (center_xyz, hw_lat, z_top, z_eup, z_elow, z_bot)
    Maps crisp square stone texels continuously along each segment without horizontal UV streaking
    and keeps bottom facet bevel angles gentle so ZERO facets crush to pitch-black.
    If mirror_x=True, mirrors the exact +X geometry across X=0 (guarantees A15=0.000000).
    """
    n_st = len(stations)
    centers = [Vector(st[0]) for st in stations]
    up_ax = Vector((0.0, 0.0, 1.0))

    rings = []
    for i, st in enumerate(stations):
        c = centers[i]
        _, hw, z_top, z_eup, z_elow, z_bot = st
        if i == 0:
            tang = centers[1] - c
        elif i == n_st - 1:
            tang = c - centers[-2]
        else:
            tang = centers[i + 1] - centers[i - 1]
        if tang.length < 1e-6:
            tang = Vector((0.0, 1.0, 0.0))
        else:
            tang.normalize()
        side_xy = Vector((tang.y, -tang.x, 0.0))
        if side_xy.length < 1e-5:
            side_xy = Vector((1.0, 0.0, 0.0))
        else:
            side_xy.normalize()

        pts_local = [
            c + up_ax * z_top,                      # 0: top ridge
            c - side_xy * hw + up_ax * z_eup,       # 1: upper-outer/right
            c - side_xy * hw + up_ax * z_elow,      # 2: lower-outer/right
            c + up_ax * z_bot,                      # 3: bottom keel
            c + side_xy * hw + up_ax * z_elow,      # 4: lower-inner/left
            c + side_xy * hw + up_ax * z_eup,       # 5: upper-inner/left
        ]
        if mirror_x:
            pts_local = [Vector((-p.x, p.y, p.z)) for p in pts_local]
        rings.append([bm.verts.new(p) for p in pts_local])

    side_specs = [
        (0, 1, top_tile),
        (1, 2, edge_tile),
        (2, 3, bot_tile),
        (3, 4, bot_tile),
        (4, 5, edge_tile),
        (5, 0, top_tile),
    ]
    for i in range(n_st - 1):
        r0, r1 = rings[i], rings[i + 1]
        seg_len = max(0.15, (centers[i + 1] - centers[i]).length)
        hw_avg = 0.5 * (stations[i][1] + stations[i + 1][1])
        # Aspect-matched square stone brick sub-window (ZERO horizontal UV streaking!)
        du = max(0.25, min(0.75, round(hw_avg / 0.36) * 0.25))
        dv = max(0.25, min(0.75, round(seg_len / 0.42) * 0.25))
        u_off = 0.25 * (i % 2)
        v_off = 0.25 * (i % 2)
        if u_off + du > 1.0:
            u_off = 1.0 - du
        if v_off + dv > 1.0:
            v_off = 1.0 - dv

        for f_idx, (s_a, s_b, t_use) in enumerate(side_specs):
            verts_q = [r0[s_a], r0[s_b], r1[s_b], r1[s_a]]
            if mirror_x:
                verts_q = [r0[s_b], r0[s_a], r1[s_a], r1[s_b]]
            f = bm.faces.new(verts_q)
            f.smooth = False
            vk.set_quad_uv(
                f, uv_layer, uv_reg, t_use,
                rot90=(f_idx % 4),
                uv_sub=(u_off, v_off, u_off + du, v_off + dv),
            )

    r_start = rings[0]
    start_quads = (
        [r_start[0], r_start[5], r_start[4], r_start[3]],
        [r_start[0], r_start[3], r_start[2], r_start[1]],
    )
    for quad in start_quads:
        fc = bm.faces.new(list(reversed(quad)) if mirror_x else quad)
        fc.smooth = False
        vk.set_quad_uv(fc, uv_layer, uv_reg, cap_tile, uv_sub=(0.12, 0.12, 0.62, 0.62))

    r_end = rings[-1]
    end_quads = (
        [r_end[0], r_end[1], r_end[2], r_end[3]],
        [r_end[0], r_end[3], r_end[4], r_end[5]],
    )
    for quad in end_quads:
        fc = bm.faces.new(list(reversed(quad)) if mirror_x else quad)
        fc.smooth = False
        vk.set_quad_uv(fc, uv_layer, uv_reg, top_tile, uv_sub=(0.25, 0.25, 0.50, 0.50))


def build_tail_segments(mat, uv_reg):
    out_groups = []
    segs = vk.SPEC["tail"]
    global_idx = 0

    # Smooth S-curve Hermite slopes (dz/dy): drops low behind hind legs while keeping safe Idle ground clearance
    knot_slopes = [-0.52, -0.08, 0.16, 0.30]
    under_spans = [(1.00, 0.64), (0.64, 0.32), (0.32, 0.04)]

    for idx_seg, (tag, p0, p1, w0, d0, w1, d1, n_sp, has_trident) in enumerate(segs):
        bm, uv = vk.make_bm()
        p0v, p1v = Vector(p0), Vector(p1)
        dy_seg = p1v.y - p0v.y
        m_a = knot_slopes[idx_seg] * dy_seg
        m_b = knot_slopes[idx_seg + 1] * dy_seg

        def curve_pt(t):
            tc = max(0.0, min(1.0, t))
            t2 = tc * tc
            t3 = t2 * tc
            h00 = 2.0 * t3 - 3.0 * t2 + 1.0
            h10 = t3 - 2.0 * t2 + tc
            h01 = -2.0 * t3 + 3.0 * t2
            h11 = t3 - t2
            z_herm = h00 * p0v.z + h10 * m_a + h01 * p1v.z + h11 * m_b
            if t < 0.0:
                z_herm = p0v.z + m_a * t
            elif t > 1.0:
                z_herm = p1v.z + m_b * (t - 1.0)
            y_val = p0v.y + dy_seg * t
            return Vector((0.0, y_val, z_herm))

        def curve_tang(t):
            tc = max(0.0, min(1.0, t))
            t2 = tc * tc
            dh00 = 6.0 * t2 - 6.0 * tc
            dh10 = 3.0 * t2 - 4.0 * tc + 1.0
            dh01 = -6.0 * t2 + 6.0 * tc
            dh11 = 3.0 * t2 - 2.0 * tc
            dz = dh00 * p0v.z + dh10 * m_a + dh01 * p1v.z + dh11 * m_b
            return Vector((0.0, dy_seg, dz)).normalized()

        def width_depth_at(t):
            tc = max(0.0, min(1.0, t))
            w_val = w0 * (1.0 - tc) + w1 * tc
            d_val = d0 * (1.0 - tc) + d1 * tc
            if idx_seg == 0:
                swell = 1.0 + 0.10 * ((1.0 - tc) ** 1.6)
                w_val *= swell
                d_val *= swell
            return w_val, d_val

        # Joint socket plug tucked cleanly inside pelvis / prior segment
        t0_tang = curve_tang(0.0)
        p0_pitch = math.atan2(t0_tang.z, t0_tang.y)
        w_sock, d_sock = width_depth_at(0.0)
        sock_scale = 0.96 if idx_seg == 0 else 0.92
        vk.add_px_box(
            bm, uv, uv_reg,
            center=p0v - t0_tang * (0.14 if idx_seg == 0 else 0.08),
            size=(w_sock * sock_scale, 0.62, d_sock * sock_scale),
            rot_euler=(p0_pitch, 0.0, 0.0),
            tile="crimson_plain",
            face_tiles={"top": "obsidian_purple", "bottom": "tail_under"},
        )

        # Inner continuous core following the S-curve
        core_w0, core_d0 = width_depth_at(0.0)
        vk.add_px_limb(
            bm, uv, uv_reg, p0v, p1v,
            core_w0 * 0.88, core_d0 * 0.88, w1 * 0.82, d1 * 0.82,
            front_hint=Vector((0.0, 0.0, -1.0)),
            tile="crimson_plain",
            face_tiles={"front": "crimson_plain", "back": "obsidian_purple"},
            extend_a=0.14, extend_b=0.04 if has_trident else 0.10,
        )

        u_v0, u_v1 = under_spans[idx_seg]
        for k in range(n_sp):
            ta = k / float(n_sp)
            tb = (k + (0.98 if (has_trident and k == n_sp - 1) else 1.04)) / float(n_sp)
            tm = (k + 0.50) / float(n_sp)

            pa = curve_pt(ta)
            pb = curve_pt(min(1.00, tb))
            pm = curve_pt(tm)
            tang_m = curve_tang(tm)
            up_m = Vector((0.0, -tang_m.z, tang_m.y)).normalized()
            pitch_m = math.atan2(tang_m.z, tang_m.y)

            wa, da = width_depth_at(ta)
            wb, db = width_depth_at(min(1.0, tb))
            wm, dm = width_depth_at(tm)

            rtile, rrot, rflip = _RING_UV_PATTERN[global_idx % len(_RING_UV_PATTERN)]
            va_ring = u_v0 + (u_v1 - u_v0) * (k / float(n_sp))
            vb_ring = u_v0 + (u_v1 - u_v0) * ((k + 1) / float(n_sp))

            ring_fstart = len(bm.faces)
            vk.add_px_limb(
                bm, uv, uv_reg, pa, pb,
                wa * 1.03, da * 1.03, wb * 0.98, db * 0.98,
                front_hint=Vector((0.0, 0.0, -1.0)),
                tile=rtile,
                face_tiles={"front": "tail_under", "back": "obsidian_purple"},
                extend_a=0.0, extend_b=0.0,
            )
            _apply_tail_ring_uvs(
                bm, uv, uv_reg, ring_fstart, rtile,
                rot90=rrot, flip_u=rflip,
                va=va_ring, vb=vb_ring,
            )

            # Local-tangent-aligned chamfered obsidian-purple dorsal saddle ridge
            ring_len = (pb - pa).length
            vk.add_px_box(
                bm, uv, uv_reg,
                center=pm + up_m * (dm * 0.46),
                size=(wm * 0.46, ring_len * 1.08, max(0.18, dm * 0.24)),
                rot_euler=(pitch_m - math.radians(4), 0.0, 0.0),
                tile="obsidian_purple",
                face_tiles={"top": "spine_purple"},
            )

            # Swept-back dark obsidian dorsal fin tapering smoothly toward trident
            sp_w = 0.54 - global_idx * 0.022
            sp_d = 0.86 - global_idx * 0.026
            sp_h = 0.98 - global_idx * 0.042
            sp_dir = (tang_m * 0.74 + up_m * 0.67).normalized()
            sp_base = pm + up_m * (dm * 0.42)
            vk.add_dorsal_spike(
                bm, uv, uv_reg, sp_base, sp_dir,
                width=sp_w, depth=sp_d, height=sp_h, tile="spine_purple",
            )
            global_idx += 1

        # --- WIDE CHUNKY BEVELED 3D THREE-PRONGED OBSIDIAN TRIDENT ---
        # Prominent protruding central spearhead + wide sharp curved outer blades,
        # crisp square stone texels (ZERO horizontal UV streaking, ZERO pitch-black facets!)
        if has_trident:
            fwd_t = curve_tang(1.0)
            pitch_t = math.atan2(fwd_t.z, fwd_t.y)
            by = p1v.y
            bz = p1v.z

            # 1. Stepped crimson collar cuff -> solid obsidian-purple faceted trident hub + vertical dorsal/ventral keel
            vk.add_px_box(
                bm, uv, uv_reg,
                center=(0.0, by - 0.04, bz - 0.01),
                size=(0.82, 0.42, 0.74),
                rot_euler=(pitch_t, 0.0, 0.0),
                tile="crimson_plain",
                face_tiles={"top": "obsidian_purple", "bottom": "crimson_plain"},
            )

            socket_stations = [
                ((0.0, by + 0.04, bz + 0.02), 0.46, 0.42, 0.18, -0.16, -0.36),
                ((0.0, by + 0.34, bz + 0.08), 0.50, 0.46, 0.20, -0.18, -0.38),
                ((0.0, by + 0.66, bz + 0.14), 0.38, 0.36, 0.16, -0.14, -0.30),
            ]
            _add_faceted_blade_curve(
                bm, uv, uv_reg, socket_stations,
                mirror_x=False,
                top_tile="spine_purple", edge_tile="obsidian_purple", bot_tile="obsidian_purple",
                cap_tile="obsidian_purple",
            )
            # Chunky dorsal & ventral collar fins so Side silhouette shows bold 3D trident depth
            vk.add_dorsal_spike(
                bm, uv, uv_reg,
                base_pos=(0.0, by + 0.16, bz + 0.28),
                dir_vec=(0.0, 0.76, 0.65),
                width=0.38, depth=0.56, height=0.66, tile="spine_purple",
            )
            vk.add_dorsal_spike(
                bm, uv, uv_reg,
                base_pos=(0.0, by + 0.18, bz - 0.24),
                dir_vec=(0.0, 0.72, -0.69),
                width=0.34, depth=0.48, height=0.62, tile="obsidian_purple",
            )

            # 2. Prominent protruding central beveled spearhead (extends ~2.58 studs past tail_3 end!)
            spear_stations = [
                ((0.0, by + 0.42, bz + 0.10), 0.28,  0.24,  0.09, -0.09, -0.20),
                ((0.0, by + 1.12, bz + 0.18), 0.56,  0.34,  0.12, -0.12, -0.26),
                ((0.0, by + 1.88, bz + 0.26), 0.34,  0.22,  0.08, -0.08, -0.16),
                ((0.0, by + 2.58, bz + 0.34), 0.024, 0.024, 0.008, -0.008, -0.020),
            ]
            _add_faceted_blade_curve(
                bm, uv, uv_reg, spear_stations,
                mirror_x=False,
                top_tile="spine_purple", edge_tile="obsidian_purple", bot_tile="obsidian_purple",
                cap_tile="obsidian_purple",
            )

            # 3. TWO WIDE CURVED OUTER TRIDENT BLADES tapering to sharp swept-back points
            crescent_stations = [
                ((0.36, by + 0.10, bz + 0.04), 0.34, 0.28, 0.10, -0.08, -0.20),
                ((1.28, by + 0.34, bz + 0.14), 0.42, 0.32, 0.11, -0.09, -0.22),
                ((2.08, by + 0.80, bz + 0.32), 0.38, 0.30, 0.11, -0.09, -0.22),
                ((2.04, by + 1.26, bz + 0.54), 0.26, 0.22, 0.09, -0.07, -0.16),
                ((1.84, by + 1.66, bz + 0.80), 0.024, 0.024, 0.008, -0.008, -0.020),
            ]
            for mirror_flag in (False, True):
                _add_faceted_blade_curve(
                    bm, uv, uv_reg, crescent_stations,
                    mirror_x=mirror_flag,
                    top_tile="spine_purple", edge_tile="obsidian_purple", bot_tile="obsidian_purple",
                    cap_tile="obsidian_purple",
                )

        out_groups.append([vk.finish_bm(f"CrimsonDragon_{tag}", bm, mat)])

    return out_groups
