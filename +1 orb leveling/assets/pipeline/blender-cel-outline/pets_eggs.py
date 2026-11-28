"""pets_eggs.py: the Shock, Chaos and Celestial egg pets (5 per egg) rebuilt from their in-game models in the house
block-pet format (boxes on bones, the house face, black inverted-hull outline, Motor6D-ready rig) with the look of the
lihfolk-stud-voxel pack: every hue in 4 tones with fixed jobs (L light tops, M main, S sides, D dark undersides),
stepped boxes, oversized signature traits, the default Roblox square-stud texture (bp.STUD) on every box but the face.

Studs, pets face -Y, feet on z = 0, "L" = +X. Model names = the pet ids in PetsConfig (VampBat = the Chaos Egg "Bat",
because the Normal Egg Dusk Bat source model is already called "Bat").
Usage inside Blender:
    import sys, importlib
    sys.path.append(r"<folder of this file>")
    import blockpet as bp, pets_eggs as pe; importlib.reload(bp); importlib.reload(pe)
    result = pe.build_all()
"""
import colorsys
import os

import blockpet as bp

P, mirror, mirror_bones, eyes = bp.P, bp.mirror, bp.mirror_bones, bp.eyes
INK, WHITE = bp.INK, bp.WHITE
STUD_PNG = r"C:\Users\caiom\Downloads\lihfolk-stud-voxel\assets\roblox_square_studs.png"
STUD_SIZE = 0.5  # stud width in studs: ~6-8 studs across a pet, like the pack critters


USE_STUDS = False  # owner 2026-11-12: back to the chibi block pets, no stud texture


def studs_on():
    bp.STUD = {"png": STUD_PNG, "size": STUD_SIZE} if USE_STUDS and os.path.exists(STUD_PNG) else None


def shade(h, v=1.0, s=1.0):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    H, S, V = colorsys.rgb_to_hsv(r, g, b)
    r, g, b = colorsys.hsv_to_rgb(H, min(1, S * s), min(1, V * v))
    return "#%02x%02x%02x" % tuple(round(c * 255) for c in (r, g, b))


def T(h):
    """one hue in 4 tones: L light tops, M main (~70%), S sides, D dark undersides"""
    return {"L": shade(h, 1.25, 0.8), "M": h, "S": shade(h, 0.82, 1.05), "D": shade(h, 0.62, 1.1)}


def D(bone, color, size, pos, rot=None):
    """plain decal: a thin detail box out of the outline hull and without studs"""
    return P(bone, color, size, pos, rot, outline=False, stud=False)


def G(bone, color, size, pos, rot=None, outline=True):
    """glow piece: no studs (the pack keeps glow plain)"""
    return P(bone, color, size, pos, rot, outline=outline, stud=False)


def loaf(bone, t, size, pos, cap=0.07, under=True, side=False):
    """stepped block: main core, light cap on top, dark slab underneath, optional side steps"""
    sx, sy, sz = size
    x, y, z = pos
    out = [P(bone, t["M"], size, pos),
           P(bone, t["L"], (sx - 0.12, sy - 0.12, cap), (x, y, z + sz / 2 + cap / 2))]
    if under:
        out.append(P(bone, t["D"], (sx - 0.12, sy - 0.12, cap), (x, y, z - sz / 2 - cap / 2)))
    if side:
        for sg in (1, -1):
            out.append(P(bone, t["S"], (0.06, sy - 0.16, sz - 0.14), (x + sg * (sx / 2 + 0.03), y, z)))
    return out


def quad(t, W, L, H, leg_h, head, neck=0.15, head_z=0.0, paw=None, leg=None, y0=0.1):
    """standard quadruped frame. Returns bones, parts, g (key points: fy = head front, hz = head centre z ...)"""
    leg = leg or t["S"]
    paw = paw or t["L"]
    zb = leg_h + 0.07
    bz = zb + H / 2
    hw, hl, hh = head
    hy = y0 - L / 2 - hl / 2 + neck
    hz = zb + H + hh / 2 - 0.2 + head_z
    bones = {"Body": (None, (0, y0, bz)), "Head": ("Body", (0, y0 - L / 2 + 0.1, zb + H - 0.1))}
    lx, fy_leg, by_leg = W / 2 - 0.17, y0 - L / 2 + 0.22, y0 + L / 2 - 0.22
    parts = loaf("Body", t, (W, L, H), (0, y0, bz), side=True)
    parts += loaf("Head", t, head, (0, hy, hz), side=False)
    legs = []
    for nm, ly in (("LegFL", fy_leg), ("LegBL", by_leg)):
        bones[nm] = ("Body", (lx, ly, leg_h + 0.05))
        legs += [P(nm, leg, (0.3, 0.3, leg_h + 0.04), (lx, ly, (leg_h + 0.04) / 2 + 0.02)),
                 P(nm, paw, (0.36, 0.4, 0.12), (lx, ly - 0.03, 0.06)),
                 D(nm, t["D"], (0.03, 0.03, 0.08), (lx + 0.06, ly - 0.235, 0.05)),
                 D(nm, t["D"], (0.03, 0.03, 0.08), (lx - 0.06, ly - 0.235, 0.05))]
    parts += mirror(legs)
    g = {"zb": zb, "bz": bz, "top": zb + H, "fy": hy - hl / 2, "hy": hy, "hz": hz, "htop": hz + hh / 2,
         "back": y0 + L / 2, "front": y0 - L / 2, "lx": lx, "W": W, "hw": hw}
    return mirror_bones(bones), parts, g


def spikes(bone, color, ys, z, x=0.0, s=0.16):
    """a row of stepped back spikes (2 boxes each)"""
    out = []
    for y in ys:
        out += [P(bone, color, (s, s, s), (x, y, z + s / 2)), P(bone, color, (s * 0.55, s * 0.55, s * 0.6), (x, y, z + s * 1.25))]
    return out


def bat_wing(t_bone, membrane, mem_dark, inner_pivot, span=(0.7, 0.62), y=0.3, z=1.25, claw="#efe0bf"):
    """two-bone bat wing (Wing1L inner, Wing2L outer): finger bars + membrane with a scalloped lower edge"""
    x0 = inner_pivot[0]
    a, b = span
    x1 = x0 + a
    parts = [P("Wing1L", t_bone, (a + 0.04, 0.1, 0.1), (x0 + a / 2, y, z)),
             P("Wing1L", membrane, (a, 0.06, 0.4), (x0 + a / 2, y, z - 0.25)),
             P("Wing1L", mem_dark, (a * 0.3, 0.06, 0.14), (x0 + a * 0.25, y, z - 0.52)),
             P("Wing1L", mem_dark, (a * 0.3, 0.06, 0.14), (x0 + a * 0.75, y, z - 0.52)),
             P("Wing2L", t_bone, (b, 0.1, 0.1), (x1 + b / 2, y, z + 0.1)),
             P("Wing2L", t_bone, (0.08, 0.1, 0.5), (x1 + b - 0.04, y, z - 0.18)),
             P("Wing2L", claw, (0.09, 0.09, 0.14), (x1 + b - 0.04, y, z + 0.22)),
             P("Wing2L", membrane, (b - 0.06, 0.06, 0.56), (x1 + b / 2 - 0.03, y, z - 0.22)),
             P("Wing2L", mem_dark, (b * 0.28, 0.06, 0.16), (x1 + b * 0.18, y, z - 0.57)),
             P("Wing2L", mem_dark, (b * 0.28, 0.06, 0.16), (x1 + b * 0.62, y, z - 0.57))]
    bones = {"Wing1L": ("Body", inner_pivot), "Wing2L": ("Wing1L", (x1, y, z))}
    return bones, parts


def feather_wing(t, tip, inner_pivot, span=(0.8, 0.8), y=0.3, z=1.3, rows=3, tip_plain=False):
    """two-bone feathered wing: shingled rows of separate feather blocks, longest at the tip, tip colour on the ends"""
    x0 = inner_pivot[0]
    a, b = span
    x1 = x0 + a
    parts = [P("Wing1L", t["L"], (a + 0.04, 0.14, 0.14), (x0 + a / 2, y, z)),
             P("Wing2L", t["L"], (b, 0.14, 0.12), (x1 + b / 2, y, z + 0.06))]
    for bone, xa, w, n, dz in (("Wing1L", x0, a, 3, 0.0), ("Wing2L", x1, b, 4, 0.06)):
        fw = w / n
        for i in range(n):
            fx = xa + fw * (i + 0.5)
            ln = 0.34 + 0.08 * i + (0.12 if bone == "Wing2L" else 0)
            for r in range(rows):
                col = t["M"] if r == 0 else (t["S"] if r == 1 else tip)
                h = ln / rows + 0.04
                zc = z + dz - 0.07 - h / 2 - r * (ln / rows)
                if r == rows - 1:
                    parts.append(P(bone, tip, (fw - 0.03, 0.08, h), (fx, y + 0.01 * r, zc), stud=not tip_plain))
                else:
                    parts.append(P(bone, col, (fw - 0.03, 0.08, h), (fx, y + 0.01 * r, zc)))
    bones = {"Wing1L": ("Body", inner_pivot), "Wing2L": ("Wing1L", (x1, y, z))}
    return bones, parts


