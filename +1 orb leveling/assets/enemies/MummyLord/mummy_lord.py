"""MummyLord (Mummy Lord) — World 2 Desert Stage 12 Boss (+1 Orbit)
Optimized Box-Rig (studlib.py): ~180 boxes / ~2,160 tris, 15 bones, 4 combat clips (Idle, Walk, Slash, Slam).
Heroic cursed undead pharaonic war-mummy with crimson/gold Nemes, layered aged linen wraps,
trailing tattered bandage ribbons, and a towering Cursed Emerald Ankh-Staff.
"""
import math

NAME = 'MummyLord'
STUDS = 4.0

# Palette pre-calibrated for +1 Orbit sunny lighting
PALETTE = dict(
    B2='dccaa5',  # sunlit aged linen bandage
    B1='b6a27c',  # mid weathered mummy wrap
    B3='877250',  # shadowed ancient wrap
    D1='302622',  # necrotic desiccated flesh / wrap gaps
    D2='181416',  # deep hollow socket / void
    R1='9e222a',  # royal cursed crimson Nemes & sash
    R2='62141c',  # deep crimson shadow
    G2='f5be3a',  # sunlit royal gold highlight
    G1='c98216',  # rich pharaonic gold
    G3='824c0e',  # tarnished tomb bronze
    WD='523420',  # ancient dark cedar staff shaft
    EG='3dffb0',  # cursed emerald soul-glow (NEON! matches MobStyles.MummyLord)
)
GLOW = {'EG'}
NOSTUD = ('D2', 'EG')

TAU = math.tau
S = math.sin
C_ = math.cos
EASE = lambda u: u * u * (3 - 2 * u)

# 15-bone articulated Mummy Lord hierarchy (name, head, tail, parent; Z up, front -Y, left +X)
BONES = [
    ('root',   ( 0.00,  0.00, 0.00), ( 0.00,  0.00, 0.25), None),
    ('hips',   ( 0.00,  0.00, 1.00), ( 0.00,  0.00, 1.24), 'root'),
    ('body',   ( 0.00,  0.00, 1.24), ( 0.00,  0.00, 1.96), 'hips'),
    ('head',   ( 0.00, -0.02, 1.96), ( 0.00, -0.02, 2.58), 'body'),
    ('jaw',    ( 0.00, -0.10, 2.08), ( 0.00, -0.34, 2.04), 'head'),
    ('cape1',  ( 0.00,  0.34, 1.84), ( 0.00,  0.44, 1.15), 'body'),
    ('cape2',  ( 0.00,  0.44, 1.15), ( 0.00,  0.48, 0.42), 'cape1'),
    ('arm.L',  ( 0.68,  0.00, 1.74), ( 0.86, -0.06, 1.18), 'body'),
    ('fore.L', ( 0.86, -0.06, 1.18), ( 0.90, -0.30, 0.80), 'arm.L'),
    ('wrap.L', ( 0.90, -0.26, 0.86), ( 0.98, -0.20, 0.36), 'fore.L'),
    ('arm.R',  (-0.68,  0.00, 1.74), (-0.86,  0.02, 1.20), 'body'),
    ('fore.R', (-0.86,  0.02, 1.20), (-0.96, -0.34, 1.08), 'arm.R'),
    ('weapon', (-0.96, -0.34, 1.08), (-1.00, -0.46, 2.20), 'fore.R'),
    ('leg.L',  ( 0.35,  0.00, 1.00), ( 0.36,  0.00, 0.00), 'hips'),
    ('leg.R',  (-0.35,  0.00, 1.00), (-0.36,  0.00, 0.00), 'hips'),
]

HEAD = dict(scale=1.0, pivot=(0, -0.02, 1.96), bones=('head', 'jaw'))


