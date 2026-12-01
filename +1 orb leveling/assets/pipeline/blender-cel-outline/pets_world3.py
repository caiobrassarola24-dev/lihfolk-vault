"""pets_world3.py: 10 ocean pets for World 3 (owner 2026-11-30, reference sheets in chat), in the same chibi block-pet
format as pets_world2.py / pets_eggs.py (boxes on bones, 4 tones per hue, black inverted-hull outline, one rigid piece
per bone, no studs), with more surface detail: rounded (chamfered) masses, concentric diamond patterns, gold-set gems,
gold trim, coral, glow.

Studs, pets face -Y, feet on z = 0, "L" = +X. Model names = the pet ids for PetsConfig.
Proposed eggs:  Coral Egg  CoralCrab, TempleTurtle, Nautilus, CoralAxolotl, RoyalSeahorse
                Abyss Egg  LunarJelly, AbyssAngler, CelestialManta, SpectralSerpent, KrakenKing
Usage inside Blender:
    import sys, importlib
    sys.path.append(r"<folder of this file>")
    import blockpet as bp, pets_eggs as pe, pets_world3 as pw3
    importlib.reload(bp); importlib.reload(pe); importlib.reload(pw3)
    result = pw3.build_all()
"""
import math

import blockpet as bp
import pets_eggs as pe

P, mirror, mirror_bones = bp.P, bp.mirror, bp.mirror_bones
INK, WHITE = bp.INK, bp.WHITE
T, D, G, loaf, shade, shard = pe.T, pe.D, pe.G, pe.loaf, pe.shade, pe.shard

GOLD, GOLDL, GOLDD = "#f4b63c", "#ffd877", "#b97a1e"
CYAN, CYANL = "#2fe0f0", "#b8fbff"
EMER = "#1fae6a"
CREAM = "#f3e2bd"


# ------------------------------------------------------------------ helpers
def rbox(bone, t, size, pos, b=0.08, rot=None):
    """rounded block: 3 axis slabs inset 2b on the other axes + a core inset b (a 2-step voxel chamfer).
    Shading by face: sides (x) S, front/back (y) M, top/bottom (z) L."""
    sx, sy, sz = size
    return [P(bone, t["S"], (sx, sy - 2 * b, sz - 2 * b), pos, rot),
            P(bone, t["M"], (sx - 2 * b, sy, sz - 2 * b), pos, rot),
            P(bone, t["L"], (sx - 2 * b, sy - 2 * b, sz), pos, rot),
            P(bone, t["M"], (sx - b, sy - b, sz - b), pos, rot)]


def cyl(bone, col, w, r, pos, axis="X"):
    """round voxel cylinder (5 boxes, corners on the circle) of length w along axis, radius r, one colour"""
    out = []
    for u, v in ((2 * r, 0.9 * r), (1.74 * r, 1.0 * r), (1.42 * r, 1.42 * r), (1.0 * r, 1.74 * r), (0.9 * r, 2 * r)):
        size = (w, u, v) if axis == "X" else ((u, w, v) if axis == "Y" else (u, v, w))
        out.append(P(bone, col, size, pos))
    return out


def ball(bone, t, size, pos):
    """round voxel blob (7 boxes): axis slabs + diagonal fills; faces shaded x S, y M, z L"""
    sx, sy, sz = size
    f = [((1, .62, .62), "S"), ((.62, 1, .62), "M"), ((.62, .62, 1), "L"), ((.9, .9, .62), "M"), ((.9, .62, .9), "S"),
         ((.62, .9, .9), "L"), ((.82, .82, .82), "M")]
    return [P(bone, t[k], (sx * a, sy * b, sz * c), pos) for (a, b, c), k in f]


def sea_eyes(bone, x, z, y, s=0.24, frame="#1b1a2e", iris=CYAN, pupil="#0b4f6a"):
    """ocean house face: dark square frame, cyan iris with a light lower band, dark pupil, two white glints"""
    one = [P(bone, frame, (s + 0.08, 0.04, s * 1.15 + 0.08), (x, y - 0.02, z), outline=False, stud=False),
           P(bone, iris, (s, 0.06, s * 1.15), (x, y - 0.03, z), outline=False, stud=False),
           P(bone, shade(iris, 1.2, 0.55), (s, 0.065, s * 0.24), (x, y - 0.032, z - s * 0.455), outline=False, stud=False),
           P(bone, pupil, (s * 0.5, 0.08, s * 0.62), (x - s * 0.13, y - 0.04, z - s * 0.06), outline=False, stud=False),
           P(bone, WHITE, (s * 0.28, 0.1, s * 0.28), (x + s * 0.14, y - 0.05, z + s * 0.24), outline=False, stud=False),
           P(bone, WHITE, (s * 0.12, 0.1, s * 0.12), (x - s * 0.28, y - 0.05, z - s * 0.32), outline=False, stud=False)]
    return mirror(one, bones=False)


def diamond(bone, cols, s, pos, face="front", step=0.01):
    """concentric diamond decal (the ocean pets' pattern): cols outer -> inner, each smaller and a hair prouder.
    face: front (-Y), back (+Y), top (+Z), side (+X)"""
    out = []
    n = len(cols)
    x, y, z = pos
    for i, c in enumerate(cols):
        k = s * (1 - i / (n + 0.4))
        d = step * i
        if face == "front":
            out.append(D(bone, c, (k, 0.03, k), (x, y - d, z), (0, 45, 0)))
        elif face == "back":
            out.append(D(bone, c, (k, 0.03, k), (x, y + d, z), (0, 45, 0)))
        elif face == "top":
            out.append(D(bone, c, (k, k, 0.03), (x, y, z + d), (0, 0, 45)))
        else:
            out.append(D(bone, c, (0.03, k, k), (x + d, y, z), (45, 0, 0)))
    return out


def gem(bone, col, s, pos, face="front", setting=GOLD):
    """gold-set faceted gem: gold diamond setting, gem diamond, light facet"""
    x, y, z = pos
    hi = shade(col, 1.4, 0.5)
    if face == "front":
        return [P(bone, setting, (s * 1.4, 0.06, s * 1.4), (x, y, z), (0, 45, 0)),
                P(bone, col, (s, 0.1, s), (x, y - 0.03, z), (0, 45, 0), stud=False),
                D(bone, hi, (s * 0.35, 0.03, s * 0.35), (x - s * 0.12, y - 0.085, z + s * 0.12), (0, 45, 0))]
    if face == "top":
        return [P(bone, setting, (s * 1.4, s * 1.4, 0.06), (x, y, z), (0, 0, 45)),
                P(bone, col, (s, s, 0.12), (x, y, z + 0.04), (0, 0, 45), stud=False),
                D(bone, hi, (s * 0.35, s * 0.35, 0.03), (x - s * 0.1, y - s * 0.1, z + 0.105), (0, 0, 45))]
    return [P(bone, setting, (0.06, s * 1.4, s * 1.4), (x, y, z), (45, 0, 0)),
            P(bone, col, (0.1, s, s), (x + 0.03, y, z), (45, 0, 0), stud=False),
            D(bone, hi, (0.03, s * 0.35, s * 0.35), (x + 0.085, y - s * 0.12, z + s * 0.12), (45, 0, 0))]


def swirl(bone, col, pos, face="front", s=0.2):
    """little square spiral (the ocean pets' wave glyph): 5 strokes"""
    x, y, z = pos
    strokes = [(0, 0.5, 1.0, 0.18), (0.41, 0.05, 0.18, 0.9), (0.05, -0.36, 0.9, 0.18), (-0.32, 0.0, 0.18, 0.55),
               (-0.05, 0.14, 0.4, 0.16)]
    out = []
    for u, v, w, h in strokes:
        if face == "front":
            out.append(D(bone, col, (w * s, 0.03, h * s), (x + u * s, y, z + v * s)))
        elif face == "top":
            out.append(D(bone, col, (w * s, h * s, 0.03), (x + u * s, y + v * s, z)))
        else:
            out.append(D(bone, col, (0.03, w * s, h * s), (x, y + u * s, z + v * s)))
    return out


