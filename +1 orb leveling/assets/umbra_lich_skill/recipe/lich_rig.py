"""Smooth 9-bone SkinnedMesh rig and 4-second seamless Necromancer Idle animation for Umbra Lich."""
from math import sin
from pathlib import Path
from rig_and_export import build_and_export, smooth_clamp as ss

ROOT = Path(__file__).parent
TITLE = 'Umbra Lich'


def rig(final):
    # Bone coordinates in pixel-aligned sculpt space (scaled cleanly to 2.5 studs by rig_and_export).
    bones = [
        ('Root',       None,        (0,    12,   2),   (0,    12,  32)),
        ('LowerRobe',  'Root',      (0,    18,  42),   (0,    10, 196)),
        ('BackTrain',  'LowerRobe', (0,    86, 126),   (0,   184,  24)),
        ('UpperBody',  'LowerRobe', (0,     4, 206),   (0,    -4, 304)),
        ('Head',       'UpperBody', (0,   -18, 302),   (0,   -26, 366)),
        ('Arm.R',      'UpperBody', (-68,  -6, 280),   (-114, -80, 248)),
        ('Scythe',     'Arm.R',     (-121, -92, 248),  (-139, -96, 375)),
        ('Arm.L',      'UpperBody', (68,    0, 278),   (124,  -12, 192)),
        ('Hand.L',     'Arm.L',     (128, -14, 186),   (144,  -22, 124)),
    ]

    def weights(p):
        x, y, z = p
        # Scythe & Staff (blade overhead + staff + spur + hanging chain)
        scythe_blade = ss(328, 354, z) * (1.0 - (1.0 - ss(40, 58, abs(x))) * (1.0 - ss(368, 384, z)))
        scythe_staff = ss(96, 110, -x) * ss(62, 78, -y)
        scythe_spur = ss(124, 142, -x) * ss(242, 266, z)
        scythe = max(scythe_blade, scythe_staff, scythe_spur)

        # Right arm bridging shoulder (-62) -> fist (-114)
        arm_r = (1.0 - scythe) * ss(60, 82, -x) * ss(208, 232, z) * (1.0 - ss(302, 326, z))

        # Left arm & splayed claw (+X)
        left_all = (1.0 - scythe) * ss(64, 86, x) * ss(100, 124, z) * (1.0 - ss(292, 316, z)) * (1.0 - ss(26, 52, y))
        hand_l = left_all * ss(112, 130, x) * (1.0 - ss(182, 206, z))
        arm_l = max(0.0, left_all - hand_l)

        # Hooded Head (Z > 296, centered)
        head = (1.0 - scythe) * ss(292, 314, z) * (1.0 - ss(38, 56, abs(x))) * (1.0 - ss(28, 52, y))

        # Upper Body (ribcage, pauldrons, shoulder horns, upper back mantle)
        upper_raw = (1.0 - scythe) * ss(196, 224, z)
        upper = max(0.0, upper_raw - head - arm_r - arm_l - hand_l)

        # Dramatic Back Cloak Train (+Y > 82, Z < 180)
        rem = max(0.0, 1.0 - scythe - arm_r - arm_l - hand_l - head - upper)
        train = rem * ss(72, 118, y) * (1.0 - ss(152, 196, z))
        lower = max(0.0, rem - train)

        return {
            'Scythe': scythe,
            'Arm.R': arm_r,
            'Arm.L': arm_l,
            'Hand.L': hand_l,
            'Head': head,
            'UpperBody': upper,
            'BackTrain': train,
            'LowerRobe': lower,
        }

    def idle(name, t):
        # Smooth 4-second periodic arcane Necromancer breathing + scythe channeling + claw beckon.
        if name == 'LowerRobe':
            return (0.45 * sin(t), 0.25 * sin(t + 0.4), 0.35 * sin(t - 0.3))
        if name == 'BackTrain':
            return (1.65 * sin(t - 0.55), 0.45 * sin(t + 0.3), 1.35 * sin(t - 0.4))
        if name == 'UpperBody':
            return (1.25 * sin(t - 0.15), 0.35 * sin(t + 0.2), 0.85 * sin(t - 0.2))
        if name == 'Head':
            return (2.10 * sin(t - 0.35), 1.35 * sin(t + 0.55), 1.05 * sin(t - 0.1))
        if name == 'Arm.R':
            return (1.35 * sin(t - 0.30), 0.65 * sin(t + 0.2), 0.80 * sin(t - 0.25))
        if name == 'Scythe':
            return (1.15 * sin(t - 0.60), 0.75 * sin(t - 0.35), 0.90 * sin(t - 0.50))
        if name == 'Arm.L':
            return (2.20 * sin(t - 0.40), -1.10 * sin(t + 0.35), -1.45 * sin(t - 0.25))
        if name == 'Hand.L':
            return (3.10 * sin(t - 0.85), -1.40 * sin(t - 0.30), -1.85 * sin(t - 0.65))
        return (0.0, 0.0, 0.0)

    build_and_export(
        ROOT / 'lich_retopology.blend',
        ROOT / 'lich_retopology.npz',
        ROOT / 'lich_hull.npz',
        ROOT / 'lich_atlas.png',
        ROOT,
        ROOT,
        'lich_source',
        TITLE,
        bone_specs=bones,
        weights_fn=weights,
        idle_fn=idle,
        final=final,
        view_sizes={
            'front': (520, 460),
            'left':  (560, 460),
            'back':  (520, 460),
            'right': (560, 460),
            'top':   (520, 520),
            'hero':  (580, 480),
        },
    )
