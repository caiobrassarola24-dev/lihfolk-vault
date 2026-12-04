# Anubis Warlord (World 2 Desert Mini-Boss — Stage 15 of +1 Orbit)
# Stud-Voxel Brick Pipeline: towering obsidian jackal-headed Egyptian warlord in royal sandstone & gold armor,
# striped gold-and-lapis Nemes headdress, glowing turquoise eyes + Ankh chest core + giant curved runic Khopesh!
# GLOW: subtle
# Run: powershell -ExecutionPolicy Bypass -File "C:\Users\caiom\.gemini\config\plugins\lihfolk\skills\lihfolk-stud-voxel\scripts\run_brick.ps1" anubis_warlord_brick.py
# Design coords: x right, y up, z back (front = -z). 1 voxel = 1 unit. Character's right = -x.
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

SKILL_ROOT = r"C:\Users\caiom\.gemini\config\plugins\lihfolk\skills\lihfolk-stud-voxel"
sys.path.insert(0, os.path.join(SKILL_ROOT, "scripts"))
import brick_rig

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out_" + os.path.splitext(os.path.basename(__file__))[0])
REN = os.path.join(OUT, "render")
os.makedirs(REN, exist_ok=True)
ID = "AnubisWarlord"

lo = np.array((-84.0, -0.5, -46.0))
hi = np.array((58.0, 126.5, 44.0))
n = (hi - lo).astype(int)
cx = lo[0] + 0.5 + np.arange(n[0])
cy = lo[1] + 0.5 + np.arange(n[1])
cz = lo[2] + 0.5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx, cy, cz, indexing="ij")
AX = np.abs(X)

col = np.zeros((*n, 3))
kind = np.zeros(n, np.int8)      # 0 empty, 1 solid, 2+ glow
stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32)
lvl = np.zeros(n)


def hx(h):
    return np.array([int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)])


# 15-color royal desert warlord palette
OBS_L = hx("3f4252")   # obsidian highlight (jackal fur/plates)
OBS   = hx("292b38")   # main obsidian skin & inner armor
OBS_D = hx("1b1d28")   # deep obsidian shadow
OBS_X = hx("11121a")   # deep crease
BLACK = hx("090a0f")   # eye sockets / mouth cleft / deep seams

GOLD_L = hx("ffe066")  # sunlit Egyptian gold
GOLD   = hx("e0a628")  # royal burnished gold
GOLD_D = hx("996814")  # bronze-gold shadow

SAND_L = hx("ebd09a")  # sunlit carved sandstone plates
SAND   = hx("c7a163")  # warm desert sandstone armor
SAND_D = hx("8c6b3a")  # weathered sandstone shadow

LAPIS  = hx("285cc4")  # royal lapis lazuli stripes & kilt
LAPIS_D= hx("183982")  # deep lapis shadow
CRIMS  = hx("9c2b30")  # desert royal crimson cape
CRIMS_D= hx("66191e")  # crimson cape shadow
GRIP   = hx("4a2819")  # wrapped leather handle

# Flat turquoise-cyan magic glow (eyes use GLOW[5] strictly flat!)
GLOW = {
    2: hx("00d9cc"),   # turquoise rune/core edge
    3: hx("6ef7ff"),   # bright cyan rune core
    5: hx("24fff0"),   # flat glowing jackal eyes (ONE flat color!)
}


def put(m, rgb, k=1, st=True, p=0, l=0.0):
    col[m] = rgb
    kind[m] = k
    stud[m] = st
    pid[m] = p
    lvl[m] = l


def sd_ell(c, r, xs=None):
    xs = X if xs is None else xs
    px, py, pz = (xs - c[0]) / r[0], (Y - c[1]) / r[1], (Z - c[2]) / r[2]
    k0 = np.sqrt(px * px + py * py + pz * pz)
    k1 = np.sqrt((px / r[0]) ** 2 + (py / r[1]) ** 2 + (pz / r[2]) ** 2) + 1e-9
    return k0 * (k0 - 1.0) / k1


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b + (a - b) * h - k * h * (1.0 - h)


def sup(c, r, pw=4, xs=None):
    xs = X if xs is None else xs
    return ((xs - c[0]) / r[0]) ** pw + ((Y - c[1]) / r[1]) ** pw + ((Z - c[2]) / r[2]) ** pw < 1.0


def cap(a, b, ra, rb, xs=None):
    xs = X if xs is None else xs
    a = np.array(a, float)
    b = np.array(b, float)
    ab = b - a
    t = np.clip(((xs - a[0]) * ab[0] + (Y - a[1]) * ab[1] + (Z - a[2]) * ab[2]) / ab.dot(ab), 0.0, 1.0)
    d = np.sqrt((xs - a[0] - ab[0] * t) ** 2 + (Y - a[1] - ab[1] * t) ** 2 + (Z - a[2] - ab[2] * t) ** 2)
    return d <= ra + (rb - ra) * t


def chain(pts, radii, xs=None):
    m = np.zeros(n, bool)
    for i in range(len(pts) - 1):
        m |= cap(pts[i], pts[i + 1], radii[i], radii[i + 1], xs)
    return m


def band(a, b, r):
    a = np.array(a, float)
    b = np.array(b, float)
    ab = b - a
    t = ((X - a[0]) * ab[0] + (Y - a[1]) * ab[1] + (Z - a[2]) * ab[2]) / ab.dot(ab)
    d = np.sqrt((X - a[0] - ab[0] * t) ** 2 + (Y - a[1] - ab[1] * t) ** 2 + (Z - a[2] - ab[2] * t) ** 2)
    return (t >= 0.0) & (t <= 1.0) & (d <= r)


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def shell(m):
    inner = m.copy()
    for ax in range(3):
        for s in (1, -1):
            inner &= np.roll(m, s, axis=ax)
    return m & ~inner