def curl(bone, col, base, d, w, scale=1.0, tip=None):
    """curly tentacle from base, going down then out along d (unit xy) and curling up at the tip"""
    offs = [(0.0, 0.0), (0.05, -0.16), (0.2, -0.3), (0.38, -0.34), (0.53, -0.27), (0.58, -0.13)]
    x, y, z = base
    dx, dy = d
    yaw = math.degrees(math.atan2(dy, dx))
    out = []
    for i, (o, dz) in enumerate(offs):
        ww = w * (1 - 0.1 * i)
        out.append(P(bone, col if (i % 2 == 0 or not tip) else tip, (ww, ww, ww),
                     (x + dx * o * scale, y + dy * o * scale, z + dz * scale), (0, 0, yaw)))
    return out


# ================================================================== Coral Egg
def coral_crab():
    """Coral Crab: red-orange rounded shell in three tiers with an orange rim skirt and gold diamond patterns, three
    coral branches (teal in the middle, pink on the sides), emerald gems on the shell sides, eyes on red stalks, a
    dark navy face with a gold starfish, big red claws with orange pincers and gold square marks, 6 teal/red legs"""
    red, org, navy, teal, pink = T("#e0442e"), T("#f28a2e"), T("#2a2848"), T("#21b8b0"), T("#ff5c9a")
    bones = {"Body": (None, (0, 0.05, 0.6)), "Head": ("Body", (0, -0.5, 0.95)),
             "ArmL": ("Body", (0.5, -0.4, 0.5)), "HandL": ("ArmL", (0.85, -0.85, 0.5)), "Coral": ("Body", (0, 0.1, 1.25))}
    parts = rbox("Body", navy, (1.1, 1.0, 0.36), (0, 0.05, 0.48))
    parts += rbox("Body", org, (1.84, 1.54, 0.12), (0, 0.1, 0.63), b=0.06)
    parts += rbox("Body", red, (1.7, 1.4, 0.36), (0, 0.1, 0.8), b=0.1)
    parts += rbox("Body", red, (1.3, 1.06, 0.2), (0, 0.12, 1.07))
    parts += rbox("Body", red, (0.8, 0.66, 0.1), (0, 0.14, 1.21), b=0.05)
    top = 1.26
    parts += diamond("Body", [GOLD, org["M"], red["D"], GOLDL], 0.5, (0, 0.14, top + 0.005), face="top")
    for x in (-0.48, 0.48):
        parts += diamond("Body", [org["M"], GOLDL, red["D"]], 0.24, (x, 0.12, 1.175), face="top")
    parts += diamond("Body", [org["M"], GOLDL, red["D"]], 0.22, (0, 0.65, 1.175), face="top")
    for x in (-0.55, 0.0, 0.55):                                                     # shell front + back
        parts += diamond("Body", [GOLD, red["M"], GOLDL], 0.24, (x, -0.605, 0.8), face="front")
        parts += diamond("Body", [GOLD, red["M"], GOLDL], 0.24, (x, 0.805, 0.8), face="back")
    def branch(x, y, h, col, arms):
        out = [P("Coral", col["M"], (0.13, 0.13, h), (x, y, top + h / 2 - 0.04)),
               P("Coral", col["L"], (0.13, 0.13, 0.08), (x, y, top + h))]
        for sx, z0, hh in arms:
            out += [P("Coral", col["M"], (0.12, 0.11, 0.11), (x + sx * 0.1, y, top + z0)),
                    P("Coral", col["M"], (0.11, 0.11, hh), (x + sx * 0.2, y, top + z0 + hh / 2)),
                    P("Coral", col["L"], (0.11, 0.11, 0.07), (x + sx * 0.2, y, top + z0 + hh + 0.03))]
        return out
    parts += branch(0, 0.24, 0.58, teal, ((1, 0.26, 0.22), (-1, 0.34, 0.18), (1, 0.44, 0.1)))
    parts += branch(0.42, 0.2, 0.38, pink, ((1, 0.18, 0.16), (-1, 0.24, 0.12)))
    parts += branch(-0.42, 0.2, 0.38, pink, ((-1, 0.18, 0.16), (1, 0.24, 0.12)))
    # eyes on stalks
    side = [P("Head", red["S"], (0.09, 0.09, 0.28), (0.22, -0.52, 1.0)),
            P("Head", red["M"], (0.32, 0.22, 0.32), (0.22, -0.56, 1.24)),
            P("Head", red["L"], (0.26, 0.18, 0.05), (0.22, -0.56, 1.42))]
    parts += mirror(side)
    parts += sea_eyes("Head", 0.22, 1.24, -0.67, s=0.19, frame="#6a1420")
    # face: mouth line + starfish
    parts += [D("Body", "#14132a", (0.3, 0.03, 0.03), (0, -0.455, 0.56)),
              D("Body", GOLD, (0.11, 0.03, 0.11), (0, -0.46, 0.43), (0, 45, 0))]
    for sx, sz in ((0, 0.11), (0.1, 0.035), (0.065, -0.085), (-0.065, -0.085), (-0.1, 0.035)):
        parts.append(D("Body", GOLDL if sz > 0.05 else GOLD, (0.07, 0.03, 0.07), (sx, -0.465, 0.43 + sz)))
    # claws
    arm = rbox("HandL", red, (0.46, 0.46, 0.44), (0.88, -1.0, 0.52))
    arm += [P("ArmL", red["S"], (0.2, 0.44, 0.18), (0.66, -0.62, 0.5), (0, 0, -30)),
            P("HandL", org["L"], (0.15, 0.34, 0.15), (0.97, -1.36, 0.62), (0, 0, 10)),
            P("HandL", GOLDL, (0.11, 0.13, 0.11), (0.95, -1.52, 0.58)),
            P("HandL", org["M"], (0.14, 0.3, 0.13), (0.8, -1.32, 0.42), (0, 0, -10)),
            P("HandL", GOLD, (0.1, 0.1, 0.09), (0.82, -1.46, 0.45))]
    arm += diamond("HandL", [GOLD, red["M"], GOLDL], 0.26, (0.88, -1.235, 0.52), face="front")
    arm += diamond("HandL", [GOLD, red["M"], GOLDL], 0.26, (1.115, -1.0, 0.52), face="side")
    for nm, y in (("LegFL", -0.25), ("LegML", 0.1), ("LegBL", 0.45)):
        bones[nm] = ("Body", (0.55, y, 0.5))
        arm += [P(nm, teal["M"], (0.38, 0.15, 0.16), (0.82, y, 0.52), (0, -25, 0)),
                P(nm, teal["S"], (0.15, 0.15, 0.2), (1.0, y, 0.38)),
                P(nm, red["M"], (0.15, 0.15, 0.24), (1.04, y, 0.18)),
                P(nm, red["D"], (0.11, 0.11, 0.08), (1.06, y, 0.04))]
    arm += gem("Body", EMER, 0.14, (0.655, 0.12, 1.07), face="side")
    arm += diamond("Body", [GOLD, red["M"], GOLDL, org["M"]], 0.3, (0.855, 0.1, 0.8), face="side")
    parts += mirror(arm)
    return mirror_bones(bones), parts


