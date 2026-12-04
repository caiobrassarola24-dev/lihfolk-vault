"""GolemKing (Sand Golem King) — World 2 Desert Stage 9 Boss (+1 Orbit)
Optimized Box-Rig (studlib.py): ~175 boxes / ~2,100 tris, 13 bones, 4 combat clips (Idle, Walk, Slash, Slam).
Heroic colossal proportions (HEAD.scale = 1.0), pre-calibrated palette for +1 Orbit sunny lighting.
"""
import math

NAME = 'GolemKing'
STUDS = 4.0  # crisp boss stud grid (~12 studs tall at rest; scaled in OrbitMobClient to boss height)

# Palette pre-calibrated for +1 Orbit's bright sunny ColorCorrection + Lighting
PALETTE = dict(
    S2='d4a66c',  # sunlit desert sandstone highlight
    S1='a87a46',  # mid carved sandstone slab
    S3='734e2a',  # deep shadowed desert rock
    T1='915830',  # warm terracotta canyon rock
    T2='60371d',  # deep terracotta crevice
    O1='2a2426',  # dark basalt stone core / joints
    O2='423a3c',  # weathered slate edge
    O4='141216',  # deep crack void
    G2='f5be3a',  # royal sunlit gold highlight
    G1='c98216',  # rich antique pharaonic gold
    G3='854d0c',  # deep bronze-gold trim
    L1='2052b8',  # lapis inlay
    TQ='2af5ff',  # blazing cyan-turquoise rune core (NEON!)
)
GLOW = {'TQ'}
NOSTUD = ('O4', 'TQ')

TAU = math.tau
S = math.sin
C_ = math.cos
EASE = lambda u: u * u * (3 - 2 * u)

# 13-bone colossal golem hierarchy (name, head, tail, parent; Z up, front -Y, left +X)
BONES = [
    ('root',    ( 0.00,  0.00, 0.00), ( 0.00,  0.00, 0.25), None),
    ('hips',    ( 0.00,  0.00, 0.88), ( 0.00,  0.00, 1.18), 'root'),
    ('body',    ( 0.00,  0.00, 1.12), ( 0.00,  0.00, 2.02), 'hips'),
    ('head',    ( 0.00, -0.06, 2.02), ( 0.00, -0.06, 2.68), 'body'),
    ('jaw',     ( 0.00, -0.14, 2.12), ( 0.00, -0.44, 2.06), 'head'),
    ('arm.L',   ( 0.96,  0.00, 1.84), ( 1.16, -0.06, 1.18), 'body'),
    ('fore.L',  ( 1.16, -0.06, 1.18), ( 1.24, -0.20, 0.52), 'arm.L'),
    ('arm.R',   (-0.96,  0.00, 1.84), (-1.16, -0.06, 1.18), 'body'),
    ('fore.R',  (-1.16, -0.06, 1.18), (-1.24, -0.20, 0.52), 'arm.R'),
    ('leg.L',   ( 0.44,  0.00, 0.88), ( 0.46,  0.00, 0.00), 'hips'),
    ('leg.R',   (-0.44,  0.00, 0.88), (-0.46,  0.00, 0.00), 'hips'),
    ('crest.L', ( 0.72,  0.18, 2.04), ( 1.04,  0.22, 2.50), 'body'),
    ('crest.R', (-0.72,  0.18, 2.04), (-1.04,  0.22, 2.50), 'body'),
]

HEAD = dict(scale=1.0, pivot=(0, -0.06, 2.02), bones=('head', 'jaw'))


