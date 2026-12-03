"""GhostCaptain (Ghost Captain) — World 3 Ocean Stage 12 Boss (+1 Orbit)
Optimized Box-Rig (studlib.py): ~165 boxes / ~1,980 tris, 15 bones, 4 combat clips (Idle, Walk, Slash, Slam).
Spectral Undead Pirate Admiral with towering black & gold Tricorne Hat + skull crest, articulated skeletal jaw,
blazing spectral-mint eyes & rib-core, midnight-navy gold-trimmed Admiral Coat, golden Pirate Hook (Left),
and Giant Spectral Runic Cutlass (Right).
"""
import math

NAME = 'GhostCaptain'
STUDS = 4.0

# Palette pre-calibrated for +1 Orbit sunny ocean lighting
PALETTE = dict(
    N1='262d4f',  # deep haunted navy admiral coat
    N2='181d36',  # dark abyssal coat shadow
    N3='3a4570',  # weathered navy cuff highlight
    BK='141620',  # pirate leather boots & tricorne hat
    BK2='222636', # hat brim highlight
    BN='dfd8c4',  # aged bleached skull & ribs
    BN2='b3aa94', # shaded skeleton bone
    D2='0d0f17',  # hollow skull socket void
    G2='f5c03e',  # sunlit pirate treasure gold
    G1='c98418',  # antique admiral gold epaulettes & buttons
    G3='824f0e',  # tarnished brass
    R1='992232',  # tattered crimson pirate sash
    ST='90a6bd',  # cutlass steel core
    GH='7dffdc',  # spectral ghost-mint eyes, rib heart & cutlass runes (NEON!)
)
GLOW = {'GH'}
NOSTUD = ('D2', 'GH')

TAU = math.tau
S = math.sin
C_ = math.cos
EASE = lambda u: u * u * (3 - 2 * u)

# 15-bone Spectral Admiral hierarchy (name, head, tail, parent; Z up, front -Y, left +X)
BONES = [
    ('root',   ( 0.00,  0.00, 0.00), ( 0.00,  0.00, 0.25), None),
    ('hips',   ( 0.00,  0.00, 1.00), ( 0.00,  0.00, 1.24), 'root'),
    ('body',   ( 0.00,  0.00, 1.24), ( 0.00,  0.00, 1.96), 'hips'),
    ('head',   ( 0.00, -0.02, 1.96), ( 0.00, -0.02, 2.70), 'body'),
    ('jaw',    ( 0.00, -0.08, 2.08), ( 0.00, -0.34, 2.02), 'head'),
    ('plume',  ( 0.36,  0.14, 2.86), ( 0.68,  0.34, 3.16), 'head'),
    ('cape1',  ( 0.00,  0.32, 1.84), ( 0.00,  0.44, 1.12), 'body'),
    ('cape2',  ( 0.00,  0.44, 1.12), ( 0.00,  0.52, 0.34), 'cape1'),
    ('arm.L',  ( 0.68,  0.00, 1.76), ( 0.86, -0.06, 1.20), 'body'),
    ('fore.L', ( 0.86, -0.06, 1.20), ( 0.94, -0.34, 0.84), 'arm.L'),
    ('arm.R',  (-0.68,  0.00, 1.76), (-0.86,  0.02, 1.22), 'body'),
    ('fore.R', (-0.86,  0.02, 1.22), (-0.96, -0.34, 1.10), 'arm.R'),
    ('weapon', (-0.96, -0.34, 1.10), (-1.18, -1.04, 0.30), 'fore.R'),
    ('leg.L',  ( 0.35,  0.00, 1.00), ( 0.36,  0.00, 0.00), 'hips'),
    ('leg.R',  (-0.35,  0.00, 1.00), (-0.36,  0.00, 0.00), 'hips'),
]

HEAD = dict(scale=1.0, pivot=(0, -0.02, 1.96), bones=('head', 'jaw', 'plume'))


