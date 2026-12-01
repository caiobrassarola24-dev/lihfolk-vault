"""weapons_boss_ocean.py: the two Boss Shop weapons re-made for the ocean World Bosses (owner 2026-12-01), in the World 3
pixel-voxel style (weapons_world3.Canvas / build_mesh / export_fbx), a size up and with more detail since they are the
premium exclusives:
  * TidefangGreatsword  (shop id PyroclastBlade, Abyssal Leviathan): a greatsword whose blade is a leviathan fang -
    ice-white with a serrated back edge, a deep-blue scale spine and a glowing rune channel; the guard is the
    leviathan's open jaw (navy with white teeth and cyan eyes), fins either side, navy wrap with gold rings, pearl pommel
  * DrownedTrident      (shop id AstralScythe, Drowned Abyssal King): the sunken king's trident - barnacled navy shaft
    with seaweed wraps and gold bands, an anchor fluke under a gold crown head, three glowing sea-green prongs
Usage in Blender:
    import sys; sys.path.append(r"<this folder>"); import weapons_boss_ocean as wbo; wbo.build_all()
    wbo.export_all(r"...\\assets\\weapons\\export_boss_ocean")
"""
import math

import weapons_world3 as w3

Canvas = w3.Canvas

# extra colour groups (light, base, dark, half depth)
w3.G.update({
    "ice": ("ffffff", "e6f6ff", "a8cce6", 0.10),
    "fangB": ("d8f0ff", "b4dcf4", "7aa8cc", 0.12),
    "deep": ("3a6ad8", "1f3f9a", "10225a", 0.13),
    "scale": ("5a9af0", "2f6ad0", "183c8a", 0.135),
    "rune": ("9ff4ff", "3fdcf0", "1fa8d0", 0.15),
    "pearl": ("ffffff", "eef0ff", "b8bce0", 0.16),
    "sea": ("a0ffe0", "3ff0b8", "18a880", 0.15),
    "seaD": ("5ad8b0", "20a880", "0c6a50", 0.13),
    "kelp": ("7ad86a", "3f9a3a", "235e22", 0.135),
    "barn2": ("f4ecd8", "cfc2a4", "8a7e66", 0.145),
    "navyD": ("2a3a7a", "1a2456", "0e1434", 0.125),
})


def tidefang_greatsword():
    c = Canvas(34, 70)
    cx = 17
    # pommel pearl + gold cap
    c.paint(c.diamond(cx, 3.0, 3.2), "gold")
    c.paint(c.disk(cx, 3.0, 2.0), "pearl")
    # grip: navy wrap with gold rings
    c.paint(c.rect(cx - 1.8, 5.5, cx + 1.8, 17), "navyD")
    for y in (7, 10, 13):
        c.paint(c.rect(cx - 2.2, y, cx + 2.2, y + 0.9), "deep")
    for y in (5.5, 15.8):
        c.paint(c.rect(cx - 2.6, y, cx + 2.6, y + 1.4), "gold")
    # guard: the leviathan jaw (navy skull, white teeth, cyan eyes), fins out to the sides
    for s in (-1, 1):
        c.paint(c.poly([(cx + s * 4, 18), (cx + s * 15, 21.5), (cx + s * 13, 24.5), (cx + s * 4, 23)]), "scale")
        c.paint(c.poly([(cx + s * 9, 20), (cx + s * 15, 21.5), (cx + s * 14, 18.5)]), "rune")
        for k in range(3):
            x = cx + s * (6 + k * 2.6)
            c.paint(c.line(x, 21, x + s * 1.4, 23.6, 0.6) & (c.g == "scale"), "deep")
    c.paint(c.poly([(cx - 6.5, 17.5), (cx + 6.5, 17.5), (cx + 7.5, 22.5), (cx + 4, 25.5), (cx - 4, 25.5), (cx - 7.5, 22.5)]), "deep")
    for x in (cx - 5, cx - 2.5, cx, cx + 2.5, cx + 5):
        c.paint(c.poly([(x - 0.9, 25.2), (x + 0.9, 25.2), (x, 27.4)]), "ice")
        c.paint(c.poly([(x - 0.8, 18), (x + 0.8, 18), (x, 16.3)]), "ice")
    for s in (-1, 1):
        c.paint(c.disk(cx + s * 3.6, 22.4, 1.0), "rune")
        c.paint(c.poly([(cx + s * 5.5, 24), (cx + s * 9, 28), (cx + s * 6, 25.5)]), "deep")    # horns
    c.paint(c.diamond(cx, 21.6, 1.5), "pearl")
    # blade: a long fang, back edge serrated (left), edge curving into a tip bent slightly right
    back, front = [], []
    for i in range(21):
        t = i / 20
        y = 26 + t * 43
        bend = 4.5 * t ** 2.2
        wdt = 12 * (1 - t) ** 0.85 + 0.3
        back.append((cx - 6 + bend + 1.2 * math.sin(t * math.pi), y))
        front.append((cx - 6 + bend + wdt + 1.4 * math.sin(t * math.pi * 0.9), y - t * 2))
    blade = c.poly(back + front[::-1])
    c.paint(blade, "ice")
    for i in range(1, 17, 2):                                            # serration on the back edge
        x, y = back[i]
        c.paint(c.poly([(x + 0.6, y - 1.2), (x + 0.6, y + 1.4), (x - 2.4, y + 1.6)]), "fangB")
    # scale spine down the blade (deep blue rows of scales) + glowing rune channel
    for i in range(1, 15, 2):
        x0 = back[i][0] + 2.2
        y0 = back[i][1]
        c.paint(c.disk(x0 + 1.2, y0, 1.1) & blade, "scale")
        c.paint(c.disk(x0 + 1.2, y0 - 0.7, 0.5) & blade, "deep")
    pts = [((back[i][0] + front[i][0]) / 2 + 1.5, back[i][1]) for i in range(0, 17)]
    c.paint(c.path(pts, 0.9) & blade, "rune")
    for i in (3, 7, 11):
        x, y = pts[i]
        c.paint(c.diamond(x, y, 1.4) & blade, "rune")
        c.paint(c.diamond(x, y, 0.6) & blade, "pearl")
    # the edge keeps a thin bright line
    c.paint(c.path(front[:19], 0.7) & blade, "fangB")
    return c


