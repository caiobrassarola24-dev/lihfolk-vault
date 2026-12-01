"""
Sculptor A: Broad V-Tapered Torso (with Tucked Rear Underbelly), Elevated S-Neck,
Wide-Snouted Head & Thickened Lower Jaw (with 4 Smoothly Curved Lyre Horns & Dark Dorsal Spines)
for CrimsonDragon_Hytale V3 Round 3.

Coordinate System (Blender):
  Front = -Y, Back = +Y, Left = +X, Right = -X, Up = +Z, Ground = Z=0.0
All geometry uses closed watertight quad primitives (nm=0, ngons=0, uv_oob=0, A15=0).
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
    side_tile="crimson_plain",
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
        vk.set_quad_uv(f_left, uv_layer, uv_reg, side_tile, uv_sub=(0.0, 0.0, 0.75, 0.75))

        f_back_l = bm.faces.new([bl0, bc0, bc1, bl1])
        f_back_l.smooth = False
        vk.set_quad_uv(f_back_l, uv_layer, uv_reg, back_tile, uv_sub=(0.0, 0.0, 0.75, 0.75))

        f_back_r = bm.faces.new([bc0, br0, br1, bc1])
        f_back_r.smooth = False
        vk.set_quad_uv(f_back_r, uv_layer, uv_reg, back_tile, uv_sub=(0.0, 0.0, 0.75, 0.75))

        f_right = bm.faces.new([br0, fr0, fr1, br1])
        f_right.smooth = False
        vk.set_quad_uv(f_right, uv_layer, uv_reg, side_tile, uv_sub=(0.0, 0.0, 0.75, 0.75))

    fr0, fc0, fl0, bl0, bc0, br0 = rings[0]
    for q in ([br0, bc0, fc0, fr0], [bc0, bl0, fl0, fc0]):
        fc0_f = bm.faces.new(q)
        fc0_f.smooth = False
        vk.set_quad_uv(fc0_f, uv_layer, uv_reg, cap_tile, uv_sub=(0.0, 0.0, 0.75, 0.75))

    frn, fcn, fln, bln, bcn, brn = rings[-1]
    for q in ([frn, fcn, bcn, brn], [fcn, fln, bln, bcn]):
        fcn_f = bm.faces.new(q)
        fcn_f.smooth = False
        vk.set_quad_uv(fcn_f, uv_layer, uv_reg, cap_tile, uv_sub=(0.0, 0.0, 0.75, 0.75))


def build_torso(mat, uv_reg):
    """
    Build broad V-tapered CrimsonDragon_torso aligned to vk.SPEC['torso']:
      - Deep broadened ribcage/chest dropping sternum keel low between forelegs (Z=1.18)
      - Tucked rear underbelly behind ribcage (Z=1.50..1.90) for crisp Side ground clearance
      - Sculpted pectoral/rib relief framing recessed chest_lava V-chevrons (zero corner stretching)
      - Shorter, thicker dark-purple swept-back dorsal plates hugging the arched spine.
    """
    bm, uv = vk.make_bm()
    sp = vk.SPEC["torso"]
    chest_c = sp["chest_c"]    # (0.0, -2.55, 3.35)
    chest_sz = sp["chest_sz"]  # (3.85, 2.60, 2.85)
    waist_c = sp["waist_c"]    # (0.0, -0.45, 3.22)
    waist_sz = sp["waist_sz"]  # (2.75, 2.35, 2.05)
    hip_c = sp["hip_c"]        # (0.0,  1.45, 3.05)

    # 1. Core torso masses aligned to vk.SPEC["torso"]
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(0.0, chest_c[1] + 0.30, chest_c[2]),
        size=(chest_sz[0] - 0.35, 2.00, chest_sz[2]),
        face_tiles={
            "front":  "crimson_plain",
            "back":   "crimson_plain",
            "left":   "crimson_magma",
            "right":  "crimson_magma",
            "top":    "crimson_plain",
            "bottom": "crimson_plain",
        },
    )
    # Upper thoracic cowl bridging high back (Z=4.78) cleanly into neck base & wing shoulders (Z=5.20)
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(0.0, -1.78, 4.42),
        size=(2.68, 1.88, 1.24),
        rot_euler=(-0.10, 0.0, 0.0),
        tile="crimson_plain",
        face_tiles={"top": "obsidian_purple"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=waist_c,
        size=waist_sz,
        face_tiles={
            "front":  "crimson_plain",
            "back":   "crimson_plain",
            "left":   "crimson_magma_c",
            "right":  "crimson_magma_c",
            "top":    "crimson_plain",
            "bottom": "crimson_plain",
        },
    )
    # Tucked rear abdomen core (bottom at Z=1.80 -> clean ground clearance in Side!)
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(0.0, -0.48, 2.60),
        size=(2.42, 2.86, 1.56),
        face_tiles={
            "front":  "crimson_plain",
            "back":   "crimson_plain",
            "left":   "crimson_magma_b",
            "right":  "crimson_magma_b",
            "top":    "crimson_plain",
            "bottom": "crimson_plain",
        },
    )
    # Muscular crimson pelvis core aligned to hip_c & tapering into tail_1 socket (0,2.00,2.55)
    vk.add_px_taper(
        bm, uv, uv_reg,
        pts=[
            (0.0, 0.35, 3.05),
            hip_c,
            (0.0, 2.08, 2.62),
        ],
        radii=[
            (1.82, 1.42),
            (1.66, 1.32),
            (1.28, 1.12),
        ],
        tile="crimson_plain",
        sides=4,
        cap_ends=True,
        up_hint=Vector((0, 0, 1)),
    )

    # 2. Broad, deeply grounded V-tapered chest_lava breastplate (Z = 0.86 .. 4.78)
    _add_uv_prism(
        bm, uv, uv_reg,
        stations=[
            (0.84, -2.40, 0.86, 1.02, -1.62, 1.56),  # Deep V-sternum keel dropping low between forelegs
            (1.14, -3.50, 1.66, 1.16, -2.26, 2.15),  # Heavy lower brisket
            (1.36, -4.18, 2.58, 1.24, -2.72, 2.82),  # Broadening mid-lower chest prow
            (1.42, -4.44, 3.40, 1.24, -2.92, 3.44),  # Full broad mid-chest prow
            (1.24, -4.08, 4.16, 1.12, -2.78, 4.04),  # Upper pectoral flare
            (0.96, -3.50, 4.78, 0.88, -2.40, 4.56),  # Upper chest collar joining S-neck flush
        ],
        front_tile="chest_lava",
        side_tile="crimson_plain",
        back_tile="crimson_plain",
        cap_tile="crimson_plain",
        v_stops=[0.02, 0.22, 0.44, 0.66, 0.84, 0.98],
    )

    # 3. Sculpted V-tapered pectoral side shields & beveled chest framing ribs
    for s in (-1, 1):
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * 1.24, -3.38, 3.84),
            size=(0.72, 1.10, 1.14),
            rot_euler=(-0.10, s * -0.10, s * 0.26),
            tile="crimson_plain",
        )
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * 1.44, -3.44, 2.92),
            size=(0.74, 1.12, 1.08),
            rot_euler=(0.08, s * -0.12, s * 0.22),
            tile="crimson_plain",
        )
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * 1.20, -2.96, 1.98),
            size=(0.72, 1.06, 0.96),
            rot_euler=(0.14, s * -0.10, s * 0.18),
            tile="crimson_plain",
        )
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * 0.98, -2.40, 1.32),
            size=(0.64, 0.94, 0.72),
            rot_euler=(0.10, s * -0.06, s * 0.12),
            tile="crimson_plain",
        )

    # 4. Tucked segmented belly_lava underbelly (rises cleanly behind chest keel to Z=1.55..1.88!)
    _add_uv_prism(
        bm, uv, uv_reg,
        stations=[
            (0.92,  2.02, 1.88, 1.04,  2.02, 2.68),  # Rear pelvis flowing cleanly into tail_1 underside
            (1.14,  0.76, 1.66, 1.24,  0.76, 2.55),  # Tucked rear underbelly (clean ground clearance!)
            (1.22, -0.78, 1.54, 1.32, -0.78, 2.48),  # Clean tucked mid-belly behind ribcage
            (0.84, -2.36, 0.86, 1.02, -1.66, 2.05),  # Seamless join into chest_lava sternum keel (Z=0.86)
        ],
        front_tile="belly_lava",
        side_tile="crimson_plain",
        back_tile="crimson_plain",
        cap_tile="crimson_plain",
        v_stops=[0.0, 0.34, 0.70, 1.0],
    )

    # 5. Muscular crimson back flanks & 3-tier rib/barrel armor (bottom tucked cleanly above Z=1.72!)
    rib_plates = [
        # Upper back rib tier
        (1.22, -1.96, 4.26, (0.64, 1.06, 0.66), ( 0.04,  0.26, -0.06), "crimson_plain"),
        (1.16, -0.84, 4.02, (0.60, 1.10, 0.64), (-0.08,  0.28, -0.08), "crimson_magma"),
        (1.08,  0.30, 3.74, (0.56, 1.06, 0.60), (-0.12,  0.28, -0.10), "crimson_plain"),
        (0.98,  1.34, 3.44, (0.52, 0.94, 0.56), (-0.14,  0.24, -0.12), "crimson_magma_d"),
        # Mid rib tier
        (1.38, -1.78, 3.30, (0.46, 0.84, 0.88), ( 0.12,  0.14, -0.06), "crimson_magma_b"),
        (1.32, -0.96, 3.18, (0.44, 0.82, 0.84), ( 0.10,  0.14, -0.08), "crimson_plain"),
        (1.24, -0.14, 3.04, (0.42, 0.80, 0.80), ( 0.08,  0.14, -0.08), "crimson_plain"),
        (1.16,  0.66, 2.90, (0.40, 0.76, 0.76), ( 0.06,  0.12, -0.10), "crimson_magma_e"),
        # Tucked lower barrel rib tier (sits cleanly at Z~2.18..2.42 so Side underbelly shows clean gap)
        (1.20, -1.60, 2.24, (0.48, 0.84, 0.82), ( 0.12,  0.16, -0.06), "crimson_plain"),
        (1.18, -0.82, 2.22, (0.48, 0.84, 0.78), ( 0.08,  0.16, -0.08), "crimson_plain"),
        (1.14, -0.04, 2.26, (0.46, 0.82, 0.76), ( 0.06,  0.16, -0.08), "crimson_magma_c"),
        (1.06,  0.72, 2.34, (0.44, 0.78, 0.74), ( 0.04,  0.14, -0.10), "crimson_plain"),
        (0.96,  1.42, 2.42, (0.42, 0.76, 0.72), ( 0.04,  0.12, -0.08), "crimson_magma_b"),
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

    # 6. Narrow beveled dark obsidian-purple dorsal spine ridge along arched high back -> tail_1
    dorsal_caps = [
        ((0.0, -2.06, 4.72), (0.82, 1.12, 0.44), ( 0.04, 0.0, 0.0)),
        ((0.0, -0.92, 4.46), (0.76, 1.18, 0.42), (-0.18, 0.0, 0.0)),
        ((0.0,  0.24, 4.10), (0.70, 1.18, 0.40), (-0.24, 0.0, 0.0)),
        ((0.0,  1.34, 3.68), (0.62, 1.12, 0.38), (-0.28, 0.0, 0.0)),
    ]
    for c, sz, rot in dorsal_caps:
        vk.add_px_box(bm, uv, uv_reg, center=c, size=sz, rot_euler=rot, tile="obsidian_purple")

    flank_dorsal = [
        (0.46, -2.00, 4.54, (0.42, 0.96, 0.34), ( 0.04, 0.38, -0.08)),
        (0.44, -0.88, 4.28, (0.40, 0.98, 0.32), (-0.16, 0.40, -0.08)),
        (0.40,  0.28, 3.94, (0.38, 0.94, 0.30), (-0.22, 0.40, -0.08)),
        (0.36,  1.30, 3.54, (0.34, 0.86, 0.28), (-0.26, 0.38, -0.10)),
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

    # 7. Recessed scapula wing-mount sockets & shoulder/hip sockets
    w_sh = vk.SPEC["wing"]["sh"]
    f_sh = vk.SPEC["foreleg"]["sh"]
    h_hip = vk.SPEC["hindleg"]["hip"]
    for s in (-1, 1):
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * (w_sh[0] - 0.06), w_sh[1], w_sh[2] - 0.22),
            size=(0.68, 0.88, 0.70),
            rot_euler=(-0.10, s * 0.24, s * 0.12),
            tile="crimson_plain",
            face_tiles={"top": "obsidian_purple"},
        )
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * (f_sh[0] - 0.42), f_sh[1] + 0.18, 3.84),
            size=(0.94, 1.08, 1.04),
            rot_euler=(0.0, s * 0.08, 0.0),
            tile="crimson_plain",
        )
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * (h_hip[0] - 0.32), h_hip[1] + 0.02, 3.04),
            size=(0.88, 1.12, 1.02),
            rot_euler=(0.0, s * 0.06, 0.0),
            tile="crimson_plain",
        )

    # 8. 8 Shorter, thicker dark obsidian-purple swept-back dorsal spine plates hugging the back
    torso_spikes = [
        (-2.06, 4.78, 0.84, 0.78, 1.02, (0.0, 0.70, 0.71)),
        (-1.52, 4.64, 0.82, 0.76, 1.00, (0.0, 0.71, 0.70)),
        (-0.98, 4.46, 0.78, 0.74, 0.98, (0.0, 0.72, 0.69)),
        (-0.44, 4.28, 0.74, 0.72, 0.96, (0.0, 0.73, 0.68)),
        ( 0.10, 4.10, 0.70, 0.70, 0.94, (0.0, 0.74, 0.67)),
        ( 0.64, 3.90, 0.66, 0.66, 0.90, (0.0, 0.75, 0.66)),
        ( 1.18, 3.70, 0.62, 0.62, 0.88, (0.0, 0.76, 0.65)),
        ( 1.70, 3.48, 0.58, 0.58, 0.84, (0.0, 0.77, 0.64)),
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
    """
    Build elongated forward-down-then-up S-curved CrimsonDragon_neck aligned to vk.SPEC['neck']
    (opening a clean valley between head crest and wing knuckle), with shorter darker swept-back spines.
    """
    bm, uv = vk.make_bm()
    nsp = vk.SPEC["neck"]
    p0 = Vector(nsp["p0"])  # (0.0, -2.35, 4.10)
    p1 = Vector(nsp["p1"])  # (0.0, -3.45, 4.45)
    p2 = Vector(nsp["p2"])  # (0.0, -4.45, 5.40)
    p3 = Vector(nsp["p3"])  # (0.0, -4.95, 6.08)

    # 1. Explicit forward-down-then-up S-curved muscular crimson neck core
    vk.add_px_taper(
        bm, uv, uv_reg,
        pts=[
            p0 + Vector((0.0,  0.34,  0.04)),
            p0 + Vector((0.0, -0.10,  0.04)),
            p1 + Vector((0.0,  0.00,  0.00)),
            p2 + Vector((0.0,  0.00,  0.02)),
            p3 + Vector((0.0, -0.35,  0.08)),
        ],
        radii=[
            (1.26, 1.06),
            (1.16, 0.96),
            (1.04, 0.88),
            (0.94, 0.80),
            (0.86, 0.74),
        ],
        tile="crimson_plain",
        sides=4,
        cap_ends=True,
        up_hint=Vector((0, 0, 1)),
    )

    # 2. Segmented throat continuation sweeping flush along S-curve from upper chest collar into jaw underside
    _add_uv_prism(
        bm, uv, uv_reg,
        stations=[
            (0.88, -3.50, 4.44, 0.76, -2.42, 4.54),
            (0.76, -4.24, 4.62, 0.66, -3.28, 4.82),
            (0.64, -4.96, 5.14, 0.56, -4.16, 5.42),
            (0.54, -5.36, 5.56, 0.48, -4.76, 5.88),
        ],
        front_tile="belly_lava",
        side_tile="crimson_plain",
        back_tile="crimson_plain",
        cap_tile="crimson_plain",
        v_stops=[0.0, 0.34, 0.68, 1.0],
    )

    # 3. Clean crimson_plain scale-brick side neck armor plates following the S-curve
    neck_side_plates = [
        (0.92, -2.86, 4.26, (0.48, 0.96, 1.04), (-0.28, 0.14, -0.10), "crimson_plain"),
        (0.86, -3.86, 4.78, (0.46, 0.94, 1.02), (-0.64, 0.14, -0.10), "crimson_plain"),
        (0.80, -4.60, 5.62, (0.42, 0.86, 0.96), (-0.72, 0.12, -0.10), "crimson_plain"),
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

    # 4. Compact dark-purple dorsal neck armor bridge following the low S-curve valley
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(0.0, -2.92, 4.68),
        size=(0.68, 1.18, 0.38),
        rot_euler=(-0.30, 0.0, 0.0),
        tile="obsidian_purple",
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(0.0, -3.92, 5.18),
        size=(0.64, 1.22, 0.38),
        rot_euler=(-0.66, 0.0, 0.0),
        tile="obsidian_purple",
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(0.0, -4.64, 6.02),
        size=(0.60, 1.06, 0.36),
        rot_euler=(-0.64, 0.0, 0.0),
        tile="obsidian_purple",
    )

    # 5. 4 Shorter, thicker swept-back dark-purple dorsal neck spines hugging the S-neck valley
    neck_spikes = [
        (-2.68, 4.74, 0.84, 0.78, 0.94, (0.0, 0.72, 0.69)),
        (-3.28, 4.86, 0.82, 0.76, 0.96, (0.0, 0.72, 0.69)),
        (-3.90, 5.26, 0.80, 0.74, 0.98, (0.0, 0.70, 0.71)),
        (-4.46, 5.88, 0.76, 0.72, 1.00, (0.0, 0.68, 0.73)),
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


def _add_voxel_tooth(bm, uv_layer, uv_reg, base_pos, dir_vec, width, depth, height, tile="tooth_white"):
    """
    Single-piece tapered square-pyramid warm-cream voxel fang (zero mid-seam).
    """
    d = Vector(dir_vec).normalized()
    base = Vector(base_pos)
    rx0 = width * 0.7071
    rz0 = depth * 0.7071
    rx_tip = max(0.014, width * 0.08)
    rz_tip = max(0.014, depth * 0.08)
    vk.add_px_taper(
        bm, uv_layer, uv_reg,
        pts=[
            base - d * 0.04,
            base + d * height,
        ],
        radii=[
            (rx0, rz0),
            (rx_tip, rz_tip),
        ],
        tile=tile,
        sides=4,
        cap_ends=True,
        up_hint=Vector((0, -1, 0)),
        continuous_v=True,
    )


def build_head_and_jaw(mat, uv_reg):
    """
    Build CrimsonDragon_head & CrimsonDragon_jaw aligned to vk.SPEC['head']:
      - Wider boxy snout with heavy aggressive brow ridges over inset fiery eyes
      - Shorter, thicker dark-purple swept-back dorsal skull spines hugging skull (Z<=7.58)
      - 4 smoothly curved stepped lyre/U cream horns (continuous_v=True, ZERO 90-deg pipe kinks,
        ZERO dark joint seams or blotches, upper Z=8.12 <= wing peak, clear 4-horn separation)
      - Thickened lower jaw & jaw hinge closing dark throat cavity, with balanced interlocking fangs.
    """
    hsp = vk.SPEC["head"]
    cranium_c = Vector(hsp["cranium_c"])    # (0.0, -5.35, 6.22)
    snout_c = Vector(hsp["snout_c"])        # (0.0, -6.58, 5.95)
    hinge = Vector(hsp["jaw_hinge"])        # (0.0, -5.12, 5.38)
    snout_tip_y = float(hsp["snout_tip_y"]) # -7.45

    # ==========================================================================
    # A. HEAD
    # ==========================================================================
    bm_h, uv_h = vk.make_bm()

    # 1. Broad rear cranium & tapered occiput base
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=cranium_c,
        size=(1.76, 1.44, 1.18),
        rot_euler=(0.05, 0.0, 0.0),
        face_tiles={
            "front":  "crimson_plain",
            "back":   "obsidian_purple",
            "left":   "crimson_plain",
            "right":  "crimson_plain",
            "top":    "crimson_plain",
            "bottom": "mouth_dark",
        },
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, cranium_c.y + 0.56, cranium_c.z),
        size=(1.44, 0.78, 1.00),
        rot_euler=(0.12, 0.0, 0.0),
        tile="crimson_plain",
        face_tiles={"back": "obsidian_purple", "top": "obsidian_purple"},
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, cranium_c.y + 0.06, cranium_c.z + 0.52),
        size=(0.82, 1.32, 0.34),
        rot_euler=(0.10, 0.0, 0.0),
        tile="obsidian_purple",
        face_tiles={"left": "crimson_plain", "right": "crimson_plain"},
    )

    # 2. Wider, heavier armored snout (snout_tip_y = -7.45)
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -6.14, snout_c.z + 0.13),
        size=(1.50, 1.10, 0.84),
        rot_euler=(0.04, 0.0, 0.0),
        tile="crimson_plain",
        face_tiles={"bottom": "mouth_dark"},
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, snout_c.y - 0.12, snout_c.z + 0.05),
        size=(1.34, 0.90, 0.72),
        rot_euler=(0.04, 0.0, 0.0),
        tile="crimson_plain",
        face_tiles={"bottom": "mouth_dark"},
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, snout_tip_y + 0.28, snout_c.z - 0.01),
        size=(1.18, 0.58, 0.60),
        rot_euler=(0.04, 0.0, 0.0),
        tile="crimson_plain",
        face_tiles={"bottom": "mouth_dark"},
    )
    # Flush crimson upper-lip rail anchoring upper fangs cleanly
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, snout_tip_y + 0.24, 5.65),
        size=(1.14, 0.48, 0.18),
        rot_euler=(0.04, 0.0, 0.0),
        tile="crimson_plain",
    )

    # 3. Sculpted 3D recessed dark voxel nostrils under heavy nostril hoods
    for s in (-1, 1):
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.40, snout_tip_y + 0.015, 6.13),
            size=(0.17, 0.08, 0.11),
            rot_euler=(0.04, 0.0, 0.0),
            tile="mouth_dark",
        )
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.42, snout_tip_y + 0.18, 6.22),
            size=(0.24, 0.30, 0.10),
            rot_euler=(-0.06, s * -0.10, 0.0),
            tile="crimson_plain",
            face_tiles={"top": "obsidian_purple"},
        )

    # 4. Thick sealed dark mouth cavity & cheek hinge walls (zero hollow throat leaks!)
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -6.34, 5.66),
        size=(1.04, 2.06, 0.28),
        rot_euler=(0.04, 0.0, 0.0),
        tile="mouth_dark",
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -5.18, 5.50),
        size=(1.16, 1.18, 1.02),
        tile="mouth_dark",
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -5.92, 5.58),
        size=(0.94, 1.02, 0.60),
        rot_euler=(0.04, 0.0, 0.0),
        tile="mouth_dark",
    )
    for s in (-1, 1):
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.52, -6.34, 5.66),
            size=(0.20, 1.98, 0.22),
            rot_euler=(0.04, 0.0, s * 0.06),
            tile="crimson_plain",
        )
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.42, -5.76, 5.46),
            size=(0.26, 1.18, 0.58),
            rot_euler=(0.04, 0.0, s * 0.04),
            tile="mouth_dark",
        )

    # 5. Stepped dark obsidian-purple nose bridge & compact nasal horn
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, snout_tip_y + 0.36, 6.26),
        size=(0.56, 0.60, 0.18),
        rot_euler=(-0.08, 0.0, 0.0),
        tile="obsidian_purple",
        face_tiles={"left": "crimson_plain", "right": "crimson_plain"},
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -6.58, 6.38),
        size=(0.62, 0.72, 0.22),
        rot_euler=(-0.10, 0.0, 0.0),
        tile="obsidian_purple",
        face_tiles={"left": "crimson_plain", "right": "crimson_plain"},
    )
    vk.add_px_box(
        bm_h, uv_h, uv_reg,
        center=(0.0, -6.02, 6.52),
        size=(0.70, 0.76, 0.24),
        rot_euler=(-0.12, 0.0, 0.0),
        tile="obsidian_purple",
    )
    vk.add_dorsal_spike(
        bm_h, uv_h, uv_reg,
        base_pos=(0.0, -6.90, 6.32),
        dir_vec=(0.0, 0.70, 0.71),
        width=0.38, depth=0.44, height=0.40,
        tile="spine_purple",
    )

    # 6. Dark obsidian-purple swept-back dorsal skull crest (compact jagged crown, NOT tall bright Mohawk!)
    crown_ridges = [
        (-6.20, 6.58, 0.60, 0.60, 0.72, (0.0, 0.62, 0.78)),
        (-5.74, 6.72, 0.68, 0.68, 0.96, (0.0, 0.60, 0.80)),
        (-5.26, 6.78, 0.74, 0.74, 1.14, (0.0, 0.60, 0.80)),
        (-4.78, 6.66, 0.74, 0.74, 1.12, (0.0, 0.64, 0.77)),
    ]
    for sy, sz, w, d, h, dv in crown_ridges:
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
            base_pos=(s * 0.38, -5.62, 6.66),
            dir_vec=(s * 0.22, 0.62, 0.75),
            width=0.48, depth=0.50, height=0.82,
            tile="spine_purple",
        )
        vk.add_dorsal_spike(
            bm_h, uv_h, uv_reg,
            base_pos=(s * 0.46, -5.10, 6.64),
            dir_vec=(s * 0.24, 0.64, 0.73),
            width=0.52, depth=0.54, height=0.96,
            tile="spine_purple",
        )

    # 7. Sleek inset fiery eyes, heavy fierce flaring brow plates & merged temple/cheek mounts
    for s in (-1, 1):
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.64, -6.18, 6.24),
            size=(0.34, 0.56, 0.24),
            rot_euler=(math.radians(22), s * math.radians(-16), s * math.radians(-20)),
            tile="mouth_dark",
        )
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.69, -6.20, 6.24),
            size=(0.24, 0.42, 0.14),
            rot_euler=(math.radians(22), s * math.radians(-18), s * math.radians(-20)),
            tile="lava_core",
        )
        # Heavy sub-orbital crimson cheek shelf
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.68, -6.10, 5.98),
            size=(0.32, 0.84, 0.28),
            rot_euler=(math.radians(8), s * math.radians(-8), s * math.radians(-10)),
            tile="crimson_plain",
        )
        # Heavy flared crimson/purple brow ridge overhanging eye fiercely
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.62, -6.10, 6.44),
            size=(0.56, 0.98, 0.24),
            rot_euler=(math.radians(24), s * math.radians(-24), s * math.radians(-18)),
            face_tiles={
                "front":  "crimson_plain",
                "back":   "crimson_plain",
                "left":   "crimson_plain",
                "right":  "crimson_plain",
                "top":    "obsidian_purple",
                "bottom": "mouth_dark",
            },
        )
        # Upper stepped brow plate fanning cleanly into temple
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.54, -5.62, 6.64),
            size=(0.54, 0.96, 0.26),
            rot_euler=(math.radians(18), s * math.radians(-18), s * math.radians(-12)),
            face_tiles={
                "front":  "crimson_plain",
                "back":   "obsidian_purple",
                "left":   "crimson_plain",
                "right":  "crimson_plain",
                "top":    "obsidian_purple",
                "bottom": "crimson_plain",
            },
        )
        # Thick merged temple & cheek horn mounts wrapping seamlessly around horn sockets & closing jaw hinge
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.76, -5.28, 6.42),
            size=(0.48, 0.96, 0.54),
            rot_euler=(0.06, s * -0.08, s * -0.22),
            tile="crimson_plain",
            face_tiles={"top": "obsidian_purple", "back": "obsidian_purple"},
        )
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.76, -5.36, 5.84),
            size=(0.46, 1.04, 0.54),
            rot_euler=(0.04, s * 0.04, s * -0.18),
            tile="crimson_plain",
        )
        vk.add_px_box(
            bm_h, uv_h, uv_reg,
            center=(s * 0.68, -4.96, 5.56),
            size=(0.42, 0.86, 0.62),
            rot_euler=(-0.06, s * 0.04, s * 0.10),
            tile="crimson_plain",
            face_tiles={"back": "obsidian_purple"},
        )

    # 8. 4 SMOOTHLY CURVED STEPPED LYRE/U CREAM HORNS (ZERO 90-deg pipe bends, ZERO dark seams!)
    #    - Upper horns curve smoothly outward, backward, upward, then slightly inward to Z=8.12
    #      (level with/below wing arches Z=8.55..8.65).
    #    - Lower horns project clearly outward/backward beneath brow/ear to Z=6.68 for crisp 4-horn separation!
    for s in (-1, 1):
        # Upper horn temple collar socket
        vk.add_px_taper(
            bm_h, uv_h, uv_reg,
            pts=[
                Vector((s * 0.72, -5.28, 6.42)),
                Vector((s * 0.94, -5.06, 6.46)),
            ],
            radii=[(0.38, 0.36), (0.37, 0.35)],
            tile="obsidian_purple",
            sides=4,
            cap_ends=True,
            up_hint=Vector((0, 0, 1)),
        )
        u_pts = [
            Vector((s * 0.88, -5.12, 6.45)),
            Vector((s * 1.24, -4.84, 6.52)),
            Vector((s * 1.62, -4.46, 6.72)),
            Vector((s * 1.90, -4.02, 7.06)),
            Vector((s * 1.94, -3.66, 7.50)),
            Vector((s * 1.80, -3.40, 7.96)),
            Vector((s * 1.56, -3.26, 8.34)),
            Vector((s * 1.34, -3.22, 8.54)),
        ]
        vk.add_px_taper(
            bm_h, uv_h, uv_reg,
            pts=u_pts,
            radii=[
                (0.39, 0.37),
                (0.36, 0.34),
                (0.32, 0.30),
                (0.28, 0.27),
                (0.23, 0.22),
                (0.18, 0.17),
                (0.11, 0.11),
                (0.045, 0.045),
            ],
            tile="horn_bone",
            sides=4,
            cap_ends=True,
            up_hint=Vector((0, 0, 1)),
            continuous_v=True,
        )

        # Lower cheek horn socket
        vk.add_px_taper(
            bm_h, uv_h, uv_reg,
            pts=[
                Vector((s * 0.72, -5.24, 5.76)),
                Vector((s * 0.94, -5.04, 5.74)),
            ],
            radii=[(0.30, 0.28), (0.29, 0.27)],
            tile="obsidian_purple",
            sides=4,
            cap_ends=True,
            up_hint=Vector((0, 0, 1)),
        )
        # Lower horn sweeps smoothly outward & backward beneath the ear/brow (distinct from upper!)
        l_pts = [
            Vector((s * 0.88, -5.10, 5.74)),
            Vector((s * 1.24, -4.84, 5.72)),
            Vector((s * 1.56, -4.52, 5.78)),
            Vector((s * 1.76, -4.16, 5.94)),
            Vector((s * 1.80, -3.78, 6.18)),
            Vector((s * 1.72, -3.48, 6.46)),
            Vector((s * 1.58, -3.32, 6.68)),
        ]
        vk.add_px_taper(
            bm_h, uv_h, uv_reg,
            pts=l_pts,
            radii=[
                (0.30, 0.28),
                (0.28, 0.26),
                (0.24, 0.23),
                (0.20, 0.19),
                (0.16, 0.15),
                (0.11, 0.11),
                (0.042, 0.042),
            ],
            tile="horn_bone",
            sides=4,
            cap_ends=True,
            up_hint=Vector((0, 0, 1)),
            continuous_v=True,
        )

    # 9. Balanced interlocking upper fangs
    upper_teeth = [
        (0.16, -7.32, 0.14, 0.14, 0.25, -0.04),
        (0.44, -7.16, 0.22, 0.22, 0.48,  0.02),
        (0.49, -6.78, 0.17, 0.18, 0.34,  0.04),
        (0.51, -6.40, 0.18, 0.18, 0.36,  0.06),
        (0.52, -6.02, 0.16, 0.17, 0.30,  0.06),
        (0.52, -5.66, 0.15, 0.16, 0.25,  0.08),
    ]
    for s in (-1, 1):
        for tx, ty, tw, td, th, tdy in upper_teeth:
            _add_voxel_tooth(
                bm_h, uv_h, uv_reg,
                base_pos=(s * tx, ty, 5.58),
                dir_vec=(0.0, tdy, -1.0),
                width=tw, depth=td, height=th,
                tile="tooth_white",
            )

    head_obj = vk.finish_bm("CrimsonDragon_head", bm_h, mat)

    # ==========================================================================
    # B. THICKENED STURDY LOWER JAW & CLOSED HINGE CHEEKS
    # ==========================================================================
    bm_j, uv_j = vk.make_bm()

    # Thickened hinge & cheek plates bridging seamlessly into cranium/neck (no hollow throat cavity!)
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -0.22, -0.06),
        size=(1.32, 0.96, 0.68),
        tile="crimson_plain",
    )
    for s in (-1, 1):
        vk.add_px_box(
            bm_j, uv_j, uv_reg,
            center=(s * 0.44, -1.22, -0.14),
            size=(0.38, 2.12, 0.54),
            rot_euler=(0.0, 0.0, s * 0.08),
            tile="crimson_plain",
        )
        # Armored jaw-hinge cheek wings sealing sides of throat hinge cleanly
        vk.add_px_box(
            bm_j, uv_j, uv_reg,
            center=(s * 0.56, -0.26, 0.06),
            size=(0.32, 0.84, 0.66),
            rot_euler=(-0.08, 0.0, s * 0.06),
            tile="crimson_plain",
            face_tiles={"back": "obsidian_purple"},
        )
    # Sturdy armored lower chin & deep ventral throat gusset bridging seamlessly to neck
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -2.18, -0.14),
        size=(1.08, 0.62, 0.52),
        tile="crimson_plain",
    )
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -2.00, -0.38),
        size=(0.86, 0.68, 0.26),
        rot_euler=(-0.10, 0.0, 0.0),
        tile="obsidian_purple",
    )
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -1.08, -0.36),
        size=(0.98, 1.56, 0.34),
        rot_euler=(-0.06, 0.0, 0.0),
        tile="crimson_plain",
    )
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -0.32, -0.32),
        size=(1.10, 0.88, 0.42),
        rot_euler=(-0.08, 0.0, 0.0),
        tile="crimson_plain",
    )

    # Thick sealed dark inner jaw floor & deep pharynx wall closing throat cavity completely
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -1.16, -0.04),
        size=(0.90, 2.02, 0.38),
        tile="mouth_dark",
    )
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -1.04, 0.10),
        size=(0.72, 1.62, 0.28),
        rot_euler=(-0.04, 0.0, 0.0),
        tile="mouth_dark",
    )
    vk.add_px_box(
        bm_j, uv_j, uv_reg,
        center=(0.0, -0.38, 0.22),
        size=(0.96, 0.96, 0.56),
        tile="mouth_dark",
    )

    # Balanced interlocking lower fangs staggered cleanly inside upper arcade
    lower_teeth = [
        (0.14, -2.26, 0.13, 0.13, 0.26, -0.06),
        (0.35, -2.02, 0.20, 0.20, 0.44, -0.05),
        (0.39, -1.62, 0.16, 0.16, 0.32, -0.02),
        (0.41, -1.24, 0.17, 0.17, 0.34,  0.00),
        (0.42, -0.86, 0.16, 0.16, 0.30,  0.02),
        (0.43, -0.50, 0.15, 0.15, 0.26,  0.04),
    ]
    for s in (-1, 1):
        for tx, ty, tw, td, th, tdy in lower_teeth:
            _add_voxel_tooth(
                bm_j, uv_j, uv_reg,
                base_pos=(s * tx, ty, 0.12),
                dir_vec=(0.0, tdy, 1.0),
                width=tw, depth=td, height=th,
                tile="tooth_white",
            )

    xf_jaw = (
        Matrix.Translation(hinge)
        @ Euler((math.radians(12.0), 0.0, 0.0), "XYZ").to_matrix().to_4x4()
    )
    bmesh.ops.transform(bm_j, matrix=xf_jaw, verts=bm_j.verts)
    jaw_obj = vk.finish_bm("CrimsonDragon_jaw", bm_j, mat)

    return ([head_obj], [jaw_obj])
