"""
Sculptor A: Torso, Elevated S-Neck, Head, Tapered Snout & Jaw
(with 4 Backward-Swept Stepped Flared Horns) for CrimsonDragon_Hytale V2 (R3).

Coordinate System (Blender):
  Front = -Y, Back = +Y, Left = +X, Right = -X, Up = +Z, Ground = Z=0.0
All geometry uses closed watertight quad primitives (nm=0, ngons=0, A15=0).
"""
import math
import bmesh
from mathutils import Vector, Matrix, Euler

import voxel_kit as vk


def _add_uv_prism(
    bm,
    uv_layer,
    uv_reg,
    stations,
    front_tile,
    side_tile="crimson_magma",
    back_tile="crimson_plain",
    cap_tile="crimson_plain",
    v_stops=None,
):
    """
    Build a watertight, X-symmetric, CENTERLINE-SPLIT multi-station quad prism.
    Each station is (hw_front, fy, fz, hw_back, by, bz).
    """
    n = len(stations)
    assert n >= 2
    if v_stops is None:
        v_stops = [i / float(n - 1) for i in range(n)]

    rings = []
    for hw_f, fy, fz, hw_b, by, bz in stations:
        fr = bm.verts.new(Vector((-hw_f, fy, fz)))
        fc = bm.verts.new(Vector(( 0.0,  fy, fz)))
        fl = bm.verts.new(Vector(( hw_f, fy, fz)))
        bl = bm.verts.new(Vector(( hw_b, by, bz)))
        bc = bm.verts.new(Vector(( 0.0,  by, bz)))
        br = bm.verts.new(Vector((-hw_b, by, bz)))
        rings.append((fr, fc, fl, bl, bc, br))

    for i in range(n - 1):
        fr0, fc0, fl0, bl0, bc0, br0 = rings[i]
        fr1, fc1, fl1, bl1, bc1, br1 = rings[i + 1]
        va, vb = v_stops[i], v_stops[i + 1]

        f_front_r = bm.faces.new([fr0, fc0, fc1, fr1])
        f_front_r.smooth = False
        vk.set_quad_uv(f_front_r, uv_layer, uv_reg, front_tile, uv_sub=(0.0, va, 0.5, vb))

        f_front_l = bm.faces.new([fc0, fl0, fl1, fc1])
        f_front_l.smooth = False
        vk.set_quad_uv(f_front_l, uv_layer, uv_reg, front_tile, uv_sub=(0.5, va, 1.0, vb))

        f_left = bm.faces.new([fl0, bl0, bl1, fl1])
        f_left.smooth = False
        vk.set_quad_uv(f_left, uv_layer, uv_reg, side_tile)

        f_back_l = bm.faces.new([bl0, bc0, bc1, bl1])
        f_back_l.smooth = False
        vk.set_quad_uv(f_back_l, uv_layer, uv_reg, back_tile)

        f_back_r = bm.faces.new([bc0, br0, br1, bc1])
        f_back_r.smooth = False
        vk.set_quad_uv(f_back_r, uv_layer, uv_reg, back_tile)

        f_right = bm.faces.new([br0, fr0, fr1, br1])
        f_right.smooth = False
        vk.set_quad_uv(f_right, uv_layer, uv_reg, side_tile)

    fr0, fc0, fl0, bl0, bc0, br0 = rings[0]
    for q in ([br0, bc0, fc0, fr0], [bc0, bl0, fl0, fc0]):
        fc0_f = bm.faces.new(q)
        fc0_f.smooth = False
        vk.set_quad_uv(fc0_f, uv_layer, uv_reg, cap_tile)

    frn, fcn, fln, bln, bcn, brn = rings[-1]
    for q in ([frn, fcn, bcn, brn], [fcn, fln, bln, bcn]):
        fcn_f = bm.faces.new(q)
        fcn_f.smooth = False
        vk.set_quad_uv(fcn_f, uv_layer, uv_reg, cap_tile)


