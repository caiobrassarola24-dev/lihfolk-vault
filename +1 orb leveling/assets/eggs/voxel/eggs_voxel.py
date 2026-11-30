# +1 Orbit - 10 voxel eggs (owner 2026-11-12): simple eggs, different colours + a few details, NO faces.
# Style: LihFolk Stud Voxel Pack brick pipeline (bld.Grid, R=3 fine bricks, Roblox square stud texture).
# Run inside an open Blender (MCP) with build_all() / build(name): it works in its own temporary scene and
# removes everything it created afterwards, so the open .blend is not touched.
# Output per egg: out_<Egg>/<Egg>_rig.glb (+ json, stud_mul.png) and render/<Egg>_tex.png (transparent).
import os, sys, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = os.path.join(HERE, '..', '..', 'pipeline', 'lihfolk-stud-voxel', 'scripts')
if PACK not in sys.path:
    sys.path.insert(0, PACK)
import bld, brick_rig
from bld import Grid, hx

# ---------------------------------------------------------------- egg shape (fine bricks, y up, x/z centred)
YC, HH, RAD = 12.2, 12.0, 9.6          # centre height, half height, max radius -> ~24 bricks tall (~20 studs)


def egg_t(Y):
    return (Y - YC) / HH                # -1 bottom .. 1 top


def egg_r(Y):
    t = np.clip(egg_t(Y), -1, 1)
    return RAD * np.sqrt(np.clip(1 - t * t, 0, 1)) * (1 - .17 * t)


def in_egg(X, Y, Z, grow=0.0):
    t = egg_t(Y)
    return (t > -1) & (t < 1) & (X * X + Z * Z < (egg_r(Y) + grow) ** 2)


def ang(X, Z):
    return np.arctan2(Z, X)


def tones(c_dark, c_main, c_light):
    """base body shading by job: dark underside, main, light crown"""
    D, M, L = hx(c_dark), hx(c_main), hx(c_light)
    def f(X, Y, Z):
        t = egg_t(Y)[:, None]
        return np.where(t < -.62, D, np.where(t > .6, L, M))
    return f


def noise(X, Y, Z, s=0):
    return np.sin(X * .9 + s) * np.sin(Y * .73 + 2 * s) * np.sin(Z * .81 + 3 * s) + .5 * np.sin(X * .37 - Z * .41 + Y * .29 + s)


def body(g, colfn):
    g.fshape(lambda X, Y, Z: in_egg(X, Y, Z), colfn)


def surface(X, Y, Z, d=1.6):
    """cells in the outer shell of the egg (for painting patterns only where they show)"""
    return in_egg(X, Y, Z) & ~in_egg(X, Y, Z, -d)


def on_surface(a, t):
    """fine (x, y, z) of the egg surface at angle a (rad, 0 = +x, -pi/2 = front) and height t (-1..1)"""
    y = YC + t * HH
    r = float(egg_r(np.array([y]))[0])
    return r * math.cos(a), y, r * math.sin(a)


def column(g, x, z, y0, y1, w, c, k=1):
    x, z = int(round(x)), int(round(z))
    g.fbox(x - w // 2, x - w // 2 + w, int(y0), int(y1), z - w // 2, z - w // 2 + w, c, k)


def crystal(g, x, y, z, h, w, c_side, c_tip, lean=(0, 0)):
    """stepped crystal: a column that narrows toward the tip, leaning a little"""
    x, y, z = int(round(x)), int(round(y)), int(round(z))
    for i in range(h):
        ww = max(1, w - (i * w) // max(h, 1))
        lx = x + int(round(lean[0] * i / max(h, 1))); lz = z + int(round(lean[1] * i / max(h, 1)))
        g.fbox(lx - ww // 2, lx - ww // 2 + ww, y + i, y + i + 1, lz - ww // 2, lz - ww // 2 + ww, c_tip if i >= h - 2 else c_side)


# ---------------------------------------------------------------- the 10 eggs
def basic(g):
    """Classic: cream egg with mint and sky spots, small stud base"""
    base = tones('d9cdb4', 'f4ecd8', 'fffaf0')
    MINT, SKY = hx('7fe0b8'), hx('7cc6ff')
    def c(X, Y, Z):
        out = base(X, Y, Z); n = noise(X, Y, Z, 1.3)
        out = np.where((n > .78)[:, None], MINT, out)
        out = np.where((n < -.82)[:, None], SKY, out)
        return out
    body(g, c)
    g.fshape(lambda X, Y, Z: (Y < 1) & (X * X + Z * Z < 6.5 ** 2), hx('b9ad95'))


def crystal_egg(g):
    """Crystal: purple egg with darker facets and pink/lilac crystals on top and at the foot"""
    base = tones('4b2a85', '7a4fd0', 'a98bf0')
    def c(X, Y, Z):
        out = base(X, Y, Z)
        facet = (np.floor((ang(X, Z) + math.pi) / (math.pi / 5)) + np.floor(Y / 4)) % 2 == 0
        return np.where((facet & (egg_t(Y) > -.62) & (egg_t(Y) < .6))[:, None], hx('6a42bd'), out)
    body(g, c)
    PINK, PINKL, LIL, LILL = hx('ff6fd0'), hx('ffc2ef'), hx('c9a7ff'), hx('f1e6ff')
    crystal(g, 0, YC + HH - 2, 0, 9, 4, LIL, LILL)
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 6, endpoint=False)):
        x, y, z = on_surface(a + .3, .62)
        crystal(g, x * .8, y - 1, z * .8, 5 + (i % 2) * 2, 3, PINK if i % 2 else LIL, PINKL if i % 2 else LILL,
                lean=(math.cos(a) * 2, math.sin(a) * 2))
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 5, endpoint=False)):
        x, y, z = on_surface(a + 1.1, -.72)
        crystal(g, x * 1.02, 1, z * 1.02, 4 + (i % 2), 3, PINK if i % 2 == 0 else LIL, PINKL if i % 2 == 0 else LILL,
                lean=(math.cos(a) * 1.5, math.sin(a) * 1.5))