def build(K):
    span = K.span

    # ============================================================
    # 1. PIRATE ADMIRAL BOOTS & LEGS (feet at z=0.0)
    # ============================================================
    for sx, s in K.sides():
        lb = f'leg.{s}'
        cx = 0.36 * sx
        # Navy breeches upper thigh
        span(-0.18, 0.18, cx - 0.17, cx + 0.17, 0.56, 0.98, 'N1', lb)
        span(-0.19, 0.19, cx - 0.18, cx + 0.18, 0.56, 0.64, 'G1', lb)
        # Tall turned-down pirate sea-boots!
        span(-0.22, 0.22, cx - 0.21, cx + 0.21, 0.44, 0.58, 'BK2', lb)
        span(-0.23, -0.15, cx - 0.16, cx + 0.16, 0.46, 0.54, 'G2', lb)
        span(-0.19, 0.19, cx - 0.18, cx + 0.18, 0.14, 0.46, 'BK', lb)
        # Boot sole + squared toe + glowing spectral heel buckle (flat at z=0.00)
        span(-0.30, 0.24, cx - 0.20, cx + 0.20, 0.00, 0.08, 'D2', lb)
        span(-0.28, 0.22, cx - 0.19, cx + 0.19, 0.06, 0.16, 'BK', lb)
        span(-0.32, -0.18, cx - 0.14, cx + 0.14, 0.06, 0.16, 'G1', lb)

    # ============================================================
    # 2. HIPS, PIRATE SASH, TREASURE BELT & ADMIRAL COAT SKIRTS
    # ============================================================
    span(-0.25, 0.25, -0.46, 0.46, 0.94, 1.20, 'N2', 'hips')
    # Crimson pirate waist sash + wide leather belt & gold skull-buckle
    span(-0.28, 0.28, -0.49, 0.49, 1.00, 1.12, 'R1', 'hips')
    span(-0.30, 0.30, -0.50, 0.50, 1.10, 1.22, 'BK', 'hips')
    span(-0.35, -0.26, -0.14, 0.14, 1.08, 1.24, 'G2', 'hips')
    span(-0.37, -0.32, -0.07, 0.07, 1.12, 1.20, 'GH', 'hips')
    # Open flared Admiral Coat front skirts (left & right with gold trim!)
    for sx in (-1, 1):
        span(-0.30, 0.26, 0.16 * sx, 0.54 * sx, 0.46, 1.04, 'N1', 'hips')
        span(-0.32, 0.28, 0.14 * sx, 0.22 * sx, 0.46, 1.04, 'G1', 'hips')
        span(-0.31, 0.27, 0.16 * sx, 0.54 * sx, 0.42, 0.49, 'G2', 'hips')
    # Hanging crimson sash tail on left hip
    span(-0.33, -0.24, 0.24, 0.40, 0.52, 1.02, 'R1', 'hips')
    span(-0.34, -0.26, 0.26, 0.38, 0.46, 0.54, 'G2', 'hips')

    # ============================================================
    # 3. SPECTRAL RIBCAGE TORSO & DOUBLE-BREASTED ADMIRAL COAT
    # ============================================================
    # Hollow dark chest cavity with BLAZING SPECTRAL SOUL-HEART + skeletal ribs!
    span(-0.24, 0.26, -0.40, 0.40, 1.22, 1.94, 'D2', 'body')
    span(-0.28, -0.14, -0.16, 0.16, 1.46, 1.78, 'GH', 'body')
    for zr in (1.36, 1.52, 1.68, 1.82):
        span(-0.31, -0.20, -0.28, 0.28, zr, zr + 0.07, 'BN', 'body')
    span(-0.32, -0.22, -0.06, 0.06, 1.38, 1.88, 'BN2', 'body')
    # Open heavy Navy Admiral Coat panels framing the spectral ribcage
    span(0.10, 0.32, -0.58, 0.58, 1.22, 1.96, 'N1', 'body')
    for sx in (-1, 1):
        span(-0.34, 0.30, 0.22 * sx, 0.60 * sx, 1.22, 1.94, 'N1', 'body')
        span(-0.36, -0.24, 0.20 * sx, 0.30 * sx, 1.22, 1.92, 'G1', 'body')
        # Admiral golden coat buttons!
        for zb in (1.36, 1.54, 1.72):
            span(-0.38, -0.32, 0.34 * sx, 0.44 * sx, zb, zb + 0.08, 'G2', 'body')
    # High upturned Admiral Collar around skull neck
    span(-0.26, 0.36, -0.50, 0.50, 1.90, 2.12, 'N2', 'body')
    span(-0.28, 0.38, -0.52, 0.52, 2.06, 2.14, 'G2', 'body')

    # BROAD GOLDEN ADMIRAL EPAULETTES (mounted on 'body' -> zero hat clip!)
    for sx in (-1, 1):
        span(-0.34, 0.34, 0.54 * sx, 0.96 * sx, 1.80, 1.98, 'G1', 'body')
        span(-0.36, 0.36, 0.58 * sx, 0.98 * sx, 1.88, 2.00, 'G2', 'body')
        # Hanging golden tassel fringes along outer shoulder
        for y_f in (-0.26, -0.10, 0.06, 0.22):
            span(y_f - 0.06, y_f + 0.06, 0.90 * sx, 1.02 * sx, 1.66, 1.84, 'G2', 'body')
        span(-0.38, -0.30, 0.70 * sx, 0.82 * sx, 1.82, 1.94, 'GH', 'body')

    # ============================================================
    # 4. TATTERED SPECTRAL ADMIRAL CLOAK (cape1 / cape2)
    # ============================================================
    span(0.28, 0.42, -0.58, 0.58, 1.58, 1.90, 'N2', 'cape1')
    span(0.32, 0.46, -0.60, 0.60, 1.02, 1.60, 'N1', 'cape1')
    for sx in (-1, 1):
        span(0.34, 0.48, 0.44 * sx, 0.58 * sx, 1.04, 1.58, 'G1', 'cape1')
    span(0.38, 0.52, -0.66, 0.66, 0.42, 1.06, 'N1', 'cape2')
    for sx in (-1, 1):
        span(0.40, 0.54, 0.46 * sx, 0.64 * sx, 0.42, 1.04, 'G1', 'cape2')
        span(0.40, 0.54, 0.30 * sx, 0.54 * sx, 0.24, 0.46, 'N2', 'cape2')
    span(0.40, 0.54, -0.22, 0.22, 0.20, 0.44, 'GH', 'cape2')

    # ============================================================
    # 5. ARMS, ADMIRAL CUFFS & GIANT GOLDEN PIRATE HOOK (Left)
    # ============================================================
    # Left Arm -> Big turned Admiral Cuff + Giant Curved Golden Pirate Hook!
    K.limb((0.68, 0.00, 1.74), (0.86, -0.06, 1.24), 0.25, 0.25, 'N1', 'arm.L', extend=0.02)
    span(-0.18, 0.12, 0.72, 1.00, 1.12, 1.30, 'N2', 'arm.L')
    K.limb((0.86, -0.06, 1.20), (0.94, -0.28, 0.90), 0.28, 0.28, 'N3', 'fore.L', extend=0.02)
    K.limb((0.90, -0.18, 1.02), (0.94, -0.30, 0.88), 0.34, 0.34, 'G1', 'fore.L', extend=0.01)
    # Hook bell-guard cup + curved spectral-edged golden hook!
    span(-0.46, -0.22, 0.78, 1.10, 0.72, 0.94, 'G2', 'fore.L')
    K.limb((0.94, -0.36, 0.74), (0.96, -0.56, 0.52), 0.12, 0.12, 'ST', 'fore.L', extend=0.02)
    K.limb((0.96, -0.56, 0.52), (0.96, -0.78, 0.58), 0.11, 0.11, 'GH', 'fore.L', extend=0.02)
    K.limb((0.96, -0.78, 0.58), (0.96, -0.72, 0.76), 0.08, 0.08, 'GH', 'fore.L', extend=0.01)

    # Right Arm -> Skeletal Hand gripping Spectral Cutlass
    K.limb((-0.68, 0.00, 1.74), (-0.86, 0.02, 1.26), 0.25, 0.25, 'N1', 'arm.R', extend=0.02)
    span(-0.14, 0.14, -1.00, -0.72, 1.12, 1.30, 'N2', 'arm.R')
    K.limb((-0.86, 0.02, 1.22), (-0.96, -0.30, 1.10), 0.28, 0.28, 'N3', 'fore.R', extend=0.02)
    K.limb((-0.92, -0.18, 1.14), (-0.96, -0.30, 1.10), 0.34, 0.34, 'G1', 'fore.R', extend=0.01)
    span(-0.46, -0.24, -1.08, -0.84, 0.98, 1.20, 'BN', 'fore.R')

    # ============================================================
    # 6. BLEACHED SKULL HEAD, BLAZING SPECTRAL EYES & TRICORNE HAT
    # ============================================================
    span(-0.14, 0.14, -0.14, 0.14, 1.92, 2.12, 'BN2', 'head')
    # Sculpted bleached pirate skull cranium
    span(-0.30, 0.28, -0.30, 0.30, 2.16, 2.58, 'BN', 'head')
    span(-0.32, 0.24, -0.26, 0.26, 2.48, 2.62, 'BN', 'head')
    # Hollow black eye sockets + BLAZING SPECTRAL MINT EYES (GH Neon!)
    for sx in (-1, 1):
        span(-0.35, -0.24, 0.06 * sx, 0.26 * sx, 2.26, 2.44, 'D2', 'head')
        span(-0.37, -0.31, 0.10 * sx, 0.22 * sx, 2.30, 2.40, 'GH', 'head')
    # Hollow nose cavity + cheekbones
    span(-0.34, -0.26, -0.05, 0.05, 2.18, 2.26, 'D2', 'head')
    # Articulated skeletal grinning jaw ('jaw' bone!)
    span(-0.30, 0.14, -0.22, 0.22, 1.98, 2.16, 'BN2', 'jaw')
    span(-0.32, -0.20, -0.18, 0.18, 2.08, 2.16, 'D2', 'jaw')
    for tx in (-0.12, -0.04, 0.04, 0.12):
        span(-0.33, -0.26, tx - 0.025, tx + 0.025, 2.09, 2.16, 'BN', 'jaw')

    # TOWERING BLACK & GOLD TRICORNE PIRATE ADMIRAL HAT!
    # Wide cocked pirate brim (flared left/right/front!)
    span(-0.56, 0.48, -0.72, 0.72, 2.54, 2.68, 'BK', 'head')
    span(-0.58, 0.50, -0.74, 0.74, 2.60, 2.66, 'G1', 'head')
    # Turned-up front tricorne wall + towering crown
    span(-0.52, -0.34, -0.58, 0.58, 2.66, 2.98, 'BK2', 'head')
    span(-0.54, -0.36, -0.60, 0.60, 2.94, 3.02, 'G2', 'head')
    span(-0.36, 0.36, -0.44, 0.44, 2.66, 2.96, 'BK', 'head')
    # Side turned-up tricorne flaps
    for sx in (-1, 1):
        span(-0.40, 0.42, 0.44 * sx, 0.68 * sx, 2.66, 2.90, 'BK2', 'head')
        span(-0.42, 0.44, 0.62 * sx, 0.70 * sx, 2.84, 2.92, 'G1', 'head')
    # Crisp Skull & Crossbones Emblem on front of hat + glowing mint eyes!
    span(-0.56, -0.48, -0.16, 0.16, 2.72, 2.92, 'BN', 'head')
    for sx in (-1, 1):
        span(-0.58, -0.52, 0.04 * sx, 0.10 * sx, 2.79, 2.85, 'GH', 'head')
    # Articulated flowing spectral-mint Admiral Hat Plume ('plume' bone!)
    K.limb((0.36, 0.14, 2.84), (0.64, 0.28, 3.12), 0.16, 0.12, 'GH', 'plume', extend=0.02)
    K.limb((0.64, 0.28, 3.12), (0.86, 0.44, 2.98), 0.12, 0.10, 'GH', 'plume', extend=0.01)

    # ============================================================
    # 7. GIANT CURSED SPECTRAL CUTLASS (held cleanly in Right Hand!)
    # ============================================================
    # Leather grip + golden pirate basket handguard
    K.limb((-0.94, -0.22, 1.36), (-0.98, -0.46, 0.88), 0.10, 0.10, 'BK', 'weapon', extend=0.02)
    span(-0.28, -0.14, -1.02, -0.86, 1.32, 1.46, 'G2', 'weapon')
    # Curved golden basket guard curving over knuckles
    K.limb((-0.98, -0.46, 0.90), (-1.00, -0.52, 0.82), 0.36, 0.14, 'G1', 'weapon', extend=0.02)
    K.limb((-0.98, -0.50, 0.86), (-0.96, -0.52, 1.34), 0.08, 0.08, 'G2', 'weapon', extend=0.01)
    span(-0.58, -0.40, -1.06, -0.92, 0.80, 0.92, 'GH', 'weapon')

    # Broad curved Pirate Cutlass Blade with blazing spectral-mint edge!
    c_pts = [
        (-1.00, -0.50, 0.82, 0.18),
        (-1.06, -0.74, 0.62, 0.24),
        (-1.14, -1.00, 0.44, 0.30),
        (-1.20, -1.24, 0.30, 0.26),
        (-1.18, -1.42, 0.28, 0.14),
    ]
    for i in range(len(c_pts) - 1):
        p0, p1 = c_pts[i][:3], c_pts[i + 1][:3]
        w = (c_pts[i][3] + c_pts[i + 1][3]) * 0.5
        K.limb(p0, p1, w, 0.08, 'ST', 'weapon', extend=0.03)
        ep0 = (p0[0] - 0.04, p0[1] - 0.04, p0[2] - 0.06)
        ep1 = (p1[0] - 0.04, p1[1] - 0.04, p1[2] - 0.06)
        K.limb(ep0, ep1, w * 0.46, 0.06, 'GH', 'weapon', extend=0.03)