def shard(bone, c_main, c_tip, base, h, w, rot=(0, 0, 0), glow=False):
    """crystal shard: a column that narrows to a lighter tip, tilted by rot (degrees) around its base"""
    import math
    from mathutils import Euler, Vector
    R = Euler([math.radians(a) for a in rot]).to_matrix()
    mk = G if glow else P
    out = []
    for c, sz, dz in ((c_main, (w, w, h * 0.6), h * 0.3), (c_tip, (w * 0.62, w * 0.62, h * 0.32), h * 0.74),
                      (c_tip, (w * 0.3, w * 0.3, h * 0.16), h * 0.96)):
        pos = Vector(base) + R @ Vector((0, 0, dz))
        out.append(mk(bone, c, sz, tuple(pos), R.copy()))
    return out


def claws(bone, color, x, y, z, n=3, gap=0.08, s=0.05):
    """little claws in a row along x at the front of a paw / hand"""
    return [P(bone, color, (s, s * 1.2, s * 1.2), (x + (i - (n - 1) / 2) * gap, y, z), stud=False) for i in range(n)]


def rot(parts, angle, pivot, axis="Y"):
    """rotate a part list about an axis through pivot (degrees): raise wings, lean a body"""
    import math
    from mathutils import Euler, Matrix, Vector
    m = Matrix.Rotation(math.radians(angle), 3, axis)
    out = []
    for p in parts:
        r = p["rot"]
        base = r if isinstance(r, Matrix) else (Euler([math.radians(a) for a in r]).to_matrix() if r else Matrix.Identity(3))
        pos = m @ (Vector(p["pos"]) - Vector(pivot)) + Vector(pivot)
        out.append(dict(p, pos=tuple(pos), rot=m @ base))
    return out


# ================================================================== Shock Egg
def imp():
    """Imp (original WINGED_IMP): hunched little gargoyle, long arms with big clawed hands on the ground, crouched
    legs, big raised bat wings, curled horns, pointed ears, spade tail (flies)"""
    t, mem = T("#8e2f3a"), "#c8465a"
    horn, horn_d, claw = "#efe0bf", "#b9a37a", "#f4ead2"
    bones = {"Body": (None, (0, 0, 0.75)), "Head": ("Body", (0, -0.25, 1.2)), "HornL": ("Head", (0.3, -0.35, 1.85)),
             "ArmL": ("Body", (0.42, -0.1, 1.05)), "HandL": ("ArmL", (0.56, -0.22, 0.62)), "FootL": ("Body", (0.22, 0.05, 0.5)),
             "Tail1": ("Body", (0, 0.3, 0.6)), "Tail2": ("Tail1", (0, 0.8, 0.5))}
    wb, wp = bat_wing(t["D"], mem, shade(mem, 0.72), (0.28, 0.32, 1.1), span=(0.8, 0.78), y=0.32, z=1.45, claw=horn)
    wp += [P("Wing1L", t["D"], (0.06, 0.08, 0.5), (0.28 + 0.8 * 0.55, 0.32, 1.2)),
           P("Wing2L", t["D"], (0.06, 0.08, 0.56), (1.08 + 0.78 * 0.42, 0.32, 1.26))]
    wp = rot(wp, -28, (0.28, 0.32, 1.1))                                       # wings raised up and back
    bones.update(wb)
    parts = [P("Body", t["M"], (0.82, 0.6, 0.62), (0, -0.05, 0.98), (14, 0, 0)),     # chest leaning forward
             P("Body", t["L"], (0.66, 0.46, 0.08), (0, 0.0, 1.31), (14, 0, 0)),
             P("Body", t["S"], (0.6, 0.5, 0.34), (0, 0.06, 0.58)),                      # hips
             P("Tail1", t["D"], (0.12, 0.55, 0.12), (0, 0.55, 0.55), (15, 0, 0)),
             P("Tail2", t["L"], (0.34, 0.08, 0.34), (0, 0.9, 0.46), (0, 45, 0)),
             P("Tail2", t["M"], (0.18, 0.1, 0.18), (0, 0.9, 0.46), (0, 45, 0))]
    for z in (0.78, 0.92, 1.06):
        parts.append(D("Body", "#e0805e", (0.44, 0.04, 0.1), (0, -0.37 + (z - 0.78) * 0.25, z), (14, 0, 0)))
    parts += loaf("Head", t, (0.86, 0.74, 0.7), (0, -0.4, 1.5), under=False)
    parts += [P("Head", t["S"], (0.5, 0.2, 0.24), (0, -0.85, 1.32)),
              D("Head", INK, (0.07, 0.03, 0.05), (0.1, -0.955, 1.38)), D("Head", INK, (0.07, 0.03, 0.05), (-0.1, -0.955, 1.38)),
              D("Head", WHITE, (0.08, 0.05, 0.13), (0.14, -0.95, 1.2)), D("Head", WHITE, (0.08, 0.05, 0.13), (-0.14, -0.95, 1.2))]
    side = [P("HornL", horn, (0.2, 0.2, 0.18), (0.3, -0.35, 1.94)),
            P("HornL", horn, (0.16, 0.16, 0.16), (0.42, -0.3, 2.08)),
            P("HornL", horn_d, (0.12, 0.12, 0.12), (0.52, -0.38, 2.2)),
            P("HornL", claw, (0.08, 0.08, 0.08), (0.56, -0.48, 2.27)),
            D("Head", t["D"], (0.32, 0.05, 0.08), (0.18, -0.775, 1.8), (0, -14, 0)),
            P("Head", t["M"], (0.12, 0.2, 0.24), (0.49, -0.38, 1.56)),
            P("Head", t["M"], (0.1, 0.14, 0.16), (0.57, -0.36, 1.72)),
            P("Head", t["L"], (0.06, 0.1, 0.12), (0.63, -0.34, 1.85)),
            P("ArmL", t["M"], (0.22, 0.24, 0.42), (0.52, -0.14, 0.86)),                 # long arms
            P("HandL", t["S"], (0.2, 0.22, 0.34), (0.58, -0.24, 0.44)),
            P("HandL", t["D"], (0.3, 0.32, 0.14), (0.6, -0.3, 0.14)),
            *claws("HandL", claw, 0.6, -0.47, 0.1, n=3, gap=0.09),
            P("FootL", t["S"], (0.26, 0.34, 0.3), (0.24, 0.08, 0.32)),
            P("FootL", t["D"], (0.3, 0.4, 0.12), (0.24, -0.02, 0.06)),
            *claws("FootL", claw, 0.24, -0.23, 0.06, n=2, gap=0.13)]
    parts += mirror(side + wp)
    parts += eyes("Head", 0.21, 1.6, -0.775, s=0.22, frame="#3a0d14")
    return mirror_bones(bones), parts


def rumblepaw():
    """Rumblepaw (original crystal lizard): long, low lizard with sprawled legs, flat wide head, long tapering tail,
    hot-pink and lilac crystal shards down the spine, navy belly, red eyes"""
    t, navy, lil, pink, red = T("#374ab4"), "#1a2f6e", "#7445bc", "#fe2a9a", "#ff2a2a"
    bones = {"Body": (None, (0, 0.1, 0.45)), "Head": ("Body", (0, -0.62, 0.5)),
             "LegFL": ("Body", (0.42, -0.42, 0.42)), "LegBL": ("Body", (0.42, 0.62, 0.42)),
             "Tail1": ("Body", (0, 0.85, 0.42)), "Tail2": ("Tail1", (0, 1.4, 0.38)), "Tail3": ("Tail2", (0, 1.9, 0.32))}
    parts = loaf("Body", t, (0.86, 1.5, 0.44), (0, 0.1, 0.46), side=True)
    parts += [P("Body", navy, (0.66, 1.3, 0.06), (0, 0.1, 0.18)),
              P("Tail1", t["M"], (0.5, 0.6, 0.34), (0, 1.12, 0.42)),
              P("Tail1", t["L"], (0.38, 0.5, 0.05), (0, 1.12, 0.61)),
              P("Tail2", t["S"], (0.34, 0.55, 0.24), (0, 1.66, 0.37)),
              P("Tail3", t["D"], (0.2, 0.5, 0.15), (0, 2.16, 0.31))]
    parts += loaf("Head", t, (0.98, 0.8, 0.5), (0, -0.95, 0.55), under=False)
    parts += [P("Head", t["S"], (0.78, 0.3, 0.22), (0, -1.45, 0.42)),                      # wide flat snout
              P("Head", navy, (0.84, 0.95, 0.1), (0, -1.05, 0.27)),
              D("Head", INK, (0.07, 0.03, 0.05), (0.15, -1.605, 0.46)), D("Head", INK, (0.07, 0.03, 0.05), (-0.15, -1.605, 0.46)),
              D("Head", "#ff8fb1", (0.5, 0.03, 0.035), (0, -1.605, 0.35))]
    for i, y in enumerate((-0.4, -0.05, 0.3, 0.65)):
        parts += shard("Body", pink, "#ffb3dc", (0, y, 0.75), 0.48 - i * 0.05, 0.22, rot=(-15, 0, 0))
    parts += shard("Head", pink, "#ffb3dc", (0, -0.75, 0.86), 0.36, 0.2, rot=(-25, 0, 0))
    parts += shard("Tail1", lil, "#c9a7ff", (0, 1.1, 0.64), 0.3, 0.18, rot=(-25, 0, 0))
    parts += shard("Tail2", pink, "#ffb3dc", (0, 1.66, 0.49), 0.22, 0.14, rot=(-30, 0, 0))
    parts += shard("Tail3", lil, "#c9a7ff", (0, 2.42, 0.31), 0.24, 0.14, rot=(-80, 0, 0))
    side = [D("Body", lil, (0.04, 1.0, 0.08), (0.495, 0.1, 0.5)),
            *shard("Body", lil, "#c9a7ff", (0.3, -0.2, 0.72), 0.28, 0.15, rot=(-10, 25, 0)),
            *shard("Body", lil, "#c9a7ff", (0.3, 0.45, 0.72), 0.26, 0.15, rot=(-10, 25, 0)),
            *shard("Head", lil, "#c9a7ff", (0.4, -0.7, 0.8), 0.24, 0.13, rot=(0, 35, 0)),
            P("Head", t["M"], (0.12, 0.3, 0.2), (0.53, -0.85, 0.46))]
    for b, y in (("LegFL", -0.42), ("LegBL", 0.62)):                                     # sprawled legs
        side += [P(b, t["S"], (0.32, 0.24, 0.2), (0.56, y, 0.38)),
                 P(b, t["M"], (0.22, 0.24, 0.32), (0.7, y, 0.18)),
                 P(b, navy, (0.32, 0.36, 0.08), (0.72, y - 0.05, 0.04)),
                 *claws(b, WHITE, 0.72, y - 0.25, 0.04, n=3, gap=0.1)]
    parts += mirror(side)
    parts += eyes("Head", 0.24, 0.68, -1.35, s=0.22, frame=red)
    return mirror_bones(bones), parts


