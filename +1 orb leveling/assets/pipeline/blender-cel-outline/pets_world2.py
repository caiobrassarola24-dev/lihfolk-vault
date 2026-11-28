"""pets_world2.py: 10 desert pets for World 2 (owner 2026-11-17), in the same chibi block-pet format as pets_eggs.py
(boxes on bones, 4 tones per hue, the house face, black inverted-hull outline, one rigid piece per bone, no studs).

Studs, pets face -Y, feet on z = 0, "L" = +X. Model names = the pet ids for PetsConfig.
Proposed eggs (balancing = proposal): Sand Egg  Fennec, CactusPal, Camel, Scarab, Scorpion
                                     Pharaoh Egg Cobra, MummyCat, HorusFalcon, Anubis, Sphinx
Usage inside Blender:
    import sys, importlib
    sys.path.append(r"<folder of this file>")
    import blockpet as bp, pets_eggs as pe, pets_world2 as pw2
    importlib.reload(bp); importlib.reload(pe); importlib.reload(pw2)
    result = pw2.build_all()
"""
import blockpet as bp
import pets_eggs as pe

P, mirror, mirror_bones, eyes = bp.P, bp.mirror, bp.mirror_bones, bp.eyes
INK, WHITE = bp.INK, bp.WHITE
T, D, G, loaf, quad, claws, rot, shade, feather_wing = pe.T, pe.D, pe.G, pe.loaf, pe.quad, pe.claws, pe.rot, pe.shade, pe.feather_wing

GOLD, LAPIS, SAND = "#ffd35a", "#2b5bd7", "#f3d9a0"


# ================================================================== Sand Egg
def fennec():
    """Fennec: small sand fox, HUGE ears with pink insides, cream muzzle / chest / cheek fluff, fluffy tail with a
    dark tip"""
    t, cream, tip = T("#e8b878"), T("#fff1d6"), "#5a3a22"
    bones, parts, g = quad(t, 0.8, 1.1, 0.52, 0.34, (0.9, 0.78, 0.72), head_z=0.12, paw=cream["M"])
    fy, hz, top, hy, ht = g["fy"], g["hz"], g["top"], g["hy"], g["htop"]
    bones.update({"EarL": ("Head", (0.26, hy + 0.08, ht)),
                  "Tail1": ("Body", (0, g["back"], top - 0.1)), "Tail2": ("Tail1", (0, g["back"] + 0.4, top + 0.05))})
    parts += [P("Head", cream["M"], (0.44, 0.22, 0.24), (0, fy - 0.1, hz - 0.16)),
              D("Head", INK, (0.12, 0.03, 0.08), (0, fy - 0.215, hz - 0.08)),
              D("Head", t["D"], (0.2, 0.03, 0.03), (0, fy - 0.215, hz - 0.23)),
              P("Body", cream["M"], (0.5, 0.1, 0.38), (0, g["front"] - 0.04, g["bz"])),
              P("Tail1", t["M"], (0.28, 0.45, 0.28), (0, g["back"] + 0.2, top - 0.05), (-30, 0, 0)),
              P("Tail2", t["L"], (0.42, 0.42, 0.44), (0, g["back"] + 0.5, top + 0.22)),
              P("Tail2", tip, (0.3, 0.3, 0.22), (0, g["back"] + 0.56, top + 0.5))]
    parts += mirror([P("EarL", t["M"], (0.34, 0.14, 0.48), (0.36, hy + 0.08, ht + 0.22), (0, 18, 0)),
                     P("EarL", t["M"], (0.24, 0.12, 0.3), (0.5, hy + 0.08, ht + 0.58), (0, 18, 0)),
                     P("EarL", t["L"], (0.12, 0.1, 0.14), (0.58, hy + 0.08, ht + 0.78), (0, 18, 0)),
                     D("EarL", "#ffb3c7", (0.2, 0.03, 0.4), (0.38, hy + 0.0, ht + 0.3), (0, 18, 0)),
                     P("Head", cream["M"], (0.12, 0.3, 0.28), (g["hw"] / 2 + 0.04, hy + 0.1, hz - 0.12))])
    parts += eyes("Head", 0.2, hz + 0.1, fy, s=0.24, frame="#7a4a2a")
    return bones, parts


