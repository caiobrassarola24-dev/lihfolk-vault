"""SeaKing (The Sea King) — World 3 Ocean Stage 18 FINAL BOSS (+1 Orbit)
Optimized Box-Rig (studlib.py): ~180 boxes / ~2,160 tris, 15 bones, 4 combat clips (Idle, Walk, Slash, Slam).
Supreme Atlantean Ocean Emperor with majestic flowing white beard & hair, towering 3-spire Poseidon Crown
with Ocean-Heart Pearl, floating Aqua Wave-Halo crest, winged gold & deep-sea pauldrons, imperial ocean cape,
Atlantean Pearl Buckler (Left), and Colossal Golden Poseidon Trident with blazing cyan prongs (Right).
"""
import math

NAME = 'SeaKing'
STUDS = 4.0

# Palette pre-calibrated for +1 Orbit sunny ocean lighting
PALETTE = dict(
    SK2='78c4d1',  # sunlit Atlantean sea-skin
    SK1='4e9eb0',  # mid oceanic skin
    SK3='2f6e80',  # shaded skin
    S1='1d649c',   # imperial ocean-blue cape & sea-scale tunic
    S2='113c66',   # deep abyssal navy shadow
    T1='1c9494',   # Atlantean deep teal armor plates
    T2='105c63',   # dark teal scale trim
    W2='edf4fa',   # majestic snow-white Poseidon beard, hair & brows
    W1='c4d4e3',   # shaded white beard layers
    G2='f8c442',   # radiant royal Atlantean gold
    G1='cc8616',   # rich burnished ocean-gold
    G3='87500e',   # deep antique gold
    D2='0f1826',   # recessed eye socket
    CY='2ef5ff',   # blazing Ocean-Heart cyan trident prongs & crown pearl (NEON!)
    GL='fff6b3',   # radiant divine golden-white Sea King eyes (NEON!)
)
GLOW = {'CY', 'GL'}
NOSTUD = ('D2', 'CY', 'GL')

TAU = math.tau
S = math.sin
C_ = math.cos
EASE = lambda u: u * u * (3 - 2 * u)

# 15-bone Supreme Ocean Emperor hierarchy (name, head, tail, parent; Z up, front -Y, left +X)
BONES = [
    ('root',   ( 0.00,  0.00, 0.00), ( 0.00,  0.00, 0.25), None),
    ('hips',   ( 0.00,  0.00, 1.00), ( 0.00,  0.00, 1.24), 'root'),
    ('body',   ( 0.00,  0.00, 1.24), ( 0.00,  0.00, 1.96), 'hips'),
    ('head',   ( 0.00, -0.02, 1.96), ( 0.00, -0.02, 2.74), 'body'),
    ('beard',  ( 0.00, -0.26, 2.02), ( 0.00, -0.34, 1.38), 'head'),
    ('halo',   ( 0.00,  0.38, 2.38), ( 0.00,  0.38, 3.00), 'body'),
    ('cape1',  ( 0.00,  0.36, 1.86), ( 0.00,  0.46, 1.15), 'body'),
    ('cape2',  ( 0.00,  0.46, 1.15), ( 0.00,  0.50, 0.36), 'cape1'),
    ('arm.L',  ( 0.72,  0.00, 1.76), ( 0.90, -0.06, 1.20), 'body'),
    ('fore.L', ( 0.90, -0.06, 1.20), ( 0.96, -0.32, 0.88), 'arm.L'),
    ('arm.R',  (-0.72,  0.00, 1.76), (-0.90,  0.02, 1.22), 'body'),
    ('fore.R', (-0.90,  0.02, 1.22), (-1.00, -0.34, 1.12), 'arm.R'),
    ('weapon', (-1.00, -0.34, 1.12), (-1.04, -0.46, 2.52), 'fore.R'),
    ('leg.L',  ( 0.36,  0.00, 1.00), ( 0.36,  0.00, 0.00), 'hips'),
    ('leg.R',  (-0.36,  0.00, 1.00), (-0.36,  0.00, 0.00), 'hips'),
]