# ============================================================
# COMBAT BOSS ANIMATIONS (Idle, Walk, Slash, Slam!)
# ============================================================
def idle(f):
    ph = TAU * f / 60
    return {
        'root_loc': (0, 0, 0.025 * S(ph)),
        'hips':     (2 * S(ph), 0, 2 * C_(ph)),
        'body':     (3 * S(ph), 0, -2 * C_(ph)),
        'head':     (-4 * S(ph + 0.4), 0, 6 * S(ph * 0.5)),
        'jaw':      (6 + 6 * S(ph), 0, 0),
        'plume':    (8 * S(ph - 0.6), 0, 6 * C_(ph)),
        'arm.L':    (6 * S(ph), 0, -6),
        'fore.L':   (-18 + 6 * S(ph), 0, 0),
        'arm.R':    (-8 + 5 * S(ph), 0, 8),
        'fore.R':   (-20 - 4 * S(ph), 0, 0),
        'weapon':   (8 * S(ph), 0, 0),
        'cape1':    (7 + 5 * S(ph - 0.6), 0, 0),
        'cape2':    (10 + 9 * S(ph - 1.2), 0, 0),
    }


def walk(f):
    """Swaggering haunted pirate admiral stride."""
    ph = TAU * f / 24
    s = S(ph)
    return {
        'root_loc': (0, 0, abs(s) * 0.06),
        'hips':     (4, 6 * s, 5 * s),
        'body':     (6, -6 * s, -6 * s),
        'head':     (-5, 0, 5 * s),
        'jaw':      (6 + 5 * abs(s), 0, 0),
        'plume':    (-8 * abs(s), 0, -8 * s),
        'leg.L':    (28 * s, 0, 0),
        'leg.R':    (-28 * s, 0, 0),
        'arm.L':    (-24 * s, 0, -8),
        'fore.L':   (-22 + 8 * s, 0, 0),
        'arm.R':    (18 * s - 8, 0, 10),
        'fore.R':   (-24 - 6 * s, 0, 0),
        'weapon':   (10 * s, 0, 0),
        'cape1':    (16 + 8 * abs(s), 0, -4 * s),
        'cape2':    (18 + 12 * S(ph - 0.9), 0, -6 * s),
    }


