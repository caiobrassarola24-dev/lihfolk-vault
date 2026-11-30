# Deep Diver Dummy - Ocean World Training Dummy (stud-voxel brick pipeline, Round 2 1:1 refinement).
# Reference = user 4-view turnaround (3/4 Hero, Front, Side, Back).
# GLOW: subtle
# Design coords: x right (= dummy's LEFT), y up, z back (front = -z). 1 voxel = 1 unit (= 2.5 studs in game).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = r'C:\Users\caiom\.gemini\config\plugins\lihfolk\skills\lihfolk-stud-voxel'
sys.path.insert(0, next(p for p in (os.path.join(SKILL, 'scripts'), os.path.join(HERE, '..', '..', 'scripts')) if os.path.exists(os.path.join(p, 'brick_rig.py'))))
import brick_rig
OUT = os.path.join(HERE, 'out_' + os.path.splitext(os.path.basename(__file__))[0]); REN = os.path.join(OUT, 'render'); os.makedirs(REN, exist_ok=True)
ID = 'DeepDiverDummy'
STUD_PNG = os.path.join(SKILL, 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-25, 25], Y in [0, 64], Z in [-16, 22]
lo = np.array((-25.0, -0.5, -16.0)); hi = np.array((25.0, 63.5, 22.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours + 1 emissive glow colour)
BAS_L, BAS        = hx('726a87'), hx('433e57')                      # Pedestal top deck/collar & slate body
WD_L, WD          = hx('b86b35'), hx('7d421a')                      # Ribbed wooden post
BRZ_L, BRZ, BRZ_D = hx('b56122'), hx('8a4414'), hx('5c2a0a')        # Rich copper-bronze diving helmet dome & backpack tank
GLD_L, GLD        = hx('ffdc42'), hx('f0a31a')                      # Bright brass helmet ribs, riveted cuffs, chestplate & brackets
NVY_L, NVY, NVY_D = hx('3e4782'), hx('262d5c'), hx('161830')        # Dark navy diving suit arms, torso & pedestal dark recess
HOSE_L, HOSE_D    = hx('32ebd9'), hx('15a39c')                      # Bright cyan-teal corrugated oxygen hose
RED, WHT          = hx('cc2224'), hx('f7f5f0')                      # Bullseye target rings
GLOW = {2: hx('44fff6')}                                            # Glowing cyan visor, side portholes, backpack bubbles & base strips

def put(m, rgb, k=1, st=True, p=0, l=0.0):
    col[m] = rgb; kind[m] = k; stud[m] = st; pid[m] = p; lvl[m] = l

def sd_cap(a, b, ra, rb, xs=AX):
    a = np.array(a, float); b = np.array(b, float); ab = b - a
    t = np.clip(((xs - a[0]) * ab[0] + (Y - a[1]) * ab[1] + (Z - a[2]) * ab[2]) / max(ab.dot(ab), 1e-6), 0, 1)
    d = np.sqrt((xs - a[0] - ab[0] * t) ** 2 + (Y - a[1] - ab[1] * t) ** 2 + (Z - a[2] - ab[2] * t) ** 2)
    return d - (ra + (rb - ra) * t)

NEXT = [10]
def newid(): NEXT[0] += 1; return NEXT[0]

# ================================================================
# 1. SHARED OCEAN TECH-STONE PEDESTAL BASE + WOODEN POST & RIVETED COLLAR (Y = 0..21.5)
# ================================================================
m_base = (Y >= -0.5) & (Y < 5.6) & (AX < 12.6) & (AZ < 10.8) & ((AX + AZ) < 20.6)
p_bs = newid()
put(m_base, BAS, p=p_bs, l=1); keep[m_base] = True
put(m_base & (Y < 1.2), NVY_D, p=p_bs, l=1)
put(m_base & (Y >= 4.4), BAS_L, p=p_bs, l=1)

m_slot_fb = (Y >= 1.2) & (Y < 4.0) & (AX < 7.2) & (AZ >= 9.4) & (AZ < 10.8)
m_slot_lr = (Y >= 1.2) & (Y < 4.0) & (AZ < 5.6) & (AX >= 11.2) & (AX < 12.6)
put(m_slot_fb | m_slot_lr, NVY_D, p=p_bs, l=1)
m_glow_fb = (Y >= 1.6) & (Y < 3.4) & (AX < 5.8) & (AZ >= 9.6) & (AZ < 10.8)
m_glow_lr = (Y >= 1.6) & (Y < 3.4) & (AZ < 4.4) & (AX >= 11.4) & (AX < 12.6)
put(m_glow_fb | m_glow_lr, GLOW[2], k=2, st=False, p=newid(), l=2)

m_deck = (Y >= 5.4) & (Y < 7.6) & (AX < 10.6) & (AZ < 9.0) & ((AX + AZ) < 17.6)
p_dk = newid()
put(m_deck, BAS_L, p=p_dk, l=2); keep[m_deck] = True
dk_grid = (np.abs(AX - 4.5) < 0.45) | (np.abs(AZ - 4.0) < 0.45)
put(m_deck & (Y >= 6.6) & dk_grid, BAS, p=p_dk, l=2)

m_bcorn = (Y >= 5.4) & (Y < 8.4) & (AX >= 6.8) & (AX < 11.4) & (AZ >= 5.4) & (AZ < 9.6) & ((AX + AZ) < 19.2)
p_bc = newid()
put(m_bcorn, GLD, p=p_bc, l=3); keep[m_bcorn] = True
put(m_bcorn & (Y >= 7.0), GLD_L, p=p_bc, l=3)

m_sock = (Y >= 7.4) & (Y < 9.0) & (AX < 4.8) & (AZ < 4.8) & ((AX + AZ) < 8.2)
put(m_sock, BAS, p=newid(), l=2)

m_post = (Y >= 8.8) & (Y < 21.5) & (AX < 3.6) & (AZ < 3.6) & ~((AX > 2.8) & (AZ > 2.8))
p_pst = newid()
put(m_post, WD_L, p=p_pst, l=2)
put(m_post & ((np.abs(AX - 1.5) < 0.45) | (np.abs(AZ - 1.5) < 0.45)), WD, p=p_pst, l=2)

m_pband = (Y >= 12.2) & (Y < 15.4) & (AX < 4.5) & (AZ < 4.5) & ~((AX > 3.7) & (AZ > 3.7))
p_pb = newid()
put(m_pband, BAS_L, p=p_pb, l=3); keep[m_pband] = True
put(m_pband & (Y < 13.1), BAS, p=p_pb, l=3)
m_priv = (Y >= 13.2) & (Y < 14.5) & (
    ((AZ >= 4.1) & (AZ < 5.1) & (np.abs(AX - 2.0) < 0.75)) |
    ((AX >= 4.1) & (AX < 5.1) & (np.abs(AZ - 2.0) < 0.75))
)
put(m_priv, BAS, p=p_pb, l=4); keep[m_priv] = True

# ================================================================
# 2. NAVY DIVING SUIT TORSO + OCTAGONAL GOLD CHESTPLATE + BIG BULLSEYE + SHOULDER STRAPS (Y = 20.5..39.0)
# ================================================================
m_torso = (Y >= 20.5) & (Y < 38.4) & (AX < 9.8) & (AZ < 6.8) & ~((AX > 8.4) & (AZ > 5.4))
p_tr = newid()
put(m_torso, NVY, p=p_tr, l=3); keep[m_torso] = True
put(m_torso & (Y < 22.8), NVY_D, p=p_tr, l=3)
put(m_torso & (Y >= 36.2), NVY_L, p=p_tr, l=3)

# Bold Octagonal Orange-Gold Chestplate (Y in [20.6..36.2], |X| < 8.6, Z in [-8.6..-4.8])
cy_ch = np.abs(Y - 28.4)
m_chest = (Y >= 20.6) & (Y < 36.2) & (AX < 8.6) & (Z >= -8.6) & (Z < -4.8) & ((AX + cy_ch) < 13.8)
p_ch = newid()
put(m_chest, GLD, p=p_ch, l=4); keep[m_chest] = True
put(m_chest & ((Y >= 34.4) | (AX >= 7.2) | ((AX + cy_ch) >= 12.6)), GLD_L, p=p_ch, l=4)
put(m_chest & (Y < 22.4), BRZ_L, p=p_ch, l=4)

# Two Crisp Narrower Golden Shoulder Harness Straps (leaving navy collar visible between them!)
m_strap = (AX >= 5.6) & (AX < 8.6) & (
    ((Y >= 34.4) & (Y < 39.2) & (Z >= -7.8) & (Z < 8.4)) |
    ((Y >= 24.0) & (Y < 36.0) & (Z >= 5.2) & (Z < 7.8))
)
put(m_strap, GLD, p=p_ch, l=5); keep[m_strap] = True
put(m_strap & (Y >= 37.6), GLD_L, p=p_ch, l=5)

# Big Bold Octagonal Red-White-Red Bullseye Target inlaid in Chestplate (X=0, Y=28.4, Z in [-9.4..-7.6])
d_oct = np.maximum(np.maximum(AX, cy_ch), (AX + cy_ch) * 0.72)
m_tgt = (d_oct < 6.0) & (Z >= -9.4) & (Z < -7.6)
p_tg = newid()
put(m_tgt, RED, p=p_tg, l=6); keep[m_tgt] = True
put(m_tgt & (d_oct >= 2.7) & (d_oct < 4.4), WHT, p=p_tg, l=6)
put(m_tgt & (d_oct >= 1.3) & (d_oct < 2.7), RED, p=p_tg, l=6)
put(m_tgt & (d_oct < 1.3), WHT, p=p_tg, l=6)

# ================================================================
# 3. CHUNKY BULKY NAVY DIVING ARMS + THICK GOLDEN RIVETED WRIST CUFFS + FISTS (Y = 17.6..38.0)
# ================================================================
# Broad sloped navy shoulder pauldrons & chunky outward-angled diving suit arms!
m_shld = sd_cap((9.4, 34.6, 0.0), (15.4, 32.0, 0.0), 4.6, 4.4) < 0
m_farm = sd_cap((15.0, 31.2, 0.0), (17.2, 22.0, 0.0), 4.2, 3.8) < 0
# Chunky Diving Mittens / Fists with inner thumb block
m_fist = (AX >= 12.8) & (AX < 21.4) & (Y >= 17.4) & (Y < 23.6) & (AZ < 4.0) & ~((AX > 19.6) & (Y < 19.4)) & ~((AX < 14.0) & (Y < 19.0))
m_arm_all = m_shld | m_farm | m_fist
p_ar = newid()
put(m_arm_all, NVY, p=p_ar, l=3); keep[m_arm_all] = True
put(m_arm_all & (Y >= 33.4), NVY_L, p=p_ar, l=3)
put(m_arm_all & (Y < 20.6), NVY_D, p=p_ar, l=3)
# Crisp dark joint crease between upper shoulder dome and lower arm
put(m_arm_all & (np.abs(Y - 29.8) < 0.7) & (AX >= 10.0), NVY_D, p=p_ar, l=3)

# Thick Angled Golden Riveted Wrist Cuffs around Forearms (|X| in [12.0..22.2], Y ~ 23.0..27.8)
cuff_yc = 24.4 + (AX - 12.4) * 0.28
m_cuff = (AX >= 12.0) & (AX < 22.2) & (np.abs(Y - cuff_yc) < 2.2) & (AZ < 4.9) & ~((AX > 21.0) & (AZ > 3.8))
p_cf = newid()
put(m_cuff, GLD, p=p_cf, l=5); keep[m_cuff] = True
put(m_cuff & (Y >= cuff_yc + 0.7), GLD_L, p=p_cf, l=5)
# Crisp Protruding Brass Cuff Rivets
m_criv = (np.abs(Y - cuff_yc) < 0.9) & (
    ((AZ >= 4.4) & (AZ < 5.7) & ((np.abs(AX - 14.6) < 0.8) | (np.abs(AX - 19.2) < 0.8))) |
    ((AX >= 21.6) & (AX < 23.0) & (AZ < 1.0))
)
put(m_criv, GLD_L, p=p_cf, l=6); keep[m_criv] = True

# ================================================================
# 4. BROAD ROUNDED COPPER-BRONZE DIVING HELMET + BRASS CAGE + CYAN VISOR & PORTHOLES (Y = 37.0..58.2)
# ================================================================
# Brass neck collar ring
m_hneck = (Y >= 37.0) & (Y < 39.6) & (AX < 8.4) & (AZ < 7.8) & ((AX + AZ) < 14.2)
p_hm = newid()
put(m_hneck, GLD, p=p_hm, l=5); keep[m_hneck] = True

# WIDE, CHUBBY Rounded-Faceted Copper-Bronze Diving Helmet Dome (centered X=0, Y=46.8, Z=0.4, radius ~ 10.6 wide!)
hy = Y - 46.8
r_helm = np.sqrt((AX / 10.6) ** 2 + (hy / 9.4) ** 2 + ((Z - 0.4) / 9.8) ** 2)
m_hdome = (r_helm < 1.0) & (Y >= 38.6)
put(m_hdome, BRZ, p=p_hm, l=4); keep[m_hdome] = True
put(m_hdome & (Y >= 49.4), BRZ_L, p=p_hm, l=4)
put(m_hdome & (Y < 41.2), BRZ_D, p=p_hm, l=4)
# Subtle vertical dark panel seams on back copper dome (matches Back view!)
put(m_hdome & (Z >= 3.0) & ((np.abs(AX - 4.4) < 0.48) | (np.abs(AX - 8.2) < 0.48)), BRZ_D, p=p_hm, l=4)

# Crisp Narrow Brass Rivet Studs & Side Rib Straps on the Rich Copper Dome (keeping dome unmistakably COPPER-BRONZE!)
m_hrib_f = (r_helm >= 0.92) & (r_helm < 1.06) & (Z < 1.0) & (Y >= 39.8) & (
    ((AX < 1.0) & (Y >= 52.6)) |
    ((np.abs(AX - 7.4) < 0.75) & (Y >= 40.4) & (Y < 53.0) & (Z >= -6.4) & (Z < 0.0))
)
# Crisp protruding brass rivets spaced symmetrically around the copper dome brow & cheeks
m_hriv = (r_helm >= 0.95) & (r_helm < 1.11) & (Z < 2.0) & (
    ((np.abs(AX - 4.6) < 0.85) & (np.abs(Y - 53.8) < 0.85)) |
    ((np.abs(AX - 8.2) < 0.85) & (np.abs(Y - 51.0) < 0.85)) |
    ((np.abs(AX - 8.2) < 0.85) & (np.abs(Y - 41.2) < 0.85)) |
    ((AX < 0.9) & (np.abs(Y - 54.8) < 0.85))
)
put(m_hrib_f | m_hriv, GLD, p=p_hm, l=5); keep[m_hrib_f | m_hriv] = True
put((m_hrib_f | m_hriv) & (Y >= 50.0), GLD_L, p=p_hm, l=5)

# Small Flat-Topped Golden Top Exhaust Valve Cap (Y in [55.6..58.2], |X| < 2.5, |Z| < 2.5)
m_hcap = (Y >= 55.6) & (Y < 58.2) & (AX < 2.6) & (AZ < 2.6) & ~((AX > 1.8) & (Y >= 57.0))
put(m_hcap, GLD_L, p=p_hm, l=6); keep[m_hcap] = True
put(m_hcap & (Y < 56.8), GLD, p=p_hm, l=6)

# Large Front Glowing Cyan Square Viewport + Crisp Gold Bezel (leaving lush bronze dome visible on left, right & top!)
m_vbez = (AX < 5.8) & (Y >= 40.8) & (Y < 51.4) & (Z >= -10.8) & (Z < -7.2) & ~((AX > 4.8) & (np.abs(Y - 46.1) > 4.4))
put(m_vbez, GLD, p=p_hm, l=6); keep[m_vbez] = True
put(m_vbez & (Y >= 49.0), GLD_L, p=p_hm, l=6)
m_vriv = (Z >= -11.3) & (Z < -9.4) & (
    ((np.abs(AX - 4.4) < 0.75) & ((np.abs(Y - 42.0) < 0.75) | (np.abs(Y - 50.2) < 0.75))) |
    ((AX < 0.9) & (np.abs(Y - 41.2) < 0.75))
)
put(m_vriv, GLD_L, p=p_hm, l=7); keep[m_vriv] = True
# Bright Glowing Cyan Front Glass Window
m_visor = (AX < 4.0) & (Y >= 42.4) & (Y < 49.8) & (Z >= -10.6) & (Z < -8.0)
put(m_visor, GLOW[2], k=2, st=False, p=newid(), l=7)

# Left & Right Side Glowing Cyan Square Portholes + Gold Bezels (|X| in [9.2..12.2], Y in [43.0..48.8], |Z| < 3.2)
m_pbez = (AX >= 9.0) & (AX < 12.2) & (Y >= 43.0) & (Y < 48.8) & (AZ < 3.2)
put(m_pbez, GLD, p=p_hm, l=6); keep[m_pbez] = True
put(m_pbez & (Y >= 47.2), GLD_L, p=p_hm, l=6)
m_pglow = (AX >= 10.6) & (AX < 12.4) & (Y >= 44.2) & (Y < 47.6) & (AZ < 1.9)
put(m_pglow, GLOW[2], k=2, st=False, p=newid(), l=7)

# ================================================================
# 5. COPPER OXYGEN BACKPACK TANK + 3 SEPARATED ASCENDING CYAN BUBBLES + CORRUGATED CYAN AIR HOSE
# ================================================================
m_tank = (Z >= 6.8) & (Z < 15.6) & (Y >= 23.0) & (Y < 41.8) & (AX < 8.4) & ~((AX > 7.4) & (Z > 14.6))
p_tk = newid()
put(m_tank, BRZ, p=p_tk, l=4); keep[m_tank] = True
put(m_tank & (Z >= 14.0), BRZ_L, p=p_tk, l=4)
# Heavy Golden Frame & Corner Brackets around Backpack Tank
m_tk_bkt = (
    ((Z >= 12.2) & (Z < 16.2) & ((((Y >= 22.8) & (Y < 26.2)) | ((Y >= 38.4) & (Y < 42.0))) & (AX >= 4.4) & (AX < 8.8))) |
    ((Z >= 12.8) & (Z < 16.0) & (AX >= 6.6) & (AX < 8.8) & (Y >= 23.0) & (Y < 41.8)) |
    ((Z >= 8.2) & (Z < 15.8) & (Y >= 39.8) & (Y < 42.2) & (AX < 8.6)) |
    ((Z >= 8.2) & (Z < 15.8) & (Y >= 22.8) & (Y < 24.8) & (AX < 8.6))
)
put(m_tk_bkt, GLD, p=p_tk, l=5); keep[m_tk_bkt] = True
put(m_tk_bkt & (Y >= 38.4), GLD_L, p=p_tk, l=5)

# 3 CLEANLY SEPARATED Ascending Glowing Cyan Hollow Bubble Squares on Back Face of Tank (Z in [14.8..16.3])
# Clear copper gaps between all 3 bubbles!
b1 = (np.maximum(np.abs(X - 4.0), np.abs(Y - 26.2)) < 1.05)
b2_out = (np.maximum(np.abs(X - 1.2), np.abs(Y - 30.2)) < 1.75)
b2_in  = (np.maximum(np.abs(X - 1.2), np.abs(Y - 30.2)) < 0.75)
b3_out = (np.maximum(np.abs(X + 2.8), np.abs(Y - 35.8)) < 2.45)
b3_in  = (np.maximum(np.abs(X + 2.8), np.abs(Y - 35.8)) < 1.35)
m_bub = (Z >= 14.8) & (Z < 16.4) & (b1 | (b2_out & ~b2_in) | (b3_out & ~b3_in))
put(m_bub, GLOW[2], k=2, st=False, p=newid(), l=7)

# Smoothly Arched Bright Cyan Corrugated Air Hose (exits behind top valve at Y=56.2 so it stays tucked in Front view!)
hose_pts = [(0.0, 56.0, 2.2), (0.0, 58.2, 6.4), (0.0, 57.6, 10.6), (0.0, 54.0, 12.8), (0.0, 48.2, 13.0), (0.0, 41.2, 12.0)]
m_hose = np.zeros(n, bool)
for a, b in zip(hose_pts, hose_pts[1:]):
    m_hose |= sd_cap(a, b, 2.25, 2.25, xs=X) < 0
p_hs = newid()
put(m_hose, HOSE_L, p=p_hs, l=5); keep[m_hose] = True
# Subtle dark-teal corrugated rib rings (mostly bright cyan-aqua!)
hose_s = np.arctan2(Y - 46.0, Z - 5.5) * 9.0 + Y * 0.45
hose_rib = (np.floor(hose_s * 1.1) % 3) == 0
put(m_hose & hose_rib, HOSE_D, p=p_hs, l=5)

# ================================================================
# CONNECTIVITY, SEAMS & PALETTE SNAP
# ================================================================
def _dil(m):
    o = m
    for ax in range(3):
        a_ = [slice(None)] * 3; b_ = [slice(None)] * 3; a_[ax] = slice(1, None); b_[ax] = slice(None, -1)
        t = o.copy(); t[tuple(a_)] |= o[tuple(b_)]; t[tuple(b_)] |= o[tuple(a_)]; o = t
    return o

_sol = kind > 0
_ix = np.argwhere(_sol); _a, _b = _ix.min(0), _ix.max(0) + 1
_sc = _sol[_a[0]:_b[0], _a[1]:_b[1], _a[2]:_b[2]]
_reach = np.zeros_like(_sc)
_seed = np.argwhere(_sc[_sc.shape[0] // 2, :, _sc.shape[2] // 2])
_reach[_sc.shape[0] // 2, _seed[0][0], _sc.shape[2] // 2] = True
for _it in range(2000):
    _nr = _dil(_reach) & _sc
    if _it % 8 == 0 and _nr.sum() == _reach.sum(): break
    _reach = _nr
_drop = _sc & ~_reach
if _drop.any():
    print('DROP_FLOATING', int(_drop.sum()), 'bricks')
    kind[_a[0]:_b[0], _a[1]:_b[1], _a[2]:_b[2]][_drop] = 0

solid = kind > 0
dark = np.zeros(n, bool)
for ax in range(3):
    for s in (1, -1):
        np_ = np.roll(pid, s, axis=ax); nl = np.roll(lvl, s, axis=ax)
        dark |= (pid > 0) & (np_ > 0) & (np_ != pid) & (nl > lvl)
col[dark & (kind == 1) & ~keep] *= .82
col = np.clip(col, 0, 1)

PAL = np.array([
    BAS_L, BAS,
    WD_L, WD,
    BRZ_L, BRZ, BRZ_D,
    GLD_L, GLD,
    NVY_L, NVY, NVY_D,
    HOSE_L, HOSE_D,
    RED, WHT
])
sol = kind == 1
cs = col[sol]; dd = ((cs[:, None, :] - PAL[None]) ** 2).sum(-1)
col[sol] = PAL[np.argmin(dd, 1)]
print('PALETTE', len(PAL), 'colours in use:', len(np.unique(np.argmin(dd, 1))))

# ================================================================
# MESH + STUDS + RENDER + RIG EXPORT
# ================================================================
def lin(c): return np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
def exposed(mask, ax, s):
    nb = np.roll(solid, -s, axis=ax)
    sl = [slice(None)] * 3; sl[ax] = -1 if s > 0 else 0; nb[tuple(sl)] = False
    return mask & ~nb

def build(name, mask, with_studs):
    verts = []; faces = []; cols = []; uvs = []; nv = 0
    for ax in range(3):
        u, w = [k for k in range(3) if k != ax]
        for s in (1, -1):
            e = np.argwhere(exposed(mask, ax, s))
            if not len(e): continue
            base = lo + e; off = np.zeros(3); off[ax] = 1 if s > 0 else 0
            q = []; t = []
            for du, dw in ((0, 0), (1, 0), (1, 1), (0, 1)):
                dd = off.copy(); dd[u] = du; dd[w] = dw; q.append(base + dd)
                t.append(np.stack([(e[:, u] + du) / 16.0, (e[:, w] + dw) / 16.0], 1))
            q = np.stack(q, 1); t = np.stack(t, 1); k = len(e)
            idx = nv + np.arange(4 * k).reshape(k, 4)
            if not ((s > 0) != (ax == 1)): idx = idx[:, ::-1]; t = t[:, ::-1]; q = q[:, ::-1]; idx = nv + np.arange(4 * k).reshape(k, 4)
            verts.append(q.reshape(-1, 3)); faces.append(idx); nv += 4 * k; uvs.append(t.reshape(-1, 2))
            cols.append(np.repeat(col[e[:, 0], e[:, 1], e[:, 2]], 4, axis=0))
    Vt = np.concatenate(verts); Cv = np.concatenate(cols); UV = np.concatenate(uvs)
    Vb = np.stack([Vt[:, 0], Vt[:, 2], Vt[:, 1]], 1)
    me = bpy.data.meshes.new(name); me.from_pydata(Vb.tolist(), [], np.concatenate(faces).tolist())
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', np.concatenate([lin(np.clip(Cv, 0, 1)), np.ones((len(Cv), 1))], 1).ravel())
    ul = me.uv_layers.new(name='UVMap')
    li = np.zeros(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', li)
    ul.data.foreach_set('uv', UV[li].ravel())
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
body = build(ID, kind == 1, True)
m = bpy.data.materials.new('Brick'); m.use_nodes = True
nt = m.node_tree; bs = nt.nodes['Principled BSDF']; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Col'
bs.inputs['Roughness'].default_value = .55
tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(STUD_PNG); tx.interpolation = 'Linear'
tx.image.colorspace_settings.name = 'Non-Color'
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'OVERLAY'; mx.inputs['Factor'].default_value = 1
nt.links.new(at.outputs['Color'], mx.inputs[6]); nt.links.new(tx.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], bs.inputs['Base Color'])
body.data.materials.append(m); body['glow'] = False
GL = []
for k, c in GLOW.items():
    if not (kind == k).any(): continue
    o = build('Glow%d' % k, kind == k, False)
    gm = bpy.data.materials.new('Glow%d' % k); gm.use_nodes = True; b2 = gm.node_tree.nodes['Principled BSDF']
    cl = (*lin(c), 1); b2.inputs['Base Color'].default_value = cl; b2.inputs['Emission Color'].default_value = cl
    b2.inputs['Emission Strength'].default_value = 4.2; gm.diffuse_color = cl
    o.data.materials.append(gm); o.color = cl; GL.append(o)
print('VOX_OK', int((kind > 0).sum()), 'bricks', len(body.data.polygons), 'faces')

def B(x, y, z): return Vector((x, z, y))
def render_all():
    sc = bpy.context.scene
    ENG = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items.keys() else 'BLENDER_EEVEE_NEXT'
    for nm, e, rot, an in (('Sun', 3.0, (50, 0, -18), 22), ('FillL', 1.6, (62, 0, -80), 40), ('FillR', 1.7, (62, 0, 80), 40), ('Back', 1.1, (60, 0, 170), 40)):
        L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'SUN')); sc.collection.objects.link(L)
        L.data.energy = e; L.data.angle = math.radians(an); L.rotation_euler = tuple(math.radians(v) for v in rot)
    sh = sc.display.shading; sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x = sc.render.resolution_y = 900
    sc.world = sc.world or bpy.data.worlds.new('W'); sc.world.color = (.24, .22, .30)
    for attr in ('use_gtao', 'use_raytracing'):
        try: setattr(sc.eevee, attr, True)
        except Exception: pass
    me = bpy.data.meshes.new('G'); s = 3000
    me.from_pydata([(-s, -s, -.5), (s, -s, -.5), (s, s, -.5), (-s, s, -.5)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new('Ground', me); sc.collection.objects.link(g)
    gm = bpy.data.materials.new('Gnd'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.20, .18, .26, 1)
    me.materials.append(gm)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 5000
    def view(name, tgt, dist, az, el, lens=50, ortho=None):
        t = B(*tgt)
        dv = Vector((math.cos(math.radians(el)) * math.sin(math.radians(az)), -math.cos(math.radians(el)) * math.cos(math.radians(az)), math.sin(math.radians(el))))
        cam.location = t + dv * dist; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
        cam.data.type = 'ORTHO' if ortho else 'PERSP'
        if ortho: cam.data.ortho_scale = ortho
        p = os.path.join(REN, '%s_%s.png' % (ID, name))
        sc.render.engine = ENG; sc.render.film_transparent = False; sc.render.filepath = p; bpy.ops.render.render(write_still=True)
        sc.render.engine = 'BLENDER_WORKBENCH'; sh.light = 'FLAT'; sh.color_type = 'OBJECT'; sh.show_shadows = False; sh.show_cavity = False
        g.hide_render = True; sc.render.film_transparent = True; sc.render.filepath = p[:-4] + '_mask.png'; bpy.ops.render.render(write_still=True)
        sc.render.film_transparent = False; keep_w = tuple(sc.world.color); sc.world.color = (0, 0, 0); sh.background_type = 'WORLD'
        body.color = (0, 0, 0, 1)
        sc.render.filepath = p[:-4] + '_glow.png'; bpy.ops.render.render(write_still=True)
        sc.world.color = keep_w; g.hide_render = False

    cen = (0, 30, 1); D = 114
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', 90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=72)
    for nm, a in (('rest_34', (cen, D, -34, 14)), ('rest_front', (cen, D, 0, 6)), ('rest_side', (cen, D, 90, 6)), ('rest_back', (cen, D, 180, 6)),
                  ('head34', ((0, 47, -2), 42, -22, 10))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

RIG = [
    ('root', None, (0, 0, 0), (0, 9, 0)),
    ('post', 'root', (0, 9, 0), (0, 20, 0)),
    ('torso', 'post', (0, 20, 0), (0, 38, 0)),
    ('head', 'torso', (0, 38, 0), (0, 58, 0)),
    ('armL', 'torso', (11, 33, 0), (18, 20, 0)),
    ('armR', 'torso', (-11, 33, 0), (-18, 20, 0)),
]
OVR = [
    (solid & (Y < 9.0), 'root'),
    (solid & (Y >= 9.0) & (Y < 20.5) & (AX < 5.2), 'post'),
    (solid & (Y >= 20.5) & (Y < 39.0) & (AX <= 10.0), 'torso'),
    (solid & (Y >= 38.6) & ~(m_tank | m_tk_bkt | m_hose & (Y < 49.0)), 'head'),
    (solid & (m_tank | m_tk_bkt | m_bub | m_hose & (Y < 49.0)), 'torso'),
    (solid & (X > 9.8) & (Y >= 17.0) & (Y < 38.0) & (Z < 6.8), 'armL'),
    (solid & (X < -9.8) & (Y >= 17.0) & (Y < 38.0) & (Z < 6.8), 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (5, 0, -3), 'head': (6, 0, 4)},
                 render='render' in argv)
print('BL_OK')