def cerbero():
    """Cerbero (original Cerberus mesh): tall, lean guard hound (long legs, deep chest, narrow waist), long snout,
    tall pointed ears, red eyes, white fangs, big spiked gold collar, short whip tail"""
    t, ruff, gold, spike, fang, red = T("#22303e"), T("#141d27"), "#efb838", "#e7e7ec", "#f8f8f8", "#ff2a2a"
    bones = {"Body": (None, (0, 0.1, 1.15)), "Head": ("Body", (0, -0.5, 1.45)), "EarL": ("Head", (0.24, -0.6, 2.05)),
             "LegFL": ("Body", (0.24, -0.3, 0.95)), "LegBL": ("Body", (0.24, 0.55, 0.95)), "Tail1": ("Body", (0, 0.78, 1.3))}
    parts = [P("Body", t["M"], (0.72, 0.62, 0.62), (0, -0.25, 1.15)),                        # deep chest
             P("Body", t["L"], (0.6, 0.5, 0.06), (0, -0.25, 1.49)),
             P("Body", t["S"], (0.56, 0.62, 0.42), (0, 0.33, 1.22)),                         # narrow waist
             P("Body", t["M"], (0.66, 0.4, 0.5), (0, 0.6, 1.2)),                             # haunches
             P("Body", t["L"], (0.5, 0.14, 0.4), (0, -0.57, 1.05)),                          # chest blaze
             P("Tail1", t["D"], (0.12, 0.12, 0.42), (0, 0.84, 1.48), (-25, 0, 0))]
    parts += loaf("Head", t, (0.8, 0.72, 0.7), (0, -0.62, 1.82), under=False)
    parts += [P("Head", t["S"], (0.42, 0.42, 0.28), (0, -1.15, 1.62)),                       # long snout
              P("Head", t["L"], (0.34, 0.38, 0.06), (0, -1.15, 1.79)),
              D("Head", INK, (0.16, 0.04, 0.1), (0, -1.37, 1.7)),
              D("Head", "#c94a5a", (0.24, 0.03, 0.04), (0, -1.37, 1.52)),
              D("Head", fang, (0.06, 0.04, 0.13), (0.12, -1.365, 1.45)), D("Head", fang, (0.06, 0.04, 0.13), (-0.12, -1.365, 1.45)),
              P("Body", gold, (0.92, 0.82, 0.18), (0, -0.48, 1.48), (25, 0, 0)),             # big collar
              P("Body", shade(gold, 0.75), (0.94, 0.84, 0.05), (0, -0.46, 1.38), (25, 0, 0)),
              D("Body", red, (0.16, 0.03, 0.16), (0, -0.92, 1.36), (25, 0, 0))]
    parts += [P("Body", spike, (0.1, 0.16, 0.1), (x, -0.93, 1.48), stud=False) for x in (-0.25, 0.25)]
    side = [P("EarL", t["M"], (0.22, 0.18, 0.3), (0.24, -0.6, 2.2)),
            P("EarL", t["M"], (0.16, 0.16, 0.24), (0.25, -0.6, 2.46)),
            P("EarL", t["L"], (0.08, 0.1, 0.14), (0.26, -0.6, 2.64)),
            D("EarL", "#5b6aa8", (0.12, 0.03, 0.3), (0.24, -0.705, 2.3)),
            P("Body", spike, (0.16, 0.1, 0.1), (0.48, -0.48, 1.5), (25, 0, 0), stud=False),
            P("Body", spike, (0.16, 0.1, 0.1), (0.3, -0.2, 1.66), (25, 0, 0), stud=False)]
    for b, y in (("LegFL", -0.3), ("LegBL", 0.55)):                                       # long legs
        side += [P(b, t["S"], (0.22, 0.24, 0.58), (0.24, y, 0.66)),
                 P(b, t["M"], (0.18, 0.2, 0.36), (0.24, y + 0.03, 0.24)),
                 P(b, t["L"], (0.26, 0.32, 0.1), (0.24, y - 0.04, 0.05)),
                 *claws(b, spike, 0.24, y - 0.22, 0.05, n=2, gap=0.12)]
    # the two side heads (Cerberus): smaller copies on their own necks, turned outward
    x0 = 0.46
    head = loaf("HeadL", t, (0.6, 0.56, 0.54), (x0, -0.48, 1.66), under=False)
    head += [P("HeadL", t["S"], (0.32, 0.34, 0.22), (x0, -0.9, 1.52)),
             P("HeadL", t["L"], (0.26, 0.3, 0.05), (x0, -0.9, 1.655)),
             D("HeadL", INK, (0.12, 0.04, 0.08), (x0, -1.075, 1.58)),
             D("HeadL", fang, (0.05, 0.04, 0.11), (x0 + 0.09, -1.07, 1.4)),
             D("HeadL", fang, (0.05, 0.04, 0.11), (x0 - 0.09, -1.07, 1.4)),
             P("HeadL", t["M"], (0.16, 0.14, 0.24), (x0 + 0.17, -0.48, 2.04)),
             P("HeadL", t["L"], (0.08, 0.1, 0.14), (x0 + 0.18, -0.48, 2.22)),
             P("HeadL", t["M"], (0.16, 0.14, 0.24), (x0 - 0.17, -0.48, 2.04)),
             P("HeadL", t["L"], (0.08, 0.1, 0.14), (x0 - 0.18, -0.48, 2.22)),
             P("Body", t["S"], (0.3, 0.3, 0.36), (0.34, -0.42, 1.42), (0, 0, 20))]
    head += [dict(p, pos=(p["pos"][0] + x0, p["pos"][1], p["pos"][2]), bone="HeadL")
             for p in eyes("HeadL", 0.14, 1.74, -0.76, s=0.17, cheek=False, frame=red)]
    side += rot(head, 30, (0.34, -0.42, 1.5), "Z")
    bones["HeadL"] = ("Body", (0.34, -0.42, 1.5))
    parts += mirror(side)
    parts += eyes("Head", 0.19, 1.97, -0.98, s=0.22, frame=red)
    return mirror_bones(bones), parts


