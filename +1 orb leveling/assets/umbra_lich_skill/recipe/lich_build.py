"""Pixel-calibrated watertight SDF sculpt and stage runner for Umbra Lich (pets-3d-portatil skill)."""
import argparse
import math
import os
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, os.environ.get('PET_TOOLKIT', str(Path(__file__).resolve().parents[2] / 'scripts')))
from pet_core import Sculpt, smooth_union, smooth_subtract, smoothstep

STEM = 'lich'
TITLE = 'Umbra Lich'

# Pixel-calibrated orthographic cameras matching extract.py TARGET_SIZES & lod_optimize.DEFAULT_WINDOWS.
# Coordinate system: X lateral (+X = Lich's left claw, -X = Lich's right scythe), -Y front, +Z up (floor Z=0).
CAMERAS = {
    'front': (0.0,   0.0, 281.5, 434.0, 1.00, 1.00),
    'left':  (90.0,  0.0, 268.0, 434.0, 1.00, 1.00),
    'back':  (180.0, 0.0, 252.5, 433.0, 1.00, 1.00),
    'right': (-90.0, 0.0, 298.0, 434.0, 1.00, 1.00),
    'top':   (0.0,  88.0, 248.0, 250.0, 1.00, 1.06),
    'hero':  (24.0,  6.5, 292.0, 444.0, 0.98, 0.99),
}


def obb(g, center, radii, normal=(0, -1, 0), twist=0.0, bevel=2.8, blend=3.5):
    """Oriented beveled box primitive in SDF space."""
    p = np.array(center, dtype='float64')
    n = np.array(normal, dtype='float64')
    n /= np.linalg.norm(n)
    ref = (0.0, 0.0, 1.0) if abs(n[2]) < 0.96 else (1.0, 0.0, 0.0)
    u = np.cross(ref, n)
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    a = math.radians(twist)
    u, v = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
    pad = float(sum(radii)) + blend + 3.0
    ix, x, y, z = g.volume(p - pad, p + pad)
    delta = (x - p[0], y - p[1], z - p[2])
    d = [np.abs(sum(q * ax for q, ax in zip(delta, axis))) - h + bevel for axis, h in zip((u, v, n), radii)]
    q = np.maximum(np.maximum(d[0], d[1]), d[2])
    sdf = bevel - np.sqrt(sum(np.maximum(t, 0.0) ** 2 for t in d)) - np.minimum(q, 0.0)
    g.field[ix] = smooth_union(g.field[ix], sdf.astype('float32'), blend)