def build(K):
    span = K.span
    # ============================================================
    # 1. BANDAGED LEGS & GOLDEN TOMB SANDALS (feet at z=0.0)
    # ============================================================
    for sx, s in K.sides():
        lb = f'leg.{s}'
        cx = 0.36 * sx
        # Necrotic core leg column
        span(-0.14, 0.14, cx - 0.14, cx + 0.14, 0.14, 0.98, 'D1', lb)
        # Layered stepped linen wraps along thigh & shin (alternating tones + slight offsets for authentic wrappings!)
        wraps = [
            (0.84, 0.98, 0.18, 'B1'),
            (0.70, 0.84, 0.17, 'B2'),
            (0.56, 0.70, 0.19, 'B3'),
            (0.42, 0.56, 0.18, 'B1'),
            (0.28, 0.42, 0.17, 'B2'),
            (0.16, 0.28, 0.18, 'B3'),
        ]
        for z0, z1, hw, col in wraps:
            span(-hw, hw, cx - hw, cx + hw, z0, z1, col, lb)
        # Golden tomb kneecap plate + emerald eye-gem
        span(-0.22, -0.14, cx - 0.16, cx + 0.16, 0.48, 0.62, 'G1', lb)
        span(-0.24, -0.19, cx - 0.06, cx + 0.06, 0.52, 0.58, 'EG', lb)
        # Golden ankle band & royal tomb greave-boot (flat at z=0.00)
        span(-0.20, 0.20, cx - 0.19, cx + 0.19, 0.14, 0.22, 'G1', lb)
        span(-0.28, 0.22, cx - 0.20, cx + 0.20, 0.00, 0.10, 'G3', lb)
        span(-0.26, 0.20, cx - 0.18, cx + 0.18, 0.08, 0.16, 'B2', lb)
        span(-0.30, -0.18, cx - 0.14, cx + 0.14, 0.04, 0.14, 'G2', lb)

    # ============================================================
    # 2. HIPS, GOLDEN BELT & ROYAL CRIMSON-GOLD TABARD
    # ============================================================
    span(-0.24, 0.24, -0.44, 0.44, 0.96, 1.20, 'D1', 'hips')
    span(-0.26, 0.26, -0.46, 0.46, 1.00, 1.16, 'B1', 'hips')
    # Ornate pharaonic gold belt + crimson trim + emerald scarab buckle
    span(-0.29, 0.29, -0.49, 0.49, 1.08, 1.22, 'G1', 'hips')
    span(-0.30, 0.30, -0.50, 0.50, 1.13, 1.18, 'R1', 'hips')
    span(-0.34, -0.25, -0.13, 0.13, 1.06, 1.24, 'G2', 'hips')
    span(-0.36, -0.31, -0.07, 0.07, 1.10, 1.20, 'EG', 'hips')
    # Royal crimson & gold front loincloth + tattered linen overlays
    span(-0.31, -0.23, -0.22, 0.22, 0.46, 1.06, 'R1', 'hips')
    span(-0.32, -0.25, -0.16, 0.16, 0.34, 0.48, 'G1', 'hips')
    for sx in (-1, 1):
        span(-0.32, -0.24, 0.18 * sx, 0.24 * sx, 0.46, 1.06, 'G1', 'hips')
        span(-0.26, 0.26, 0.44 * sx, 0.54 * sx, 0.78, 1.08, 'B2', 'hips')
        span(-0.27, 0.27, 0.46 * sx, 0.55 * sx, 0.72, 0.80, 'G1', 'hips')
    # Central hieroglyphic gold stripe on tabard
    span(-0.33, -0.26, -0.07, 0.07, 0.42, 1.04, 'G2', 'hips')
    for zy in (0.54, 0.72, 0.90):
        span(-0.35, -0.30, -0.05, 0.05, zy, zy + 0.08, 'EG', 'hips')

    # ============================================================
    # 3. BANDAGED TORSO, CURSED RIB-CAGE GLOW & ROYAL USEKH COLLAR
    # ============================================================
    # Inner dark necrotic torso with glowing emerald soul-core peeking between wraps!
    span(-0.26, 0.26, -0.44, 0.44, 1.22, 1.94, 'D1', 'body')
    span(-0.28, 0.20, -0.34, 0.34, 1.32, 1.76, 'D2', 'body')
    # Stepped bandage chest wraps (diagonal & horizontal mummy look!)
    span(-0.31, 0.29, -0.46, 0.46, 1.22, 1.36, 'B3', 'body')
    span(-0.32, 0.30, -0.50, 0.50, 1.36, 1.50, 'B1', 'body')
    span(-0.33, 0.31, -0.56, 0.56, 1.54, 1.68, 'B2', 'body')
    span(-0.34, 0.32, -0.58, 0.58, 1.70, 1.84, 'B1', 'body')
    # Glowing cursed emerald cracks peeking through the rib gaps!
    span(-0.34, -0.26, -0.28, 0.28, 1.49, 1.55, 'EG', 'body')
    span(-0.35, -0.27, -0.20, 0.20, 1.66, 1.71, 'EG', 'body')
    # Grand Golden Usekh Pharaonic Collar (mounted cleanly on 'body')
    span(-0.38, 0.36, -0.64, 0.64, 1.78, 1.98, 'G1', 'body')
    span(-0.40, 0.38, -0.60, 0.60, 1.82, 1.88, 'R1', 'body')
    span(-0.40, 0.38, -0.54, 0.54, 1.92, 1.98, 'G2', 'body')
    # Central Winged Scarab Medallion with blazing emerald jewel!
    span(-0.44, -0.34, -0.18, 0.18, 1.62, 1.86, 'G2', 'body')
    span(-0.47, -0.40, -0.10, 0.10, 1.67, 1.81, 'EG', 'body')
    for sx in (-1, 1):
        span(-0.43, -0.35, 0.16 * sx, 0.34 * sx, 1.70, 1.80, 'G1', 'body')
        span(-0.44, -0.36, 0.24 * sx, 0.38 * sx, 1.76, 1.84, 'G2', 'body')

    # ============================================================
    # 4. MOUNTED ROYAL GOLDEN-LINEN PAULDRONS (on 'body' -> zero Slam clip!)
    # ============================================================
    for sx in (-1, 1):
        span(-0.34, 0.34, 0.54 * sx, 0.94 * sx, 1.78, 1.96, 'G1', 'body')
        span(-0.36, 0.36, 0.60 * sx, 1.00 * sx, 1.64, 1.80, 'R1', 'body')
        span(-0.37, 0.37, 0.58 * sx, 0.98 * sx, 1.74, 1.80, 'G2', 'body')
        # Upward ceremonial golden horn-crest on shoulder tip
        K.limb((0.76 * sx, 0.02, 1.94), (1.02 * sx, 0.04, 2.22), 0.14, 0.16, 'G1', 'body', extend=0.02)
        K.limb((0.96 * sx, 0.03, 2.14), (1.10 * sx, 0.05, 2.30), 0.09, 0.11, 'G2', 'body', extend=0.01)
        # Emerald pauldron gem
        span(-0.39, -0.33, 0.72 * sx, 0.84 * sx, 1.72, 1.84, 'EG', 'body')

    # ============================================================
    # 5. ARMS, LAYERED BANDAGES & DANGLING LINEN WRAP RIBBON
    # ============================================================
    # Left Arm (clawed cursed hand + hanging bandage ribbon)
    K.limb((0.68, 0.00, 1.72), (0.86, -0.06, 1.24), 0.24, 0.24, 'D1', 'arm.L', extend=0.02)
    K.limb((0.71, -0.01, 1.66), (0.83, -0.05, 1.32), 0.28, 0.28, 'B1', 'arm.L', extend=0.02)
    K.limb((0.75, -0.02, 1.54), (0.79, -0.04, 1.42), 0.30, 0.30, 'G1', 'arm.L', extend=0.01)
    span(-0.18, 0.10, 0.72, 1.00, 1.12, 1.28, 'B2', 'arm.L')
    K.limb((0.86, -0.06, 1.18), (0.90, -0.26, 0.86), 0.26, 0.26, 'B2', 'fore.L', extend=0.02)
    K.limb((0.88, -0.14, 1.06), (0.90, -0.22, 0.94), 0.30, 0.30, 'R1', 'fore.L', extend=0.01)
    K.limb((0.89, -0.22, 0.92), (0.90, -0.28, 0.84), 0.30, 0.30, 'G1', 'fore.L', extend=0.01)
    # Clawed bandaged hand + emerald fingertip glow
    span(-0.42, -0.18, 0.76, 1.04, 0.68, 0.88, 'B1', 'fore.L')
    span(-0.46, -0.36, 0.78, 1.02, 0.66, 0.74, 'D1', 'fore.L')
    span(-0.48, -0.40, 0.82, 0.98, 0.68, 0.74, 'EG', 'fore.L')
    # Articulated tattered bandage ribbon dangling from left forearm!
    K.limb((0.92, -0.24, 0.86), (0.98, -0.20, 0.56), 0.14, 0.06, 'B2', 'wrap.L', extend=0.02)
    K.limb((0.98, -0.20, 0.56), (1.04, -0.16, 0.30), 0.11, 0.05, 'B3', 'wrap.L', extend=0.01)

    # Right Arm (holding towering Cursed Emerald Ankh-Staff)
    K.limb((-0.68, 0.00, 1.72), (-0.86, 0.02, 1.24), 0.24, 0.24, 'D1', 'arm.R', extend=0.02)
    K.limb((-0.71, 0.01, 1.66), (-0.83, 0.02, 1.32), 0.28, 0.28, 'B1', 'arm.R', extend=0.02)
    K.limb((-0.75, 0.01, 1.54), (-0.79, 0.02, 1.42), 0.30, 0.30, 'G1', 'arm.R', extend=0.01)
    span(-0.14, 0.14, -1.00, -0.72, 1.12, 1.28, 'B2', 'arm.R')
    K.limb((-0.86, 0.02, 1.18), (-0.96, -0.30, 1.08), 0.26, 0.26, 'B2', 'fore.R', extend=0.02)
    K.limb((-0.90, -0.12, 1.14), (-0.94, -0.22, 1.10), 0.30, 0.30, 'R1', 'fore.R', extend=0.01)
    K.limb((-0.94, -0.24, 1.10), (-0.96, -0.32, 1.08), 0.30, 0.30, 'G1', 'fore.R', extend=0.01)
    span(-0.46, -0.22, -1.10, -0.82, 0.96, 1.20, 'B1', 'fore.R')
    span(-0.50, -0.42, -1.06, -0.86, 1.02, 1.12, 'G2', 'fore.R')

    # ============================================================
    # 6. TATTERED ROYAL BURIAL MANTLE & BANDAGE STREAMERS (cape1/cape2)
    # ============================================================
    span(0.28, 0.44, -0.54, 0.54, 1.58, 1.88, 'R1', 'cape1')
    span(0.32, 0.46, -0.56, 0.56, 1.50, 1.58, 'G1', 'cape1')
    span(0.34, 0.48, -0.58, 0.58, 1.04, 1.52, 'B3', 'cape1')
    for sx in (-1, 1):
        span(0.36, 0.50, 0.22 * sx, 0.42 * sx, 1.06, 1.50, 'B1', 'cape1')
    # Lower tattered cape & uneven bandage tails (cape2)
    span(0.40, 0.54, -0.62, 0.62, 0.46, 1.08, 'B3', 'cape2')
    span(0.42, 0.56, -0.20, 0.20, 0.32, 1.06, 'R2', 'cape2')
    span(0.42, 0.56, -0.60, 0.60, 0.44, 0.52, 'G1', 'cape2')
    for sx in (-1, 1):
        span(0.42, 0.55, 0.32 * sx, 0.54 * sx, 0.24, 0.48, 'B2', 'cape2')
    span(0.42, 0.55, -0.16, 0.16, 0.20, 0.46, 'R1', 'cape2')

    # ============================================================
    # 7. BANDAGED SKULL HEAD, HOLLOW EMERALD EYES & CRIMSON/GOLD NEMES
    # ============================================================
    # Wrapped neck
    span(-0.18, 0.18, -0.20, 0.20, 1.92, 2.08, 'B3', 'head')
    # Bandaged cranium (layered wraps + dark skull recess!)
    span(-0.30, 0.28, -0.30, 0.30, 2.12, 2.54, 'B1', 'head')
    span(-0.32, 0.26, -0.28, 0.28, 2.40, 2.56, 'B2', 'head')
    span(-0.32, 0.26, -0.32, 0.32, 2.14, 2.24, 'B2', 'head')
    # Hollow dark necrotic eye visor + blazing emerald eyes!
    span(-0.35, -0.24, -0.26, 0.26, 2.24, 2.40, 'D2', 'head')
    for sx in (-1, 1):
        span(-0.37, -0.30, 0.06 * sx, 0.22 * sx, 2.27, 2.37, 'EG', 'head')
    # Hollow nasal cavity & desiccated wrapped jaw (jaw bone!)
    span(-0.34, -0.26, -0.05, 0.05, 2.18, 2.26, 'D2', 'head')
    span(-0.30, 0.14, -0.22, 0.22, 2.00, 2.16, 'B3', 'jaw')
    span(-0.32, -0.20, -0.16, 0.16, 2.06, 2.14, 'D2', 'jaw')
    # Exposed mummy teeth strip
    for tx in (-0.11, -0.04, 0.04, 0.11):
        span(-0.33, -0.26, tx - 0.025, tx + 0.025, 2.07, 2.14, 'B2', 'jaw')
    # Royal golden funerary chin-beard
    span(-0.32, -0.20, -0.08, 0.08, 1.84, 2.02, 'G1', 'jaw')
    span(-0.33, -0.21, -0.06, 0.06, 1.90, 1.95, 'R1', 'jaw')

    # ROYAL CRIMSON & GOLD STRIPED NEMES HEADDRESS (iconic MummyLord silhouette!)
    span(-0.36, 0.34, -0.38, 0.38, 2.50, 2.66, 'G1', 'head')
    span(-0.38, 0.36, -0.36, 0.36, 2.56, 2.64, 'R1', 'head')
    span(-0.34, 0.36, -0.34, 0.34, 2.64, 2.74, 'G2', 'head')
    # Golden Cobra Uraeus crest + blazing emerald brow gem
    span(-0.42, -0.32, -0.09, 0.09, 2.52, 2.86, 'G2', 'head')
    span(-0.46, -0.36, -0.13, 0.13, 2.68, 2.82, 'G1', 'head')
    span(-0.48, -0.40, -0.06, 0.06, 2.71, 2.80, 'EG', 'head')
    # Side striped crimson/gold Nemes wings + front lappets
    for sx in (-1, 1):
        for idx, (z0, z1, x0, x1) in enumerate([
            (2.42, 2.56, 0.30, 0.50),
            (2.28, 2.42, 0.30, 0.56),
            (2.14, 2.28, 0.28, 0.52),
            (2.00, 2.14, 0.26, 0.44),
        ]):
            span(-0.18, 0.28, x0 * sx, x1 * sx, z0, z1, 'R1' if idx % 2 == 0 else 'G1', 'head')
        for idx, (z0, z1, y0, y1) in enumerate([
            (2.14, 2.26, -0.34, -0.14),
            (2.02, 2.14, -0.38, -0.18),
            (1.90, 2.02, -0.40, -0.22),
        ]):
            span(y0, y1, 0.22 * sx, 0.38 * sx, z0, z1, 'G1' if idx % 2 == 0 else 'R1', 'head')
    # Back striped Nemes tail
    for idx, (z0, z1, hw) in enumerate([
        (2.38, 2.52, 0.32),
        (2.22, 2.38, 0.28),
        (2.06, 2.22, 0.22),
        (1.92, 2.06, 0.16),
    ]):
        span(0.24, 0.38, -hw, hw, z0, z1, 'R1' if idx % 2 == 0 else 'G1', 'head')

    # ============================================================
    # 8. TOWERING CURSED EMERALD ANKH-STAFF (held cleanly in Right Hand!)
    # ============================================================
    # Long ancient dark cedar shaft passing through right hand (-0.96, -0.34, 1.08)
    K.limb((-0.94, -0.28, 0.08), (-1.00, -0.42, 2.24), 0.11, 0.11, 'WD', 'weapon', extend=0.02)
    # Golden banded wrappings along shaft + spiked bottom ferrule
    K.limb((-0.95, -0.29, 0.08), (-0.94, -0.28, 0.24), 0.15, 0.15, 'G1', 'weapon', extend=0.01)
    for zs in (0.76, 1.38, 1.88, 2.14):
        K.limb((-0.97, -0.35, zs), (-0.98, -0.38, zs + 0.10), 0.16, 0.16, 'G1', 'weapon', extend=0.01)
    # Ornate winged golden staff head + floating blazing EMERALD soul crystal!
    sx_c, sy_c, sz_c = -1.00, -0.44, 2.46
    # Crossbar & crescent cradle
    span(sy_c - 0.10, sy_c + 0.10, sx_c - 0.34, sx_c + 0.34, 2.20, 2.32, 'G1', 'weapon')
    span(sy_c - 0.12, sy_c + 0.12, sx_c - 0.38, sx_c + 0.38, 2.24, 2.30, 'G2', 'weapon')
    # Curved golden horns cradling the emerald core
    for sgn in (-1, 1):
        K.limb((sx_c + 0.28 * sgn, sy_c, 2.28), (sx_c + 0.36 * sgn, sy_c, 2.66), 0.10, 0.10, 'G1', 'weapon', extend=0.02)
        K.limb((sx_c + 0.36 * sgn, sy_c, 2.66), (sx_c + 0.20 * sgn, sy_c, 2.86), 0.08, 0.08, 'G2', 'weapon', extend=0.01)
    # Blazing cursed emerald soul crystal in center (NEON!)
    span(sy_c - 0.16, sy_c + 0.16, sx_c - 0.16, sx_c + 0.16, 2.38, 2.74, 'EG', 'weapon')
    span(sy_c - 0.10, sy_c + 0.10, sx_c - 0.10, sx_c + 0.10, 2.32, 2.82, 'EG', 'weapon')
    # Small tattered crimson ribbon hanging under staff crossbar
    K.limb((sx_c - 0.22, sy_c + 0.04, 2.20), (sx_c - 0.26, sy_c + 0.10, 1.84), 0.08, 0.05, 'R1', 'weapon', extend=0.01)