def slash(f):
    """Spectral Cutlass Swashbuckler Cleave: windup (0..10) -> wide arc (10..18) -> settle (18..30)."""
    if f < 10:
        u = EASE(f / 10)
        return {
            'body':   (-12 * u, 0, -30 * u),
            'head':   (6 * u, 0, 18 * u),
            'jaw':    (18 * u, 0, 0),
            'plume':  (14 * u, 0, -14 * u),
            'arm.R':  (-74 * u, 0, 28 * u),
            'fore.R': (-32 * u, 0, 0),
            'weapon': (-22 * u, 0, 0),
            'arm.L':  (24 * u, 0, -18 * u),
            'cape1':  (12 * u, 0, 10 * u),
            'cape2':  (18 * u, 0, 14 * u),
        }
    elif f < 18:
        u = EASE((f - 10) / 8)
        return {
            'body':   (-12 + 30 * u, 0, -30 + 66 * u),
            'head':   (6 - 10 * u, 0, 18 - 32 * u),
            'jaw':    (18 + 4 * u, 0, 0),
            'plume':  (14 - 24 * u, 0, -14 + 28 * u),
            'arm.R':  (-74 + 124 * u, 0, 28 - 42 * u),
            'fore.R': (-32 + 20 * u, 0, 0),
            'weapon': (-22 + 64 * u, 0, 0),
            'arm.L':  (24 - 48 * u, 0, -18 + 6 * u),
            'cape1':  (12 + 6 * u, 0, 10 - 18 * u),
            'cape2':  (18 + 8 * u, 0, 14 - 24 * u),
        }
    else:
        u = EASE((f - 18) / 12)
        k = 1 - u
        return {
            'body':   (18 * k, 0, 36 * k),
            'head':   (-4 * k, 0, -14 * k),
            'jaw':    (22 * k, 0, 0),
            'plume':  (-10 * k, 0, 14 * k),
            'arm.R':  (50 * k, 0, -14 * k),
            'fore.R': (-12 * k, 0, 0),
            'weapon': (42 * k, 0, 0),
            'arm.L':  (-24 * k, 0, -12 * k),
            'cape1':  (18 * k, 0, -8 * k),
            'cape2':  (26 * k, 0, -10 * k),
        }