def build_torso(mat, uv_reg):
    """Build muscular lifted CrimsonDragon_torso with tapered V-chest & tucked belly."""
    bm, uv = vk.make_bm()
    sp = vk.SPEC["torso"]
    chest_c = sp["chest_c"]
    waist_c = sp["waist_c"]

    # 1. Core torso masses (raised cleanly for belly ground clearance, narrow sleek pelvis)
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(0.0, chest_c[1] + 0.35, chest_c[2] + 0.04),
        size=(2.82, 2.15, 2.12),
        face_tiles={
            "front":  "crimson_plain",
            "back":   "crimson_plain",
            "left":   "crimson_magma",
            "right":  "crimson_magma",
            "top":    "crimson_plain",
            "bottom": "crimson_plain",
        },
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(0.0, waist_c[1], waist_c[2] + 0.06),
        size=(2.46, 2.15, 1.88),
        face_tiles={
            "front":  "crimson_plain",
            "back":   "crimson_plain",
            "left":   "crimson_magma_c",
            "right":  "crimson_magma_c",
            "top":    "crimson_plain",
            "bottom": "crimson_plain",
        },
    )
    # Tapered crimson pelvis core narrowing cleanly into tail_1 socket
    vk.add_px_taper(
        bm, uv, uv_reg,
        pts=[
            (0.0, 0.25, 2.52),
            (0.0, 1.25, 2.28),
            (0.0, 1.98, 2.04),
        ],
        radii=[
            (1.48, 1.16),
            (1.26, 1.00),
            (0.92, 0.84),
        ],
        tile="crimson_plain",
        sides=4,
        cap_ends=True,
        up_hint=Vector((0, 0, 1)),
    )

    # 2. Multi-faceted rounded V-chevron chest_lava plastron (smooth multi-station lower curve!)
    _add_uv_prism(
        bm, uv, uv_reg,
        stations=[
            (0.38, -2.32, 1.24, 0.50, -1.66, 1.56),  # Tapered lower V-sternum curving cleanly up behind forelegs
            (0.66, -2.84, 1.48, 0.68, -2.06, 1.76),  # Smooth transitional lower curve
            (0.92, -3.32, 1.84, 0.86, -2.48, 2.02),  # Lower angled rib tier
            (1.16, -3.72, 2.42, 1.00, -2.80, 2.48),  # Proud forward mid brisket
            (1.12, -3.58, 3.16, 0.96, -2.70, 3.10),  # Upper chest tier
            (0.92, -3.10, 3.68, 0.80, -2.38, 3.56),  # Upper sternum joining throat cleanly
        ],
        front_tile="chest_lava",
        side_tile="crimson_magma",
        back_tile="crimson_plain",
        cap_tile="crimson_plain",
        v_stops=[0.0, 0.14, 0.30, 0.54, 0.78, 1.0],
    )

    # 3. Clean flush pectoral side shields tucked neatly behind chest edges (ZERO corner slivers!)
    for s in (-1, 1):
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * 1.14, -2.76, 2.84),
            size=(0.64, 0.92, 1.12),
            rot_euler=(0.06, s * -0.08, s * 0.12),
            tile="crimson_magma_b",
        )
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * 0.96, -2.46, 2.04),
            size=(0.56, 0.84, 0.64),
            rot_euler=(0.12, s * -0.08, s * 0.10),
            tile="crimson_plain",
        )

    # 4. Segmented belly_lava underside curving cleanly UPWARD from sternum to pelvis (Z >= 1.38!)
    _add_uv_prism(
        bm, uv, uv_reg,
        stations=[
            (0.56,  1.58, 1.66, 0.74,  1.58, 2.24),  # Rear pelvis tuck
            (0.88,  0.40, 1.48, 1.04,  0.40, 2.18),  # Rear-mid belly
            (0.90, -0.96, 1.40, 1.04, -0.96, 2.12),  # Front-mid belly
            (0.42, -2.12, 1.38, 0.74, -1.72, 1.98),  # Seamless join tucked behind tapered chest V
        ],
        front_tile="belly_lava",
        side_tile="crimson_plain",
        back_tile="crimson_plain",
        cap_tile="crimson_plain",
        v_stops=[0.0, 0.34, 0.70, 1.0],
    )

    # 5. Muscular crimson back flanks & 2-tier rib armor (visible cleanly in Back & Top!)
    rib_plates = [
        (1.06, -1.90, 3.36, (0.58, 1.02, 0.62), ( 0.06,  0.24, -0.06), "crimson_magma"),
        (1.02, -0.78, 3.24, (0.56, 1.06, 0.60), (-0.04,  0.26, -0.08), "crimson_plain"),
        (0.96,  0.34, 3.04, (0.52, 1.02, 0.56), (-0.08,  0.26, -0.10), "crimson_magma_d"),
        (0.84,  1.32, 2.82, (0.46, 0.88, 0.52), (-0.12,  0.24, -0.12), "crimson_plain"),
        # Mid rib tier
        (1.32, -1.80, 2.66, (0.38, 0.74, 0.78), ( 0.16,  0.14, -0.06), "crimson_magma_b"),
        (1.26, -1.04, 2.58, (0.36, 0.74, 0.74), ( 0.14,  0.14, -0.08), "crimson_plain"),
        (1.18, -0.28, 2.48, (0.34, 0.72, 0.70), ( 0.10,  0.14, -0.08), "crimson_magma_e"),
        (1.08,  0.48, 2.38, (0.32, 0.70, 0.66), ( 0.08,  0.12, -0.10), "crimson_plain"),
        # Lower flank scale tier
        (1.18, -1.68, 1.90, (0.36, 0.72, 0.68), ( 0.14,  0.18, -0.06), "crimson_plain"),
        (1.14, -0.92, 1.86, (0.34, 0.72, 0.64), ( 0.12,  0.18, -0.08), "crimson_magma_c"),
        (1.08, -0.16, 1.86, (0.32, 0.70, 0.60), ( 0.10,  0.18, -0.08), "crimson_magma_f"),
        (0.98,  0.58, 1.90, (0.28, 0.68, 0.56), ( 0.08,  0.16, -0.10), "crimson_plain"),
    ]
    for s in (-1, 1):
        for px, py, pz, sz, (rx, ry, rz), tile in rib_plates:
            vk.add_px_box(
                bm, uv, uv_reg,
                center=(s * px, py, pz),
                size=sz,
                rot_euler=(rx, s * ry, s * rz),
                tile=tile,
            )

    # 6. Narrow beveled royal dark-purple dorsal spine ridge (zero wide flat shelves in Back!)
    dorsal_caps = [
        ((0.0, -2.26, 3.92), (0.78, 1.12, 0.42), ( 0.08, 0.0, 0.0)),
        ((0.0, -1.10, 3.80), (0.74, 1.16, 0.40), (-0.06, 0.0, 0.0)),
        ((0.0,  0.08, 3.54), (0.68, 1.16, 0.38), (-0.10, 0.0, 0.0)),
        ((0.0,  1.20, 3.16), (0.60, 1.10, 0.36), (-0.16, 0.0, 0.0)),
    ]
    for c, sz, rot in dorsal_caps:
        vk.add_px_box(bm, uv, uv_reg, center=c, size=sz, rot_euler=rot, tile="obsidian_purple")

    flank_dorsal = [
        (0.44, -2.18, 3.74, (0.38, 0.94, 0.32), ( 0.08, 0.38, -0.08)),
        (0.42, -1.04, 3.62, (0.38, 0.96, 0.32), (-0.06, 0.40, -0.08)),
        (0.38,  0.12, 3.38, (0.34, 0.92, 0.30), (-0.10, 0.40, -0.08)),
        (0.34,  1.16, 3.02, (0.30, 0.84, 0.28), (-0.14, 0.38, -0.10)),
    ]
    for s in (-1, 1):
        for px, py, pz, sz, (rx, ry, rz) in flank_dorsal:
            vk.add_px_box(
                bm, uv, uv_reg,
                center=(s * px, py, pz),
                size=sz,
                rot_euler=(rx, s * ry, s * rz),
                tile="obsidian_purple",
            )

    # 7. Recessed scapula wing-mount sockets & shoulder/hip sockets (zero mid-back clutter!)
    w_sh = vk.SPEC["wing"]["sh"]
    f_sh = vk.SPEC["foreleg"]["sh"]
    h_hip = vk.SPEC["hindleg"]["hip"]
    for s in (-1, 1):
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * (w_sh[0] - 0.06), w_sh[1], w_sh[2] - 0.14),
            size=(0.56, 0.72, 0.44),
            rot_euler=(-0.08, s * 0.26, s * 0.14),
            tile="crimson_plain",
        )
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * (f_sh[0] - 0.32), f_sh[1], f_sh[2] - 0.06),
            size=(0.74, 0.88, 0.84),
            rot_euler=(0.0, s * 0.08, 0.0),
            tile="crimson_plain",
        )
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * (h_hip[0] - 0.32), h_hip[1] + 0.02, h_hip[2] - 0.08),
            size=(0.74, 0.94, 0.86),
            rot_euler=(0.0, s * 0.06, 0.0),
            tile="crimson_magma_b",
        )

    # 8. 9 Tall, chunky, overlapping dark-purple dorsal fin plates along the arched back
    torso_spikes = [
        (-2.36, 4.00, 0.80, 0.66, 1.38, (0.0, 0.56, 0.83)),
        (-1.82, 3.96, 0.82, 0.68, 1.44, (0.0, 0.58, 0.81)),
        (-1.26, 3.88, 0.82, 0.68, 1.40, (0.0, 0.60, 0.80)),
        (-0.70, 3.76, 0.78, 0.64, 1.32, (0.0, 0.62, 0.78)),
        (-0.14, 3.62, 0.74, 0.62, 1.24, (0.0, 0.64, 0.77)),
        ( 0.40, 3.44, 0.70, 0.60, 1.18, (0.0, 0.66, 0.75)),
        ( 0.92, 3.24, 0.66, 0.56, 1.12, (0.0, 0.68, 0.73)),
        ( 1.42, 3.00, 0.62, 0.54, 1.06, (0.0, 0.70, 0.71)),
        ( 1.88, 2.74, 0.58, 0.52, 1.00, (0.0, 0.72, 0.69)),
    ]
    for sy, sz, w, d, h, dv in torso_spikes:
        vk.add_dorsal_spike(
            bm, uv, uv_reg,
            base_pos=(0.0, sy, sz),
            dir_vec=dv,
            width=w, depth=d, height=h,
            tile="spine_purple",
        )

    return [vk.finish_bm("CrimsonDragon_torso", bm, mat)]