def drowned_trident():
    c = Canvas(34, 72)
    cx = 17
    # butt spike + pearl
    c.paint(c.poly([(cx - 1.6, 4), (cx + 1.6, 4), (cx, 0.5)]), "gold")
    c.paint(c.diamond(cx, 5.2, 2.2), "gold")
    c.paint(c.disk(cx, 5.2, 1.2), "pearl")
    # shaft: navy wood, barnacles, seaweed wraps, gold bands
    c.paint(c.rect(cx - 1.4, 7, cx + 1.4, 46), "navyD")
    for y0 in (7, 24, 44):
        c.paint(c.rect(cx - 2.3, y0, cx + 2.3, y0 + 2), "gold")
    for y in (12, 13.4, 30, 31.4, 37, 38.4):                                 # seaweed wraps (diagonal)
        c.paint(c.line(cx - 1.6, y, cx + 1.6, y + 1.6, 0.8), "kelp")
    for (x, y, r) in ((cx + 1.6, 17, 1.0), (cx - 1.7, 20, 0.8), (cx + 1.7, 34, 0.9), (cx - 1.6, 41, 1.0)):
        c.paint(c.disk(x, y, r), "barn2")                                    # barnacles
        c.paint(c.disk(x, y, r * 0.4), "navyD")
    c.paint(c.path([(cx + 1.6, 26), (cx + 4, 23), (cx + 3.4, 19.5)], 0.8), "kelp")  # loose kelp strand
    c.paint(c.path([(cx - 1.6, 39.5), (cx - 4, 36.5), (cx - 3.6, 33)], 0.8), "kelp")
    # anchor fluke under the head
    c.paint(c.ellipse_band(cx, 50, 9, 5.2, 1.8, rot=0) & (c.Y < 50.2), "deep")
    for s in (-1, 1):
        c.paint(c.poly([(cx + s * 9.8, 51.5), (cx + s * 7.2, 48.5), (cx + s * 11.6, 48.2)]), "deep")
    c.paint(c.ring(cx, 50, 3.6, 4.4, 200, 340), "gold")
    # crown head: gold plate with points, gems
    c.paint(c.poly([(cx - 8, 48), (cx + 8, 48), (cx + 7, 53), (cx - 7, 53)]), "gold")
    for x in (cx - 6, cx - 3, cx + 3, cx + 6):
        c.paint(c.poly([(x - 1, 52.5), (x + 1, 52.5), (x, 55)]), "gold")
    for x in (cx - 4.5, cx + 4.5):
        c.paint(c.diamond(x, 50.5, 1.2), "sea")
    c.paint(c.diamond(cx, 50.5, 2), "pearl")
    c.paint(c.diamond(cx, 50.5, 1), "sea")
    # three glowing prongs: centre long, outer curving out with barbs
    c.paint(c.poly([(cx, 71.5), (cx - 2.2, 63), (cx - 1.6, 53), (cx + 1.6, 53), (cx + 2.2, 63)]), "sea")
    c.paint(c.poly([(cx, 69), (cx - 0.8, 63), (cx - 0.5, 55), (cx + 0.5, 55), (cx + 0.8, 63)]), "rune")
    for s in (-1, 1):
        x = cx + s * 6.5
        c.paint(c.poly([(x + s * 2.6, 67), (x - s * 1.4, 60), (x - s * 1.2, 53), (x + s * 1.5, 53), (x + s * 2.4, 59)]), "sea")
        c.paint(c.poly([(x + s * 1.6, 57), (x + s * 4.4, 55.5), (x + s * 2.6, 59.5)]), "seaD")        # barb
        c.paint(c.line(x, 54.5, x + s * 1.6, 63, 0.6) & (c.g == "sea"), "rune")
    c.paint(c.poly([(cx - 1.4, 61), (cx - 4, 59), (cx - 2, 63)]), "seaD")                      # centre barbs
    c.paint(c.poly([(cx + 1.4, 61), (cx + 4, 59), (cx + 2, 63)]), "seaD")
    return c


WEAPONS = {"TidefangGreatsword": tidefang_greatsword, "DrownedTrident": drowned_trident}
SHOP_ID = {"TidefangGreatsword": "PyroclastBlade", "DrownedTrident": "AstralScythe"}


def build_all():
    col = w3.collection()
    out = []
    for i, (name, fn) in enumerate(WEAPONS.items()):
        ob, n = w3.build_mesh(name, fn(), (i * 4.0, 24, 0), col)
        out.append({"name": name, "boxes": n, "dims": [round(v, 2) for v in ob.dimensions]})
    return out


def export_all(out_dir):
    return [w3.export_fbx(n, out_dir) for n in WEAPONS]
