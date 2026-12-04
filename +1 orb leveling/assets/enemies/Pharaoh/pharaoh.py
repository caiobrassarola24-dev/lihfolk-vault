"""Pharaoh (The Pharaoh) — World 2 Desert Stage 18 FINAL BOSS (+1 Orbit)
Optimized Box-Rig (studlib.py): ~195 boxes / ~2,340 tris, 15 bones, 4 combat clips (Idle, Walk, Slash, Slam).
Supreme Sun-King Pharaoh with majestic Gold & Lapis Nemes, Double Crown + Cobra Uraeus,
floating Solar Halo Crest behind shoulders, braided Pharaoh beard, ornate royal cape,
Colossal Solar-Orb Ankh Scepter (Right Hand), and Royal Golden Flail (Left Hand).
"""
import math

NAME = 'Pharaoh'
STUDS = 4.0

# Palette pre-calibrated for +1 Orbit sunny lighting (rich royal gold, lapis, bronze, ivory, crimson + dual Neon!)
PALETTE = dict(
    G2='f8c640',  # radiant sunlit royal gold
    G1='cc8616',  # rich pharaonic gold
    G3='88500e',  # deep antique gold
    L1='1e4eb8',  # royal lapis-lazuli blue
    L2='122e76',  # deep lapis shadow
    SK='a87244',  # royal desert bronze skin
    SK2='7e522e', # shaded bronze
    W2='e6dcc4',  # royal ivory linen kilt
    W1='c2b498',  # shaded ivory linen
    R1='9e202a',  # imperial crimson cape & sash
    R2='62121a',  # deep crimson shadow
    O1='202230',  # dark obsidian accents & eye liner
    O4='0e0f16',  # deep socket shadow
    CY='2af5ff',  # piercing cyan pharaonic eyes & anklets (NEON!)
    SN='ffd444',  # blazing solar-orb sun-fire (NEON!)
)
GLOW = {'CY', 'SN'}
NOSTUD = ('O4', 'CY', 'SN')

TAU = math.tau
S = math.sin
C_ = math.cos
EASE = lambda u: u * u * (3 - 2 * u)

# 15-bone Final Boss hierarchy (name, head, tail, parent; Z up, front -Y, left +X)
BONES = [
    ('root',   ( 0.00,  0.00, 0.00), ( 0.00,  0.00, 0.25), None),
    ('hips',   ( 0.00,  0.00, 1.00), ( 0.00,  0.00, 1.24), 'root'),
    ('body',   ( 0.00,  0.00, 1.24), ( 0.00,  0.00, 1.96), 'hips'),
    ('head',   ( 0.00, -0.02, 1.96), ( 0.00, -0.02, 2.74), 'body'),
    ('halo',   ( 0.00,  0.38, 2.38), ( 0.00,  0.38, 2.98), 'body'),
    ('cape1',  ( 0.00,  0.36, 1.86), ( 0.00,  0.46, 1.15), 'body'),
    ('cape2',  ( 0.00,  0.46, 1.15), ( 0.00,  0.50, 0.38), 'cape1'),
    ('arm.L',  ( 0.70,  0.00, 1.76), ( 0.88, -0.06, 1.20), 'body'),
    ('fore.L', ( 0.88, -0.06, 1.20), ( 0.94, -0.32, 0.90), 'arm.L'),
    ('flail',  ( 0.94, -0.32, 0.90), ( 1.02, -0.46, 0.42), 'fore.L'),
    ('arm.R',  (-0.70,  0.00, 1.76), (-0.88,  0.02, 1.22), 'body'),
    ('fore.R', (-0.88,  0.02, 1.22), (-0.98, -0.34, 1.12), 'arm.R'),
    ('weapon', (-0.98, -0.34, 1.12), (-1.02, -0.46, 2.40), 'fore.R'),
    ('leg.L',  ( 0.36,  0.00, 1.00), ( 0.36,  0.00, 0.00), 'hips'),
    ('leg.R',  (-0.36,  0.00, 1.00), (-0.36,  0.00, 0.00), 'hips'),
]

HEAD = dict(scale=1.0, pivot=(0, -0.02, 1.96), bones=('head',))


