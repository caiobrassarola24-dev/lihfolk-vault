"""KingCrab (King Crab) — World 3 Ocean Stage 9 Boss (+1 Orbit)
Optimized Box-Rig (studlib.py): ~155 boxes / ~1,860 tris, 14 bones, 4 combat clips (Idle, Walk, Slash, Slam).
Colossal armored Crimson-Coral Crustacean Monarch with stalked glowing teal eyes, golden 3-spike crown,
spiky barnacle-studded shell carapace, and twin massive articulated crushing crab claws.
"""
import math

NAME = 'KingCrab'
STUDS = 4.0

# Palette pre-calibrated for +1 Orbit sunny ocean lighting
PALETTE = dict(
    C2='e65645',  # sunlit scarlet crab shell highlight
    C1='bf3228',  # deep crimson crab carapace
    C3='7d1c18',  # shadowed maroon shell crevices
    O1='e08446',  # warm coral-orange underbelly / joints
    O2='f0b06e',  # pale sandy crab belly plates
    D1='2b1a1c',  # dark chitin joint sockets
    D2='140d10',  # deep eye/mouth shadow
    G2='f5be3a',  # sunlit royal gold crown & rivets
    G1='c98216',  # rich antique gold trim
    G3='824d0e',  # bronze shadow
    BN='d6ccb4',  # weathered reef barnacles & claw teeth
    TQ='2af5e6',  # blazing ocean-teal crown jewel & stalk eyes (NEON!)
)
GLOW = {'TQ'}
NOSTUD = ('D2', 'TQ')

TAU = math.tau
S = math.sin
C_ = math.cos
EASE = lambda u: u * u * (3 - 2 * u)

# 14-bone Crustacean Monarch hierarchy (name, head, tail, parent; Z up, front -Y, left +X)
BONES = [
    ('root',   ( 0.00,  0.00, 0.00), ( 0.00,  0.00, 0.25), None),
    ('hips',   ( 0.00,  0.00, 0.90), ( 0.00,  0.00, 1.18), 'root'),
    ('body',   ( 0.00,  0.00, 1.14), ( 0.00,  0.00, 2.02), 'hips'),
    ('head',   ( 0.00, -0.10, 2.02), ( 0.00, -0.10, 2.66), 'body'),
    ('jaw',    ( 0.00, -0.24, 2.10), ( 0.00, -0.52, 2.04), 'head'),
    ('arm.L',  ( 0.94,  0.00, 1.78), ( 1.18, -0.12, 1.24), 'body'),
    ('fore.L', ( 1.18, -0.12, 1.24), ( 1.32, -0.50, 0.90), 'arm.L'),
    ('claw.L', ( 1.32, -0.46, 0.86), ( 1.34, -0.84, 0.72), 'fore.L'),
    ('arm.R',  (-0.94,  0.00, 1.78), (-1.18, -0.12, 1.24), 'body'),
    ('fore.R', (-1.18, -0.12, 1.24), (-1.34, -0.52, 0.88), 'arm.R'),
    ('claw.R', (-1.34, -0.48, 0.84), (-1.38, -0.92, 0.68), 'fore.R'),
    ('leg.L',  ( 0.46,  0.00, 0.90), ( 0.48,  0.00, 0.00), 'hips'),
    ('leg.R',  (-0.46,  0.00, 0.90), (-0.48,  0.00, 0.00), 'hips'),
    ('shell',  ( 0.00,  0.46, 1.74), ( 0.00,  0.66, 2.26), 'body'),
]

HEAD = dict(scale=1.0, pivot=(0, -0.10, 2.02), bones=('head', 'jaw'))


