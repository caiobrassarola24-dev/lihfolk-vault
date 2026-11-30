"""
Sculptor C: Backward-Swept Bat-Wings & Massive Trident Tail for CrimsonDragon_Hytale V2 (R2).

Exports:
  - build_wing(side, mat, uv_reg) -> [CrimsonDragon_wing_L / CrimsonDragon_wing_R]
  - build_tail_segments(mat, uv_reg) -> [[CrimsonDragon_tail_1], [CrimsonDragon_tail_2], [CrimsonDragon_tail_3]]

All geometry uses closed watertight quad primitives (nm=0, ngons=0, A15=0).
"""
import os
import sys
import math
from mathutils import Vector

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import voxel_kit as vk


def _project_wing_membrane_uvs(bm, uv_layer, uv_reg, side, face_start_idx):
    """
    Continuously project wing_membrane UVs in 1:1 backward-swept wing-canopy space
    so blood-crimson leather & Voronoi magma veins align seamlessly (rim fade at v->0, u->1).
    """
    u0, v0, u1, v1 = uv_reg["wing_membrane"]
    du, dv = u1 - u0, v1 - v0
    s = float(side)

    # Wing canopy axis from trailing tips (+Y=6.55, Z=1.72) up to wrist apex (-Y=-1.25, Z=7.75)
    cy, cz = -0.791, 0.612

    bm.faces.ensure_lookup_table()
    for f in bm.faces[face_start_idx:]:
        lp0_u, lp0_v = f.loops[0][uv_layer].uv
        if not (u0 - 1e-4 <= lp0_u <= u1 + 1e-4 and v0 - 1e-4 <= lp0_v <= v1 + 1e-4):
            continue
        for lp in f.loops:
            co = lp.vert.co
            sx = s * co.x
            proj = co.y * cy + co.z * cz
            un = max(0.02, min(0.98, (sx - 1.15) / 6.05))
            vn = max(0.02, min(0.98, (proj + 4.15) / 9.95))
            lp[uv_layer].uv = (u0 + du * un, v0 + dv * vn)


def _crop_crimson_strut_uvs(bm, uv_layer, uv_reg, face_start_idx, u_max=0.50):
    """Keep scale plates on wing struts clean & proportional."""
    cu0, cv0, cu1, cv1 = uv_reg["crimson_plain"]
    bm.faces.ensure_lookup_table()
    for f in bm.faces[face_start_idx:]:
        if f.calc_area() < 0.25:
            continue
        lp0_u, lp0_v = f.loops[0][uv_layer].uv
        if not (cu0 - 1e-4 <= lp0_u <= cu1 + 1e-4 and cv0 - 1e-4 <= lp0_v <= cv1 + 1e-4):
            continue
        vk.set_quad_uv(f, uv_layer, uv_reg, "crimson_plain", uv_sub=(0.0, 0.0, u_max, 1.0))


def _apply_tail_ring_uvs(bm, uv_layer, uv_reg, face_start_idx, tile_name, rot90=0, flip_u=False):
    """Apply varied tile orientation on lateral tail ring faces to avoid repetition."""
    bm.faces.ensure_lookup_table()
    for f in bm.faces[face_start_idx:]:
        if abs(f.normal.x) > 0.65:
            vk.set_quad_uv(f, uv_layer, uv_reg, tile_name, flip_u=flip_u, rot90=rot90)


