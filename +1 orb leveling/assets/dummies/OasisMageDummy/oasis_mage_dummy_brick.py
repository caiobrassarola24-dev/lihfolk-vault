# Oasis Mage Dummy - Desert Training Dummy (stud-voxel brick pipeline).
# Reference = user concept sheet "Oasis Mage Dummy" (3/4 HERO, FRONT, LEFT, RIGHT, BACK + 4 DETAILS).
# GLOW: subtle
# Design coords: x right (= dummy's LEFT), y up, z back (front = -z). 1 voxel = 1 unit (= 2.5 studs in game).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', '..', 'scripts'), os.path.expanduser('~/.claude/skills/lihfolk-stud-voxel/scripts')) if os.path.exists(os.path.join(p, 'brick_rig.py'))))
import brick_rig
OUT = os.path.join(HERE, 'out_' + os.path.splitext(os.path.basename(__file__))[0]); REN = os.path.join(OUT, 'render'); os.makedirs(REN, exist_ok=True)
ID = 'OasisMageDummy'
STUD_PNG = os.path.join(HERE, '..', '..', 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-28, 28], Y in [0, 71], Z in [-16, 16]
lo = np.array((-28.0, -0.5, -16.0)); hi = np.array((28.0, 70.5, 16.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours - matched to "COLOR PALETTE" in Oasis Mage Dummy sheet)
AQU_L, AQU        = hx('88fffa'), hx('38e8dc')                      # Aqua gem & rune accents
TRQ_L, TRQ, TRQ_D = hx('4ab8b2'), hx('2f8c88'), hx('1c5c5c')        # Turquoise mage skirt & banner sleeves
WHT_L, WHT, WHT_D = hx('fcf7ef'), hx('e8dfd2'), hx('cbbca8')        # White desert hood, scarf & target patch
TAN_L, TAN        = hx('f0d4a8'), hx('d4ae78')                      # Tan wrapped torso & sandstone basin
GLD_L, GLD, GLD_D = hx('ffe268'), hx('f2bc36'), hx('b88418')        # Gold ornaments, diamond frames, belt & cuffs
WD_L, WD          = hx('9c663a'), hx('6e4424')                      # Brown wood post & cross-arms
RED_T             = hx('de5246')                                    # Coral-red bullseye rings
BLK               = hx('151924')                                    # Shadowed mage face under hood
GLOW = {2: hx('4ef8f0'), 3: hx('a6ffff')}                           # 2: glowing aqua eyes/gems/runes; 3: oasis water & energy arc

def put(m, rgb, k=1, st=True, p=0, l=0.0):
    col[m] = rgb; kind[m] = k; stud[m] = st; pid[m] = p; lvl[m] = l

def sd_cap(a, b, ra, rb, xs=AX):
    a = np.array(a, float); b = np.array(b, float); ab = b - a
    t = np.clip(((xs - a[0]) * ab[0] + (Y - a[1]) * ab[1] + (Z - a[2]) * ab[2]) / ab.dot(ab), 0, 1)
    d = np.sqrt((xs - a[0] - ab[0] * t) ** 2 + (Y - a[1] - ab[1] * t) ** 2 + (Z - a[2] - ab[2] * t) ** 2)
    return d - (ra + (rb - ra) * t)

NEXT = [10]
def newid(): NEXT[0] += 1; return NEXT[0]

# ================================================================
# 1. OASIS WATER-BASIN SANDSTONE & GOLD PEDESTAL BASE (Y = 0..8.2)
# ================================================================
# Outer Sandstone Basin Rim + Gold Corner Caps (Y in [-0.5..5.2], |X| < 12.6, |Z| < 10.6)
m_brim = (Y >= -0.5) & (Y < 5.2) & (AX < 12.6) & (AZ < 10.6) & ~((AX > 11.4) & (AZ > 9.4))
p_bs = newid()
put(m_brim, TAN_L, p=p_bs, l=1)
put(m_brim & (Y < 1.5), TAN, p=p_bs, l=1)
# Gold Corner Brackets on Oasis Base
m_bcorn = m_brim & (((AX >= 8.5) & (AZ >= 6.5)) | ((Y >= 3.8) & ((AX >= 11.0) | (AZ >= 9.0))))
put(m_bcorn, GLD, p=p_bs, l=2); keep[m_bcorn] = True
put(m_bcorn & (Y >= 3.8), GLD_L, p=p_bs, l=2)

# Glowing Oasis Water Pool & Side Water Channels (3/4 HERO & FRONT: Y in [1.6..4.8])
m_water_pool = (Y >= 1.6) & (Y < 4.6) & (AX < 11.2) & (AZ < 9.2)
m_water_slot = (Y >= 1.8) & (Y < 3.8) & (
    ((AX < 8.2) & (AZ >= 9.2) & (AZ < 12.6)) |
    ((AZ < 6.2) & (AX >= 11.2) & (AX < 12.6))
)
put(m_water_pool | m_water_slot, GLOW[3], k=3, st=False, p=newid(), l=2)

# Center Sandstone Plinth Island rising from Oasis Pool (Y in [1.5..8.0], |X| < 6.6, |Z| < 6.0)
m_bisland = (Y >= 1.5) & (Y < 8.0) & (AX < 6.6) & (AZ < 6.0) & ~((AX > 5.6) & (AZ > 5.0))
put(m_bisland, TAN_L, p=newid(), l=3)
put(m_bisland & (Y < 5.2), TAN, p=NEXT[0], l=3)
put(m_bisland & (Y >= 6.8), GLD_L, p=NEXT[0], l=3)

# ================================================================
# 2. WOODEN POST (Y = 8.0..18.5) + PLEATED TURQUOISE MAGE SKIRT + GOLD/AQUA BELT (Y = 17.5..30.5)
# ================================================================
m_post = (Y >= 8.0) & (Y < 18.8) & (AX < 3.4) & (AZ < 3.4) & ~((AX > 2.6) & (AZ > 2.6))
p_pst = newid()
put(m_post, WD, p=p_pst, l=2)
put(m_post & (Z < -2.2) & (AX < 1.8), WD_L, p=p_pst, l=2)

# Flared Pleated Turquoise Mage Skirt (Y in [17.8..28.5], flaring from |X|=8.4 at Y=28 to |X|=10.2 at Y=18)
sk_w = 8.4 + (28.5 - Y) * 0.18
sk_z = 5.6 + (28.5 - Y) * 0.12
m_skirt = (Y >= 17.8) & (Y < 28.5) & (AX < sk_w) & (AZ < sk_z) & ~((AX > sk_w - 1.4) & (AZ > sk_z - 1.4))
p_sk = newid()
put(m_skirt, TRQ, p=p_sk, l=3)
# Vertical pleats on turquoise skirt
pleat = np.sin(X * 0.85)
put(m_skirt & (pleat > 0.45), TRQ_L, p=p_sk, l=3)
put(m_skirt & (pleat < -0.45), TRQ_D, p=p_sk, l=3)
# Stepped Gold Bottom Hem of Skirt (Y in [17.8..19.5])
put(m_skirt & (Y < 19.4), GLD, p=p_sk, l=4); keep[m_skirt & (Y < 19.4)] = True

# Center Front Tan Cloth Sash under Belt Buckle (Y in [16.8..27.8], |X| < 3.4, Z in [-7.2..-5.0])
m_fsash = (Y >= 16.8) & (Y < 27.8) & (AX < 3.4) & (Z >= -7.2) & (Z < -4.8)
put(m_fsash, TAN_L, p=newid(), l=4); keep[m_fsash] = True
put(m_fsash & (AX >= 2.5), TAN, p=NEXT[0], l=4)

# Golden & Turquoise Waist Belt + Central Hexagonal Glowing Aqua Gem + Hanging Jewels (DETAILS bottom-left)
m_belt = (Y >= 27.5) & (Y < 30.5) & (AX < 8.8) & (AZ < 6.0) & ~((AX > 7.6) & (AZ > 4.8))
p_bl = newid()
put(m_belt, TRQ_L, p=p_bl, l=4)
put(m_belt & ((Y >= 29.3) | (Y < 28.4)), GLD, p=p_bl, l=4); keep[m_belt] = True

# Central Golden Diamond/Hexagonal Belt Buckle + Glowing Aqua Gem + Delicate Hanging Jewels (DETAILS bottom-left)
d_bbuc = (AX / 4.0) + (np.abs(Y - 27.6) / 4.0)
m_bbuc = (d_bbuc < 1.0) & (Z >= -7.8) & (Z < -5.0)
put(m_bbuc, GLD, p=p_bl, l=5); keep[m_bbuc] = True
put(m_bbuc & (Y >= 27.6), GLD_L, p=p_bl, l=5)
m_bgem = (d_bbuc < 0.50) & (Z >= -8.3) & (Z < -5.6)
put(m_bgem, GLOW[2], k=2, st=False, p=newid(), l=6)

# Delicate Gold Chain Links + Framed Aqua Gem Pendants below Center Buckle & Side Belt (|X| = 6.2)
m_bchain_c = (AX < 0.75) & (Y >= 22.8) & (Y < 24.4) & (Z >= -7.4) & (Z < -6.0)
m_bpend_c  = (AX < 1.45) & (Y >= 19.6) & (Y < 23.0) & (Z >= -7.6) & (Z < -5.8)
m_bchain_s = (np.abs(AX - 6.2) < 0.7) & (Y >= 24.2) & (Y < 27.6) & (Z >= -7.0) & (Z < -5.6)
m_bpend_s  = (np.abs(AX - 6.2) < 1.4) & (Y >= 20.8) & (Y < 24.4) & (Z >= -7.2) & (Z < -5.4)
put(m_bchain_c | m_bpend_c | m_bchain_s | m_bpend_s, GLD, p=p_bl, l=5); keep[m_bchain_c | m_bpend_c | m_bchain_s | m_bpend_s] = True
put((m_bpend_c & (AX < 0.8) & (Y >= 20.4) & (Y < 22.4)) | (m_bpend_s & (np.abs(AX - 6.2) < 0.8) & (Y >= 21.5) & (Y < 23.6)), AQU_L, p=p_bl, l=6)

# ================================================================
# 3. WRAPPED TAN TORSO + CORAL-RED BULLSEYE TARGET + WOODEN CROSS-ARMS & TURQUOISE SLEEVE BANNERS
# ================================================================
m_torso = (Y >= 30.2) & (Y < 42.5) & (AX < 8.2) & (AZ < 5.4) & ~((AX > 7.0) & (AZ > 4.2))
p_tr = newid()
put(m_torso, TAN_L, p=p_tr, l=3)
put(m_torso & ((np.abs(Y - 33.5) < 0.45) | (np.abs(Y - 37.5) < 0.45) | (AZ > 4.2)), TAN, p=p_tr, l=3)

# Front White Cloth Patch + Coral-Red Bullseye Target (DETAILS top-right: X=0, Y=36.0, Z in [-6.8..-4.8])
ty_t = Y - 36.0
m_tpatch = (AX < 5.6) & (np.abs(ty_t) < 5.6) & (Z >= -6.6) & (Z < -4.8) & ~((AX > 4.6) & (np.abs(ty_t) > 4.6))
p_tg = newid()
put(m_tpatch, WHT_L, p=p_tg, l=4); keep[m_tpatch] = True
r_tgt = np.sqrt(X ** 2 + ty_t ** 2)
m_tfront = m_tpatch & (Z < -5.6)
put(m_tfront & (((r_tgt >= 3.2) & (r_tgt < 4.7)) | (r_tgt < 1.5)), RED_T, p=p_tg, l=5)

# Horizontal Wooden Cross-Arms + Gold Shoulder Medallions & Wrist Cuffs (|X| in [8.0..24.8], Y in [37.5..42.4])
ay_arm = np.abs(Y - 39.9)
m_arms = (AX >= 8.0) & (AX < 24.6) & (ay_arm < 2.4) & (AZ < 2.4) & ~((ay_arm > 1.7) & (AZ > 1.7))
p_ar = newid()
put(m_arms, WD_L, p=p_ar, l=3)
put(m_arms & (Y < 38.6), WD, p=p_ar, l=3)
# Gold Shoulder Side Caps (LEFT & RIGHT views: |X| in [8.2..11.2]) + Gold Wrist Cuffs (|X| in [19.2..22.2]) + Gold End-Caps
m_arm_gold = (
    ((AX >= 8.2) & (AX < 11.2) & (ay_arm < 3.4) & (AZ < 3.6) & ~((ay_arm > 2.4) & (AZ > 2.6))) |
    ((AX >= 19.2) & (AX < 22.0) & (ay_arm < 3.2) & (AZ < 3.2) & ~((ay_arm > 2.3) & (AZ > 2.3))) |
    ((AX >= 23.6) & (AX < 25.0) & (ay_arm < 1.8) & (AZ < 1.8))
)
put(m_arm_gold, GLD, p=p_ar, l=4); keep[m_arm_gold] = True
put(m_arm_gold & (Y >= 40.8), GLD_L, p=p_ar, l=4)

# Hanging Turquoise & Gold Pointed Mage Sleeves under Cross-Arms (|X| centered at 16.5, Y in [25.5..38.0])
sx_b = np.abs(AX - 16.5)
slv_bot = 27.5 + sx_b * 1.2
m_sleeve = (sx_b < 3.2) & (Y >= slv_bot) & (Y < 38.0) & (AZ < 1.3)
p_slv = newid()
put(m_sleeve, TRQ, p=p_slv, l=4); keep[m_sleeve] = True
put(m_sleeve & (sx_b < 1.0), TRQ_L, p=p_slv, l=4)
put(m_sleeve & ((Y < slv_bot + 1.8) | (sx_b >= 2.2)), GLD, p=p_slv, l=5); keep[m_sleeve] = True
# Small Aqua Gem Droplet hanging from tip of each sleeve (connected at Y=25.2..27.8)
m_sdrop = (sx_b < 0.95) & (Y >= 25.2) & (Y < 27.8) & (AZ < 0.95)
put(m_sdrop, AQU_L, p=p_slv, l=5); keep[m_sdrop] = True

# ================================================================
# 4. WHITE DESERT SCARF & BACK SHAWL + HOODED MAGE HEAD WITH SHADOW FACE & GLOWING AQUA EYES (Y = 40.5..56.5)
# ================================================================
# Thick Draped White Desert Scarf around Neck (Y in [40.5..46.2], |X| < 10.6, |Z| < 7.6)
sc_bot_f = 40.2 + AX * 0.25
m_scarf = (Y >= sc_bot_f) & (Y < 46.2) & (AX < 10.6) & (AZ < 7.6) & ~((AX > 9.0) & (AZ > 6.0))
p_sc = newid()
put(m_scarf, WHT_L, p=p_sc, l=5); keep[m_scarf] = True
put(m_scarf & ((Y < sc_bot_f + 1.4) | (np.abs(Y - 43.8) < 0.45)), WHT, p=p_sc, l=5)

# Asymmetrical Pointed White Shawl Tail Draping Down Back (BACK VIEW: X in [-6.5..5.5], Y in [29.0..45.5], Z in [5.2..8.2])
shawl_bot = 29.0 + np.abs(X + 2.0) * 1.45
m_bshawl = (X >= -6.8) & (X < 5.5) & (Y >= shawl_bot) & (Y < 45.5) & (Z >= 5.2) & (Z < 8.0)
put(m_bshawl, WHT_L, p=p_sc, l=5); keep[m_bshawl] = True
put(m_bshawl & (Y < shawl_bot + 2.2), GLD, p=p_sc, l=6)
put(m_bshawl & (Y < shawl_bot + 1.0), AQU, p=p_sc, l=6)

# Stepped White Desert Mage Hood (DETAILS top-left, LEFT/RIGHT/BACK: Y in [45.5..56.5], |X| < 9.2, Z in [-7.2, 8.2])
hood_w = 9.2 - np.clip((Y - 49.0) * 0.55, 0.0, 4.5)
hood_z_back = 8.2 - np.clip((Y - 50.0) * 0.45, 0.0, 3.0)
m_hood = (Y >= 45.5) & (Y < 56.5) & (AX < hood_w) & (Z >= -7.2) & (Z < hood_z_back) & ~((AX > hood_w - 1.5) & (Z > hood_z_back - 1.8))
p_hd = newid()
put(m_hood, WHT_L, p=p_hd, l=5); keep[m_hood] = True
put(m_hood & ((Z > 2.5) & ((np.abs(Y - 49.5) < 0.5) | (np.abs(Y - 53.0) < 0.5))), WHT, p=p_hd, l=5)

# Deep Recessed Shadow Face + Two Vertical Glowing Aqua Eyes inside Hood (DETAILS top-left)
face_arch_y = 52.4 - AX * 0.42
m_fshadow = (AX < 5.6) & (Y >= 46.0) & (Y < face_arch_y) & (Z >= -7.4) & (Z < -3.0)
put(m_fshadow, BLK, st=False, p=p_hd, l=5); keep[m_fshadow] = True
# Carve front opening 1.6 bricks deep so shadow face sits inside the hood cowl
kind[(AX < 5.4) & (Y >= 46.2) & (Y < face_arch_y - 0.3) & (Z >= -7.5) & (Z < -5.7)] = 0

m_eyes = (AX >= 1.5) & (AX < 3.1) & (Y >= 47.4) & (Y < 50.6) & (Z >= -5.8) & (Z < -4.2)
put(m_eyes, GLOW[2], k=2, st=False, p=newid(), l=6)

# Golden Hood Face-Rim Trim + Compact Diamond Aqua Forehead Gem (DETAILS top-left: peaked at X=0, Y=53.4)
rim_y = 52.8 - AX * 0.52
m_hrim = (AX >= 0.0) & (AX < 7.4) & (np.abs(Y - rim_y) < 1.25) & (Z >= -7.6) & (Z < -5.0) & (Y >= 46.2)
put(m_hrim, GLD, p=p_hd, l=6); keep[m_hrim] = True
put(m_hrim & (Y >= rim_y), GLD_L, p=p_hd, l=6)

d_fgem = (AX / 2.5) + (np.abs(Y - 53.2) / 2.5)
m_fgem_bz = (d_fgem < 1.0) & (Z >= -8.0) & (Z < -5.2)
put(m_fgem_bz, GLD, p=p_hd, l=7); keep[m_fgem_bz] = True
put(m_fgem_bz & (Y >= 53.2), GLD_L, p=p_hd, l=7)
m_fgem_c = (d_fgem < 0.50) & (Z >= -8.4) & (Z < -5.6)
put(m_fgem_c, GLOW[2], k=2, st=False, p=newid(), l=7)

# ================================================================
# 5. THREE FLOATING GOLDEN DIAMOND RUNES + AIRY GLOWING AQUA ENERGY ARC HALO (Y = 49.0..69.0)
# ================================================================
# Slender Glowing Aqua Energy Arc connecting Hood (|X|=8.0, Y=49.5) -> Side Diamonds (|X|=16.5, Y=54.5) -> High Arch -> Top Diamond (X=0, Y=64.2)
ARC_PTS = [(7.8, 49.5, 0.0), (13.0, 51.2, 0.0), (16.5, 54.5, 0.0), (14.2, 60.5, 0.0), (8.2, 63.6, 0.0), (0.0, 64.2, 0.0)]
for i in range(len(ARC_PTS) - 1):
    m_arc = sd_cap(ARC_PTS[i], ARC_PTS[i + 1], 0.88, 0.88) <= 0
    put(m_arc, GLOW[3], k=3, st=False, p=newid(), l=6)

# Helper to build a Gold Diamond Frame with Glowing Aqua Rune Center (DETAILS bottom-right)
def build_rune_diamond(xc, yc, rad):
    dx_d = np.abs(AX - xc) if xc > 0 else AX
    dy_d = np.abs(Y - yc)
    d_dm = (dx_d + dy_d) / rad
    m_df = (d_dm < 1.0) & (AZ < 1.5)
    p_rd = newid()
    put(m_df, GLD, p=p_rd, l=7); keep[m_df] = True
    put(m_df & (Y >= yc), GLD_L, p=p_rd, l=7)
    put(m_df & (Y < yc - rad * 0.4), GLD_D, p=p_rd, l=7)
    # Recessed Aqua Interior + Bright Glowing Rune Symbol
    m_din = (d_dm < 0.62) & (AZ < 1.7)
    put(m_din, TRQ_L, p=p_rd, l=7); keep[m_din] = True
    m_drune = (d_dm < 0.46) & (AZ < 1.9) & ~((dx_d < 0.55) & (np.abs(dy_d - 0.9) < 0.45))
    put(m_drune, GLOW[2], k=2, st=False, p=newid(), l=8)

# Top Center Rune Diamond (X=0, Y=64.2, rad=4.4 -> bottom at 59.8, 3.5 bricks clear above hood!) + Side Rune Diamonds (|X|=16.5, Y=54.5, rad=3.8)
build_rune_diamond(0.0,  64.2, 4.4)
build_rune_diamond(16.5, 54.5, 3.8)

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
    AQU_L, AQU,
    TRQ_L, TRQ, TRQ_D,
    WHT_L, WHT, WHT_D,
    TAN_L, TAN,
    GLD_L, GLD, GLD_D,
    WD_L, WD,
    RED_T
])
# Note: BLK is snapped separately or replace WHT_D with BLK so PAL stays <= 16 colours!
PAL = np.array([
    AQU_L, AQU,
    TRQ_L, TRQ, TRQ_D,
    WHT_L, WHT,
    TAN_L, TAN,
    GLD_L, GLD, GLD_D,
    WD_L, WD,
    RED_T, BLK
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
    b2.inputs['Emission Strength'].default_value = 4.8; gm.diffuse_color = cl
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
    sc.world = sc.world or bpy.data.worlds.new('W'); sc.world.color = (.90, .86, .80)
    for attr in ('use_gtao', 'use_raytracing'):
        try: setattr(sc.eevee, attr, True)
        except Exception: pass
    me = bpy.data.meshes.new('G'); s = 3000
    me.from_pydata([(-s, -s, -.5), (s, -s, -.5), (s, s, -.5), (-s, s, -.5)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new('Ground', me); sc.collection.objects.link(g)
    gm = bpy.data.materials.new('Gnd'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.78, .70, .58, 1)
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

    cen = (0, 34, 0); D = 130
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', -90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=78)
    for nm, a in (('rest_34', (cen, D, -32, 14)), ('rest_front', (cen, D, 0, 8)), ('rest_side', (cen, D, -90, 8)), ('rest_back', (cen, D, 180, 8)),
                  ('head34', ((0, 50, -2), 34, -18, 8)), ('face', ((0, 36, -4), 30, -12, 4)), ('footfront', ((0, 25, -3), 34, -12, 6))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

RIG = [
    ('root', None, (0, 0, 0), (0, 8, 0)),
    ('post', 'root', (0, 8, 0), (0, 18, 0)),
    ('torso', 'post', (0, 18, 0), (0, 45, 0)),
    ('head', 'torso', (0, 45, 0), (0, 66, 0)),
    ('armL', 'torso', (9, 40, 0), (25, 40, 0)),
    ('armR', 'torso', (-9, 40, 0), (-25, 40, 0)),
]
OVR = [
    (solid & (Y < 8.2), 'root'),
    (solid & (Y >= 8.2) & (Y < 17.5) & (AX < 4.5), 'post'),
    (solid & (Y >= 16.5) & (Y < 45.8) & (AX <= 10.8), 'torso'),
    (solid & (Y >= 45.8), 'head'),
    (solid & (X > 10.6) & (Y >= 24.5) & (Y < 45.5), 'armL'),
    (solid & (X < -10.6) & (Y >= 24.5) & (Y < 45.5), 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (5, 0, -3), 'head': (6, 0, 4)},
                 render='render' in argv)
print('BL_OK')