def slam(f):
    """Phantom Broadside Slam: raise Cutlass & Hook high overhead (0..12) -> cleave down (12..19) -> recover (19..32)."""
    if f < 12:
        u = EASE(f / 12)
        return {
            'root_loc': (0, 0, 0.20 * u),
            'body':     (-14 * u, 0, 0),
            'head':     (-10 * u, 0, 0),
            'jaw':      (22 * u, 0, 0),
            'plume':    (18 * u, 0, 0),
            'arm.R':    (-102 * u, 0, 18 * u),
            'fore.R':   (-24 * u, 0, 0),
            'weapon':   (-18 * u, 0, 0),
            'arm.L':    (-82 * u, 0, -18 * u),
            'fore.L':   (-24 * u, 0, 0),
            'cape1':    (10 * u, 0, 0),
            'cape2':    (14 * u, 0, 0),
        }
    elif f < 19:
        u = EASE((f - 12) / 7)
        return {
            'root_loc': (0, 0, 0.20 * (1 - u) - 0.12 * u),
            'body':     (-14 + 38 * u, 0, 0),
            'head':     (-10 + 18 * u, 0, 0),
            'jaw':      (22 - 14 * u, 0, 0),
            'plume':    (18 - 30 * u, 0, 0),
            'arm.R':    (-102 + 156 * u, 0, 18 * (1 - u)),
            'fore.R':   (-24 + 14 * u, 0, 0),
            'weapon':   (-18 + 56 * u, 0, 0),
            'arm.L':    (-82 + 110 * u, 0, -18 * (1 - u)),
            'fore.L':   (-24 + 12 * u, 0, 0),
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
            'jaw':      (8 * k, 0, 0),
            'plume':    (-12 * k, 0, 0),
            'arm.R':    (54 * k, 0, 0),
            'fore.R':   (-10 * k, 0, 0),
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
    target=(0, -0.05, 1.52),
    ortho=4.45,
    pitch=16,
    shots=[('Slash', 16), ('Slam', 11)],
    loop='Walk',
    player=0,
)