def build_neck(mat, uv_reg):
    """Build extended S-curved muscular CrimsonDragon_neck lifting head clear of chest."""
    bm, uv = vk.make_bm()
    nsp = vk.SPEC["neck"]
    p0 = Vector(nsp["p0"])  # (0, -2.55, 3.60)
    p1 = Vector(nsp["p1"])  # (0, -3.55, 4.65)
    p2 = Vector(nsp["p2"])  # (0, -4.45, 5.65)

    # 1. Muscular S-curved crimson neck core bridging smoothly to elevated head
    vk.add_px_taper(
        bm, uv, uv_reg,
        pts=[
            p0 + Vector((0.0,  0.34,  0.04)),
            p0 + Vector((0.0,  0.02,  0.14)),
            p1 + Vector((0.0,  0.04,  0.14)),
            p2 + Vector((0.0,  0.02,  0.12)),
            p2 + Vector((0.0, -0.34,  0.16)),
        ],
        radii=[
            (1.08, 0.88),
            (1.02, 0.82),
            (0.92, 0.74),
            (0.84, 0.68),
            (0.78, 0.64),
        ],
        tile="crimson_plain",
        sides=4,
        cap_ends=True,
        up_hint=Vector((0, 0, 1)),
    )

    # 2. Segmented throat continuation rising cleanly from chest_lava up under jaw hinge
    _add_uv_prism(
        bm, uv, uv_reg,
        stations=[
            (0.80, -3.02, 3.44, 0.64, -2.38, 3.66),
            (0.66, -3.76, 3.94, 0.54, -3.18, 4.22),
            (0.48, -4.46, 4.46, 0.42, -3.98, 4.70),
        ],
        front_tile="belly_lava",
        side_tile="crimson_magma",
        back_tile="crimson_plain",
        cap_tile="crimson_plain",
        v_stops=[0.0, 0.48, 0.96],
    )

    # 3. Layered crimson side neck armor plates (3 shingled bands per side)
    neck_side_plates = [
        (0.82, -2.74, 3.74, (0.44, 0.78, 1.02), (-0.64, 0.14, -0.10), "crimson_magma"),
        (0.74, -3.38, 4.26, (0.42, 0.76, 0.96), (-0.64, 0.14, -0.10), "crimson_magma_d"),
        (0.68, -4.02, 4.78, (0.38, 0.72, 0.88), (-0.60, 0.12, -0.10), "crimson_plain"),
    ]
    for s in (-1, 1):
        for px, py, pz, sz, (rx, ry, rz), tile in neck_side_plates:
            vk.add_px_box(
                bm, uv, uv_reg,
                center=(s * px, py, pz),
                size=sz,
                rot_euler=(rx, s * ry, s * rz),
                tile=tile,
            )

    # 4. Compact beveled royal-purple dorsal neck armor bridge
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(0.0, -2.92, 4.16),
        size=(0.74, 1.16, 0.38),
        rot_euler=(-0.64, 0.0, 0.0),
        tile="obsidian_purple",
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(0.0, -3.76, 4.86),
        size=(0.72, 1.16, 0.38),
        rot_euler=(-0.58, 0.0, 0.0),
        tile="obsidian_purple",
    )

    # 5. 6 overlapping royal-purple dorsal neck crest spikes matching reference silhouette
    neck_spikes = [
        (-2.62, 4.02, 0.68, 0.58, 0.84, (0.0, 0.56, 0.83)),
        (-3.00, 4.30, 0.66, 0.56, 0.84, (0.0, 0.54, 0.84)),
        (-3.38, 4.58, 0.64, 0.54, 0.84, (0.0, 0.52, 0.85)),
        (-3.76, 4.88, 0.62, 0.52, 0.82, (0.0, 0.50, 0.87)),
        (-4.12, 5.16, 0.60, 0.50, 0.80, (0.0, 0.48, 0.88)),
        (-4.46, 5.42, 0.56, 0.46, 0.76, (0.0, 0.46, 0.89)),
    ]
    for sy, sz, w, d, h, dv in neck_spikes:
        vk.add_dorsal_spike(
            bm, uv, uv_reg,
            base_pos=(0.0, sy, sz),
            dir_vec=dv,
            width=w, depth=d, height=h,
            tile="spine_purple",
        )

    return [vk.finish_bm("CrimsonDragon_neck", bm, mat)]