def rock_golem():
    """Rock Golem (original): squat stone turtle-beast, layered sandstone shell of boulders, glowing teal crystals,
    gold brow plate, wheat tusks, club tail"""
    t, sh, teal, gold, wheat = T("#a8987e"), T("#c49a62"), "#3cdcd2", "#e2be84", "#ece2c8"
    rim, dark = "#7a6e5f", "#6e553c"
    bones, parts, g = quad(t, 1.3, 1.4, 0.5, 0.3, (0.85, 0.7, 0.62), head_z=-0.1)
    bones.update({"Tail1": ("Body", (0, g["back"], g["bz"])), "Tail2": ("Tail1", (0, g["back"] + 0.42, g["bz"]))})
    fy, hz, top = g["fy"], g["hz"], g["top"]
    parts += [P("Head", t["S"], (0.58, 0.18, 0.26), (0, fy - 0.08, hz - 0.12)),
              D("Head", INK, (0.06, 0.03, 0.05), (0.1, fy - 0.175, hz - 0.06)), D("Head", INK, (0.06, 0.03, 0.05), (-0.1, fy - 0.175, hz - 0.06)),
              P("Head", gold, (0.7, 0.2, 0.12), (0, fy + 0.05, g["htop"] - 0.02)),               # brow plate
              G("Head", teal, (0.16, 0.06, 0.16), (0, fy - 0.02, g["htop"] - 0.02), (0, 45, 0)),  # forehead gem
              P("Tail1", t["S"], (0.3, 0.46, 0.26), (0, g["back"] + 0.2, g["bz"] - 0.02)),
              P("Tail2", rim, (0.48, 0.42, 0.42), (0, g["back"] + 0.6, g["bz"])),
              P("Tail2", sh["L"], (0.34, 0.3, 0.08), (0, g["back"] + 0.6, g["bz"] + 0.25))]
    # shell: dark rim, mid layer, boulder lumps of 3 tones, teal crystals between
    parts += [P("Body", rim, (1.42, 1.5, 0.14), (0, 0.1, top + 0.06)),
              P("Body", dark, (1.44, 1.52, 0.04), (0, 0.1, top - 0.02))]
    parts += loaf("Body", sh, (1.2, 1.25, 0.3), (0, 0.1, top + 0.28), under=False)
    lumps = [(0.0, 0.1, 0.62, 0.5), (0.36, -0.2, 0.36, 0.34), (-0.36, -0.2, 0.36, 0.34), (0.38, 0.38, 0.36, 0.32),
             (-0.38, 0.38, 0.36, 0.32), (0, -0.38, 0.34, 0.3), (0, 0.55, 0.34, 0.28)]
    for i, (x, y, s, h) in enumerate(lumps):
        c = (sh["L"], "#d6ac70", "#8c7e6c")[i % 3]
        parts.append(P("Body", c, (s, s, h), (x, y, top + 0.43 + h / 2 - 0.1)))
        parts.append(D("Body", dark, (s * 0.5, 0.03, 0.04), (x, y - s / 2 - 0.015, top + 0.39 + h * 0.3)))
    for x, y in ((0.22, -0.05), (-0.22, 0.25), (0.05, 0.42)):
        parts += shard("Body", teal, "#a8fff6", (x, y, top + 0.55), 0.3, 0.12, rot=(0, 0, 0), glow=True)
    side = [P("Head", wheat, (0.1, 0.12, 0.22), (0.24, fy - 0.12, hz - 0.3)),                 # tusks
            P("Head", wheat, (0.07, 0.08, 0.1), (0.24, fy - 0.15, hz - 0.45)),
            P("Tail2", "#8c7e6c", (0.12, 0.12, 0.16), (0.27, g["back"] + 0.6, g["bz"])),
            *claws("LegFL", wheat, g["lx"], g["front"] + 0.22 - 0.24, 0.05, n=3, gap=0.1),
            *claws("LegBL", wheat, g["lx"], g["back"] - 0.22 - 0.24, 0.05, n=3, gap=0.1)]
    parts += mirror(side)
    parts += eyes("Head", 0.2, hz + 0.08, fy, s=0.22, frame="#1f6f6a")
    return bones, parts


def angel():
    """Withered Angel (original): small hooded angel in a bell-shaped smoky robe with a ragged hem, big drooping dark
    feather wings with glowing teal tips plus a small lower pair, teal halo, gem and cuffs (flies)"""
    t, robe, wing, teal = T("#8a8aa0"), T("#545466"), T("#3d3d4a"), "#2cff96"
    bones = {"Body": (None, (0, 0, 0.8)), "Head": ("Body", (0, 0, 1.25)), "Crown": ("Head", (0, 0, 2.3)),
             "ArmL": ("Body", (0.3, 0, 1.15))}
    wb, wp = feather_wing(wing, teal, (0.22, 0.26, 1.2), span=(0.85, 1.0), y=0.26, z=1.55, tip_plain=True)
    wp = rot(wp, -18, (0.22, 0.26, 1.2))
    low = feather_wing(wing, teal, (0.22, 0.3, 0.8), span=(0.5, 0.5), y=0.3, z=0.95, rows=2, tip_plain=True)[1]
    wp += [dict(p, bone="Body") for p in rot(low, 20, (0.22, 0.3, 0.8))]
    bones.update(wb)
    parts = [P("Body", robe["L"], (0.5, 0.44, 0.3), (0, 0, 1.12)),                           # bell robe tiers
             P("Body", robe["M"], (0.64, 0.56, 0.3), (0, 0, 0.84)),
             P("Body", robe["S"], (0.78, 0.68, 0.28), (0, 0, 0.56)),
             G("Body", teal, (0.66, 0.58, 0.05), (0, 0, 0.71)),
             G("Body", teal, (0.14, 0.05, 0.14), (0, -0.245, 1.1), (0, 45, 0), outline=False)]
    for i, x in enumerate((-0.33, -0.165, 0, 0.165, 0.33)):
        parts.append(P("Body", robe["D"], (0.15, 0.68, 0.14 + 0.08 * (i % 2)), (x, 0, 0.36 - 0.04 * (i % 2))))
    parts += loaf("Head", t, (0.8, 0.72, 0.72), (0, -0.02, 1.64), under=False)
    parts += [P("Head", robe["D"], (0.9, 0.56, 0.3), (0, 0.12, 1.98)),
              P("Head", robe["D"], (0.9, 0.2, 0.7), (0, 0.33, 1.64)),
              P("Head", robe["D"], (0.66, 0.26, 0.12), (0, -0.25, 2.1)),
              P("Head", robe["D"], (0.36, 0.2, 0.18), (0, 0.2, 2.18)),
              G("Crown", teal, (0.66, 0.1, 0.07), (0, 0.28, 2.42)), G("Crown", teal, (0.66, 0.1, 0.07), (0, -0.28, 2.42)),
              G("Crown", teal, (0.1, 0.46, 0.07), (0.28, 0, 2.42)), G("Crown", teal, (0.1, 0.46, 0.07), (-0.28, 0, 2.42))]
    parts += mirror([P("ArmL", robe["M"], (0.18, 0.2, 0.36), (0.36, -0.05, 0.98)),
                     G("ArmL", teal, (0.2, 0.22, 0.05), (0.36, -0.05, 0.81)),
                     P("ArmL", t["L"], (0.14, 0.16, 0.1), (0.36, -0.05, 0.74)),
                     P("Head", robe["D"], (0.1, 0.46, 0.56), (0.45, 0.05, 1.64))] + wp)
    parts += eyes("Head", 0.17, 1.64, -0.38, s=0.21, frame="#1b8f63")
    return mirror_bones(bones), parts


# ================================================================== Chaos Egg
def vamp_bat():
    """Bat (Chaos): vampire bat, charcoal-plum body, tall ears with crimson insides, high crimson cape collar, long
    fangs, red eyes, crimson membrane wings held high with dark finger bones, white claws (flies)"""
    t, mem, cape = T("#3d2a4e"), "#c22a44", "#8e1428"
    bones = {"Body": (None, (0, 0, 1.0)), "Head": ("Body", (0, 0, 1.3)), "EarL": ("Head", (0.28, 0, 2.0)),
             "FootL": ("Body", (0.16, 0, 0.62))}
    wb, wp = bat_wing(t["D"], mem, shade(mem, 0.7), (0.36, 0.15, 1.2), span=(0.74, 0.74), y=0.15, z=1.55, claw="#f4e9ff")
    wp += [P("Wing1L", t["D"], (0.06, 0.08, 0.48), (0.36 + 0.74 * 0.55, 0.15, 1.29)),
           P("Wing2L", t["D"], (0.06, 0.08, 0.52), (1.1 + 0.74 * 0.42, 0.15, 1.35))]
    wp = rot(wp, -22, (0.36, 0.15, 1.2))
    bones.update(wb)
    parts = loaf("Body", t, (0.72, 0.6, 0.6), (0, 0.05, 1.0), side=True)
    parts += [D("Body", t["L"], (0.4, 0.04, 0.38), (0, -0.27, 0.98)),
              P("Body", cape, (0.9, 0.7, 0.14), (0, 0.05, 1.32)),                               # cape collar
              P("Body", cape, (0.9, 0.12, 0.4), (0, 0.38, 1.5)),
              P("Body", shade(cape, 1.3), (0.9, 0.04, 0.4), (0, 0.32, 1.5))]
    parts += loaf("Head", t, (0.95, 0.82, 0.74), (0, -0.05, 1.74), under=False)
    parts += [P("Head", t["L"], (0.4, 0.14, 0.18), (0, -0.5, 1.54)),
              D("Head", "#ff8fb1", (0.12, 0.03, 0.07), (0, -0.575, 1.58)),
              D("Head", WHITE, (0.07, 0.04, 0.16), (0.11, -0.56, 1.38)), D("Head", WHITE, (0.07, 0.04, 0.16), (-0.11, -0.56, 1.38)),
              P("Head", t["D"], (0.4, 0.3, 0.1), (0, -0.2, 2.15)),
              P("Head", t["D"], (0.14, 0.14, 0.12), (0, -0.35, 2.24))]                         # widow's peak
    side = [P("EarL", t["M"], (0.26, 0.2, 0.36), (0.3, 0, 2.28)),
            P("EarL", t["M"], (0.2, 0.18, 0.3), (0.34, 0, 2.6)),
            P("EarL", t["L"], (0.1, 0.14, 0.2), (0.38, 0, 2.84)),
            D("EarL", mem, (0.14, 0.03, 0.44), (0.32, -0.105, 2.4)),
            P("FootL", t["D"], (0.14, 0.18, 0.22), (0.16, 0.05, 0.62)),
            *claws("FootL", "#f4e9ff", 0.16, 0.05, 0.47, n=2, gap=0.08, s=0.06)]
    parts += mirror(side + wp)
    parts += eyes("Head", 0.22, 1.76, -0.46, s=0.24, frame="#ff2a2a")
    return mirror_bones(bones), parts