def carve_scythe_blade(g, ref):
    """Sculpt the towering spectral crescent scythe blade, armored spine, collar & rear spur
    using the exact calibrated front_sdf intersected with a smooth curved 3D blade manifold.
    """
    sdf_f = ref['front_sdf']
    h_f, w_f = sdf_f.shape
    cx, cy = CAMERAS['front'][2], CAMERAS['front'][3]

    # Bounding volume covering rear spur (-224..-132) + collar (-139, -96, 375) + main crescent (-139..+116, z 275..432).
    ix, x, y, z = g.volume((-228, -166, 268), (126, 86, 434))
    u = np.clip(np.rint(x + cx).astype(int), 0, w_f - 1)
    v = np.clip(np.rint(cy - z).astype(int), 0, h_f - 1)
    sil = sdf_f[v, u]

    # Exclude the hood/shoulder/head region below the crescent arc so only the scythe itself is carved here.
    hood_cut = np.sqrt(((x - 0.0) / 56.0) ** 2 + ((z - 325.0) / 52.0) ** 2)
    horn_cut_l = np.sqrt(((x - 86.0) / 48.0) ** 2 + ((z - 314.0) / 42.0) ** 2)
    horn_cut_r = np.sqrt(((x + 76.0) / 40.0) ** 2 + ((z - 308.0) / 36.0) ** 2)
    staff_keep = (x < -124.0) & (z > 338.0)
    above_hood = ((hood_cut > 1.05) & (horn_cut_l > 1.05) & (horn_cut_r > 1.08)) | staff_keep
    # Keep ONLY the actual curved rear spur crescent (z > diagonal underside) and main overhead crescent —
    # cleanly excludes the dark gap & dangling chain area below the spur!
    spur_floor = 282.0 + np.maximum(0.0, x + 210.0) * 1.10
    crescent_floor = 354.0 - 0.0018 * (x - 4.0) ** 2
    in_spur = (x <= -134.0) & (z >= spur_floor)
    in_main = (x > -134.0) & (z >= crescent_floor - 16.0)
    mask_keep = above_hood & (in_spur | in_main)

    # Smooth 3D curved Y-surface matching FRONT, LEFT, BACK & RIGHT:
    #   rear spur tip (-212, y=-146) -> collar (-139, y=-96) -> apex (-20, y=-26) -> tip (+106, y=+60).
    t = np.clip((x + 212.0) / 318.0, 0.0, 1.0)
    y_plane = -146.0 + 206.0 * t + 8.0 * np.sin(np.pi * t)

    # Thicker armored bronze outer spine (~10.5px half-thick), crisp glowing spectral blade (~5.8..8.0px half-thick).
    thick = 5.4 + 5.2 * smoothstep(2.0, 22.0, sil) + 3.6 * smoothstep(375.0, 410.0, z)
    d_collar = np.sqrt((x + 139.0) ** 2 + (z - 375.0) ** 2)
    thick = thick + 9.5 * (1.0 - smoothstep(14.0, 36.0, d_collar))

    slab = thick - np.abs(y - y_plane)
    # Inset silhouette by 1.8px so geometry stays strictly inside the bright painted foreground of FRONT!
    blade_sdf = np.minimum(sil - 1.8, slab)
    blade_sdf = np.where(mask_keep, blade_sdf, -30.0)
    g.field[ix] = smooth_union(g.field[ix], blade_sdf.astype('float32'), 3.0)

    # Reinforce the diamond bronze rune collar housing around exact (-139, -96, 375)
    obb(g, (-139, -96, 375), (20, 20, 15), (-0.42, -0.88, 0.22), twist=45, bevel=3.0, blend=3.8)
    obb(g, (-139, -96, 375), (12, 12, 18), (-0.42, -0.88, 0.22), twist=45, bevel=2.0, blend=2.8)
    # Armored outer spine rib tucked cleanly inside top edge
    spine_pts = [
        (-205, -142, 294), (-184, -128, 338), (-152, -106, 369),
        (-118, -84, 392), (-74, -56, 408), (-20, -24, 414),
        (32, 10, 401), (76, 38, 374), (102, 56, 344),
    ]
    spine_rads = [4.5, 7.0, 10.5, 10.0, 9.6, 9.2, 8.4, 7.0, 4.4]
    g.path(spine_pts, spine_rads, blend=3.2)

    # Single clean sculpted forged-bronze chain hanging straight down from spur underside at EXACT FRONT x=-157.3 (u=124.2)
    g.path([
        (-156, -112, 344), (-157.5, -114, 326), (-157.5, -114, 300),
        (-157.5, -113, 274), (-157.5, -112, 248),
    ], [5.4, 4.8, 4.6, 4.6, 4.4], blend=2.4)