def temple_turtle():
    """Temple Turtle: dark jade shell in three tiers with teal wave swirls, a gold rim band with square buckles,
    a gold sun emblem with a cyan gem on top, a little gold temple arch with pillars and moss on the back, pink
    coral clusters, jade head with cyan eyes and a gold beak, flippers with gold spirals and cream edges"""
    jade, shell, cream, moss, coral = T("#3fbf8f"), T("#14614f"), T("#f0dfae"), T("#7aa83a"), T("#f0646e")
    wave = "#2fd6c8"
    bones = {"Body": (None, (0, 0.1, 0.5)), "Head": ("Body", (0, -0.75, 0.52)),
             "FinFL": ("Body", (0.6, -0.45, 0.35)), "FinBL": ("Body", (0.55, 0.65, 0.3)), "Temple": ("Body", (0, 0.3, 1.15))}
    parts = rbox("Body", cream, (1.3, 1.5, 0.2), (0, 0.1, 0.3))
    parts += rbox("Body", shell, (1.76, 1.86, 0.42), (0, 0.1, 0.6), b=0.1)
    parts += rbox("Body", shell, (1.36, 1.44, 0.24), (0, 0.1, 0.93))
    parts += rbox("Body", shell, (0.86, 0.92, 0.12), (0, 0.1, 1.11), b=0.05)
    top = 1.17
    parts += rbox("Body", T(GOLD), (1.88, 1.98, 0.1), (0, 0.1, 0.42), b=0.05)
    for bx, by in ((0, -0.9), (0, 1.1), (0.95, 0.1), (-0.95, 0.1)):
        parts += [P("Body", GOLDL, (0.22, 0.22, 0.2), (bx, by, 0.44)), D("Body", GOLDD, (0.12, 0.12, 0.03), (bx, by, 0.545))]
    for x in (-0.45, 0.45):                                                          # swirls on the tiers
        parts += swirl("Body", wave, (x, -0.835, 0.64), "front", 0.22)
        parts += swirl("Body", wave, (x, 1.035, 0.64), "front", 0.22)
    parts += swirl("Body", wave, (0, -0.835, 0.64), "front", 0.18)
    for x in (-0.3, 0.3):
        parts += swirl("Body", wave, (x, -0.625, 0.93), "front", 0.16)
    side = swirl("Body", wave, (0.885, -0.35, 0.62), "side", 0.22) + swirl("Body", wave, (0.885, 0.5, 0.62), "side", 0.22)
    side += swirl("Body", wave, (0.685, 0.1, 0.93), "side", 0.16)
    for y in (-0.55, 0.75):                                                          # plate seams
        parts.append(D("Body", shell["D"], (1.2, 0.04, 0.03), (0, y, 1.06)))
    parts += diamond("Body", [GOLDD, GOLD, shell["M"], GOLDL], 0.56, (0, 0.1, top + 0.005), face="top")
    for i in range(8):
        a = math.radians(i * 45)
        parts.append(D("Body", GOLD, (0.07, 0.07, 0.03), (math.cos(a) * 0.36, math.sin(a) * 0.36 + 0.1, top + 0.005)))
    parts += gem("Body", CYAN, 0.11, (0, 0.1, top + 0.04), face="top")
    # temple ruin on the back
    tz = top + 0.03
    parts += [P("Temple", moss["M"], (0.66, 0.32, 0.06), (0.05, 0.42, tz)),
              P("Temple", cream["S"], (0.12, 0.12, 0.44), (-0.14, 0.46, tz + 0.25)),
              P("Temple", cream["S"], (0.12, 0.12, 0.44), (0.24, 0.46, tz + 0.25)),
              D("Temple", moss["L"], (0.13, 0.13, 0.08), (-0.14, 0.46, tz + 0.08)),
              P("Temple", GOLD, (0.54, 0.16, 0.1), (0.05, 0.46, tz + 0.52)),
              P("Temple", GOLDL, (0.32, 0.14, 0.08), (0.05, 0.46, tz + 0.61)),
              P("Temple", GOLD, (0.12, 0.18, 0.1), (0.05, 0.46, tz + 0.69))]
    parts += gem("Temple", CYAN, 0.08, (0.05, 0.36, tz + 0.69), face="front")
    parts += [P("Temple", cream["M"], (0.1, 0.1, 0.24), (-0.34, 0.56, tz + 0.12)),
              P("Temple", GOLD, (0.14, 0.14, 0.05), (-0.34, 0.56, tz + 0.26)),
              P("Temple", cream["M"], (0.1, 0.1, 0.16), (0.42, 0.6, tz + 0.08)),
              P("Temple", moss["L"], (0.14, 0.1, 0.05), (0.32, 0.36, tz + 0.05)),
              P("Temple", moss["S"], (0.1, 0.12, 0.06), (-0.22, 0.32, tz + 0.04))]
    for cx, cy, cz in ((0.62, 0.0, 0.98), (0.72, 0.24, 0.88), (0.56, 0.3, 1.06)):    # coral clusters
        parts += [P("Body", coral["M"], (0.17, 0.17, 0.17), (cx, cy, cz)), D("Body", coral["D"], (0.07, 0.03, 0.07), (cx, cy - 0.09, cz))]
    # head
    parts += rbox("Head", jade, (0.64, 0.56, 0.5), (0, -1.0, 0.58))
    parts += [P("Head", GOLD, (0.18, 0.12, 0.12), (0, -1.3, 0.48)), P("Head", GOLDD, (0.1, 0.08, 0.06), (0, -1.32, 0.4)),
              P("Head", jade["S"], (0.38, 0.34, 0.24), (0, -0.72, 0.48))]
    parts += sea_eyes("Head", 0.15, 0.64, -1.28, s=0.2, frame="#0c3a2e")
    for nm, y, ln, ang in (("FinFL", -0.45, 0.8, -30), ("FinBL", 0.68, 0.48, 25)):
        x0 = 0.6 if nm == "FinFL" else 0.55
        c = (x0 + ln / 2, y)
        side += [P(nm, jade["M"], (ln, 0.38, 0.1), (c[0], c[1], 0.24), (0, 0, ang)),
                 P(nm, cream["M"], (ln + 0.05, 0.42, 0.05), (c[0], c[1], 0.17), (0, 0, ang)),
                 P(nm, jade["L"], (ln - 0.14, 0.26, 0.04), (c[0], c[1], 0.3), (0, 0, ang))]
        if nm == "FinFL":
            side += [D(nm, GOLD, (0.26, 0.05, 0.03), (c[0], c[1] + 0.08, 0.33), (0, 0, ang)),
                     D(nm, GOLD, (0.05, 0.16, 0.03), (c[0] + 0.11, c[1], 0.33), (0, 0, ang)),
                     D(nm, GOLD, (0.18, 0.05, 0.03), (c[0], c[1] - 0.08, 0.33), (0, 0, ang)),
                     D(nm, GOLD, (0.05, 0.1, 0.03), (c[0] - 0.07, c[1] - 0.02, 0.33), (0, 0, ang))]
    parts += mirror(side)
    return mirror_bones(bones), parts


def nautilus():
    """Nautilus: big round coiled shell (stepped relief rings: orange, cream, navy, a gold centre with an emerald) on
    both sides, orange / navy bands over the top with a diamond panel and three cream knobs on the ridge, a mint
    face peeking out of the opening with cyan eyes and four tentacles, two cream fins with a navy diamond"""
    navy, cream, org, mint = T("#2c2f78"), T("#f3dfb0"), T("#e08c2c"), T("#6fe0b8")
    bones = {"Body": (None, (0, 0.15, 0.75)), "Head": ("Body", (0, -0.5, 0.5)), "FinL": ("Body", (0.45, -0.45, 0.45))}
    r, cz, cy = 0.76, 0.82, 0.18
    parts = cyl("Body", cream["M"], 1.0, r, (0, cy, cz))
    for x, col in ((-0.4, org["M"]), (-0.22, navy["M"]), (0.22, navy["M"]), (0.4, org["M"])):  # painted bands
        parts += [D("Body", col, (0.11, 2 * r * 0.55, 0.03), (x, cy, cz + r + 0.012)),
                  D("Body", col, (0.11, 2 * r * 0.55, 0.03), (x, cy, cz - r - 0.012)),
                  D("Body", col, (0.11, 0.03, 2 * r * 0.55), (x, cy - r - 0.012, cz)),
                  D("Body", col, (0.11, 0.03, 2 * r * 0.55), (x, cy + r + 0.012, cz)),
                  ]
        for sy in (1, -1):
            for sz in (1, -1):
                parts += [D("Body", col, (0.11, 0.31 * r, 0.03), (x, cy + sy * 0.705 * r, cz + sz * (0.86 * r + 0.012))),
                          D("Body", col, (0.11, 0.03, 0.31 * r), (x, cy + sy * (0.86 * r + 0.012), cz + sz * 0.705 * r))]
    for y in (cy - 0.3, cy + 0.3):                                                          # small diamonds between bands
        for x in (-0.11, 0.11):
            parts += diamond("Body", [org["M"], navy["M"]], 0.1, (x, y, cz + r + 0.012), face="top")
    parts += diamond("Body", [navy["M"], cream["L"], org["M"], cream["L"]], 0.3, (0, cy - 0.1, cz + r + 0.04), face="top")
    for y in (cy - 0.35, cy + 0.0, cy + 0.35):                                            # ridge knobs
        parts += [P("Body", cream["L"], (0.16, 0.16, 0.16), (0, y, cz + r + 0.1)),
                  D("Body", navy["M"], (0.07, 0.03, 0.07), (0, y - 0.085, cz + r + 0.1))]
    side = []
    for i, (rr, col) in enumerate(((0.68, org["M"]), (0.56, cream["L"]), (0.45, navy["M"]), (0.35, org["L"]),
                                    (0.25, GOLD), (0.16, GOLDL))):
        side += cyl("Body", col, 0.05, rr, (0.5 + 0.045 * (i + 0.5), cy + 0.03 * i, cz - 0.02 * i))
    for k in range(10):                                                                     # spiral dots
        a = k * 0.62
        rr = 0.6 - 0.035 * k
        side.append(D("Body", navy["D"], (0.03, 0.07, 0.07), (0.53, cy + rr * math.cos(a), cz + rr * math.sin(a))))
    side += gem("Body", EMER, 0.13, (0.79, cy + 0.15, cz - 0.1), face="side")
    side += [P("FinL", cream["M"], (0.5, 0.34, 0.08), (0.7, -0.45, 0.4), (0, -20, -25)),
             P("FinL", org["M"], (0.54, 0.38, 0.04), (0.7, -0.45, 0.35), (0, -20, -25)),
             D("FinL", navy["M"], (0.18, 0.18, 0.03), (0.72, -0.45, 0.455), (0, -20, 20)),
             D("FinL", cream["L"], (0.09, 0.09, 0.03), (0.72, -0.45, 0.47), (0, -20, 20))]
    parts += mirror(side)
    # opening lip, face, tentacles
    parts += [P("Body", org["M"], (0.96, 0.14, 0.18), (0, -0.56, 1.14)), P("Body", cream["L"], (0.84, 0.1, 0.06), (0, -0.57, 1.25)),
              P("Body", navy["S"], (0.9, 0.08, 0.05), (0, -0.63, 1.11))]
    parts += rbox("Head", mint, (0.66, 0.4, 0.5), (0, -0.56, 0.62))
    parts += sea_eyes("Head", 0.15, 0.68, -0.76, s=0.18, frame="#14403a")
    parts += [D("Head", "#2a8a6a", (0.12, 0.03, 0.03), (0, -0.765, 0.47))]
    for i, x in enumerate((-0.22, -0.075, 0.075, 0.22)):
        parts += [P("Head", mint["M"], (0.11, 0.12, 0.2), (x, -0.64, 0.3)),
                  P("Head", mint["S"], (0.11, 0.12, 0.11), (x, -0.7 - 0.03 * (i % 2), 0.15))]
    return mirror_bones(bones), parts