def frost(g):
    """Frost: white egg with icy blue swirl bands, ice shards on the crown and little ice blocks at the foot"""
    base = tones('9fc4dc', 'eef7ff', 'ffffff')
    ICE, ICED = hx('8fdcff'), hx('4fb3e8')
    def c(X, Y, Z):
        out = base(X, Y, Z)
        band = np.sin(ang(X, Z) * 2 + Y * .45)
        out = np.where((band > .82)[:, None], ICE, out)
        return np.where(((band > .82) & (egg_t(Y) < -.3))[:, None], ICED, out)
    body(g, c)
    crystal(g, 0, YC + HH - 2, 0, 8, 3, ICE, hx('e8fbff'))
    for a in (0, 2.1, 4.2):
        x, y, z = on_surface(a, .7)
        crystal(g, x * .7, y - 1, z * .7, 5, 3, ICED, ICE, lean=(math.cos(a) * 2, math.sin(a) * 2))
    for a in (.5, 1.9, 3.3, 4.8):
        x, _, z = on_surface(a, -.8)
        x *= 1.15; z *= 1.15
        g.fbox(int(x) - 1, int(x) + 1, 0, 2, int(z) - 1, int(z) + 1, ICE)


def blossom(g):
    """Blossom: pink egg with white flowers and a little sprout of blossoms on top"""
    base = tones('d96f9f', 'ffb3d1', 'ffe0ec')
    body(g, base)
    WHITE, YEL, LEAF, LEAFD = hx('fffaf5'), hx('ffd34a'), hx('5cbf45'), hx('3f9a35')
    def flower(a, t, size=1):
        x, y, z = on_surface(a, t)
        nx, nz = math.cos(a), math.sin(a)                   # outward
        px, pz = -nz, nx                                     # tangent
        cx, cz = x + nx * .6, z + nz * .6
        for (u, v) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            xx = int(round(cx + px * u * size)); zz = int(round(cz + pz * u * size)); yy = int(round(y + v * size))
            g.fbox(xx, xx + 1, yy, yy + 1, zz, zz + 1, YEL if (u, v) == (0, 0) else WHITE)
    for a, t in ((-1.6, .15), (-.4, -.35), (.9, .35), (2.2, -.1), (3.4, .3), (4.4, -.4), (-2.6, -.45)):
        flower(a, t)
    top = int(YC + HH)
    g.fbox(0, 1, top - 1, top + 3, 0, 1, LEAFD)                                     # stem
    g.fbox(1, 3, top + 1, top + 2, 0, 1, LEAF); g.fbox(-2, 0, top + 2, top + 3, 0, 1, LEAF)
    for (x, y) in ((-2, top + 4), (2, top + 5)):
        g.fbox(x - 1, x + 2, y, y + 1, 0, 1, WHITE); g.fbox(x, x + 1, y - 1, y + 2, 0, 1, WHITE)
        g.fbox(x, x + 1, y, y + 1, -1, 2, WHITE); g.fbox(x, x + 1, y, y + 1, 0, 1, YEL)
    g.fbox(-2, -1, top + 3, top + 4, 0, 1, LEAFD); g.fbox(2, 3, top + 3, top + 5, 0, 1, LEAFD)