def cactus_pal():
    """Cactus Pal: a little cactus walking in its terracotta pot, ribbed body, arms up, white spines, pink flower"""
    t, pot, rim, pink, spine = T("#4fae4a"), T("#c8693c"), "#e08550", "#ff6fa8", "#f6f2d0"
    bones = {"Body": (None, (0, 0, 0.5)), "Head": ("Body", (0, 0, 1.2)), "Crown": ("Head", (0, 0, 1.82)),
             "ArmL": ("Body", (0.42, 0, 1.0)), "FootL": ("Body", (0.22, 0, 0.3))}
    parts = loaf("Body", pot, (0.96, 0.86, 0.36), (0, 0, 0.5), under=False, side=True)
    parts += [P("Body", rim, (1.04, 0.94, 0.12), (0, 0, 0.72)),
              P("Body", t["M"], (0.8, 0.7, 0.46), (0, 0, 1.0))]
    parts += loaf("Head", t, (0.86, 0.76, 0.64), (0, 0, 1.5), under=False, side=True)
    for x in (-0.28, 0.28):                                                            # ribs
        parts += [D("Body", t["D"], (0.05, 0.03, 0.42), (x, -0.365, 1.0)),
                  D("Head", t["D"], (0.05, 0.03, 0.3), (x, -0.395, 1.66))]
    for x, z in ((-0.18, 0.92), (0.18, 1.08), (0.33, 1.25), (-0.33, 1.25)):            # spines
        parts.append(D("Body" if z < 1.2 else "Head", spine, (0.05, 0.08, 0.05), (x, -0.4, z)))
    parts += [P("Crown", pink, (0.22, 0.22, 0.1), (0.15, 0, 1.88)), P("Crown", pink, (0.22, 0.22, 0.1), (-0.15, 0, 1.88)),
              P("Crown", pink, (0.22, 0.22, 0.1), (0, 0.15, 1.88)), P("Crown", pink, (0.22, 0.22, 0.1), (0, -0.15, 1.88)),
              P("Crown", GOLD, (0.16, 0.16, 0.14), (0, 0, 1.94))]
    parts += mirror([P("ArmL", t["M"], (0.3, 0.26, 0.24), (0.56, 0, 1.0)),
                     P("ArmL", t["M"], (0.24, 0.24, 0.42), (0.68, 0, 1.25)),
                     P("ArmL", t["L"], (0.2, 0.2, 0.06), (0.68, 0, 1.49)),
                     D("ArmL", spine, (0.05, 0.08, 0.05), (0.68, -0.15, 1.3)),
                     P("FootL", pot["D"], (0.3, 0.38, 0.22), (0.24, -0.03, 0.11))])
    parts += eyes("Head", 0.19, 1.52, -0.38, s=0.22)
    return mirror_bones(bones), parts