# ============================================================
# COMBAT BOSS ANIMATIONS (Idle, Walk, Slash, Slam!)
# ============================================================
def idle(f):
    ph = TAU * f / 60
    return {
        'root_loc': (0, 0, 0.02 * S(ph)),
        'hips':     (2 * S(ph), 0, 2 * C_(ph)),
        'body':     (3 * S(ph), 0, -2 * C_(ph)),
        'head':     (-4 * S(ph + 0.5), 0, 5 * S(ph * 0.5)),
        'jaw':      (4 + 5 * S(ph), 0, 0),
        'arm.L':    (8 * S(ph), 0, -6),
        'fore.L':   (-22 + 6 * S(ph), 0, 0),
        'wrap.L':   (10 + 12 * S(ph - 0.7), 0, 6 * C_(ph)),
        'arm.R':    (-6 + 4 * S(ph), 0, 6),
        'fore.R':   (-16 - 4 * S(ph), 0, 0),
        'weapon':   (5 * S(ph), 0, 0),
        'cape1':    (6 + 5 * S(ph - 0.6), 0, 0),
        'cape2':    (8 + 8 * S(ph - 1.2), 0, 0),
    }


def walk(f):
    """Stalking undead mummy-lord march."""
    ph = TAU * f / 24
    s = S(ph)
    return {
        'root_loc': (0, 0, abs(s) * 0.05),
        'hips':     (5, 4 * s, 4 * s),
        'body':     (8, -5 * s, -5 * s),
        'head':     (-6, 0, 4 * s),
        'jaw':      (6 + 4 * abs(s), 0, 0),
        'leg.L':    (26 * s, 0, 0),
        'leg.R':    (-26 * s, 0, 0),
        'arm.L':    (-20 * s - 12, 0, -8),
        'fore.L':   (-26 + 8 * s, 0, 0),
        'wrap.L':   (18 + 14 * S(ph - 0.6), 0, -8 * s),
        'arm.R':    (14 * s - 6, 0, 8),
        'fore.R':   (-20 - 5 * s, 0, 0),
        'weapon':   (8 * s, 0, 0),
        'cape1':    (14 + 7 * abs(s), 0, -4 * s),
        'cape2':    (16 + 10 * S(ph - 0.9), 0, -6 * s),
    }