# ----------------------------------------------------------------------
# 1. BACKWARD-SWEPT BAT-WINGS (Broad Canopy, Deep Scallops, Coaxial Cuffs)
# ----------------------------------------------------------------------
def build_wing(side, mat, uv_reg):
    bm, uv = vk.make_bm()
    s = float(side)
    w = vk.SPEC["wing"]

    def pt(key):
        x, y, z = w[key]
        return Vector((s * x, y, z))

    p_sh    = pt("sh")     # (s*1.10, -1.05, 4.15)
    p_elb   = pt("elb")    # (s*2.25, -0.55, 5.75)
    p_wr    = pt("wr")     # (s*3.65, -1.25, 7.80)
    p_o1    = pt("o1")     # (s*5.45,  1.85, 7.60)
    p_o2    = pt("o2")     # (s*6.80,  4.35, 5.75)
    p_otip  = pt("otip")   # (s*7.35,  5.95, 2.20)
    p_f1m   = pt("f1m")    # (s*5.25,  2.45, 5.25)
    p_f1t   = pt("f1t")    # (s*5.65,  5.85, 2.15)
    p_f2m   = pt("f2m")    # (s*3.95,  2.35, 5.55)
    p_f2t   = pt("f2t")    # (s*4.15,  5.35, 2.65)
    p_f3m   = pt("f3m")    # (s*2.70,  1.95, 5.65)
    p_f3t   = pt("f3t")    # (s*2.65,  4.45, 3.15)
    p_flank = pt("flank")  # (s*1.25,  2.35, 2.85)

    def add_strut(pa, pb, wa, wb, tile="crimson_plain", face_tiles=None, extend_a=0.12, extend_b=0.12, u_max=0.50):
        fstart = len(bm.faces)
        vk.add_px_limb(
            bm, uv, uv_reg, pa, pb, wa, wa, wb, wb,
            tile=tile, face_tiles=face_tiles, extend_a=extend_a, extend_b=extend_b,
        )
        if tile == "crimson_plain":
            _crop_crimson_strut_uvs(bm, uv, uv_reg, fstart, u_max=u_max)

    def add_cuff(center, fwd_dir, w_l_h, tile="crimson_plain", face_tiles=None):
        vk.add_px_box_along(
            bm, uv, uv_reg, center, fwd_dir, w_l_h,
            up_hint=Vector((0, 0, 1)), tile=tile, face_tiles=face_tiles,
        )

    # --- Shoulder Socket & Upper Wing Arm (sh -> elb) ---
    add_cuff(
        p_sh, p_elb - p_sh, (0.72, 0.74, 0.72),
        tile="obsidian_purple", face_tiles={"front": "crimson_plain", "top": "crimson_plain"},
    )
    add_strut(p_sh, p_elb, 0.64, 0.58, extend_a=0.20, extend_b=0.14)

    # --- Elbow Coaxial Armor Cuff ---
    t_elb = (p_elb - p_sh).normalized() + (p_wr - p_elb).normalized()
    add_cuff(
        p_elb, t_elb, (0.68, 0.68, 0.68),
        tile="crimson_plain", face_tiles={"bottom": "obsidian_purple", "back": "obsidian_purple"},
    )

    # --- Segmented Forearm (elb -> mid -> wr) with Coaxial Mid-Arm Collar ---
    p_ew_mid = p_elb.lerp(p_wr, 0.50)
    t_ew = (p_wr - p_elb).normalized()
    add_strut(p_elb, p_ew_mid, 0.58, 0.54, extend_a=0.14, extend_b=0.12)
    add_cuff(
        p_ew_mid, t_ew, (0.62, 0.56, 0.62),
        tile="crimson_plain", face_tiles={"back": "obsidian_purple"},
    )
    add_strut(p_ew_mid, p_wr, 0.54, 0.50, extend_a=0.12, extend_b=0.14)

    # --- Compact Rounded Wrist Joint & Short Forward-Up Thumb Spur (Z ~ 8.05, level with horns!) ---
    t_wr = (p_wr - p_elb).normalized() + (p_o1 - p_wr).normalized()
    add_cuff(
        p_wr, t_wr, (0.66, 0.70, 0.66),
        tile="obsidian_purple", face_tiles={"top": "crimson_plain", "front": "crimson_plain"},
    )
    vk.add_px_taper(
        bm, uv, uv_reg,
        [
            p_wr + Vector((s * 0.02, -0.14, 0.10)),
            p_wr + Vector((s * 0.06, -0.36, 0.24)),
            p_wr + Vector((s * 0.10, -0.56, 0.32)),
        ],
        [0.20, 0.13, 0.035],
        tile="spine_purple", sides=4, up_hint=Vector((0, 0, 1)),
    )

    # --- Backward-Swept Outer Leading Finger Arch (wr -> o1 -> o2 -> otip) ---
    add_strut(p_wr, p_o1, 0.50, 0.44, extend_a=0.14, extend_b=0.12)
    add_cuff(
        p_o1, (p_o1 - p_wr).normalized() + (p_o2 - p_o1).normalized(),
        (0.54, 0.56, 0.54), tile="crimson_plain", face_tiles={"bottom": "obsidian_purple"},
    )
    add_strut(p_o1, p_o2, 0.44, 0.38, extend_a=0.12, extend_b=0.12)
    add_cuff(
        p_o2, (p_o2 - p_o1).normalized() + (p_otip - p_o2).normalized(),
        (0.46, 0.48, 0.46), tile="crimson_plain", face_tiles={"bottom": "obsidian_purple"},
    )
    add_strut(p_o2, p_otip, 0.38, 0.28, extend_a=0.12, extend_b=0.10)

    # Chunky outer wingtip cuff & stepped spear point (stopping at lower-shin height Z~1.72)
    t_otip = (p_otip - p_o2).normalized()
    add_cuff(
        p_otip, t_otip, (0.34, 0.36, 0.34),
        tile="crimson_plain", face_tiles={"back": "obsidian_purple"},
    )
    vk.add_px_taper(
        bm, uv, uv_reg,
        [
            p_otip,
            p_otip + Vector((s * 0.06, 0.12, -0.24)),
            p_otip + Vector((s * 0.10, 0.20, -0.48)),
        ],
        [0.20, 0.13, 0.04],
        tile="spine_purple", sides=4, up_hint=Vector((0, -1, 0)),
    )

    # --- Thick Solid Interior Finger Struts (f1, f2, f3) + Inner Flank Strut ---
    fingers = [
        (p_f1m, p_f1t, 0.40, 0.34, 0.25, (s * 0.04, 0.20, -0.44)),
        (p_f2m, p_f2t, 0.38, 0.32, 0.24, (s * 0.02, 0.20, -0.42)),
        (p_f3m, p_f3t, 0.36, 0.30, 0.23, (0.0,      0.18, -0.40)),
    ]
    for mid_p, tip_p, w_top, w_mid, w_tip, spur_off in fingers:
        add_strut(p_wr, mid_p, w_top, w_mid, extend_a=0.12, extend_b=0.12)
        t_fm = (mid_p - p_wr).normalized() + (tip_p - mid_p).normalized()
        add_cuff(
            mid_p, t_fm, (w_mid + 0.12, w_mid + 0.16, w_mid + 0.12),
            tile="crimson_plain", face_tiles={"back": "obsidian_purple", "top": "obsidian_purple"},
        )
        add_strut(mid_p, tip_p, w_mid, w_tip, extend_a=0.10, extend_b=0.10)
        add_cuff(
            tip_p, (tip_p - mid_p).normalized(), (w_tip + 0.10, w_tip + 0.12, w_tip + 0.10),
            tile="crimson_plain", face_tiles={"back": "obsidian_purple"},
        )
        # Chunky crimson-purple spearhead tip (replaces thin needle pins!)
        vk.add_px_taper(
            bm, uv, uv_reg,
            [tip_p, tip_p + Vector(spur_off) * 0.50, tip_p + Vector(spur_off)],
            [w_tip * 0.76, w_tip * 0.50, 0.04],
            tile="spine_purple", sides=4, up_hint=Vector((0, -1, 0)),
        )

    # Thick elbow-to-flank inner boundary strut
    add_strut(
        p_elb, p_flank, 0.36, 0.26,
        tile="crimson_plain", face_tiles={"back": "obsidian_purple"},
        extend_a=0.12, extend_b=0.20,
    )

    # --- 100% Solid Watertight Wing Membrane (Zero upper-arm slit + Deep U-Scallops!) ---
    mem_face_start = len(bm.faces)
    thick = 0.09

    # Seal inner shoulder/forearm/upper-wing canopy cleanly without filling bottom crescent scallops!
    vk.add_solid_tri_panel(bm, uv, uv_reg, p_sh,  p_elb, p_flank, thickness=thick)
    vk.add_solid_tri_panel(bm, uv, uv_reg, p_sh,  p_wr,  p_elb,   thickness=thick)
    vk.add_solid_tri_panel(bm, uv, uv_reg, p_elb, p_wr,  p_f3m,   thickness=thick)
    vk.add_solid_tri_panel(bm, uv, uv_reg, p_elb, p_f3m, p_f3t,   thickness=thick)

    vk.add_solid_tri_panel(bm, uv, uv_reg, p_wr, p_f3m, p_f2m, thickness=thick)
    vk.add_solid_tri_panel(bm, uv, uv_reg, p_wr, p_f2m, p_f1m, thickness=thick)
    vk.add_solid_tri_panel(bm, uv, uv_reg, p_wr, p_f1m, p_o1,  thickness=thick)
    vk.add_solid_tri_panel(bm, uv, uv_reg, p_o1, p_f1m, p_o2,  thickness=thick)

    # Finger-bow bridges (thin strip along bent finger struts so zero gap at mid-knuckle)
    vk.add_solid_tri_panel(bm, uv, uv_reg, p_wr, p_f1m, p_f1t, thickness=thick)
    vk.add_solid_tri_panel(bm, uv, uv_reg, p_wr, p_f2m, p_f2t, thickness=thick)
    vk.add_solid_tri_panel(bm, uv, uv_reg, p_o2, p_f1m, p_f1t, thickness=thick)

    # 4 Deep U-Shaped Crescent Scalloped Bays with Stepped Dark-Crimson/Purple Rim Trim
    vk.add_scalloped_wing_panel(
        bm, uv, uv_reg, p_o2, p_otip, p_f1t,
        thickness=thick, arch_rise=1.18, steps=10, rim_tile="obsidian_purple",
    )
    vk.add_scalloped_wing_panel(
        bm, uv, uv_reg, p_wr, p_f1t, p_f2t,
        thickness=thick, arch_rise=1.28, steps=10, rim_tile="obsidian_purple",
    )
    vk.add_scalloped_wing_panel(
        bm, uv, uv_reg, p_wr, p_f2t, p_f3t,
        thickness=thick, arch_rise=1.24, steps=10, rim_tile="obsidian_purple",
    )
    vk.add_scalloped_wing_panel(
        bm, uv, uv_reg, p_elb, p_f3t, p_flank,
        thickness=thick, arch_rise=1.16, steps=10, rim_tile="obsidian_purple",
    )

    _project_wing_membrane_uvs(bm, uv, uv_reg, side, mem_face_start)

    tag = "wing_L" if side > 0 else "wing_R"
    return [vk.finish_bm(f"CrimsonDragon_{tag}", bm, mat)]


