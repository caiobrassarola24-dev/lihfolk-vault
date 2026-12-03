# Arcane Tyrant: World 1 final boss (Stage 18, castle). Box rig from the lihfolk-stud-voxel pet pipeline (penguin.py).
# Crowned sorcerer-king: pointed hat with a gold crown band, indigo robe, crimson royal cape, long white beard,
# glowing cyan eyes, crystal sceptre in the right hand, floating arcane orb over the left palm.
# Units: metres, Z up, front = -Y, left = +X. STUDS 5 -> ~16 studs tall.
# Roblox: bones map to the OrbitMobClient limb groups (head/hat -> Head, arm.R/staff -> ArmR, arm.L/orb -> ArmL,
# leg.L/R -> LegL/R, the rest -> Torso). Run: run.ps1 arcane_tyrant.py all
import math
S, TAU = math.sin, math.tau
EASE = lambda u: u * u * (3 - 2 * u)

NAME = 'ArcaneTyrant'
STUDS = 5.0
# indigo robe 4 tones (P2 tops, P1 main, P3 side steps, P4 dark inner/underside); gold trim; crimson cape;
# white beard; shadowed face; cyan glow (eyes, crystal, orb).
PALETTE = dict(P1='5a2ea0', P2='7b4fd0', P3='47237f', P4='2c1752',
               G1='ffc83d', G2='d9951c', R1='b81f3e', R2='86142c', R3='d8344f',
               W1='f2f3f8', W2='c8ccd9', SK='b9b2cc', FS='2a1c3d',
               CY='5ff2ff', WD='5c3a22', BK='241433', BR='7a1d22')
GLOW = {'CY'}
BONES = [('root', (0, 0, 0), (0, 0, 0.3), None),
         ('body', (0, 0, 0.92), (0, 0, 1.9), 'root'),
         ('head', (0, -0.02, 1.95), (0, -0.02, 2.42), 'body'),
         ('hat', (0, 0.0, 2.44), (0, 0.18, 3.25), 'head'),
         ('cape', (0, 0.36, 1.86), (0, 0.42, 0.1), 'body')]
for s, sx in (('L', 1), ('R', -1)):
    BONES += [(f'arm.{s}', (0.64 * sx, -0.02, 1.9), (0.68 * sx, -0.30, 1.05), 'body'),
              (f'leg.{s}', (0.21 * sx, 0.0, 0.9), (0.21 * sx, -0.05, 0.02), 'root')]
BONES += [('staff', (-0.74, -0.34, 1.07), (-0.74, -0.34, 1.95), 'arm.R'),
          ('orb', (0.66, -0.30, 1.20), (0.66, -0.30, 1.50), 'arm.L')]