def build(K):
    span = K.span

    # ============================================================
    # 1. ARMORED CRAB LEGS & POINTED CRUSTACEAN FEET (feet at z=0.0)
    # ============================================================
    for sx, s in K.sides():
        lb = f'leg.{s}'
        cx = 0.46 * sx
        span(-0.20, 0.20, cx - 0.20, cx + 0.20, 0.74, 0.94, 'D1', lb)
        # Segmented red-coral chitin thighs
        span(-0.26, 0.26, cx - 0.26, cx + 0.26, 0.48, 0.80, 'C1', lb)
        span(-0.28, -0.16, cx - 0.22, cx + 0.22, 0.52, 0.76, 'C2', lb)
        # Spiky knee shell + golden royal band + cyan gem
        span(-0.34, -0.20, cx - 0.22, cx + 0.22, 0.38, 0.56, 'C3', lb)
        span(-0.36, -0.28, cx - 0.08, cx + 0.08, 0.44, 0.52, 'TQ', lb)
        # Lower armored crab shin
        span(-0.24, 0.24, cx - 0.24, cx + 0.24, 0.14, 0.44, 'C1', lb)
        span(-0.26, 0.26, cx - 0.26, cx + 0.26, 0.16, 0.24, 'G1', lb)
        # Wide crab stomping foot + forward chitin spurs (flat at z=0.00)
        span(-0.38, 0.28, cx - 0.28, cx + 0.28, 0.00, 0.16, 'C3', lb)
        span(-0.42, 0.24, cx - 0.24, cx + 0.24, 0.06, 0.16, 'C2', lb)
        for ox in (-0.15, 0.15):
            span(-0.48, -0.34, cx + ox - 0.07, cx + ox + 0.07, 0.00, 0.12, 'O1', lb)

    # ============================================================
    # 2. HIPS, CARAPACE APRON & ROYAL TREASURE BELT
    # ============================================================
    span(-0.32, 0.34, -0.68, 0.68, 0.84, 1.18, 'D1', 'hips')
    span(-0.36, 0.38, -0.74, 0.74, 0.88, 1.14, 'C1', 'hips')
    # Golden king's belt + glowing ocean-teal clasp
    span(-0.40, 0.40, -0.76, 0.76, 0.98, 1.14, 'G1', 'hips')
    span(-0.44, -0.34, -0.18, 0.18, 0.94, 1.18, 'G2', 'hips')
    span(-0.47, -0.41, -0.09, 0.09, 1.00, 1.12, 'TQ', 'hips')
    # Segmented orange-tan crab underbelly apron
    span(-0.40, -0.30, -0.26, 0.26, 0.46, 0.94, 'O1', 'hips')
    span(-0.42, -0.34, -0.20, 0.20, 0.56, 0.88, 'O2', 'hips')
    span(-0.43, -0.37, -0.16, 0.16, 0.44, 0.54, 'G1', 'hips')
    # Extra side crab-leg armor spurs flaring off the hips!
    for sx in (-1, 1):
        K.limb((0.66 * sx, 0.10, 0.96), (1.02 * sx, 0.16, 0.72), 0.16, 0.14, 'C1', 'hips', extend=0.01)
        K.limb((1.02 * sx, 0.16, 0.72), (1.14 * sx, 0.20, 0.40), 0.11, 0.10, 'C3', 'hips', extend=0.01)

    # ============================================================
    # 3. BROAD ARMORED CRAB TORSO & MASSIVE SPIKY BACK CARAPACE
    # ============================================================
    span(-0.42, 0.44, -0.76, 0.76, 1.14, 1.98, 'C3', 'body')
    # Pale segmented crustacean belly plates on front
    for idx, (z0, z1, hw) in enumerate([
        (1.16, 1.36, 0.56),
        (1.36, 1.58, 0.68),
        (1.58, 1.82, 0.78),
    ]):
        span(-0.50, -0.32, -hw, hw, z0, z1, 'O2' if idx % 2 == 0 else 'O1', 'body')
        span(-0.52, -0.44, -hw * 0.85, hw * 0.85, z1 - 0.05, z1, 'C1', 'body')
    # Heavy crimson upper chest shell + golden royal collar & teal heart gem
    span(-0.54, 0.52, -0.96, 0.96, 1.72, 2.04, 'C1', 'body')
    span(-0.56, 0.48, -0.90, 0.90, 1.82, 2.02, 'C2', 'body')
    span(-0.58, 0.50, -0.84, 0.84, 1.94, 2.08, 'G1', 'body')
    span(-0.62, -0.50, -0.20, 0.20, 1.66, 1.94, 'G2', 'body')
    span(-0.65, -0.56, -0.11, 0.11, 1.72, 1.88, 'TQ', 'body')

    # MOUNTED CRAB-SHELL PAULDRONS (on 'body' -> zero Slam clip!)
    for sx in (-1, 1):
        span(-0.52, 0.54, 0.76 * sx, 1.24 * sx, 1.80, 2.16, 'C2', 'body')
        span(-0.54, 0.56, 0.82 * sx, 1.30 * sx, 1.66, 1.84, 'C3', 'body')
        span(-0.56, 0.56, 0.80 * sx, 1.28 * sx, 1.78, 1.86, 'G1', 'body')
        # Curved coral shell spikes jutting outward/upward
        K.limb((0.92 * sx, 0.04, 2.10), (1.26 * sx, 0.08, 2.44), 0.20, 0.18, 'C2', 'body', extend=0.02)
        K.limb((1.18 * sx, 0.06, 2.36), (1.36 * sx, 0.08, 2.54), 0.11, 0.11, 'BN', 'body', extend=0.01)
        # Reef barnacle cluster on left/right shoulder
        span(-0.34, -0.14, 0.98 * sx, 1.14 * sx, 2.12, 2.24, 'BN', 'body')

    # MASSIVE DOMED SPIKY BACK CARAPACE ('shell' bone — pulses when breathing/attacking!)
    span(0.40, 0.76, -0.84, 0.84, 1.24, 2.08, 'C1', 'shell')
    span(0.56, 0.88, -0.68, 0.68, 1.36, 2.00, 'C2', 'shell')
    span(0.72, 0.96, -0.46, 0.46, 1.48, 1.90, 'C3', 'shell')
    # Golden royal ridge + carapace spikes + barnacles
    span(0.84, 1.00, -0.14, 0.14, 1.44, 1.98, 'G1', 'shell')
    for sx in (-1, 1):
        K.limb((0.52 * sx, 0.72, 1.92), (0.76 * sx, 0.94, 2.30), 0.20, 0.18, 'C2', 'shell', extend=0.01)
        K.limb((0.46 * sx, 0.76, 1.56), (0.70 * sx, 1.02, 1.66), 0.18, 0.16, 'BN', 'shell', extend=0.01)
    K.limb((0.00, 0.82, 1.96), (0.00, 1.06, 2.38), 0.22, 0.20, 'G2', 'shell', extend=0.01)

    # ============================================================
    # 4. CRAB HEAD, SNAPPING MANDIBLES, STALKED TEAL EYES & ROYAL CROWN
    # ============================================================
    span(-0.36, 0.34, -0.46, 0.46, 2.06, 2.54, 'C1', 'head')
    span(-0.40, 0.30, -0.42, 0.42, 2.38, 2.58, 'C2', 'head')
    # Side shell cheek plates
    for sx in (-1, 1):
        span(-0.34, 0.24, 0.40 * sx, 0.54 * sx, 2.12, 2.48, 'C3', 'head')
    # Recessed dark eye trough + ICONIC STALKED GLOWING TEAL CRAB EYES!
    span(-0.44, -0.32, -0.36, 0.36, 2.24, 2.44, 'D2', 'head')
    for sx in (-1, 1):
        # Armored crab eye-stalks rising slightly outward!
        K.limb((0.24 * sx, -0.34, 2.42), (0.32 * sx, -0.44, 2.66), 0.16, 0.16, 'C2', 'head', extend=0.01)
        span(-0.54, -0.38, 0.22 * sx, 0.42 * sx, 2.56, 2.74, 'D2', 'head')
        span(-0.56, -0.46, 0.25 * sx, 0.39 * sx, 2.59, 2.71, 'TQ', 'head')
    # Articulated snapping crab mandibles ('jaw' bone!)
    span(-0.44, -0.18, -0.34, 0.34, 1.98, 2.18, 'O1', 'jaw')
    for sx in (-1, 1):
        K.limb((0.22 * sx, -0.34, 2.10), (0.14 * sx, -0.52, 2.02), 0.14, 0.12, 'BN', 'jaw', extend=0.01)

    # ROYAL KING CRAB CROWN (heavy 3-spike golden crown + blazing ocean-teal crystal!)
    span(-0.38, 0.36, -0.44, 0.44, 2.56, 2.74, 'G1', 'head')
    span(-0.40, 0.38, -0.46, 0.46, 2.62, 2.68, 'G2', 'head')
    # Tall central spike + blazing ocean-teal gem
    span(-0.38, -0.22, -0.13, 0.13, 2.72, 3.04, 'G2', 'head')
    span(-0.40, -0.20, -0.09, 0.09, 2.78, 3.12, 'TQ', 'head')
    for sx in (-1, 1):
        span(-0.36, -0.20, 0.24 * sx, 0.42 * sx, 2.72, 3.00, 'G1', 'head')
        span(-0.38, -0.24, 0.28 * sx, 0.40 * sx, 2.94, 3.06, 'G2', 'head')
        span(0.18, 0.34, 0.24 * sx, 0.42 * sx, 2.72, 2.92, 'G1', 'head')

    # ============================================================
    # 5. MASSIVE ARTICULATED CRUSHING CRAB CLAWS (Left & Extra-Giant Right!)
    # ============================================================
    for sx, s in K.sides():
        ab = f'arm.{s}'
        fb = f'fore.{s}'
        cb = f'claw.{s}'
        big = 1.18 if sx < 0 else 1.0  # Right crusher claw extra colossal!
        # Upper chitin arm + elbow spike
        K.limb((0.92 * sx, 0.00, 1.76), (1.16 * sx, -0.10, 1.28), 0.30, 0.30, 'D1', ab, extend=0.02)
        K.limb((0.96 * sx, -0.02, 1.68), (1.14 * sx, -0.08, 1.36), 0.38, 0.38, 'C1', ab, extend=0.02)
        K.limb((1.04 * sx, -0.05, 1.54), (1.08 * sx, -0.07, 1.44), 0.42, 0.42, 'G1', ab, extend=0.01)
        span(-0.28, 0.06, 0.98 * sx, 1.38 * sx, 1.12, 1.38, 'C2', ab)

        # Massive claw-palm forearm (fore.L / fore.R)
        K.limb((1.18 * sx, -0.12, 1.24), (1.30 * sx, -0.44, 0.94), 0.44 * big, 0.44 * big, 'C1', fb, extend=0.02)
        cx_c = 1.34 * sx
        # Swollen bulbous crab-claw palm!
        span(-0.76, -0.26, cx_c - 0.30 * big, cx_c + 0.30 * big, 0.64, 1.16 * (0.94 + 0.06 * big), 'C2', fb)
        span(-0.72, -0.32, cx_c - 0.34 * big, cx_c + 0.34 * big, 0.72, 1.06, 'C1', fb)
        # Golden royal gauntlet band + barnacles on claw back
        span(-0.46, -0.32, cx_c - 0.35 * big, cx_c + 0.35 * big, 0.74, 1.08, 'G1', fb)
        span(-0.66, -0.52, cx_c + 0.24 * sx * big, cx_c + 0.38 * sx * big, 0.84, 1.00, 'TQ', fb)
        # Upper fixed curved pincer blade (part of fore.L/R)
        K.limb((cx_c, -0.68, 1.00), (cx_c - 0.06 * sx, -1.16 * big, 0.92), 0.26 * big, 0.22 * big, 'C2', fb, extend=0.02)
        K.limb((cx_c - 0.06 * sx, -1.12 * big, 0.92), (cx_c - 0.14 * sx, -1.34 * big, 0.76), 0.16 * big, 0.14 * big, 'C3', fb, extend=0.01)
        # Bone-white serrated crab teeth under upper pincer!
        for yt in (-0.82, -0.98, -1.12):
            span(yt - 0.05, yt + 0.05, cx_c - 0.09, cx_c + 0.09, 0.80, 0.90, 'BN', fb)

        # Articulated lower snapping pincer thumb ('claw.L/R' bone — snaps open & shut!)
        K.limb((cx_c, -0.64, 0.70), (cx_c - 0.06 * sx, -1.08 * big, 0.64), 0.22 * big, 0.18 * big, 'O1', cb, extend=0.02)
        K.limb((cx_c - 0.06 * sx, -1.04 * big, 0.64), (cx_c - 0.12 * sx, -1.24 * big, 0.72), 0.14 * big, 0.12 * big, 'C3', cb, extend=0.01)
        for yt in (-0.84, -1.00):
            span(yt - 0.04, yt + 0.04, cx_c - 0.07, cx_c + 0.07, 0.70, 0.78, 'BN', cb)