rng = np.random.RandomState(42)
NEXT = [10]


def newid():
    NEXT[0] += 1
    return NEXT[0]


# Upper-body aggressive battle twist (8 deg toward weapon arm -X)
XW, ZW = X, Z
TH = np.radians(8.0) * np.clip((Y - 52.0) / 20.0, 0.0, 1.0)


def twist(on):
    global X, Z, AX
    if on:
        X = XW * np.cos(TH) - ZW * np.sin(TH)
        Z = XW * np.sin(TH) + ZW * np.cos(TH)
    else:
        X, Z = XW, ZW
    AX = np.abs(X)


# ================================================================ 1. TATTERED ROYAL DESERT CAPE (crimson + gold trim)
CY = 82.0
yy = np.clip(CY - Y, 0.0, None)
crx = 27.0 + 0.20 * yy
crz = 16.0 + 0.14 * yy
ang = np.arctan2(X, Z)
fold = np.sin(ang * 8.5)
rn = np.sqrt((X / crx) ** 2 + ((Z - 1.0) / crz) ** 2)
cth = np.abs(rn - 1.0) * np.minimum(crx, crz)
abin = np.floor((ang + np.pi) / 0.11).astype(int)
tab = rng.choice([6, 8, 10, 13, 16, 19], size=abin.max() + 2)
hem = tab[abin] + 3.5 * (np.abs(ang) > 1.05)
cape = (Y < CY + 1.5) & (Y > hem) & (cth < 1.75 + 0.35 * fold) & (Z > 4.0) & (np.abs(ang) < 1.52)
put(cape, CRIMS, p=newid(), l=0)
put(cape & (fold < -0.45), CRIMS_D, p=0)
# Royal gold border stripe near cape hem (thick 3-brick band, zero detached splinters)
put(cape & (Y >= hem + 1.5) & (Y < hem + 4.8), GOLD, st=False, p=0)
put(cape & (Y < hem + 1.5), CRIMS_D, p=0)
# Shoulder mantle wrap in lapis & gold (bridges seamlessly into back Nemes!)
mrx = 29.0 + 0.10 * yy
mrz = 18.0 + 0.08 * yy
mrn = np.sqrt((X / mrx) ** 2 + ((Z - 1.0) / mrz) ** 2)
mhem = 62.0 + 4.5 * np.abs(np.sin(ang * 5.0))
mant = (Y < CY + 4.0) & (Y > mhem) & (np.abs(mrn - 1.0) * np.minimum(mrx, mrz) < 1.5) & (Z > 4.5) & (np.abs(ang) < 1.35)
put(mant, LAPIS, p=newid(), l=1)
put(mant & (Y < mhem + 2.5), GOLD, st=False, p=0)

# ================================================================ 2. LEGS: wide muscular obsidian stance + sandstone & gold greaves
LEGS = {}
for sx in (1, -1):
    hip, knee, ank = {
        1: ((17.0, 51.0, 0.0), (19.5, 28.0, -1.5), (20.0, 10.5, 1.0)),
        -1: ((-17.0, 51.0, 0.0), (-25.0, 28.0, -6.0), (-27.5, 10.5, -3.0)),
    }[sx]
    LEGS[sx] = (hip, knee, ank)
    # Muscular obsidian thighs + gold thigh straps
    put(chain([hip, knee], [10.0, 8.8]), OBS, p=newid(), l=1)
    put(chain([lerp(hip, knee, 0.12), lerp(hip, knee, 0.78)], [9.0, 8.0]) & (Z < -5.5), OBS_L, p=newid(), l=2)
    put(band(lerp(hip, knee, 0.48), lerp(hip, knee, 0.60), 10.1), GOLD, st=False, p=newid(), l=3)
    # Armored sandstone & gold greaves
    put(chain([knee, ank], [8.5, 7.9]), SAND, p=newid(), l=1)
    put(chain([lerp(knee, ank, 0.14), lerp(knee, ank, 0.86)], [6.8, 6.2]) & (Z < -4.8), SAND_L, p=newid(), l=2)
    put(band(lerp(knee, ank, 0.45), lerp(knee, ank, 0.56), 8.6), LAPIS, st=False, p=newid(), l=3)
    # Sculpted golden jackal knee-cop with glowing turquoise center stud
    kc = (knee[0], knee[1], knee[2] - 1.5)
    kd = sd_ell(kc, (10.0, 6.6, 9.6))
    put(kd < 0, GOLD, st=False, p=newid(), l=4)
    put((kd < 0) & (Y < kc[1] - 3.0), GOLD_D, st=False)
    put(sd_ell((kc[0], kc[1], kc[2] - 9.3), (2.4, 2.8, 1.6)) < 0, GLOW[2], k=2, st=False)
    # Gold ankle collar
    put(sd_ell((ank[0], 11.2, ank[2]), (9.8, 2.2, 10.2)) < 0, GOLD, st=False, p=newid(), l=3)
    # Heavy armored desert war-sandals (obsidian base + sandstone lames + golden sole & toe cap)
    put(sup((ank[0], 3.0, ank[2] - 5.0), (11.8, 3.2, 15.8), 4), OBS_D, p=newid(), l=0)
    put(sup((ank[0], 6.0, ank[2] - 3.5), (10.6, 2.6, 12.2), 4), SAND, p=newid(), l=1)
    put(sup((ank[0], 8.6, ank[2] - 1.5), (9.4, 2.2, 9.4), 4), SAND_L, p=newid(), l=2)
    put(sd_ell((ank[0], 3.5, ank[2] - 16.8), (9.2, 4.0, 5.2)) < 0, GOLD, st=False, p=newid(), l=3)
    put(sup((ank[0], 0.6, ank[2] - 5.0), (12.4, 0.9, 16.4), 4), GOLD, st=False, p=newid(), l=4)