def camel():
    """Camel (the reference's Legendary camel): long legs, one big hump, red saddle blanket with gold trim, long neck
    up to a square head with a cream muzzle, little ears, dark hooves"""
    t, cream, red, hoof = T("#d9a35c"), T("#f5dcae"), "#d8364a", "#6a4a32"
    bones, parts, g = quad(t, 0.8, 1.3, 0.6, 0.8, (0.62, 0.72, 0.58), neck=-0.25, head_z=0.55, paw=hoof, leg=t["M"])
    fy, hz, top, hy, ht = g["fy"], g["hz"], g["top"], g["hy"], g["htop"]
    bones.update({"EarL": ("Head", (0.26, hy + 0.22, ht)), "Tail1": ("Body", (0, g["back"], top - 0.1))})
    neck_bottom, neck_top = top - 0.15, hz - 0.2
    parts += [P("Head", t["M"], (0.38, 0.36, neck_top - neck_bottom), (0, g["front"] - 0.2, (neck_top + neck_bottom) / 2)),
              P("Head", t["L"], (0.3, 0.06, neck_top - neck_bottom - 0.1), (0, g["front"] - 0.39, (neck_top + neck_bottom) / 2)),
              P("Head", cream["M"], (0.5, 0.3, 0.32), (0, fy - 0.12, hz - 0.12)),
              D("Head", INK, (0.06, 0.03, 0.06), (0.1, fy - 0.275, hz - 0.06)), D("Head", INK, (0.06, 0.03, 0.06), (-0.1, fy - 0.275, hz - 0.06)),
              D("Head", t["D"], (0.26, 0.03, 0.03), (0, fy - 0.275, hz - 0.2)),
              P("Body", t["M"], (0.66, 0.66, 0.4), (0, 0.0, top + 0.2)),                          # hump
              P("Body", t["L"], (0.5, 0.5, 0.24), (0, 0.0, top + 0.52)),
              P("Body", t["L"], (0.3, 0.3, 0.1), (0, 0.0, top + 0.69)),
              P("Body", red, (0.86, 0.46, 0.14), (0, 0.48, top + 0.03)),                          # saddle blanket
              P("Body", red, (0.92, 0.46, 0.3), (0, 0.48, top - 0.12)),
              D("Body", GOLD, (0.94, 0.48, 0.05), (0, 0.48, top - 0.27)),
              P("Tail1", t["D"], (0.1, 0.1, 0.42), (0, g["back"] + 0.05, top - 0.3)),
              P("Tail1", "#5a3a22", (0.16, 0.16, 0.14), (0, g["back"] + 0.05, top - 0.55))]
    parts += mirror([P("EarL", t["S"], (0.14, 0.12, 0.18), (0.32, hy + 0.22, ht + 0.06)),
                     D("Body", GOLD, (0.12, 0.03, 0.12), (0.3, 0.24, top - 0.12), (0, 45, 0))])
    parts += eyes("Head", 0.17, hz + 0.1, fy, s=0.2, frame="#5a3a22")
    return bones, parts


def scarab():
    """Scarab: wide domed teal beetle shell with a gold rim and a gold sun mark, dark head with a gold horn,
    six jointed legs with gold feet"""
    t, head, leg, gold = T("#1f9a92"), T("#174a5a"), "#1b2f3a", GOLD
    bones = {"Body": (None, (0, 0.1, 0.55)), "Head": ("Body", (0, -0.6, 0.55)), "Horn": ("Head", (0, -0.95, 0.8))}
    parts = loaf("Body", t, (1.4, 1.45, 0.56), (0, 0.15, 0.68), side=True)
    parts += [P("Body", t["L"], (1.0, 1.1, 0.16), (0, 0.15, 1.02)),
              P("Body", gold, (1.46, 1.52, 0.1), (0, 0.15, 0.4)),
              D("Body", INK, (0.04, 1.3, 0.05), (0, 0.18, 1.11)),
              P("Body", gold, (0.3, 0.3, 0.06), (0, 0.35, 1.13), (0, 0, 45)),
              D("Body", "#ffb43a", (0.14, 0.14, 0.05), (0, 0.35, 1.17), (0, 0, 45))]
    parts += loaf("Head", head, (0.76, 0.5, 0.42), (0, -0.78, 0.6), under=False)
    parts += [P("Horn", gold, (0.14, 0.14, 0.28), (0, -0.96, 0.9), (-20, 0, 0)),
              P("Horn", gold, (0.09, 0.09, 0.16), (0, -1.02, 1.08), (-35, 0, 0)),
              D("Head", gold, (0.06, 0.06, 0.12), (0.22, -1.04, 0.38)), D("Head", gold, (0.06, 0.06, 0.12), (-0.22, -1.04, 0.38))]
    side = []
    for nm, y in (("LegFL", -0.35), ("LegML", 0.12), ("LegBL", 0.58)):
        bones[nm] = ("Body", (0.62, y, 0.48))
        side += [P(nm, leg, (0.34, 0.13, 0.13), (0.8, y, 0.46)),
                 P(nm, leg, (0.13, 0.13, 0.42), (0.94, y, 0.24)),
                 P(nm, gold, (0.18, 0.2, 0.06), (0.96, y - 0.02, 0.03))]
    parts += mirror(side)
    parts += eyes("Head", 0.17, 0.62, -1.03, s=0.2, cheek=False, frame=gold)
    return mirror_bones(bones), parts


