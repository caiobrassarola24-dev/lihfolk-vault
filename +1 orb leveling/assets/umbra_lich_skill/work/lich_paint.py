"""Multi-view Z-buffer orthographic UV projection painter for Umbra Lich (2048x2048 sRGB atlas).

Calibrated to exact Python-measured sub-pixel reference landmarks:
  FRONT cx=281.5, BACK cx=252.5, LEFT cx=268.0, RIGHT cx=298.0.
"""
from pathlib import Path
import numpy as np

from pet_core import camera_axes, project, smoothstep as ss
from project_paint import bake_atlas, build_clean_inpaint

ROOT = Path(__file__).parent

SPOTS = {
    'front': (
        (282, 96, 22, 24, 'skull'),
        (282, 178, 24, 30, 'crystal'),
        (257, 297, 20, 26, 'knee'),
        (305, 297, 20, 26, 'knee'),
        (282, 224, 24, 22, 'pelvis'),
    ),
    'left': (
        (222, 96, 22, 24, 'skull'),
        (226, 174, 20, 26, 'crystal'),
    ),
    'right': (
        (344, 96, 22, 24, 'skull'),
        (345, 174, 20, 26, 'crystal'),
    ),
}


def bake():
    refs = np.load(ROOT / 'lich_reference.npz')
    front = refs['front'].astype('float32')
    back = refs['back'].astype('float32')
    left = refs['left'].astype('float32')
    right = refs['right'].astype('float32')

    clean = {}
    for name, areas in SPOTS.items():
        rgb = refs[name]
        r, g, b = rgb.astype('int16').transpose(2, 0, 1)
        cloth = (r < 125) & (g < 105) & (b < 145)
        clean[name] = build_clean_inpaint(rgb, refs[name + '_sdf'], [a[:4] for a in areas], cloth)

    def paint(points, normals, views):
        x, y, z = points.T
        ax = np.abs(x)

        # Clean 3D semantic support masks in pixel-aligned sculpt coordinates
        skull_zone = (1.0 - ss(18.0, 32.0, ax)) * ss(14.0, 32.0, -y) * ss(298.0, 314.0, z) * (1.0 - ss(356.0, 370.0, z))
        crystal_zone = (1.0 - ss(15.0, 26.0, ax)) * ss(26.0, 40.0, -y) * ss(226.0, 240.0, z) * (1.0 - ss(274.0, 288.0, z))
        rib_chest = (1.0 - ss(48.0, 64.0, ax)) * ss(16.0, 34.0, -y) * ss(214.0, 232.0, z) * (1.0 - ss(294.0, 310.0, z))
        pelvis_zone = (1.0 - ss(22.0, 34.0, ax)) * ss(28.0, 42.0, -y) * ss(192.0, 202.0, z) * (1.0 - ss(220.0, 232.0, z))
        knee_zone = ss(10.0, 18.0, ax) * (1.0 - ss(36.0, 48.0, ax)) * ss(52.0, 66.0, -y) * ss(112.0, 124.0, z) * (1.0 - ss(154.0, 168.0, z))
        front_stole = (1.0 - ss(14.0, 24.0, ax)) * ss(52.0, 68.0, -y) * ss(24.0, 40.0, z) * (1.0 - ss(194.0, 210.0, z))
        back_banner = (1.0 - ss(24.0, 38.0, ax)) * ss(36.0, 56.0, y) * ss(168.0, 184.0, z) * (1.0 - ss(302.0, 318.0, z))

        # Scythe Blade, Spur, Dangling Chain & Staff 3D regions
        # Keep hood crown (|x|<38, z<382) strictly excluded from scythe_blade so cyan blade never marks top of hood!
        scythe_blade = ss(328.0, 352.0, z) * (1.0 - (1.0 - ss(38.0, 56.0, ax)) * (1.0 - ss(378.0, 392.0, z)))
        scythe_spur = ss(132.0, 148.0, -x) * ss(278.0, 296.0, z)
        scythe_chain = ss(148.0, 154.0, -x) * (1.0 - ss(164.0, 172.0, -x)) * ss(242.0, 254.0, z) * (1.0 - ss(334.0, 348.0, z))
        scythe_staff = ss(96.0, 106.0, -x) * (1.0 - ss(142.0, 152.0, -x)) * ss(72.0, 84.0, -y) * (1.0 - ss(358.0, 374.0, z))
        scythe_head = np.maximum(scythe_blade, scythe_spur)
        scythe_all = np.maximum.reduce([scythe_head, scythe_chain, scythe_staff])

        left_claw = ss(94.0, 114.0, x) * ss(96.0, 118.0, z) * (1.0 - ss(230.0, 255.0, z))
        shoulders = ss(46.0, 68.0, ax) * ss(250.0, 275.0, z) * (1.0 - ss(346.0, 364.0, z))

        colors = []
        scores = []
        for name, cam, img, sdf, depth in views:
            u, v, d = project(points, cam)
            _, _, look = camera_axes(cam)
            xx = np.clip(np.rint(u).astype(int), 0, img.shape[1] - 1)
            yy = np.clip(np.rint(v).astype(int), 0, img.shape[0] - 1)
            c = img[yy, xx].astype('float32')

            if name in SPOTS:
                amt = np.zeros_like(z)
                for cx, cy, rx, ry, kind in SPOTS[name]:
                    zone = 1.0 - ss(0.55, 1.32, ((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2)
                    support = {
                        'skull': skull_zone,
                        'crystal': crystal_zone,
                        'knee': knee_zone,
                        'pelvis': pelvis_zone,
                    }[kind]
                    matte = zone * (1.0 - support) * (1.0 - 0.95 * scythe_all)
                    amt = np.maximum(amt, matte)
                c = c * (1.0 - amt[:, None]) + clean[name][yy, xx] * amt[:, None]

            vis = 1.0 - ss(2.2, 18.0, depth[yy, xx] - d)
            align = np.clip(normals @ look, 0.0, 1.0)
            valid = ss(-3.5, 4.5, sdf[yy, xx])
            w = (align ** 4.8 + 4e-5) * (0.002 + 0.998 * vis) * (0.04 + 0.96 * valid)

            if name == 'front':
                w *= (1.70 + 4.8 * skull_zone + 4.2 * crystal_zone + 3.2 * rib_chest
                      + 3.5 * knee_zone + 3.0 * pelvis_zone + 2.8 * front_stole
                      + 3.4 * scythe_all + 2.2 * left_claw) * (1.0 - 0.94 * back_banner)
            elif name == 'back':
                w *= (1.68 + 4.6 * back_banner + 1.8 * left_claw) * (1.0 - 0.95 * rib_chest) * (1.0 - 0.85 * scythe_head)
            elif name == 'left':
                w *= (1.40 + 2.4 * left_claw + 1.6 * scythe_staff) * (1.0 - 0.72 * skull_zone) * (1.0 - 0.80 * crystal_zone)
            elif name == 'right':
                w *= (1.40 + 2.4 * scythe_staff) * (1.0 - 0.72 * skull_zone) * (1.0 - 0.80 * crystal_zone)
            elif name == 'top':
                top_ok = (1.0 - 0.995 * scythe_all) * (1.0 - 0.95 * ss(28.0, 62.0, -y))
                w *= (0.72 + 1.45 * shoulders + 0.85 * back_banner) * top_ok
            else:
                w *= 0.08

            colors.append(c)
            scores.append(w)

        w = np.asarray(scores, dtype='float32') ** 1.45
        w /= w.sum(axis=0, keepdims=True) + 1e-20
        rgb = np.einsum('vn,vnc->nc', w, np.asarray(colors, dtype='float32'))

        # ================================================================
        # CRISP DIRECT 3D SURFACE PINNING (EXACT CALIBRATED CENTERS!)
        # ================================================================
        u_f = np.clip(np.rint(x + 281.5).astype(int), 0, front.shape[1] - 1)
        v_f = np.clip(np.rint(434.0 - z).astype(int), 0, front.shape[0] - 1)

        # 1) Front-facing Screaming Skull, Cyan Eyes, Soul Crystal, Pelvic Skull, Twin Skull Knees & Front Stole
        f_facing = ss(0.22, 0.72, -normals[:, 1])
        front_pin = np.maximum.reduce([
            0.96 * skull_zone,
            0.96 * crystal_zone,
            0.92 * pelvis_zone,
            0.92 * knee_zone,
            0.88 * front_stole,
        ]) * f_facing
        rgb = rgb * (1.0 - front_pin[:, None]) + front[v_f, u_f] * front_pin[:, None]

        # 2) Back Centerpiece Cyan Rune Banner pinned cleanly from exact BACK (cx=252.5)
        u_b = np.clip(np.rint(252.5 - x).astype(int), 0, back.shape[1] - 1)
        v_b = np.clip(np.rint(433.0 - z).astype(int), 0, back.shape[0] - 1)
        b_facing = ss(0.22, 0.72, normals[:, 1])
        back_pin = 0.94 * back_banner * b_facing
        rgb = rgb * (1.0 - back_pin[:, None]) + back[v_b, u_b] * back_pin[:, None]

        # 3) DOUBLE-SIDED SPECTRAL SCYTHE BLADE & REAR SPUR pinned directly from calibrated FRONT (cx=281.5)!
        blade_pin = 0.96 * scythe_head
        rgb = rgb * (1.0 - blade_pin[:, None]) + front[v_f, u_f] * blade_pin[:, None]

        # Upward-facing armored bronze spine ridge along top of crescent
        spine_top = scythe_blade * ss(0.42, 0.80, normals[:, 2]) * ss(360.0, 392.0, z)
        bronze_spine = np.array([[136.0, 112.0, 96.0]], dtype='float32')
        rgb = rgb * (1.0 - 0.72 * spine_top[:, None]) + bronze_spine * (0.72 * spine_top[:, None])

        # 4) SCYTHE STAFF pinned cleanly around its EXACT Python-measured FRONT centerline (u=172 -> 142.5)
        staff_cx = np.interp(z, [0.0, 26.0, 108.0, 189.0, 248.0, 316.0, 375.0],
                             [-109.5, -110.0, -112.0, -115.0, -122.0, -131.0, -139.0])
        u_staff_f = np.clip(np.rint(281.5 + staff_cx + (x - staff_cx) * 0.55).astype(int), 0, front.shape[1] - 1)
        # Leave skeletal fist grip zone (z = 230..266) free so fingers wrapping the staff stay super crisp!
        staff_pin = 0.92 * scythe_staff * (1.0 - 0.92 * ss(226.0, 238.0, z) * (1.0 - ss(258.0, 270.0, z)))
        rgb = rgb * (1.0 - staff_pin[:, None]) + front[v_f, u_staff_f] * staff_pin[:, None]

        # 5) DANGLING CHAIN pinned cleanly to EXACT FRONT bronze chain centerline (u=124)
        u_chain = np.full_like(u_f, 124)
        chain_pin = 0.94 * scythe_chain
        rgb = rgb * (1.0 - chain_pin[:, None]) + front[v_f, u_chain] * chain_pin[:, None]

        # 6) Hood crown top protection so cyan blade above never bleeds onto top of cowl in TOP view
        hood_top = (1.0 - ss(26.0, 44.0, ax)) * (1.0 - ss(28.0, 48.0, np.abs(y + 10.0))) * ss(330.0, 352.0, z) * (1.0 - ss(376.0, 386.0, z)) * ss(0.25, 0.72, normals[:, 2])
        hood_dark = np.array([[56.0, 40.0, 74.0]], dtype='float32')
        rgb = rgb * (1.0 - 0.96 * hood_top[:, None]) + hood_dark * (0.96 * hood_top[:, None])

        # 7) Ground underside dark gothic shadow tint
        underside = (1.0 - ss(4.0, 22.0, z)) * ss(0.35, 0.80, -normals[:, 2])
        dark_base = np.array([[28.0, 18.0, 38.0]], dtype='float32')
        rgb = rgb * (1.0 - 0.82 * underside[:, None]) + dark_base * (0.82 * underside[:, None])

        return rgb

    bake_atlas(
        ROOT / 'lich_reference.npz',
        ROOT / 'lich_retopology.npz',
        ROOT / 'lich_hull.npz',
        ROOT / 'lich_atlas.png',
        size=2048,
        paint_fn=paint,
        gutter_pad=22,
        bg_fill=(32, 22, 44),
    )