# Armored Egyptian hip tassets (sandstone + lapis stripe + gold border)
for i, (yc, g) in enumerate(((49.0, 0.0), (44.2, 1.1))):
    tm = (sd_ell((0, yc, 0), (26.5 + g, 3.8, 16.8 + g)) < 0) & (AX > 9.5)
    put(tm, SAND_L if i == 0 else SAND, p=newid(), l=4 + i)
    put(tm & (Y < yc - 1.8), GOLD, st=False)

twist(True)

# ================================================================ 3. TORSO: muscular obsidian + sandstone cuirass + Usekh collar + Ankh core
d = sd_ell((0, 73, 0), (22.5, 9.8, 17.5))
d = smin(d, sd_ell((0, 78.5, 1), (24.2, 5.2, 16.5)), 4.0)
d = smin(d, sd_ell((0, 63, 0), (13.8, 6.2, 12.6)), 4.0)
d = smin(d, sd_ell((0, 53, 0), (21.0, 6.0, 14.5)), 4.0)
torso = d < 0
put(torso, OBS, p=newid(), l=2)

# Sculpted sandstone abdominal lames
for i, yc in enumerate((58.5, 61.5, 64.5)):
    put(torso & (sd_ell((0, yc, 0), (15.6 - i * 0.4, 1.6, 13.8)) < 0), SAND if i % 2 else SAND_D, p=newid(), l=3 + (i % 2))

# Broad royal Usekh Egyptian collar across upper chest (gold + lapis rings!)
collar_m = (sd_ell((0, 76.5, -3.0), (23.5, 6.2, 16.2)) < 0) & (Y > 71.5) & (Y < 82.5)
put(collar_m, GOLD, st=False, p=newid(), l=5)
put(collar_m & (Y > 74.0) & (Y < 76.8), LAPIS, st=False)
put(collar_m & (Y > 78.8) & (Y < 80.8), GOLD_L, st=False)

# Heavy sandstone pectoral plates + gold V trim
CH = newid()
for sx in (1, -1):
    pc = sd_ell((8.8 * sx, 72.5, -11.8), (9.5, 6.5, 7.6))
    put(pc < 0, SAND_L, p=CH, l=4)
    put((pc < 0) & (Y < 67.2), GOLD, st=False)

# Glowing turquoise ANKH / diamond rune embedded on chest center!
ankh_frame = (AX < 4.8) & (Y > 65.5) & (Y < 75.5) & (Z > -18.5) & (Z < -15.2)
put(ankh_frame & (torso | (Z > -17.8)), GOLD_D, st=False, p=newid(), l=6)
ankh_loop = ((AX ** 2 + (Y - 73.2) ** 2) < 2.8 ** 2) & ((AX ** 2 + (Y - 73.2) ** 2) > 1.1 ** 2)
ankh_bar  = (AX < 3.6) & (Y > 69.6) & (Y < 71.0)
ankh_stem = (AX < 1.1) & (Y > 66.2) & (Y < 71.0)
ankh = (ankh_loop | ankh_bar | ankh_stem) & (Z > -19.2) & (Z < -16.4)
put(ankh, GLOW[2], k=2, st=False)
put(ankh & (Z < -17.5), GLOW[3], k=3, st=False)

# Heavy royal gold war-belt + glowing turquoise scarab buckle
belt = (sd_ell((0, 56.5, 0), (19.2, 3.0, 15.4)) < 0) & (Y > 53.8) & (Y < 59.2)
put(belt, GOLD, st=False, p=newid(), l=5)
put(belt & (np.abs(Y - 56.5) < 0.7), LAPIS, st=False)
put(sup((0, 56.5, -15.2), (4.2, 3.8, 1.8), 4), GOLD_L, st=False)
put(sd_ell((0, 56.5, -16.6), (2.2, 2.5, 1.2)) < 0, GLOW[2], k=2, st=False)

# Pleated Royal Egyptian War-Kilt (Shendyt) draping down front (lapis + vertical gold bands)
lw = 10.0 + 0.08 * np.clip(54.0 - Y, 0.0, None)
lhem = np.zeros(n)
for xi in range(-15, 16):
    lhem[(X >= xi - 0.5) & (X < xi + 0.5)] = 15.0 + abs(xi) * 1.15
loin = (AX < lw) & (Y < 54.5) & (Y > lhem) & (Z > -17.5) & (Z < -14.6)
put(loin, LAPIS, p=newid(), l=6)
put(loin & (AX < 3.2), GOLD, st=False, p=0)                               # royal central gold apron strip
put(loin & (AX > lw - 2.2), GOLD, st=False, p=0)                          # gold side border
put(loin & (Y < lhem + 2.4), GOLD_L, st=False, p=0)                       # gold lower V-hem
put(loin & (AX < 2.2) & (Y > 24.0) & (Y < 46.0) & (np.floor(Y / 4.0) % 2 == 0), LAPIS_D, st=False)

