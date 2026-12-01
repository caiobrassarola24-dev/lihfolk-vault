"""
Sculptor C: Broad Swept Bat-Wings (Welded Seamless Membrane + Tapered Bones)
& Low-Swooping S-Curve Tail + Wide 3-Prong Halberd Trident for CrimsonDragon_Hytale V2 (R3).

Exports:
  - build_wing(side, mat, uv_reg) -> [CrimsonDragon_wing_L / CrimsonDragon_wing_R]
  - build_tail_segments(mat, uv_reg) -> [[CrimsonDragon_tail_1], [CrimsonDragon_tail_2], [CrimsonDragon_tail_3]]

All geometry uses closed watertight quad/tri primitives (nm=0, ngons=0, A15=0).
"""
import os
import sys
import math
from mathutils import Vector

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import voxel_kit as vk


def _build_welded_wing_membrane(
    bm, uv_layer, uv_reg, side,
    p_sh, p_elb, p_wr, p_o1, p_o2, p_otip,
    p_f1m, p_f1t, p_f2m, p_f2t, p_f3m, p_f3t, p_flank,
    thickness=0.085,
):
    """
    Build the ENTIRE 4-bay scalloped wing membrane as ONE single welded, watertight
    double-sided manifold sheet (zero gaps, zero z-fighting, 1:1 isotropic Voronoi UVs).
    """
    s = float(side)

    def make_arc(pa, pb, pull_target, arch_rise, n_interior=9):
        mid_dir = (pull_target - (pa + pb) * 0.5).normalized()
        pts = []
        for i in range(1, n_interior + 1):
            t = i / float(n_interior + 1)
            lin = pa.lerp(pb, t)
            arch = math.sin(math.pi * t) * arch_rise
            pts.append(lin + mid_dir * arch)
        return pts

    # 9 interior points along each of the 4 concave crescent scallops
    s1 = make_arc(p_otip, p_f1t, p_f1m.lerp(p_o2, 0.45), arch_rise=1.60, n_interior=9)
    s2 = make_arc(p_f1t,  p_f2t, p_f1m.lerp(p_f2m, 0.50), arch_rise=1.55, n_interior=9)
    s3 = make_arc(p_f2t,  p_f3t, p_f2m.lerp(p_f3m, 0.50), arch_rise=1.48, n_interior=9)
    s4 = make_arc(p_f3t,  p_flank, p_elb.lerp(p_f3m, 0.40), arch_rise=1.35, n_interior=9)

    # Indexed disk vertices (0..12 structural + s1..s4)
    pts = [
        p_sh, p_elb, p_wr, p_o1, p_o2, p_otip,   # 0..5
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

    # Triangulation of the single continuous topological disk (winding consistent across all bays)
    tris = []
    # Shoulder / Elbow inner bay
    tris.append((A, B, K))
    tris.append((B, C, M3))

    # Bay 4 (T3 -> S4 -> K, hub B & M3)
    tris.append((B, M3, S4[4]))
    seq4 = [T3] + S4[:5]
    for i in range(len(seq4) - 1):
        tris.append((M3, seq4[i], seq4[i + 1]))
    seq4b = S4[4:] + [K]
    for i in range(len(seq4b) - 1):
        tris.append((B, seq4b[i], seq4b[i + 1]))

    # Bay 3 (T2 -> S3 -> T3, hub M2 & M3)
    tris.append((C, M2, M3))
    tris.append((M3, M2, S3[4]))
    seq3a = [T2] + S3[:5]
    for i in range(len(seq3a) - 1):
        tris.append((M2, seq3a[i], seq3a[i + 1]))
    seq3b = S3[4:] + [T3]
    for i in range(len(seq3b) - 1):
        tris.append((M3, seq3b[i], seq3b[i + 1]))

    # Bay 2 (T1 -> S2 -> T2, hub M1 & M2)
    tris.append((C, M1, M2))
    tris.append((M2, M1, S2[4]))
    seq2a = [T1] + S2[:5]
    for i in range(len(seq2a) - 1):
        tris.append((M1, seq2a[i], seq2a[i + 1]))
    seq2b = S2[4:] + [T2]
    for i in range(len(seq2b) - 1):
        tris.append((M2, seq2b[i], seq2b[i + 1]))

    # Bay 1 (F -> S1 -> T1, hub E & M1)
    tris.append((C, D, M1))
    tris.append((D, E, M1))
    tris.append((M1, E, S1[4]))
    seq1a = [F] + S1[:5]
    for i in range(len(seq1a) - 1):
        tris.append((E, seq1a[i], seq1a[i + 1]))
    seq1b = S1[4:] + [T1]
    for i in range(len(seq1b) - 1):
        tris.append((M1, seq1b[i], seq1b[i + 1]))

    # Smoothly average per-vertex normal so offset never cracks or flips
    v_norms = [Vector((0.0, 0.0, 0.0)) for _ in pts]
    for ia, ib, ic in tris:
        fn = (pts[ib] - pts[ia]).cross(pts[ic] - pts[ia])
        if fn.length > 1e-8:
            fn.normalize()
            # Ensure all triangles align in the same consistent normal hemisphere
            if fn.dot(Vector((s * 0.25, -0.55, 0.78))) < 0.0:
                fn = -fn
            v_norms[ia] += fn
            v_norms[ib] += fn
            v_norms[ic] += fn
    for i in range(len(v_norms)):
        if v_norms[i].length < 1e-8:
            v_norms[i] = Vector((0.0, -0.6, 0.8))
        v_norms[i].normalize()

    # Orient triangle winding consistently with v_norms
    oriented_tris = []
    for ia, ib, ic in tris:
        fn = (pts[ib] - pts[ia]).cross(pts[ic] - pts[ia])
        avg_n = (v_norms[ia] + v_norms[ib] + v_norms[ic])
        if fn.dot(avg_n) >= 0.0:
            oriented_tris.append((ia, ib, ic))
        else:
            oriented_tris.append((ia, ic, ib))

    # 1:1 Isotropic Planar UV Projection in mirrored s*X wing space (zero smear/stretch!)
    sym_pts = [Vector((s * p.x, p.y, p.z)) for p in pts]
    u_axis = (sym_pts[F] - sym_pts[A]).normalized()
    w_norm = u_axis.cross(sym_pts[C] - sym_pts[A]).normalized()
    v_axis = w_norm.cross(u_axis).normalized()
    if v_axis.dot(sym_pts[C] - sym_pts[A]) < 0.0:
        v_axis = -v_axis

    su = [(sp - sym_pts[A]).dot(u_axis) for sp in sym_pts]
    sv = [(sp - sym_pts[A]).dot(v_axis) for sp in sym_pts]
    su_min, su_max = min(su), max(su)
    sv_min, sv_max = min(sv), max(sv)
    span_u = max(1e-4, su_max - su_min)
    span_v = max(1e-4, sv_max - sv_min)
    iso_scale = 0.88 / max(span_u, span_v)
    u_pad = 0.50 - 0.5 * span_u * iso_scale
    v_pad = 0.06  # Trailing edge sits near v=0.06 so rim fade follows scallop edge!

    u0, v0, u1, v1 = uv_reg["wing_membrane"]
    du, dv = u1 - u0, v1 - v0
    disk_uvs = []
    for x_s, y_s in zip(su, sv):
        un = max(0.03, min(0.97, u_pad + (x_s - su_min) * iso_scale))
        vn = max(0.03, min(0.97, v_pad + (y_s - sv_min) * iso_scale))
        disk_uvs.append((u0 + du * un, v0 + dv * vn))

    # Extrude single closed shell (front + back + boundary rim)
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

    # Boundary perimeter loop in exact order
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
# 1. BROAD SWEPT BAT-WINGS (Wide Chord, Deep Scallops, Sculpted Bones)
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

    def add_bone(pa, pb, wa, wb, tile="crimson_plain", face_tiles=None, extend_a=0.10, extend_b=0.10):
        # Tapered faceted bone strut (subtly beveled crimson leather, zero brick streaking)
        vk.add_px_limb(
            bm, uv, uv_reg, pa, pb, wa, wa * 0.92, wb, wb * 0.92,
            tile=tile, face_tiles=face_tiles, extend_a=extend_a, extend_b=extend_b,
        )

    def add_cuff(center, fwd_dir, w_l_h, tile="crimson_plain", face_tiles=None):
        vk.add_px_box_along(
            bm, uv, uv_reg, center, fwd_dir, w_l_h,
            up_hint=Vector((0, 0, 1)), tile=tile, face_tiles=face_tiles,
        )

    # --- Compact Recessed Shoulder Joint & Lateral-Swept Upper Wing Arm (sh -> elb -> wr) ---
    add_cuff(
        p_sh, p_elb - p_sh, (0.56, 0.58, 0.54),
        tile="obsidian_purple", face_tiles={"front": "crimson_plain", "top": "crimson_plain"},
    )
    add_bone(p_sh, p_elb, 0.52, 0.46, extend_a=0.16, extend_b=0.12)

    t_elb = (p_elb - p_sh).normalized() + (p_wr - p_elb).normalized()
    add_cuff(
        p_elb, t_elb, (0.56, 0.56, 0.56),
        tile="crimson_plain", face_tiles={"bottom": "obsidian_purple", "back": "obsidian_purple"},
    )

    p_ew_mid = p_elb.lerp(p_wr, 0.50)
    t_ew = (p_wr - p_elb).normalized()
    add_bone(p_elb, p_ew_mid, 0.48, 0.44, extend_a=0.12, extend_b=0.10)
    add_cuff(
        p_ew_mid, t_ew, (0.52, 0.46, 0.52),
        tile="crimson_plain", face_tiles={"back": "obsidian_purple"},
    )
    add_bone(p_ew_mid, p_wr, 0.44, 0.40, extend_a=0.10, extend_b=0.12)

    # --- Peaked Wrist Joint & Forward-Angled Dark-Purple Wrist Spur (stays below crown height) ---
    t_wr = (p_wr - p_elb).normalized() + (p_o1 - p_wr).normalized()
    add_cuff(
        p_wr, t_wr, (0.56, 0.60, 0.56),
        tile="obsidian_purple", face_tiles={"top": "spine_purple", "front": "crimson_plain"},
    )
    vk.add_px_taper(
        bm, uv, uv_reg,
        [
            p_wr + Vector((s * 0.02, -0.14, 0.06)),
            p_wr + Vector((s * 0.08, -0.44, 0.14)),
            p_wr + Vector((s * 0.14, -0.70, 0.18)),
        ],
        [0.18, 0.12, 0.035],
        tile="spine_purple", sides=4, up_hint=Vector((0, 0, 1)),
    )

    # --- Broad Arched Outer Leading Wing Edge (wr -> o1 -> o2 -> otip) ---
    add_bone(p_wr, p_o1, 0.42, 0.36, extend_a=0.12, extend_b=0.10)
    add_cuff(
        p_o1, (p_o1 - p_wr).normalized() + (p_o2 - p_o1).normalized(),
        (0.46, 0.48, 0.46), tile="crimson_plain", face_tiles={"bottom": "obsidian_purple"},
    )
    add_bone(p_o1, p_o2, 0.36, 0.30, extend_a=0.10, extend_b=0.10)
    add_cuff(
        p_o2, (p_o2 - p_o1).normalized() + (p_otip - p_o2).normalized(),
        (0.40, 0.42, 0.40), tile="crimson_plain", face_tiles={"bottom": "obsidian_purple"},
    )
    add_bone(p_o2, p_otip, 0.30, 0.22, extend_a=0.10, extend_b=0.08)

    # Sharp hooked outer wingtip cuff & dark-purple spur dropping to ankle/elbow height
    t_otip = (p_otip - p_o2).normalized()
    add_cuff(
        p_otip, t_otip, (0.28, 0.30, 0.28),
        tile="crimson_plain", face_tiles={"back": "obsidian_purple"},
    )
    vk.add_px_taper(
        bm, uv, uv_reg,
        [
            p_otip,
            p_otip + Vector((s * 0.06, 0.10, -0.24)),
            p_otip + Vector((s * 0.10, 0.18, -0.46)),
        ],
        [0.16, 0.10, 0.035],
        tile="spine_purple", sides=4, up_hint=Vector((0, -1, 0)),
    )

    # --- Tapered Sculpted Interior Finger Bones (f1, f2, f3) + High Inner Flank Strut ---
    fingers = [
        (p_f1m, p_f1t, 0.30, 0.24, 0.17, (s * 0.04, 0.16, -0.40)),
        (p_f2m, p_f2t, 0.28, 0.22, 0.16, (s * 0.02, 0.16, -0.38)),
        (p_f3m, p_f3t, 0.26, 0.20, 0.15, (0.0,      0.14, -0.34)),
    ]
    for mid_p, tip_p, w_top, w_mid, w_tip, spur_off in fingers:
        add_bone(p_wr, mid_p, w_top, w_mid, extend_a=0.10, extend_b=0.10)
        t_fm = (mid_p - p_wr).normalized() + (tip_p - mid_p).normalized()
        add_cuff(
            mid_p, t_fm, (w_mid + 0.09, w_mid + 0.12, w_mid + 0.09),
            tile="crimson_plain", face_tiles={"back": "obsidian_purple", "top": "obsidian_purple"},
        )
        add_bone(mid_p, tip_p, w_mid, w_tip, extend_a=0.08, extend_b=0.08)
        add_cuff(
            tip_p, (tip_p - mid_p).normalized(), (w_tip + 0.08, w_tip + 0.10, w_tip + 0.08),
            tile="crimson_plain", face_tiles={"back": "obsidian_purple"},
        )
        vk.add_px_taper(
            bm, uv, uv_reg,
            [tip_p, tip_p + Vector(spur_off) * 0.50, tip_p + Vector(spur_off)],
            [w_tip * 0.72, w_tip * 0.46, 0.032],
            tile="spine_purple", sides=4, up_hint=Vector((0, -1, 0)),
        )

    # Clean high inner elbow-to-flank boundary strut (completely clears thighs in Side/Back!)
    add_bone(
        p_elb, p_flank, 0.28, 0.20,
        tile="crimson_plain", face_tiles={"back": "obsidian_purple"},
        extend_a=0.10, extend_b=0.14,
    )

    # --- SINGLE WELDED SEAMLESS WATERTIGHT WING MEMBRANE ---
    _build_welded_wing_membrane(
        bm, uv, uv_reg, side,
        p_sh, p_elb, p_wr, p_o1, p_o2, p_otip,
        p_f1m, p_f1t, p_f2m, p_f2t, p_f3m, p_f3t, p_flank,
        thickness=0.085,
    )

    tag = "wing_L" if side > 0 else "wing_R"
    return [vk.finish_bm(f"CrimsonDragon_{tag}", bm, mat)]


# ----------------------------------------------------------------------
# 2. LOW-SWOOPING S-CURVE TAIL + UNIQUE SEGMENT CRACKS + WIDE 3-PRONG HALBERD
# ----------------------------------------------------------------------
# Cycle across all 6 organic cellular magma variants + plain plates so NO two adjacent
# segments ever show identical crack art!
_RING_UV_PATTERN = [
    ("crimson_magma",   0, False),
    ("crimson_plain",   0, False),
    ("crimson_magma_c", 1, True),
    ("crimson_magma_e", 0, False),
    ("crimson_magma_b", 2, True),
    ("crimson_plain",   1, False),
    ("crimson_magma_d", 3, False),
    ("crimson_magma_f", 1, True),
    ("crimson_magma",   2, False),
    ("crimson_magma_c", 3, True),
    ("crimson_magma_b", 0, False),
    ("crimson_magma_e", 2, True),
    ("crimson_magma_d", 1, False),
    ("crimson_magma_f", 3, False),
]


def _apply_tail_ring_uvs(bm, uv_layer, uv_reg, face_start_idx, tile_name, rot90=0, flip_u=False, ta=0.0, tb=1.0):
    """Apply varied cellular magma on lateral tail faces & continuous scute slice on underside."""
    bm.faces.ensure_lookup_table()
    for f in bm.faces[face_start_idx:]:
        if abs(f.normal.x) > 0.65:
            vk.set_quad_uv(f, uv_layer, uv_reg, tile_name, flip_u=flip_u, rot90=rot90)
        elif f.normal.z < -0.55:
            vk.set_quad_uv(f, uv_layer, uv_reg, "tail_under", uv_sub=(0.0, ta, 1.0, tb))


def build_tail_segments(mat, uv_reg):
    out_groups = []
    segs = vk.SPEC["tail"]
    global_idx = 0

    for idx_seg, (tag, p0, p1, w0, d0, w1, d1, n_sp, has_trident) in enumerate(segs):
        bm, uv = vk.make_bm()
        p0v, p1v = Vector(p0), Vector(p1)
        axis = p1v - p0v
        fwd = axis.normalized()
        up = Vector((0.0, -fwd.z, fwd.y)).normalized()
        pitch = math.atan2(fwd.z, fwd.y)

        # Gentle vertical S-curve bow per segment (dipping tail_1/2 cleanly to Z~0.52)
        def curve_pt(t):
            base = p0v.lerp(p1v, t)
            if idx_seg == 0:
                base.z -= 0.08 * math.sin(math.pi * t)
            elif idx_seg == 1:
                base.z -= 0.08 * math.sin(math.pi * t)
            return base

        # Joint socket plug sealing segment bends seamlessly
        vk.add_px_box(
            bm, uv, uv_reg,
            center=p0v - fwd * 0.08,
            size=(w0 * 0.92, 0.56, d0 * 0.92),
            rot_euler=(pitch, 0.0, 0.0),
            tile="crimson_plain",
            face_tiles={"top": "obsidian_purple", "bottom": "tail_under"},
        )

        # Inner continuous core (recessed slightly inside rings so underside maps per-ring scutes)
        vk.add_px_limb(
            bm, uv, uv_reg, p0v, p1v,
            w0 * 0.88, d0 * 0.88, w1 * 0.88, d1 * 0.88,
            front_hint=Vector((0, 0, -1)),
            tile="crimson_plain",
            face_tiles={"front": "crimson_plain", "back": "obsidian_purple"},
            extend_a=0.14, extend_b=0.14,
        )

        for k in range(n_sp):
            ta = k / float(n_sp)
            tb = (k + 1.05) / float(n_sp)
            tm = (k + 0.50) / float(n_sp)

            pa = curve_pt(ta)
            pb = curve_pt(min(1.02, tb))
            pm = curve_pt(tm)

            wa = w0 * (1.0 - ta) + w1 * ta
            da = d0 * (1.0 - ta) + d1 * ta
            wb = w0 * (1.0 - min(1.0, tb)) + w1 * min(1.0, tb)
            db = d0 * (1.0 - min(1.0, tb)) + d1 * min(1.0, tb)
            wm = w0 * (1.0 - tm) + w1 * tm
            dm = d0 * (1.0 - tm) + d1 * tm

            rtile, rrot, rflip = _RING_UV_PATTERN[global_idx % len(_RING_UV_PATTERN)]

            ring_fstart = len(bm.faces)
            vk.add_px_limb(
                bm, uv, uv_reg, pa, pb,
                wa * 1.02, da * 1.02, wb * 1.05, db * 1.05,
                front_hint=Vector((0, 0, -1)),
                tile=rtile,
                face_tiles={"front": "tail_under", "back": "obsidian_purple"},
                extend_a=0.0, extend_b=0.0,
            )
            # Continuous slice of tail_under per ring (zero squashing!)
            _apply_tail_ring_uvs(
                bm, uv, uv_reg, ring_fstart, rtile,
                rot90=rrot, flip_u=rflip,
                ta=k / float(n_sp), tb=(k + 1) / float(n_sp),
            )

            # Narrower chamfered royal-purple dorsal saddle ridge (eliminates grey back shelf!)
            ring_len = (pb - pa).length
            vk.add_px_box(
                bm, uv, uv_reg,
                center=pm + up * (dm * 0.46),
                size=(wm * 0.44, ring_len * 1.05, max(0.18, dm * 0.24)),
                rot_euler=(pitch - math.radians(6), 0.0, 0.0),
                tile="obsidian_purple",
                face_tiles={"top": "spine_purple"},
            )

            # Edge-to-edge overlapping royal-purple dorsal sawtooth spine fin
            sp_w = 0.54 - global_idx * 0.012
            sp_d = 0.88 - global_idx * 0.016
            sp_h = 1.18 - global_idx * 0.025
            sp_dir = (fwd * 0.66 + Vector((0.0, 0.14, 0.78))).normalized()
            sp_base = pm + up * (dm * 0.42)
            vk.add_dorsal_spike(
                bm, uv, uv_reg, sp_base, sp_dir,
                width=sp_w, depth=sp_d, height=sp_h, tile="spine_purple",
            )
            global_idx += 1

        # --- CLEAN COLLAR & WIDE SYMMETRICAL 3-PRONGED HALBERD TRIDENT ---
        if has_trident:
            # Tapered crimson -> dark-purple collar (NO stray downward dark spike!)
            vk.add_px_box(
                bm, uv, uv_reg,
                center=p1v + fwd * 0.08,
                size=(0.94, 0.54, 0.80),
                rot_euler=(pitch, 0.0, 0.0),
                tile="crimson_magma_d",
                face_tiles={"top": "obsidian_purple", "bottom": "crimson_plain"},
            )
            vk.add_px_box(
                bm, uv, uv_reg,
                center=p1v + fwd * 0.40,
                size=(0.86, 0.56, 0.68),
                rot_euler=(pitch, 0.0, 0.0),
                tile="obsidian_purple",
                face_tiles={"bottom": "crimson_plain"},
            )

            # Clean dorsal keel fin on collar
            vk.add_dorsal_spike(
                bm, uv, uv_reg,
                base_pos=p1v + fwd * 0.22 + up * 0.34,
                dir_vec=(fwd * 0.58 + up * 0.82).normalized(),
                width=0.38, depth=0.72, height=0.92, tile="spine_purple",
            )

            # Subtle glowing molten seam nestled inside fork base
            vk.add_px_box(
                bm, uv, uv_reg,
                center=p1v + fwd * 0.68,
                size=(0.64, 0.24, 0.20),
                rot_euler=(pitch, 0.0, 0.0),
                tile="lava_core",
            )

            # Sleek elongated central spearhead (~1.5x length, extending to Y ~ 12.6!)
            vk.add_px_limb(
                bm, uv, uv_reg,
                p1v + fwd * 0.32, p1v + fwd * 1.48,
                0.48, 0.50, 0.54, 0.54,
                front_hint=-up,
                tile="crimson_magma",
                face_tiles={"back": "obsidian_purple", "front": "crimson_plain"},
                extend_a=0.06, extend_b=0.06,
            )
            diamond_hint = (up + Vector((1.0, 0.0, 0.0))).normalized()
            vk.add_px_taper(
                bm, uv, uv_reg,
                [
                    p1v + fwd * 1.28,
                    p1v + fwd * 1.78,
                    p1v + fwd * 3.24,
                ],
                [(0.40, 0.40), (0.56, 0.56), (0.04, 0.04)],
                tile="spine_purple", sides=4, up_hint=diamond_hint,
            )

            # Smoothly curved wide outward-flaring (~40 deg halberd) diamond-beveled side blades
            for s in (-1, 1):
                blade_pts = [
                    p1v + fwd * 0.34 + Vector((s * 0.28, 0.0, 0.0)),
                    p1v + fwd * 0.64 + Vector((s * 1.08, 0.0, 0.0)) + up * 0.02,
                    p1v + fwd * 1.22 + Vector((s * 1.66, 0.0, 0.0)) + up * 0.04,
                    p1v + fwd * 1.88 + Vector((s * 1.72, 0.0, 0.0)) + up * 0.04,
                    p1v + fwd * 2.52 + Vector((s * 1.32, 0.0, 0.0)) + up * 0.02,
                ]
                blade_rads = [
                    (0.32, 0.42),
                    (0.36, 0.46),
                    (0.32, 0.42),
                    (0.24, 0.32),
                    (0.04, 0.04),
                ]
                vk.add_px_taper(
                    bm, uv, uv_reg, blade_pts, blade_rads,
                    tile="obsidian_purple", sides=4, up_hint=up,
                )
                vk.add_px_taper(
                    bm, uv, uv_reg,
                    [
                        p1v + fwd * 1.88 + Vector((s * 1.72, 0.0, 0.0)) + up * 0.04,
                        p1v + fwd * 2.58 + Vector((s * 1.28, 0.0, 0.0)) + up * 0.02,
                    ],
                    [(0.24, 0.32), (0.035, 0.035)],
                    tile="spine_purple", sides=4, up_hint=up,
                )
                vk.add_px_limb(
                    bm, uv, uv_reg,
                    p1v + fwd * 0.66 + Vector((s * 0.30, 0.0, 0.0)),
                    p1v + fwd * 1.24 + Vector((s * 1.48, 0.0, 0.0)) + up * 0.02,
                    0.28, 0.32, 0.26, 0.30,
                    front_hint=-up,
                    tile="obsidian_purple",
                    face_tiles={"front": "crimson_magma_e", "back": "crimson_magma_c"},
                    extend_a=0.06, extend_b=0.06,
                )

        out_groups.append([vk.finish_bm(f"CrimsonDragon_{tag}", bm, mat)])

    return out_groups