def scorpion():
    """Scorpion: amber-gold scorpion, segmented back, big pincers held forward, six legs, tail arching up and
    over the back with a red stinger"""
    t, sting = T("#e0a33a"), "#b8262e"
    bones = {"Body": (None, (0, 0.15, 0.5)), "Head": ("Body", (0, -0.4, 0.5)),
             "ArmL": ("Body", (0.32, -0.5, 0.45)), "HandL": ("ArmL", (0.56, -0.95, 0.46)),
             "Tail1": ("Body", (0, 0.65, 0.6)), "Tail2": ("Tail1", (0, 0.98, 0.82)), "Tail3": ("Tail2", (0, 1.12, 1.25))}
    parts = loaf("Body", t, (0.9, 1.0, 0.36), (0, 0.15, 0.5), side=True)
    for y in (-0.1, 0.18, 0.44):
        parts.append(D("Body", t["D"], (0.92, 0.04, 0.05), (0, y, 0.72)))
    parts += loaf("Head", t, (0.74, 0.46, 0.38), (0, -0.55, 0.52), under=False)
    parts += [P("Tail1", t["M"], (0.36, 0.42, 0.3), (0, 0.8, 0.68), (35, 0, 0)),
              P("Tail2", t["L"], (0.32, 0.38, 0.3), (0, 1.06, 1.02), (70, 0, 0)),
              P("Tail3", t["M"], (0.28, 0.34, 0.28), (0, 1.0, 1.4), (115, 0, 0)),
              P("Tail3", t["L"], (0.26, 0.3, 0.26), (0, 0.8, 1.6), (150, 0, 0)),
              P("Tail3", sting, (0.18, 0.32, 0.18), (0, 0.56, 1.6), (200, 0, 0)),
              P("Tail3", shade(sting, 0.7), (0.09, 0.18, 0.09), (0, 0.38, 1.5), (220, 0, 0))]
    side = [P("ArmL", t["S"], (0.18, 0.5, 0.18), (0.48, -0.72, 0.46), (0, 0, -18)),
            P("HandL", t["M"], (0.36, 0.36, 0.28), (0.6, -1.12, 0.46)),
            P("HandL", t["L"], (0.13, 0.32, 0.13), (0.7, -1.4, 0.5)),
            P("HandL", t["S"], (0.12, 0.26, 0.11), (0.5, -1.36, 0.42))]
    for nm, y in (("LegFL", -0.15), ("LegML", 0.15), ("LegBL", 0.45)):
        bones[nm] = ("Body", (0.42, y, 0.45))
        side += [P(nm, t["D"], (0.3, 0.11, 0.11), (0.58, y, 0.42)),
                 P(nm, t["D"], (0.11, 0.11, 0.36), (0.72, y, 0.22)),
                 P(nm, t["S"], (0.13, 0.15, 0.05), (0.73, y, 0.03))]
    parts += mirror(side)
    parts += eyes("Head", 0.16, 0.56, -0.78, s=0.2, cheek=False, frame="#7a4a14")
    return mirror_bones(bones), parts