# ============================================================
# COMBAT BOSS ANIMATIONS (Idle, Walk, Slash, Slam!)
# ============================================================
def idle(f):
    ph = TAU * f / 60
    snap = max(0.0, S(ph * 2))
    return {
        'root_loc': (0, 0, 0.025 * S(ph)),
        'hips':     (2 * S(ph), 0, 2 * C_(ph)),
        'body':     (3 * S(ph), 0, -2 * C_(ph)),
        'head':     (-4 * S(ph + 0.4), 0, 4 * S(ph * 0.5)),
        'jaw':      (8 * snap, 0, 0),
        'shell':    (3 * S(ph - 0.4), 0, 0),
        'arm.L':    (-8 + 5 * S(ph), 0, -10),
        'fore.L':   (-14 + 4 * S(ph), 0, 0),
        'claw.L':   (24 * snap, 0, 0),
        'arm.R':    (-8 + 5 * S(ph), 0, 10),
        'fore.R':   (-14 + 4 * S(ph), 0, 0),
        'claw.R':   (28 * max(0.0, S(ph * 2 + 1.0)), 0, 0),
    }


def walk(f):
    """Heavy armored crustacean stomp-scuttle."""
    ph = TAU * f / 24
    s = S(ph)
    return {
        'root_loc': (0, 0, abs(s) * 0.06),
        'hips':     (5, 6 * s, 5 * s),
        'body':     (6, -6 * s, -5 * s),
        'head':     (-5, 0, 4 * s),
        'jaw':      (6 + 6 * abs(s), 0, 0),
        'shell':    (-4 * abs(s), 0, 0),
        'leg.L':    (26 * s, 0, 0),
        'leg.R':    (-26 * s, 0, 0),
        'arm.L':    (-20 * s - 8, 0, -12),
        'fore.L':   (-18 + 6 * s, 0, 0),
        'claw.L':   (18 * abs(s), 0, 0),
        'arm.R':    (20 * s - 8, 0, 12),
        'fore.R':   (-18 - 6 * s, 0, 0),
        'claw.R':   (18 * abs(s), 0, 0),
    }


