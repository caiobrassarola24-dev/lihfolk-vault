"""SharkLord (Shark Lord) — World 3 Ocean Stage 15 Boss (+1 Orbit)
Optimized Box-Rig (studlib.py): ~170 boxes / ~2,040 tris, 15 bones, 4 combat clips (Idle, Walk, Slash, Slam).
Apex Great-White Warlord with sculpted toothy shark snout & articulated jaw, towering dorsal fin,
articulated sweeping shark tail, golden warlord crown & pauldrons, imperial crimson cape,
and a colossal Anchor-Iron Reef Cleaver.
"""
import math

NAME = 'SharkLord'
STUDS = 4.0

# Palette pre-calibrated for +1 Orbit sunny ocean lighting
PALETTE = dict(
    SH2='7d96b0',  # sunlit great-white shark dorsal hide
    SH1='536a82',  # mid steel-blue shark hide
    SH3='344559',  # deep abyssal dorsal shadow
    BL='d9e2ea',   # pale shark underbelly & teeth
    BL2='b4c2cf',  # shaded belly
    D2='121620',   # mouth interior / gill slits
    R1='9e222e',   # imperial crimson warlord cape (matches MobStyles.SharkLord)
    R2='63141c',   # deep crimson fold
    G2='f5be3a',   # sunlit warlord gold crown & trim
    G1='c98216',   # rich antique gold pauldrons & harness
    G3='824d0e',   # deep bronze
    IR='3d4452',   # dark anchor-iron cleaver blade
    IR2='6b768c',  # honed iron bevel
    AQ='2ef2ff',   # glowing abyssal aqua eyes & weapon runes (NEON!)
)
GLOW = {'AQ'}
NOSTUD = ('D2', 'AQ')

TAU = math.tau
S = math.sin
C_ = math.cos
EASE = lambda u: u * u * (3 - 2 * u)

# 15-bone Apex Shark Warlord hierarchy (name, head, tail, parent; Z up, front -Y, left +X)
BONES = [
    ('root',   ( 0.00,  0.00, 0.00), ( 0.00,  0.00, 0.25), None),
    ('hips',   ( 0.00,  0.00, 0.96), ( 0.00,  0.00, 1.22), 'root'),
    ('body',   ( 0.00,  0.00, 1.20), ( 0.00,  0.00, 1.98), 'hips'),
    ('head',   ( 0.00, -0.06, 1.98), ( 0.00, -0.44, 2.48), 'body'),
    ('jaw',    ( 0.00, -0.14, 2.12), ( 0.00, -0.60, 2.02), 'head'),
    ('tail1',  ( 0.00,  0.34, 1.06), ( 0.00,  0.96, 0.88), 'hips'),
    ('tail2',  ( 0.00,  0.96, 0.88), ( 0.00,  1.54, 1.04), 'tail1'),
    ('cape1',  ( 0.00,  0.38, 1.86), ( 0.00,  0.48, 1.24), 'body'),
    ('arm.L',  ( 0.78,  0.00, 1.76), ( 0.98, -0.06, 1.18), 'body'),
    ('fore.L', ( 0.98, -0.06, 1.18), ( 1.04, -0.32, 0.84), 'arm.L'),
    ('arm.R',  (-0.78,  0.00, 1.76), (-0.98,  0.02, 1.20), 'body'),
    ('fore.R', (-0.98,  0.02, 1.20), (-1.06, -0.34, 1.08), 'arm.R'),
    ('weapon', (-1.06, -0.34, 1.08), (-1.28, -1.04, 0.24), 'fore.R'),
    ('leg.L',  ( 0.40,  0.00, 0.96), ( 0.42,  0.00, 0.00), 'hips'),
    ('leg.R',  (-0.40,  0.00, 0.96), (-0.42,  0.00, 0.00), 'hips'),
]

HEAD = dict(scale=1.0, pivot=(0, -0.06, 1.98), bones=('head', 'jaw'))