def slash(f):
    """Cursed Staff Sweep: windup (0..10) -> wide staff cleave (10..18) -> settle (18..30)."""
    if f < 10:
        u = EASE(f / 10)
        return {
            'body':   (-10 * u, 0, -26 * u),
            'head':   (4 * u, 0, 16 * u),
            'jaw':    (16 * u, 0, 0),
            'arm.R':  (-68 * u, 0, 26 * u),
            'fore.R': (-30 * u, 0, 0),
            'weapon': (-20 * u, 0, 0),
            'arm.L':  (20 * u, 0, -18 * u),
            'wrap.L': (24 * u, 0, -12 * u),
            'cape1':  (12 * u, 0, 10 * u),
            'cape2':  (18 * u, 0, 14 * u),
        }
    elif f < 18:
        u = EASE((f - 10) / 8)
        return {
            'body':   (-10 + 28 * u, 0, -26 + 60 * u),
            'head':   (4 - 8 * u, 0, 16 - 30 * u),
            'jaw':    (16 + 6 * u, 0, 0),
            'arm.R':  (-68 + 114 * u, 0, 26 - 38 * u),
            'fore.R': (-30 + 20 * u, 0, 0),
            'weapon': (-20 + 60 * u, 0, 0),
            'arm.L':  (20 - 44 * u, 0, -18 + 6 * u),
            'wrap.L': (24 - 10 * u, 0, -12 + 24 * u),
            'cape1':  (12 + 6 * u, 0, 10 - 18 * u),
            'cape2':  (18 + 8 * u, 0, 14 - 24 * u),
        }
    else:
        u = EASE((f - 18) / 12)
        k = 1 - u
        return {
            'body':   (18 * k, 0, 34 * k),
            'head':   (-4 * k, 0, -14 * k),
            'jaw':    (22 * k, 0, 0),
            'arm.R':  (46 * k, 0, -12 * k),
            'fore.R': (-10 * k, 0, 0),
            'weapon': (40 * k, 0, 0),
            'arm.L':  (-24 * k, 0, -12 * k),
            'wrap.L': (14 * k, 0, 12 * k),
            'cape1':  (18 * k, 0, -8 * k),
            'cape2':  (26 * k, 0, -10 * k),
        }