def slash(f):
    """Colossal Crusher Claw Cleave: windup open pincer (0..10) -> snapping sweep (10..18) -> settle (18..30)."""
    if f < 10:
        u = EASE(f / 10)
        return {
            'body':   (-10 * u, 0, -32 * u),
            'head':   (4 * u, 0, 20 * u),
            'jaw':    (16 * u, 0, 0),
            'arm.R':  (-44 * u, 0, 52 * u),
            'fore.R': (-24 * u, 0, 0),
            'claw.R': (38 * u, 0, 0),
            'arm.L':  (22 * u, 0, -20 * u),
            'claw.L': (24 * u, 0, 0),
        }
    elif f < 18:
        u = EASE((f - 10) / 8)
        return {
            'body':   (-10 + 28 * u, 0, -32 + 72 * u),
            'head':   (4 - 8 * u, 0, 20 - 36 * u),
            'jaw':    (16 - 12 * u, 0, 0),
            'arm.R':  (-44 + 108 * u, 0, 52 - 70 * u),
            'fore.R': (-24 + 14 * u, 0, 0),
            'claw.R': (38 * (1 - u), 0, 0),
            'arm.L':  (22 - 48 * u, 0, -20 - 8 * u),
            'claw.L': (24 * (1 - u), 0, 0),
        }
    else:
        u = EASE((f - 18) / 12)
        k = 1 - u
        return {
            'body':   (18 * k, 0, 40 * k),
            'head':   (-4 * k, 0, -16 * k),
            'jaw':    (4 * k, 0, 0),
            'arm.R':  (64 * k, 0, -18 * k),
            'fore.R': (-10 * k, 0, 0),
            'arm.L':  (-26 * k, 0, -28 * k),
        }