def build_head_and_jaw(mat, uv_reg):
    """Build fierce CrimsonDragon_head (tapered snout, 4 stepped flared horns) and CrimsonDragon_jaw."""
    hsp = vk.SPEC["head"]
    hinge = Vector(hsp["jaw_hinge"])  # (0.0, -4.70, 5.10)

    # ==========================================================================
    # A. HEAD
    # ==========================================================================
    bm_h, uv_h = vk.make_bm()

    # 1. Elevated rear cranium & upper occiput cap (cranium_c = (0, -4.82, 5.18))
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -4.82, 5.19),
        size=(1.60, 1.28, 1.10),
        rot_euler=(0.06, 0.0, 0.0),
        face_tiles={
            "front":  "crimson_plain",
            "back":   "obsidian_purple",
            "left":   "crimson_magma",
            "right":  "crimson_magma",
            "top":    "obsidian_purple",
            "bottom": "mouth_dark",
        },
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -4.74, 5.74),
        size=(1.28, 1.12, 0.46),
        rot_euler=(0.10, 0.0, 0.0),
        tile="obsidian_purple",
    )

    # 2. Tapered, angular snout (narrowed ~22% in Front, tip_y = -6.95)
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -5.70, 5.09),
        size=(1.16, 0.92, 0.78),
        rot_euler=(0.06, 0.0, 0.0),
        face_tiles={
            "front":  "crimson_plain",
            "back":   "crimson_plain",
            "left":   "crimson_magma_b",
            "right":  "crimson_magma_b",
            "top":    "obsidian_purple",
            "bottom": "mouth_dark",
        },
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -6.44, 5.02),
        size=(0.98, 0.84, 0.56),
        rot_euler=(0.04, 0.0, 0.0),
        face_tiles={
            "front":  "head_front",
            "back":   "crimson_plain",
            "right":  "head_side",
            "left":   "head_side",
            "top":    "crimson_plain",
            "bottom": "mouth_dark",
        },
        face_opts={"left": {"flip_u": True}},
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -6.64, 4.86),
        size=(0.92, 0.64, 0.25),
        rot_euler=(0.04, 0.0, 0.0),
        tile="crimson_plain",
        face_tiles={"bottom": "mouth_dark"},
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -6.36, 5.33),
        size=(0.74, 0.68, 0.20),
        rot_euler=(0.06, 0.0, 0.0),
        tile="obsidian_purple",
    )

    # 3. Tapered upper lip rails, dark mouth roof & throat back-wall
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -6.80, 4.74),
        size=(0.84, 0.28, 0.15),
        rot_euler=(0.04, 0.0, 0.0),
        tile="crimson_plain",
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -5.90, 4.72),
        size=(0.84, 1.88, 0.17),
        rot_euler=(0.04, 0.0, 0.0),
        tile="mouth_dark",
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -4.84, 4.58),
        size=(1.08, 0.86, 0.76),
        tile="mouth_dark",
    )
    for s in (-1, 1):
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.43, -5.98, 4.74),
            size=(0.19, 1.72, 0.17),
            rot_euler=(0.04, 0.0, s * 0.06),
            tile="crimson_plain",
        )

    # 4. Stepped royal-purple nasal ridge + crisp nasal crest bumps
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -6.22, 5.44),
        size=(0.56, 0.58, 0.19),
        rot_euler=(-0.06, 0.0, 0.0),
        tile="obsidian_purple",
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -5.74, 5.56),
        size=(0.64, 0.68, 0.22),
        rot_euler=(-0.10, 0.0, 0.0),
        tile="obsidian_purple",
    )
    vk.add_dorsal_spike(
        bm_h, uv_h, uv_reg,
        base_pos=(0.0, -6.26, 5.48),
        dir_vec=(0.0, 0.42, 0.91),
        width=0.36, depth=0.34, height=0.40,
        tile="spine_purple",
    )

    # 5. Sleek angled fiery eye slits tightly framed by heavy stepped dark-purple brow ridges
    for s in (-1, 1):
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.54, -5.74, 5.23),
            size=(0.34, 0.52, 0.22),
            rot_euler=(math.radians(24), s * math.radians(-16), s * math.radians(-22)),
            tile="mouth_dark",
        )
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.60, -5.76, 5.23),
            size=(0.24, 0.38, 0.12),
            rot_euler=(math.radians(24), s * math.radians(-18), s * math.radians(-22)),
            tile="lava_core",
        )
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.60, -5.68, 4.99),
            size=(0.25, 0.64, 0.26),
            rot_euler=(math.radians(8), s * math.radians(-6), s * math.radians(-10)),
            tile="crimson_magma",
        )
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.50, -5.70, 5.37),
            size=(0.46, 0.84, 0.17),
            rot_euler=(math.radians(26), s * math.radians(-20), s * math.radians(-18)),
            face_tiles={
                "front":  "crimson_plain",
                "back":   "crimson_plain",
                "left":   "crimson_plain",
                "right":  "crimson_plain",
                "top":    "obsidian_purple",
                "bottom": "mouth_dark",
            },
        )
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.48, -5.32, 5.58),
            size=(0.52, 0.88, 0.22),
            rot_euler=(math.radians(20), s * math.radians(-16), s * math.radians(-12)),
            tile="obsidian_purple",
        )
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.76, -4.86, 5.38),
            size=(0.35, 0.76, 0.40),
            rot_euler=(0.06, s * -0.10, s * -0.12),
            tile="crimson_plain",
        )

    # 6. Bold broad dark-purple crown crest plates nestled evenly between the upper horns
    crown_center_spikes = [
        (-5.60, 5.64, 0.58, 0.46, 0.72, (0.0, 0.34, 0.94)),
        (-5.14, 5.82, 0.66, 0.52, 0.88, (0.0, 0.40, 0.92)),
        (-4.66, 5.90, 0.70, 0.54, 0.92, (0.0, 0.44, 0.90)),
    ]
    for sy, sz, w, d, h, dv in crown_center_spikes:
        vk.add_dorsal_spike(
            bm_h, uv_h, uv_reg,
            base_pos=(0.0, sy, sz),
            dir_vec=dv,
            width=w, depth=d, height=h,
            tile="spine_purple",
        )
    for s in (-1, 1):
        vk.add_dorsal_spike(
            bm_h, uv_h, uv_reg,
            base_pos=(s * 0.42, -5.10, 5.78),
            dir_vec=(s * 0.24, 0.40, 0.88),
            width=0.50, depth=0.42, height=0.84,
            tile="spine_purple",
        )
        vk.add_dorsal_spike(
            bm_h, uv_h, uv_reg,
            base_pos=(s * 0.48, -4.62, 5.82),
            dir_vec=(s * 0.26, 0.44, 0.86),
            width=0.52, depth=0.44, height=0.88,
            tile="spine_purple",
        )

    # 7. Compact sculpted crimson cheek armor behind jaw hinge
    for s in (-1, 1):
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.74, -4.98, 4.86),
            size=(0.38, 0.76, 0.46),
            rot_euler=(0.05, s * 0.10, s * 0.16),
            tile="crimson_magma",
        )
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.78, -4.82, 4.64),
            size=(0.35, 0.64, 0.38),
            rot_euler=(-0.04, 0.0, s * 0.18),
            tile="crimson_plain",
        )

    # 8. 4 STEPPED BACKWARD-SWEPT & OUTWARD-FLARED IVORY HORNS (~30 deg elevation)
    for s in (-1, 1):
        u_pts = [
            Vector((s * 0.76, -4.82, 5.56)),
            Vector((s * 1.42, -4.22, 5.70)),
            Vector((s * 1.92, -3.50, 6.02)),
            Vector((s * 1.92, -2.80, 6.50)),
            Vector((s * 1.66, -2.44, 7.04)),
        ]
        u_tang0 = (u_pts[1] - u_pts[0]).normalized()
        vk.add_px_box_along(
            bm_h, uv_h, uv_reg,
            center=u_pts[0] + u_tang0 * 0.10,
            fwd_vec=u_tang0,
            size_w_l_h=(0.60, 0.44, 0.60),
            tile="crimson_plain",
            face_tiles={"top": "obsidian_purple", "back": "obsidian_purple"},
        )
        vk.add_px_box_along(
            bm_h, uv_h, uv_reg,
            center=u_pts[0] + u_tang0 * 0.32,
            fwd_vec=u_tang0,
            size_w_l_h=(0.54, 0.32, 0.54),
            tile="obsidian_purple",
            face_tiles={"top": "spine_purple"},
        )
        vk.add_px_taper(
            bm_h, uv_h, uv_reg,
            pts=u_pts,
            radii=[
                (0.35, 0.35),
                (0.31, 0.31),
                (0.26, 0.26),
                (0.19, 0.19),
                (0.058, 0.058),
            ],
            tile="horn_bone",
            sides=4,
            cap_ends=True,
            up_hint=Vector((0, 0, 1)),
        )

        l_pts = [
            Vector((s * 0.78, -4.80, 4.88)),
            Vector((s * 1.36, -4.24, 4.86)),
            Vector((s * 1.76, -3.58, 5.04)),
            Vector((s * 1.80, -2.98, 5.42)),
            Vector((s * 1.60, -2.60, 5.84)),
        ]
        l_tang0 = (l_pts[1] - l_pts[0]).normalized()
        vk.add_px_box_along(
            bm_h, uv_h, uv_reg,
            center=l_pts[0] + l_tang0 * 0.08,
            fwd_vec=l_tang0,
            size_w_l_h=(0.46, 0.38, 0.46),
            tile="crimson_plain",
            face_tiles={"top": "obsidian_purple"},
        )
        vk.add_px_box_along(
            bm_h, uv_h, uv_reg,
            center=l_pts[0] + l_tang0 * 0.26,
            fwd_vec=l_tang0,
            size_w_l_h=(0.42, 0.26, 0.42),
            tile="obsidian_purple",
            face_tiles={"top": "spine_purple"},
        )
        vk.add_px_taper(
            bm_h, uv_h, uv_reg,
            pts=l_pts,
            radii=[
                (0.25, 0.25),
                (0.23, 0.23),
                (0.19, 0.19),
                (0.135, 0.135),
                (0.046, 0.046),
            ],
            tile="horn_bone",
            sides=4,
            cap_ends=True,
            up_hint=Vector((0, 0, 1)),
        )

    # 9. Bold staggered triangular upper dragon fangs
    upper_teeth = [
        (0.15, -6.84, 0.30, 0.105, 0.04),
        (0.36, -6.68, 0.54, 0.150, 0.06),
        (0.41, -6.32, 0.34, 0.115, 0.08),
        (0.44, -5.98, 0.38, 0.120, 0.10),
        (0.46, -5.66, 0.32, 0.108, 0.10),
        (0.48, -5.34, 0.34, 0.112, 0.12),
        (0.50, -5.04, 0.26, 0.098, 0.14),
    ]
    for s in (-1, 1):
        for tx, ty, th, tr, tdy in upper_teeth:
            base = Vector((s * tx, ty, 4.70))
            d = Vector((0.0, tdy, -1.0)).normalized()
            vk.add_px_taper(
                bm_h, uv_h, uv_reg,
                pts=[
                    base - d * 0.05,
                    base + d * (th * 0.42),
                    base + d * th,
                ],
                radii=[(tr, tr), (tr * 0.54, tr * 0.54), (0.018, 0.018)],
                tile="tooth_white",
                sides=4,
                cap_ends=True,
                up_hint=Vector((0, -1, 0)),
            )

    head_obj = vk.finish_bm("CrimsonDragon_head", bm_h, mat)

    # ==========================================================================
    # B. ARTICULATED LOWER JAW (tapered, ~15.5 deg open snarl around hinge)
    # ==========================================================================
    bm_j, uv_j = vk.make_bm()

    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -0.22, -0.06),
        size=(1.08, 0.68, 0.36),
        tile="crimson_plain",
    )
    for s in (-1, 1):
        vk.add_px_box(
            bm_j, uv_j, uv_reg,
            center=(s * 0.36, -1.20, -0.10),
            size=(0.28, 1.88, 0.30),
            rot_euler=(0.0, 0.0, s * 0.08),
            tile="crimson_magma",
        )
    # Tapered shorter chin (local Y = -2.26 -> world Y ~ -6.96)
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -2.14, -0.10),
        size=(0.82, 0.48, 0.28),
        tile="crimson_magma_b",
    )
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -1.96, -0.24),
        size=(0.64, 0.56, 0.16),
        rot_euler=(-0.12, 0.0, 0.0),
        tile="obsidian_purple",
    )

    # Dark inner jaw floor & stepped tongue
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -1.16, -0.12),
        size=(0.68, 1.78, 0.18),
        tile="mouth_dark",
    )
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -1.06, -0.02),
        size=(0.42, 1.24, 0.14),
        rot_euler=(-0.05, 0.0, 0.0),
        tile="mouth_dark",
    )

    # Staggered lower triangular dragon fangs interlocking cleanly between upper fangs
    lower_teeth = [
        (0.12, -2.22, 0.28, 0.095, -0.06),
        (0.30, -2.02, 0.48, 0.138, -0.08),
        (0.35, -1.70, 0.32, 0.105, -0.04),
        (0.38, -1.38, 0.36, 0.112, -0.02),
        (0.40, -1.06, 0.30, 0.100,  0.00),
        (0.42, -0.74, 0.32, 0.102,  0.04),
        (0.44, -0.44, 0.24, 0.088,  0.06),
    ]
    for s in (-1, 1):
        for tx, ty, th, tr, tdy in lower_teeth:
            base = Vector((s * tx, ty, 0.02))
            d = Vector((0.0, tdy, 1.0)).normalized()
            vk.add_px_taper(
                bm_j, uv_j, uv_reg,
                pts=[
                    base - d * 0.05,
                    base + d * (th * 0.42),
                    base + d * th,
                ],
                radii=[(tr, tr), (tr * 0.54, tr * 0.54), (0.018, 0.018)],
                tile="tooth_white",
                sides=4,
                cap_ends=True,
                up_hint=Vector((0, -1, 0)),
            )

    xf_jaw = (
        Matrix.Translation(hinge)
        @ Euler((math.radians(15.5), 0.0, 0.0), "XYZ").to_matrix().to_4x4()
    )
    bmesh.ops.transform(bm_j, matrix=xf_jaw, verts=bm_j.verts)
    jaw_obj = vk.finish_bm("CrimsonDragon_jaw", bm_j, mat)

    return ([head_obj], [jaw_obj])