def lava(g):
    """Lava: dark basalt egg with bright orange cracks (solid bricks) and a stepped rock ring at the foot"""
    base = tones('241414', '3b2222', '573030')
    HOT, WARM = hx('ff8a1f'), hx('ffcf4a')
    def c(X, Y, Z):
        out = base(X, Y, Z)
        a = ang(X, Z)
        crack = np.abs(np.sin(a * 3 + Y * .35 + np.sin(Y * .5) * .8)) < .14
        crack |= np.abs(np.sin(a * 2 - Y * .28 + 1.7)) < .11
        out = np.where(crack[:, None], HOT, out)
        return np.where((crack & (egg_t(Y) > .2))[:, None], WARM, out)
    body(g, c)
    ROCK, ROCKD = hx('4a3a36'), hx('2c2220')
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 9, endpoint=False)):
        x, _, z = on_surface(a, -.82)
        x *= 1.25; z *= 1.25
        h = 2 + (i % 3)
        g.fbox(int(x) - 2, int(x) + 2, 0, h, int(z) - 2, int(z) + 2, ROCKD if i % 2 else ROCK)
        g.fbox(int(x) - 1, int(x) + 1, h, h + 1, int(z) - 1, int(z) + 1, HOT if i % 3 == 0 else ROCK)


def golden(g):
    """Golden: gold egg with light bands, inset gems and a few coins at the foot"""
    base = tones('b8860b', 'f2b630', 'ffe27a')
    def c(X, Y, Z):
        out = base(X, Y, Z)
        band = (np.abs(Y - (YC + 3)) < 1) | (np.abs(Y - (YC - 5)) < 1)
        return np.where(band[:, None], hx('ffe9a0'), out)
    body(g, c)
    for a, t, col in ((-1.57, .25, 'ff3b5c'), (-.6, -.3, '3fa9ff'), (.6, .2, '4be37a'), (1.8, -.25, 'ff3b5c'),
                      (2.9, .3, '3fa9ff'), (-2.5, -.2, '4be37a'), (4.0, .0, 'c76bff')):
        x, y, z = on_surface(a, t)
        nx, nz = math.cos(a), math.sin(a)
        xx, yy, zz = int(round(x + nx * .5)), int(round(y)), int(round(z + nz * .5))
        g.fbox(xx - 1, xx + 1, yy - 1, yy + 1, zz - 1, zz + 1, hx(col))
        g.fbox(xx - 1, xx, yy, yy + 1, zz - 1, zz, hx(col) * .7 + .3)                     # shine corner
    COIN, COINL = hx('e9a91e'), hx('ffd75a')
    for (x, z, h) in ((-9, -6, 2), (-6, -10, 1), (8, -8, 2), (11, -2, 1), (6, 9, 1), (-10, 5, 1), (0, -11, 1)):
        for k in range(h):
            g.fbox(x - 2, x + 2, k, k + 1, z - 1, z + 2, COIN if k % 2 == 0 else COINL)
            g.fbox(x - 1, x + 1, k, k + 1, z - 2, z + 3, COIN if k % 2 == 0 else COINL)


def ocean(g):
    """Ocean: deep blue egg with a white wave crest band, pale bubbles and coral at the foot"""
    base = tones('11468a', '1f74c9', '58b2ff')
    FOAM, SURF = hx('f4fbff'), hx('9fe3ff')
    def c(X, Y, Z):
        out = base(X, Y, Z)
        wave = YC - 1 + 1.6 * np.sin(ang(X, Z) * 4)
        out = np.where((np.abs(Y - wave) < 1.1)[:, None], FOAM, out)
        out = np.where(((Y - wave > 1.1) & (Y - wave < 2.2))[:, None], SURF, out)
        return out
    body(g, c)
    for a, t in ((-1.2, .5), (-2.0, .35), (.4, .55), (1.4, .45), (2.6, .6), (3.8, .4)):
        x, y, z = on_surface(a, t)
        nx, nz = math.cos(a), math.sin(a)
        g.fbox(int(round(x + nx)), int(round(x + nx)) + 1, int(y), int(y) + 1, int(round(z + nz)), int(round(z + nz)) + 1, SURF)
    COR1, COR2 = hx('ff6f8f'), hx('ff9a3c')
    for i, a in enumerate((-1.9, -.9, .7, 2.0, 3.0)):                    # coral tufts growing out of the lower side
        x, y, z = on_surface(a, -.45)
        nx, nz = math.cos(a), math.sin(a)
        x += nx * .9; z += nz * .9
        col = COR1 if i % 2 else COR2
        column(g, x, z, y - 1, y + 3, 1, col)
        column(g, x - nz, z + nx, y + 1, y + 4, 1, col); column(g, x + nz, z - nx, y, y + 2, 1, col)