def build(K):
    span = K.span
    # ============================================================
    # 1. MASSIVE PILLAR LEGS & STOMPING STONE FEET (feet at z=0.0)
    # ============================================================
    for sx, s in K.sides():
        lb = f'leg.{s}'
        cx = 0.44 * sx
        # Dark basalt hip joint plug
        span(-0.22, 0.22, cx - 0.20, cx + 0.20, 0.72, 0.92, 'O1', lb)
        # Upper carved sandstone thigh pillar
        span(-0.28, 0.28, cx - 0.26, cx + 0.26, 0.44, 0.78, 'S1', lb)
        span(-0.30, 0.24, cx - 0.22, cx + 0.22, 0.56, 0.74, 'S2', lb)
        # Heavy stone kneecap slab + cyan rune inlay
        span(-0.36, -0.22, cx - 0.22, cx + 0.22, 0.36, 0.56, 'T1', lb)
        span(-0.38, -0.32, cx - 0.09, cx + 0.09, 0.42, 0.52, 'TQ', lb)
        # Colossal flared stone shin / ankle
        span(-0.30, 0.30, cx - 0.28, cx + 0.28, 0.14, 0.46, 'S3', lb)
        span(-0.26, 0.26, cx - 0.31, cx + 0.31, 0.22, 0.38, 'S1', lb)
        # Royal golden ankle shackles
        span(-0.32, 0.32, cx - 0.31, cx + 0.31, 0.14, 0.22, 'G1', lb)
        # Broad stone stomping foot (flat at z=0.00)
        span(-0.42, 0.32, cx - 0.32, cx + 0.32, 0.00, 0.16, 'T2', lb)
        span(-0.44, 0.28, cx - 0.28, cx + 0.28, 0.06, 0.18, 'S1', lb)
        # 3 chiseled stone toes on front
        for tx in (-0.18, 0.0, 0.18):
            span(-0.48, -0.38, cx + tx - 0.07, cx + tx + 0.07, 0.00, 0.13, 'S2', lb)

    # ============================================================
    # 2. HIPS, MONOLITH WAIST & GOLDEN ROYAL BELT
    # ============================================================
    span(-0.34, 0.34, -0.66, 0.66, 0.84, 1.18, 'O1', 'hips')
    span(-0.38, 0.38, -0.72, 0.72, 0.90, 1.14, 'T1', 'hips')
    # Royal golden waist band + lapis inlays
    span(-0.41, 0.41, -0.75, 0.75, 0.96, 1.12, 'G1', 'hips')
    span(-0.42, 0.42, -0.76, 0.76, 1.01, 1.07, 'L1', 'hips')
    # Front stone-and-gold buckle + glowing cyan rune diamond
    span(-0.47, -0.36, -0.20, 0.20, 0.92, 1.16, 'G2', 'hips')
    span(-0.50, -0.44, -0.10, 0.10, 0.98, 1.10, 'TQ', 'hips')
    # Carved sandstone loin-tablet hanging between legs
    span(-0.42, -0.32, -0.24, 0.24, 0.44, 0.94, 'S3', 'hips')
    span(-0.44, -0.36, -0.18, 0.18, 0.50, 0.90, 'S1', 'hips')
    span(-0.46, -0.40, -0.12, 0.12, 0.58, 0.86, 'G1', 'hips')
    span(-0.47, -0.42, -0.05, 0.05, 0.64, 0.80, 'TQ', 'hips')
    # Side hip stone skirts
    for sx in (-1, 1):
        span(-0.32, 0.32, 0.64 * sx, 0.80 * sx, 0.74, 1.04, 'S3', 'hips')
        span(-0.34, 0.34, 0.68 * sx, 0.82 * sx, 0.72, 0.82, 'G1', 'hips')

    # ============================================================
    # 3. COLOSSAL CHISELED TORSO & GLOWING CYAN HEART CORE
    # ============================================================
    # Dark cracked basalt inner core (visible through chest fissures!)
    span(-0.42, 0.42, -0.68, 0.68, 1.12, 2.02, 'O1', 'body')
    # Lower stepped rib-slabs
    span(-0.46, 0.44, -0.74, 0.74, 1.14, 1.44, 'T1', 'body')
    span(-0.48, 0.42, -0.62, 0.62, 1.20, 1.40, 'S1', 'body')
    # Massive upper boulder chest (broad heroic V-taper!)
    span(-0.52, 0.50, -0.96, 0.96, 1.40, 2.04, 'S1', 'body')
    span(-0.56, 0.44, -0.88, 0.88, 1.54, 1.98, 'S2', 'body')
    # Stepped chest armor blocks left & right framing the glowing heart cavity
    for sx in (-1, 1):
        span(-0.62, -0.42, 0.24 * sx, 0.84 * sx, 1.52, 1.96, 'S2', 'body')
        span(-0.64, -0.48, 0.28 * sx, 0.78 * sx, 1.44, 1.54, 'G1', 'body')
        span(-0.63, -0.48, 0.36 * sx, 0.76 * sx, 1.88, 2.00, 'T1', 'body')
        # Diagonal glowing rune fissure running across pecs
        K.limb((0.24 * sx, -0.60, 1.72), (0.72 * sx, -0.58, 1.84), 0.08, 0.08, 'TQ', 'body', extend=0.01)
    # Deep recessed core socket + blazing turquoise heart crystal!
    span(-0.58, -0.40, -0.26, 0.26, 1.52, 1.94, 'O4', 'body')
    span(-0.61, -0.46, -0.22, 0.22, 1.56, 1.90, 'G3', 'body')
    span(-0.65, -0.50, -0.15, 0.15, 1.60, 1.86, 'TQ', 'body')
    span(-0.68, -0.56, -0.09, 0.09, 1.66, 1.80, 'TQ', 'body')
    # Royal golden collar yoke around neck base
    span(-0.56, 0.52, -0.78, 0.78, 1.96, 2.10, 'G1', 'body')
    span(-0.58, 0.54, -0.70, 0.70, 2.02, 2.08, 'L1', 'body')
    # Massive terraced desert-stone back ridge + glowing spine core
    span(0.42, 0.64, -0.72, 0.72, 1.46, 2.00, 'T1', 'body')
    span(0.52, 0.72, -0.46, 0.46, 1.56, 1.94, 'S3', 'body')
    span(0.64, 0.76, -0.14, 0.14, 1.60, 1.90, 'TQ', 'body')
    span(0.60, 0.74, -0.24, 0.24, 1.46, 1.58, 'G1', 'body')

    # ============================================================
    # 4. MOUNTED BOULDER PAULDRONS & FLOATING SHOULDER OBELISK CRESTS
    # ============================================================
    for sx, s in K.sides():
        # Heavy 2-tier boulder shoulder armor mounted on 'body' (zero head clip on Slam!)
        span(-0.52, 0.52, 0.78 * sx, 1.26 * sx, 1.84, 2.18, 'S2', 'body')
        span(-0.54, 0.54, 0.84 * sx, 1.32 * sx, 1.66, 1.88, 'T1', 'body')
        span(-0.56, 0.56, 0.82 * sx, 1.30 * sx, 1.80, 1.88, 'G1', 'body')
        span(-0.56, -0.46, 0.94 * sx, 1.14 * sx, 1.92, 2.08, 'TQ', 'body')
        # Angled ancient sandstone obelisk spikes rising behind shoulders (crest.L/R)
        cb = f'crest.{s}'
        K.limb((0.76 * sx, 0.20, 2.04), (1.06 * sx, 0.26, 2.56), 0.28, 0.24, 'S1', cb, extend=0.02)
        K.limb((0.98 * sx, 0.24, 2.42), (1.14 * sx, 0.28, 2.74), 0.18, 0.16, 'S2', cb, extend=0.01)
        K.limb((0.86 * sx, 0.22, 2.22), (0.94 * sx, 0.24, 2.34), 0.30, 0.26, 'G1', cb, extend=0.01)
        K.limb((0.90 * sx, 0.12, 2.28), (1.02 * sx, 0.16, 2.50), 0.10, 0.08, 'TQ', cb, extend=0.01)

    # ============================================================
    # 5. MONOLITHIC HEAD, HEAVY STONE JAW & ROYAL KING'S CROWN
    # ============================================================
    # Recessed dark basalt neck
    span(-0.24, 0.24, -0.32, 0.32, 1.96, 2.14, 'O1', 'head')
    # Main chiseled desert-monolith cranium
    span(-0.40, 0.38, -0.44, 0.44, 2.18, 2.66, 'S1', 'head')
    span(-0.42, 0.34, -0.38, 0.38, 2.56, 2.72, 'S2', 'head')
    # Heavy overhanging stone brow ridge (menacing king glare!)
    span(-0.48, -0.26, -0.46, 0.46, 2.44, 2.58, 'S2', 'head')
    span(-0.50, -0.36, -0.48, 0.48, 2.42, 2.48, 'T1', 'head')
    # Side sandstone cheek plates
    for sx in (-1, 1):
        span(-0.36, 0.26, 0.36 * sx, 0.50 * sx, 2.16, 2.52, 'S3', 'head')
        span(-0.38, 0.22, 0.44 * sx, 0.52 * sx, 2.26, 2.40, 'G1', 'head')
    # Deep recessed dark eye visor + blazing cyan-turquoise eyes!
    span(-0.46, -0.34, -0.36, 0.36, 2.28, 2.44, 'O4', 'head')
    for sx in (-1, 1):
        span(-0.48, -0.40, 0.10 * sx, 0.30 * sx, 2.31, 2.41, 'TQ', 'head')
    # Carved stone nose bridge
    span(-0.48, -0.38, -0.07, 0.07, 2.24, 2.44, 'S1', 'head')
    # Heavy articulated stone jaw + carved royal stone beard!
    span(-0.42, 0.20, -0.36, 0.36, 2.02, 2.22, 'T1', 'jaw')
    span(-0.45, -0.24, -0.28, 0.28, 2.00, 2.18, 'S2', 'jaw')
    span(-0.47, -0.34, -0.14, 0.14, 1.84, 2.04, 'G1', 'jaw')
    span(-0.48, -0.36, -0.10, 0.10, 1.90, 1.96, 'L1', 'jaw')

    # ROYAL SAND GOLEM KING CROWN (heavy 3-pronged golden crown + blazing cyan central crystal!)
    span(-0.46, 0.44, -0.50, 0.50, 2.66, 2.82, 'G1', 'head')
    span(-0.48, 0.46, -0.52, 0.52, 2.72, 2.78, 'G2', 'head')
    span(-0.49, 0.47, -0.51, 0.51, 2.67, 2.72, 'L1', 'head')
    # Tall central crown spire + blazing turquoise crystal core
    span(-0.46, -0.30, -0.14, 0.14, 2.80, 3.08, 'G2', 'head')
    span(-0.48, -0.28, -0.09, 0.09, 2.86, 3.16, 'TQ', 'head')
    # Flanking left & right golden crown prongs + back prongs
    for sx in (-1, 1):
        span(-0.44, -0.28, 0.28 * sx, 0.46 * sx, 2.80, 3.04, 'G1', 'head')
        span(-0.46, -0.32, 0.32 * sx, 0.44 * sx, 2.98, 3.10, 'G2', 'head')
        span(0.24, 0.42, 0.28 * sx, 0.46 * sx, 2.80, 2.98, 'G1', 'head')
    span(0.26, 0.42, -0.14, 0.14, 2.80, 3.00, 'G1', 'head')

    # ============================================================
    # 6. COLOSSAL CRUSHING ARMS & RUNE-CARVED STONE FISTS
    # ============================================================
    for sx, s in K.sides():
        ab = f'arm.{s}'
        fb = f'fore.{s}'
        # Dark basalt shoulder connector + thick upper sandstone bicep
        K.limb((0.94 * sx, 0.00, 1.80), (1.14 * sx, -0.06, 1.24), 0.34, 0.34, 'O1', ab, extend=0.02)
        K.limb((0.98 * sx, 0.00, 1.72), (1.12 * sx, -0.05, 1.32), 0.42, 0.40, 'S1', ab, extend=0.02)
        K.limb((1.04 * sx, -0.02, 1.56), (1.08 * sx, -0.04, 1.44), 0.46, 0.44, 'G1', ab, extend=0.01)
        # Elbow stone knuckle
        span(-0.24, 0.16, 0.96 * sx, 1.36 * sx, 1.08, 1.34, 'T1', ab)

        # MASSIVE GORILLA-PROPORTIONED STONE GAUNTLET FOREARMS (iconic Golem silhouette!)
        K.limb((1.16 * sx, -0.06, 1.18), (1.24 * sx, -0.18, 0.64), 0.50, 0.52, 'S1', fb, extend=0.02)
        K.limb((1.18 * sx, -0.10, 1.04), (1.26 * sx, -0.20, 0.72), 0.56, 0.54, 'S2', fb, extend=0.02)
        # Golden rune bracer cuff + glowing cyan power crystal on outer gauntlet
        K.limb((1.20 * sx, -0.14, 0.88), (1.24 * sx, -0.18, 0.76), 0.60, 0.58, 'G1', fb, extend=0.01)
        span(-0.34, -0.06, 1.46 * sx, 1.58 * sx, 0.76, 1.00, 'TQ', fb)
        # Colossal square crushing stone fist + gold-capped knuckles!
        fx = 1.26 * sx
        span(-0.48, 0.08, fx - 0.30, fx + 0.30, 0.32, 0.70, 'T1', fb)
        span(-0.52, 0.04, fx - 0.28, fx + 0.28, 0.36, 0.64, 'S2', fb)
        span(-0.56, -0.44, fx - 0.26, fx + 0.26, 0.38, 0.58, 'G2', fb)
        # Thumb block on inner side
        span(-0.46, -0.24, fx - 0.36 * sx, fx - 0.18 * sx, 0.38, 0.56, 'S3', fb)