# ----------------------------------------------------------------------
# 2. THICK LOW-SWOOPING TAIL + DENSE SPINE ZIPPER + MASSIVE 3-PRONG TRIDENT
# ----------------------------------------------------------------------
_RING_UV_PATTERN = [
    ("crimson_magma",   0, False),
    ("crimson_plain",   0, False),
    ("crimson_magma_b", 1, True),
    ("crimson_plain",   1, False),
    ("crimson_magma",   2, True),
    ("crimson_magma_b", 0, False),
    ("crimson_plain",   2, False),
    ("crimson_magma",   3, False),
    ("crimson_plain",   3, True),
    ("crimson_magma_b", 2, True),
    ("crimson_magma",   1, False),
    ("crimson_plain",   0, True),
    ("crimson_magma_b", 3, False),
    ("crimson_plain",   1, True),
]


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

        # Joint socket plug sealing segment bends seamlessly
        vk.add_px_box(
            bm, uv, uv_reg,
            center=p0v - fwd * 0.08,
            size=(w0 * 0.94, 0.62, d0 * 0.94),
            rot_euler=(pitch, 0.0, 0.0),
            tile="crimson_plain",
            face_tiles={"top": "obsidian_purple", "bottom": "tail_under"},
        )

        # Thick continuous inner core eliminating inter-segment corner gaps
        vk.add_px_limb(
            bm, uv, uv_reg, p0v, p1v,
            w0 * 0.96, d0 * 0.96, w1 * 0.96, d1 * 0.96,
            front_hint=Vector((0, 0, -1)),
            tile="crimson_plain",
            face_tiles={"front": "tail_under", "back": "obsidian_purple"},
            extend_a=0.16, extend_b=0.16,
        )

        # Tightly overlapping shingled crimson rings + royal-purple spine zipper
        for k in range(n_sp):
            ta = k / float(n_sp)
            tb = (k + 1.06) / float(n_sp)
            tm = (k + 0.50) / float(n_sp)

            pa = p0v.lerp(p1v, ta)
            pb = p0v.lerp(p1v, tb)
            pm = p0v.lerp(p1v, tm)

            wa = w0 * (1.0 - ta) + w1 * ta
            da = d0 * (1.0 - ta) + d1 * ta
            wb = w0 * (1.0 - tb) + w1 * tb
            db = d0 * (1.0 - tb) + d1 * tb
            wm = w0 * (1.0 - tm) + w1 * tm
            dm = d0 * (1.0 - tm) + d1 * tm

            rtile, rrot, rflip = _RING_UV_PATTERN[global_idx % len(_RING_UV_PATTERN)]

            ring_fstart = len(bm.faces)
            vk.add_px_limb(
                bm, uv, uv_reg, pa, pb,
                wa * 1.02, da * 1.02, wb * 1.06, db * 1.06,
                front_hint=Vector((0, 0, -1)),
                tile=rtile,
                face_tiles={"front": "tail_under", "back": "obsidian_purple"},
                extend_a=0.0, extend_b=0.0,
            )
            _apply_tail_ring_uvs(bm, uv, uv_reg, ring_fstart, rtile, rot90=rrot, flip_u=rflip)

            # Deep royal-purple dorsal saddle ridge (narrower & richer dark purple, zero flat gap!)
            ring_len = (pb - pa).length
            vk.add_px_box(
                bm, uv, uv_reg,
                center=pm + up * (dm * 0.46),
                size=(wm * 0.56, ring_len * 1.05, max(0.18, dm * 0.24)),
                rot_euler=(pitch - math.radians(6), 0.0, 0.0),
                tile="obsidian_purple",
                face_tiles={"top": "spine_purple"},
            )

            # Large, edge-to-edge overlapping royal-purple dorsal sawtooth spine fin
            sp_w = 0.62 - global_idx * 0.015
            sp_d = 0.94 - global_idx * 0.018
            sp_h = 1.24 - global_idx * 0.028
            sp_dir = (fwd * 0.68 + Vector((0.0, 0.14, 0.80))).normalized()
            sp_base = pm + up * (dm * 0.42)
            vk.add_dorsal_spike(
                bm, uv, uv_reg, sp_base, sp_dir,
                width=sp_w, depth=sp_d, height=sp_h, tile="spine_purple",
            )
            global_idx += 1

        # --- MASSIVE ~2.7x WIDE CHUNKY 3-PRONGED HALBERD / ANCHOR TRIDENT MACE ---
        if has_trident:
            # Broad stepped crimson & dark-purple chevron collar (width ~1.30)
            vk.add_px_box(
                bm, uv, uv_reg,
                center=p1v + fwd * 0.10,
                size=(1.28, 0.62, 1.06),
                rot_euler=(pitch, 0.0, 0.0),
                tile="crimson_magma",
                face_tiles={"top": "obsidian_purple", "bottom": "tail_under"},
            )
            vk.add_px_box(
                bm, uv, uv_reg,
                center=p1v + fwd * 0.42,
                size=(1.12, 0.72, 0.92),
                rot_euler=(pitch, 0.0, 0.0),
                tile="obsidian_purple",
                face_tiles={"bottom": "crimson_magma_b"},
            )

            # Tall chunky dorsal & ventral halberd keel fins on the trident collar (visible in Side view!)
            vk.add_dorsal_spike(
                bm, uv, uv_reg,
                base_pos=p1v + fwd * 0.22 + up * 0.42,
                dir_vec=(fwd * 0.58 + up * 0.82).normalized(),
                width=0.44, depth=0.84, height=1.08, tile="spine_purple",
            )
            vk.add_dorsal_spike(
                bm, uv, uv_reg,
                base_pos=p1v + fwd * 0.24 - up * 0.36,
                dir_vec=(fwd * 0.62 - up * 0.78).normalized(),
                width=0.40, depth=0.72, height=0.82, tile="obsidian_purple",
            )

            # Clean glowing molten lava_core accents nestled inside the trident fork throats
            vk.add_px_box(
                bm, uv, uv_reg,
                center=p1v + fwd * 0.70,
                size=(0.86, 0.30, 0.26),
                rot_euler=(pitch, 0.0, 0.0),
                tile="lava_core",
            )
            for s in (-1, 1):
                vk.add_px_box(
                    bm, uv, uv_reg,
                    center=p1v + fwd * 0.76 + Vector((s * 0.48, 0.0, 0.0)),
                    size=(0.34, 0.26, 0.22),
                    rot_euler=(pitch, 0.0, s * math.radians(24)),
                    tile="lava_core",
                )

            # Prominent central crimson-to-purple diamond spearhead (extends ~2.5 studs to Y ~ 11.7!)
            vk.add_px_limb(
                bm, uv, uv_reg,
                p1v + fwd * 0.32, p1v + fwd * 1.24,
                0.62, 0.62, 0.68, 0.68,
                front_hint=-up,
                tile="crimson_magma",
                face_tiles={"back": "obsidian_purple", "front": "tail_under"},
                extend_a=0.08, extend_b=0.08,
            )
            diamond_hint = (up + Vector((1.0, 0.0, 0.0))).normalized()
            vk.add_px_taper(
                bm, uv, uv_reg,
                [
                    p1v + fwd * 1.02,
                    p1v + fwd * 1.42,
                    p1v + fwd * 2.52,
                ],
                [(0.44, 0.44), (0.64, 0.64), (0.055, 0.055)],
                tile="spine_purple", sides=4, up_hint=diamond_hint,
            )

            # Wide flared, sharp-edged Left & Right crescent halberd blades (X = ±1.78, width 3.56!)
            for s in (-1, 1):
                blade_pts = [
                    p1v + fwd * 0.30 + Vector((s * 0.34, 0.0, 0.0)),
                    p1v + fwd * 0.64 + Vector((s * 1.28, 0.0, 0.0)) + up * 0.14,
                    p1v + fwd * 1.16 + Vector((s * 1.78, 0.0, 0.0)) + up * 0.28,
                    p1v + fwd * 1.68 + Vector((s * 1.56, 0.0, 0.0)) + up * 0.36,
                    p1v + fwd * 2.22 + Vector((s * 1.12, 0.0, 0.0)) + up * 0.44,
                ]
                blade_rads = [
                    (0.34, 0.36),
                    (0.38, 0.42),
                    (0.34, 0.38),
                    (0.24, 0.28),
                    (0.045, 0.045),
                ]
                vk.add_px_taper(
                    bm, uv, uv_reg, blade_pts, blade_rads,
                    tile="obsidian_purple", sides=4, up_hint=up,
                )
                # Sharp faceted dark-purple halberd tip
                vk.add_px_taper(
                    bm, uv, uv_reg,
                    [
                        p1v + fwd * 1.68 + Vector((s * 1.56, 0.0, 0.0)) + up * 0.36,
                        p1v + fwd * 2.28 + Vector((s * 1.08, 0.0, 0.0)) + up * 0.46,
                    ],
                    [(0.24, 0.28), (0.04, 0.04)],
                    tile="spine_purple", sides=4, up_hint=up,
                )
                # Heavy inner gusset brace framing the glowing lava_core fork
                vk.add_px_limb(
                    bm, uv, uv_reg,
                    p1v + fwd * 0.62 + Vector((s * 0.36, 0.0, 0.0)),
                    p1v + fwd * 1.08 + Vector((s * 1.32, 0.0, 0.0)) + up * 0.18,
                    0.34, 0.36, 0.30, 0.34,
                    front_hint=-up,
                    tile="obsidian_purple",
                    face_tiles={"front": "crimson_magma", "back": "crimson_magma"},
                    extend_a=0.08, extend_b=0.08,
                )

        out_groups.append([vk.finish_bm(f"CrimsonDragon_{tag}", bm, mat)])

    return out_groups