HEAD = dict(scale=1.0, pivot=(0, -0.02, 1.96), bones=('head', 'beard'))


def build(K):
    span = K.span

    # ============================================================
    # 1. ATLANTEAN LEGS, SCALE GREAVES & GOLDEN EMPEROR BOOTS (feet at z=0.0)
    # ============================================================
    for sx, s in K.sides():
        lb = f'leg.{s}'
        cx = 0.36 * sx
        span(-0.18, 0.18, cx - 0.18, cx + 0.18, 0.54, 0.98, 'T1', lb)
        span(-0.19, 0.19, cx - 0.19, cx + 0.19, 0.62, 0.70, 'G1', lb)
        # Golden scalloped knee-crest + blazing cyan pearl
        span(-0.23, -0.14, cx - 0.17, cx + 0.17, 0.46, 0.62, 'G2', lb)
        span(-0.25, -0.20, cx - 0.06, cx + 0.06, 0.50, 0.58, 'CY', lb)
        # Winged golden shin greaves + outer aqua fin
        span(-0.19, 0.19, cx - 0.18, cx + 0.18, 0.14, 0.46, 'G1', lb)
        span(-0.20, 0.20, cx - 0.19, cx + 0.19, 0.28, 0.36, 'S1', lb)
        K.limb((cx + 0.16 * sx, 0.02, 0.36), (cx + 0.30 * sx, 0.14, 0.24), 0.12, 0.06, 'G2', lb, extend=0.01)
        # Imperial ocean-gold boots (flat at z=0.00)
        span(-0.30, 0.24, cx - 0.20, cx + 0.20, 0.00, 0.08, 'G3', lb)
        span(-0.28, 0.22, cx - 0.19, cx + 0.19, 0.06, 0.16, 'G1', lb)
        span(-0.32, -0.18, cx - 0.15, cx + 0.15, 0.06, 0.16, 'G2', lb)

    # ============================================================
    # 2. HIPS, ATLANTEAN SCALE FAULD & OCEAN-PEARL BELT
    # ============================================================
    span(-0.26, 0.26, -0.48, 0.48, 0.90, 1.18, 'T2', 'hips')
    for sx in (-1, 1):
        span(-0.28, 0.28, 0.44 * sx, 0.58 * sx, 0.72, 1.06, 'G1', 'hips')
        span(-0.29, 0.29, 0.48 * sx, 0.59 * sx, 0.78, 0.98, 'S1', 'hips')
    # Imperial Gold Belt + blazing Ocean-Heart buckle
    span(-0.31, 0.31, -0.52, 0.52, 1.08, 1.24, 'G1', 'hips')
    span(-0.32, 0.32, -0.53, 0.53, 1.14, 1.19, 'S1', 'hips')
    span(-0.36, -0.26, -0.14, 0.14, 1.06, 1.26, 'G2', 'hips')
    span(-0.38, -0.33, -0.07, 0.07, 1.11, 1.21, 'CY', 'hips')
    # Layered Atlantean front royal tabard (deep ocean blue + gold waves + cyan gems)
    span(-0.32, -0.24, -0.24, 0.24, 0.40, 1.06, 'S1', 'hips')
    span(-0.33, -0.25, -0.18, 0.18, 0.28, 0.42, 'G2', 'hips')
    for sx in (-1, 1):
        span(-0.34, -0.26, 0.18 * sx, 0.25 * sx, 0.40, 1.06, 'G1', 'hips')
    span(-0.35, -0.28, -0.07, 0.07, 0.36, 1.02, 'G2', 'hips')
    for zy in (0.48, 0.66, 0.84):
        span(-0.36, -0.31, -0.04, 0.04, zy, zy + 0.07, 'CY', 'hips')

    # ============================================================
    # 3. REGAL ATLANTEAN TORSO, SCALE CUIRASS & GOLDEN COLLAR
    # ============================================================
    span(-0.28, 0.28, -0.46, 0.46, 1.22, 1.54, 'SK1', 'body')
    span(-0.30, 0.28, -0.40, 0.40, 1.26, 1.48, 'T1', 'body')
    span(-0.34, 0.32, -0.62, 0.62, 1.48, 1.96, 'SK2', 'body')
    # Ornate golden sea-king breastplate harness + blazing Ocean-Heart Core!
    span(-0.37, 0.34, -0.58, 0.58, 1.54, 1.84, 'T1', 'body')
    span(-0.40, 0.38, -0.66, 0.66, 1.78, 1.98, 'G2', 'body')
    span(-0.42, 0.40, -0.62, 0.62, 1.84, 1.90, 'S1', 'body')
    span(-0.44, -0.35, -0.18, 0.18, 1.56, 1.80, 'G2', 'body')
    span(-0.47, -0.40, -0.10, 0.10, 1.61, 1.75, 'CY', 'body')

    # WINGED ATLANTEAN FIN-PAULDRONS (mounted on 'body' -> zero Slam clip!)
    for sx in (-1, 1):
        span(-0.36, 0.36, 0.56 * sx, 0.98 * sx, 1.78, 1.98, 'G2', 'body')
        span(-0.38, 0.38, 0.62 * sx, 1.04 * sx, 1.64, 1.80, 'T1', 'body')
        span(-0.39, 0.39, 0.60 * sx, 1.02 * sx, 1.74, 1.80, 'G1', 'body')
        # Sweeping golden-and-cyan ocean-fin shoulder wings!
        K.limb((0.78 * sx, 0.04, 1.96), (1.16 * sx, 0.08, 2.34), 0.16, 0.20, 'G2', 'body', extend=0.02)
        K.limb((0.84 * sx, 0.04, 1.86), (1.22 * sx, 0.08, 2.14), 0.14, 0.16, 'CY', 'body', extend=0.02)
        span(-0.41, -0.35, 0.74 * sx, 0.86 * sx, 1.72, 1.84, 'CY', 'body')

    # FLOATING ATLANTEAN AQUA WAVE-HALO CREST BEHIND HEAD ('halo' bone!)
    for deg in (-64, -38, -14, 14, 38, 64):
        ang = math.radians(deg)
        r0, r1 = 0.56, 0.84 if abs(deg) < 25 else 0.74
        x0, z0 = math.sin(ang) * r0, 2.36 + math.cos(ang) * r0
        x1, z1 = math.sin(ang) * r1, 2.36 + math.cos(ang) * r1
        K.limb((x0, 0.42, z0), (x1, 0.42, z1), 0.10, 0.07, 'G2', 'halo', extend=0.01)
        if abs(deg) in (14, 64):
            xm, zm = (x0 + x1) * 0.5, (z0 + z1) * 0.5
            K.limb((xm, 0.39, zm), (x1, 0.39, z1), 0.06, 0.08, 'CY', 'halo', extend=0.01)
    for deg in (-52, -26, 0, 26, 52):
        a0, a1 = math.radians(deg - 13), math.radians(deg + 13)
        p0 = (math.sin(a0) * 0.56, 0.42, 2.36 + math.cos(a0) * 0.56)
        p1 = (math.sin(a1) * 0.56, 0.42, 2.36 + math.cos(a1) * 0.56)
        K.limb(p0, p1, 0.08, 0.07, 'T1', 'halo', extend=0.02)

    # ============================================================
    # 4. IMPERIAL DEEP-OCEAN ROYAL CAPE (cape1 / cape2)
    # ============================================================
    span(0.30, 0.46, -0.60, 0.60, 1.58, 1.90, 'T1', 'cape1')
    span(0.34, 0.48, -0.62, 0.62, 1.50, 1.58, 'G2', 'cape1')
    span(0.36, 0.50, -0.64, 0.64, 1.02, 1.52, 'S1', 'cape1')
    for sx in (-1, 1):
        span(0.38, 0.52, 0.44 * sx, 0.62 * sx, 1.04, 1.50, 'G1', 'cape1')
    span(0.42, 0.56, -0.70, 0.70, 0.38, 1.06, 'S1', 'cape2')
    for sx in (-1, 1):
        span(0.44, 0.58, 0.48 * sx, 0.68 * sx, 0.38, 1.04, 'G1', 'cape2')
        span(0.44, 0.58, 0.22 * sx, 0.36 * sx, 0.40, 1.02, 'S2', 'cape2')
    span(0.44, 0.58, -0.70, 0.70, 0.28, 0.40, 'G2', 'cape2')
    span(0.45, 0.59, -0.66, 0.66, 0.34, 0.39, 'CY', 'cape2')

    # ============================================================
    # 5. ARMS, ATLANTEAN PEARL BUCKLER (Left) & POSEIDON TRIDENT (Right)
    # ============================================================
    # Left Arm + Atlantean Scalloped Pearl Shield Buckler!
    K.limb((0.72, 0.00, 1.74), (0.90, -0.06, 1.24), 0.25, 0.25, 'SK1', 'arm.L', extend=0.02)
    K.limb((0.78, -0.02, 1.56), (0.82, -0.04, 1.44), 0.30, 0.30, 'G2', 'arm.L', extend=0.01)
    span(-0.18, 0.12, 0.76, 1.04, 1.14, 1.30, 'G1', 'arm.L')
    K.limb((0.90, -0.06, 1.20), (0.96, -0.28, 0.90), 0.27, 0.27, 'G1', 'fore.L', extend=0.02)
    span(-0.44, -0.20, 0.82, 1.10, 0.76, 0.98, 'SK2', 'fore.L')
    # Ornate Atlantean Shell Buckler on outer left forearm!
    span(-0.56, 0.02, 1.06, 1.18, 0.64, 1.26, 'T1', 'fore.L')
    span(-0.60, 0.06, 1.12, 1.22, 0.72, 1.18, 'G2', 'fore.L')
    span(-0.44, -0.10, 1.18, 1.28, 0.82, 1.08, 'CY', 'fore.L')

    # Right Arm (gripping Colossal Golden Poseidon Trident!)
    K.limb((-0.72, 0.00, 1.74), (-0.90, 0.02, 1.26), 0.25, 0.25, 'SK1', 'arm.R', extend=0.02)
    K.limb((-0.78, 0.01, 1.56), (-0.82, 0.02, 1.44), 0.30, 0.30, 'G2', 'arm.R', extend=0.01)
    span(-0.14, 0.14, -1.04, -0.76, 1.14, 1.30, 'G1', 'arm.R')
    K.limb((-0.90, 0.02, 1.22), (-1.00, -0.30, 1.12), 0.27, 0.27, 'G1', 'fore.R', extend=0.02)
    K.limb((-0.94, -0.12, 1.18), (-0.98, -0.22, 1.14), 0.31, 0.31, 'T1', 'fore.R', extend=0.01)
    span(-0.48, -0.24, -1.14, -0.86, 1.00, 1.24, 'SK2', 'fore.R')

    # ============================================================
    # 6. SEA KING HEAD, MAJESTIC WHITE BEARD & 3-SPIRE POSEIDON CROWN
    # ============================================================
    span(-0.18, 0.18, -0.22, 0.22, 1.92, 2.08, 'SK3', 'head')
    # Regal Atlantean face + flowing white side hair & mane!
    span(-0.30, 0.28, -0.32, 0.32, 2.06, 2.54, 'SK2', 'head')
    span(0.14, 0.38, -0.38, 0.38, 1.92, 2.56, 'W1', 'head')
    for sx in (-1, 1):
        span(-0.16, 0.32, 0.28 * sx, 0.42 * sx, 2.02, 2.54, 'W2', 'head')
        # Piercing radiant golden-white divine eyes + thick white Poseidon brows!
        span(-0.35, -0.26, 0.08 * sx, 0.26 * sx, 2.26, 2.38, 'D2', 'head')
        span(-0.37, -0.31, 0.10 * sx, 0.24 * sx, 2.28, 2.36, 'GL', 'head')
        span(-0.38, -0.26, 0.06 * sx, 0.28 * sx, 2.38, 2.46, 'W2', 'head')
    # Sculpted nose & mustache
    span(-0.36, -0.28, -0.05, 0.05, 2.20, 2.36, 'SK1', 'head')
    span(-0.38, -0.24, -0.24, 0.24, 2.08, 2.18, 'W2', 'head')
    # MAJESTIC FLOWING WHITE POSEIDON BEARD ('beard' bone — flows over chestplate!)
    span(-0.38, -0.22, -0.32, 0.32, 1.84, 2.12, 'W2', 'beard')
    span(-0.40, -0.26, -0.26, 0.26, 1.62, 1.86, 'W2', 'beard')
    span(-0.42, -0.28, -0.18, 0.18, 1.44, 1.64, 'W1', 'beard')
    span(-0.43, -0.30, -0.10, 0.10, 1.32, 1.46, 'W2', 'beard')
    # Golden royal beard-clasp ring!
    span(-0.44, -0.30, -0.16, 0.16, 1.56, 1.64, 'G2', 'beard')

    # TOWERING 3-SPIRE GOLDEN POSEIDON CROWN + BLAZING OCEAN-HEART PEARL!
    span(-0.38, 0.36, -0.42, 0.42, 2.50, 2.68, 'G1', 'head')
    span(-0.40, 0.38, -0.44, 0.44, 2.56, 2.64, 'G2', 'head')
    span(-0.41, 0.39, -0.43, 0.43, 2.52, 2.56, 'S1', 'head')
    # Tall central crown spire + blazing Cyan Ocean-Heart Pearl (matches MobStyles.SeaKing!)
    span(-0.40, -0.24, -0.12, 0.12, 2.66, 3.16, 'G2', 'head')
    span(-0.44, -0.28, -0.14, 0.14, 2.66, 2.90, 'CY', 'head')
    # Left & right tall flanking golden spires
    for sx in (-1, 1):
        span(-0.38, -0.24, 0.24 * sx, 0.42 * sx, 2.66, 3.04, 'G1', 'head')
        span(-0.40, -0.26, 0.28 * sx, 0.40 * sx, 2.96, 3.10, 'G2', 'head')
        span(0.16, 0.32, 0.24 * sx, 0.40 * sx, 2.66, 2.94, 'G1', 'head')

    # ============================================================
    # 7. COLOSSAL GOLDEN POSEIDON TRIDENT (Right Hand — Final Boss Weapon!)
    # ============================================================
    K.limb((-0.98, -0.28, 0.08), (-1.04, -0.42, 2.34), 0.12, 0.12, 'G1', 'weapon', extend=0.02)
    for zs in (0.36, 0.84, 1.44, 1.94, 2.22):
        K.limb((-1.01, -0.35, zs), (-1.02, -0.38, zs + 0.10), 0.17, 0.17, 'T1', 'weapon', extend=0.01)
    # Iconic 3-Pronged Golden & Blazing Cyan Trident Head!
    tx, ty = -1.04, -0.44
    span(ty - 0.12, ty + 0.12, tx - 0.48, tx + 0.48, 2.26, 2.40, 'G2', 'weapon')
    span(ty - 0.14, ty + 0.14, tx - 0.18, tx + 0.18, 2.24, 2.44, 'CY', 'weapon')
    # Central towering prong (extra long + blazing cyan spearhead!)
    K.limb((tx, ty, 2.38), (tx, ty, 3.04), 0.13, 0.11, 'G2', 'weapon', extend=0.02)
    K.limb((tx, ty, 2.86), (tx, ty, 3.24), 0.10, 0.09, 'CY', 'weapon', extend=0.01)
    # Flanking curved golden outer prongs + blazing cyan barb tips!
    for sgn in (-1, 1):
        K.limb((tx + 0.38 * sgn, ty, 2.36), (tx + 0.44 * sgn, ty, 2.84), 0.11, 0.10, 'G1', 'weapon', extend=0.02)
        K.limb((tx + 0.44 * sgn, ty, 2.80), (tx + 0.34 * sgn, ty, 3.04), 0.08, 0.08, 'CY', 'weapon', extend=0.01)


