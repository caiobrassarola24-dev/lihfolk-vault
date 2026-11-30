# Coral Golem Dummy - Ocean World Training Dummy (stud-voxel brick pipeline, Round 2 1:1 refinement).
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
ID = 'CoralGolemDummy'
STUD_PNG = os.path.join(SKILL, 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-27, 27], Y in [0, 62], Z in [-16, 16]
lo = np.array((-27.0, -0.5, -16.0)); hi = np.array((27.0, 61.5, 16.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours + 1 emissive glow colour)
BAS_L, BAS        = hx('726a87'), hx('433e57')                      # Pedestal top deck/collar & slate body
BLK               = hx('141a2b')                                    # Deep eye cavity & pedestal dark recess
WD                = hx('a65c2b')                                    # Wooden post
GLD_L, GLD        = hx('ffdb42'), hx('e3981c')                      # Gold target medallion, heavy neck chain & base corners
TEL_L             = hx('2ae6de')                                    # Bright turquoise front stone, head crown & brow ridge
BLU_L             = hx('299be0')                                    # Ocean-blue shoulders/head/front stone
BLU               = hx('6380ba')                                    # Brighter medium periwinkle slate-blue fists & back slabs!
BLU_D             = hx('3c548a')                                    # Shaded slate-blue stone seams & knuckle creases
MOS_L, MOS_D      = hx('9be82a'), hx('4fa81d')                      # Vibrant lime-green draping moss
COR_P, COR_O      = hx('f53d84'), hx('ff7d2b')                      # Hot pink lower branches & bright orange tips on shoulder corals
RED, WHT          = hx('cc2629'), hx('f7f5f0')                      # Square bullseye target medallion
GLOW = {2: hx('38f7ff')}                                            # Glowing cyan eyes, wrist energy rings & base strips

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
put(m_base & (Y < 1.2), BLK, p=p_bs, l=1)
put(m_base & (Y >= 4.4), BAS_L, p=p_bs, l=1)

m_slot_fb = (Y >= 1.2) & (Y < 4.0) & (AX < 7.2) & (AZ >= 9.4) & (AZ < 10.8)
m_slot_lr = (Y >= 1.2) & (Y < 4.0) & (AZ < 5.6) & (AX >= 11.2) & (AX < 12.6)
put(m_slot_fb | m_slot_lr, BLK, p=p_bs, l=1)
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
put(m_post, WD, p=p_pst, l=2)
put(m_post & ((np.abs(AX - 1.5) < 0.45) | (np.abs(AZ - 1.5) < 0.45)), BAS, p=p_pst, l=2)

m_pband = (Y >= 12.0) & (Y < 15.2) & (AX < 4.5) & (AZ < 4.5) & ~((AX > 3.7) & (AZ > 3.7))
p_pb = newid()
put(m_pband, BAS_L, p=p_pb, l=3); keep[m_pband] = True
put(m_pband & (Y < 12.9), BAS, p=p_pb, l=3)
m_priv = (Y >= 13.0) & (Y < 14.3) & (
    ((AZ >= 4.1) & (AZ < 5.1) & (np.abs(AX - 2.0) < 0.75)) |
    ((AX >= 4.1) & (AX < 5.1) & (np.abs(AZ - 2.0) < 0.75))
)
put(m_priv, BAS, p=p_pb, l=4); keep[m_priv] = True

# ================================================================
# 2. STEPPED VOXEL SEA-STONE GOLEM TORSO + BRIGHTER SLATE BACK + GOLD-CHAINED TARGET (Y = 20.5..43.4)
# ================================================================
tier = np.floor((Y - 20.5) / 3.4)
tw_x = np.clip(6.8 + tier * 1.45, 6.8, 13.8)
tw_z_f = np.clip(5.4 + tier * 0.45, 5.4, 7.4)
tw_z_b = np.clip(4.8 + tier * 0.95, 4.8, 9.6)
m_torso = (Y >= 20.5) & (Y < 43.4) & (AX < tw_x) & (Z >= -tw_z_f) & (Z < tw_z_b) & ~((AX > tw_x - 1.6) & (Z > tw_z_b - 1.6))
p_tr = newid()
# Front torso: vibrant turquoise & ocean blue stepped stone!
put(m_torso, TEL_L, p=p_tr, l=3); keep[m_torso] = True
put(m_torso & ((tier % 2) == 1), BLU_L, p=p_tr, l=3)
# Back torso: CLEAN MEDIUM PERIWINKLE SLATE-BLUE stepped slabs (bright & legible in Back view!)
m_back_slab = m_torso & (Z >= 1.5)
put(m_back_slab, BLU, p=p_tr, l=3)
put(m_back_slab & (np.abs((Y - 20.5) % 3.4) < 0.55), BLU_D, p=p_tr, l=3)
put(m_back_slab & (Y < 24.0), BLU_D, p=p_tr, l=3)
# Crisp horizontal seams on front
put(m_torso & (Z < 1.5) & (np.abs((Y - 20.5) % 3.4) < 0.45), BLU_D, p=p_tr, l=3)

# Scattered Hanging Lime-Green Moss Patches on the Slate-Blue Back (Back view!)
m_bmoss = (Z >= tw_z_b - 1.2) & (Z < tw_z_b + 1.5) & (
    ((X >= -6.4) & (X < -1.8) & (Y >= 32.5) & (Y < 43.0) & ~((X < -4.2) & (Y < 36.2))) |
    ((X >= 0.4) & (X < 3.0) & (Y >= 36.4) & (Y < 43.0)) |
    ((X >= 3.2) & (X < 5.8) & (Y >= 31.8) & (Y < 36.8)) |
    ((X >= -1.2) & (X < 1.2) & (Y >= 29.0) & (Y < 33.4))
)
put(m_bmoss, MOS_L, p=newid(), l=5); keep[m_bmoss] = True
put(m_bmoss & (Y < 34.5), MOS_D, p=NEXT[0], l=5)

# BIGGER BOLD Octagonal Gold-Framed Square Bullseye Target Medallion (X=0, Y=30.0, Z in [-9.8..-6.2])
ty_t = np.abs(Y - 30.0)
d_oct = np.maximum(np.maximum(AX, ty_t), (AX + ty_t) * 0.72)
m_tgt = (d_oct < 8.1) & (Z >= -9.6) & (Z < -6.2)
p_tg = newid()
put(m_tgt, GLD_L, p=p_tg, l=5); keep[m_tgt] = True
put(m_tgt & (Y < 26.8), GLD, p=p_tg, l=5)
# Crisp SQUARE red-white-red-white bullseye inside golden medallion!
d_sq = np.maximum(AX, ty_t)
m_tgt_in = (d_sq < 5.9) & (Z >= -9.9) & (Z < -7.2)
put(m_tgt_in, RED, p=p_tg, l=6); keep[m_tgt_in] = True
put(m_tgt_in & (d_sq >= 2.2) & (d_sq < 4.0), WHT, p=p_tg, l=6)
put(m_tgt_in & (d_sq >= 0.9) & (d_sq < 2.2), RED, p=p_tg, l=6)
put(m_tgt_in & (d_sq < 0.9), WHT, p=p_tg, l=6)

# Chunky Golden Neck Chain Links suspending Target Medallion from Shoulders!
m_ch1 = sd_cap((3.8, 36.8, -8.2), (7.2, 39.2, -7.8), 1.55, 1.55) < 0
m_ch2 = sd_cap((7.2, 39.2, -7.8), (10.4, 43.2, -6.0), 1.55, 1.55) < 0
m_chain = (m_ch1 | m_ch2) & ~((AX >= 5.6) & (AX < 6.8) & (Y >= 37.8) & (Y < 39.0))
put(m_chain, GLD_L, p=p_tg, l=6); keep[m_chain] = True
put(m_chain & (Y < 38.6), GLD, p=p_tg, l=6)

# ================================================================
# 3. BROAD GOLEM SHOULDERS + MOSS + CHUNKY PINK-TO-ORANGE CORALS + MASSIVE BLOCKY FISTS
# ================================================================
sh_bot = 35.6 - np.clip((AX - 11.2) * 0.25, 0, 2.2)
sh_top = 43.8 - np.clip((AX - 16.5) * 0.40, 0, 2.4)
m_shld = (AX >= 10.6) & (AX < 21.8) & (Y >= sh_bot) & (Y < sh_top) & (AZ < 7.0) & ~((AX > 20.0) & (AZ > 5.4))
p_sh = newid()
put(m_shld, BLU_L, p=p_sh, l=4); keep[m_shld] = True
put(m_shld & (Y >= 39.6), TEL_L, p=p_sh, l=4)
put(m_shld & (Z >= 3.4), BLU, p=p_sh, l=4)

# Thick Dripping Lime-Green Moss Carpet over BOTH Shoulders
moss_drip = 39.6 - 2.4 * ((np.floor((AX + AZ * 0.8) / 2.2) % 2) == 0) - np.where(np.abs(AX - 15.8) < 2.2, 2.0, 0.0)
m_smoss = (AX >= 10.4) & (AX < 22.4) & (Y >= moss_drip) & (Y < sh_top + 1.6) & (AZ < 7.6) & (
    (Y >= sh_top - 1.2) | (Z < -5.4) | (Z >= 5.4) | (AX >= 20.0)
)
p_ms = newid()
put(m_smoss, MOS_L, p=p_ms, l=6); keep[m_smoss] = True
put(m_smoss & (Y < moss_drip + 1.8), MOS_D, p=p_ms, l=6)

# CHUNKIER Pink-to-Orange Branching Coral Antlers sprouting boldly from Shoulder Tops!
p_cr = newid()
m_c_base = (
    (sd_cap((15.2, 43.4, 0.0), (15.8, 49.8, 0.0), 2.15, 1.85) < 0) |
    (sd_cap((15.6, 48.0, 0.0), (20.0, 51.4, 0.2), 1.8, 1.55) < 0) |
    (sd_cap((19.8, 51.2, 0.2), (20.4, 58.4, 0.2), 1.8, 1.55) < 0) |
    (sd_cap((20.0, 54.8, 0.2), (16.8, 57.2, 0.2), 1.5, 1.25) < 0) |
    (sd_cap((15.4, 48.6, 0.0), (12.2, 53.6, 0.4), 1.65, 1.35) < 0) |
    (sd_cap((15.8, 47.0, -0.4), (17.2, 49.2, -3.6), 1.45, 1.15) < 0)
)
put(m_c_base, COR_P, p=p_cr, l=7); keep[m_c_base] = True
# Crisp transition: Hot pink lower half & inner fork -> Vivid orange upper/outer tips!
put(m_c_base & ((Y >= 53.2) | ((AX >= 18.6) & (Y >= 51.6))), COR_O, p=p_cr, l=7)

# MASSIVE CHUNKY VERTICAL-TILTED GOLEM ARMS & HUGE SQUARE KNUCKLE FISTS (|X| in [13.2..25.6], Y in [18.0..35.8])
# Upper forearm connecting squarely from shoulder into massive fist
m_uarm = (Y >= 28.0) & (Y < 35.8) & (np.abs(AX - (16.6 + (35.8 - Y) * 0.25)) < 4.6) & (AZ < 5.2) & ~((np.abs(AX - (16.6 + (35.8 - Y) * 0.25)) > 3.6) & (AZ > 4.2))
# Huge chunky square knuckle fists hanging boldly at sides!
fx_c = 19.6 + (28.0 - Y) * 0.14
m_fist = (Y >= 18.0) & (Y < 29.2) & (np.abs(AX - fx_c) < 5.8) & (AZ < 6.0) & ~((np.abs(AX - fx_c) > 4.6) & (AZ > 4.8)) & ~((Y < 19.6) & (np.abs(AX - fx_c) > 4.6))
m_arm_all = m_uarm | m_fist
p_ar = newid()
put(m_arm_all, BLU, p=p_ar, l=4); keep[m_arm_all] = True
# Crisp vertical finger divisions & knuckle ridge creases in darker slate blue!
f_creases = ((Y < 25.0) & ((np.abs(AX - (fx_c - 1.8)) < 0.52) | (np.abs(AX - (fx_c + 1.8)) < 0.52))) | (np.abs(Y - 24.4) < 0.52)
put(m_fist & f_creases & ((Z < -4.0) | (Z > 4.0) | (Y < 20.6)), BLU_D, p=p_ar, l=5)
put(m_arm_all & (Y < 20.2), BLU_D, p=p_ar, l=4)

# Crisp Horizontal Glowing Cyan Energy Ring wrapping around BOTH Wrists + Outer Vertical Bar (Side view!)
w_yc = 27.6 - (AX - 16.0) * 0.16
m_wring = m_arm_all & (np.abs(Y - w_yc) < 1.15) & ((Z < -3.8) | (Z > 3.8) | (AX >= fx_c + 3.8) | (AX <= fx_c - 3.8))
m_wside = m_fist & (AX >= fx_c + 4.4) & (AZ < 1.2) & (Y >= 24.0) & (Y < w_yc + 0.8)
put(m_wring | m_wside, GLOW[2], k=2, st=False, p=newid(), l=7)

# ================================================================
# 4. WIDER STEPPED OCEAN-STONE GOLEM HEAD + BLAZING CYAN EYES + OVERHANGING V-BROW (Y = 42.0..57.6)
# ================================================================
# Chunky stepped voxel pyramid/dome head (more distinctly stepped & ocean-blue!)
hw_x = np.where(Y < 47.0, 9.2, np.where(Y < 51.4, 8.2, np.where(Y < 54.6, 6.4, 4.4)))
hw_z = np.where(Y < 47.0, 7.6, np.where(Y < 51.4, 7.0, np.where(Y < 54.6, 5.4, 3.8)))
m_head = (Y >= 42.0) & (Y < 57.6) & (AX < hw_x) & (AZ < hw_z) & ~((AX > hw_x - 1.4) & (AZ > hw_z - 1.4))
p_hd = newid()
put(m_head, BLU_L, p=p_hd, l=5); keep[m_head] = True
put(m_head & (Y >= 53.6), TEL_L, p=p_hd, l=5)
put(m_head & (Z >= 3.2), BLU, p=p_hd, l=5)
put(m_head & ((np.abs(Y - 47.0) < 0.45) | (np.abs(Y - 51.4) < 0.45) | (np.abs(Y - 54.6) < 0.45)), BLU_D, p=p_hd, l=5)

# Deep Dark Eye Recess + Boxy Center Stone Nose Bridge + BRIGHT PROUD GLOWING CYAN EYES!
m_ecav = (Y >= 44.4) & (Y < 48.8) & (AX < 6.4) & (Z >= -8.0) & (Z < -4.8)
put(m_ecav, BLK, st=False, p=p_hd, l=6); keep[m_ecav] = True
m_nose = (Y >= 42.2) & (Y < 46.6) & (AX < 1.5) & (Z >= -8.4) & (Z < -5.2)
put(m_nose, BLU_L, p=p_hd, l=6); keep[m_nose] = True
# Proud Bright Glowing Cyan Eyes clearly visible right under the V-brow!
m_eyes = (Y >= 44.8) & (Y < 47.2) & (AX >= 1.8) & (AX < 5.4) & (Z >= -8.3) & (Z < -6.2)
put(m_eyes, GLOW[2], k=2, st=False, p=newid(), l=8)

# Fierce Heavy V-Shaped Furrowed Bright-Turquoise Brow Ridge scowling down ABOVE the glowing eyes!
brow_y = 47.2 + AX * 0.42
m_brow = (AX < 7.4) & (Y >= brow_y) & (Y < brow_y + 2.4) & (Z >= -9.4) & (Z < -5.8)
put(m_brow, TEL_L, p=p_hd, l=7); keep[m_brow] = True
put(m_brow & (Y < brow_y + 0.9), BLU_L, p=p_hd, l=7)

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
    BAS_L, BAS, BLK, WD,
    GLD_L, GLD, TEL_L,
    BLU_L, BLU, BLU_D,
    MOS_L, MOS_D, COR_P, COR_O,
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

    cen = (0, 30, 0); D = 116
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', 90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=74)
    for nm, a in (('rest_34', (cen, D, -34, 14)), ('rest_front', (cen, D, 0, 6)), ('rest_side', (cen, D, 90, 6)), ('rest_back', (cen, D, 180, 6)),
                  ('head34', ((0, 48, -2), 42, -22, 10))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

RIG = [
    ('root', None, (0, 0, 0), (0, 9, 0)),
    ('post', 'root', (0, 9, 0), (0, 20, 0)),
    ('torso', 'post', (0, 20, 0), (0, 43, 0)),
    ('head', 'torso', (0, 43, 0), (0, 57, 0)),
    ('armL', 'torso', (14, 38, 0), (20, 20, 0)),
    ('armR', 'torso', (-14, 38, 0), (-20, 20, 0)),
]
OVR = [
    (solid & (Y < 9.0), 'root'),
    (solid & (Y >= 9.0) & (Y < 20.5) & (AX < 5.2), 'post'),
    (solid & (Y >= 20.5) & (Y < 43.4) & (AX <= 13.4) & ~m_arm_all, 'torso'),
    (solid & (Y >= 42.2) & (AX < 9.8), 'head'),
    (solid & (X > 10.4) & (m_shld | m_smoss | m_c_base | m_arm_all), 'armL'),
    (solid & (X < -10.4) & (m_shld | m_smoss | m_c_base | m_arm_all), 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (5, 0, -3), 'head': (6, 0, 4)},
                 render='render' in argv)
print('BL_OK')