# ================================================================ 4. ARMS: muscular obsidian + gold bracers + heavy gauntlets
ARMS = {
    1:  ((31.0, 77.0, 0.0), (38.5, 58.0, 1.0), (40.0, 47.5, -7.5), (40.5, 42.0, -12.0)),   # left war-fist forward
    -1: ((-31.0, 77.0, 0.0), (-42.0, 58.5, 4.0), (-44.5, 57.0, -8.5), (-46.0, 56.5, -17.0)), # right hand grips Khopesh!
}
HAND = np.zeros(n, bool)
for sx, (sh, el, wr, fc) in ARMS.items():
    # Muscular obsidian upper arm + golden bicep armlet
    put(chain([sh, el], [7.2, 6.8]), OBS, p=newid(), l=1)
    put(band(lerp(sh, el, 0.45), lerp(sh, el, 0.60), 7.9), GOLD, st=False, p=newid(), l=2)
    # Elbow guard
    ed = sd_ell(el, (8.3, 6.0, 8.3))
    put(ed < 0, SAND, p=newid(), l=3)
    put((ed < 0) & (Y < el[1] - 3.2), GOLD, st=False)
    # Armored sandstone & gold gauntlet bracer
    put(chain([el, wr], [6.6, 7.2]), OBS, p=newid(), l=1)
    put(chain([lerp(el, wr, 0.40), lerp(el, wr, 1.06)], [8.1, 9.1]), SAND_L, p=newid(), l=2)
    put(band(lerp(el, wr, 0.38), lerp(el, wr, 0.50), 8.8), GOLD, st=False)
    put(band(lerp(el, wr, 0.65), lerp(el, wr, 0.77), 9.0), LAPIS, st=False)
    put(band(lerp(el, wr, 0.94), lerp(el, wr, 1.08), 9.2), GOLD, st=False)
    # Big clenched war-fist
    FI = newid()
    put(sup(fc, (7.4, 6.4, 7.8), 4), OBS_D, p=FI, l=2)
    if sx == -1:
        HAND |= sup(fc, (8.8, 7.8, 9.2), 4)
    put(sup((fc[0], fc[1] - 2.0, fc[2] - 1.0), (7.8, 3.0, 7.6), 4), OBS, p=newid(), l=3)
    for kx in (-4.5, -1.5, 1.5, 4.5):
        put(sup((fc[0] + kx * sx * 0.9, fc[1] - 1.5, fc[2] - 8.0), (1.2, 1.2, 1.0), 2), GOLD_L, st=False)
    put(sup((fc[0] - 6.5 * sx, fc[1] + 0.5, fc[2] - 4.0), (2.2, 3.4, 2.6), 4), OBS_L, p=newid(), l=3)

# ================================================================ 5. PAULDRONS: massive stepped Egyptian winged-gold shoulders
for sx in (1, -1):
    c1 = (27.5 * sx, 83.5, 0.0)
    c2 = (30.5 * sx, 78.5, 0.5)
    c3 = (33.2 * sx, 73.8, 1.0)
    p1 = sd_ell(c1, (12.8, 7.0, 17.2)) < 0
    p2 = (sd_ell(c2, (12.8, 5.2, 18.2)) < 0) & (Y < 81.5)
    p3 = (sd_ell(c3, (11.6, 4.6, 17.2)) < 0) & (Y < 77.0)
    for m_, l_, c_ in ((p3, 3, SAND_D), (p2, 4, SAND), (p1, 5, SAND_L)):
        put(m_ & (X * sx > 13.5), c_, p=newid(), l=l_)
    for m_, cc in ((p1, c1), (p2, c2), (p3, c3)):
        put(m_ & (X * sx > 13.5) & (Y < cc[1] - 2.5) & (kind == 1), GOLD, st=False)
    # Upward-sweeping golden wing-fin crest on outer top of each pauldron!
    fin = chain([(24 * sx, 88.5, 0), (31 * sx, 93.5, 1.5), (36.5 * sx, 98.0, 3.0)], [3.2, 2.4, 1.3])
    put(fin, GOLD, st=False, p=newid(), l=6)
    put(chain([(25 * sx, 87.5, -1), (31 * sx, 91.5, 0.5)], [2.0, 1.4]) & (Z < 0), LAPIS, st=False)
    # Turquoise shoulder socket gem
    put(sd_ell((c1[0] + 10.5 * sx, 80.0, -7.5), (2.2, 2.2, 2.2)) < 0, GLOW[2], k=2, st=False)

# ================================================================ 6. ANUBIS JACKAL HEAD, TOWERING EARS & ROYAL NEMES HEADDRESS!
HY = 83.0
# Strong obsidian neck column
put((AX ** 2 + Z ** 2 < 9.2 ** 2) & (Y > 79.0) & (Y < 86.5), OBS_D, p=newid(), l=5)

# Sculpted obsidian jackal cranium + elongated angular snout jutting to Z=-26!
skull = sd_ell((0, 94.0, -1.5), (10.5, 9.2, 11.8))
snout = sd_ell((0, 90.0, -14.5), (5.8, 4.6, 10.8))
jaw   = sd_ell((0, 86.2, -13.0), (4.8, 2.8, 9.2))
hd_d  = smin(smin(skull, snout, 3.0), jaw, 2.0)
head_m = hd_d < 0
put(head_m, OBS, p=newid(), l=7)
put(head_m & (Y > 93.0) & (Z < -5.0), OBS_L, p=0)                         # highlight along snout bridge & brow
# Carved dark mouth cleft + golden bared canine fangs!
mouth_cut = (AX < 5.2) & (Y > 87.2) & (Y < 88.6) & (Z < -13.0) & (Z > -24.5)
put(head_m & mouth_cut, BLACK, st=False)
for sx in (1, -1):
    fang = chain([(3.2 * sx, 88.6, -19.5), (3.4 * sx, 86.4, -20.2)], [1.1, 0.6])
    put(fang, GOLD_L, st=False, p=newid(), l=8)
# Sculpted black jackal nose tip at very front of snout
put(sd_ell((0, 91.6, -24.6), (2.6, 1.9, 1.8)) < 0, BLACK, st=False, p=newid(), l=8)

