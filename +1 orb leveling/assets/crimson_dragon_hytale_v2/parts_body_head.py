"""
Sculptor A: Torso, Neck, Head & Jaw (with 4 Backward-Swept Flared Horns)
for CrimsonDragon_Hytale V2 (R2).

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

    Splitting along X=0 (fc, bc) guarantees strictly mirror-symmetric triangulation
    so vertical sternum/belly molten seams stay dead-straight (zero bottom kink!).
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
    """Build wide, low-slung, muscular CrimsonDragon_torso using vk.SPEC['torso']."""
    bm, uv = vk.make_bm()
    sp = vk.SPEC["torso"]
    chest_c = sp["chest_c"]
    waist_c = sp["waist_c"]

    # 1. Core torso masses (wider ribcage, lower belly depth, tucked cleanly behind chest_lava)
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(0.0, chest_c[1] + 0.45, chest_c[2] + 0.02),
        size=(3.18, 2.25, 2.38),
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
        center=(0.0, -2.02, 1.56),
        size=(2.56, 1.85, 1.32),
        tile="crimson_plain",
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(0.0, waist_c[1], waist_c[2] + 0.04),
        size=(2.88, 2.30, 2.10),
        face_tiles={
            "front":  "crimson_plain",
            "back":   "crimson_plain",
            "left":   "crimson_magma_b",
            "right":  "crimson_magma_b",
            "top":    "crimson_plain",
            "bottom": "crimson_plain",
        },
    )
    # Tapered crimson pelvis core narrowing cleanly inside tail_1 socket (zero exposed groin block!)
    vk.add_px_taper(
        bm, uv, uv_reg,
        pts=[
            (0.0, 0.25, 2.38),
            (0.0, 1.30, 2.36),
            (0.0, 2.08, 2.32),
        ],
        radii=[
            (1.76, 1.34),
            (1.52, 1.18),
            (1.18, 0.96),
        ],
        tile="crimson_plain",
        sides=4,
        cap_ends=True,
        up_hint=Vector((0, 0, 1)),
    )
    # Protective rear crimson pelvis armor plate (hides belly seam in Back view)
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(0.0, 1.86, 1.88),
        size=(1.92, 0.68, 0.94),
        rot_euler=(-0.18, 0.0, 0.0),
        tile="crimson_plain",
        face_tiles={"top": "obsidian_purple"},
    )

    # 2. Bold forward-pushed V-chevron chest_lava brisket (Z = 0.72 .. 3.72, Y forward to -3.76)
    _add_uv_prism(
        bm, uv, uv_reg,
        stations=[
            (0.84, -2.56, 0.72, 0.74, -1.96, 1.32),  # Low crouched chest keel meeting belly
            (1.26, -3.76, 2.10, 1.06, -2.86, 2.34),  # Bold forward-pushed brisket
            (1.26, -3.44, 3.72, 1.04, -2.62, 3.48),  # Upper sternum joining throat cleanly
        ],
        front_tile="chest_lava",
        side_tile="crimson_magma",
        back_tile="crimson_plain",
        cap_tile="crimson_plain",
        v_stops=[0.0, 0.36, 0.72],
    )

    # 3. Clean symmetric crimson pectoral armor plates framing chest_lava (no cluttered corner cubes!)
    for s in (-1, 1):
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * 1.46, -2.96, 3.16),
            size=(0.86, 0.92, 0.82),
            rot_euler=(0.14, s * -0.18, s * 0.24),
            tile="crimson_magma",
        )
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * 1.38, -2.98, 2.26),
            size=(0.84, 0.94, 0.82),
            rot_euler=(0.24, s * -0.18, s * 0.30),
            tile="crimson_magma_b",
        )
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * 1.10, -2.56, 1.46),
            size=(0.78, 0.86, 0.66),
            rot_euler=(0.36, s * -0.20, s * 0.28),
            tile="crimson_plain",
        )

    # 4. Low-slung segmented belly_lava underside (Z = 0.68 .. 0.76, safely above Z=0 during Idle heave)
    _add_uv_prism(
        bm, uv, uv_reg,
        stations=[
            (0.72,  1.66, 1.36, 0.86,  1.66, 2.12),  # Tucked cleanly up inside pelvis (hidden in Back view!)
            (1.12,  0.34, 0.72, 1.24,  0.34, 1.94),  # Rear-mid belly
            (1.14, -1.08, 0.68, 1.24, -1.08, 1.94),  # Front-mid belly
            (0.82, -2.52, 0.72, 0.96, -2.10, 1.84),  # Front join behind chest keel
        ],
        front_tile="belly_lava",
        side_tile="crimson_plain",
        back_tile="crimson_plain",
        cap_tile="crimson_plain",
        v_stops=[0.0, 0.34, 0.70, 1.0],
    )

    # 5. Broad, muscular crimson back flanks & 2-tier rib armor (restores crimson balance in Back & Top!)
    rib_plates = [
        # Muscular upper crimson back shoulders/flanks visible in Top & Back views
        (1.24, -2.00, 3.22, (0.64, 1.06, 0.66), ( 0.08,  0.22, -0.06), "crimson_magma"),
        (1.18, -0.82, 3.12, (0.62, 1.12, 0.64), (-0.04,  0.24, -0.08), "crimson_plain"),
        (1.10,  0.38, 2.98, (0.58, 1.08, 0.62), (-0.08,  0.24, -0.10), "crimson_magma_b"),
        (0.98,  1.42, 2.86, (0.52, 0.92, 0.58), (-0.12,  0.22, -0.14), "crimson_plain"),
        # Mid rib tier
        (1.52, -1.90, 2.48, (0.42, 0.76, 0.82), ( 0.20,  0.14, -0.06), "crimson_magma"),
        (1.44, -1.12, 2.42, (0.40, 0.76, 0.78), ( 0.18,  0.14, -0.08), "crimson_plain"),
        (1.36, -0.34, 2.36, (0.38, 0.76, 0.74), ( 0.14,  0.14, -0.08), "crimson_magma_b"),
        (1.26,  0.44, 2.32, (0.34, 0.74, 0.70), ( 0.10,  0.12, -0.10), "crimson_plain"),
        # Lower flank scale tier down toward low belly
        (1.40, -1.78, 1.62, (0.40, 0.78, 0.82), ( 0.20,  0.18, -0.06), "crimson_plain"),
        (1.34, -1.00, 1.56, (0.38, 0.78, 0.78), ( 0.18,  0.18, -0.08), "crimson_magma_b"),
        (1.28, -0.22, 1.54, (0.36, 0.78, 0.74), ( 0.14,  0.18, -0.08), "crimson_magma"),
        (1.18,  0.56, 1.58, (0.32, 0.74, 0.68), ( 0.10,  0.16, -0.10), "crimson_plain"),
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

    # 6. Narrower royal dark-purple dorsal spine ridge (lets muscular crimson back flanks breathe!)
    dorsal_caps = [
        ((0.0, -2.38, 3.84), (1.18, 1.24, 0.46), ( 0.08, 0.0, 0.0)),
        ((0.0, -1.16, 3.74), (1.12, 1.26, 0.44), (-0.06, 0.0, 0.0)),
        ((0.0,  0.08, 3.52), (1.02, 1.26, 0.42), (-0.10, 0.0, 0.0)),
        ((0.0,  1.26, 3.26), (0.88, 1.20, 0.40), (-0.14, 0.0, 0.0)),
    ]
    for c, sz, rot in dorsal_caps:
        vk.add_px_box(bm, uv, uv_reg, center=c, size=sz, rot_euler=rot, tile="obsidian_purple")

    flank_dorsal = [
        (0.58, -2.30, 3.70, (0.44, 0.96, 0.34), ( 0.08, 0.24, -0.12)),
        (0.54, -1.08, 3.60, (0.44, 0.98, 0.34), (-0.06, 0.26, -0.10)),
        (0.48,  0.14, 3.40, (0.40, 0.94, 0.32), (-0.08, 0.26, -0.10)),
        (0.42,  1.24, 3.16, (0.34, 0.88, 0.30), (-0.12, 0.24, -0.14)),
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

    # 7. Scapula wing-mount sockets & shoulder/hip sockets
    w_sh = vk.SPEC["wing"]["sh"]
    f_sh = vk.SPEC["foreleg"]["sh"]
    h_hip = vk.SPEC["hindleg"]["hip"]
    for s in (-1, 1):
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * (w_sh[0] + 0.02), w_sh[1], w_sh[2] - 0.22),
            size=(0.72, 0.88, 0.56),
            rot_euler=(-0.10, s * 0.24, s * 0.14),
            tile="crimson_magma",
        )
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * w_sh[0], w_sh[1], w_sh[2]),
            size=(0.56, 0.72, 0.44),
            rot_euler=(-0.16, s * 0.26, s * 0.16),
            tile="obsidian_purple",
        )
        # Shoulder socket seating into foreleg_L/R
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * (f_sh[0] - 0.36), f_sh[1], f_sh[2] - 0.08),
            size=(0.82, 0.96, 0.92),
            rot_euler=(0.0, s * 0.08, 0.0),
            tile="crimson_plain",
        )
        # Pelvis hip socket seating into hindleg_L/R
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * (h_hip[0] - 0.36), h_hip[1] + 0.02, h_hip[2] - 0.08),
            size=(0.82, 1.04, 0.96),
            rot_euler=(0.0, s * 0.06, 0.0),
            tile="crimson_magma_b",
        )

    # 8. 9 Tall, chunky, overlapping dark-purple dorsal fin plates along the arched back
    torso_spikes = [
        (-2.54, 3.92, 0.82, 0.66, 1.38, (0.0, 0.56, 0.83)),
        (-1.96, 3.90, 0.84, 0.68, 1.44, (0.0, 0.58, 0.81)),
        (-1.38, 3.84, 0.84, 0.68, 1.42, (0.0, 0.60, 0.80)),
        (-0.80, 3.74, 0.80, 0.64, 1.34, (0.0, 0.62, 0.78)),
        (-0.22, 3.62, 0.76, 0.62, 1.26, (0.0, 0.64, 0.77)),
        ( 0.36, 3.48, 0.72, 0.60, 1.20, (0.0, 0.66, 0.75)),
        ( 0.92, 3.34, 0.68, 0.58, 1.14, (0.0, 0.68, 0.73)),
        ( 1.46, 3.18, 0.64, 0.56, 1.08, (0.0, 0.70, 0.71)),
        ( 1.96, 3.00, 0.60, 0.54, 1.02, (0.0, 0.72, 0.69)),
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
    """Build thick, elevated, arched CrimsonDragon_neck using vk.SPEC['neck']."""
    bm, uv = vk.make_bm()
    nsp = vk.SPEC["neck"]
    p0 = Vector(nsp["p0"])  # (0, -2.80, 3.45)
    p1 = Vector(nsp["p1"])  # (0, -3.75, 4.25)
    p2 = Vector(nsp["p2"])  # (0, -4.55, 4.95)

    # 1. Thick muscular crimson neck core bridging smoothly to elevated head
    vk.add_px_taper(
        bm, uv, uv_reg,
        pts=[
            p0 + Vector((0.0,  0.34,  0.14)),
            p0 + Vector((0.0,  0.02,  0.22)),
            p1 + Vector((0.0,  0.02,  0.20)),
            p2 + Vector((0.0,  0.00,  0.16)),
            p2 + Vector((0.0, -0.32,  0.16)),
        ],
        radii=[
            (1.16, 0.88),
            (1.12, 0.84),
            (1.02, 0.78),
            (0.92, 0.72),
            (0.84, 0.68),
        ],
        tile="crimson_plain",
        sides=4,
        cap_ends=True,
        up_hint=Vector((0, 0, 1)),
    )

    # 2. Seamless continuation of chest_lava throat plates curving up under jaw hinge
    _add_uv_prism(
        bm, uv, uv_reg,
        stations=[
            (0.92, -3.40, 3.34, 0.68, -2.70, 3.68),
            (0.72, -4.16, 3.76, 0.58, -3.52, 4.18),
            (0.52, -4.84, 4.24, 0.44, -4.34, 4.56),
        ],
        front_tile="chest_lava",
        side_tile="crimson_magma",
        back_tile="crimson_plain",
        cap_tile="crimson_plain",
        v_stops=[0.72, 0.86, 1.0],
    )

    # 3. Layered crimson side neck armor plates (3 shingled bands per side)
    neck_side_plates = [
        (0.90, -3.02, 3.82, (0.48, 0.84, 1.12), (-0.54, 0.14, -0.10), "crimson_magma"),
        (0.82, -3.66, 4.30, (0.46, 0.80, 1.04), (-0.54, 0.14, -0.10), "crimson_magma_b"),
        (0.76, -4.28, 4.76, (0.42, 0.76, 0.96), (-0.52, 0.12, -0.10), "crimson_plain"),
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

    # 4. Compact royal-purple dorsal neck armor bridge
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(0.0, -3.26, 4.38),
        size=(1.04, 1.24, 0.46),
        rot_euler=(-0.58, 0.0, 0.0),
        tile="obsidian_purple",
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(0.0, -4.08, 4.98),
        size=(0.98, 1.18, 0.44),
        rot_euler=(-0.56, 0.0, 0.0),
        tile="obsidian_purple",
    )

    # 5. 5 tall dense royal-purple dorsal neck fin plates curving smoothly up to skull crown
    neck_spikes = [
        (-2.96, 4.34, 0.78, 0.66, 1.32, (0.0, 0.54, 0.84)),
        (-3.38, 4.64, 0.76, 0.64, 1.30, (0.0, 0.54, 0.84)),
        (-3.80, 4.94, 0.74, 0.62, 1.28, (0.0, 0.52, 0.85)),
        (-4.22, 5.24, 0.72, 0.60, 1.26, (0.0, 0.50, 0.87)),
        (-4.62, 5.52, 0.68, 0.58, 1.22, (0.0, 0.48, 0.88)),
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
    """Build fierce CrimsonDragon_head (with 4 backward-swept flared horns) and articulated CrimsonDragon_jaw."""
    hsp = vk.SPEC["head"]
    hinge = Vector(hsp["jaw_hinge"])  # (0.0, -4.75, 4.44)

    # ==========================================================================
    # A. HEAD
    # ==========================================================================
    bm_h, uv_h = vk.make_bm()

    # 1. Elevated rear cranium & upper occiput cap
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -5.05, 5.20),
        size=(1.76, 1.30, 1.12),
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
        center=(0.0, -4.95, 5.74),
        size=(1.40, 1.14, 0.48),
        rot_euler=(0.10, 0.0, 0.0),
        tile="obsidian_purple",
    )

    # 2. Shortened, chamfered/stepped snout (tip_y = -6.98 instead of -7.55)
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -5.90, 5.10),
        size=(1.42, 0.88, 0.82),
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
    # Main snout block (front at Y = -6.90)
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -6.54, 5.04),
        size=(1.28, 0.72, 0.62),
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
    # Stepped chamfered lower muzzle lip (front at Y = -6.98)
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -6.72, 4.86),
        size=(1.18, 0.52, 0.28),
        rot_euler=(0.04, 0.0, 0.0),
        tile="crimson_plain",
        face_tiles={"bottom": "mouth_dark"},
    )
    # Stepped chamfered upper muzzle cap (front recessed to Y = -6.78, no flat vertical front!)
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -6.48, 5.36),
        size=(0.98, 0.60, 0.22),
        rot_euler=(0.06, 0.0, 0.0),
        tile="obsidian_purple",
    )

    # 3. Upper lip rails, dark textured mouth roof & throat back-wall
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -6.86, 4.74),
        size=(1.08, 0.24, 0.16),
        rot_euler=(0.04, 0.0, 0.0),
        tile="crimson_plain",
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -6.02, 4.72),
        size=(1.06, 1.72, 0.18),
        rot_euler=(0.04, 0.0, 0.0),
        tile="mouth_dark",
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -5.06, 4.56),
        size=(1.20, 0.88, 0.82),
        tile="mouth_dark",
    )
    for s in (-1, 1):
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.54, -6.10, 4.74),
            size=(0.24, 1.56, 0.18),
            rot_euler=(0.04, 0.0, s * 0.04),
            tile="crimson_plain",
        )

    # 4. Stepped royal-purple nasal ridge (NO isolated rhino nose-tip spike!)
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -6.34, 5.48),
        size=(0.74, 0.52, 0.20),
        rot_euler=(-0.06, 0.0, 0.0),
        tile="obsidian_purple",
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -5.92, 5.58),
        size=(0.78, 0.64, 0.24),
        rot_euler=(-0.10, 0.0, 0.0),
        tile="obsidian_purple",
    )

    # 5. Fierce aggressively slanted orange-yellow eyes under overhanging angled angry brows
    for s in (-1, 1):
        # Deep dark socket slanted steeply downward toward the snout (-Y)
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.68, -5.84, 5.26),
            size=(0.36, 0.54, 0.26),
            rot_euler=(math.radians(24), s * math.radians(-16), s * math.radians(-22)),
            tile="mouth_dark",
        )
        # Glowing slanted lava_core eye slit angled fiercely downward toward snout
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.74, -5.86, 5.26),
            size=(0.28, 0.42, 0.16),
            rot_euler=(math.radians(24), s * math.radians(-18), s * math.radians(-22)),
            tile="lava_core",
        )
        # Cheekbone crimson scale bridge seating cleanly under eye socket
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.72, -5.80, 5.00),
            size=(0.26, 0.64, 0.30),
            rot_euler=(math.radians(6), s * math.radians(-4), s * math.radians(-8)),
            tile="crimson_magma",
        )
        # Heavy overhanging angled crimson+purple brow plate sloping steeply forward-downward
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.60, -5.80, 5.44),
            size=(0.54, 0.88, 0.22),
            rot_euler=(math.radians(28), s * math.radians(-20), s * math.radians(-16)),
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
            center=(s * 0.58, -5.42, 5.66),
            size=(0.58, 0.92, 0.26),
            rot_euler=(math.radians(20), s * math.radians(-16), s * math.radians(-10)),
            tile="obsidian_purple",
        )
        # Temple bridge framing upper horn socket
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.86, -5.06, 5.40),
            size=(0.40, 0.82, 0.44),
            rot_euler=(0.06, s * -0.10, s * -0.12),
            tile="crimson_plain",
        )

    # 6. Scaled-up central 3-spike forehead crown + royal flanking crown spikes
    crown_center_spikes = [
        (-5.70, 5.68, 0.58, 0.48, 0.96, (0.0, 0.34, 0.94)),
        (-5.24, 5.84, 0.68, 0.54, 1.28, (0.0, 0.40, 0.92)),
        (-4.76, 5.92, 0.72, 0.56, 1.42, (0.0, 0.46, 0.89)),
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
            base_pos=(s * 0.44, -5.22, 5.80),
            dir_vec=(s * 0.24, 0.42, 0.87),
            width=0.48, depth=0.40, height=0.98,
            tile="spine_purple",
        )
        vk.add_dorsal_spike(
            bm_h, uv_h, uv_reg,
            base_pos=(s * 0.50, -4.74, 5.84),
            dir_vec=(s * 0.26, 0.48, 0.84),
            width=0.52, depth=0.42, height=1.06,
            tile="spine_purple",
        )

    # 7. Compact sculpted crimson cheek armor behind jaw hinge
    for s in (-1, 1):
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.84, -5.18, 4.86),
            size=(0.44, 0.82, 0.50),
            rot_euler=(0.05, s * 0.10, s * 0.16),
            tile="crimson_magma",
        )
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.88, -5.02, 4.66),
            size=(0.40, 0.68, 0.42),
            rot_euler=(-0.04, 0.0, s * 0.18),
            tile="crimson_plain",
        )

    # 8. 4 BACKWARD-SWEPT & WIDELY FLARED IVORY HORNS (35-45 deg sweep back along neck!)
    for s in (-1, 1):
        # Upper Horn Socket (crimson temple flare + thick royal-purple collar)
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.82, -5.08, 5.64),
            size=(0.48, 0.56, 0.44),
            rot_euler=(0.15, s * -0.18, s * 0.24),
            tile="crimson_magma",
        )
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.96, -4.86, 5.72),
            size=(0.48, 0.50, 0.46),
            rot_euler=(0.22, s * -0.22, s * 0.28),
            tile="obsidian_purple",
        )
        # Upper Horn: broad U/lyre flare (X=±2.14) + ~40 deg backward sweep (Y=-4.9 -> -2.56) up to Z=8.08
        vk.add_px_taper(
            bm_h, uv_h, uv_reg,
            pts=[
                (s * 0.90, -4.88, 5.72),
                (s * 1.54, -4.34, 5.88),
                (s * 2.06, -3.68, 6.28),
                (s * 2.14, -3.10, 6.94),
                (s * 1.84, -2.72, 7.56),
                (s * 1.48, -2.56, 8.08),
            ],
            radii=[
                (0.42, 0.42),
                (0.38, 0.38),
                (0.33, 0.33),
                (0.26, 0.26),
                (0.18, 0.18),
                (0.065, 0.065),
            ],
            tile="horn_bone",
            sides=4,
            cap_ends=True,
            up_hint=Vector((0, -1, 0)),
        )

        # Lower Cheek Horn Socket (sculpted dark-purple collar on lower cheek/jawline)
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.88, -5.06, 4.98),
            size=(0.40, 0.50, 0.36),
            rot_euler=(0.06, s * -0.10, s * 0.24),
            tile="crimson_magma",
        )
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 1.02, -4.88, 4.98),
            size=(0.40, 0.46, 0.38),
            rot_euler=(0.08, s * -0.12, s * 0.26),
            tile="obsidian_purple",
        )
        # Lower Cheek Horn: wide parallel sweep back along neck (X=±2.20, Y=-4.96 -> -2.70, Z=6.20)
        vk.add_px_taper(
            bm_h, uv_h, uv_reg,
            pts=[
                (s * 0.98, -4.94, 4.98),
                (s * 1.58, -4.38, 4.94),
                (s * 2.12, -3.74, 5.16),
                (s * 2.20, -3.14, 5.64),
                (s * 2.02, -2.70, 6.20),
            ],
            radii=[
                (0.32, 0.32),
                (0.29, 0.29),
                (0.24, 0.24),
                (0.17, 0.17),
                (0.055, 0.055),
            ],
            tile="horn_bone",
            sides=4,
            cap_ends=True,
            up_hint=Vector((0, -1, 0)),
        )

    # 9. Dense interlocking upper cream fangs (9 chunky triangular teeth per side)
    upper_teeth = [
        (0.17, -6.86, 0.28, 0.095, 0.04),  # front incisor
        (0.45, -6.72, 0.50, 0.145, 0.06),  # prominent front upper canine
        (0.51, -6.44, 0.32, 0.108, 0.08),
        (0.53, -6.22, 0.36, 0.114, 0.10),
        (0.54, -6.00, 0.30, 0.102, 0.10),
        (0.56, -5.78, 0.34, 0.108, 0.12),
        (0.57, -5.56, 0.28, 0.098, 0.12),
        (0.58, -5.36, 0.30, 0.102, 0.14),
        (0.59, -5.16, 0.24, 0.092, 0.14),
    ]
    for s in (-1, 1):
        for tx, ty, th, tr, tdy in upper_teeth:
            base = Vector((s * tx, ty, 4.70))
            d = Vector((0.0, tdy, -1.0)).normalized()
            vk.add_px_taper(
                bm_h, uv_h, uv_reg,
                pts=[
                    base - d * 0.05,
                    base + d * (th * 0.50),
                    base + d * th,
                ],
                radii=[(tr, tr), (tr * 0.62, tr * 0.62), (0.022, 0.022)],
                tile="tooth_white",
                sides=4,
                cap_ends=True,
                up_hint=Vector((0, -1, 0)),
            )

    head_obj = vk.finish_bm("CrimsonDragon_head", bm_h, mat)

    # ==========================================================================
    # B. ARTICULATED LOWER JAW (tucked cleanly, ~12.5 deg snarl around hinge)
    # ==========================================================================
    bm_j, uv_j = vk.make_bm()

    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -0.22, -0.06),
        size=(1.26, 0.68, 0.38),
        tile="crimson_plain",
    )
    for s in (-1, 1):
        vk.add_px_box(
            bm_j, uv_j, uv_reg,
            center=(s * 0.45, -1.04, -0.10),
            size=(0.32, 1.56, 0.32),
            rot_euler=(0.0, 0.0, s * 0.07),
            tile="crimson_magma",
        )
    # Tucked shorter chin (local Y = -1.86 -> world Y ~ -6.75, zero boxy chin drop!)
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -1.86, -0.10),
        size=(1.02, 0.42, 0.30),
        tile="crimson_magma_b",
    )
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -1.72, -0.24),
        size=(0.76, 0.54, 0.16),
        rot_euler=(-0.12, 0.0, 0.0),
        tile="obsidian_purple",
    )

    # Deep dark-textured inner jaw floor & stepped tongue (NO smooth grey plank!)
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -1.02, -0.12),
        size=(0.82, 1.50, 0.18),
        tile="mouth_dark",
    )
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -0.94, -0.02),
        size=(0.48, 1.06, 0.14),
        rot_euler=(-0.05, 0.0, 0.0),
        tile="mouth_dark",
    )

    # Dense interlocking lower cream fangs (9 chunky triangular teeth per side)
    lower_teeth = [
        (0.14, -1.94, 0.25, 0.088, -0.06),
        (0.36, -1.76, 0.44, 0.132, -0.08),
        (0.42, -1.52, 0.30, 0.098, -0.04),
        (0.45, -1.30, 0.34, 0.106, -0.02),
        (0.47, -1.08, 0.29, 0.096,  0.00),
        (0.48, -0.88, 0.31, 0.100,  0.02),
        (0.49, -0.68, 0.26, 0.092,  0.04),
        (0.50, -0.48, 0.27, 0.092,  0.04),
        (0.51, -0.30, 0.22, 0.084,  0.06),
    ]
    for s in (-1, 1):
        for tx, ty, th, tr, tdy in lower_teeth:
            base = Vector((s * tx, ty, 0.02))
            d = Vector((0.0, tdy, 1.0)).normalized()
            vk.add_px_taper(
                bm_j, uv_j, uv_reg,
                pts=[
                    base - d * 0.05,
                    base + d * (th * 0.50),
                    base + d * th,
                ],
                radii=[(tr, tr), (tr * 0.62, tr * 0.62), (0.020, 0.020)],
                tile="tooth_white",
                sides=4,
                cap_ends=True,
                up_hint=Vector((0, -1, 0)),
            )

    xf_jaw = (
        Matrix.Translation(hinge)
        @ Euler((math.radians(12.5), 0.0, 0.0), "XYZ").to_matrix().to_4x4()
    )
    bmesh.ops.transform(bm_j, matrix=xf_jaw, verts=bm_j.verts)
    jaw_obj = vk.finish_bm("CrimsonDragon_jaw", bm_j, mat)

    return ([head_obj], [jaw_obj])