# ============================================================
# COMBAT BOSS ANIMATIONS (Idle, Walk, Slash, Slam!)
# ============================================================
def idle(f):
    ph = TAU * f / 60
    return {
        'root_loc': (0, 0, 0.025 * S(ph)),
        'hips':     (2 * S(ph), 0, 2 * C_(ph)),
        'body':     (4 * S(ph), 0, -2 * C_(ph)),
        'head':     (-4 * S(ph + 0.4), 0, 4 * S(ph * 0.5)),
        'jaw':      (6 + 6 * S(ph), 0, 0),
        'arm.L':    (5 * S(ph), 0, -8),
        'fore.L':   (-16 + 4 * S(ph), 0, 0),
        'arm.R':    (5 * S(ph), 0, 8),
        'fore.R':   (-16 + 4 * S(ph), 0, 0),
        'crest.L':  (3 * S(ph - 0.5), 0, -4 * S(ph)),
        'crest.R':  (3 * S(ph - 0.5), 0, 4 * S(ph)),
    }


def walk(f):
    """Heavy seismic golem stomp walk."""
    ph = TAU * f / 24
    s = S(ph)
    return {
        'root_loc': (0, 0, abs(s) * 0.07),
        'hips':     (5, 6 * s, 5 * s),
        'body':     (7, -7 * s, -6 * s),
        'head':     (-6, 0, 4 * s),
        'jaw':      (5 + 5 * abs(s), 0, 0),
        'leg.L':    (26 * s, 0, 0),
        'leg.R':    (-26 * s, 0, 0),
        'arm.L':    (-26 * s, 0, -10),
        'fore.L':   (-22 + 8 * s, 0, 0),
        'arm.R':    (26 * s, 0, 10),
        'fore.R':   (-22 - 8 * s, 0, 0),
        'crest.L':  (-5 * abs(s), 0, -4 * s),
        'crest.R':  (-5 * abs(s), 0, 4 * s),
    }