# Fierce recessed predator eye sockets + ONE FLAT TURQUOISE GLOW COLOR (no pupil/glint!)
for sx in (1, -1):
    # Carve recessed dark eye socket 2 bricks deep into upper cheeks
    sock = ((X * sx > 3.6) & (X * sx < 9.8) & (Y > 93.2) & (Y < 97.6) & (Z > -14.8) & (Z < -8.5))
    put(head_m & sock, BLACK, st=False)
    # Angled predator eye slit (outer corner higher) recessed cleanly inside socket
    eye_slit = (
        (((X * sx > 4.4) & (X * sx < 7.2) & (Y > 94.4) & (Y < 95.8))
         | ((X * sx > 6.4) & (X * sx < 9.2) & (Y > 95.3) & (Y < 96.8)))
        & (Z > -13.8) & (Z < -10.4)
    )
    put(eye_slit, GLOW[5], k=5, st=False)
    # Golden Egyptian eye-kohl trim underneath the socket
    kohl = (X * sx > 4.2) & (X * sx < 10.4) & (Y > 92.4) & (Y < 93.5) & (Z > -14.0) & (Z < -9.0)
    put(head_m & kohl, GOLD, st=False)

# TOWERING POINTED ANUBIS JACKAL EARS (Y = 99..124) with golden ear-rims & hollow dark inner channels!
EAR_MASK = np.zeros(n, bool)
for sx in (1, -1):
    epts = [
        (6.8 * sx, 99.0, 0.5),
        (8.6 * sx, 107.0, 0.0),
        (9.6 * sx, 115.5, -0.8),
        (10.0 * sx, 123.5, -1.6),
    ]
    ear = chain(epts, [4.2, 3.6, 2.6, 1.2])
    EAR_MASK |= ear
    put(ear, OBS, p=newid(), l=8)
    # Gold outer rim bands on each ear (Egyptian royal ear-cuffs!)
    put(ear & (Y > 107.0) & (Y < 109.5), GOLD, st=False)
    put(ear & (Y > 114.5) & (Y < 116.5), GOLD_L, st=False)
    # Carved inner obsidian-black ear channel facing forward
    e_in = chain([(6.8 * sx, 101.0, -1.8), (8.6 * sx, 110.0, -1.8), (9.4 * sx, 118.0, -2.0)], [2.0, 1.7, 0.9])
    put(ear & e_in, BLACK, st=False)

# ROYAL GOLD & LAPIS STRIPED NEMES HEADDRESS (sweeping behind head + draping down front collarbones!)
NEMES = np.zeros(n, bool)
# Crown band wrapping forehead & sides behind ears
brow_band = (sd_ell((0, 98.5, 0.5), (12.8, 3.8, 12.6)) < 0) & (Y > 96.2) & (Y < 101.5) & (Z > -12.0)
NEMES |= brow_band
# Wide flared Nemes side wings behind ears (Y = 82..100, X = +-10..21)
for sx in (1, -1):
    wing_pts = [(10.5 * sx, 98.0, 2.5), (17.5 * sx, 94.0, 4.5), (19.5 * sx, 87.0, 4.0), (15.5 * sx, 82.0, 2.0)]
    NEMES |= chain(wing_pts, [4.2, 5.2, 4.8, 3.8])
    # Front-draping Nemes lappets resting cleanly atop the golden Usekh collar (moves cleanly with head!)
    lap_pts = [(13.5 * sx, 90.0, -5.0), (13.0 * sx, 84.5, -10.5), (12.4 * sx, 80.0, -13.2)]
    NEMES |= chain(lap_pts, [3.8, 3.6, 3.0])
# Broad back Nemes tail-cloth bridging smoothly into lapis mantle
NEMES |= chain([(0, 96.5, 9.5), (0, 89.0, 11.5), (0, 81.5, 11.5)], [10.5, 9.0, 7.2])
# Don't overwrite the jackal ears or face front
NEMES &= ~head_m & ~EAR_MASK
put(NEMES, GOLD, st=False, p=newid(), l=7)
# Crisp alternating royal LAPIS horizontal stripes across the entire Nemes!
put(NEMES & (np.floor(Y / 2.6) % 2 == 0), LAPIS, st=False)

# Golden Uraeus Cobra Crest on the forehead center!
uraeus = chain([(0, 98.0, -11.5), (0, 102.5, -13.0), (0, 106.5, -12.2)], [2.2, 2.6, 1.5])
put(uraeus, GOLD_L, st=False, p=newid(), l=9)
put(sd_ell((0, 103.5, -14.0), (1.4, 1.8, 1.1)) < 0, GLOW[2], k=2, st=False)

twist(False)

# ================================================================ 7. GIANT CURVED RUNIC KHOPESH (right hand, >= 2 bricks clear!)
# Straight grip passes through right fist center FC, flared wing-guard, straight forte -> sweeping hooked crescent blade!
FC = np.array(ARMS[-1][3])
# Direction angled cleanly outward (-X), downward (-Y), and forward (-Z) away from leg/cape!
DIR = np.array((-0.34, -0.90, -0.26))
DIR /= np.linalg.norm(DIR)
G = FC + DIR * 9.5         # guard position
P = FC - DIR * 9.2         # pommel position
L_TOT = 54.0               # total blade length (grand menacing Desert Miniboss khopesh!)

# Local orthonormal basis: a_ along blade axis, u_ in cutting-plane (curving outward/forward!), v_ thickness
a_ = DIR
ref_side = np.array((-0.85, 0.25, -0.45))
u_ = ref_side - np.dot(ref_side, a_) * a_
u_ /= np.linalg.norm(u_)
v_ = np.cross(a_, u_)
v_ /= np.linalg.norm(v_)

before = kind > 0
DX, DY, DZ = X - G[0], Y - G[1], Z - G[2]
tt = DX * a_[0] + DY * a_[1] + DZ * a_[2]
uu = DX * u_[0] + DY * u_[1] + DZ * u_[2]
vv = DX * v_[0] + DY * v_[1] + DZ * v_[2]
s = np.clip(tt / L_TOT, 0.0, 1.0)