def evil_wolf():
    """Evil Wolf (original sitting wolf): black-maroon wolf sitting up on its haunches, spiky mane, glowing red eyes,
    long fangs, tail curled around its paws with a red tip"""
    t, mane, red = T("#4a1424"), T("#2a0a14"), "#ff3b4a"
    bones = {"Body": (None, (0, 0.15, 0.7)), "Head": ("Body", (0, -0.25, 1.4)), "EarL": ("Head", (0.26, -0.3, 2.1)),
             "LegFL": ("Body", (0.22, -0.25, 0.85)), "LegBL": ("Body", (0.34, 0.3, 0.5)),
             "Tail1": ("Body", (0, 0.6, 0.2)), "Tail2": ("Tail1", (0.3, 0.6, 0.12))}
    parts = [P("Body", t["M"], (0.78, 0.62, 0.9), (0, 0.0, 0.92), (-12, 0, 0)),               # upright torso
             P("Body", t["L"], (0.5, 0.14, 0.5), (0, -0.33, 0.9), (-12, 0, 0)),
             P("Body", mane["M"], (0.96, 0.72, 0.42), (0, -0.05, 1.32)),                        # mane collar
             P("Body", mane["L"], (0.7, 0.56, 0.12), (0, -0.05, 1.56)),
             P("Tail1", mane["M"], (0.3, 0.5, 0.24), (0.12, 0.62, 0.14)),
             P("Tail2", mane["L"], (0.5, 0.28, 0.24), (0.45, 0.4, 0.14)),
             P("Tail2", red, (0.22, 0.28, 0.24), (0.76, 0.26, 0.14))]
    parts += spikes("Body", mane["M"], (-0.05, 0.25), 1.58, s=0.2)
    parts += loaf("Head", t, (0.82, 0.74, 0.72), (0, -0.32, 1.8), under=False)
    parts += [P("Head", t["S"], (0.44, 0.38, 0.3), (0, -0.85, 1.6)),
              P("Head", t["L"], (0.36, 0.34, 0.06), (0, -0.85, 1.78)),
              D("Head", INK, (0.16, 0.04, 0.1), (0, -1.05, 1.68)),
              D("Head", WHITE, (0.06, 0.04, 0.16), (0.12, -1.045, 1.45)), D("Head", WHITE, (0.06, 0.04, 0.16), (-0.12, -1.045, 1.45)),
              D("Head", mane["D"], (0.3, 0.04, 0.03), (0, -1.05, 1.56))]
    parts += spikes("Head", mane["M"], (-0.15, 0.0), 2.19, s=0.16)
    side = [P("EarL", t["M"], (0.22, 0.18, 0.3), (0.26, -0.3, 2.3)),
            P("EarL", mane["M"], (0.14, 0.14, 0.18), (0.27, -0.3, 2.53)),
            D("EarL", red, (0.12, 0.03, 0.2), (0.26, -0.395, 2.28)),
            P("Head", mane["M"], (0.14, 0.4, 0.34), (0.45, -0.2, 1.68)),
            P("Head", mane["M"], (0.1, 0.22, 0.18), (0.53, -0.15, 1.5)),
            P("LegFL", t["S"], (0.22, 0.24, 0.72), (0.22, -0.28, 0.42)),                         # straight front legs
            P("LegFL", t["L"], (0.28, 0.34, 0.1), (0.22, -0.33, 0.05)),
            *claws("LegFL", mane["D"], 0.22, -0.52, 0.05, n=3, gap=0.08),
            P("LegBL", t["M"], (0.36, 0.62, 0.44), (0.36, 0.22, 0.26)),                          # sitting haunches
            P("LegBL", t["L"], (0.3, 0.4, 0.1), (0.38, -0.02, 0.05)),
            *claws("LegBL", mane["D"], 0.38, -0.24, 0.05, n=3, gap=0.08)]
    parts += mirror(side)
    parts += eyes("Head", 0.2, 1.96, -0.69, s=0.22, frame=red)
    return mirror_bones(bones), parts


def crypt_golem():
    """Crypt Golem (original): hunched stone gorilla-golem, huge shoulders, long arms with fists on the ground (the
    right one a big glowing purple crystal), small dark head sunk low in front, short legs, crystals on the back"""
    t, dk, hd, glow = T("#675e6a"), T("#4b4355"), T("#302b36"), "#b15ff9"
    bones = {"Body": (None, (0, 0.1, 1.0)), "Head": ("Body", (0, -0.4, 1.35)),
             "ArmL": ("Body", (0.7, -0.05, 1.45)), "HandL": ("ArmL", (0.85, -0.25, 0.7)),
             "ArmR": ("Body", (-0.7, -0.05, 1.45)), "HandR": ("ArmR", (-0.88, -0.25, 0.7)),
             "LegFL": ("Body", (0.3, 0.3, 0.55)), "LegFR": ("Body", (-0.3, 0.3, 0.55))}
    parts = [P("Body", t["M"], (1.3, 0.95, 0.85), (0, 0.05, 1.22), (18, 0, 0)),             # hunched chest
             P("Body", t["L"], (1.1, 0.7, 0.08), (0, 0.15, 1.66), (18, 0, 0)),
             P("Body", dk["M"], (0.9, 0.7, 0.45), (0, 0.32, 0.72)),                           # hips
             G("Body", glow, (0.06, 0.03, 0.4), (0.2, -0.47, 1.12), (18, 0, 0), outline=False),
             G("Body", glow, (0.24, 0.03, 0.06), (0.12, -0.44, 0.96), (18, 0, 0), outline=False),
             G("Body", glow, (0.06, 0.03, 0.3), (-0.25, -0.47, 1.22), (18, 0, 0), outline=False)]
    for x, y, h in ((0.35, 0.35, 0.45), (-0.3, 0.42, 0.38), (0.0, 0.2, 0.55)):
        parts += [P("Body", dk["M"], (0.26, 0.26, 0.2), (x, y, 1.72))]
        parts += shard("Body", glow, "#e2b8ff", (x, y, 1.8), h, 0.15, rot=(-15, 0, 0), glow=True)
    parts += loaf("Head", hd, (0.6, 0.55, 0.48), (0, -0.55, 1.42), under=False)
    parts += [P("Head", dk["D"], (0.7, 0.2, 0.1), (0, -0.78, 1.62))]
    parts += [P("ArmL", dk["M"], (0.62, 0.66, 0.5), (0.82, 0.0, 1.55)),                     # shoulders
              P("ArmR", dk["M"], (0.68, 0.7, 0.54), (-0.85, 0.0, 1.55)),
              P("ArmL", t["M"], (0.42, 0.46, 0.6), (0.86, -0.12, 1.05)),
              P("ArmR", t["M"], (0.46, 0.5, 0.6), (-0.9, -0.12, 1.05)),
              G("ArmR", glow, (0.48, 0.05, 0.3), (-0.9, -0.38, 1.05), outline=False),
              P("HandL", t["L"], (0.5, 0.55, 0.46), (0.88, -0.3, 0.26)),                     # fists on the ground
              D("HandL", dk["D"], (0.4, 0.03, 0.06), (0.88, -0.585, 0.34)),
              P("HandR", dk["M"], (0.66, 0.7, 0.56), (-0.95, -0.3, 0.3)),
              G("HandR", glow, (0.5, 0.05, 0.42), (-0.95, -0.66, 0.3), outline=False),
              G("HandR", glow, (0.05, 0.5, 0.42), (-1.285, -0.3, 0.3), outline=False),
              P("HandR", t["S"], (0.3, 0.34, 0.4), (-0.92, -0.2, 0.7)),
              P("HandL", t["S"], (0.28, 0.32, 0.36), (0.87, -0.2, 0.66)),
              P("LegFL", dk["S"], (0.38, 0.42, 0.42), (0.3, 0.32, 0.27)), P("LegFL", dk["D"], (0.44, 0.52, 0.1), (0.3, 0.28, 0.05)),
              P("LegFR", dk["S"], (0.38, 0.42, 0.42), (-0.3, 0.32, 0.27)), P("LegFR", dk["D"], (0.44, 0.52, 0.1), (-0.3, 0.28, 0.05))]
    parts += shard("HandR", glow, "#e2b8ff", (-1.05, -0.2, 0.58), 0.42, 0.18, rot=(0, -25, 0), glow=True)
    parts += shard("HandR", glow, "#e2b8ff", (-0.8, -0.1, 0.58), 0.3, 0.14, rot=(15, 15, 0), glow=True)
    parts += eyes("Head", 0.14, 1.42, -0.825, s=0.17, cheek=False, frame=glow)
    return bones, parts