def build(K):
    span = K.span
    # ============================================================
    # 1. ROYAL LEGS, GOLDEN GREAVES & IMPERIAL SANDALS (feet at z=0.0)
    # ============================================================
    for sx, s in K.sides():
        lb = f'leg.{s}'
        cx = 0.36 * sx
        # Ivory pleated kilt upper thigh + bronze lower thigh
        span(-0.18, 0.18, cx - 0.17, cx + 0.17, 0.62, 0.98, 'W1', lb)
        span(-0.19, 0.19, cx - 0.18, cx + 0.18, 0.62, 0.70, 'G1', lb)
        span(-0.16, 0.16, cx - 0.15, cx + 0.15, 0.44, 0.64, 'SK', lb)
        # Golden kneecap medallion + glowing cyan gem
        span(-0.22, -0.14, cx - 0.17, cx + 0.17, 0.46, 0.62, 'G2', lb)
        span(-0.24, -0.19, cx - 0.06, cx + 0.06, 0.50, 0.58, 'CY', lb)
        # Ornate royal gold & lapis shin greaves
        span(-0.19, 0.19, cx - 0.18, cx + 0.18, 0.14, 0.46, 'G1', lb)
        span(-0.20, 0.20, cx - 0.19, cx + 0.19, 0.28, 0.36, 'L1', lb)
        span(-0.20, 0.20, cx - 0.19, cx + 0.19, 0.16, 0.22, 'G2', lb)
        # Imperial gold-armored sandals (flat at z=0.00)
        span(-0.30, 0.24, cx - 0.20, cx + 0.20, 0.00, 0.08, 'G3', lb)
        span(-0.28, 0.22, cx - 0.19, cx + 0.19, 0.06, 0.16, 'G1', lb)
        span(-0.32, -0.18, cx - 0.15, cx + 0.15, 0.05, 0.15, 'G2', lb)

    # ============================================================
    # 2. IMPERIAL SHENDYT KILT, JEWELED BELT & ROYAL APRON
    # ============================================================
    span(-0.26, 0.26, -0.48, 0.48, 0.90, 1.18, 'W2', 'hips')
    span(-0.28, 0.28, -0.50, 0.50, 0.84, 0.92, 'G1', 'hips')
    # Side royal hip-panels (gold + lapis trim)
    for sx in (-1, 1):
        span(-0.26, 0.26, 0.44 * sx, 0.56 * sx, 0.72, 1.06, 'G1', 'hips')
        span(-0.27, 0.27, 0.48 * sx, 0.57 * sx, 0.78, 0.98, 'L1', 'hips')
    # Grand pharaonic belt + solar sun-jewel buckle
    span(-0.30, 0.30, -0.52, 0.52, 1.08, 1.24, 'G1', 'hips')
    span(-0.31, 0.31, -0.53, 0.53, 1.14, 1.19, 'L1', 'hips')
    span(-0.35, -0.26, -0.14, 0.14, 1.06, 1.26, 'G2', 'hips')
    span(-0.37, -0.32, -0.07, 0.07, 1.11, 1.21, 'SN', 'hips')
    # Royal golden & lapis tapered front apron (Shendyt)
    span(-0.32, -0.24, -0.24, 0.24, 0.42, 1.06, 'G1', 'hips')
    span(-0.33, -0.25, -0.18, 0.18, 0.30, 0.44, 'G2', 'hips')
    span(-0.34, -0.27, -0.14, 0.14, 0.40, 1.02, 'L1', 'hips')
    span(-0.35, -0.29, -0.06, 0.06, 0.36, 1.04, 'G2', 'hips')
    for zy in (0.48, 0.66, 0.84):
        span(-0.36, -0.31, -0.04, 0.04, zy, zy + 0.07, 'CY', 'hips')

    # ============================================================
    # 3. REGAL TORSO, GRAND USEKH COLLAR & SOLAR CHESTPLATE
    # ============================================================
    # Sculpted desert-bronze torso + golden royal corselet
    span(-0.26, 0.26, -0.44, 0.44, 1.22, 1.54, 'SK', 'body')
    span(-0.28, 0.28, -0.40, 0.40, 1.24, 1.48, 'G3', 'body')
    span(-0.30, 0.28, -0.34, 0.34, 1.30, 1.44, 'G1', 'body')
    # Broad imperial upper chest + winged golden pectorals
    span(-0.33, 0.31, -0.60, 0.60, 1.48, 1.94, 'SK', 'body')
    span(-0.36, 0.34, -0.58, 0.58, 1.52, 1.84, 'G1', 'body')
    # Grand layered Usekh collar (Gold -> Lapis -> Crimson -> Gold!)
    span(-0.40, 0.38, -0.66, 0.66, 1.78, 1.98, 'G2', 'body')
    span(-0.42, 0.40, -0.62, 0.62, 1.84, 1.90, 'L1', 'body')
    span(-0.41, 0.39, -0.58, 0.58, 1.76, 1.82, 'R1', 'body')
    # Winged Sun-Disk Pectoral Emblem with blazing Solar Core!
    span(-0.45, -0.35, -0.18, 0.18, 1.54, 1.78, 'G2', 'body')
    span(-0.48, -0.40, -0.10, 0.10, 1.59, 1.73, 'SN', 'body')
    for sx in (-1, 1):
        span(-0.42, -0.35, 0.16 * sx, 0.46 * sx, 1.62, 1.74, 'G2', 'body')
        span(-0.43, -0.36, 0.20 * sx, 0.42 * sx, 1.65, 1.70, 'L1', 'body')

    # ============================================================
    # 4. WINGED IMPERIAL PAULDRONS (on 'body' -> zero Slam clip!)
    # ============================================================
    for sx in (-1, 1):
        span(-0.36, 0.36, 0.56 * sx, 0.98 * sx, 1.78, 1.98, 'G2', 'body')
        span(-0.38, 0.38, 0.62 * sx, 1.04 * sx, 1.64, 1.80, 'L1', 'body')
        span(-0.39, 0.39, 0.60 * sx, 1.02 * sx, 1.74, 1.80, 'G1', 'body')
        span(-0.38, 0.38, 0.64 * sx, 1.00 * sx, 1.56, 1.66, 'G3', 'body')
        # Imperial upturned falcon-wing pauldrons!
        K.limb((0.78 * sx, 0.04, 1.96), (1.12 * sx, 0.08, 2.30), 0.16, 0.20, 'G2', 'body', extend=0.02)
        K.limb((0.84 * sx, 0.04, 1.86), (1.18 * sx, 0.08, 2.12), 0.14, 0.16, 'L1', 'body', extend=0.02)
        span(-0.41, -0.35, 0.74 * sx, 0.86 * sx, 1.72, 1.84, 'CY', 'body')

    # ============================================================
    # 5. FLOATING SOLAR HALO CREST BEHIND HEAD/SHOULDERS ('halo' bone!)
    # ============================================================
    # Golden solar arc + radiant sun rays framing the Final Boss!
    for deg in (-64, -38, -14, 14, 38, 64):
        ang = math.radians(deg)
        r0, r1 = 0.54, 0.82 if abs(deg) < 25 else 0.72
        x0, z0 = math.sin(ang) * r0, 2.34 + math.cos(ang) * r0
        x1, z1 = math.sin(ang) * r1, 2.34 + math.cos(ang) * r1
        K.limb((x0, 0.42, z0), (x1, 0.42, z1), 0.10, 0.07, 'G2', 'halo', extend=0.01)
        if abs(deg) in (14, 64):
            xm, zm = (x0 + x1) * 0.5, (z0 + z1) * 0.5
            K.limb((xm, 0.39, zm), (x1, 0.39, z1), 0.06, 0.08, 'SN', 'halo', extend=0.01)
    # Inner golden halo ring segments
    for deg in (-52, -26, 0, 26, 52):
        a0, a1 = math.radians(deg - 13), math.radians(deg + 13)
        p0 = (math.sin(a0) * 0.54, 0.42, 2.34 + math.cos(a0) * 0.54)
        p1 = (math.sin(a1) * 0.54, 0.42, 2.34 + math.cos(a1) * 0.54)
        K.limb(p0, p1, 0.08, 0.07, 'G1', 'halo', extend=0.02)

    # ============================================================
    # 6. ARMS, ROYAL BRACERS & OFF-HAND GOLDEN FLAIL
    # ============================================================
    # Left Arm + Royal Pharaoh Flail
    K.limb((0.70, 0.00, 1.74), (0.88, -0.06, 1.24), 0.24, 0.24, 'SK', 'arm.L', extend=0.02)
    K.limb((0.76, -0.02, 1.56), (0.80, -0.04, 1.44), 0.30, 0.30, 'G2', 'arm.L', extend=0.01)
    span(-0.18, 0.10, 0.74, 1.02, 1.14, 1.30, 'G1', 'arm.L')
    K.limb((0.88, -0.06, 1.20), (0.94, -0.28, 0.92), 0.26, 0.26, 'G1', 'fore.L', extend=0.02)
    K.limb((0.90, -0.14, 1.08), (0.93, -0.22, 0.98), 0.30, 0.30, 'L1', 'fore.L', extend=0.01)
    span(-0.44, -0.20, 0.80, 1.08, 0.78, 0.98, 'SK', 'fore.L')
    span(-0.48, -0.38, 0.84, 1.04, 0.82, 0.92, 'G2', 'fore.L')
    # Ceremonial Golden Flail in Left Hand ('flail' bone!)
    K.limb((0.94, -0.32, 0.96), (0.98, -0.44, 0.68), 0.09, 0.09, 'G1', 'flail', extend=0.01)
    for ox in (-0.12, 0.0, 0.12):
        K.limb((0.98 + ox * 0.5, -0.44, 0.68), (1.02 + ox, -0.50, 0.36), 0.07, 0.07, 'G2' if ox == 0 else 'L1', 'flail', extend=0.01)

    # Right Arm (holding Colossal Solar-Orb Ankh Scepter)
    K.limb((-0.70, 0.00, 1.74), (-0.88, 0.02, 1.26), 0.24, 0.24, 'SK', 'arm.R', extend=0.02)
    K.limb((-0.76, 0.01, 1.56), (-0.80, 0.02, 1.44), 0.30, 0.30, 'G2', 'arm.R', extend=0.01)
    span(-0.14, 0.14, -1.02, -0.74, 1.14, 1.30, 'G1', 'arm.R')
    K.limb((-0.88, 0.02, 1.22), (-0.98, -0.30, 1.12), 0.26, 0.26, 'G1', 'fore.R', extend=0.02)
    K.limb((-0.92, -0.12, 1.18), (-0.96, -0.22, 1.14), 0.30, 0.30, 'L1', 'fore.R', extend=0.01)
    span(-0.48, -0.24, -1.12, -0.84, 1.00, 1.24, 'SK', 'fore.R')
    span(-0.52, -0.44, -1.08, -0.88, 1.06, 1.16, 'G2', 'fore.R')

    # ============================================================
    # 7. IMPERIAL CRIMSON & GOLD ROYAL CAPE (cape1 / cape2)
    # ============================================================
    span(0.30, 0.46, -0.60, 0.60, 1.58, 1.90, 'L1', 'cape1')
    span(0.34, 0.48, -0.62, 0.62, 1.50, 1.58, 'G2', 'cape1')
    span(0.36, 0.50, -0.64, 0.64, 1.02, 1.52, 'R1', 'cape1')
    for sx in (-1, 1):
        span(0.38, 0.52, 0.44 * sx, 0.62 * sx, 1.04, 1.50, 'G1', 'cape1')
    span(0.42, 0.56, -0.70, 0.70, 0.38, 1.06, 'R1', 'cape2')
    for sx in (-1, 1):
        span(0.44, 0.58, 0.48 * sx, 0.68 * sx, 0.38, 1.04, 'G1', 'cape2')
        span(0.44, 0.58, 0.22 * sx, 0.36 * sx, 0.40, 1.02, 'R2', 'cape2')
    span(0.44, 0.58, -0.70, 0.70, 0.28, 0.40, 'G2', 'cape2')
    span(0.45, 0.59, -0.66, 0.66, 0.34, 0.39, 'L1', 'cape2')

    # ============================================================
    # 8. PHARAOH HEAD, BRAIDED BEARD, GRAND NEMES & DOUBLE CROWN
    # ============================================================
    span(-0.18, 0.18, -0.22, 0.22, 1.92, 2.08, 'SK2', 'head')
    # Regal golden-bronze pharaoh funerary face mask
    span(-0.30, 0.28, -0.32, 0.32, 2.04, 2.52, 'SK', 'head')
    span(-0.32, -0.20, -0.28, 0.28, 2.04, 2.50, 'G1', 'head')
    # Kohl dark eyeliner sockets + piercing CYAN Neon pharaonic eyes!
    for sx in (-1, 1):
        span(-0.35, -0.26, 0.08 * sx, 0.26 * sx, 2.26, 2.38, 'O4', 'head')
        span(-0.37, -0.31, 0.10 * sx, 0.24 * sx, 2.28, 2.36, 'CY', 'head')
        span(-0.36, -0.28, 0.08 * sx, 0.26 * sx, 2.38, 2.43, 'L1', 'head')
    # Sculpted nose & stern golden lips
    span(-0.36, -0.28, -0.05, 0.05, 2.18, 2.36, 'G2', 'head')
    span(-0.35, -0.28, -0.11, 0.11, 2.10, 2.15, 'G3', 'head')
    # Iconic braided Lapis & Gold Pharaoh Chin-Beard!
    span(-0.34, -0.20, -0.09, 0.09, 1.76, 2.06, 'L1', 'head')
    for zb in (1.82, 1.92, 2.00):
        span(-0.36, -0.22, -0.10, 0.10, zb, zb + 0.04, 'G2', 'head')

    # GRAND STRIPED GOLD & LAPIS NEMES HEADDRESS
    span(-0.38, 0.36, -0.40, 0.40, 2.48, 2.66, 'G2', 'head')
    span(-0.40, 0.38, -0.38, 0.38, 2.54, 2.62, 'L1', 'head')
    for sx in (-1, 1):
        for idx, (z0, z1, x0, x1) in enumerate([
            (2.40, 2.54, 0.30, 0.56),
            (2.26, 2.40, 0.30, 0.62),
            (2.12, 2.26, 0.28, 0.58),
            (1.98, 2.12, 0.26, 0.48),
        ]):
            span(-0.18, 0.28, x0 * sx, x1 * sx, z0, z1, 'L1' if idx % 2 == 0 else 'G2', 'head')
        for idx, (z0, z1, y0, y1) in enumerate([
            (2.14, 2.26, -0.34, -0.14),
            (2.02, 2.14, -0.38, -0.18),
            (1.88, 2.02, -0.40, -0.22),
        ]):
            span(y0, y1, 0.24 * sx, 0.40 * sx, z0, z1, 'G2' if idx % 2 == 0 else 'L1', 'head')
    for idx, (z0, z1, hw) in enumerate([
        (2.38, 2.52, 0.34),
        (2.22, 2.38, 0.28),
        (2.06, 2.22, 0.22),
        (1.92, 2.06, 0.16),
    ]):
        span(0.24, 0.38, -hw, hw, z0, z1, 'G2' if idx % 2 == 0 else 'L1', 'head')

    # SUPREME PHARAOH DOUBLE CROWN + COBRA URAEUS + SOLAR CREST!
    span(-0.30, 0.32, -0.30, 0.30, 2.64, 2.86, 'R1', 'head')
    span(-0.24, 0.24, -0.22, 0.22, 2.84, 3.12, 'G2', 'head')
    span(-0.18, 0.18, -0.16, 0.16, 3.08, 3.24, 'G1', 'head')
    # Golden Cobra Uraeus rearing on forehead + blazing Solar jewel
    span(-0.44, -0.32, -0.10, 0.10, 2.52, 2.90, 'G2', 'head')
    span(-0.48, -0.38, -0.15, 0.15, 2.72, 2.88, 'G1', 'head')
    span(-0.50, -0.42, -0.07, 0.07, 2.75, 2.85, 'SN', 'head')

    # ============================================================
    # 9. COLOSSAL SOLAR-ORB ANKH SCEPTER (Right Hand — iconic Final Boss weapon!)
    # ============================================================
    K.limb((-0.96, -0.28, 0.10), (-1.02, -0.42, 2.30), 0.12, 0.12, 'G1', 'weapon', extend=0.02)
    for zs in (0.40, 0.86, 1.44, 1.92, 2.18):
        K.limb((-0.99, -0.35, zs), (-1.00, -0.38, zs + 0.10), 0.17, 0.17, 'L1', 'weapon', extend=0.01)
    # Grand winged solar-scepter head + BLAZING SUN ORB (SN Neon!)
    sx_c, sy_c = -1.02, -0.44
    span(sy_c - 0.12, sy_c + 0.12, sx_c - 0.42, sx_c + 0.42, 2.24, 2.36, 'G2', 'weapon')
    span(sy_c - 0.14, sy_c + 0.14, sx_c - 0.34, sx_c + 0.34, 2.28, 2.34, 'L1', 'weapon')
    # Lapis & Gold crescent horns cradling the blazing sun orb
    for sgn in (-1, 1):
        K.limb((sx_c + 0.30 * sgn, sy_c, 2.32), (sx_c + 0.44 * sgn, sy_c, 2.72), 0.11, 0.11, 'L1', 'weapon', extend=0.02)
        K.limb((sx_c + 0.44 * sgn, sy_c, 2.72), (sx_c + 0.24 * sgn, sy_c, 2.98), 0.09, 0.09, 'G2', 'weapon', extend=0.01)
    # Blazing Solar-Fire Sun Orb (stacked glowing cube-sphere, SN Neon!)
    span(sy_c - 0.22, sy_c + 0.22, sx_c - 0.22, sx_c + 0.22, 2.44, 2.86, 'SN', 'weapon')
    span(sy_c - 0.16, sy_c + 0.16, sx_c - 0.28, sx_c + 0.28, 2.50, 2.80, 'SN', 'weapon')
    span(sy_c - 0.28, sy_c + 0.28, sx_c - 0.16, sx_c + 0.16, 2.50, 2.80, 'SN', 'weapon')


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
        'halo':     (0, 6 * S(ph), 0),
        'arm.L':    (6 * S(ph), 0, -6),
        'fore.L':   (-18 + 5 * S(ph), 0, 0),
        'flail':    (10 + 12 * S(ph - 0.7), 0, 5 * C_(ph)),
        'arm.R':    (-6 + 4 * S(ph), 0, 7),
        'fore.R':   (-18 - 4 * S(ph), 0, 0),
        'weapon':   (5 * S(ph), 0, 0),
        'cape1':    (7 + 5 * S(ph - 0.6), 0, 0),
        'cape2':    (9 + 8 * S(ph - 1.2), 0, 0),
    }