# Iconic Khopesh S-curve spine centerline: straight forte (0..0.32), sweeps outward into bold sickle arc (0.32..1.0)!
curve_u = np.where(
    s < 0.32,
    0.0,
    13.5 * np.sin(np.clip((s - 0.32) / 0.68, 0.0, 1.0) * math.pi * 0.92),
)
# Blade widens through the crescent belly and tapers to a razor hooked tip
hw = np.where(
    s < 0.30,
    3.6,
    np.where(s < 0.82, 3.6 + 4.4 * np.sin((s - 0.30) / 0.52 * math.pi * 0.82), 5.6 * (1.0 - (s - 0.82) / 0.18)),
) + 0.4

du = uu - curve_u
blade = (tt > 0.0) & (tt < L_TOT) & (np.abs(du) < hw) & (np.abs(vv) < 1.65)
put(blade, OBS, st=False, p=newid(), l=3)
# Razor-sharp golden outer cutting edge along the convex sickle belly (+du side)!
put(blade & (du > hw - 2.3), GOLD, st=False)
put(blade & (du > hw - 1.1), GOLD_L, st=False)
# Thickened dark bronze inner spine ridge (-du side)
put(blade & (du < -hw + 1.6), GOLD_D, st=False)
# Glowing turquoise Egyptian runic power channel running along the crescent curve!
rune_ch = blade & (np.abs(du + 0.4) < 1.05) & (s > 0.14) & (s < 0.88) & (np.floor(tt / 4.2) % 3 != 2)
put(rune_ch, GLOW[2], k=2, st=False)
put(rune_ch & (np.abs(du + 0.4) < 0.55) & (np.abs(vv) > 0.7), GLOW[3], k=3, st=False)

# Winged Egyptian gold crossguard + turquoise gem
guard = (np.abs(tt + 0.5) < 2.6) & (np.abs(uu) < 11.5) & (np.abs(vv) < 2.5)
put(guard, GOLD, st=False, p=newid(), l=5)
put((np.abs(tt + 0.5) < 3.4) & (np.abs(uu) > 8.5) & (np.abs(uu) < 12.2) & (np.abs(vv) < 2.7), GOLD_L, st=False)
put((np.abs(tt + 0.5) < 2.2) & (np.abs(uu) < 2.4) & (np.abs(vv) > 1.5) & (np.abs(vv) < 3.4), GLOW[2], k=2, st=False)

# Straight wrapped leather grip passing right through the fist + golden jackal-sphere pommel
grip = (tt <= 0.0) & (tt > -np.linalg.norm(P - G)) & (uu ** 2 + vv ** 2 < 2.2 ** 2)
put(grip & (kind == 0), GRIP, st=False)
pommel = sd_ell(tuple(P), (3.0, 3.0, 3.0)) < 0
put(pommel, GOLD, st=False, p=newid(), l=5)

KHOPESH = blade | guard | grip | pommel | ((np.abs(tt + 0.5) < 3.4) & (np.abs(uu) < 12.2) & (np.abs(vv) < 3.5) & (kind > 0))
other = before & ~HAND
dil = other.copy()
for _ in range(2):
    for ax in range(3):
        dil = dil | np.roll(dil, 1, axis=ax) | np.roll(dil, -1, axis=ax)
ov = int((KHOPESH & other).sum())
cl = int((blade & (tt > 3.0) & dil).sum())
gh = int((grip & ~HAND & other).sum())
msg = f"KHOPESH_TEST overlap_non_hand={ov} blade_within_2_of_armor={cl} grip_outside_hand_touching={gh}"
open(os.path.join(OUT, "khopesh_test.txt"), "w").write(msg + "\n")
print(msg if ov == 0 and cl == 0 else "Error " + msg)

# ================================================================ 8. DROP FLOATERS (26-connected to feet)
solid0 = kind > 0
reach = np.zeros(n, bool)
reach[tuple(np.argwhere(solid0 & (Y < 3))[0])] = True
while True:
    g_ = reach.copy()
    for ax in range(3):
        g_ = g_ | np.roll(g_, 1, axis=ax) | np.roll(g_, -1, axis=ax)
    g_ &= solid0
    if g_.sum() == reach.sum():
        break
    reach = g_
print("FLOAT_DROPPED", int(solid0.sum() - reach.sum()))
kind[~reach] = 0

# ================================================================ 9. SEAM DARKENING + PALETTE QUANTIZATION (<= 16 solid colors)
solid = kind > 0
dark = np.zeros(n, bool)
for ax in range(3):
    for s_ in (1, -1):
        np_ = np.roll(pid, s_, axis=ax)
        nl = np.roll(lvl, s_, axis=ax)
        dark |= (pid > 0) & (np_ > 0) & (np_ != pid) & ((nl > lvl) | ((nl == lvl) & (np_ > pid)))
col[dark & (kind == 1)] *= 0.65
col *= np.clip(0.84 + 0.22 * (Y / 110.0), 0.84, 1.06)[..., None]
col = np.clip(col, 0.0, 1.0)

PAL = np.array([
    hx(h) for h in (
        "3f4252", "292b38", "1b1d28", "11121a", "090a0f",   # obsidian -> black (5)
        "ffe066", "e0a628", "996814",                        # Egyptian gold (3)
        "ebd09a", "c7a163", "8c6b3a",                        # desert sandstone (3)
        "285cc4", "183982",                                  # royal lapis (2)
        "9c2b30", "66191e",                                  # royal crimson cape (2)
        "4a2819",                                            # leather grip (1) -> 16 total!
    )
])
sol = kind == 1
cs = col[sol]
dd = ((cs[:, None, :] - PAL[None]) ** 2).sum(-1)
col[sol] = PAL[np.argmin(dd, 1)]
print("PALETTE", len(PAL), "colours in use:", len(np.unique(np.argmin(dd, 1))))

