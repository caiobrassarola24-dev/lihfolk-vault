# Kraken King Dummy - Ocean World Training Dummy (stud-voxel brick pipeline, Round 2 1:1 refinement).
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
ID = 'KrakenKingDummy'
STUD_PNG = os.path.join(SKILL, 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-32, 32], Y in [0, 64], Z in [-17, 17]
lo = np.array((-32.0, -0.5, -17.0)); hi = np.array((32.0, 63.5, 17.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours + 1 emissive glow colour)
BAS_L, BAS        = hx('726a87'), hx('433e57')                      # Pedestal top deck & slate body
BLK               = hx('161424')                                    # Eye cavities & pedestal dark recess
WD_L, WD          = hx('b86b35'), hx('7d421a')                      # Plain ribbed wooden post
GLD_L, GLD        = hx('ffe042'), hx('e09619')                      # Royal gold crown, pauldron borders, target frame & base corners
KRK_L, KRK, KRK_D = hx('d13ee8'), hx('9822bd'), hx('5f1180')        # Bright magenta-purple, royal purple & shaded kraken skin
CAP_D             = hx('451478')                                    # Deep royal-violet cape fabric
NVY               = hx('1a2c6b')                                    # Dark navy shoulder pauldron cores & crown backing
ROY_B             = hx('1c58ff')                                    # Electric royal-blue stepped bottom cape border
RED, WHT          = hx('cc2429'), hx('f7f5f0')                      # Square bullseye target rings
CYN_S             = hx('1cb8c4')                                    # Teal gem bezel accents
GLOW = {2: hx('38f7ff')}                                            # Glowing cyan eyes, crown/pauldron gems, tentacle suckers & base strips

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
# 1. SHARED OCEAN TECH-STONE PEDESTAL BASE + PLAIN RIBBED WOODEN POST (Y = 0..20.5)
# ================================================================
m_base = (Y >= -0.5) & (Y < 5.4) & (AX < 12.2) & (AZ < 10.6) & ((AX + AZ) < 20.0)
p_bs = newid()
put(m_base, BAS, p=p_bs, l=1); keep[m_base] = True
put(m_base & (Y < 1.2), BLK, p=p_bs, l=1)
put(m_base & (Y >= 4.2), BAS_L, p=p_bs, l=1)

m_slot_fb = (Y >= 1.2) & (Y < 3.8) & (AX < 7.0) & (AZ >= 9.2) & (AZ < 10.6)
m_slot_lr = (Y >= 1.2) & (Y < 3.8) & (AZ < 5.4) & (AX >= 10.8) & (AX < 12.2)
put(m_slot_fb | m_slot_lr, BLK, p=p_bs, l=1)
m_glow_fb = (Y >= 1.5) & (Y < 3.3) & (AX < 5.6) & (AZ >= 9.4) & (AZ < 10.6)
m_glow_lr = (Y >= 1.5) & (Y < 3.3) & (AZ < 4.2) & (AX >= 11.0) & (AX < 12.2)
put(m_glow_fb | m_glow_lr, GLOW[2], k=2, st=False, p=newid(), l=2)

m_deck = (Y >= 5.2) & (Y < 7.4) & (AX < 10.2) & (AZ < 8.8) & ((AX + AZ) < 17.0)
p_dk = newid()
put(m_deck, BAS_L, p=p_dk, l=2); keep[m_deck] = True
dk_grid = (np.abs(AX - 4.4) < 0.45) | (np.abs(AZ - 3.8) < 0.45)
put(m_deck & (Y >= 6.4) & dk_grid, BAS, p=p_dk, l=2)

m_bcorn = (Y >= 5.2) & (Y < 8.2) & (AX >= 6.4) & (AX < 11.0) & (AZ >= 5.2) & (AZ < 9.4) & ((AX + AZ) < 18.6)
p_bc = newid()
put(m_bcorn, GLD, p=p_bc, l=3); keep[m_bcorn] = True
put(m_bcorn & (Y >= 6.8), GLD_L, p=p_bc, l=3)

m_post = (Y >= 7.2) & (Y < 20.5) & (AX < 3.6) & (AZ < 3.6) & ~((AX > 2.8) & (AZ > 2.8))
p_pst = newid()
put(m_post, WD_L, p=p_pst, l=2)
put(m_post & ((np.abs(AX - 1.5) < 0.45) | (np.abs(AZ - 1.5) < 0.45)), WD, p=p_pst, l=2)

# ================================================================
# 2. RIBBED PURPLE KRAKEN TORSO + WIDE ROYAL CAPE WITH ELECTRIC BLUE HEM + PIXEL-GOLD TARGET
# ================================================================
t_w = 8.4 + np.clip((Y - 19.6) * 0.24, 0, 4.0)
m_torso = (Y >= 19.6) & (Y < 40.5) & (AX < t_w) & (AZ < 6.6) & ~((AX > t_w - 1.4) & (AZ > 5.4))
p_tr = newid()
put(m_torso, KRK, p=p_tr, l=3); keep[m_torso] = True
put(m_torso & (np.abs((Y - 20.0) % 2.8) < 0.55), KRK_D, p=p_tr, l=3)
put(m_torso & (Y < 22.0), KRK_D, p=p_tr, l=3)

# BROAD DRAMATIC ROYAL CAPE flaring wide past torso sides so it frames the front silhouette vividly!
cp_w = 11.0 + np.clip((40.5 - Y) * 0.34, 0, 7.2)
cp_z_b = 6.2 + np.clip((40.5 - Y) * 0.24, 0, 5.2)
cp_z_f = cp_z_b - 2.8
cp_bot = 18.6 + np.where(AX < 5.8, 1.4, np.where(AX < 11.6, 0.2, np.where(AX < 15.6, 1.4, 2.8)))
m_cape = (Y >= cp_bot) & (Y < 40.5) & (AX < cp_w) & (Z >= cp_z_f) & (Z < cp_z_b)
m_cape_wing = (Y >= cp_bot + 0.4) & (Y < 35.0) & (AX >= t_w - 1.4) & (AX < cp_w) & (Z >= 0.4) & (Z < cp_z_b)
m_cape_all = m_cape | m_cape_wing
p_cp = newid()
put(m_cape_all, CAP_D, p=p_cp, l=4); keep[m_cape_all] = True
# Subtle vertical violet pleat highlights in Back view
put(m_cape_all & (np.abs(AX - 5.4) < 1.5) & (Z >= cp_z_b - 1.5), KRK_D, p=p_cp, l=4)
# THICK CRISP ELECTRIC ROYAL-BLUE STEPPED HEM BORDER!
m_cp_hem = m_cape_all & (Y < cp_bot + 2.8)
put(m_cp_hem, ROY_B, p=p_cp, l=5); keep[m_cp_hem] = True

# BIGGER Pixel-Stepped Golden Crest Frame + Square Red-White Bullseye Target (X=0, Y=29.2, Z in [-9.6..-6.0])
tg_w = np.where(Y >= 36.0, 6.8, np.where(Y >= 23.6, 9.0, np.where(Y >= 21.6, 6.8, 4.4)))
m_tgt_fr = (Y >= 20.2) & (Y < 38.0) & (AX < tg_w) & (Z >= -9.2) & (Z < -5.8)
p_tg = newid()
put(m_tgt_fr, GLD_L, p=p_tg, l=5); keep[m_tgt_fr] = True
put(m_tgt_fr & ((Y < 22.8) | (AX >= tg_w - 1.1)), GLD, p=p_tg, l=5)
d_sq = np.maximum(AX, np.abs(Y - 29.6))
m_tgt_in = (d_sq < 6.0) & (Z >= -9.6) & (Z < -7.2)
put(m_tgt_in, RED, p=p_tg, l=6); keep[m_tgt_in] = True
put(m_tgt_in & (d_sq >= 2.4) & (d_sq < 4.2), WHT, p=p_tg, l=6)
put(m_tgt_in & (d_sq >= 1.2) & (d_sq < 2.4), RED, p=p_tg, l=6)
put(m_tgt_in & (d_sq < 1.2), WHT, p=p_tg, l=6)

# ================================================================
# 3. DARK-NAVY & GOLD-BORDERED SHOULDER PAULDRONS WITH BIG CYAN GEMS + HUGE FLEXING TENTACLES
# ================================================================
# Sculpted Dark-Navy Pauldrons with CLEAN OUTER-EDGE-ONLY Gold Borders (so the center stays RICH DARK NAVY!)
pl_y0 = 38.2 - np.clip((AX - 9.2) * 0.36, 0, 3.6)
pl_y1 = 44.8 - np.clip((AX - 11.4) * 0.45, 0, 3.8)
m_pauld = (AX >= 9.0) & (AX < 19.6) & (Y >= pl_y0) & (Y < pl_y1) & (AZ < 7.0) & ~((AX > 18.0) & (AZ > 5.2))
p_pl = newid()
put(m_pauld, NVY, p=p_pl, l=5); keep[m_pauld] = True
# Edge-only bright golden border around bottom & outer rim (leaving big dark navy face for the glowing cyan diamond gem!)
m_pl_gld = m_pauld & ((Y < pl_y0 + 1.6) | (AX >= 17.8) | ((Y >= pl_y1 - 1.3) & (AX < 11.8)) | ((AZ >= 5.6) & (Y < pl_y0 + 3.0)))
put(m_pl_gld, GLD_L, p=p_pl, l=6); keep[m_pl_gld] = True
put(m_pl_gld & (Y < pl_y0 + 1.1), GLD, p=p_pl, l=6)

# BIG PROMINENT Glowing Cyan Diamond Gem centered right on the Dark Navy Pauldron (visible Front, 3/4, Side & Back!)
d_pgem = (np.abs(AX - 14.0) / 2.5) + (np.abs(Y - 41.8) / 2.5) + (AZ / 3.8)
m_pgem = (d_pgem < 1.0) & (Y >= 39.2) & (Z >= -7.4) & (Z < 7.4)
# Slightly proud on front, top, and back faces of pauldron
m_pgem_f = (np.abs(AX - 14.0) / 2.3 + np.abs(Y - 41.2) / 2.3 < 1.0) & (Z >= -7.5) & (Z < -5.2)
m_pgem_b = (np.abs(AX - 14.0) / 2.3 + np.abs(Y - 41.2) / 2.3 < 1.0) & (Z >= 5.2) & (Z < 7.5)
put(m_pgem | m_pgem_f | m_pgem_b, GLOW[2], k=2, st=False, p=newid(), l=7)

# HUGE CHUNKY FLEXING PURPLE TENTACLE ARMS sweeping wide out & curling HIGH UP above shoulders!
tent_pts = [(11.8, 34.4, -0.5), (16.6, 30.8, -0.8), (22.2, 29.8, -1.0), (27.4, 33.6, -1.2), (28.8, 40.4, -1.2), (25.4, 45.2, -1.0), (21.6, 44.2, -0.8)]
tent_rad = [3.8, 3.6, 3.8, 3.6, 3.3, 2.7, 2.0]
m_tent = np.zeros(n, bool)
for (a, b), (r0, r1) in zip(zip(tent_pts, tent_pts[1:]), zip(tent_rad, tent_rad[1:])):
    m_tent |= sd_cap(a, b, r0, r1) < 0
p_tn = newid()
put(m_tent, KRK, p=p_tn, l=5); keep[m_tent] = True
put(m_tent & (Y >= 39.0), KRK_L, p=p_tn, l=5)
put(m_tent & (Y < 31.2), KRK_D, p=p_tn, l=5)

# 2 CRISP SEPARATED SQUARE GLOWING CYAN SUCTION PADS on outer/front bend of EACH Tentacle!
# Clean gap between lower sucker (Y=31.2..34.4) and upper sucker (Y=37.4..40.6) so they never smear together!
m_suck1 = (AX >= 23.8) & (AX < 27.4) & (Y >= 31.2) & (Y < 34.4) & (Z >= -5.6) & (Z < -2.2)
m_suck2 = (AX >= 26.2) & (AX < 29.8) & (Y >= 37.6) & (Y < 40.8) & (Z >= -5.4) & (Z < -2.0)
put(m_suck1 | m_suck2, GLOW[2], k=2, st=False, p=newid(), l=7)

# ================================================================
# 4. WIDER KRAKEN HEAD + PROUD CARVED CTHULHU FACE TENTACLES + BIG EYES/V-BROW + TALL ROYAL CROWN
# ================================================================
hw_x = np.where(Y < 44.0, 10.6, np.where(Y < 47.6, 9.6, np.where(Y < 50.4, 8.6, 7.2)))
hw_z = np.where(Y < 44.0, 7.8, np.where(Y < 47.6, 7.6, np.where(Y < 50.4, 7.0, 6.4)))
m_head = (Y >= 39.5) & (Y < 52.4) & (AX < hw_x) & (AZ < hw_z) & ~((AX > hw_x - 1.4) & (AZ > hw_z - 1.4))
p_hd = newid()
put(m_head, KRK, p=p_hd, l=5); keep[m_head] = True
put(m_head & (Y >= 47.6), KRK_L, p=p_hd, l=5)
put(m_head & ((np.abs(Y - 44.0) < 0.45) | (np.abs(Y - 47.6) < 0.45)), KRK_D, p=p_hd, l=5)

# Deep Dark Eye Cavities + BIGGER GLOWING CYAN EYES + HEAVY ANGRY V-FURROWED BROW!
m_esock = (Y >= 42.8) & (Y < 46.6) & (AX < 6.8) & (Z >= -8.4) & (Z < -5.2)
put(m_esock, BLK, st=False, p=p_hd, l=6); keep[m_esock] = True
m_eyes = (Y >= 43.4) & (Y < 45.8) & (AX >= 1.8) & (AX < 5.6) & (Z >= -8.4) & (Z < -6.2)
put(m_eyes, GLOW[2], k=2, st=False, p=newid(), l=8)
# Heavy overhanging V-furrowed bright magenta-purple brow ridge!
brow_y = 45.6 + AX * 0.42
m_brow = (AX < 7.6) & (Y >= brow_y) & (Y < brow_y + 2.5) & (Z >= -9.6) & (Z < -5.8)
put(m_brow, KRK_L, p=p_hd, l=7); keep[m_brow] = True

# 4 DRAMATIC PROUDLY-EXTRUDED CTHULHU FACE/BEARD TENTACLES with DEEP DARK GAPS BETWEEN EACH FINGER!
# Carve dark recessed backdrop behind the 4 hanging face tentacles so their 4-finger silhouette pops like crazy!
m_ft_back = (AX < 6.8) & (Y >= 36.2) & (Y < 43.2) & (Z >= -8.4) & (Z < -6.2)
put(m_ft_back, BLK, st=False, p=p_hd, l=6); keep[m_ft_back] = True
# 2 Inner Long Center Tentacles (|X| in [0.7..2.9]) + 2 Outer Tentacles (|X| in [4.1..6.4]) protruding out to Z = -10.8!
m_ft_in  = (AX >= 0.7) & (AX < 2.9) & (Y >= 36.0) & (Y < 43.2) & (Z >= -10.8) & (Z < -7.4)
m_ft_out = (AX >= 4.1) & (AX < 6.4) & (Y >= 37.4) & (Y < 42.8) & (Z >= -10.2) & (Z < -7.0)
m_ft_top = (AX < 6.2) & (Y >= 41.6) & (Y < 43.4) & (Z >= -10.2) & (Z < -7.0)
m_ftent = m_ft_in | m_ft_out | m_ft_top
put(m_ftent, KRK_L, p=p_hd, l=7); keep[m_ftent] = True
put(m_ftent & ((Y < 37.8) | (Z > -8.6)), KRK, p=p_hd, l=7)

# TALL BOLD ORNATE ROYAL GOLD KING CROWN with 3 SHARP PEAKS + BIG GLOWING CYAN DIAMOND GEMS (Y in [50.2..62.0])
m_cband = (Y >= 50.2) & (Y < 53.2) & (AX < 8.8) & (AZ < 8.0) & ~((AX > 7.6) & (AZ > 6.8))
p_cr = newid()
put(m_cband, GLD_L, p=p_cr, l=6); keep[m_cband] = True
put(m_cband & (Y < 51.4), GLD, p=p_cr, l=6)
m_ccore = (Y >= 52.8) & (Y < 57.2) & (AX < 7.2) & (AZ < 6.4) & ~((AX > 6.0) & (AZ > 5.4))
put(m_ccore, NVY, p=p_cr, l=6); keep[m_ccore] = True

# Tall Pointed Central Front Crown Spire (Y up to 62.0!) & Matching Back Center Spire!
pk_h_fb = np.where(AX < 4.6, 62.0 - AX * 1.9, 53.2)
m_cpk_f = (Y >= 52.8) & (Y < pk_h_fb) & (AX < 4.6) & (Z >= -9.0) & (Z < -5.4)
m_cpk_b = (Y >= 52.8) & (Y < pk_h_fb) & (AX < 4.6) & (Z >= 5.2) & (Z < 8.4)
# Tall Left & Right Side Crown Spires (Y up to 59.2!)
pk_h_lr = np.where(AZ < 4.0, 59.4 - AZ * 1.5, 53.2)
m_cpk_lr = (Y >= 52.8) & (Y < pk_h_lr) & (AX >= 5.4) & (AX < 9.0) & (AZ < 4.0)
m_cpeaks = m_cpk_f | m_cpk_b | m_cpk_lr
put(m_cpeaks, GLD_L, p=p_cr, l=7); keep[m_cpeaks] = True
put(m_cpk_f & (Y < pk_h_fb - 1.8) & (AX < 3.0) & (Z < -7.2), NVY, p=p_cr, l=7)
put(m_cpk_b & (Y < pk_h_fb - 1.8) & (AX < 3.0) & (Z > 6.6), NVY, p=p_cr, l=7)

# BIG Glowing Cyan Diamond Gems inlaid in Front Center Crown Spire & Both Side Crown Spires!
d_cgem_f = (AX / 2.5) + (np.abs(Y - 56.2) / 2.9)
m_cgem_f = (d_cgem_f < 1.0) & (Z >= -9.6) & (Z < -7.2)
d_cgem_s = (AZ / 1.9) + (np.abs(Y - 55.4) / 2.2)
m_cgem_s = (d_cgem_s < 1.0) & (AX >= 7.2) & (AX < 9.6)
put(m_cgem_f | m_cgem_s, GLOW[2], k=2, st=False, p=newid(), l=8)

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
    BAS_L, BAS, BLK, WD_L, WD,
    GLD_L, GLD, KRK_L, KRK, KRK_D,
    CAP_D, NVY, ROY_B, RED, WHT, CYN_S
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

    cen = (0, 31, 0); D = 120
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', 90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=80)
    for nm, a in (('rest_34', (cen, D, -34, 14)), ('rest_front', (cen, D, 0, 6)), ('rest_side', (cen, D, 90, 6)), ('rest_back', (cen, D, 180, 6)),
                  ('head34', ((0, 48, -2), 44, -22, 10))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

RIG = [
    ('root', None, (0, 0, 0), (0, 8, 0)),
    ('post', 'root', (0, 8, 0), (0, 19, 0)),
    ('torso', 'post', (0, 19, 0), (0, 40, 0)),
    ('head', 'torso', (0, 40, 0), (0, 62, 0)),
    ('armL', 'torso', (13, 34, 0), (27, 40, -1)),
    ('armR', 'torso', (-13, 34, 0), (-27, 40, -1)),
]
OVR = [
    (solid & (Y < 8.4), 'root'),
    (solid & (Y >= 8.4) & (Y < 19.8) & (AX < 4.5), 'post'),
    (solid & (m_torso | m_cape_all | m_tgt_fr), 'torso'),
    (solid & (Y >= 39.5) & ~(m_pauld | m_pgem | m_pgem_f | m_pgem_b | m_tent | m_suck1 | m_suck2) | m_ftent | m_ft_back, 'head'),
    (solid & (X > 8.8) & (m_pauld | m_pgem | m_pgem_f | m_pgem_b | m_tent | m_suck1 | m_suck2), 'armL'),
    (solid & (X < -8.8) & (m_pauld | m_pgem | m_pgem_f | m_pgem_b | m_tent | m_suck1 | m_suck2), 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (5, 0, -3), 'head': (6, 0, 4)},
                 render='render' in argv)
print('BL_OK')