def build(K):
    span = K.span

    # ============================================================
    # 1. HEAVY SHARK-GLADIATOR LEGS & GOLDEN WAR-GREAVES (feet at z=0.0)
    # ============================================================
    for sx, s in K.sides():
        lb = f'leg.{s}'
        cx = 0.42 * sx
        span(-0.22, 0.22, cx - 0.22, cx + 0.22, 0.56, 0.96, 'SH1', lb)
        span(-0.24, 0.20, cx - 0.20, cx + 0.20, 0.62, 0.88, 'SH2', lb)
        # Golden spiked knee-guard + aqua rune
        span(-0.28, -0.18, cx - 0.20, cx + 0.20, 0.44, 0.60, 'G1', lb)
        span(-0.30, -0.24, cx - 0.07, cx + 0.07, 0.48, 0.56, 'AQ', lb)
        # Armored lower shin + outer calf fin!
        span(-0.20, 0.20, cx - 0.20, cx + 0.20, 0.14, 0.48, 'SH3', lb)
        span(-0.22, 0.22, cx - 0.22, cx + 0.22, 0.22, 0.30, 'G1', lb)
        K.limb((cx + 0.16 * sx, 0.04, 0.38), (cx + 0.34 * sx, 0.18, 0.26), 0.14, 0.08, 'SH1', lb, extend=0.01)
        # Wide webbed shark war-feet + gold toe-caps (flat at z=0.00)
        span(-0.36, 0.26, cx - 0.24, cx + 0.24, 0.00, 0.14, 'SH3', lb)
        span(-0.38, -0.20, cx - 0.20, cx + 0.20, 0.04, 0.16, 'G1', lb)

    # ============================================================
    # 2. HIPS, GOLDEN WAR-BELT & ARTICULATED SWEEPING SHARK TAIL!
    # ============================================================
    span(-0.28, 0.28, -0.56, 0.56, 0.90, 1.22, 'SH1', 'hips')
    span(-0.32, 0.32, -0.60, 0.60, 1.04, 1.20, 'G1', 'hips')
    span(-0.36, -0.26, -0.16, 0.16, 1.00, 1.24, 'G2', 'hips')
    span(-0.39, -0.33, -0.08, 0.08, 1.06, 1.18, 'AQ', 'hips')
    # Crimson gladiatorial front loin-apron
    span(-0.33, -0.24, -0.24, 0.24, 0.44, 1.02, 'R1', 'hips')
    span(-0.35, -0.27, -0.18, 0.18, 0.42, 0.50, 'G2', 'hips')
    for sx in (-1, 1):
        span(-0.34, -0.26, 0.18 * sx, 0.25 * sx, 0.44, 1.02, 'G1', 'hips')
        span(-0.28, 0.28, 0.54 * sx, 0.66 * sx, 0.74, 1.06, 'IR', 'hips')
        span(-0.30, 0.30, 0.56 * sx, 0.68 * sx, 0.72, 0.80, 'G1', 'hips')

    # MASSIVE ARTICULATED SHARK TAIL ('tail1' + 'tail2' with crescent caudal fin!)
    K.limb((0.00, 0.30, 1.06), (0.00, 0.96, 0.90), 0.46, 0.44, 'SH1', 'tail1', extend=0.02)
    K.limb((0.00, 0.36, 0.94), (0.00, 0.92, 0.80), 0.34, 0.20, 'BL2', 'tail1', extend=0.01)
    K.limb((0.00, 0.64, 1.04), (0.00, 0.74, 1.02), 0.48, 0.46, 'G1', 'tail1', extend=0.01)
    K.limb((0.00, 0.94, 0.90), (0.00, 1.48, 0.96), 0.28, 0.30, 'SH2', 'tail2', extend=0.02)
    # Iconic sweeping Great-White crescent caudal fin (tall upper lobe + lower lobe!)
    K.limb((0.00, 1.42, 0.98), (0.00, 1.76, 1.56), 0.14, 0.34, 'SH1', 'tail2', extend=0.02)
    K.limb((0.00, 1.66, 1.40), (0.00, 1.88, 1.76), 0.10, 0.20, 'SH3', 'tail2', extend=0.01)
    K.limb((0.00, 1.42, 0.90), (0.00, 1.68, 0.56), 0.12, 0.26, 'SH1', 'tail2', extend=0.02)

    # ============================================================
    # 3. BROAD APEX SHARK TORSO, TALL DORSAL FIN & WAR-HARNESS
    # ============================================================
    span(-0.34, 0.36, -0.58, 0.58, 1.20, 1.54, 'SH1', 'body')
    span(-0.42, 0.42, -0.78, 0.78, 1.46, 2.02, 'SH1', 'body')
    span(-0.44, 0.36, -0.72, 0.72, 1.56, 1.98, 'SH2', 'body')
    # Pale shark belly chest + crossed golden warlord baldric harness!
    span(-0.46, -0.26, -0.46, 0.46, 1.22, 1.90, 'BL', 'body')
    K.limb((-0.62, -0.46, 1.92), (0.48, -0.46, 1.28), 0.16, 0.08, 'G1', 'body', extend=0.01)
    K.limb((0.62, -0.46, 1.92), (-0.48, -0.46, 1.28), 0.16, 0.08, 'G1', 'body', extend=0.01)
    # Central Shark-Lord glowing abyssal chest medallion!
    span(-0.54, -0.42, -0.20, 0.20, 1.54, 1.82, 'G2', 'body')
    span(-0.57, -0.48, -0.10, 0.10, 1.60, 1.76, 'AQ', 'body')
    # Royal golden collar yoke
    span(-0.48, 0.46, -0.74, 0.74, 1.92, 2.08, 'G1', 'body')
    # 3 dark gill slits on each side of ribs
    for sx in (-1, 1):
        for zg in (1.40, 1.52, 1.64):
            span(-0.34, -0.12, 0.72 * sx, 0.80 * sx, zg, zg + 0.05, 'D2', 'body')

    # TOWERING SWEPT-BACK GREAT-WHITE DORSAL FIN ON BACK!
    K.limb((0.00, 0.40, 1.92), (0.00, 0.82, 2.48), 0.18, 0.46, 'SH1', 'body', extend=0.02)
    K.limb((0.00, 0.68, 2.30), (0.00, 1.00, 2.74), 0.12, 0.28, 'SH3', 'body', extend=0.01)
    K.limb((0.00, 0.48, 2.02), (0.00, 0.62, 2.22), 0.20, 0.18, 'G1', 'body', extend=0.01)

    # IMPERIAL CRIMSON SHORT WAR-CAPE (draping cleanly around dorsal fin/tail — 'cape1'!)
    for sx in (-1, 1):
        span(0.36, 0.50, 0.18 * sx, 0.66 * sx, 1.18, 1.90, 'R1', 'cape1')
        span(0.38, 0.52, 0.50 * sx, 0.66 * sx, 1.18, 1.88, 'G1', 'cape1')
        span(0.38, 0.52, 0.20 * sx, 0.64 * sx, 1.12, 1.22, 'R2', 'cape1')

    # MOUNTED WARLORD PAULDRONS WITH SHARK-FIN CRESTS (on 'body' -> zero Slam clip!)
    for sx in (-1, 1):
        span(-0.42, 0.42, 0.66 * sx, 1.10 * sx, 1.80, 2.04, 'G1', 'body')
        span(-0.44, 0.44, 0.72 * sx, 1.16 * sx, 1.66, 1.82, 'IR', 'body')
        span(-0.45, 0.45, 0.70 * sx, 1.14 * sx, 1.76, 1.84, 'G2', 'body')
        K.limb((0.86 * sx, 0.04, 2.02), (1.16 * sx, 0.12, 2.38), 0.16, 0.26, 'SH2', 'body', extend=0.02)
        span(-0.46, -0.38, 0.84 * sx, 0.96 * sx, 1.82, 1.94, 'AQ', 'body')

    # ============================================================
    # 4. GREAT-WHITE SHARK HEAD, JAGGED TOOTHY JAW & GOLDEN CROWN
    # ============================================================
    span(-0.24, 0.24, -0.34, 0.34, 1.94, 2.14, 'SH3', 'head')
    # Wide predatory shark cranium + protruding conical snout!
    span(-0.42, 0.38, -0.44, 0.44, 2.18, 2.66, 'SH1', 'head')
    span(-0.46, 0.34, -0.38, 0.38, 2.54, 2.70, 'SH2', 'head')
    # Long protruding Great-White Shark Snout (-Y!)
    span(-0.78, -0.38, -0.34, 0.34, 2.24, 2.58, 'SH2', 'head')
    span(-0.92, -0.74, -0.24, 0.24, 2.28, 2.50, 'SH1', 'head')
    # Pale snout underside + menacing upper shark teeth row!
    span(-0.84, -0.36, -0.30, 0.30, 2.20, 2.26, 'BL', 'head')
    for tx in (-0.22, -0.11, 0.0, 0.11, 0.22):
        span(-0.80, -0.70, tx - 0.035, tx + 0.035, 2.12, 2.22, 'BL', 'head')
    for yt in (-0.64, -0.50):
        for sx in (-1, 1):
            span(yt - 0.04, yt + 0.04, 0.24 * sx, 0.32 * sx, 2.12, 2.22, 'BL', 'head')
    # Fierce recessed predatory eyes + glowing AQUA Neon glare!
    for sx in (-1, 1):
        span(-0.62, -0.36, 0.34 * sx, 0.48 * sx, 2.34, 2.50, 'D2', 'head')
        span(-0.58, -0.42, 0.42 * sx, 0.50 * sx, 2.37, 2.47, 'AQ', 'head')
        # Angled brow ridge
        span(-0.64, -0.34, 0.32 * sx, 0.48 * sx, 2.50, 2.58, 'SH3', 'head')
    # Articulated lower Shark Jaw packed with jagged teeth ('jaw' bone!)
    span(-0.74, -0.14, -0.30, 0.30, 2.00, 2.16, 'BL', 'jaw')
    span(-0.76, -0.24, -0.26, 0.26, 2.10, 2.18, 'D2', 'jaw')
    for tx in (-0.18, -0.06, 0.06, 0.18):
        span(-0.72, -0.62, tx - 0.035, tx + 0.035, 2.14, 2.23, 'BL', 'jaw')

    # ROYAL GOLDEN SHARK-LORD CROWN riveted atop cranium!
    span(-0.46, 0.36, -0.44, 0.44, 2.66, 2.82, 'G1', 'head')
    span(-0.48, 0.38, -0.46, 0.46, 2.72, 2.78, 'G2', 'head')
    span(-0.48, -0.34, -0.13, 0.13, 2.80, 3.06, 'G2', 'head')
    span(-0.50, -0.36, -0.08, 0.08, 2.84, 3.00, 'AQ', 'head')
    for sx in (-1, 1):
        span(-0.44, -0.30, 0.24 * sx, 0.42 * sx, 2.80, 3.00, 'G1', 'head')
        span(0.16, 0.32, 0.24 * sx, 0.42 * sx, 2.80, 2.96, 'G1', 'head')

    # ============================================================
    # 5. MUSCULAR SHARK ARMS, FINNED BRACERS & COLOSSAL ANCHOR CLEAVER
    # ============================================================
    # Left Arm (clawed shark fist + finned bracer!)
    K.limb((0.78, 0.00, 1.74), (0.98, -0.06, 1.22), 0.30, 0.30, 'SH1', 'arm.L', extend=0.02)
    K.limb((0.84, -0.02, 1.56), (0.88, -0.04, 1.44), 0.34, 0.34, 'G1', 'arm.L', extend=0.01)
    span(-0.20, 0.12, 0.82, 1.14, 1.10, 1.30, 'SH2', 'arm.L')
    K.limb((0.98, -0.06, 1.18), (1.04, -0.28, 0.88), 0.30, 0.30, 'SH2', 'fore.L', extend=0.02)
    K.limb((1.00, -0.16, 1.04), (1.03, -0.24, 0.94), 0.34, 0.34, 'G1', 'fore.L', extend=0.01)
    K.limb((1.14, -0.14, 1.06), (1.30, -0.02, 0.96), 0.14, 0.08, 'SH3', 'fore.L', extend=0.01)
    span(-0.46, -0.18, 0.88, 1.20, 0.72, 0.96, 'SH1', 'fore.L')
    span(-0.50, -0.40, 0.92, 1.16, 0.74, 0.84, 'G2', 'fore.L')

    # Right Arm (gripping Colossal Anchor-Iron Reef Cleaver!)
    K.limb((-0.78, 0.00, 1.74), (-0.98, 0.02, 1.24), 0.30, 0.30, 'SH1', 'arm.R', extend=0.02)
    K.limb((-0.84, 0.01, 1.56), (-0.88, 0.01, 1.44), 0.34, 0.34, 'G1', 'arm.R', extend=0.01)
    span(-0.16, 0.16, -1.14, -0.82, 1.10, 1.30, 'SH2', 'arm.R')
    K.limb((-0.98, 0.02, 1.20), (-1.06, -0.30, 1.08), 0.30, 0.30, 'SH2', 'fore.R', extend=0.02)
    K.limb((-1.02, -0.14, 1.14), (-1.05, -0.24, 1.10), 0.34, 0.34, 'G1', 'fore.R', extend=0.01)
    span(-0.48, -0.22, -1.22, -0.90, 0.96, 1.22, 'SH1', 'fore.R')

    # COLOSSAL JAGGED ANCHOR-IRON REEF CLEAVER ('weapon' bone!)
    K.limb((-1.04, -0.20, 1.40), (-1.08, -0.48, 0.86), 0.12, 0.12, 'G3', 'weapon', extend=0.02)
    # Anchor-ring golden pommel
    span(-0.28, -0.12, -1.14, -0.94, 1.38, 1.56, 'G2', 'weapon')
    span(-0.26, -0.14, -1.09, -0.99, 1.43, 1.51, 'D2', 'weapon')
    # Crossbar anchor-fluke guard + aqua gem
    K.limb((-1.08, -0.48, 0.88), (-1.10, -0.54, 0.80), 0.50, 0.16, 'G1', 'weapon', extend=0.02)
    span(-0.62, -0.44, -1.16, -1.00, 0.78, 0.92, 'AQ', 'weapon')
    # Broad saw-toothed shark-jaw iron greatsword blade!
    b_pts = [
        (-1.10, -0.52, 0.80, 0.24),
        (-1.18, -0.78, 0.56, 0.34),
        (-1.28, -1.08, 0.34, 0.40),
        (-1.34, -1.36, 0.16, 0.30),
        (-1.32, -1.52, 0.10, 0.14),
    ]
    for i in range(len(b_pts) - 1):
        p0, p1 = b_pts[i][:3], b_pts[i + 1][:3]
        w = (b_pts[i][3] + b_pts[i + 1][3]) * 0.5
        K.limb(p0, p1, w, 0.10, 'IR', 'weapon', extend=0.03)
        ep0 = (p0[0] - 0.08, p0[1] - 0.06, p0[2] - 0.04)
        ep1 = (p1[0] - 0.08, p1[1] - 0.06, p1[2] - 0.04)
        K.limb(ep0, ep1, w * 0.42, 0.07, 'IR2', 'weapon', extend=0.03)
        if i in (1, 2):
            K.limb(p0, p1, w * 0.24, 0.12, 'AQ', 'weapon', extend=0.01)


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
        'jaw':      (6 + 8 * max(0.0, S(ph)), 0, 0),
        'tail1':    (0, 0, 14 * S(ph)),
        'tail2':    (0, 0, 22 * S(ph - 0.7)),
        'cape1':    (6 + 4 * S(ph - 0.5), 0, 0),
        'arm.L':    (6 * S(ph), 0, -8),
        'fore.L':   (-18 + 5 * S(ph), 0, 0),
        'arm.R':    (-8 + 5 * S(ph), 0, 10),
        'fore.R':   (-20 - 4 * S(ph), 0, 0),
        'weapon':   (8 * S(ph), 0, 0),
    }