def walk(f):
    """Imperial Final Boss stride."""
    ph = TAU * f / 24
    s = S(ph)
    return {
        'root_loc': (0, 0, abs(s) * 0.06),
        'hips':     (4, 5 * s, 4 * s),
        'body':     (6, -6 * s, -5 * s),
        'head':     (-5, 0, 4 * s),
        'halo':     (-4 * abs(s), 8 * s, 0),
        'leg.L':    (26 * s, 0, 0),
        'leg.R':    (-26 * s, 0, 0),
        'arm.L':    (-22 * s, 0, -8),
        'fore.L':   (-22 + 8 * s, 0, 0),
        'flail':    (16 + 14 * S(ph - 0.7), 0, -8 * s),
        'arm.R':    (16 * s - 8, 0, 10),
        'fore.R':   (-22 - 5 * s, 0, 0),
        'weapon':   (8 * s, 0, 0),
        'cape1':    (15 + 8 * abs(s), 0, -4 * s),
        'cape2':    (18 + 11 * S(ph - 0.9), 0, -6 * s),
    }


def slash(f):
    """Solar Scepter Royal Cleave: windup (0..10) -> sweeping arc (10..18) -> settle (18..30)."""
    if f < 10:
        u = EASE(f / 10)
        return {
            'body':   (-10 * u, 0, -28 * u),
            'head':   (5 * u, 0, 18 * u),
            'halo':   (0, -14 * u, 0),
            'arm.R':  (-72 * u, 0, 26 * u),
            'fore.R': (-30 * u, 0, 0),
            'weapon': (-20 * u, 0, 0),
            'arm.L':  (22 * u, 0, -18 * u),
            'flail':  (24 * u, 0, -12 * u),
            'cape1':  (12 * u, 0, 10 * u),
            'cape2':  (18 * u, 0, 14 * u),
        }
    elif f < 18:
        u = EASE((f - 10) / 8)
        return {
            'body':   (-10 + 28 * u, 0, -28 + 64 * u),
            'head':   (5 - 9 * u, 0, 18 - 32 * u),
            'halo':   (0, -14 + 28 * u, 0),
            'arm.R':  (-72 + 120 * u, 0, 26 - 38 * u),
            'fore.R': (-30 + 20 * u, 0, 0),
            'weapon': (-20 + 62 * u, 0, 0),
            'arm.L':  (22 - 46 * u, 0, -18 + 6 * u),
            'flail':  (24 - 12 * u, 0, -12 + 24 * u),
            'cape1':  (12 + 6 * u, 0, 10 - 18 * u),
            'cape2':  (18 + 8 * u, 0, 14 - 24 * u),
        }
    else:
        u = EASE((f - 18) / 12)
        k = 1 - u
        return {
            'body':   (18 * k, 0, 36 * k),
            'head':   (-4 * k, 0, -14 * k),
            'halo':   (0, 14 * k, 0),
            'arm.R':  (48 * k, 0, -12 * k),
            'fore.R': (-10 * k, 0, 0),
            'weapon': (42 * k, 0, 0),
            'arm.L':  (-24 * k, 0, -12 * k),
            'flail':  (12 * k, 0, 12 * k),
            'cape1':  (18 * k, 0, -8 * k),
            'cape2':  (26 * k, 0, -10 * k),
        }