def sculpt_robe_and_train(g, ref):
    """Build the multi-tiered gothic tattered purple robe & dramatic trailing back cloak,
    calibrated directly to FRONT, LEFT, BACK & RIGHT silhouettes with crisp 3D tattered pleats.
    """
    # 1. Core continuous bell-cone robe volume (Z = 0 -> 215), wider laterally and sweeping far back (+Y -> +190)
    # Build analytically in 3D for ultra-smooth, watertight ground contact and exact profile match.
    ix, x, y, z = g.volume((-205, -115, -4), (205, 215, 232))
    t = np.clip((218.0 - z) / 218.0, 0.0, 1.0)  # 0 at waist (z=218), 1 at floor (z=0)
    # Lateral radius grows from 48 at waist to 156 at bottom
    rx = 48.0 + 108.0 * (t ** 1.08)
    # Front radius grows moderately (46 -> 84); back sweeps dramatically out to trailing cape (+56 -> +186)!
    ry_front = 46.0 + 38.0 * (t ** 1.05)
    ry_back = 56.0 + 132.0 * (t ** 1.18)
    # Centerline shifts slightly backward as cloak sweeps back
    yc = 4.0 + 44.0 * (t ** 1.25)
    dy = y - yc
    ry = np.where(dy < 0.0, ry_front + 44.0 * (t ** 1.25), ry_back - 44.0 * (t ** 1.25))
    ry = np.maximum(ry, 32.0)

    # Gentle organic fluted cloak pleat waves around circumference
    ang = np.arctan2(x, -dy)
    pleat = 1.0 + 0.055 * np.cos(14.0 * ang) * (0.25 + 0.75 * t)
    r_norm = np.sqrt((x / (rx * pleat)) ** 2 + (dy / (ry * pleat)) ** 2)
    cone_sdf = (1.0 - r_norm) * np.minimum(rx, ry) * 0.78
    # Cap cleanly at waist z=224
    cone_sdf = np.minimum(cone_sdf, 224.0 - z)
    g.field[ix] = smooth_union(g.field[ix], cone_sdf.astype('float32'), 5.5)

    # 2. Cascading 3-Tier Tattered Cloak Blade Strips around the entire skirt & flowing back train!
    def robe_surface_pt(a_rad, z_val, r_boost=1.0):
        tv = max(0.0, min(1.0, (218.0 - z_val) / 218.0))
        ca, sa = math.cos(a_rad), math.sin(a_rad)  # +1 front (-Y), -1 back (+Y)
        back_w = max(0.0, -ca) ** 1.25
        rx_v = (48.0 + 114.0 * (tv ** 1.08)) * r_boost
        ry_v = (46.0 + 42.0 * (tv ** 1.05) + back_w * (112.0 * (tv ** 1.15))) * r_boost
        px = sa * rx_v
        py = -ca * ry_v + back_w * 12.0 * tv
        n = (sa, -ca, 0.28)
        return (px, py, z_val), n

    # Tier 3: Lowest sweeping jagged violet tips (Z = 128 -> 4), flaring to exact silhouette span!
    n3 = 18
    for k in range(n3):
        a = (k + 0.5) * math.tau / n3
        if math.cos(a) > 0.86:
            continue  # Leave crisp central valley for front rune stole & twin skull knees
        p_top, n = robe_surface_pt(a, 128.0, 0.96)
        p_tip, _ = robe_surface_pt(a, 4.0 + (k % 2) * 10.0, 1.08 + 0.04 * (k % 2))
        g.blade(p_top, p_tip, width=25.0, depth=13.0, normal=n, blend=4.2, power=2.4)

    # Tier 2: Mid-skirt overlapping ragged strips (Z = 186 -> 56)
    n2 = 14
    for k in range(n2):
        a = k * math.tau / n2
        if math.cos(a) > 0.72:
            continue
        p_top, n = robe_surface_pt(a, 188.0, 1.02)
        p_tip, _ = robe_surface_pt(a, 54.0 + (k % 2) * 14.0, 1.07)
        g.blade(p_top, p_tip, width=27.0, depth=13.5, normal=n, blend=4.5, power=2.4)

    # Tier 1: Upper waist layered mantle strips (Z = 230 -> 125)
    n1 = 12
    for k in range(n1):
        a = (k + 0.5) * math.tau / n1
        if math.cos(a) > 0.68:
            continue
        p_top, n = robe_surface_pt(a, 234.0, 1.05)
        p_tip, _ = robe_surface_pt(a, 122.0 + (k % 2) * 12.0, 1.06)
        g.blade(p_top, p_tip, width=25.0, depth=13.0, normal=n, blend=4.5, power=2.4)

    # Extra dramatic back trailing cloak fin tips matching LEFT (u -> 480, y -> +202) & RIGHT (u -> 84)
    for sx in (-1, 0, 1):
        g.blade((sx * 42.0, 108.0, 124.0), (sx * 68.0, 198.0 - abs(sx) * 18.0, 8.0),
                width=30.0, depth=14.0, normal=(sx * 0.25, 0.90, 0.36), blend=4.8)

    # 3. Sculpted Front Relief Features: Center Rune Stole + Twin Sculpted Skull Knee-Guards & Shins!
    # Center front cyan rune apron
    g.blade((0.0, -56.0, 206.0), (0.0, -86.0, 32.0), width=18.0, depth=10.0, normal=(0, -0.96, 0.28), blend=3.5)
    for sx in (-1, 1):
        # Armored thigh ridge & Shin bone column flanking center stole
        g.bone((sx * 24.0, -52.0, 196.0), (sx * 26.0, -68.0, 140.0), 14.0, 13.0, blend=4.0)
        g.bone((sx * 26.0, -68.0, 134.0), (sx * 31.0, -76.0, 24.0), 12.5, 11.5, blend=4.0)
        # Sculpted protruding Bone Skull Knee-Guard at (x = ±24, y = -74, z = 136)
        g.ell_plane((sx * 24.0, -74.0, 138.0), (15.5, 20.5, 11.0), (sx * 0.14, -0.98, 0.12), blend=3.5, power=2.5)
        # Flank diagonal cyan rune stoles (front-side & rear-side)
        g.blade((sx * 54.0, -40.0, 194.0), (sx * 116.0, -48.0, 38.0),
                width=18.0, depth=10.5, normal=(sx * 0.80, -0.55, 0.24), blend=3.8)
        g.blade((sx * 52.0, 62.0, 194.0), (sx * 110.0, 134.0, 44.0),
                width=19.0, depth=11.0, normal=(sx * 0.62, 0.72, 0.30), blend=3.8)