# ================================================================== Pharaoh Egg
def cobra():
    """Cobra: sand cobra in three stacked coils, rising neck with a gold collar, wide hood with a cream front and
    dark 'spectacle' marks, flicking red tongue"""
    t, belly, mark, red = T("#c98a3a"), T("#f3d9a0"), "#5a3a1a", "#e8364a"
    bones = {"Body": (None, (0, 0.2, 0.3)), "Neck": ("Body", (0, 0.0, 0.75)), "Head": ("Neck", (0, -0.1, 1.5)),
             "Tail1": ("Body", (0.4, 0.6, 0.15))}
    parts = [P("Body", t["S"], (1.1, 1.1, 0.3), (0, 0.25, 0.15)),
             P("Body", t["M"], (0.9, 0.9, 0.28), (0, 0.25, 0.43)),
             P("Body", t["L"], (0.66, 0.66, 0.24), (0, 0.25, 0.68)),
             D("Body", mark, (1.12, 0.06, 0.05), (0, 0.25, 0.22)),
             D("Body", mark, (0.92, 0.06, 0.05), (0, 0.25, 0.5)),
             P("Tail1", t["M"], (0.2, 0.5, 0.16), (0.45, 0.82, 0.08)),
             P("Tail1", t["L"], (0.12, 0.28, 0.1), (0.45, 1.15, 0.06)),
             P("Neck", t["M"], (0.38, 0.36, 0.8), (0, -0.05, 1.12)),
             P("Neck", belly["M"], (0.26, 0.04, 0.72), (0, -0.245, 1.12)),
             P("Neck", GOLD, (0.46, 0.44, 0.1), (0, -0.05, 0.92)),
             P("Head", t["M"], (1.2, 0.16, 0.7), (0, 0.06, 1.5)),                               # hood, flared at the top
             P("Head", t["M"], (1.5, 0.16, 0.5), (0, 0.06, 1.95)),
             P("Head", t["L"], (1.2, 0.14, 0.14), (0, 0.06, 2.26)),
             P("Head", t["S"], (0.12, 0.18, 0.9), (0.72, 0.08, 1.75)), P("Head", t["S"], (0.12, 0.18, 0.9), (-0.72, 0.08, 1.75)),
             D("Head", belly["M"], (0.9, 0.04, 0.5), (0, -0.04, 1.45)),
             D("Head", belly["M"], (1.2, 0.04, 0.36), (0, -0.04, 1.86)),
             D("Head", mark, (0.2, 0.03, 0.2), (0.45, -0.07, 1.9)), D("Head", mark, (0.2, 0.03, 0.2), (-0.45, -0.07, 1.9)),
             D("Tail1", mark, (0.22, 0.06, 0.04), (0.45, 0.82, 0.17))]
    parts += loaf("Head", t, (0.56, 0.56, 0.42), (0, -0.28, 2.02), under=False)
    parts += [P("Head", t["S"], (0.4, 0.2, 0.18), (0, -0.62, 1.9)),
              D("Head", INK, (0.24, 0.03, 0.03), (0, -0.725, 1.86)),
              D("Head", red, (0.06, 0.16, 0.03), (0, -0.78, 1.83)),
              D("Head", red, (0.14, 0.05, 0.03), (0, -0.87, 1.83))]
    parts += eyes("Head", 0.14, 2.08, -0.56, s=0.18, cheek=False, frame=mark)
    return bones, parts