def walk(f):
    """Apex predator lumbering stalk with sweeping shark tail."""
    ph = TAU * f / 24
    s = S(ph)
    return {
        'root_loc': (0, 0, abs(s) * 0.06),
        'hips':     (5, 6 * s, 5 * s),
        'body':     (7, -6 * s, -6 * s),
        'head':     (-6, 0, 6 * s),
        'jaw':      (8 + 6 * abs(s), 0, 0),
        'tail1':    (0, 0, -20 * s),
        'tail2':    (0, 0, -28 * S(ph - 0.7)),
        'cape1':    (14 + 8 * abs(s), 0, -4 * s),
        'leg.L':    (28 * s, 0, 0),
        'leg.R':    (-28 * s, 0, 0),
        'arm.L':    (-24 * s, 0, -10),
        'fore.L':   (-22 + 8 * s, 0, 0),
        'arm.R':    (18 * s - 8, 0, 12),
        'fore.R':   (-24 - 6 * s, 0, 0),
        'weapon':   (10 * s, 0, 0),
    }


def slash(f):
    """Anchor-Cleaver Riptide Slash: windup (0..10) -> brutal wide cleave (10..18) -> settle (18..30)."""
    if f < 10:
        u = EASE(f / 10)
        return {
            'body':   (-12 * u, 0, -30 * u),
            'head':   (5 * u, 0, 18 * u),
            'jaw':    (22 * u, 0, 0),
            'tail1':  (0, 0, 22 * u),
            'tail2':  (0, 0, 28 * u),
            'arm.R':  (-76 * u, 0, 28 * u),
            'fore.R': (-32 * u, 0, 0),
            'weapon': (-22 * u, 0, 0),
            'arm.L':  (24 * u, 0, -18 * u),
            'cape1':  (14 * u, 0, 12 * u),
        }
    elif f < 18:
        u = EASE((f - 10) / 8)
        return {
            'body':   (-12 + 30 * u, 0, -30 + 68 * u),
            'head':   (5 - 9 * u, 0, 18 - 32 * u),
            'jaw':    (22 + 4 * u, 0, 0),
            'tail1':  (0, 0, 22 - 48 * u),
            'tail2':  (0, 0, 28 - 58 * u),
            'arm.R':  (-76 + 126 * u, 0, 28 - 42 * u),
            'fore.R': (-32 + 20 * u, 0, 0),
            'weapon': (-22 + 64 * u, 0, 0),
            'arm.L':  (24 - 48 * u, 0, -18 + 6 * u),
            'cape1':  (14 + 6 * u, 0, 12 - 20 * u),
        }
    else:
        u = EASE((f - 18) / 12)
        k = 1 - u
        return {
            'body':   (18 * k, 0, 38 * k),
            'head':   (-4 * k, 0, -14 * k),
            'jaw':    (26 * k, 0, 0),
            'tail1':  (0, 0, -26 * k),
            'tail2':  (0, 0, -30 * k),
            'arm.R':  (50 * k, 0, -14 * k),
            'fore.R': (-12 * k, 0, 0),
            'weapon': (42 * k, 0, 0),
            'arm.L':  (-24 * k, 0, -12 * k),
            'cape1':  (20 * k, 0, -8 * k),
        }