# ================================================================ 10. MESH + ROBLOX SQUARE STUDS
def lin(c):
    return np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)


def exposed(mask, ax, s):
    nb = np.roll(solid, -s, axis=ax)
    sl = [slice(None)] * 3
    sl[ax] = -1 if s > 0 else 0
    nb[tuple(sl)] = False
    return mask & ~nb


STUD_PNG = os.path.join(SKILL_ROOT, "assets", "roblox_square_studs.png")


def build(name, mask):
    verts, faces, cols, uvs = [], [], [], []
    nv = 0
    for ax in range(3):
        u, w = [k for k in range(3) if k != ax]
        for s in (1, -1):
            e = np.argwhere(exposed(mask, ax, s))
            if not len(e):
                continue
            base = lo + e
            off = np.zeros(3)
            off[ax] = 1 if s > 0 else 0
            q, t = [], []
            for du, dw in ((0, 0), (1, 0), (1, 1), (0, 1)):
                dd_ = off.copy()
                dd_[u] = du
                dd_[w] = dw
                q.append(base + dd_)
                t.append(np.stack([(e[:, u] + du) / 16.0, (e[:, w] + dw) / 16.0], 1))
            q = np.stack(q, 1)
            t = np.stack(t, 1)
            k = len(e)
            idx = nv + np.arange(4 * k).reshape(k, 4)
            if not ((s > 0) != (ax == 1)):
                t = t[:, ::-1]
                q = q[:, ::-1]
            verts.append(q.reshape(-1, 3))
            faces.append(idx)
            nv += 4 * k
            uvs.append(t.reshape(-1, 2))
            cols.append(np.repeat(col[e[:, 0], e[:, 1], e[:, 2]], 4, axis=0))
    Vt = np.concatenate(verts)
    Cv = np.concatenate(cols)
    UV = np.concatenate(uvs)
    Vb = np.stack([Vt[:, 0], Vt[:, 2], Vt[:, 1]], 1)
    me = bpy.data.meshes.new(name)
    me.from_pydata(Vb.tolist(), [], np.concatenate(faces).tolist())
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", np.concatenate([lin(np.clip(Cv, 0, 1)), np.ones((len(Cv), 1))], 1).ravel())
    ul = me.uv_layers.new(name="UVMap")
    li = np.zeros(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", li)
    ul.data.foreach_set("uv", UV[li].ravel())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)

body = build(ID, kind == 1)
m = bpy.data.materials.new("Brick")
m.use_nodes = True
nt = m.node_tree
bs = nt.nodes["Principled BSDF"]
at = nt.nodes.new("ShaderNodeAttribute")
at.attribute_name = "Col"
bs.inputs["Roughness"].default_value = 0.58
tx = nt.nodes.new("ShaderNodeTexImage")
tx.image = bpy.data.images.load(STUD_PNG)
tx.interpolation = "Linear"
tx.image.colorspace_settings.name = "Non-Color"
mx = nt.nodes.new("ShaderNodeMix")
mx.data_type = "RGBA"
mx.blend_type = "OVERLAY"
mx.inputs["Factor"].default_value = 1.0
nt.links.new(at.outputs["Color"], mx.inputs[6])
nt.links.new(tx.outputs["Color"], mx.inputs[7])
nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
body.data.materials.append(m)
body["glow"] = False

for k, c in GLOW.items():
    if not (kind == k).any():
        continue
    o = build("Glow%d" % k, kind == k)
    gm = bpy.data.materials.new("Glow%d" % k)
    gm.use_nodes = True
    b2 = gm.node_tree.nodes["Principled BSDF"]
    cl = (*lin(c), 1.0)
    b2.inputs["Base Color"].default_value = cl
    b2.inputs["Emission Color"].default_value = cl
    b2.inputs["Emission Strength"].default_value = 4.8
    gm.diffuse_color = cl
    o.data.materials.append(gm)
    o.color = cl

print("VOX_OK", int((kind > 0).sum()), "bricks", len(body.data.polygons), "faces")


def B(x, y, z):
    return Vector((x, z, y))