def galaxy(g):
    """Galaxy: night-blue egg with stars and a purple nebula swirl, a belt of planets around the middle"""
    base = tones('0d0f2b', '1a1d4f', '2b2f73')
    NEB, NEBL = hx('7a3fd6'), hx('c25bff')
    STAR, STARY = hx('ffffff'), hx('ffe36a')
    def c(X, Y, Z):
        out = base(X, Y, Z)
        sw = np.sin(ang(X, Z) * 1.0 - Y * .32)
        out = np.where((sw > .72)[:, None], NEB, out)
        out = np.where((sw > .9)[:, None], NEBL, out)
        h = np.sin(X * 12.9898 + Y * 78.233 + Z * 37.719) * 43758.5453
        h = h - np.floor(h)
        out = np.where((h > .975)[:, None], STAR, out)
        return np.where(((h > .955) & (h <= .975))[:, None], STARY, out)
    body(g, c)
    # belt ring hugging the egg (1 brick proud, tilted) - attached, nothing floats
    RING, RINGL = hx('6fe0ff'), hx('d6f8ff')
    def ring(X, Y, Z):
        tilt = YC + .22 * X
        return (np.abs(Y - tilt) < 1) & in_egg(X, Y, Z, 1.2) & ~in_egg(X, Y, Z, -.2)
    g.fshape(ring, lambda X, Y, Z: np.where(((np.floor((ang(X, Z) + math.pi) / .5)) % 2 == 0)[:, None], RING, RINGL))
    for a, col in ((-1.4, 'ff9a3c'), (1.2, 'ff6fd0')):                                     # little planets on the belt
        x, y, z = on_surface(a, 0)
        y = YC + .22 * x
        nx, nz = math.cos(a), math.sin(a)
        xx, zz = int(round(x + nx * 1.5)), int(round(z + nz * 1.5))
        g.fbox(xx - 1, xx + 2, int(y) - 1, int(y) + 2, zz - 1, zz + 2, hx(col))