def mummy_cat():
    """Mummy Cat: sitting cat wrapped in bandages (cream strips with dark gaps), one eye under a bandage, glowing
    green eyes, gold collar with a teal gem, a loose bandage strip, bandaged tail"""
    t, gap, green, teal = T("#e9e0c8"), "#8a7a60", "#3ad46a", "#2ccbb8"
    bones = {"Body": (None, (0, 0.1, 0.6)), "Head": ("Body", (0, -0.1, 1.2)), "EarL": ("Head", (0.26, -0.12, 1.85)),
             "LegFL": ("Body", (0.2, -0.2, 0.6)), "LegBL": ("Body", (0.32, 0.25, 0.35)), "Tail1": ("Body", (0, 0.4, 0.25))}
    parts = [P("Body", t["M"], (0.74, 0.66, 0.8), (0, 0.05, 0.75)),
             P("Body", t["L"], (0.6, 0.52, 0.06), (0, 0.05, 1.17)),
             P("Body", GOLD, (0.84, 0.76, 0.1), (0, -0.02, 1.13)),
             D("Body", teal, (0.13, 0.03, 0.13), (0, -0.415, 1.1), (0, 45, 0)),
             P("Tail1", t["S"], (0.14, 0.5, 0.14), (0.15, 0.62, 0.12)),
             P("Tail1", t["M"], (0.14, 0.14, 0.34), (0.3, 0.84, 0.28))]
    for i, z in enumerate((0.45, 0.65, 0.85)):
        parts.append(D("Body", gap, (0.76, 0.04, 0.035), (0, -0.295, z), (0, 8 if i % 2 else -8, 0)))
    parts += loaf("Head", t, (0.86, 0.74, 0.7), (0, -0.12, 1.5), under=False)
    fy = -0.12 - 0.37
    parts += [D("Head", gap, (0.88, 0.03, 0.035), (0, fy - 0.015, 1.78), (0, 6, 0)),
              D("Head", gap, (0.88, 0.03, 0.035), (0, fy - 0.015, 1.28), (0, -6, 0)),
              P("Head", t["S"], (0.36, 0.2, 0.2), (0, fy - 0.08, 1.36)),
              D("Head", "#ff8fb1", (0.1, 0.03, 0.06), (0, fy - 0.185, 1.42)),
              P("Head", t["M"], (0.5, 0.07, 0.15), (-0.2, fy - 0.07, 1.6), (0, -25, 0)),       # bandage over one eye
              P("Body", t["L"], (0.08, 0.05, 0.42), (0.32, -0.31, 0.52), (0, 12, 0))]           # loose strip
    parts += mirror([P("EarL", t["M"], (0.24, 0.16, 0.28), (0.26, -0.12, 1.97)),
                     P("EarL", t["L"], (0.14, 0.12, 0.14), (0.27, -0.12, 2.15)),
                     D("EarL", gap, (0.12, 0.03, 0.18), (0.26, -0.215, 1.97)),
                     P("LegFL", t["S"], (0.2, 0.22, 0.6), (0.2, -0.22, 0.3)),
                     P("LegFL", t["L"], (0.26, 0.3, 0.1), (0.2, -0.26, 0.05)),
                     D("LegFL", gap, (0.21, 0.03, 0.035), (0.2, -0.335, 0.4)),
                     P("LegBL", t["M"], (0.32, 0.5, 0.4), (0.33, 0.15, 0.22))])
    parts += eyes("Head", 0.2, 1.55, fy, s=0.22, cheek=False, frame=green)
    return mirror_bones(bones), parts


def horus_falcon():
    """Horus Falcon: brown falcon with a cream chest, gold beak, the Eye of Horus mark under each eye, a sun disc
    crown, lapis-tipped wings raised in a V, fan tail, gold talons (flies)"""
    t, wing, cream, sun = T("#7a5536"), T("#6a4a2e"), T("#f2e2c4"), "#ffb43a"
    bones = {"Body": (None, (0, 0, 0.9)), "Head": ("Body", (0, -0.1, 1.3)), "Crown": ("Head", (0, -0.05, 2.0)),
             "FootL": ("Body", (0.16, 0, 0.5)), "Tail1": ("Body", (0, 0.3, 0.7))}
    wb, wp = feather_wing(wing, LAPIS, (0.3, 0.15, 1.2), span=(0.85, 1.0), y=0.15, z=1.5, rows=3, tip_plain=True)
    wp = rot(wp, -32, (0.3, 0.15, 1.2))
    bones.update(wb)
    parts = [P("Body", t["M"], (0.62, 0.6, 0.72), (0, 0.05, 0.92)),
             P("Body", t["L"], (0.5, 0.48, 0.06), (0, 0.05, 1.31)),
             P("Body", cream["M"], (0.42, 0.06, 0.56), (0, -0.27, 0.9))]
    for z in (0.72, 0.9, 1.06):
        parts.append(D("Body", t["S"], (0.18, 0.03, 0.05), (0, -0.305, z)))
    parts += loaf("Head", t, (0.78, 0.7, 0.66), (0, -0.12, 1.66), under=False)
    parts += [P("Head", cream["M"], (0.5, 0.06, 0.26), (0, -0.48, 1.5)),
              P("Head", GOLD, (0.26, 0.24, 0.16), (0, -0.56, 1.5)),
              P("Head", shade(GOLD, 0.75), (0.16, 0.16, 0.12), (0, -0.62, 1.4)),
              P("Crown", GOLD, (0.34, 0.3, 0.1), (0, -0.05, 2.04)),
              G("Crown", sun, (0.44, 0.08, 0.44), (0, 0.0, 2.32)),
              G("Crown", "#ffe08a", (0.24, 0.09, 0.24), (0, -0.01, 2.32)),
              P("Tail1", t["S"], (0.3, 0.5, 0.12), (0, 0.5, 0.62), (25, 0, 0)),
              P("Tail1", wing["M"], (0.5, 0.3, 0.08), (0, 0.78, 0.5), (25, 0, 0)),
              P("Tail1", LAPIS, (0.5, 0.12, 0.08), (0, 0.95, 0.42), (25, 0, 0))]
    parts += mirror([D("Head", INK, (0.04, 0.03, 0.2), (0.22, -0.48, 1.42)),                   # Eye of Horus mark
                     D("Head", INK, (0.16, 0.03, 0.04), (0.3, -0.48, 1.66)),
                     P("FootL", GOLD, (0.12, 0.12, 0.24), (0.16, 0, 0.38)),
                     P("FootL", shade(GOLD, 0.75), (0.2, 0.28, 0.08), (0.16, -0.05, 0.24)),
                     *claws("FootL", "#3a2614", 0.16, -0.2, 0.24, n=3, gap=0.06, s=0.04)] + wp)
    parts += eyes("Head", 0.18, 1.72, -0.47, s=0.22, cheek=False, frame="#2a1a0e")
    return mirror_bones(bones), parts