def build_volume():
    ref = np.load(ROOT / 'lich_reference.npz')
    # Fine 2.04px voxel spacing keeps skull, fingers, horns, chains, and tattered tips razor-crisp!
    g = Sculpt((-234, -170, -8), (218, 222, 438), step=2.04)

    # ================================================================
    # 1. LOWER ROBE SKIRT, BACK TRAIN, SKULL KNEES & RUNE STOLES
    # ================================================================
    sculpt_robe_and_train(g, ref)

    # ================================================================
    # 2. TORSO CORE, EXPOSED RIBCAGE, BLAZING SOUL CRYSTAL & PELVIS
    # ================================================================
    # Thoracic core (Z = 205 -> 318)
    g.ell((0.0, 6.0, 264.0), (54.0, 44.0, 62.0), blend=8.0, power=2.45)
    # Recessed dark ribcage chest backing
    g.ell((0.0, -18.0, 258.0), (44.0, 26.0, 46.0), blend=6.0, power=2.3)
    # Back upper cape yoke flowing cleanly from hood into back robe train
    g.ell((0.0, 34.0, 272.0), (66.0, 40.0, 56.0), blend=8.0, power=2.35)
    # Back Centerpiece Cyan Rune Banner (Z = 306 -> 176, snug against upper back cape so LEFT/RIGHT profile stays clean!)
    g.blade((0.0, 44.0, 306.0), (0.0, 90.0, 176.0), width=23.0, depth=9.0, normal=(0.0, 0.90, 0.42), blend=3.8)

    # Sculpted Pelvic Bone Skull Clasp (0, -44, 210)
    g.ell_plane((0.0, -46.0, 210.0), (20.0, 18.0, 12.0), (0.0, -0.98, 0.14), blend=3.5, power=2.4)
    for sx in (-1, 1):
        g.bone((sx * 10.0, -44.0, 212.0), (sx * 36.0, -34.0, 222.0), 8.0, 5.5, blend=3.5)

    # BLAZING FACETED AMETHYST SOUL CRYSTAL protruding inside the ribcage at (0, -45, 256)!
    g.crystal(
        center=(0.0, -43.0, 256.0),
        bottom=(9.0, 8.0, -24.0, 0.0, -1.0),
        waist=(17.0, 14.0, 0.0, 0.0, -4.0),
        peak=(9.0, 8.0, 24.0, 0.0, -1.0),
        angle=math.pi / 4.0,
        blend=3.0,
    )

    # 4 Pairs of Curved Sculpted Bone Ribs + Clavicles cradling the Soul Crystal!
    for sx in (-1, 1):
        # Clavicle
        g.path([(sx * 10.0, -42.0, 290.0), (sx * 34.0, -38.0, 296.0), (sx * 58.0, -22.0, 304.0)],
               [6.5, 7.2, 6.2], blend=3.0)
        for z_in, z_out, xm, rad in (
            (276.0, 286.0, 50.0, 6.4),
            (258.0, 268.0, 53.0, 6.6),
            (241.0, 250.0, 49.0, 6.2),
            (226.0, 234.0, 42.0, 5.6),
        ):
            g.path([
                (sx * 17.0, -46.0, z_in),
                (sx * (xm * 0.72), -42.0, z_in + 4.0),
                (sx * xm, -24.0, z_out),
                (sx * (xm * 0.88), -4.0, z_out + 2.0),
            ], [rad * 0.78, rad, rad * 0.95, rad * 0.80], blend=2.8)

    # ================================================================
    # 3. POINTED GOTHIC HOOD COWL + RECESSED SCREAMING LICH SKULL
    # ================================================================
    # Pointed gothic hood outer cowl dome (peaking at z=370)
    g.ell((0.0, -6.0, 332.0), (39.0, 44.0, 40.0), blend=6.5, power=2.3)
    # Tapered pointed cowl peak arching backward (matching FRONT z=370 & LEFT hood dome y=+17)
    g.path([
        (0.0, -34.0, 366.0), (0.0, -14.0, 370.0),
        (0.0,  10.0, 358.0), (0.0,  26.0, 336.0),
    ], [14.0, 22.0, 20.0, 16.0], blend=5.0)
    # Draped thick hood front sides framing the skull
    for sx in (-1, 1):
        g.path([
            (sx * 12.0, -38.0, 364.0),
            (sx * 29.0, -36.0, 338.0),
            (sx * 38.0, -30.0, 306.0),
        ], [11.0, 13.5, 15.0], blend=4.2)
    # Recessed screaming Lich Skull + elongated screaming lower jaw inside hood cavity
    g.ell((0.0, -36.0, 336.0), (20.0, 22.0, 22.0), blend=3.5, power=2.35)
    # Cheekbones + Brow + Open Screaming Lower Jaw (z = 306..324)
    g.ell((0.0, -40.0, 314.0), (14.5, 16.0, 15.0), blend=3.2, power=2.3)
    # Neck spine bridging skull cleanly into ribcage
    g.bone((0.0, -20.0, 316.0), (0.0, -14.0, 286.0), 17.0, 20.0, blend=5.0)

    # ================================================================
    # 4. LAYERED SHOULDER PAULDRONS, 3 CURVED BONE HORNS PER SIDE & CHAINS
    # ================================================================
    for sx in (-1, 1):
        # Solid shoulder bridge housing
        g.ell((sx * 64.0, 0.0, 292.0), (36.0, 44.0, 34.0), blend=6.5, power=2.5)
        # 3-Tier overlapping ragged armored pauldron mantle plates
        for px, py, pz, rx, ry, rz, tw in (
            (66.0,  0.0, 304.0, 28.0, 38.0, 11.0, -14.0),
            (84.0,  4.0, 282.0, 28.0, 40.0, 11.0, -24.0),
            (96.0,  8.0, 258.0, 26.0, 40.0, 11.0, -34.0),
        ):
            obb(g, (sx * px, py, pz), (rx, ry, rz), (sx * 0.45, 0.08, 0.88), twist=sx * tw, bevel=2.8, blend=4.2)
        # Back shoulder cape feather blades cascading from shoulders into upper back mantle
        for k in range(3):
            g.blade((sx * (46.0 + k * 20.0), 22.0 + k * 6.0, 296.0 - k * 14.0),
                    (sx * (72.0 + k * 24.0), 74.0 + k * 10.0, 206.0 - k * 14.0),
                    width=22.0, depth=11.0, normal=(sx * 0.35, 0.86, 0.34), blend=4.2)

        # 3 Sweeping Curved Bone Shoulder Horns per side (matching FRONT, LEFT, BACK, RIGHT, TOP!)
        horn_sets = [
            ([(sx * 58, -16, 306), (sx * 72, -14, 330), (sx * 82, -2, 345), (sx * 84, 12, 338)], [9.0, 7.2, 5.2, 3.6]),
            ([(sx * 74,   4, 298), (sx * 92,  12, 322), (sx * 104, 26, 334), (sx * 106, 40, 322)], [9.2, 7.4, 5.4, 3.6]),
            ([(sx * 84,  24, 284), (sx * 102, 36, 306), (sx * 112, 50, 314), (sx * 114, 64, 300)], [8.6, 6.8, 5.0, 3.5]),
        ]
        for pts, rads in horn_sets:
            g.path(pts, rads, blend=3.2)

        # Sculpted heavy bronze shoulder chains hugging the front/side/back mantle cleanly (single-shell safe!)
        g.path([
            (sx * 54, -36, 296), (sx * 64, -40, 256), (sx * 78, -28, 212),
            (sx * 88,   8, 198), (sx * 82,  48, 224), (sx * 62,  66, 272),
        ], [6.2, 5.8, 5.8, 5.8, 5.8, 6.0], blend=3.0)

    # ================================================================
    # 5. RIGHT ARM (-X) + TOWERING SCYTHE STAFF + SPECTRAL CRESCENT BLADE
    # ================================================================
    p_r_sh = (-76.0, -8.0, 266.0)
    p_r_el = (-98.0, -34.0, 234.0)
    p_r_wr = (-118.0, -84.0, 246.0)
    # Upper sleeve + draped sleeve tatter + skeletal forearm + gripping fist
    g.bone((-52.0, -6.0, 276.0), p_r_sh, 24.0, 22.0, blend=5.5)
    g.bone(p_r_sh, p_r_el, 22.0, 17.0, blend=5.0)
    g.blade((-86.0, -14.0, 256.0), (-96.0, 14.0, 186.0), width=18.0, depth=10.0, normal=(-0.82, 0.45, 0.35), blend=4.0)
    g.bone(p_r_el, p_r_wr, 14.0, 12.5, blend=4.5)
    # Skeletal fist firmly clasping the scythe staff at exact FRONT/LEFT (-121, -92, 248)
    g.ell((-121.0, -92.0, 248.0), (16.5, 16.5, 17.5), blend=4.0, power=2.5)

    # Towering Scythe Staff aligned to Python-verified EXACT FRONT (cx=281.5) & LEFT (cx=268.0) centerlines!
    staff_pts = [
        (-109.5, -90.0,   0.0),
        (-110.0, -90.5,  26.0),
        (-112.0, -91.0, 108.0),
        (-115.0, -91.5, 189.0),
        (-122.0, -92.0, 248.0),
        (-131.0, -94.0, 316.0),
        (-139.0, -96.0, 375.0),
    ]
    g.path(staff_pts, [8.2, 8.0, 7.6, 7.8, 8.2, 8.6, 10.5], blend=2.8)
    # Raised forged-bronze rune bands at EXACT FRONT ring positions
    for rx_p, ry_p, z_ring in (
        (-110.0, -90.5,  26.0),
        (-112.0, -91.0, 108.0),
        (-115.0, -91.5, 189.0),
        (-131.0, -94.0, 316.0),
    ):
        obb(g, (rx_p, ry_p, z_ring), (9.8, 9.8, 8.2), (0.0, -1.0, 0.0), bevel=2.0, blend=2.4)

    # Carve exact 2D-calibrated 3D curved Spectral Scythe Blade, Rear Spur & Dangling Chain!
    carve_scythe_blade(g, ref)

    # ================================================================
    # 6. LEFT ARM (+X) + ARTICULATED SPLAYED SKELETAL CLAW HAND
    # ================================================================
    p_l_sh = (76.0, 0.0, 266.0)
    p_l_el = (106.0, -4.0, 224.0)
    p_l_wr = (128.0, -14.0, 186.0)
    p_l_palm = (139.0, -20.0, 166.0)

    g.bone((52.0, 0.0, 276.0), p_l_sh, 24.0, 22.0, blend=5.5)
    g.bone(p_l_sh, p_l_el, 22.0, 16.5, blend=5.0)
    g.blade((90.0, 14.0, 254.0), (104.0, 38.0, 182.0), width=19.0, depth=10.5, normal=(0.80, 0.52, 0.30), blend=4.0)
    g.bone(p_l_el, p_l_wr, 14.0, 12.5, blend=4.5)
    # Ornate bronze wrist cuff
    obb(g, p_l_wr, (14.0, 14.0, 11.0), (0.65, -0.25, -0.70), bevel=2.4, blend=3.2)
    # Broad sculpted skeletal palm
    g.bone(p_l_wr, p_l_palm, 13.0, 15.5, blend=3.8)
    g.ell(p_l_palm, (16.0, 14.0, 15.0), blend=3.5, power=2.4)

    # Thumb + 4 Dramatic Splayed Curved Skeletal Claw Fingers (thick enough >= 4.2px to survive LOD cleanly!)
    claw_fingers = [
        # Thumb curling inward-down
        [(128, -26, 162), (114, -32, 148), (109, -30, 132)],
        # Index finger
        [(132, -26, 156), (124, -32, 134), (122, -26, 114)],
        # Middle finger (longest)
        [(142, -22, 156), (144, -26, 130), (138, -18, 108)],
        # Ring finger
        [(150, -16, 158), (158, -18, 134), (150, -10, 114)],
        # Pinky finger
        [(154, -8,  164), (165, -8,  144), (158,  0,  126)],
    ]
    for f_pts in claw_fingers:
        g.path(f_pts, [6.4, 5.2, 4.1], blend=2.4)

    # Finalize watertight connected shell, clip floor at Z=1.5, smooth gently, save lich_hull.npz
    g.finalize_and_save(ROOT / 'lich_hull.npz', CAMERAS, floor_z=1.5, smooth_sigma=0.58)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument('--stage', choices=('volume', 'paint', 'rig'), required=True)
    p.add_argument('--final', action='store_true')
    args = p.parse_args(argv)
    if args.stage == 'volume':
        build_volume()
    elif args.stage == 'paint':
        from lich_paint import bake
        bake()
    else:
        from lich_rig import rig
        rig(args.final)


if __name__ == '__main__':
    main()