def coral_axolotl():
    """Coral Axolotl: cream head with a cyan gem in a gold setting, three branching coral gills per side, a pale
    blue body with cream / turquoise diamond scales, gold collar and waist bands, a big teal crystal tail fin with a
    salmon ridge, orange toes"""
    cream, blue, teal, coral, toe = T("#f6e6cf"), T("#9fdcec"), T("#2ec4b0"), T("#f0646e"), T("#f07a4a")
    bones = {"Body": (None, (0, 0.2, 0.45)), "Head": ("Body", (0, -0.35, 0.55)), "GillL": ("Head", (0.4, -0.6, 0.75)),
             "Tail1": ("Body", (0, 0.75, 0.45)), "Tail2": ("Tail1", (0, 1.15, 0.5))}
    parts = rbox("Body", blue, (0.8, 1.1, 0.48), (0, 0.25, 0.45))
    parts += rbox("Body", cream, (0.84, 1.0, 0.14), (0, 0.22, 0.73), b=0.05)
    for y in (-0.05, 0.25, 0.55):
        parts += diamond("Body", [teal["L"], cream["L"], teal["M"]], 0.3, (0, y, 0.805), face="top")
    side = [D("Body", teal["L"], (0.03, 0.14, 0.14), (0.405, 0.25, 0.45), (45, 0, 0)),
            D("Body", cream["L"], (0.03, 0.08, 0.08), (0.415, 0.25, 0.45), (45, 0, 0))]
    parts += [P("Body", GOLD, (0.88, 0.12, 0.62), (0, -0.25, 0.5)), P("Body", GOLD, (0.88, 0.12, 0.62), (0, 0.74, 0.5)),
              D("Body", GOLDL, (0.6, 0.13, 0.04), (0, -0.25, 0.8)), D("Body", GOLDL, (0.6, 0.13, 0.04), (0, 0.74, 0.8))]
    parts += rbox("Head", cream, (0.9, 0.64, 0.62), (0, -0.62, 0.62))
    parts += [P("Head", cream["S"], (0.6, 0.1, 0.1), (0, -0.95, 0.42)), D("Head", "#c8a08a", (0.3, 0.03, 0.03), (0, -0.955, 0.48)),
              P("Head", GOLD, (0.32, 0.12, 0.12), (0, -0.88, 0.97))]
    parts += gem("Head", CYAN, 0.14, (0, -0.95, 0.98), face="front")
    parts += sea_eyes("Head", 0.2, 0.64, -0.94, s=0.21, frame="#14303a")
    for k, (z, ang, ln) in enumerate(((0.9, 35, 0.44), (0.72, 5, 0.48), (0.54, -25, 0.4))):
        x0, ca, sa = 0.44, math.cos(math.radians(ang)), math.sin(math.radians(ang))
        side += [P("GillL", coral["M"], (ln, 0.13, 0.13), (x0 + ln / 2 * ca, -0.6, z + ln / 2 * sa), (0, -ang, 0)),
                 P("GillL", coral["L"], (0.15, 0.15, 0.15), (x0 + ln * ca, -0.6, z + ln * sa)),
                 P("GillL", coral["M"], (0.11, 0.11, 0.16), (x0 + ln * 0.55 * ca, -0.6, z + ln * 0.55 * sa + 0.12)),
                 P("GillL", coral["L"], (0.11, 0.11, 0.07), (x0 + ln * 0.55 * ca, -0.6, z + ln * 0.55 * sa + 0.22))]
    side += [P("GillL", GOLD, (0.08, 0.22, 0.22), (0.46, -0.66, 0.72))]
    for nm, y in (("LegFL", -0.15), ("LegBL", 0.6)):
        bones[nm] = ("Body", (0.36, y, 0.3))
        side += [P(nm, blue["S"], (0.18, 0.2, 0.26), (0.43, y, 0.16)), P(nm, cream["M"], (0.2, 0.24, 0.06), (0.43, y - 0.02, 0.03))]
        side += [P(nm, toe["M"], (0.05, 0.08, 0.06), (0.37 + 0.06 * i, y - 0.15, 0.03), stud=False) for i in range(3)]
    parts += mirror(side)
    parts += [P("Tail1", blue["M"], (0.44, 0.42, 0.34), (0, 0.92, 0.5)),
              P("Tail1", coral["L"], (0.1, 0.9, 0.08), (0, 1.25, 0.72), (12, 0, 0)),
              P("Tail2", teal["M"], (0.1, 0.64, 0.64), (0, 1.38, 0.66), (45, 0, 0)),
              P("Tail2", teal["L"], (0.12, 0.5, 0.5), (0, 1.34, 0.7), (45, 0, 0)),
              P("Tail2", teal["S"], (0.08, 0.52, 0.36), (0, 1.5, 0.48), (20, 0, 0)),
              D("Tail2", "#c8fff5", (0.13, 0.2, 0.2), (0, 1.3, 0.76), (45, 0, 0))]
    return mirror_bones(bones), parts