def anubis():
    """Anubis: black jackal with very tall gold-tipped ears, long snout, gold and lapis collar, gold forehead band,
    gold leg cuffs and paws, thin tail"""
    t = T("#2a2a35")
    bones, parts, g = quad(t, 0.74, 1.3, 0.58, 0.62, (0.72, 0.66, 0.62), head_z=0.25, paw=GOLD)
    fy, hz, top, hy, ht = g["fy"], g["hz"], g["top"], g["hy"], g["htop"]
    bones.update({"EarL": ("Head", (0.22, hy + 0.1, ht)), "Tail1": ("Body", (0, g["back"], top - 0.1))})
    parts += [P("Head", t["S"], (0.4, 0.42, 0.28), (0, fy - 0.2, hz - 0.14)),                  # long snout
              P("Head", t["L"], (0.32, 0.38, 0.06), (0, fy - 0.2, hz + 0.02)),
              D("Head", INK, (0.14, 0.04, 0.1), (0, fy - 0.42, hz - 0.06)),
              P("Head", GOLD, (0.74, 0.68, 0.08), (0, hy, ht - 0.12)),
              P("Body", GOLD, (0.86, 0.62, 0.16), (0, g["front"] + 0.12, top - 0.02), (20, 0, 0)),  # usekh collar
              D("Body", LAPIS, (0.88, 0.64, 0.05), (0, g["front"] + 0.12, top - 0.1), (20, 0, 0)),
              D("Body", LAPIS, (0.62, 0.03, 0.05), (0, g["front"] - 0.2, top - 0.02), (20, 0, 0)),
              P("Tail1", t["D"], (0.12, 0.12, 0.5), (0, g["back"] + 0.08, top - 0.32), (20, 0, 0))]
    side = [P("EarL", t["M"], (0.22, 0.16, 0.34), (0.24, hy + 0.1, ht + 0.17)),
            P("EarL", t["M"], (0.16, 0.14, 0.3), (0.26, hy + 0.1, ht + 0.48)),
            P("EarL", GOLD, (0.09, 0.1, 0.16), (0.27, hy + 0.1, ht + 0.7)),
            D("EarL", "#5a4a7a", (0.12, 0.03, 0.36), (0.24, hy + 0.01, ht + 0.25))]
    for b in ("LegFL", "LegBL"):
        y = g["front"] + 0.22 if b == "LegFL" else g["back"] - 0.22
        side.append(P(b, GOLD, (0.34, 0.34, 0.08), (g["lx"], y, 0.32)))
    parts += mirror(side)
    parts += eyes("Head", 0.18, hz + 0.1, fy, s=0.21, cheek=False, frame=GOLD)
    return bones, parts