# ============================================================
# COMBAT BOSS ANIMATIONS (Idle, Walk, Slash, Slam!)
# ============================================================
def idle(f):
    ph = TAU * f / 60
    return {
        'root_loc': (0, 0, 0.025 * S(ph)),
        'hips':     (2 * S(ph), 0, 2 * C_(ph)),
        'body':     (3 * S(ph), 0, -2 * C_(ph)),
        'head':     (-3 * S(ph + 0.5), 0, 5 * S(ph * 0.5)),
        'beard':    (4 + 5 * S(ph - 0.5), 0, 0),
        'halo':     (0, 6 * S(ph), 0),
        'arm.L':    (6 * S(ph), 0, -8),
        'fore.L':   (-18 + 5 * S(ph), 0, 0),
        'arm.R':    (-6 + 4 * S(ph), 0, 8),
        'fore.R':   (-18 - 4 * S(ph), 0, 0),
        'weapon':   (5 * S(ph), 0, 0),
        'cape1':    (7 + 5 * S(ph - 0.6), 0, 0),
        'cape2':    (9 + 8 * S(ph - 1.2), 0, 0),
    }


def walk(f):
    """Sovereign Ocean Emperor march."""
    ph = TAU * f / 24
    s = S(ph)
    return {
        'root_loc': (0, 0, abs(s) * 0.06),
        'hips':     (4, 5 * s, 4 * s),
        'body':     (6, -6 * s, -5 * s),
        'head':     (-5, 0, 4 * s),
        'beard':    (8 + 6 * abs(s), 0, -4 * s),
        'halo':     (-4 * abs(s), 8 * s, 0),
        'leg.L':    (26 * s, 0, 0),
        'leg.R':    (-26 * s, 0, 0),
        'arm.L':    (-22 * s, 0, -10),
        'fore.L':   (-22 + 8 * s, 0, 0),
        'arm.R':    (16 * s - 8, 0, 10),
        'fore.R':   (-22 - 5 * s, 0, 0),
        'weapon':   (8 * s, 0, 0),
        'cape1':    (15 + 8 * abs(s), 0, -4 * s),
        'cape2':    (18 + 11 * S(ph - 0.9), 0, -6 * s),
    }