def royal_seahorse():
    """Royal Seahorse: S-shaped teal body with a gold maze pattern, cream segmented belly, a coiled tail with a gold
    swirl, ruby crest fins down the back, a light blue fin, white ear fins, a salmon snout, a gold crown with
    emeralds and a gold chest plate with an emerald (floats)"""
    teal, cream, ruby, ice, snout = T("#1fb0a0"), T("#f0dcb4"), T("#e02a4e"), T("#8fe8f8"), T("#f08a7a")
    bones = {"Body": (None, (0, 0.05, 0.8)), "Head": ("Body", (0, 0.0, 1.45)), "Tail1": ("Body", (0, 0.2, 0.4)),
             "FinL": ("Body", (0.25, 0.25, 0.95))}
    parts = rbox("Tail1", teal, (0.38, 0.5, 0.5), (0, 0.28, 0.26))                                # tail coil
    for sg in (1, -1):
        for i, (rr, col) in enumerate(((0.42, GOLD), (0.3, teal["M"]), (0.2, GOLD), (0.1, teal["L"]))):
            parts.append(D("Tail1", col, (0.03, rr, rr), (sg * (0.195 + 0.008 * i), 0.28, 0.26), (45, 0, 0)))
    parts += [P("Tail1", cream["M"], (0.3, 0.08, 0.36), (0, 0.0, 0.3))]
    parts += rbox("Body", teal, (0.5, 0.48, 0.34), (0, 0.12, 0.6))
    parts += rbox("Body", teal, (0.62, 0.6, 0.56), (0, -0.02, 0.98))
    parts += [P("Body", cream["M"], (0.44, 0.06, 0.52), (0, -0.33, 0.96)), P("Body", cream["M"], (0.34, 0.06, 0.28), (0, -0.14, 0.6))]
    for z in (0.78, 0.92, 1.06):
        parts.append(D("Body", cream["D"], (0.44, 0.03, 0.03), (0, -0.365, z)))
    parts += [P("Body", GOLD, (0.36, 0.1, 0.24), (0, -0.36, 1.16))]
    parts += gem("Body", EMER, 0.12, (0, -0.42, 1.16), face="front")
    parts += rbox("Body", teal, (0.44, 0.42, 0.26), (0, 0.1, 1.33))                               # neck
    parts += rbox("Head", teal, (0.58, 0.58, 0.48), (0, -0.04, 1.66))
    parts += [P("Head", snout["M"], (0.26, 0.34, 0.2), (0, -0.44, 1.58)),
              D("Head", "#a04a44", (0.04, 0.03, 0.05), (0.05, -0.615, 1.6)), D("Head", "#a04a44", (0.04, 0.03, 0.05), (-0.05, -0.615, 1.6))]
    parts += diamond("Head", [GOLD, teal["M"], GOLDL], 0.16, (0, -0.335, 1.84), face="front")
    parts += [P("Head", GOLD, (0.46, 0.42, 0.1), (0, -0.04, 1.94))]
    for x in (-0.16, 0.0, 0.16):
        h = 0.22 if x == 0 else 0.15
        parts.append(P("Head", GOLD, (0.12, 0.12, h), (x, -0.12, 1.99 + h / 2)))
        parts += gem("Head", EMER, 0.05, (x, -0.185, 2.0 + h / 2), face="front")
    parts += sea_eyes("Head", 0.15, 1.68, -0.33, s=0.17, frame="#0d2a4a", iris="#2a7af0", pupil="#0a1a50")
    for i, (y, z) in enumerate(((0.42, 0.3), (0.38, 0.58), (0.32, 0.86), (0.33, 1.12), (0.32, 1.38), (0.28, 1.66))):
        parts.append(P("Head" if z > 1.4 else ("Tail1" if z < 0.4 else "Body"), ruby["M"] if i % 2 else ruby["L"],
                       (0.2, 0.2, 0.2), (0, y + 0.02, z), (45, 0, 0)))
    side = [P("Head", "#f4f0ec", (0.12, 0.16, 0.2), (0.34, 0.04, 1.62), (0, 25, 0)),
            P("Head", "#d8d0cc", (0.08, 0.12, 0.12), (0.42, 0.06, 1.58), (0, 25, 0)),
            P("FinL", ice["M"], (0.08, 0.32, 0.38), (0.34, 0.24, 0.98), (0, 0, -25)),
            P("FinL", ice["L"], (0.06, 0.22, 0.26), (0.44, 0.32, 1.04), (0, 0, -35)),
            D("FinL", "#2fd6e8", (0.09, 0.03, 0.32), (0.35, 0.08, 0.98), (0, 0, -25))]
    for z, y in ((0.8, -0.05), (1.0, 0.1), (1.18, -0.1)):                                       # gold maze on the sides
        side += [D("Body", GOLD, (0.03, 0.26, 0.05), (0.315, y, z)), D("Body", GOLD, (0.03, 0.05, 0.14), (0.315, y + 0.13, z + 0.05))]
    side += [D("Head", GOLD, (0.03, 0.22, 0.05), (0.295, 0.0, 1.5)), D("Head", GOLD, (0.03, 0.05, 0.14), (0.295, 0.11, 1.55))]
    parts += mirror(side)
    return mirror_bones(bones), parts


# ================================================================== Abyss Egg
def lunar_jelly():
    """Lunar Jelly: violet bell in three rounded tiers with gold corner brackets and a gold cross on top, a gold
    crescent moon on the front, cyan crescents and gold stars on the sides, a glowing lavender skirt with the face,
    cyan eyes, six curly tentacles, two blue ribbon arms with gold edges and cyan swirls (floats)"""
    vio, lav, rib = T("#7a2fc8"), T("#c58bf0"), T("#4aa8e8")
    bones = {"Body": (None, (0, 0, 0.9)), "Head": ("Body", (0, 0, 0.75)), "RibbonL": ("Body", (0.5, 0, 0.75))}
    parts = rbox("Head", lav, (1.0, 1.0, 0.32), (0, 0, 0.74))
    parts += [G("Head", "#e7c8ff", (0.7, 0.7, 0.06), (0, 0, 0.56), outline=False),
              G("Head", CYANL, (0.32, 0.32, 0.07), (0, 0, 0.555), (0, 0, 45), outline=False)]
    parts += sea_eyes("Head", 0.18, 0.76, -0.5, s=0.2, frame="#3a1a6a")
    parts += [D("Head", "#5a2a8a", (0.1, 0.03, 0.04), (0, -0.505, 0.62))]
    parts += rbox("Body", vio, (1.5, 1.5, 0.42), (0, 0, 1.08), b=0.1)
    parts += rbox("Body", vio, (1.06, 1.06, 0.3), (0, 0, 1.44))
    parts += rbox("Body", vio, (0.6, 0.6, 0.16), (0, 0, 1.67), b=0.05)
    parts += [P("Body", GOLD, (0.07, 0.07, 0.26), (0, 0, 1.86)), P("Body", GOLD, (0.22, 0.07, 0.07), (0, 0, 1.9)),
              P("Body", GOLDL, (0.1, 0.1, 0.1), (0, 0, 1.99))]
    for sx in (1, -1):
        for sy in (1, -1):
            parts += [P("Body", GOLD, (0.18, 0.18, 0.32), (sx * 0.68, sy * 0.68, 1.04)),
                      P("Body", GOLDL, (0.12, 0.12, 0.05), (sx * 0.68, sy * 0.68, 1.22))]
    fy = -0.755
    for dx, dz in ((-0.09, 0.07), (-0.11, -0.02), (-0.09, -0.11), (-0.02, -0.16), (0.06, -0.15), (-0.02, 0.13), (0.06, 0.14)):
        parts.append(P("Body", GOLD, (0.09, 0.06, 0.09), (dx, fy, 1.1 + dz)))
    for x in (-0.38, 0.38):
        parts += [D("Body", GOLD, (0.12, 0.03, 0.03), (x, fy, 1.12)), D("Body", GOLD, (0.03, 0.03, 0.12), (x, fy, 1.12))]
    parts += [D("Body", GOLD, (0.1, 0.03, 0.03), (0, -0.535, 1.46)), D("Body", GOLD, (0.03, 0.03, 0.1), (0, -0.535, 1.46))]
    side = []
    for y in (-0.3, 0.3):
        side += [D("Body", CYAN, (0.03, 0.05, 0.16), (0.755, y - 0.04, 1.08)), D("Body", CYAN, (0.03, 0.06, 0.05), (0.755, y + 0.01, 1.17)),
                 D("Body", CYAN, (0.03, 0.06, 0.05), (0.755, y + 0.01, 0.99))]
    side += [D("Body", GOLD, (0.03, 0.12, 0.03), (0.535, 0, 1.44)), D("Body", GOLD, (0.03, 0.03, 0.12), (0.535, 0, 1.44))]
    side += [P("RibbonL", rib["M"], (0.42, 0.14, 0.18), (0.68, 0.0, 0.72), (0, 15, 0)),
             P("RibbonL", rib["L"], (0.34, 0.14, 0.18), (0.98, 0.02, 0.62), (0, -25, 0)),
             P("RibbonL", GOLD, (0.36, 0.15, 0.05), (0.99, 0.02, 0.51), (0, -25, 0)),
             D("RibbonL", CYANL, (0.12, 0.15, 0.05), (0.68, 0.0, 0.75), (0, 15, 0)),
             D("RibbonL", CYANL, (0.08, 0.15, 0.08), (0.96, 0.02, 0.65), (0, -25, 0))]
    parts += mirror(side)
    for i in range(6):
        a = math.radians(i * 60 + 30)
        x, y = math.cos(a) * 0.3, math.sin(a) * 0.3
        nm = "Ten%d" % i
        bones[nm] = ("Head", (x, y, 0.58))
        parts += curl(nm, lav["M"], (x, y, 0.5), (math.cos(a), math.sin(a)), 0.17, scale=0.75, tip=lav["L"])
    return mirror_bones(bones), parts