def jungle(g):
    """Jungle: green egg with darker leaf-vein stripes and a two-leaf sprout on top"""
    base = tones('2f6a24', '4f9e36', '86d35a')
    VEIN, LIGHT = hx('2b5a20'), hx('b4ef7a')
    def c(X, Y, Z):
        out = base(X, Y, Z)
        a = ang(X, Z)
        v = np.abs(np.sin(a * 4 + np.abs(Y - YC) * .25)) < .1
        out = np.where(v[:, None], VEIN, out)
        spot = noise(X, Y, Z, 2.7) > .9
        return np.where(spot[:, None], LIGHT, out)
    body(g, c)
    top = int(YC + HH)
    STEM, LEAF, LEAFL = hx('6b4a22'), hx('3f9a35'), hx('6fd14f')
    g.fbox(0, 1, top - 1, top + 3, 0, 1, STEM)
    for s in (-1, 1):                                                                       # two stepped leaves
        for i in range(6):
            w = (1, 3, 3, 3, 3, 1)[i]
            x = s * (1 + i) if s > 0 else -(2 + i)
            yy = top + 2 + (i * 2) // 3
            g.fbox(x, x + 1, yy, yy + 1, -(w // 2), -(w // 2) + w, LEAF if i % 2 else LEAFL)
    g.fbox(-1, 2, top + 3, top + 4, 0, 1, LEAFL)


def candy(g):
    """Candy: spiral stripes of pink, white and mint with sprinkles and a candy swirl cap"""
    PINK, WHITE, MINT = hx('ff7fb8'), hx('fff6fb'), hx('7fe8c8')
    def c(X, Y, Z):
        s = np.floor((ang(X, Z) * 3 / math.pi + Y * .28) % 3).astype(int)
        out = np.array([PINK, WHITE, MINT])[s]
        return np.where((egg_t(Y) < -.7)[:, None], out * .82, out)
    body(g, c)
    rng = np.random.default_rng(4)
    for _ in range(16):
        a = rng.uniform(0, 2 * math.pi); t = rng.uniform(-.55, .55)
        x, y, z = on_surface(a, t)
        nx, nz = math.cos(a), math.sin(a)
        col = [hx('ffd34a'), hx('7cc6ff'), hx('c58bff'), hx('ff5a5a')][rng.integers(4)]
        xx, zz = int(round(x + nx * .6)), int(round(z + nz * .6))
        g.fbox(xx, xx + 1, int(y), int(y) + 1, zz, zz + 1, col)
    top = int(YC + HH)
    g.fbox(-2, 3, top - 1, top + 1, -2, 3, WHITE); g.fbox(-1, 2, top + 1, top + 2, -1, 2, PINK); g.fbox(0, 1, top + 2, top + 3, 0, 1, MINT)


# ---------------------------------------------------------------- World 2 (desert), owner 2026-11-17
def _front_stamp(g, cells, col, y0):
    """bricks 1 proud of the egg's front (-z) surface; cells = [(x, dy)] relative to (0, y0)"""
    for x, dy in cells:
        y = y0 + dy
        r = float(egg_r(np.array([y + .5]))[0])
        zz = -int(math.floor(math.sqrt(max(r * r - (x + .5) ** 2, 0)))) - 1
        g.fbox(x, x + 1, y, y + 1, zz, zz + 1, col)


def sand(g):
    """Sand Egg: warm sand egg with wavy dune bands and sparkly specks, a little cactus with a pink flower on top,
    sand piles and pebbles at the foot"""
    base = tones('a8743a', 'ecc57c', 'fde6b0')
    DUNE, DUNEL, SPECK = hx('c0843e'), hx('fff0c4'), hx('fff8e0')
    def c(X, Y, Z):
        out = base(X, Y, Z)
        d = Y + 1.7 * np.sin(ang(X, Z) * 3)
        mid = (egg_t(Y) > -.62) & (egg_t(Y) < .62)
        out = np.where(((d % 4.4 < 1.6) & mid)[:, None], DUNE, out)
        out = np.where(((np.abs(d % 4.4 - 1.9) < .4) & mid)[:, None], DUNEL, out)
        return np.where((noise(X, Y, Z, .8) > .93)[:, None], SPECK, out)
    body(g, c)
    top = int(YC + HH)
    CAC, CACL, CACD, PINK, YEL = hx('4fae4a'), hx('86d35a'), hx('2f7a2c'), hx('ff6fa8'), hx('ffd34a')
    g.fbox(-1, 1, top - 2, top + 5, -1, 1, CAC)                                               # cactus trunk
    g.fbox(-1, 1, top + 5, top + 6, -1, 1, CACL)
    g.fbox(1, 3, top + 1, top + 2, -1, 0, CAC); g.fbox(2, 3, top + 2, top + 4, -1, 0, CAC)   # arms
    g.fbox(2, 3, top + 4, top + 5, -1, 0, CACL)
    g.fbox(-3, -1, top + 2, top + 3, 0, 1, CAC); g.fbox(-3, -2, top + 3, top + 5, 0, 1, CAC)
    g.fbox(-3, -2, top + 5, top + 6, 0, 1, CACL)
    g.fbox(-1, 0, top + 1, top + 4, -2, -1, CACD)                                             # rib on the front
    g.fbox(-1, 1, top + 6, top + 7, -1, 1, PINK); g.fbox(0, 1, top + 7, top + 8, -1, 0, YEL)
    PILE, PILEL, PEB, PEBD = hx('e3bc72'), hx('f6d898'), hx('8a6a4a'), hx('5e4632')
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 7, endpoint=False)):
        x, _, z = on_surface(a + .4, -.85)
        x *= 1.3; z *= 1.3
        w = 3 if i % 2 else 2
        g.fbox(int(x) - w, int(x) + w, 0, 1, int(z) - w, int(z) + w, PILE)
        g.fbox(int(x) - w + 1, int(x) + w - 1, 1, 2, int(z) - w + 1, int(z) + w - 1, PILEL)
        if i % 3 == 0:
            g.fbox(int(x) + w, int(x) + w + 1, 0, 1, int(z), int(z) + 1, PEB if i % 2 else PEBD)


def pharaoh(g):
    """Pharaoh Egg: lapis blue egg, upper half in the gold/lapis stripes of a pharaoh's nemes, a gold belt with red
    and teal gems, a gold ankh on the front, a stepped gold pyramid cap and a gold ring at the foot"""
    base = tones('132c6e', '2b5bd7', '5f8cff')
    GOLD, GOLDL, GOLDD, RED, TEAL = hx('f2c23a'), hx('ffe27a'), hx('b8860b'), hx('e8364a'), hx('2ccbb8')
    BELT = YC - .5
    def c(X, Y, Z):
        out = base(X, Y, Z)
        stripe = (np.floor((ang(X, Z) + math.pi) / (math.pi / 8)) % 2 == 0) & (Y > BELT + 1)
        out = np.where(stripe[:, None], GOLD, out)
        out = np.where((stripe & (egg_t(Y) > .6))[:, None], GOLDL, out)
        out = np.where((np.abs(Y - BELT) < 1.1)[:, None], GOLD, out)
        return np.where((np.abs(Y - (BELT - 1.6)) < .5)[:, None], GOLDD, out)
    body(g, c)
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 8, endpoint=False)):                  # gems on the belt
        if abs(((a + math.pi / 2) + math.pi) % (2 * math.pi) - math.pi) < .3:
            continue                                                                           # front stays clear
        x, y, z = on_surface(a, egg_t(np.array([BELT]))[0])
        nx, nz = math.cos(a), math.sin(a)
        xx, zz = int(round(x + nx * .6)), int(round(z + nz * .6))
        g.fbox(xx - 1, xx + 1, int(BELT) - 1, int(BELT) + 1, zz - 1, zz + 1, RED if i % 2 else TEAL)
    # ankh on the front, under the belt
    y0 = int(YC - 9)
    ankh = [(0, 0), (0, 1), (0, 2), (0, 3), (-2, 4), (-1, 4), (0, 4), (1, 4), (2, 4),
            (-1, 5), (1, 5), (-1, 6), (1, 6), (0, 7), (-1, 7), (1, 7)]
    _front_stamp(g, ankh, GOLD, y0)
    top = int(YC + HH)
    g.fbox(-3, 4, top - 1, top + 1, -3, 4, GOLDD)                                              # pyramid cap
    g.fbox(-2, 3, top + 1, top + 2, -2, 3, GOLD)
    g.fbox(-1, 2, top + 2, top + 3, -1, 2, GOLDL)
    g.fbox(0, 1, top + 3, top + 4, 0, 1, RED)
    g.fshape(lambda X, Y, Z: (Y < 1) & (X * X + Z * Z < 7 ** 2) & (X * X + Z * Z > 4 ** 2), GOLDD)
    g.fshape(lambda X, Y, Z: (Y < 1) & (X * X + Z * Z <= 4 ** 2), hx('1b3a8a'))