def slam(f):
    """Abyssal Anchor-Crush Slam: roar & raise cleaver overhead (0..12) -> smash earth (12..19) -> recover (19..32)."""
    if f < 12:
        u = EASE(f / 12)
        return {
            'root_loc': (0, 0, 0.18 * u),
            'body':     (-14 * u, 0, 0),
            'head':     (-12 * u, 0, 0),
            'jaw':      (28 * u, 0, 0),
            'tail1':    (14 * u, 0, 0),
            'tail2':    (18 * u, 0, 0),
            'arm.R':    (-104 * u, 0, 18 * u),
            'fore.R':   (-24 * u, 0, 0),
            'weapon':   (-18 * u, 0, 0),
            'arm.L':    (-80 * u, 0, -18 * u),
            'fore.L':   (-24 * u, 0, 0),
            'cape1':    (12 * u, 0, 0),
        }
    elif f < 19:
        u = EASE((f - 12) / 7)
        return {
            'root_loc': (0, 0, 0.18 * (1 - u) - 0.12 * u),
            'body':     (-14 + 40 * u, 0, 0),
            'head':     (-12 + 22 * u, 0, 0),
            'jaw':      (28 - 18 * u, 0, 0),
            'tail1':    (14 - 24 * u, 0, 0),
            'tail2':    (18 - 32 * u, 0, 0),
            'arm.R':    (-104 + 158 * u, 0, 18 * (1 - u)),
            'fore.R':   (-24 + 14 * u, 0, 0),
            'weapon':   (-18 + 56 * u, 0, 0),
            'arm.L':    (-80 + 108 * u, 0, -18 * (1 - u)),
            'fore.L':   (-24 + 12 * u, 0, 0),
            'cape1':    (12 + 12 * u, 0, 0),
        }
    else:
        u = EASE((f - 19) / 13)
        k = 1 - u
        return {
            'root_loc': (0, 0, -0.12 * k),
            'body':     (26 * k, 0, 0),
            'head':     (10 * k, 0, 0),
            'jaw':      (10 * k, 0, 0),
            'tail1':    (-10 * k, 0, 0),
            'tail2':    (-14 * k, 0, 0),
            'arm.R':    (54 * k, 0, 0),
            'fore.R':   (-10 * k, 0, 0),
            'weapon':   (38 * k, 0, 0),
            'arm.L':    (28 * k, 0, 0),
            'fore.L':   (-12 * k, 0, 0),
            'cape1':    (24 * k, 0, 0),
        }


CLIPS = dict(
    Idle=(60, idle),
    Walk=(24, walk),
    Slash=(30, slash),
    Slam=(32, slam),
)

PREVIEW = dict(
    target=(0, 0.05, 1.48),
    ortho=4.55,
    pitch=16,
    shots=[('Slash', 16), ('Slam', 11)],
    loop='Walk',
    player=0,
)