def build(K):
    span, sym = K.span, K.sym
    # ---- legs + boots (mostly under the robe; boots peek out under the hem) ----
    for sx, s in K.sides():
        b = f'leg.{s}'
        span(-0.10, 0.10, 0.12 * sx, 0.30 * sx, 0.16, 0.90, 'P4', b)
        span(-0.24, 0.10, 0.10 * sx, 0.32 * sx, 0.0, 0.16, 'BK', b)
        span(-0.32, -0.24, 0.12 * sx, 0.30 * sx, 0.0, 0.10, 'BK', b)        # toe
        span(-0.33, -0.25, 0.14 * sx, 0.28 * sx, 0.10, 0.13, 'G2', b)       # toe cap
    # ---- robe skirt: flared steps, gold hem, dark open front ----
    span(-0.32, 0.30, -0.50, 0.50, 0.66, 1.00, 'P1', 'body')
    span(-0.36, 0.32, -0.56, 0.56, 0.38, 0.66, 'P1', 'body')
    span(-0.40, 0.34, -0.62, 0.62, 0.16, 0.38, 'P1', 'body')
    sym(-0.28, 0.26, 0.56, 0.60, 0.40, 0.64, 'P3', 'body')                # side steps
    sym(-0.32, 0.28, 0.62, 0.66, 0.18, 0.36, 'P3', 'body')
    span(-0.42, 0.36, -0.64, 0.64, 0.12, 0.18, 'G1', 'body')              # hem trim
    span(-0.43, -0.40, -0.12, 0.12, 0.18, 0.62, 'P4', 'body')             # open front (inner robe)
    span(-0.39, -0.35, -0.10, 0.10, 0.62, 0.70, 'P4', 'body')
    sym(-0.44, -0.40, 0.12, 0.17, 0.18, 0.40, 'G1', 'body')               # gold edges of the slit
    sym(-0.40, -0.36, 0.10, 0.15, 0.40, 0.66, 'G1', 'body')
    sym(-0.37, -0.32, 0.08, 0.13, 0.66, 0.98, 'G1', 'body')
    # ---- chest + belt ----
    span(-0.30, 0.28, -0.46, 0.46, 1.00, 1.86, 'P1', 'body')
    sym(-0.24, 0.22, 0.46, 0.50, 1.08, 1.80, 'P3', 'body')
    span(-0.34, -0.30, -0.36, 0.36, 1.10, 1.78, 'P1', 'body')             # chest swell
    span(-0.35, -0.30, -0.06, 0.06, 1.08, 1.84, 'G1', 'body')             # centre stripe
    span(-0.26, 0.24, -0.40, 0.40, 1.86, 1.92, 'P2', 'body')              # shoulders top
    span(-0.35, 0.32, -0.52, 0.52, 0.98, 1.10, 'G2', 'body')              # belt
    span(-0.39, -0.35, -0.12, 0.12, 0.96, 1.12, 'G1', 'body')             # buckle
    span(-0.405, -0.39, -0.05, 0.05, 1.00, 1.08, 'CY', 'body')            # buckle gem
    span(-0.37, -0.34, -0.09, 0.09, 1.56, 1.72, 'G1', 'body')             # brooch
    span(-0.385, -0.37, -0.05, 0.05, 1.59, 1.69, 'CY', 'body')
    # spellbook on the left hip
    span(-0.14, 0.14, 0.52, 0.60, 0.66, 0.94, 'BR', 'body')
    span(-0.15, 0.15, 0.60, 0.62, 0.65, 0.95, 'G1', 'body')
    span(-0.06, 0.06, 0.62, 0.64, 0.74, 0.86, 'G2', 'body')
    span(-0.02, 0.02, 0.50, 0.52, 0.94, 1.0, 'G2', 'body')
    # high standing collar behind the head, gold rim
    span(0.12, 0.30, -0.44, 0.44, 1.86, 2.18, 'P3', 'body')
    sym(0.02, 0.26, 0.38, 0.48, 1.86, 2.24, 'P3', 'body')
    span(0.30, 0.34, -0.46, 0.46, 1.86, 2.22, 'P4', 'body')
    sym(0.30, 0.35, 0.44, 0.48, 1.86, 2.24, 'G1', 'body')
    span(0.10, 0.30, -0.46, 0.46, 2.18, 2.24, 'G1', 'body')
    sym(0.0, 0.26, 0.48, 0.52, 1.86, 2.28, 'G1', 'body')
    sym(0.04, 0.22, 0.46, 0.52, 2.28, 2.38, 'G1', 'body')                 # collar points
    sym(0.08, 0.18, 0.48, 0.52, 2.38, 2.44, 'G1', 'body')
    # ---- crimson royal cape ----
    span(0.28, 0.38, -0.50, 0.50, 0.80, 1.86, 'R1', 'cape')
    span(0.30, 0.42, -0.60, 0.60, 0.08, 0.80, 'R1', 'cape')
    sym(0.26, 0.36, 0.50, 0.54, 0.86, 1.80, 'R2', 'cape')
    sym(0.24, 0.36, 0.60, 0.66, 0.10, 0.80, 'R2', 'cape')
    span(0.38, 0.40, -0.40, 0.40, 0.90, 1.80, 'R3', 'cape')               # light fold
    span(0.42, 0.44, -0.10, 0.10, 0.10, 0.80, 'R2', 'cape')               # centre fold
    span(0.30, 0.43, -0.61, 0.61, 0.04, 0.08, 'G1', 'cape')               # gold hem
    for x in (-0.48, -0.16, 0.16, 0.48):                                  # ragged bottom teeth
        span(0.32, 0.42, x - 0.07, x + 0.07, -0.02, 0.04, 'R2', 'cape')
    # ---- arms: pauldron, bell sleeve, wrists ----
    for sx, s in K.sides():
        b = f'arm.{s}'
        span(-0.20, 0.20, 0.50 * sx, 0.78 * sx, 1.46, 1.90, 'P1', b)      # upper sleeve
        span(-0.24, 0.22, 0.46 * sx, 0.84 * sx, 1.14, 1.46, 'P1', b)      # bell sleeve
        span(-0.25, 0.23, 0.45 * sx, 0.85 * sx, 1.12, 1.18, 'G1', b)      # cuff
        span(-0.22, 0.20, 0.82 * sx, 0.86 * sx, 1.18, 1.44, 'P3', b)
        span(-0.28, 0.26, 0.44 * sx, 0.86 * sx, 1.80, 1.98, 'P2', b)      # pauldron
        span(-0.30, 0.28, 0.42 * sx, 0.88 * sx, 1.76, 1.80, 'G1', b)
        span(-0.20, 0.18, 0.52 * sx, 0.80 * sx, 1.98, 2.02, 'P2', b)
        span(-0.29, -0.27, 0.50 * sx, 0.80 * sx, 1.82, 1.94, 'G2', b)      # pauldron front plate
        span(-0.30, -0.28, 0.60 * sx, 0.70 * sx, 1.85, 1.91, 'CY', b)
        span(-0.24, -0.14, 0.58 * sx, 0.76 * sx, 1.04, 1.14, 'SK', b)     # wrist reaching forward
    # right fist around the sceptre shaft (shaft through the fist centre)
    span(-0.44, -0.24, -0.84, -0.64, 0.98, 1.16, 'SK', 'arm.R')
    span(-0.45, -0.42, -0.82, -0.66, 1.00, 1.14, 'W2', 'arm.R')           # knuckles
    # left palm up, fingers curled around the orb
    span(-0.40, -0.18, 0.56, 0.78, 1.02, 1.12, 'SK', 'arm.L')
    for x in (0.57, 0.64, 0.71):
        span(-0.43, -0.37, x, x + 0.05, 1.10, 1.20, 'SK', 'arm.L')
    # ---- sceptre: shaft, gold cage, cyan crystal (top stays under the shoulder) ----
    span(-0.38, -0.30, -0.78, -0.70, 0.02, 1.58, 'WD', 'staff')
    span(-0.39, -0.29, -0.79, -0.69, 0.02, 0.10, 'G1', 'staff')
    span(-0.39, -0.29, -0.79, -0.69, 0.60, 0.66, 'G2', 'staff')
    span(-0.40, -0.28, -0.80, -0.68, 1.50, 1.60, 'G1', 'staff')
    for dx, dy in ((-0.08, 0), (0.08, 0), (0, -0.08), (0, 0.08)):
        span(-0.34 + dy - 0.02, -0.34 + dy + 0.02, -0.74 + dx - 0.02, -0.74 + dx + 0.02, 1.60, 1.88, 'G1', 'staff')
    span(-0.40, -0.28, -0.80, -0.68, 1.64, 1.84, 'CY', 'staff')
    span(-0.38, -0.30, -0.78, -0.70, 1.60, 1.92, 'CY', 'staff')
    span(-0.36, -0.32, -0.76, -0.72, 1.92, 1.96, 'G1', 'staff')
    # ---- floating orb over the left palm ----
    span(-0.38, -0.22, 0.58, 0.74, 1.24, 1.48, 'CY', 'orb')
    span(-0.40, -0.20, 0.60, 0.72, 1.27, 1.45, 'CY', 'orb')
    span(-0.36, -0.24, 0.56, 0.76, 1.27, 1.45, 'CY', 'orb')
    # ---- head: shadowed face, glowing eyes, angry brows, nose, beard ----
    span(-0.24, 0.20, -0.24, 0.24, 1.96, 2.42, 'SK', 'head')
    span(-0.245, -0.24, -0.20, 0.20, 2.14, 2.40, 'FS', 'head')            # face in the hat's shadow
    for sx in (1, -1):
        span(-0.252, -0.245, 0.06 * sx, 0.17 * sx, 2.22, 2.28, 'CY', 'head')
        span(-0.27, -0.24, 0.05 * sx, 0.12 * sx, 2.28, 2.32, 'W1', 'head')   # brow, inner end low
        span(-0.27, -0.24, 0.12 * sx, 0.21 * sx, 2.31, 2.36, 'W1', 'head')   # outer end high
    span(-0.32, -0.24, -0.04, 0.04, 2.10, 2.24, 'SK', 'head')             # long nose
    span(-0.29, -0.24, -0.18, 0.18, 2.04, 2.11, 'W1', 'head')             # moustache
    sym(-0.29, -0.24, 0.14, 0.22, 1.96, 2.06, 'W1', 'head')
    span(-0.34, -0.22, -0.20, 0.20, 1.78, 2.05, 'W1', 'head')             # beard
    span(-0.36, -0.24, -0.15, 0.15, 1.58, 1.78, 'W1', 'head')
    span(-0.37, -0.27, -0.09, 0.09, 1.44, 1.58, 'W2', 'head')
    span(-0.36, -0.29, -0.04, 0.04, 1.36, 1.44, 'W2', 'head')
    sym(-0.345, -0.24, 0.20, 0.24, 1.84, 2.30, 'W2', 'head')              # side whiskers
    span(-0.30, -0.26, -0.07, 0.07, 1.98, 2.03, 'FS', 'head')             # mouth line
    # ---- hat: wide brim, gold crown band with spikes, bent stepped cone ----
    span(-0.54, 0.48, -0.54, 0.54, 2.40, 2.46, 'P1', 'hat')
    span(-0.56, 0.50, -0.50, 0.50, 2.41, 2.45, 'P3', 'hat')
    span(-0.50, 0.44, -0.58, 0.58, 2.41, 2.45, 'P3', 'hat')
    span(-0.31, 0.29, -0.31, 0.31, 2.46, 2.60, 'G1', 'hat')               # crown band
    span(-0.32, 0.30, -0.32, 0.32, 2.46, 2.49, 'G2', 'hat')
    span(-0.325, -0.31, -0.06, 0.06, 2.50, 2.57, 'CY', 'hat')            # crown gem
    for x in (-0.24, 0.0, 0.24):                                          # front spikes
        span(-0.32, -0.24, x - 0.05, x + 0.05, 2.60, 2.70 if x else 2.74, 'G1', 'hat')
        span(-0.31, -0.25, x - 0.025, x + 0.025, 2.70 if x else 2.74, 2.76 if x else 2.80, 'G1', 'hat')
    sym(-0.05, 0.05, 0.24, 0.32, 2.60, 2.70, 'G1', 'hat')                 # side spikes
    span(-0.26, 0.24, -0.26, 0.26, 2.60, 2.80, 'P1', 'hat')
    span(-0.20, 0.22, -0.20, 0.20, 2.80, 2.96, 'P1', 'hat')
    span(-0.12, 0.24, -0.14, 0.14, 2.96, 3.10, 'P2', 'hat')
    span(-0.02, 0.26, -0.09, 0.09, 3.10, 3.20, 'P2', 'hat')
    span(0.10, 0.32, -0.06, 0.06, 3.16, 3.24, 'P2', 'hat')                # tip bends back
    span(0.26, 0.38, -0.04, 0.04, 3.12, 3.18, 'P1', 'hat')
    span(0.36, 0.42, -0.04, 0.04, 3.06, 3.12, 'G1', 'hat')                # gold tip bead
    sym(-0.22, 0.20, 0.26, 0.28, 2.62, 2.78, 'P3', 'hat')
    sym(-0.16, 0.18, 0.20, 0.22, 2.82, 2.94, 'P3', 'hat')