# ---------------------------------------------------------------- World 3 (ocean), 2026-11-30
def coral_reef(g):
    """Coral Egg: turquoise lagoon egg with a wavy foam crest, pink/orange coral polka spots and a gold zigzag band
    (the ocean pets' gold trim), a pink + teal coral bush growing on top, an orange starfish on the front,
    sand with shells at the foot"""
    base = tones('0f7f86', '22c3bf', '8ff0e0')
    FOAM, SURF = hx('f4fffb'), hx('c8fff3')
    GOLD, GOLDD = hx('f2b53a'), hx('b77a1c')
    SPOT1, SPOT2 = hx('ff6f8f'), hx('ff9a3c')
    BAND = YC - 2.5
    def c(X, Y, Z):
        out = base(X, Y, Z)
        a = ang(X, Z)
        wave = YC + 5.5 + 1.2 * np.sin(a * 5)                                   # foam crest on the upper half
        out = np.where((np.abs(Y - wave) < .9)[:, None], FOAM, out)
        out = np.where(((Y - wave > .9) & (Y - wave < 1.9))[:, None], SURF, out)
        zig = BAND + .9 * np.sign(np.sin(a * 8))                                 # gold zigzag band
        out = np.where((np.abs(Y - zig) < .8)[:, None], GOLD, out)
        out = np.where((np.abs(Y - (BAND - 1.6)) < .45)[:, None], GOLDD, out)
        spot = (noise(X, Y, Z, 1.9) > .95) & (Y < wave - 1) & (np.abs(Y - zig) > 1.4)
        out = np.where((spot & (np.sin(X * 3.1 + Z) > 0))[:, None], SPOT1, out)
        return np.where((spot & (np.sin(X * 3.1 + Z) <= 0))[:, None], SPOT2, out)
    body(g, c)
    top = int(YC + HH)
    PINK, PINKL, TEAL, TEALL = hx('ff5c8a'), hx('ff9ab8'), hx('2fd6d0'), hx('9ffff4')
    def branch(x, z, h, col, tip, arms):
        column(g, x, z, top - 2, top + h, 1, col)
        g.fbox(x, x + 1, top + h, top + h + 1, z, z + 1, tip)
        for dx, dz, y0, hh in arms:
            g.fbox(x + dx, x + dx + 1, top + y0, top + y0 + 1, z + dz, z + dz + 1, col)
            g.fbox(x + 2 * dx, x + 2 * dx + 1, top + y0, top + y0 + hh, z + 2 * dz, z + 2 * dz + 1, col)
            g.fbox(x + 2 * dx, x + 2 * dx + 1, top + y0 + hh, top + y0 + hh + 1, z + 2 * dz, z + 2 * dz + 1, tip)
    branch(0, 0, 7, PINK, PINKL, ((1, 0, 2, 3), (-1, 0, 4, 2)))                 # tall pink fan coral
    branch(-2, 1, 4, TEAL, TEALL, ((0, 1, 2, 2),))                              # teal staghorn
    branch(2, -1, 3, TEAL, TEALL, ((1, 0, 1, 2),))
    g.fbox(-1, 2, top - 1, top, -1, 2, hx('e8d39a'))                            # sand tuft under the bush
    # starfish on the front, between crest and band
    STAR, STARL = hx('ff8a2a'), hx('ffc06a')
    y0 = int(YC)
    star = [(0, 0), (0, 1), (0, 2), (0, 3), (-1, 1), (1, 1), (-2, 1), (2, 1), (-3, 2), (3, 2), (-1, -1), (1, -1), (-2, -2), (2, -2)]
    _front_stamp(g, star, STAR, y0)
    _front_stamp(g, [(0, 1)], STARL, y0)
    # sand + shells at the foot
    SAND, SANDL, SHELL, SHELLP = hx('e3c98a'), hx('f6e2b0'), hx('fff4ea'), hx('ffb3c8')
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 7, endpoint=False)):
        x, _, z = on_surface(a + .3, -.85)
        x *= 1.3; z *= 1.3
        w = 3 if i % 2 else 2
        g.fbox(int(x) - w, int(x) + w, 0, 1, int(z) - w, int(z) + w, SAND)
        g.fbox(int(x) - w + 1, int(x) + w - 1, 1, 2, int(z) - w + 1, int(z) + w - 1, SANDL)
        if i % 2 == 0:
            g.fbox(int(x) + w - 1, int(x) + w + 1, 1, 2, int(z), int(z) + 1, SHELL if i % 4 else SHELLP)