def hellhound():
    """Hellhound (original): stocky lava bulldog-hound, huge wide head and underbite jaw with glowing teeth, mane of
    glowing orange flame shards around the neck, short thick legs, cracked brown hide, fire tail"""
    t, spk, teeth, eye, fire, hot = T("#503e37"), "#ff8a3a", "#ff7a2a", "#ffb45a", "#ff5a1f", "#ffd23a"
    bones, parts, g = quad(t, 1.15, 1.3, 0.7, 0.36, (1.15, 0.85, 0.82), head_z=0.05, paw=t["D"], neck=0.25)
    bones.update({"Tail1": ("Body", (0, g["back"], g["top"] - 0.1)), "Tail2": ("Tail1", (0, g["back"] + 0.35, g["top"] + 0.1))})
    fy, hz, top = g["fy"], g["hz"], g["top"]
    parts += [P("Head", t["S"], (0.95, 0.3, 0.36), (0, fy - 0.1, hz - 0.28)),                  # wide underbite jaw
              G("Head", teeth, (0.8, 0.05, 0.08), (0, fy - 0.255, hz - 0.12), outline=False),
              *[G("Head", teeth, (0.07, 0.05, 0.12), (x, fy - 0.255, hz - 0.03), outline=False) for x in (-0.3, -0.12, 0.12, 0.3)],
              P("Head", t["L"], (0.5, 0.28, 0.16), (0, fy - 0.1, hz - 0.06)),
              D("Head", INK, (0.2, 0.04, 0.08), (0, fy - 0.245, hz - 0.02)),
              P("Head", t["D"], (1.0, 0.2, 0.1), (0, fy + 0.05, g["htop"] - 0.12)),               # heavy brow
              P("Tail1", t["M"], (0.24, 0.42, 0.24), (0, g["back"] + 0.18, top - 0.04), (-30, 0, 0)),
              G("Tail2", fire, (0.4, 0.36, 0.42), (0, g["back"] + 0.42, top + 0.32)),
              G("Tail2", spk, (0.28, 0.26, 0.3), (0, g["back"] + 0.44, top + 0.62)),
              G("Tail2", hot, (0.14, 0.14, 0.18), (0, g["back"] + 0.46, top + 0.82))]
    import math
    for i in range(7):                                                                    # flame mane ring
        a = math.radians(-90 + i * 30)
        x, z = 0.55 * math.sin(a), 0.45 * math.cos(a)
        parts += shard("Body", spk if i % 2 else fire, hot, (x, g["front"] + 0.2, top - 0.15 + z), 0.34, 0.16,
                       rot=(0, math.degrees(a), 0), glow=True)
    for y in (g["front"] + 0.6, g["front"] + 0.95):
        parts += shard("Body", spk, hot, (0, y, top + 0.07), 0.28, 0.16, rot=(-20, 0, 0), glow=True)
    for x, y, s in ((0.25, 0.0, 0.16), (-0.25, 0.3, 0.18), (0.2, 0.5, 0.14)):
        parts.append(G("Body", spk, (s, s, 0.04), (x, y + 0.1, top + 0.085), outline=False))
    side = [G("Body", spk, (0.04, 0.5, 0.06), (g["W"] / 2 + 0.065, 0.2, g["bz"] + 0.05), (25, 0, 0), outline=False),
            G("LegFL", spk, (0.04, 0.12, 0.2), (g["lx"] + 0.17, g["front"] + 0.22, 0.24), outline=False),
            P("Head", t["M"], (0.2, 0.18, 0.22), (0.45, g["hy"] + 0.15, g["htop"] + 0.08)),
            *claws("LegFL", hot, g["lx"], g["front"] + 0.22 - 0.24, 0.05, n=3, gap=0.09),
            *claws("LegBL", hot, g["lx"], g["back"] - 0.22 - 0.24, 0.05, n=3, gap=0.09)]
    parts += mirror(side)
    parts += eyes("Head", 0.24, hz + 0.18, fy, s=0.22, frame=eye)
    return bones, parts


def void_widow():
    """Void Widow (new): round void spider, glowing purple hourglass, 8 jointed legs, fang pincers"""
    t, glow, fang = T("#2d2440"), "#b84aff", "#e8dcff"
    bones = {"Body": (None, (0, 0.1, 0.8)), "Head": ("Body", (0, -0.35, 0.8)),
             "LegFL": ("Body", (0.38, -0.25, 0.7)), "LegBL": ("Body", (0.38, 0.25, 0.7))}
    parts = loaf("Body", t, (1.1, 1.0, 0.75), (0, 0.45, 0.95), side=True)          # abdomen
    parts += [P("Body", t["L"], (0.8, 0.7, 0.14), (0, 0.45, 1.42)),
              G("Body", glow, (0.34, 0.04, 0.12), (0, 0.45, 1.5), outline=False),
              G("Body", glow, (0.14, 0.04, 0.12), (0, 0.45, 1.38), outline=False),
              G("Body", glow, (0.04, 0.4, 0.06), (0, 0.45, 1.505), outline=False),
              G("Body", glow, (0.3, 0.3, 0.05), (0, 0.45, 1.505), (0, 0, 45), outline=False),
              P("Body", t["S"], (0.7, 0.4, 0.5), (0, -0.05, 0.75))]                 # waist
    parts += loaf("Head", t, (0.95, 0.75, 0.68), (0, -0.55, 0.92), under=False)
    parts += [P("Head", fang, (0.12, 0.12, 0.26), (0.14, -0.96, 0.62), (0, 0, 0), stud=False),
              P("Head", fang, (0.12, 0.12, 0.26), (-0.14, -0.96, 0.62), (0, 0, 0), stud=False),
              P("Head", t["S"], (0.4, 0.14, 0.2), (0, -0.96, 0.82))]
    parts += [G("Head", glow, (0.08, 0.04, 0.08), (x, -0.935, 1.18), outline=False) for x in (-0.3, -0.18, 0.18, 0.3)]
    legs = []
    for bone, ys in (("LegFL", (-0.42, -0.12)), ("LegBL", (0.18, 0.46))):
        for i, y in enumerate(ys):
            legs += [P(bone, t["M"], (0.5, 0.14, 0.14), (0.68, y, 0.82), (0, -25, 0)),
                     P(bone, t["S"], (0.14, 0.14, 0.62), (0.95, y, 0.42), (0, -12, 0)),
                     G(bone, glow, (0.16, 0.16, 0.06), (0.97, y, 0.06))]
    parts += mirror(legs)
    parts += eyes("Head", 0.21, 0.95, -0.925, s=0.24, frame=glow)
    return mirror_bones(bones), parts


# ================================================================== Celestial Egg
def griffin():
    """Griffin (original): golden lion body, white eagle head with a small white crest and gold beak, grey-white
    wings with a burnt-orange band, gold eagle talons in front, cocoa tail tuft (flies)"""
    lion, head, beak, band = T("#d7a046"), T("#f3f0e8"), "#f0be2d", "#9e572d"
    bones, parts, g = quad(lion, 1.0, 1.4, 0.66, 0.42, (0.9, 0.85, 0.8), head_z=0.15)
    wb, wp = feather_wing(T("#d7d7d7"), band, (0.4, g["front"] + 0.5, g["top"] - 0.05), span=(0.75, 0.85),
                          y=g["front"] + 0.5, z=g["top"] + 0.18)
    bones.update(mirror_bones(wb))
    bones.update({"Tail1": ("Body", (0, g["back"], g["top"] - 0.15)), "Tail2": ("Tail1", (0, g["back"] + 0.45, g["top"]))})
    fy, hz = g["fy"], g["hz"]
    parts = [dict(p, color={lion["M"]: head["M"], lion["L"]: head["L"], lion["D"]: head["D"]}.get(p["color"], p["color"]))
             if p["bone"] == "Head" else p for p in parts]
    parts = [dict(p, color=beak) if p["bone"].startswith("LegF") and p["size"][2] < 0.2 else p for p in parts]   # front talons
    parts += [P("Head", beak, (0.36, 0.24, 0.24), (0, fy - 0.11, hz - 0.08)),
              P("Head", shade(beak, 0.8), (0.24, 0.18, 0.16), (0, fy - 0.22, hz - 0.22)),
              D("Head", INK, (0.24, 0.03, 0.03), (0, fy - 0.235, hz - 0.12)),
              P("Head", head["L"], (0.2, 0.3, 0.2), (0, g["hy"] + 0.08, g["htop"] + 0.1)),
              P("Head", "#d7d7d7", (0.14, 0.22, 0.16), (0, g["hy"] + 0.22, g["htop"] + 0.24)),
              P("Body", head["M"], (0.84, 0.24, 0.52), (0, g["front"] - 0.05, g["bz"] + 0.05)),
              P("Body", head["M"], (0.6, 0.2, 0.3), (0, g["front"] - 0.1, g["bz"] - 0.2)),
              P("Tail1", lion["S"], (0.14, 0.5, 0.14), (0, g["back"] + 0.22, g["top"] - 0.15)),
              P("Tail2", "#3e3026", (0.28, 0.3, 0.28), (0, g["back"] + 0.55, g["top"] - 0.05)),
              P("Body", "#916c2f", (0.7, 0.5, 0.06), (0, g["back"] - 0.3, g["top"] + 0.03))]
    parts += mirror(wp + [*claws("LegFL", "#3e3026", g["lx"], g["front"] + 0.22 - 0.25, 0.05, n=3, gap=0.09),
                          P("Head", head["M"], (0.1, 0.3, 0.3), (g["hw"] / 2 + 0.04, g["hy"] + 0.18, hz - 0.1))])
    parts += eyes("Head", 0.22, hz + 0.14, fy, s=0.24)
    return bones, parts