# ---- clips: fn(frame) -> {bone: (rx, ry, rz) degrees, 'root_loc': (x, y, z) metres} ----
def idle(f):
    ph = TAU * f / 90
    return {'body': (2 * S(ph), 0, 0), 'head': (-3 * S(ph + 0.6), 0, 8 * S(TAU * f / 180)),
            'hat': (3 * S(ph + 1.2), 0, 4 * S(ph)), 'cape': (-4 - 3 * S(ph + 0.8), 0, 0),
            'arm.L': (-8 - 4 * S(ph), 0, 0), 'arm.R': (-4 + 3 * S(ph), 0, 0), 'orb': (0, 0, 45 * S(ph)),
            'root_loc': (0, 0, 0.02 * S(ph))}


def walk(f):   # heavy royal stride: legs +-22, arms counter-swing, body sway, cape lags
    ph = TAU * f / 30; c = math.cos(ph)
    return {'root': (0, 3 * S(ph), 4 * c), 'body': (4, 0, 0), 'head': (-2, 0, -3 * c), 'hat': (4 * abs(S(ph)), -4 * S(ph), 0),
            'leg.L': (-22 * S(ph), 0, 0), 'leg.R': (22 * S(ph), 0, 0),
            'arm.L': (16 * S(ph) - 6, 0, 0), 'arm.R': (-12 * S(ph) - 6, 0, 0),
            'cape': (-10 - 6 * abs(S(ph)), 0, 0), 'orb': (0, 0, 30 * S(ph)),
            'root_loc': (0, 0, 0.04 * abs(S(ph)))}


def cast(f):   # raise the sceptre high, then slam it down into the ground
    if f < 14: a, k = EASE(f / 14), 0
    elif f < 20: a, k = 1 - EASE((f - 14) / 6), EASE((f - 14) / 6)
    else: a, k = 0, 1 - EASE(min((f - 20) / 16, 1))
    return {'arm.R': (-150 * a + 20 * k, 0, 0), 'arm.L': (-60 * a, 0, -10 * a), 'body': (-8 * a + 14 * k, 0, 0),
            'head': (-6 * a + 6 * k, 0, 0), 'cape': (-20 * a, 0, 0), 'orb': (0, 0, 180 * a),
            'leg.L': (-14 * k, 0, 0), 'leg.R': (10 * k, 0, 0), 'root_loc': (0, 0, -0.06 * k)}


CLIPS = {'Idle': (90, idle), 'Walk': (30, walk), 'Cast': (40, cast)}
PREVIEW = dict(target=(0, -0.1, 1.6), ortho=4.0, shots=[('Cast', 13), ('Cast', 22)], loop='Walk', player=9)