def abyss_angler():
    """Abyss Angler: round navy fish with glowing cyan dots and a cyan diamond on each side, angry pink eyes under
    heavy brows, a huge mouth (magenta inside, cream fangs top and bottom), a purple spiked crest, teal side and
    tail fins, stubby purple feet, a gold lure stalk with a glowing cyan bulb"""
    navy, pur, teal = T("#232a78"), T("#8a2fd0"), T("#22c0b0")
    bones = {"Body": (None, (0, 0.1, 0.75)), "Jaw": ("Body", (0, -0.45, 0.45)), "Lure": ("Body", (0, -0.1, 1.35)),
             "FinL": ("Body", (0.62, 0.1, 0.75)), "Tail1": ("Body", (0, 0.7, 0.8))}
    parts = ball("Body", navy, (1.32, 1.26, 1.16), (0, 0.1, 0.8))
    fy = 0.1 - 0.63
    parts += [P("Body", "#4a0c30", (0.8, 0.06, 0.5), (0, fy - 0.01, 0.68)),
              G("Body", "#c0206a", (0.64, 0.05, 0.32), (0, fy - 0.03, 0.68), outline=False),
              P("Body", navy["M"], (0.86, 0.1, 0.1), (0, fy - 0.02, 0.95))]
    for x in (-0.3, -0.1, 0.1, 0.3):
        parts.append(P("Body", CREAM, (0.15, 0.08, 0.15), (x, fy - 0.05, 0.88), (0, 45, 0)))
    parts += [P("Jaw", navy["S"], (1.04, 0.5, 0.18), (0, -0.3, 0.33)), P("Jaw", navy["M"], (0.86, 0.1, 0.1), (0, fy - 0.02, 0.42))]
    for x in (-0.2, 0.0, 0.2):
        parts.append(P("Jaw", CREAM, (0.15, 0.08, 0.15), (x, fy - 0.05, 0.48), (0, 45, 0)))
    side = [P("Body", navy["D"], (0.34, 0.1, 0.12), (0.24, fy - 0.03, 1.2), (0, 18, 0)),
            P("Body", "#2a0a3a", (0.24, 0.04, 0.2), (0.24, fy - 0.01, 1.06), outline=False),
            G("Body", "#ff3fa8", (0.17, 0.05, 0.12), (0.24, fy - 0.03, 1.05), outline=False),
            G("Body", "#ffd0ec", (0.06, 0.06, 0.05), (0.2, fy - 0.05, 1.07), outline=False)]
    for y, z in ((-0.22, 0.52), (0.02, 0.48), (0.26, 0.5), (0.42, 0.62), (-0.2, 1.1), (0.1, 1.12), (0.4, 1.04)):
        side.append(G("Body", CYAN, (0.03, 0.07, 0.07), (0.655, y, z), outline=False))
    side += [G("Body", CYAN, (0.03, 0.34, 0.34), (0.652, 0.12, 0.84), (45, 0, 0), outline=False),
             D("Body", navy["M"], (0.03, 0.22, 0.22), (0.662, 0.12, 0.84), (45, 0, 0)),
             G("Body", CYANL, (0.03, 0.1, 0.1), (0.672, 0.12, 0.84), (45, 0, 0), outline=False)]
    for k, ang in enumerate((-35, 0, 35)):
        side.append(P("FinL", teal["M"] if k != 1 else teal["L"], (0.36, 0.08, 0.12), (0.8, 0.1, 0.75), (0, ang, 0)))
    for nm, y in (("LegFL", -0.15), ("LegBL", 0.4)):
        bones[nm] = ("Body", (0.32, y, 0.3))
        side += [P(nm, pur["M"], (0.3, 0.32, 0.26), (0.34, y, 0.13)), D(nm, pur["L"], (0.14, 0.03, 0.12), (0.34, y - 0.175, 0.13))]
    parts += mirror(side)
    for y, h in ((-0.2, 0.3), (0.05, 0.42), (0.3, 0.36), (0.55, 0.26)):
        parts += [P("Body", pur["M"], (0.12, 0.2, h), (0, y, 1.35 + h / 2), (20, 0, 0)),
                  P("Body", pur["L"], (0.1, 0.12, 0.08), (0, y + 0.05, 1.35 + h), (20, 0, 0))]
    parts += [P("Tail1", teal["S"], (0.12, 0.28, 0.42), (0, 0.85, 0.82)),
              P("Tail1", teal["M"], (0.1, 0.3, 0.2), (0, 0.98, 1.02), (-30, 0, 0)),
              P("Tail1", teal["M"], (0.1, 0.3, 0.2), (0, 0.98, 0.62), (30, 0, 0))]
    for i, (y, z) in enumerate(((-0.12, 1.42), (-0.2, 1.62), (-0.34, 1.76), (-0.52, 1.8), (-0.68, 1.72))):
        parts.append(P("Lure", GOLD if i % 2 else GOLDL, (0.1, 0.16, 0.12), (0, y, z)))
    parts += [G("Lure", CYAN, (0.3, 0.3, 0.3), (0, -0.74, 1.5)),
              G("Lure", CYANL, (0.18, 0.32, 0.18), (0, -0.74, 1.5), outline=False),
              G("Lure", CYANL, (0.32, 0.18, 0.18), (0, -0.74, 1.5), outline=False),
              G("Lure", WHITE, (0.1, 0.34, 0.1), (0, -0.74, 1.54), outline=False)]
    return mirror_bones(bones), parts