def slash(f):
    """Colossal Boulder Haymaker Sweep: windup (0..10) -> heavy haymaker cleave (10..18) -> settle (18..30)."""
    if f < 10:
        u = EASE(f / 10)
        return {
            'body':    (-10 * u, 0, -34 * u),
            'head':    (4 * u, 0, 22 * u),
            'jaw':     (14 * u, 0, 0),
            'arm.R':   (-42 * u, 0, 54 * u),
            'fore.R':  (-28 * u, 0, 0),
            'arm.L':   (24 * u, 0, -18 * u),
            'crest.L': (-8 * u, 0, 0),
            'crest.R': (-8 * u, 0, 0),
        }
    elif f < 18:
        u = EASE((f - 10) / 8)
        return {
            'body':    (-10 + 28 * u, 0, -34 + 74 * u),
            'head':    (4 - 8 * u, 0, 22 - 38 * u),
            'jaw':     (14 + 6 * u, 0, 0),
            'arm.R':   (-42 + 112 * u, 0, 54 - 72 * u),
            'fore.R':  (-28 + 18 * u, 0, 0),
            'arm.L':   (24 - 52 * u, 0, -18 - 10 * u),
            'crest.L': (-8 + 14 * u, 0, 0),
            'crest.R': (-8 + 14 * u, 0, 0),
        }
    else:
        u = EASE((f - 18) / 12)
        k = 1 - u
        return {
            'body':    (18 * k, 0, 40 * k),
            'head':    (-4 * k, 0, -16 * k),
            'jaw':     (20 * k, 0, 0),
            'arm.R':   (70 * k, 0, -18 * k),
            'fore.R':  (-10 * k, 0, 0),
            'arm.L':   (-28 * k, 0, -28 * k),
            'crest.L': (6 * k, 0, 0),
            'crest.R': (6 * k, 0, 0),
        }