def phoenix():
    """Phoenix (original): slim dark-brown fire bird, wings raised high in a V whose feather ends burn orange, long
    flowing flame tail, flame crest, gold beak and feet (flies)"""
    t, wing, belly, gold, flame, hot = T("#5a4038"), T("#6e3a22"), "#8a6a5c", "#ffd23a", "#ff6a1f", "#ffb43a"
    bones = {"Body": (None, (0, 0, 0.9)), "Head": ("Body", (0, -0.1, 1.3)), "Crown": ("Head", (0, -0.05, 2.0)),
             "FootL": ("Body", (0.16, 0, 0.5)), "Tail1": ("Body", (0, 0.3, 0.7)), "Tail2": ("Tail1", (0, 0.75, 0.5))}
    wb, wp = feather_wing(wing, flame, (0.3, 0.15, 1.2), span=(0.9, 1.05), y=0.15, z=1.5, rows=3, tip_plain=True)
    wp = rot(wp, -38, (0.3, 0.15, 1.2))                                                   # V wings
    bones.update(wb)
    parts = [P("Body", t["M"], (0.62, 0.6, 0.72), (0, 0.05, 0.92)),
             P("Body", t["L"], (0.5, 0.48, 0.06), (0, 0.05, 1.31)),
             P("Body", belly, (0.42, 0.06, 0.56), (0, -0.27, 0.9)),
             P("Body", shade(belly, 1.15), (0.26, 0.06, 0.26), (0, -0.28, 1.02))]
    parts += loaf("Head", T("#634c44"), (0.78, 0.7, 0.66), (0, -0.12, 1.66), under=False)
    parts += [P("Head", gold, (0.26, 0.24, 0.16), (0, -0.56, 1.48)),
              P("Head", shade(gold, 0.75), (0.16, 0.16, 0.12), (0, -0.62, 1.38)),
              G("Crown", flame, (0.18, 0.3, 0.3), (0, -0.05, 2.14)), G("Crown", hot, (0.12, 0.2, 0.28), (0, 0.08, 2.38)),
              G("Crown", flame, (0.12, 0.2, 0.22), (0.12, 0.12, 2.12)), G("Crown", flame, (0.12, 0.2, 0.22), (-0.12, 0.12, 2.12)),
              G("Crown", hot, (0.08, 0.12, 0.16), (0, 0.2, 2.56)),
              P("Tail1", t["S"], (0.28, 0.5, 0.2), (0, 0.5, 0.66), (25, 0, 0))]
    for x, lean, ln in ((0, 0, 1.0), (0.22, -18, 0.85), (-0.22, 18, 0.85), (0.4, -30, 0.6), (-0.4, 30, 0.6)):
        streamer = [G("Tail2", flame, (0.16, ln * 0.6, 0.1), (x, 0.75 + ln * 0.3, 0.45)),
                    G("Tail2", hot, (0.1, ln * 0.35, 0.08), (x, 0.75 + ln * 0.75, 0.42))]
        parts += rot(streamer, lean, (0, 0.75, 0.45), "Z")
    parts += mirror([P("FootL", gold, (0.12, 0.12, 0.24), (0.16, 0, 0.38)),
                     P("FootL", shade(gold, 0.75), (0.2, 0.28, 0.08), (0.16, -0.05, 0.24)),
                     *claws("FootL", "#5a1414", 0.16, -0.2, 0.24, n=3, gap=0.06, s=0.04),
                     G("Body", flame, (0.05, 0.4, 0.3), (0.335, 0.1, 0.95), outline=False)] + wp)
    parts += eyes("Head", 0.18, 1.72, -0.47, s=0.22, frame="#5a1414")
    return mirror_bones(bones), parts


def star_unicorn():
    """Star Unicorn (new): white unicorn, pastel cosmic mane + tail (pink, lilac, sky), gold spiral horn, star mark"""
    t, gold, pink, lil, sky = T("#f6f2ff"), "#ffd35a", "#ff9ad6", "#b48cff", "#7ad2ff"
    bones, parts, g = quad(t, 0.95, 1.45, 0.72, 0.6, (0.85, 0.85, 0.82), head_z=0.2, paw=shade(lil, 0.8))
    bones.update({"Horn": ("Head", (0, g["hy"] - 0.1, g["htop"])),
                  "EarL": ("Head", (0.26, g["hy"] + 0.2, g["htop"])),
                  "Tail1": ("Body", (0, g["back"], g["top"] - 0.1)), "Tail2": ("Tail1", (0, g["back"] + 0.35, g["top"] - 0.2))})
    fy, hz, top = g["fy"], g["hz"], g["top"]
    parts += [P("Head", t["S"], (0.52, 0.3, 0.36), (0, fy - 0.13, hz - 0.16)),
              D("Head", "#ff8fb1", (0.08, 0.03, 0.06), (0.12, fy - 0.285, hz - 0.12)),
              D("Head", "#ff8fb1", (0.08, 0.03, 0.06), (-0.12, fy - 0.285, hz - 0.12)),
              P("Horn", gold, (0.2, 0.2, 0.2), (0, g["hy"] - 0.1, g["htop"] + 0.1)),
              P("Horn", shade(gold, 1.1, 0.7), (0.15, 0.15, 0.18), (0, g["hy"] - 0.1, g["htop"] + 0.28), (0, 0, 45)),
              P("Horn", gold, (0.11, 0.11, 0.16), (0, g["hy"] - 0.1, g["htop"] + 0.44)),
              P("Horn", shade(gold, 1.1, 0.7), (0.07, 0.07, 0.12), (0, g["hy"] - 0.1, g["htop"] + 0.57)),
              # mane: stepped bands down the neck
              P("Head", pink, (0.3, 0.3, 0.2), (0, g["hy"] + 0.25, g["htop"] + 0.08)),
              P("Head", lil, (0.3, 0.32, 0.5), (0, g["hy"] + 0.4, hz)),
              P("Body", sky, (0.3, 0.4, 0.3), (0, g["front"] + 0.2, top + 0.1)),
              P("Body", pink, (0.26, 0.3, 0.16), (0, g["front"] + 0.55, top + 0.08)),
              P("Tail1", lil, (0.3, 0.4, 0.3), (0, g["back"] + 0.15, top - 0.08)),
              P("Tail2", pink, (0.36, 0.36, 0.44), (0, g["back"] + 0.42, top - 0.35)),
              P("Tail2", sky, (0.26, 0.26, 0.26), (0, g["back"] + 0.45, top - 0.68))]
    parts += mirror([P("EarL", t["M"], (0.18, 0.16, 0.26), (0.28, g["hy"] + 0.2, g["htop"] + 0.13)),
                     D("EarL", "#ffc2e2", (0.1, 0.03, 0.16), (0.28, g["hy"] + 0.115, g["htop"] + 0.12)),
                     D("Body", gold, (0.03, 0.18, 0.18), (g["W"] / 2 + 0.075, g["back"] - 0.35, g["bz"] + 0.05), (45, 0, 0)),
                     D("Body", gold, (0.03, 0.08, 0.08), (g["W"] / 2 + 0.075, g["back"] - 0.6, g["bz"] + 0.2), (45, 0, 0))])
    parts += eyes("Head", 0.2, hz + 0.12, fy, s=0.24, frame="#5a3d9a")
    return bones, parts