def slam(f):
    """Solar Judgment Cataclysm: raise blazing Solar Scepter SKYWARD (0..12) -> smash down (12..19) -> recover (19..32)."""
    if f < 12:
        u = EASE(f / 12)
        return {
            'root_loc': (0, 0, 0.22 * u),
            'body':     (-12 * u, 0, 0),
            'head':     (-8 * u, 0, 0),
            'halo':     (-8 * u, 0, 0),
            'arm.R':    (-58 * u, 0, 14 * u),
            'fore.R':   (-16 * u, 0, 0),
            'weapon':   (66 * u, 0, 0),
            'arm.L':    (-72 * u, 0, -18 * u),
            'fore.L':   (-22 * u, 0, 0),
            'flail':    (22 * u, 0, 0),
            'cape1':    (10 * u, 0, 0),
            'cape2':    (14 * u, 0, 0),
        }
    elif f < 19:
        u = EASE((f - 12) / 7)
        return {
            'root_loc': (0, 0, 0.22 * (1 - u) - 0.12 * u),
            'body':     (-12 + 36 * u, 0, 0),
            'head':     (-8 + 16 * u, 0, 0),
            'halo':     (-8 + 18 * u, 0, 0),
            'arm.R':    (-58 + 108 * u, 0, 14 * (1 - u)),
            'fore.R':   (-16 + 8 * u, 0, 0),
            'weapon':   (66 - 28 * u, 0, 0),
            'arm.L':    (-72 + 100 * u, 0, -18 * (1 - u)),
            'fore.L':   (-22 + 10 * u, 0, 0),
            'flail':    (22 - 10 * u, 0, 0),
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
            'halo':     (10 * k, 0, 0),
            'arm.R':    (50 * k, 0, 0),
            'fore.R':   (-8 * k, 0, 0),
            'weapon':   (38 * k, 0, 0),
            'arm.L':    (28 * k, 0, 0),
            'fore.L':   (-12 * k, 0, 0),
            'flail':    (12 * k, 0, 0),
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
    target=(0, -0.05, 1.55),
    ortho=4.55,
    pitch=16,
    shots=[('Slash', 16), ('Slam', 11)],
    loop='Walk',
    player=0,
)