def slam(f):
    """Seismic Double-Fist Earthshatter: raise both boulder fists high (0..12) -> smash ground (12..19) -> recover (19..32)."""
    if f < 12:
        u = EASE(f / 12)
        return {
            'root_loc': (0, 0, 0.16 * u),
            'body':     (-16 * u, 0, 0),
            'head':     (-12 * u, 0, 0),
            'jaw':      (22 * u, 0, 0),
            'arm.R':    (-112 * u, 0, 20 * u),
            'fore.R':   (-22 * u, 0, 0),
            'arm.L':    (-112 * u, 0, -20 * u),
            'fore.L':   (-22 * u, 0, 0),
            'crest.L':  (-12 * u, 0, -8 * u),
            'crest.R':  (-12 * u, 0, 8 * u),
        }
    elif f < 19:
        u = EASE((f - 12) / 7)
        return {
            'root_loc': (0, 0, 0.16 * (1 - u) - 0.16 * u),
            'body':     (-16 + 46 * u, 0, 0),
            'head':     (-12 + 24 * u, 0, 0),
            'jaw':      (22 - 14 * u, 0, 0),
            'arm.R':    (-112 + 170 * u, 0, 20 * (1 - u)),
            'fore.R':   (-22 + 12 * u, 0, 0),
            'arm.L':    (-112 + 170 * u, 0, -20 * (1 - u)),
            'fore.L':   (-22 + 12 * u, 0, 0),
            'crest.L':  (-12 + 22 * u, 0, -8 * (1 - u)),
            'crest.R':  (-12 + 22 * u, 0, 8 * (1 - u)),
        }
    else:
        u = EASE((f - 19) / 13)
        k = 1 - u
        return {
            'root_loc': (0, 0, -0.16 * k),
            'body':     (30 * k, 0, 0),
            'head':     (12 * k, 0, 0),
            'jaw':      (8 * k, 0, 0),
            'arm.R':    (58 * k, 0, 0),
            'fore.R':   (-10 * k, 0, 0),
            'arm.L':    (58 * k, 0, 0),
            'fore.L':   (-10 * k, 0, 0),
            'crest.L':  (10 * k, 0, 0),
            'crest.R':  (10 * k, 0, 0),
        }


CLIPS = dict(
    Idle=(60, idle),
    Walk=(24, walk),
    Slash=(30, slash),
    Slam=(32, slam),
)

PREVIEW = dict(
    target=(0, -0.05, 1.50),
    ortho=4.20,
    pitch=16,
    shots=[('Slash', 16), ('Slam', 11)],
    loop='Walk',
    player=0,
)