def slam(f):
    """Tidal Double-Claw Crush: raise both giant claws overhead open (0..12) -> smash ground (12..19) -> recover (19..32)."""
    if f < 12:
        u = EASE(f / 12)
        return {
            'root_loc': (0, 0, 0.16 * u),
            'body':     (-14 * u, 0, 0),
            'head':     (-10 * u, 0, 0),
            'jaw':      (20 * u, 0, 0),
            'shell':    (-10 * u, 0, 0),
            'arm.R':    (-96 * u, 0, 22 * u),
            'fore.R':   (-20 * u, 0, 0),
            'claw.R':   (36 * u, 0, 0),
            'arm.L':    (-96 * u, 0, -22 * u),
            'fore.L':   (-20 * u, 0, 0),
            'claw.L':   (36 * u, 0, 0),
        }
    elif f < 19:
        u = EASE((f - 12) / 7)
        return {
            'root_loc': (0, 0, 0.16 * (1 - u) - 0.14 * u),
            'body':     (-14 + 42 * u, 0, 0),
            'head':     (-10 + 22 * u, 0, 0),
            'jaw':      (20 - 16 * u, 0, 0),
            'shell':    (-10 + 18 * u, 0, 0),
            'arm.R':    (-96 + 150 * u, 0, 22 * (1 - u)),
            'fore.R':   (-20 + 12 * u, 0, 0),
            'claw.R':   (36 * (1 - u), 0, 0),
            'arm.L':    (-96 + 150 * u, 0, -22 * (1 - u)),
            'fore.L':   (-20 + 12 * u, 0, 0),
            'claw.L':   (36 * (1 - u), 0, 0),
        }
    else:
        u = EASE((f - 19) / 13)
        k = 1 - u
        return {
            'root_loc': (0, 0, -0.14 * k),
            'body':     (28 * k, 0, 0),
            'head':     (12 * k, 0, 0),
            'jaw':      (4 * k, 0, 0),
            'shell':    (8 * k, 0, 0),
            'arm.R':    (54 * k, 0, 0),
            'fore.R':   (-8 * k, 0, 0),
            'arm.L':    (54 * k, 0, 0),
            'fore.L':   (-8 * k, 0, 0),
        }


CLIPS = dict(
    Idle=(60, idle),
    Walk=(24, walk),
    Slash=(30, slash),
    Slam=(32, slam),
)

PREVIEW = dict(
    target=(0, -0.05, 1.48),
    ortho=4.35,
    pitch=16,
    shots=[('Slash', 16), ('Slam', 11)],
    loop='Walk',
    player=0,
)