def abyss(g):
    """Abyss Egg: midnight navy -> violet egg with glowing cyan diamond runes (the ocean pets' pattern), a gold band
    with cyan and magenta gems, a gold crown with two pale horns and an anglerfish lure glowing on top,
    a dark violet ring and tentacle tips at the foot"""
    base = tones('0b1033', '1d2470', '4b2f9e')
    RUNE, RUNEL, VIO = hx('2fe8ff'), hx('b6fbff'), hx('7a3fd6')
    GOLD, GOLDL, GOLDD, MAG = hx('f2c23a'), hx('ffe27a'), hx('b8860b'), hx('ff4fd0')
    BAND = YC - 1.5
    def c(X, Y, Z):
        out = base(X, Y, Z)
        a = ang(X, Z)
        u = (a + math.pi) / (math.pi / 3)                                       # 6 diamonds around
        du = np.abs((u % 1) - .5) * 6.0
        upper = np.abs(Y - (YC + 5)) + du                                        # diamond outlines (upper row)
        lower = np.abs(Y - (YC - 6.5)) + np.abs(((u + .5) % 1) - .5) * 6.0      # offset lower row
        out = np.where(((upper > 2.2) & (upper < 3.2))[:, None], RUNE, out)
        out = np.where((upper < 1.0)[:, None], RUNEL, out)
        out = np.where(((lower > 1.6) & (lower < 2.5))[:, None], VIO, out)
        out = np.where((np.abs(Y - BAND) < 1.1)[:, None], GOLD, out)
        return np.where((np.abs(Y - (BAND - 1.6)) < .45)[:, None], GOLDD, out)
    body(g, c)
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 8, endpoint=False)):     # gems on the band
        x, y, z = on_surface(a + math.pi / 8, egg_t(np.array([BAND]))[0])
        nx, nz = math.cos(a + math.pi / 8), math.sin(a + math.pi / 8)
        xx, zz = int(round(x - nx * .4)), int(round(z - nz * .4))
        g.fbox(xx - 1, xx + 1, int(BAND) - 1, int(BAND) + 1, zz - 1, zz + 1, RUNE if i % 2 else MAG)
    top = int(YC + HH)
    g.fbox(-3, 4, top - 1, top + 1, -3, 4, GOLDD)                                # crown
    g.fbox(-3, 4, top + 1, top + 2, -3, 4, GOLD)
    for x, z in ((-3, -3), (3, -3), (-3, 3), (3, 3), (0, -3), (0, 3), (-3, 0), (3, 0)):
        g.fbox(x, x + 1, top + 2, top + 3, z, z + 1, GOLDL)
    g.fbox(-1, 2, top + 2, top + 3, -4, -3, RUNE)                                # front gem
    HORN = hx('e8dcc0')
    for s in (-1, 1):                                                            # two curved horns
        g.fbox(s * 4 if s > 0 else -4, s * 4 + 1 if s > 0 else -3, top + 1, top + 4, 0, 1, HORN)
        g.fbox(s * 5 if s > 0 else -5, s * 5 + 1 if s > 0 else -4, top + 4, top + 6, 0, 1, HORN)
    STALK = hx('3a2a7a')                                                         # angler lure
    g.fbox(0, 1, top + 2, top + 6, 0, 1, STALK)
    g.fbox(0, 1, top + 6, top + 7, -1, 0, STALK); g.fbox(0, 1, top + 7, top + 8, -2, -1, STALK)
    g.fbox(-1, 2, top + 5, top + 8, -4, -2, RUNE)
    g.fbox(0, 1, top + 6, top + 7, -4, -3, RUNEL)
    # foot: violet ring + tentacle tips curling out
    g.fshape(lambda X, Y, Z: (Y < 1) & (X * X + Z * Z < 7 ** 2) & (X * X + Z * Z > 4 ** 2), hx('3a1f7a'))
    g.fshape(lambda X, Y, Z: (Y < 1) & (X * X + Z * Z <= 4 ** 2), hx('0b1033'))
    TEN, TENL = hx('8a3fe0'), hx('c78bff')
    for i, a in enumerate(np.linspace(0, 2 * math.pi, 6, endpoint=False)):
        nx, nz = math.cos(a + .5), math.sin(a + .5)
        x0, z0 = nx * 7.5, nz * 7.5
        g.fbox(int(round(x0)), int(round(x0)) + 1, 0, 2, int(round(z0)), int(round(z0)) + 1, TEN)
        g.fbox(int(round(x0 + nx)), int(round(x0 + nx)) + 1, 0, 1, int(round(z0 + nz)), int(round(z0 + nz)) + 1, TEN)
        g.fbox(int(round(x0)), int(round(x0)) + 1, 2, 3, int(round(z0)), int(round(z0)) + 1, TENL)


