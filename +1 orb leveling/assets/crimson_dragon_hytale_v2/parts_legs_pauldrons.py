"""
Sculptor B: Forelegs, Hindlegs, 3D Gold-Spiral Pauldrons & Stubby Claws
for CrimsonDragon_Hytale V2 (R2).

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


def _add_shield_bar(
    bm, uv_layer, uv_reg, origin, u_ax, v_ax, w_ax,
    p0_uv, p1_uv, w_center, width, thickness,
    tile="gold_trim", overhang=0.045, face_tiles=None,
):
    """Single clean watertight 3D extruded voxel bar (no mid-bar split seams)."""
    u0, v0 = p0_uv
    u1, v1 = p1_uv
    du, dv = u1 - u0, v1 - v0
    seg_len = math.hypot(du, dv)
    if seg_len < 1e-5:
        return
    tu, tv = du / seg_len, dv / seg_len
    nu, nv = -tv, tu

    hw = width * 0.5
    ht = thickness * 0.5
    w0, w1 = w_center - ht, w_center + ht
    su0, sv0 = u0 - tu * overhang, v0 - tv * overhang
    su1, sv1 = u1 + tu * overhang, v1 + tv * overhang

    p = lambda uu, vv, ww: _shield_pt(origin, u_ax, v_ax, w_ax, uu, vv, ww)
    verts_8 = [
        p(su0 - nu * hw, sv0 - nv * hw, w0),
        p(su1 - nu * hw, sv1 - nv * hw, w0),
        p(su1 + nu * hw, sv1 + nv * hw, w0),
        p(su0 + nu * hw, sv0 + nv * hw, w0),
        p(su0 - nu * hw, sv0 - nv * hw, w1),
        p(su1 - nu * hw, sv1 - nv * hw, w1),
        p(su1 + nu * hw, sv1 + nv * hw, w1),
        p(su0 + nu * hw, sv0 + nv * hw, w1),
    ]
    _add_prism8(bm, uv_layer, uv_reg, verts_8, tile=tile, face_tiles=face_tiles)


def _add_pauldron(bm, uv, uv_reg, s):
    """
    Build deep, stepped 3D gold-trimmed royal-purple shoulder pauldron (Close-up 3).
    Offset cleanly outside the shoulder joint so zero crimson blocks clip its border,
    with symmetrical clean swirling spirals and zero orange horizontal seam.
    """
    origin = Vector((s * 2.58, -2.74, 3.72))
    rot = Euler((0.0, s * math.radians(-32.0), s * math.radians(-10.0)), "XYZ").to_matrix()
    u_ax = rot @ Vector((0.0, 1.0, 0.0))   # -u = front (-Y), +u = back (+Y)
    v_ax = rot @ Vector((0.0, 0.0, 1.0))   # +v = up (+Z)
    w_ax = rot @ Vector((s,   0.0, 0.0))   # +w = outward normal

    # 1. Deep stepped dark-purple backing shell & wrap flanges
    _add_shield_trap(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        v0=-0.42, v1=0.68, u0_a=-0.88, u0_b=0.84, u1_a=-0.42, u1_b=0.38,
        w0=-0.52, w1=-0.20,
        tile="obsidian_purple",
        face_tiles={"inner": "crimson_plain", "bottom": "obsidian_purple"},
    )
    _add_shield_trap(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        v0=-0.58, v1=-0.18, u0_a=-0.92, u0_b=-0.20, u1_a=-0.92, u1_b=-0.18,
        w0=-0.38, w1=-0.16,
        tile="obsidian_purple",
    )
    _add_shield_trap(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        v0=-0.54, v1=-0.16, u0_a=0.18, u0_b=0.90, u1_a=0.16, u1_b=0.88,
        w0=-0.38, w1=-0.16,
        tile="obsidian_purple",
    )

    # 2. Main Solid Recessed Royal-Purple Shield Backplate (completely unbroken behind gold!)
    _add_shield_trap(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        v0=-0.20, v1=0.77, u0_a=-0.95, u0_b=0.91, u1_a=-0.36, u1_b=0.34,
        w0=-0.24, w1=0.05,
        tile="obsidian_purple",
        face_tiles={"outer": "pauldron_rune", "top": "gold_trim"},
    )
    _add_shield_trap(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        v0=-0.38, v1=-0.18, u0_a=-0.92, u0_b=0.88, u1_a=-0.95, u1_b=0.91,
        w0=-0.24, w1=0.04,
        tile="obsidian_purple",
        face_tiles={"outer": "pauldron_rune"},
    )
    _add_shield_trap(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        v0=-0.54, v1=-0.16, u0_a=-0.91, u0_b=-0.20, u1_a=-0.94, u1_b=-0.18,
        w0=-0.24, w1=0.05,
        tile="obsidian_purple",
        face_tiles={"outer": "pauldron_rune"},
    )
    _add_shield_trap(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        v0=-0.48, v1=-0.16, u0_a=0.20, u0_b=0.87, u1_a=0.18, u1_b=0.90,
        w0=-0.24, w1=0.05,
        tile="obsidian_purple",
        face_tiles={"outer": "pauldron_rune"},
    )

    # 3. Clean 3D Extruded Metallic Gold Outer Rim (uniform thickness, clean miters)
    outer_frame = [
        ((-0.34,  0.76), ( 0.32,  0.76), 0.140),  # Top crest
        ((-0.34,  0.76), (-0.91, -0.14), 0.140),  # Front upper slope
        ((-0.91, -0.14), (-0.88, -0.52), 0.135),  # Front wing end
        ((-0.88, -0.52), (-0.22, -0.36), 0.130),  # Front bottom rim
        ((-0.22, -0.36), (-0.18, -0.22), 0.120),  # Center arch front step
        ((-0.18, -0.22), ( 0.18, -0.22), 0.120),  # Center arch bridge (lowered for clean negative space!)
        (( 0.18, -0.22), ( 0.22, -0.34), 0.120),  # Center arch rear step
        (( 0.22, -0.34), ( 0.85, -0.46), 0.130),  # Rear bottom rim
        (( 0.85, -0.46), ( 0.88, -0.08), 0.135),  # Rear wing end
        (( 0.88, -0.08), ( 0.32,  0.76), 0.140),  # Rear upper slope
    ]
    for p0, p1, bw in outer_frame:
        _add_shield_bar(
            bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
            p0, p1, w_center=0.125, width=bw, thickness=0.16,
            tile="gold_trim", overhang=0.052,
        )

    # Top gold crown cap
    _add_shield_bar(
        bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
        (-0.35, 0.78), (0.33, 0.78),
        w_center=0.10, width=0.15, thickness=0.22,
        tile="gold_trim", overhang=0.048,
    )

    # 4. Symmetrical, Spacious 3D Gold Inner Spirals (generous dark-purple negative space!)
    spiral_bars = [
        # Front wing floating symmetrical C-spiral (cleanly separated from center arch!)
        ((-0.44, -0.06), (-0.70, -0.10), 0.088),
        ((-0.70, -0.10), (-0.70, -0.30), 0.088),
        ((-0.70, -0.30), (-0.48, -0.28), 0.088),
        ((-0.48, -0.28), (-0.48, -0.18), 0.084),
        # Rear wing floating symmetrical C-spiral
        (( 0.44, -0.06), ( 0.68, -0.10), 0.088),
        (( 0.68, -0.10), ( 0.68, -0.28), 0.088),
        (( 0.68, -0.28), ( 0.48, -0.26), 0.088),
        (( 0.48, -0.26), ( 0.48, -0.16), 0.084),
        # Upper nested symmetrical chevron arch + inward scroll hooks
        ((-0.38,  0.18), (-0.13,  0.52), 0.095),
        ((-0.13,  0.52), ( 0.13,  0.52), 0.095),
        (( 0.13,  0.52), ( 0.38,  0.18), 0.095),
        ((-0.38,  0.18), (-0.21,  0.18), 0.090),
        ((-0.21,  0.18), (-0.21,  0.29), 0.085),
        (( 0.38,  0.18), ( 0.21,  0.18), 0.090),
        (( 0.21,  0.18), ( 0.21,  0.29), 0.085),
    ]
    for p0, p1, bw in spiral_bars:
        _add_shield_bar(
            bm, uv, uv_reg, origin, u_ax, v_ax, w_ax,
            p0, p1, w_center=0.115, width=bw, thickness=0.12,
            tile="gold_trim", overhang=0.036,
        )


def _add_paw_toes(bm, uv, uv_reg, s, paw_x_abs, knuckle_y, toe_specs):
    """
    Build 3 wide crimson-scaled toe caps, compact dark-purple knuckle trim,
    wide dark separation channels, and 3 stubby blunt cream wedge claws seated at Z=0.0.
    """
    # Deep clean dark separation channels between toes extending cleanly back to foot pad
    mid_offsets = [
        (toe_specs[0][0] + toe_specs[1][0]) * 0.5,
        (toe_specs[1][0] + toe_specs[2][0]) * 0.5,
    ]
    for m_dx in mid_offsets:
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * (paw_x_abs + m_dx), knuckle_y + 0.08, 0.24),
            size=(0.20, 0.62, 0.48),
            tile="mouth_dark",
        )

    for dx, cl_w, cl_len, cl_h, y_off in toe_specs:
        tx = s * (paw_x_abs + dx)
        knuckle_front_y = knuckle_y + y_off - 0.12
        claw_y_base = knuckle_front_y + 0.08

        # Wide, chunky crimson-scaled upper toe cap stepping cleanly forward
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(tx, knuckle_y + 0.22 + y_off, 0.44),
            size=(cl_w + 0.08, 0.58, 0.40),
            rot_euler=(math.radians(14), 0.0, 0.0),
            tile="crimson_magma",
            face_tiles={"left": "crimson_plain", "right": "crimson_plain"},
        )
        # Compact dark royal-purple knuckle trim collar seated strictly at Z=0.0 (never negative!)
        kn_h = cl_h + 0.06
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(tx, knuckle_y + 0.02 + y_off, kn_h * 0.50),
            size=(cl_w + 0.05, 0.28, kn_h),
            tile="obsidian_purple",
            face_tiles={"top": "spine_purple"},
        )
        # Short, thick, blunt cream wedge claw planted flat at Z=0.0
        vk.add_stepped_claw(
            bm, uv, uv_reg,
            x=tx,
            y_base=claw_y_base,
            width=cl_w,
            length=cl_len,
            height=cl_h,
            tile="claw_cream",
        )


# ------------------------------------------------------------------
# 1. FORELEGS (Thick Muscular Limbs + Clean Pauldrons + Wide Toes)
# ------------------------------------------------------------------
def build_foreleg(side, mat, uv_reg):
    """Build left (+1) or right (-1) muscular foreleg with 3D gold-spiral pauldron."""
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

    # --- 3D STEPPED GOLD-TRIMMED PAULDRON (cleanly outside shoulder joint!) ---
    _add_pauldron(bm, uv, uv_reg, s)

    # --- SHOULDER SOCKET & BEEFY UPPER ARM (tucked cleanly inside pauldron!) ---
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 1.72, -2.56, 2.98),
        size=(0.98, 1.28, 1.32),
        tile="crimson_magma",
        face_tiles={"top": "obsidian_purple", inner_box: "crimson_plain"},
    )
    vk.add_px_limb(
        bm, uv, uv_reg,
        p_sh, p_elb, 1.06, 1.14, 1.20, 1.26,
        tile="crimson_magma",
        face_tiles={"back": "obsidian_purple", inner_limb: "crimson_plain"},
        extend_a=0.02, extend_b=0.14,
    )
    # Bicep armor kept strictly below pauldron lower edge (Z <= 2.95, X <= 2.48)
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.18, -2.66, 2.52),
        size=(0.82, 0.96, 0.78),
        rot_euler=(math.radians(14), s * math.radians(-4), 0.0),
        tile="crimson_magma_b",
        face_opts={outer_box: {"flip_u": (s < 0)}},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.44, -2.58, 2.14),
        size=(0.98, 1.02, 0.72),
        rot_euler=(math.radians(14), s * math.radians(-4), 0.0),
        tile="crimson_magma",
    )

    # --- ELBOW SPUR & BEEFY FOREARM GAUNTLET (elb -> wr) ---
    vk.add_px_limb(
        bm, uv, uv_reg,
        p_elb, p_wr, 1.16, 1.18, 1.14, 1.12,
        tile="crimson_magma_b",
        face_tiles={"front": "crimson_magma", "back": "obsidian_purple", outer_limb: "crimson_magma"},
        extend_a=0.14, extend_b=0.06,
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.52, -1.96, 2.04),
        size=(1.04, 0.72, 0.76),
        rot_euler=(math.radians(22), 0.0, 0.0),
        tile="obsidian_purple",
        face_tiles={"top": "spine_purple", "back": "spine_purple"},
    )
    vk.add_dorsal_spike(
        bm, uv, uv_reg,
        base_pos=(s * 2.52, -1.80, 2.20),
        dir_vec=(0.0, 0.72, 0.69),
        width=0.56, depth=0.56, height=0.66,
        tile="spine_purple",
    )
    # 3 Shingled dark-purple forearm bracer plates across front & sides
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.52, -2.54, 1.84),
        size=(1.32, 1.00, 0.60),
        rot_euler=(math.radians(24), 0.0, 0.0),
        tile="obsidian_purple",
    )
    for dx_f, dz_f, w_f, d_f, h_f, ry_f, rz_f in [
        (-0.36, 0.00, 0.46, 0.60, 0.88, -8.0, -8.0),
        ( 0.00, 0.10, 0.52, 0.66, 0.98,  0.0,  0.0),
        ( 0.38, -0.02, 0.46, 0.62, 0.86, 10.0, 10.0),
    ]:
        vk.add_px_box(
            bm, uv, uv_reg,
            center=(s * (2.52 + dx_f), -2.86, 1.78 + dz_f),
            size=(w_f, d_f, h_f),
            rot_euler=(math.radians(24), s * math.radians(ry_f), s * math.radians(rz_f)),
            tile="obsidian_purple",
            face_tiles={"top": "spine_purple", "front": "spine_purple"},
        )

    # --- LOWER FOREARM MAGMA PLATES & WRIST CUFF ---
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.52, -2.92, 1.24),
        size=(1.22, 1.02, 0.78),
        rot_euler=(math.radians(28), 0.0, 0.0),
        tile="crimson_magma",
        face_tiles={"back": "obsidian_purple", outer_box: "crimson_magma_b"},
        face_opts={"front": {"flip_u": (s < 0)}},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.52, -2.98, 0.88),
        size=(1.28, 0.94, 0.62),
        rot_euler=(math.radians(22), 0.0, 0.0),
        tile="crimson_magma_b",
        face_tiles={"back": "obsidian_purple", "front": "crimson_magma"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.52, -2.56, 0.84),
        size=(1.24, 0.56, 0.52),
        tile="obsidian_purple",
    )

    # --- BROAD INTEGRATED FORE PAW & STUBBY BLUNT CLAWS PLANTED AT Z=0.0 ---
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_paw.x, -3.02, 0.35),
        size=(1.46, 1.12, 0.70),
        tile="crimson_magma",
        face_tiles={"bottom": "crimson_magma", "back": "obsidian_purple", outer_box: "crimson_magma_b"},
    )
    # Integrated chunky rear heel / ankle block (NO thin flat side wafers!)
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_paw.x, -2.44, 0.26),
        size=(1.42, 0.44, 0.52),
        tile="obsidian_purple",
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_paw.x, -3.20, 0.66),
        size=(1.38, 0.82, 0.42),
        rot_euler=(math.radians(16), 0.0, 0.0),
        tile="crimson_magma_b",
        face_tiles={"front": "crimson_magma"},
    )

    fore_toes = [
        (-0.52, 0.42, 0.66, 0.48,  0.04),
        ( 0.00, 0.46, 0.74, 0.54, -0.04),
        ( 0.52, 0.42, 0.66, 0.48,  0.04),
    ]
    _add_paw_toes(bm, uv, uv_reg, s, spec["paw"][0], knuckle_y=-3.68, toe_specs=fore_toes)

    tag = "foreleg_L" if side > 0 else "foreleg_R"
    return [vk.finish_bm(f"CrimsonDragon_{tag}", bm, mat)]


# ------------------------------------------------------------------
# 2. HINDLEGS (Beefy Thighs/Ankles + Crimson Thigh Tops + Blunt Claws)
# ------------------------------------------------------------------
def build_hindleg(side, mat, uv_reg):
    """Build left (+1) or right (-1) chunky digitigrade hindleg cleanly flanking belly."""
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

    # --- HIP SOCKET & BEEFY CRIMSON-SCALED THIGH (hip -> knee) ---
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 1.46, 1.25, 2.48),
        size=(1.08, 1.56, 1.36),
        tile="crimson_magma",
        face_tiles={"top": "crimson_plain", "back": "crimson_magma"},
    )
    # Muscular crimson-scaled upper thigh crest (restores crimson thigh tops in Top & Back views!)
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 1.88, 1.24, 3.00),
        size=(1.04, 1.38, 0.56),
        rot_euler=(math.radians(-6), s * math.radians(-8), 0.0),
        tile="crimson_magma_b",
        face_tiles={"top": "crimson_plain"},
    )
    vk.add_px_limb(
        bm, uv, uv_reg,
        p_hip, p_knee, 1.28, 1.48, 1.16, 1.28,
        tile="crimson_magma",
        face_tiles={"back": "crimson_plain", outer_limb: "crimson_magma_b"},
        extend_a=0.12, extend_b=0.12,
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 2.02, 0.96, 2.34),
        size=(0.78, 1.32, 1.16),
        rot_euler=(math.radians(-24), s * math.radians(-6), 0.0),
        tile="crimson_magma",
        face_tiles={"top": "crimson_plain", outer_box: "crimson_magma"},
        face_opts={outer_box: {"flip_u": (s < 0)}},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 1.98, 0.78, 1.94),
        size=(0.84, 0.94, 0.66),
        rot_euler=(math.radians(-20), 0.0, 0.0),
        tile="crimson_magma_b",
    )

    # --- DARK ROYAL-PURPLE KNEE GUARD ---
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 1.92, 0.36, 1.68),
        size=(1.22, 0.82, 0.84),
        rot_euler=(math.radians(-16), 0.0, 0.0),
        tile="obsidian_purple",
        face_tiles={"top": "spine_purple", "front": "spine_purple"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 1.92, 0.20, 1.90),
        size=(0.82, 0.48, 0.46),
        rot_euler=(math.radians(-28), 0.0, 0.0),
        tile="spine_purple",
    )

    # --- BEEFY DIGITIGRADE SHIN (knee -> hock) & HOCK SPUR ---
    vk.add_px_limb(
        bm, uv, uv_reg,
        p_knee, p_hock, 1.10, 1.18, 1.02, 1.08,
        tile="crimson_magma_b",
        face_tiles={"front": "crimson_magma", "back": "obsidian_purple"},
        extend_a=0.08, extend_b=0.10,
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 1.90, 1.24, 1.34),
        size=(0.94, 0.92, 0.68),
        rot_euler=(math.radians(26), 0.0, 0.0),
        tile="crimson_magma",
        face_tiles={"back": "obsidian_purple"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 1.88, 2.00, 1.02),
        size=(1.12, 0.72, 0.68),
        rot_euler=(math.radians(12), 0.0, 0.0),
        tile="obsidian_purple",
        face_tiles={"top": "spine_purple", "back": "spine_purple"},
    )
    vk.add_dorsal_spike(
        bm, uv, uv_reg,
        base_pos=(s * 1.88, 2.22, 1.10),
        dir_vec=(0.0, 0.82, 0.57),
        width=0.52, depth=0.54, height=0.62,
        tile="spine_purple",
    )

    # --- THICK ANKLE CUFF (hock -> ank) & BROAD INTEGRATED HIND PAW AT Z=0.0 ---
    vk.add_px_limb(
        bm, uv, uv_reg,
        p_hock, p_ank, 1.06, 1.06, 1.14, 1.10,
        tile="crimson_magma",
        face_tiles={"back": "obsidian_purple"},
        extend_a=0.10, extend_b=0.10,
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(s * 1.86, 1.66, 0.66),
        size=(1.22, 0.74, 0.48),
        rot_euler=(math.radians(-12), 0.0, 0.0),
        tile="obsidian_purple",
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_paw.x, 1.44, 0.33),
        size=(1.36, 1.06, 0.66),
        tile="crimson_magma",
        face_tiles={"bottom": "crimson_magma", "back": "obsidian_purple", outer_box: "crimson_magma_b"},
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_paw.x, 1.94, 0.25),
        size=(1.32, 0.44, 0.50),
        tile="obsidian_purple",
    )
    vk.add_px_box(
        bm, uv, uv_reg,
        center=(p_paw.x, 1.24, 0.64),
        size=(1.28, 0.78, 0.38),
        rot_euler=(math.radians(16), 0.0, 0.0),
        tile="crimson_magma_b",
        face_tiles={"front": "crimson_magma"},
    )

    hind_toes = [
        (-0.48, 0.40, 0.60, 0.46,  0.04),
        ( 0.00, 0.44, 0.68, 0.50, -0.04),
        ( 0.48, 0.40, 0.60, 0.46,  0.04),
    ]
    _add_paw_toes(bm, uv, uv_reg, s, spec["paw"][0], knuckle_y=0.78, toe_specs=hind_toes)

    tag = "hindleg_L" if side > 0 else "hindleg_R"
    return [vk.finish_bm(f"CrimsonDragon_{tag}", bm, mat)]