def slash(f):
    """Poseidon Trident Riptide Sweep: windup (0..10) -> sweeping arc (10..18) -> settle (18..30)."""
    if f < 10:
        u = EASE(f / 10)
        return {
            'body':   (-10 * u, 0, -28 * u),
            'head':   (5 * u, 0, 18 * u),
            'beard':  (10 * u, 0, 10 * u),
            'halo':   (0, -14 * u, 0),
            'arm.R':  (-70 * u, 0, 26 * u),
            'fore.R': (-28 * u, 0, 0),
            'weapon': (-18 * u, 0, 0),
            'arm.L':  (22 * u, 0, -18 * u),
            'cape1':  (12 * u, 0, 10 * u),
            'cape2':  (18 * u, 0, 14 * u),
        }
    elif f < 18:
        u = EASE((f - 10) / 8)
        return {
            'body':   (-10 + 28 * u, 0, -28 + 64 * u),
            'head':   (5 - 9 * u, 0, 18 - 32 * u),
            'beard':  (10 + 4 * u, 0, 10 - 20 * u),
            'halo':   (0, -14 + 28 * u, 0),
            'arm.R':  (-70 + 118 * u, 0, 26 - 38 * u),
            'fore.R': (-28 + 18 * u, 0, 0),
            'weapon': (-18 + 60 * u, 0, 0),
            'arm.L':  (22 - 46 * u, 0, -18 + 6 * u),
            'cape1':  (12 + 6 * u, 0, 10 - 18 * u),
            'cape2':  (18 + 8 * u, 0, 14 - 24 * u),
        }
    else:
        u = EASE((f - 18) / 12)
        k = 1 - u
        return {
            'body':   (18 * k, 0, 36 * k),
            'head':   (-4 * k, 0, -14 * k),
            'beard':  (14 * k, 0, -10 * k),
            'halo':   (0, 14 * k, 0),
            'arm.R':  (48 * k, 0, -12 * k),
            'fore.R': (-10 * k, 0, 0),
            'weapon': (42 * k, 0, 0),
            'arm.L':  (-24 * k, 0, -12 * k),
            'cape1':  (18 * k, 0, -8 * k),
            'cape2':  (26 * k, 0, -10 * k),
        }