EGGS = {
    'CoralEgg': coral_reef, 'AbyssEgg': abyss,                                                 # World 3
    'BasicEgg': basic, 'CrystalEgg': crystal_egg, 'FrostEgg': frost, 'BlossomEgg': blossom, 'LavaEgg': lava,
    'GoldenEgg': golden, 'OceanEgg': ocean, 'GalaxyEgg': galaxy, 'JungleEgg': jungle, 'CandyEgg': candy,
    'SandEgg': sand, 'PharaohEgg': pharaoh,                                                   # World 2
}
SIZE = (10, 12, 10)       # units (x3 fine bricks) -> 30 x 36 x 30 fine grid


# ---------------------------------------------------------------- run inside an open Blender, in a throwaway scene
def _render(glb, png, res=700):
    import bpy
    from mathutils import Vector
    sc = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=glb)
    meshes = [o for o in sc.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]
    for o in sc.objects:
        if o.type == 'MESH' and o not in meshes:
            o.hide_render = True
    sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items.keys() else 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x = sc.render.resolution_y = res
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    if not sc.world:
        sc.world = bpy.data.worlds.new('EggWorld')
    sc.world.color = (.55, .58, .7)
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    cen = (mn + mx) / 2; size = (mx - mn).length
    cam = bpy.data.objects.new('EggCam', bpy.data.cameras.new('EggCam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = size * .95; cam.data.clip_end = size * 10
    az, el = math.radians(-30), math.radians(16)
    cam.location = cen + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * size * 2
    cam.rotation_euler = (cen - cam.location).to_track_quat('-Z', 'Y').to_euler()
    for nm, e, rot in (('EggSun', 3.2, (48, 0, -30)), ('EggFill', 1.1, (65, 0, 130)), ('EggBack', 1.4, (110, 0, 20))):
        L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'SUN')); sc.collection.objects.link(L)
        L.data.energy = e; L.rotation_euler = tuple(math.radians(v) for v in rot)
        L.data.use_shadow = False                                   # no shadow acne on the stepped bricks
    sc.render.filepath = png
    bpy.ops.render.render(write_still=True)


def build(name):
    import bpy
    kinds = ('objects', 'meshes', 'materials', 'images', 'armatures', 'cameras', 'lights', 'worlds', 'actions', 'textures', 'collections')
    before = {k: set(getattr(bpy.data, k)) for k in kinds}
    win = bpy.context.window
    old_scene = win.scene if win else bpy.context.scene
    temp = bpy.data.scenes.new('EggBuild_' + name)
    if win:
        win.scene = temp
    try:
        brick_rig.verify = lambda *a, **k: True                    # no factory reset inside the live session
        g = Grid(*SIZE, R=3)
        EGGS[name](g)
        sys.argv = ['blender', '--']                               # bld.export reads argv for 'render'
        g.export(name, HERE, glow=None)
        out = os.path.join(HERE, 'out_' + name)
        for o in list(temp.objects):
            bpy.data.objects.remove(o)
        _render(os.path.join(out, name + '_rig.glb'), os.path.join(out, 'render', name + '_tex.png'))
    finally:
        if win:
            win.scene = old_scene
        bpy.data.scenes.remove(temp)
        for k in kinds:                                            # remove only what this build created
            coll = getattr(bpy.data, k)
            for d in [d for d in coll if d not in before[k]]:
                try:
                    coll.remove(d)
                except Exception:
                    pass
    return os.path.join(HERE, 'out_' + name)


def build_all(names=None):
    return {n: build(n) for n in (names or EGGS)}