def celestial_manta():
    """Celestial Manta: night-blue manta whose wings fade to bright blue and cyan at the edges, a gold star emblem in
    a gold ring, cyan constellation lines and gold rune corners, gold-trimmed horn fins curling forward, cyan eyes,
    cream belly, a long striped tail with a cyan fork (flies)"""
    navy, blue, cyan, cream = T("#1f2468"), T("#2a64d8"), T("#2fd0f0"), T("#efdcb4")
    bones = {"Body": (None, (0, 0.1, 0.7)), "WingL": ("Body", (0.38, 0.1, 0.72)), "Tail1": ("Body", (0, 0.75, 0.68)),
             "Tail2": ("Tail1", (0, 1.25, 0.7))}
    parts = rbox("Body", navy, (0.8, 1.24, 0.36), (0, 0.1, 0.72))
    parts += [P("Body", cream["M"], (0.68, 1.04, 0.14), (0, 0.05, 0.52))]
    parts += rbox("Body", navy, (0.5, 0.64, 0.14), (0, 0.12, 0.95), b=0.05)
    parts += [P("Body", GOLD, (0.44, 0.44, 0.05), (0, 0.1, 1.03), (0, 0, 45)), D("Body", navy["M"], (0.34, 0.34, 0.03), (0, 0.1, 1.05), (0, 0, 45))]
    parts += [P("Body", GOLD, (0.3, 0.08, 0.06), (0, 0.1, 1.07)), P("Body", GOLD, (0.08, 0.3, 0.06), (0, 0.1, 1.07)),
              P("Body", GOLDL, (0.12, 0.12, 0.08), (0, 0.1, 1.08), (0, 0, 45))]
    for y in (0.5, 0.64):
        parts += diamond("Body", [GOLD, GOLDL], 0.1, (0, y, 0.905), face="top")
    parts += [P("Body", navy["S"], (0.74, 0.12, 0.3), (0, -0.54, 0.7)), P("Body", cream["L"], (0.5, 0.1, 0.1), (0, -0.57, 0.55))]
    parts += sea_eyes("Body", 0.2, 0.73, -0.6, s=0.17, frame="#0b0f38")
    wing = []
    slabs = [(0.38, 0.62, 1.12, navy["M"], 0.16), (0.62, 0.86, 0.92, navy["M"], 0.14), (0.86, 1.1, 0.72, blue["M"], 0.12),
             (1.1, 1.32, 0.52, blue["L"], 0.1), (1.32, 1.5, 0.32, cyan["M"], 0.08)]
    for x0, x1, ln, col, th in slabs:
        yc = 0.05 + (1.12 - ln) * 0.32                                  # swept leading edge, straighter trailing edge
        wing += [P("WingL", col, (x1 - x0 + 0.02, ln, th), ((x0 + x1) / 2, yc, 0.72)),
                 P("WingL", cyan["M"] if col != cyan["M"] else cyan["L"], (x1 - x0 + 0.02, 0.1, th - 0.02), ((x0 + x1) / 2, yc + ln / 2 + 0.03, 0.72)),
                 P("WingL", cyan["S"] if col != cyan["M"] else cyan["L"], (x1 - x0 + 0.02, 0.06, th - 0.03), ((x0 + x1) / 2, yc - ln / 2 - 0.02, 0.72))]
    wing += [P("WingL", cream["S"], (1.0, 0.6, 0.04), (0.84, 0.05, 0.635))]
    pts = [(0.55, -0.18), (0.75, 0.08), (0.95, -0.06), (1.15, 0.1)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        L = math.hypot(bx - ax, by - ay)
        wing.append(G("WingL", cyan["L"], (L, 0.025, 0.02), ((ax + bx) / 2, (ay + by) / 2, 0.8), (0, 0, math.degrees(math.atan2(by - ay, bx - ax))), outline=False))
    for ax, ay in pts:
        wing.append(G("WingL", WHITE, (0.05, 0.05, 0.03), (ax, ay, 0.805), outline=False))
    wing += [D("WingL", GOLD, (0.16, 0.04, 0.03), (0.72, 0.36, 0.8)), D("WingL", GOLD, (0.04, 0.12, 0.03), (0.66, 0.32, 0.8)),
             D("WingL", GOLD, (0.12, 0.04, 0.03), (0.98, 0.28, 0.79)), D("WingL", GOLD, (0.04, 0.1, 0.03), (1.03, 0.25, 0.79))]
    wing += diamond("WingL", [GOLD, GOLDL], 0.12, (0.62, -0.32, 0.8), face="top")
    wing += [P("Body", navy["M"], (0.14, 0.3, 0.16), (0.48, -0.62, 0.84), (0, 0, -10)),
             P("Body", navy["M"], (0.14, 0.14, 0.26), (0.5, -0.78, 0.76), (-20, 0, 0)),
             P("Body", GOLD, (0.15, 0.32, 0.05), (0.48, -0.62, 0.93), (0, 0, -10)),
             P("Body", GOLD, (0.15, 0.05, 0.2), (0.5, -0.86, 0.76), (-20, 0, 0))]
    parts += mirror(wing)
    parts += [P("Tail1", navy["M"], (0.12, 0.6, 0.12), (0, 0.98, 0.7)),
              P("Tail1", GOLD, (0.14, 0.06, 0.14), (0, 0.9, 0.7)), P("Tail1", GOLD, (0.14, 0.06, 0.14), (0, 1.12, 0.7)),
              P("Tail2", navy["M"], (0.1, 0.4, 0.1), (0, 1.45, 0.7)), P("Tail2", GOLD, (0.12, 0.06, 0.12), (0, 1.42, 0.7)),
              P("Tail2", cyan["M"], (0.1, 0.24, 0.1), (0.1, 1.72, 0.72), (0, 0, -30)),
              P("Tail2", cyan["M"], (0.1, 0.24, 0.1), (-0.1, 1.72, 0.72), (0, 0, 30)),
              P("Tail2", cyan["L"], (0.1, 0.1, 0.1), (0, 1.62, 0.7))]
    return mirror_bones(bones), parts


def spectral_serpent():
    """Spectral Serpent: a sea serpent coiled in a thick ring, teal-navy body with mint rib stripes, purple crystal
    spikes along the back, gold-bordered bands with anchor and ship-wheel marks, a raised bone-white skull mask with
    a diamond on the brow, glowing cyan eyes and mint fangs, the tail fading into ghostly purple (floats)"""
    body, mint, pur, bone, ghost = T("#165a7a"), "#5ff0c8", T("#9a5ae8"), T("#efe6d2"), T("#a07af0")
    bones = {"Body": (None, (0, 0.1, 0.55)), "Head": ("Body", (0.15, -0.6, 0.75)), "Tail1": ("Body", (-0.55, -0.35, 0.5))}
    parts = []
    R, N, z0 = 0.6, 18, 0.5
    for i in range(N):
        a = math.radians(-60 + i * (325 / N))
        x, y = math.cos(a) * R, math.sin(a) * R + 0.1
        tail = i >= N - 5
        bn = "Tail1" if tail else "Body"
        w = 0.46 if not tail else 0.46 - 0.06 * (i - N + 6)
        col = body["M"] if not tail else (pur["M"] if i < N - 2 else ghost["L"])
        rz = math.degrees(a)
        zz = z0 + (0.0 if not tail else -0.02 * (i - N + 6))
        parts += [P(bn, col, (w, 0.3, w), (x, y, zz), (0, 0, rz)),
                  P(bn, col, (w * 0.74, 0.32, w * 0.74), (x, y, zz), (0, 45, rz)),
                  P(bn, body["L"] if not tail else pur["L"], (w - 0.12, 0.24, 0.05), (x, y, zz + w / 2 + 0.02), (0, 0, rz))]
        if not tail:
            parts += [D(bn, mint, (0.08, 0.28, 0.03), (x, y, zz + w / 2 + 0.05), (0, 0, rz)),
                      D(bn, mint, (0.03, 0.18, 0.03), (x, y, zz + w / 2 + 0.055), (0, 0, rz + 90))]
            ox, oy = math.cos(a) * (R + w / 2 + 0.01), math.sin(a) * (R + w / 2 + 0.01) + 0.1
            parts += [D(bn, mint, (0.03, 0.17, 0.045), (ox, oy, zz + 0.07), (40, 0, rz)),
                      D(bn, mint, (0.03, 0.17, 0.045), (ox, oy, zz - 0.07), (-40, 0, rz))]
        if i % 3 == 1 and 1 <= i < N - 4:
            parts += shard(bn, pur["M"], pur["L"], (x, y, zz + w / 2 + 0.03), 0.3, 0.15, rot=(0, 0, 0))
        if i in (5, 11):
            parts += [P(bn, GOLD, (w + 0.06, 0.14, w + 0.06), (x, y, zz), (0, 0, rz)),
                      D(bn, "#1a2a4a", (w - 0.04, 0.16, w - 0.12), (x, y, zz), (0, 0, rz))]
            ox, oy = math.cos(a) * (R + w / 2 + 0.04), math.sin(a) * (R + w / 2 + 0.04) + 0.1
            if i == 5:
                parts += [D(bn, GOLD, (0.03, 0.04, 0.2), (ox, oy, zz), (0, 0, rz)), D(bn, GOLD, (0.03, 0.14, 0.04), (ox, oy, zz + 0.05), (0, 0, rz)),
                          D(bn, GOLD, (0.03, 0.16, 0.04), (ox, oy, zz - 0.08), (0, 0, rz))]
            else:
                parts += [D(bn, GOLD, (0.03, 0.14, 0.14), (ox, oy, zz), (0, 0, rz)), D(bn, "#1a2a4a", (0.035, 0.08, 0.08), (ox, oy, zz), (0, 0, rz)),
                          D(bn, GOLD, (0.04, 0.2, 0.03), (ox, oy, zz), (0, 0, rz)), D(bn, GOLD, (0.04, 0.03, 0.2), (ox, oy, zz), (0, 0, rz))]
    # neck rising from the first segment to the head
    a = math.radians(-60)
    nx, ny = math.cos(a) * R, math.sin(a) * R + 0.1
    parts += [P("Head", body["M"], (0.4, 0.34, 0.4), (nx - 0.08, ny - 0.18, 0.72)),
              P("Head", body["L"], (0.3, 0.26, 0.05), (nx - 0.08, ny - 0.18, 0.94))]
    hx, hy, hz = 0.18, -0.78, 0.92
    parts += [P("Head", body["M"], (0.42, 0.36, 0.36), (hx, hy + 0.12, hz)),
              P("Head", bone["M"], (0.52, 0.48, 0.4), (hx, hy - 0.05, hz + 0.06)),
              P("Head", bone["L"], (0.42, 0.38, 0.06), (hx, hy - 0.05, hz + 0.29)),
              P("Head", bone["S"], (0.36, 0.28, 0.2), (hx, hy - 0.38, hz - 0.02)),
              P("Head", bone["M"], (0.26, 0.12, 0.12), (hx, hy - 0.54, hz + 0.04)),
              P("Head", "#18204a", (0.42, 0.1, 0.12), (hx, hy - 0.27, hz - 0.12)),
              G("Head", mint, (0.06, 0.06, 0.14), (hx + 0.08, hy - 0.44, hz - 0.18)),
              G("Head", mint, (0.06, 0.06, 0.14), (hx - 0.08, hy - 0.44, hz - 0.18)),
              P("Head", bone["M"], (0.1, 0.32, 0.12), (hx + 0.3, hy + 0.12, hz + 0.2), (0, -25, -20)),
              P("Head", bone["M"], (0.1, 0.32, 0.12), (hx - 0.3, hy + 0.12, hz + 0.2), (0, 25, 20))]
    parts += diamond("Head", [bone["S"], "#c9bca0", bone["L"]], 0.15, (hx, hy - 0.06, hz + 0.325), face="top")
    for i in range(3):
        parts += shard("Head", pur["M"], pur["L"], (hx, hy + 0.1 + 0.1 * i, hz + 0.3), 0.26 - 0.05 * i, 0.12, rot=(-25, 0, 0))
    for sx in (1, -1):
        parts += [P("Head", "#0a1030", (0.16, 0.06, 0.12), (hx + sx * 0.13, hy - 0.295, hz + 0.08), outline=False),
                  G("Head", CYAN, (0.1, 0.07, 0.07), (hx + sx * 0.13, hy - 0.31, hz + 0.08), outline=False),
                  G("Head", CYANL, (0.04, 0.08, 0.04), (hx + sx * 0.15, hy - 0.32, hz + 0.1), outline=False)]
    return bones, parts


def kraken_king():
    """Kraken King: rounded magenta mantle with green diamond patterns, a gold crown with a cyan gem and two pale
    horns, an angry dark face with lavender spiral brows and glowing green eyes, a gold diamond medallion, a gold
    collar of shoulder plates, eight curled tentacles with cyan suckers"""
    mag, face, lav, horn = T("#a8207a"), T("#3a1450"), T("#8a8ae0"), T("#e8dcc0")
    green, green2 = "#4af080", "#2ab060"
    bones = {"Body": (None, (0, 0.05, 0.6)), "Head": ("Body", (0, 0.05, 0.9)), "Crown": ("Head", (0, 0.05, 1.8))}
    parts = rbox("Body", mag, (1.0, 0.96, 0.26), (0, 0.05, 0.6))
    parts += rbox("Head", mag, (1.34, 1.24, 0.76), (0, 0.1, 1.1), b=0.13)
    parts += rbox("Head", mag, (0.96, 0.9, 0.24), (0, 0.12, 1.59))
    parts += rbox("Head", mag, (0.56, 0.52, 0.1), (0, 0.12, 1.76), b=0.05)
    top = 1.81
    parts += diamond("Head", [green, mag["M"], green2, mag["S"], green], 0.5, (0, 0.12, 1.715), face="top")
    parts += diamond("Head", [green, mag["D"], green2, mag["M"]], 0.42, (0, 0.725, 1.12), face="back")
    side = diamond("Head", [green, mag["D"], green2, mag["M"]], 0.38, (0.675, 0.1, 1.12), face="side")
    for y in (-0.25, 0.45):
        side += diamond("Head", [green2, mag["D"]], 0.16, (0.675, y, 1.3), face="side")
    # crown + horns
    parts += [P("Crown", GOLD, (0.58, 0.52, 0.12), (0, 0.12, top + 0.06)), P("Crown", GOLDD, (0.6, 0.54, 0.04), (0, 0.12, top + 0.01))]
    for x, h in ((-0.21, 0.14), (0.0, 0.24), (0.21, 0.14)):
        parts.append(P("Crown", GOLD, (0.12, 0.12, h), (x, -0.1, top + 0.12 + h / 2)))
    parts += gem("Crown", CYAN, 0.15, (0, -0.17, top + 0.12), face="front")
    side += [P("Crown", horn["M"], (0.13, 0.13, 0.26), (0.38, 0.12, top + 0.12), (0, 30, 0)),
             P("Crown", horn["L"], (0.11, 0.11, 0.18), (0.48, 0.12, top + 0.3), (0, -10, 0)),
             P("Crown", horn["S"], (0.08, 0.08, 0.1), (0.44, 0.12, top + 0.42), (0, -40, 0))]
    # face
    fy = 0.1 - 0.62
    parts += [P("Head", face["M"], (0.9, 0.06, 0.46), (0, fy - 0.01, 1.04))]
    side += [P("Head", lav["M"], (0.28, 0.08, 0.08), (0.23, fy - 0.05, 1.24), (0, 12, 0)),
             P("Head", lav["M"], (0.08, 0.08, 0.16), (0.35, fy - 0.05, 1.16)),
             P("Head", lav["S"], (0.16, 0.08, 0.07), (0.29, fy - 0.05, 1.1)),
             P("Head", "#14061e", (0.2, 0.04, 0.14), (0.19, fy - 0.03, 1.0), outline=False),
             G("Head", green, (0.14, 0.06, 0.1), (0.19, fy - 0.05, 1.0), outline=False),
             G("Head", "#c8ffd8", (0.05, 0.07, 0.04), (0.16, fy - 0.06, 1.02), outline=False)]
    parts += [P("Body", GOLD, (0.26, 0.08, 0.26), (0, fy - 0.07, 0.76), (0, 45, 0))]
    parts += gem("Body", CYAN, 0.14, (0, fy - 0.12, 0.76), face="front")
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        px, py = math.cos(a) * 0.68, math.sin(a) * 0.68 + 0.08
        parts += [P("Body", GOLD, (0.4, 0.14, 0.2), (px, py, 0.74), (0, 0, math.degrees(a) + 90)),
                  D("Body", "#8a5a1a", (0.16, 0.03, 0.1), (math.cos(a) * 0.755, math.sin(a) * 0.755 + 0.08, 0.74), (0, 0, math.degrees(a) + 90)),
                  D("Body", GOLDL, (0.06, 0.03, 0.04), (math.cos(a) * 0.76, math.sin(a) * 0.76 + 0.08, 0.74), (0, 0, math.degrees(a) + 90))]
    parts += mirror(side)
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        x, y = math.cos(a) * 0.42, math.sin(a) * 0.42 + 0.05
        nm = "Ten%d" % i
        bones[nm] = ("Body", (x, y, 0.5))
        tp = curl(nm, mag["M"], (x, y, 0.52), (math.cos(a), math.sin(a)), 0.26, scale=1.0, tip=mag["S"])
        parts += tp
        for p in tp[2:5]:
            px, py, pz = p["pos"]
            parts.append(G(nm, CYAN, (0.07, 0.07, 0.07), (px, py, pz + p["size"][2] / 2 + 0.02)))
    return bones, parts


EGGS = {
    "CoralEgg": ["CoralCrab", "TempleTurtle", "Nautilus", "CoralAxolotl", "RoyalSeahorse"],
    "AbyssEgg": ["LunarJelly", "AbyssAngler", "CelestialManta", "SpectralSerpent", "KrakenKing"],
}
PETS = {
    "CoralCrab": coral_crab, "TempleTurtle": temple_turtle, "Nautilus": nautilus, "CoralAxolotl": coral_axolotl,
    "RoyalSeahorse": royal_seahorse, "LunarJelly": lunar_jelly, "AbyssAngler": abyss_angler,
    "CelestialManta": celestial_manta, "SpectralSerpent": spectral_serpent, "KrakenKing": kraken_king,
}
FLYING = {"RoyalSeahorse", "LunarJelly", "CelestialManta", "SpectralSerpent"}
SPACING = 4.6


def build(name, location=(0, 0, 0)):
    pe.USE_STUDS = False
    pe.studs_on()
    bones, parts = PETS[name]()
    bones = mirror_bones(bones)
    res = bp.build_pet(name, bones, parts, location=location, collection="Pets_World3")
    res["outline_gaps"] = len(bp.outline_gaps(parts))
    return res


def build_all(y=-64, names=None):
    out = []
    for r, (egg, ids) in enumerate(EGGS.items()):
        for i, n in enumerate(ids):
            if names and n not in names:
                continue
            out.append(build(n, location=((i - 2) * SPACING, y - r * 5.5, 0)))
    return out