def slam(f):
    """Tsunami Trident Judgment: raise Poseidon Trident SKYWARD (0..12) -> drive into earth (12..19) -> recover (19..32)."""
    if f < 12:
        u = EASE(f / 12)
        return {
            'root_loc': (0, 0, 0.22 * u),
            'body':     (-12 * u, 0, 0),
            'head':     (-8 * u, 0, 0),
            'beard':    (14 * u, 0, 0),
            'halo':     (-8 * u, 0, 0),
            'arm.R':    (-58 * u, 0, 14 * u),
            'fore.R':   (-16 * u, 0, 0),
            'weapon':   (66 * u, 0, 0),
            'arm.L':    (-72 * u, 0, -18 * u),
            'fore.L':   (-22 * u, 0, 0),
            'cape1':    (10 * u, 0, 0),
            'cape2':    (14 * u, 0, 0),
        }
    elif f < 19:
        u = EASE((f - 12) / 7)
        return {
            'root_loc': (0, 0, 0.22 * (1 - u) - 0.12 * u),
            'body':     (-12 + 36 * u, 0, 0),
            'head':     (-8 + 16 * u, 0, 0),
            'beard':    (14 - 4 * u, 0, 0),
            'halo':     (-8 + 18 * u, 0, 0),
            'arm.R':    (-58 + 108 * u, 0, 14 * (1 - u)),
            'fore.R':   (-16 + 8 * u, 0, 0),
            'weapon':   (66 - 28 * u, 0, 0),
            'arm.L':    (-72 + 100 * u, 0, -18 * (1 - u)),
            'fore.L':   (-22 + 10 * u, 0, 0),
            'cape1':    (10 + 10 * u, 0, 0),
            'cape2':    (14 + 12 * u, 0, 0),
        }
    else:
        u = EASE((f - 19) / 13)
        k = 1 - u
        return {
            'root_loc': (0, 0, -0.12 * k),
            'body':     (24 * k, 0, 0),
            'head':     (8 * k, 0, 0),
            'beard':    (10 * k, 0, 0),
            'halo':     (10 * k, 0, 0),
            'arm.R':    (50 * k, 0, 0),
            'fore.R':   (-8 * k, 0, 0),
            'weapon':   (38 * k, 0, 0),
            'arm.L':    (28 * k, 0, 0),
            'fore.L':   (-12 * k, 0, 0),
            'cape1':    (20 * k, 0, 0),
            'cape2':    (26 * k, 0, 0),
        }


CLIPS = dict(
    Idle=(60, idle),
    Walk=(24, walk),
    Slash=(30, slash),
    Slam=(32, slam),
)

PREVIEW = dict(
    target=(0, -0.05, 1.56),
    ortho=4.65,
    pitch=16,
    shots=[('Slash', 16), ('Slam', 11)],
    loop='Walk',
    player=0,
)