def slam(f):
    """Curse Nova Staff Slam: raise blazing emerald staff SKYWARD (0..12) -> drive staff into earth (12..19) -> recover (19..32)."""
    if f < 12:
        u = EASE(f / 12)
        return {
            'root_loc': (0, 0, 0.18 * u),
            'body':     (-12 * u, 0, 0),
            'head':     (-8 * u, 0, 0),
            'jaw':      (20 * u, 0, 0),
            'arm.R':    (-56 * u, 0, 14 * u),
            'fore.R':   (-16 * u, 0, 0),
            'weapon':   (64 * u, 0, 0),
            'arm.L':    (-68 * u, 0, -18 * u),
            'fore.L':   (-22 * u, 0, 0),
            'wrap.L':   (22 * u, 0, 0),
            'cape1':    (10 * u, 0, 0),
            'cape2':    (14 * u, 0, 0),
        }
    elif f < 19:
        u = EASE((f - 12) / 7)
        return {
            'root_loc': (0, 0, 0.18 * (1 - u) - 0.10 * u),
            'body':     (-12 + 34 * u, 0, 0),
            'head':     (-8 + 16 * u, 0, 0),
            'jaw':      (20 - 12 * u, 0, 0),
            'arm.R':    (-56 + 104 * u, 0, 14 * (1 - u)),
            'fore.R':   (-16 + 8 * u, 0, 0),
            'weapon':   (64 - 28 * u, 0, 0),
            'arm.L':    (-68 + 96 * u, 0, -18 * (1 - u)),
            'fore.L':   (-22 + 10 * u, 0, 0),
            'wrap.L':   (22 - 10 * u, 0, 0),
            'cape1':    (10 + 10 * u, 0, 0),
            'cape2':    (14 + 12 * u, 0, 0),
        }
    else:
        u = EASE((f - 19) / 13)
        k = 1 - u
        return {
            'root_loc': (0, 0, -0.10 * k),
            'body':     (22 * k, 0, 0),
            'head':     (8 * k, 0, 0),
            'jaw':      (8 * k, 0, 0),
            'arm.R':    (48 * k, 0, 0),
            'fore.R':   (-8 * k, 0, 0),
            'weapon':   (36 * k, 0, 0),
            'arm.L':    (28 * k, 0, 0),
            'fore.L':   (-12 * k, 0, 0),
            'wrap.L':   (12 * k, 0, 0),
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
    target=(0, -0.05, 1.50),
    ortho=4.35,
    pitch=16,
    shots=[('Slash', 16), ('Slam', 11)],
    loop='Walk',
    player=0,
)