def sphinx():
    """Sphinx: golden lion with the pharaoh's striped nemes headdress (gold and lapis lappets down the sides, back
    flap), gold cobra on the forehead, striped beard, tail with a dark tuft"""
    t = T("#e2b25a")
    bones, parts, g = quad(t, 1.0, 1.45, 0.66, 0.42, (0.92, 0.82, 0.78), head_z=0.15, paw=t["L"])
    fy, hz, top, hy, ht, hw = g["fy"], g["hz"], g["top"], g["hy"], g["htop"], g["hw"]
    bones.update({"Tail1": ("Body", (0, g["back"], top - 0.15)), "Tail2": ("Tail1", (0, g["back"] + 0.45, top))})
    parts += [P("Head", t["S"], (0.46, 0.22, 0.26), (0, fy - 0.1, hz - 0.18)),
              D("Head", INK, (0.12, 0.03, 0.08), (0, fy - 0.215, hz - 0.1)),
              P("Head", GOLD, (hw + 0.12, 0.86, 0.14), (0, hy + 0.04, ht + 0.05)),                # nemes top
              D("Head", LAPIS, (hw + 0.13, 0.87, 0.04), (0, hy + 0.04, ht - 0.01)),
              P("Head", LAPIS, (hw - 0.1, 0.12, 0.56), (0, hy + 0.47, hz - 0.08)),               # back flap
              P("Head", GOLD, (0.09, 0.07, 0.18), (0, fy - 0.04, ht - 0.02)),                     # uraeus cobra
              G("Head", "#e8364a", (0.06, 0.04, 0.06), (0, fy - 0.08, ht - 0.04), outline=False),
              P("Head", GOLD, (0.14, 0.12, 0.3), (0, fy + 0.06, hz - g["hw"] / 2 - 0.1)),          # beard
              D("Head", LAPIS, (0.15, 0.13, 0.04), (0, fy + 0.06, hz - g["hw"] / 2 - 0.06)),
              P("Tail1", t["S"], (0.14, 0.5, 0.14), (0, g["back"] + 0.22, top - 0.15)),
              P("Tail2", "#5a3a22", (0.28, 0.3, 0.28), (0, g["back"] + 0.55, top - 0.05))]
    lappet = [P("Head", GOLD, (0.14, 0.32, 0.72), (hw / 2 + 0.07, hy - 0.06, hz - 0.12))]
    for dz in (-0.3, -0.06, 0.18):
        lappet.append(D("Head", LAPIS, (0.15, 0.33, 0.08), (hw / 2 + 0.07, hy - 0.06, hz - 0.12 + dz)))
    lappet.append(P("Body", GOLD, (0.16, 0.3, 0.36), (hw / 2 + 0.02, g["front"] - 0.02, top - 0.1)))
    parts += mirror(lappet)
    parts += eyes("Head", 0.21, hz + 0.1, fy, s=0.23, cheek=False, frame="#3a2a1a")
    return bones, parts


EGGS = {
    "SandEgg": ["Fennec", "CactusPal", "Camel", "Scarab", "Scorpion"],
    "PharaohEgg": ["Cobra", "MummyCat", "HorusFalcon", "Anubis", "Sphinx"],
}
PETS = {
    "Fennec": fennec, "CactusPal": cactus_pal, "Camel": camel, "Scarab": scarab, "Scorpion": scorpion,
    "Cobra": cobra, "MummyCat": mummy_cat, "HorusFalcon": horus_falcon, "Anubis": anubis, "Sphinx": sphinx,
}
FLYING = {"HorusFalcon"}
SPACING = 4.6


def build(name, location=(0, 0, 0)):
    pe.USE_STUDS = False
    pe.studs_on()
    bones, parts = PETS[name]()
    bones = mirror_bones(bones)
    res = bp.build_pet(name, bones, parts, location=location, collection="Pets_World2")
    res["outline_gaps"] = len(bp.outline_gaps(parts))
    return res


def build_all(y=-40):
    out = []
    for r, (egg, names) in enumerate(EGGS.items()):
        for i, n in enumerate(names):
            out.append(build(n, location=((i - 2) * SPACING, y - r * 5.5, 0)))
    return out