def render_all():
    sc = bpy.context.scene
    ENG = "BLENDER_EEVEE" if "BLENDER_EEVEE" in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys() else "BLENDER_EEVEE_NEXT"
    # Subtle turquoise eye point lights + warm desert studio sun/fill lighting
    for nm, pos, e in (("EyeL", (6.5, 95.5, -15), 55), ("EyeR", (-6.5, 95.5, -15), 55)):
        L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, "POINT"))
        sc.collection.objects.link(L)
        L.data.energy = e
        L.data.color = (0.15, 0.95, 0.92)
        L.data.shadow_soft_size = 1.0
        L.location = B(*pos)
    for nm, e, rot, an in (("Sun", 3.0, (50, 0, -14), 22), ("FillL", 1.6, (62, 0, -80), 40), ("FillR", 1.8, (62, 0, 80), 40), ("Back", 1.0, (60, 0, 170), 40)):
        L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, "SUN"))
        sc.collection.objects.link(L)
        L.data.energy = e
        L.data.angle = math.radians(an)
        L.rotation_euler = tuple(math.radians(v) for v in rot)

    sh = sc.display.shading
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x = sc.render.resolution_y = 900
    sc.world = sc.world or bpy.data.worlds.new("W")
    sc.world.color = (0.82, 0.78, 0.72)
    for attr in ("use_gtao", "use_raytracing"):
        try:
            setattr(sc.eevee, attr, True)
        except Exception:
            pass
    me = bpy.data.meshes.new("G")
    s_ = 3000
    me.from_pydata([(-s_, -s_, -0.5), (s_, -s_, -0.5), (s_, s_, -0.5), (-s_, s_, -0.5)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new("Ground", me)
    sc.collection.objects.link(g)
    gm = bpy.data.materials.new("Gnd")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.58, 0.50, 0.38, 1.0)
    me.materials.append(gm)

    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.clip_end = 5000

    def view(name, tgt, dist, az, el, lens=50, ortho=None):
        t = B(*tgt)
        dv = Vector((
            math.cos(math.radians(el)) * math.sin(math.radians(az)),
            -math.cos(math.radians(el)) * math.cos(math.radians(az)),
            math.sin(math.radians(el)),
        ))
        cam.location = t + dv * dist
        cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.data.type = "ORTHO" if ortho else "PERSP"
        if ortho:
            cam.data.ortho_scale = ortho
        p = os.path.join(REN, "%s_%s.png" % (ID, name))
        sc.render.engine = ENG
        sc.render.film_transparent = False
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        sc.render.engine = "BLENDER_WORKBENCH"
        sh.light = "FLAT"
        sh.color_type = "OBJECT"
        sh.show_shadows = False
        sh.show_cavity = False
        g.hide_render = True
        sc.render.film_transparent = True
        sc.render.filepath = p[:-4] + "_mask.png"
        bpy.ops.render.render(write_still=True)
        sc.render.film_transparent = False
        keep = tuple(sc.world.color)
        sc.world.color = (0, 0, 0)
        sh.background_type = "WORLD"
        body.color = (0, 0, 0, 1)
        sc.render.filepath = p[:-4] + "_glow.png"
        bpy.ops.render.render(write_still=True)
        sc.world.color = keep
        g.hide_render = False

    for nm, az, el, os_, tg in (
        ("ortho_front", 0, 0, 138, (-12, 61, 0)),
        ("ortho_side", 90, 0, 138, (0, 61, 0)),
        ("ortho_back", 180, 0, 138, (-12, 61, 0)),
        ("ortho_top", 0, 89.9, 138, (-12, 55, 0)),
    ):
        if not ONLY or nm in ONLY:
            view(nm, tg, 420, az, el, ortho=os_)

    for nm, a in (
        ("rest_34",   ((-12, 58, 0), 255, -35, 10)),
        ("rest_side", ((0, 58, 0), 305, 90, 5)),
        ("rest_front",((-12, 58, 0), 305, 0, 6)),
        ("rest_back", ((-8, 58, 0), 305, 160, 12)),
        ("face",      ((0, 96, -16), 86, 0, 5)),
        ("headside",  ((0, 99, -4), 110, 90, 20)),
        ("head34",    ((0, 98, -10), 94, -36, 10)),
        ("footfront", ((22, 9, -8), 60, 0, 6)),
        ("sword",     ((-52, 26, -22), 115, -38, 8)),
        ("grip",      ((-46, 55, -17), 52, -35, 14)),
    ):
        if ONLY and nm not in ONLY:
            continue
        view(nm, *a)


argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = [a for a in argv if a not in ("render", "views")]
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + ".blend"))
if "render" in argv:
    render_all()

# ================================================================ 11. RIG EXPORT (24-bone Roblox-ready skinned GLB!)
def tw(p):
    t = np.radians(8.0) * np.clip((p[1] - 52.0) / 20.0, 0.0, 1.0)
    return (p[0] * np.cos(t) + p[2] * np.sin(t), p[1], -p[0] * np.sin(t) + p[2] * np.cos(t))


RIG = [
    ("root", None, (0, 0, 0), (0, 6, 0)),
    ("hips", "root", (0, 50, 0), (0, 62, 0)),
    ("spine", "hips", (0, 62, 0), (0, 72, 0)),
    ("chest", "spine", (0, 72, 0), (0, 82, 0)),
    ("neck", "chest", (0, 82, 0), (0, 86, 0)),
    ("head", "neck", (0, 86, 0), (0, 118, 0)),
]
OVR = [
    (((Y > 83.0) & (AX < 20.0) & (Z < 13.0)) | (Y > 99.0) | NEMES | EAR_MASK, "head"),
    (loin, "hips"),
]
for sx, sd in ((1, "L"), (-1, "R")):
    sh, el, wr, fc = (tw(q) for q in ARMS[sx])
    hip, knee, ank = LEGS[sx]
    RIG += [
        ("shoulder" + sd, "chest", tw((12 * sx, 80, 0)), sh),
        ("upperarm" + sd, "shoulder" + sd, sh, el),
        ("forearm" + sd, "upperarm" + sd, el, wr),
        ("hand" + sd, "forearm" + sd, wr, fc),
        ("thigh" + sd, "hips", hip, knee),
        ("shin" + sd, "thigh" + sd, knee, ank),
        ("foot" + sd, "shin" + sd, ank, (ank[0], 2.0, ank[2] - 16)),
    ]
OVR += [(HAND, "handR"), (KHOPESH, "handR")]
CAPE_B = []
for sd, a in (("L", 0.72), ("R", -0.72)):
    pts = [(np.clip(27 + 0.20 * (82 - y), 0, None) * np.sin(a), y, 1 + (16 + 0.14 * (82 - y)) * np.cos(a)) for y in (82, 56, 30, 6)]
    CAPE_B += [("cape%s%d" % (sd, i + 1), "chest" if i == 0 else "cape%s%d" % (sd, i), pts[i], pts[i + 1]) for i in range(3)]
RIG += CAPE_B
OVR += brick_rig.limb(X, Y, Z, cape & (kind == 1), CAPE_B)

brick_rig.export(
    ID, OUT, lo, kind, col, RIG, OVR,
    glow=GLOW,
    pose={"head": (0, 0, 22), "upperarmL": (-42, 0, 0), "forearmR": (28, 0, 0), "thighL": (28, 0, 0), "capeR2": (24, 0, 0)},
    render="render" in argv,
)
print("BL_OK")