def star_kitsune():
    """Star Kitsune (new): night-blue fox, three big star-tipped tails, gold markings, glowing cheek stars"""
    t, cream, gold, star = T("#3d5ad8"), T("#f2f0ff"), "#ffd35a", "#9cf0ff"
    bones, parts, g = quad(t, 0.95, 1.35, 0.68, 0.42, (0.95, 0.85, 0.8), head_z=0.15, paw=cream["M"])
    bones.update({"EarL": ("Head", (0.3, g["hy"] + 0.15, g["htop"])),
                  "Tail1": ("Body", (0, g["back"], g["bz"] + 0.1)), "TailL": ("Body", (0.25, g["back"], g["bz"] + 0.1)),
                  "TailR": ("Body", (-0.25, g["back"], g["bz"] + 0.1))})
    fy, hz, top = g["fy"], g["hz"], g["top"]
    parts += [P("Head", cream["M"], (0.42, 0.26, 0.26), (0, fy - 0.11, hz - 0.18)),
              P("Head", cream["M"], (0.97, 0.3, 0.3), (0, fy + 0.2, hz - 0.22)),        # cheek ruff
              D("Head", INK, (0.12, 0.03, 0.08), (0, fy - 0.255, hz - 0.1)),
              D("Head", gold, (0.08, 0.03, 0.2), (0, fy - 0.01, g["htop"] - 0.12)),
              P("Body", cream["M"], (0.6, 0.12, 0.5), (0, g["front"] - 0.06, g["bz"])),
              D("Body", gold, (0.5, 0.03, 0.06), (0, g["front"] - 0.12, g["bz"] + 0.22))]
    tails = []
    for bone, x, lean in (("Tail1", 0, 0), ("TailL", 0.3, -25), ("TailR", -0.3, 25)):
        tails += [P(bone, t["M"], (0.32, 0.5, 0.32), (x * 0.6, g["back"] + 0.2, g["bz"] + 0.25), (-35, lean, 0)),
                  P(bone, t["L"], (0.42, 0.42, 0.46), (x, g["back"] + 0.45, g["bz"] + 0.6), (-20, lean, 0)),
                  P(bone, cream["M"], (0.34, 0.34, 0.3), (x * 1.15, g["back"] + 0.55, g["bz"] + 0.95), (-15, lean, 0)),
                  G(bone, star, (0.16, 0.16, 0.16), (x * 1.25, g["back"] + 0.58, g["bz"] + 1.16), (45, 0, 45))]
    parts += tails
    parts += mirror([P("EarL", t["M"], (0.3, 0.2, 0.3), (0.3, g["hy"] + 0.15, g["htop"] + 0.18)),
                     P("EarL", t["M"], (0.2, 0.18, 0.2), (0.32, g["hy"] + 0.15, g["htop"] + 0.42)),
                     P("EarL", gold, (0.1, 0.12, 0.12), (0.34, g["hy"] + 0.15, g["htop"] + 0.58)),
                     D("EarL", "#ffc2e2", (0.18, 0.03, 0.26), (0.3, g["hy"] + 0.035, g["htop"] + 0.2)),
                     G("Head", star, (0.08, 0.03, 0.08), (0.36, fy - 0.01, hz - 0.12), (0, 45, 0), outline=False)])
    parts += eyes("Head", 0.21, hz + 0.1, fy, s=0.24, cheek=False, frame="#22307a")
    return bones, parts


def dark_dragon():
    """Dark Dragon (original, Secret): dark-green wyvern standing on two strong hind legs, long arched neck, horn
    crown, huge raised leathery wings (brown bones, tan membranes), olive belly plates, spiked back, long spiked
    tail, teal eyes (flies)"""
    t, belly, wingb, mem, horn = T("#0e5a3c"), "#8a8550", "#443e2e", "#ba9c68", "#d9c9a0"
    bones = {"Body": (None, (0, 0.1, 1.0)), "Head": ("Body", (0, -0.55, 1.9)), "HornL": ("Head", (0.25, -0.6, 2.55)),
             "LegBL": ("Body", (0.38, 0.2, 0.75)), "ArmL": ("Body", (0.32, -0.3, 1.1)),
             "Tail1": ("Body", (0, 0.6, 0.85)), "Tail2": ("Tail1", (0, 1.15, 0.6)), "Tail3": ("Tail2", (0, 1.65, 0.45))}
    wb, wp = bat_wing(wingb, mem, shade(mem, 0.7), (0.35, 0.25, 1.35), span=(0.95, 0.95), y=0.25, z=1.75, claw=horn)
    wp += [P("Wing1L", wingb, (0.07, 0.09, 0.55), (0.35 + 0.95 * 0.55, 0.25, 1.48)),
           P("Wing2L", wingb, (0.07, 0.09, 0.62), (1.3 + 0.95 * 0.45, 0.25, 1.55))]
    wp = rot(wp, -32, (0.35, 0.25, 1.35))
    bones.update(wb)
    parts = [P("Body", t["M"], (0.9, 0.85, 0.85), (0, 0.15, 1.05), (-20, 0, 0)),               # upright torso
             P("Body", t["L"], (0.74, 0.6, 0.06), (0, 0.29, 1.48), (-20, 0, 0)),
             P("Body", belly, (0.6, 0.08, 0.7), (0, -0.28, 1.02), (-20, 0, 0)),
             P("Body", t["S"], (0.5, 0.45, 0.5), (0, -0.25, 1.55), (-35, 0, 0)),               # neck
             P("Body", t["S"], (0.42, 0.4, 0.42), (0, -0.4, 1.85), (-15, 0, 0))]
    parts += [D("Body", shade(belly, 0.8), (0.6, 0.09, 0.03), (0, -0.31 + dz * 0.36, 1.02 + dz), (-20, 0, 0)) for dz in (-0.18, 0, 0.18)]
    parts += loaf("Head", t, (0.78, 0.8, 0.62), (0, -0.7, 2.22), under=False)
    parts += [P("Head", t["S"], (0.56, 0.42, 0.3), (0, -1.25, 2.02)),
              P("Head", t["L"], (0.46, 0.36, 0.06), (0, -1.25, 2.2)),
              D("Head", INK, (0.07, 0.03, 0.06), (0.14, -1.465, 2.1)), D("Head", INK, (0.07, 0.03, 0.06), (-0.14, -1.465, 2.1)),
              D("Head", WHITE, (0.07, 0.04, 0.1), (0.2, -1.46, 1.9)), D("Head", WHITE, (0.07, 0.04, 0.1), (-0.2, -1.46, 1.9)),
              P("Tail1", t["M"], (0.46, 0.6, 0.38), (0, 0.85, 0.75), (25, 0, 0)),
              P("Tail2", t["S"], (0.32, 0.55, 0.28), (0, 1.4, 0.52), (15, 0, 0)),
              P("Tail3", t["D"], (0.2, 0.45, 0.18), (0, 1.88, 0.42)),
              P("Tail3", horn, (0.32, 0.16, 0.32), (0, 2.14, 0.42), (0, 45, 0))]
    parts += spikes("Body", horn, (0.1, 0.4), 1.5, s=0.18)
    parts += spikes("Head", horn, (-0.55, -0.3), 2.53, s=0.14)
    parts += spikes("Tail1", horn, (0.85,), 0.95, s=0.14)
    parts += spikes("Tail2", horn, (1.4,), 0.67, s=0.12)
    side = [P("HornL", horn, (0.18, 0.2, 0.26), (0.25, -0.6, 2.66)),
            P("HornL", horn, (0.14, 0.15, 0.22), (0.28, -0.5, 2.88)),
            P("HornL", shade(horn, 0.8), (0.09, 0.1, 0.18), (0.3, -0.38, 3.04)),
            P("Head", t["M"], (0.1, 0.3, 0.22), (0.44, -0.6, 2.2)),
            P("ArmL", t["S"], (0.16, 0.16, 0.36), (0.36, -0.42, 1.0), (20, 0, 0)),               # little arms
            *claws("ArmL", horn, 0.36, -0.55, 0.82, n=2, gap=0.07, s=0.05),
            P("LegBL", t["M"], (0.36, 0.5, 0.5), (0.4, 0.18, 0.58)),                             # strong hind legs
            P("LegBL", t["S"], (0.26, 0.28, 0.36), (0.42, 0.08, 0.22)),
            P("LegBL", t["D"], (0.34, 0.5, 0.1), (0.42, -0.02, 0.05)),
            *claws("LegBL", horn, 0.42, -0.3, 0.05, n=3, gap=0.1)]
    parts += mirror(side + wp)
    parts += eyes("Head", 0.2, 2.34, -1.1, s=0.21, frame="#16ffad")
    return mirror_bones(bones), parts


EGGS = {
    "ShockEgg": ["Imp", "Rumblepaw", "Cerbero", "RockGolem", "Angel"],
    "ChaosEgg": ["VampBat", "EvilWolf", "CryptGolem", "Hellhound", "VoidWidow"],
    "CelestialEgg": ["Griffin", "Phoenix", "StarUnicorn", "StarKitsune", "DarkDragon"],
}
PETS = {
    "Imp": imp, "Rumblepaw": rumblepaw, "Cerbero": cerbero, "RockGolem": rock_golem, "Angel": angel,
    "VampBat": vamp_bat, "EvilWolf": evil_wolf, "CryptGolem": crypt_golem, "Hellhound": hellhound, "VoidWidow": void_widow,
    "Griffin": griffin, "Phoenix": phoenix, "StarUnicorn": star_unicorn, "StarKitsune": star_kitsune, "DarkDragon": dark_dragon,
}
FLYING = {"Imp", "Angel", "VampBat", "Griffin", "Phoenix", "DarkDragon"}
SPACING = 4.6


def build(name, location=(0, 0, 0)):
    studs_on()
    bones, parts = PETS[name]()
    bones = mirror_bones(bones)  # R twins of every L bone added after quad()
    res = bp.build_pet(name, bones, parts, location=location)
    res["outline_gaps"] = len(bp.outline_gaps(parts))
    return res


def build_all(y=-16):
    out = []
    for r, (egg, names) in enumerate(EGGS.items()):
        for i, n in enumerate(names):
            out.append(build(n, location=((i - 2) * SPACING, y - r * 5.5, 0)))
    return out
