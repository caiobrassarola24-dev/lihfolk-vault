# Dune Pharaoh Dummy - Desert Arena Training Dummy (stud-voxel brick pipeline).
# Reference = user concept sheet "DUNE PHARAOH DUMMY" (3/4 HERO, FRONT, RIGHT, BACK, LEFT + 3 KEY DETAILS).
# GLOW: subtle
# Design coords: x right (= dummy's LEFT), y up, z back (front = -z). 1 voxel = 1 unit (= 2.5 studs in game).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', '..', 'scripts'), os.path.expanduser('~/.claude/skills/lihfolk-stud-voxel/scripts')) if os.path.exists(os.path.join(p, 'brick_rig.py'))))
import brick_rig
OUT = os.path.join(HERE, 'out_' + os.path.splitext(os.path.basename(__file__))[0]); REN = os.path.join(OUT, 'render'); os.makedirs(REN, exist_ok=True)
ID = 'DunePharaohDummy'
STUD_PNG = os.path.join(HERE, '..', '..', 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-26, 26], Y in [0, 68], Z in [-16, 16]
lo = np.array((-26.0, -0.5, -16.0)); hi = np.array((26.0, 67.5, 16.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours - matched to "PALETTE (DESERT)" in Dune Pharaoh sheet)
SND_L, SND, SND_D = hx('f7e2ae'), hx('e8c886'), hx('cca260')        # Sandstone light & dark
GLD_L, GLD, GLD_D = hx('ffd65c'), hx('eba62e'), hx('b27516')        # Gold trim, Nemes stripes, belt & Uraeus cobra
BLU_L, BLU, BLU_D = hx('3d62ad'), hx('26427d'), hx('15264d')        # Royal Blue Nemes stripes, collar & Ankh tabard
WRP_L, WRP_D      = hx('faf0d8'), hx('ded0b2')                      # Cream cloth royal kilt & target rings
RED_L, RED        = hx('cb2c30'), hx('961c20')                      # Crimson under-kilt, back cape, gems & target
WD_L, WD          = hx('966238'), hx('6e4424')                      # Wood arm post & base panels
BLK               = hx('18110c')                                    # Dark helmet visor cavity
GLOW = {}

def put(m, rgb, k=1, st=True, p=0, l=0.0):
    col[m] = rgb; kind[m] = k; stud[m] = st; pid[m] = p; lvl[m] = l

NEXT = [10]
def newid(): NEXT[0] += 1; return NEXT[0]

def meander_row_x(yc, xc_list):
    m = np.zeros(n, bool); dy = np.abs(Y - yc)
    for xc in xc_list:
        dx = np.abs(X - xc)
        m |= ((np.maximum(dx, dy) >= 1.1) & (np.maximum(dx, dy) < 2.1)) | (np.maximum(dx, dy) < 0.6)
    return m

def meander_row_z(yc, zc_list):
    m = np.zeros(n, bool); dy = np.abs(Y - yc)
    for zc in zc_list:
        dz = np.abs(Z - zc)
        m |= ((np.maximum(dz, dy) >= 1.1) & (np.maximum(dz, dy) < 2.1)) | (np.maximum(dz, dy) < 0.6)
    return m

# ================================================================
# 1. GREEK-MEANDER SANDSTONE & GOLD ARENA PEDESTAL BASE (Y = 0..11.4)
# ================================================================
m_b1 = (Y >= -0.5) & (Y < 6.6) & (AX < 13.6) & (AZ < 11.2) & ~((AX > 12.6) & (AZ > 10.2))
p_b1 = newid()
put(m_b1, GLD, p=p_b1, l=1); keep[m_b1] = True
put(m_b1 & (Y >= 5.2), GLD_L, p=p_b1, l=1)
put(m_b1 & (Y < 1.2), GLD_D, p=p_b1, l=1)

m_b1_pan_fb = (Y >= 1.2) & (Y < 5.4) & (AX < 10.6) & (AZ >= 9.6) & (AZ < 11.2)
m_b1_pan_lr = (Y >= 1.2) & (Y < 5.4) & (AZ < 8.2)  & (AX >= 12.0) & (AX < 13.6)
put(m_b1_pan_fb | m_b1_pan_lr, WD, p=p_b1, l=1)
m_meand_fb = m_b1_pan_fb & (AZ >= 10.2) & meander_row_x(3.3, (-6.8, -2.3, 2.3, 6.8))
m_meand_lr = m_b1_pan_lr & (AX >= 12.6) & meander_row_z(3.3, (-4.8, 0.0, 4.8))
put(m_meand_fb | m_meand_lr, SND_D, p=p_b1, l=2); keep[m_meand_fb | m_meand_lr] = True

m_b2 = (Y >= 6.6) & (Y < 9.4) & (AX < 10.8) & (AZ < 8.8) & ~((AX > 9.6) & (AZ > 7.6))
put(m_b2, SND_L, p=newid(), l=2)
put(m_b2 & (Y < 7.6), SND, p=NEXT[0], l=2)

m_b3 = (Y >= 9.4) & (Y < 11.4) & (AX < 6.8) & (AZ < 6.2) & ~((AX > 5.8) & (AZ > 5.2))
put(m_b3, GLD, p=newid(), l=3); keep[m_b3] = True
put(m_b3 & (Y >= 10.4), GLD_L, p=NEXT[0], l=3)

# ================================================================
# 2. WOODEN POST + CRIMSON & CREAM ROYAL SHENDYT KILT + GOLD BELT + ROYAL BLUE ANKH TABARD (Y = 11.4..31.0)
# ================================================================
m_post = (Y >= 11.4) & (Y < 20.5) & (AX < 3.6) & (AZ < 3.6) & ~((AX > 2.8) & (AZ > 2.8))
p_pst = newid()
put(m_post, WD, p=p_pst, l=2)
put(m_post & (Z < -2.4) & (AX < 2.0), WD_L, p=p_pst, l=2)

# Pleated Crimson Under-Kilt (Y in [17.0..24.5], |X| < 9.4, |Z| < 6.2)
rk_bot = 17.2 + 0.8 * ((np.floor((AX + 0.5) / 1.8) % 2) == 0)
m_rkilt = (Y >= rk_bot) & (Y < 24.5) & (AX < 9.4) & (AZ < 6.2) & ~((AX > 8.2) & (AZ > 5.0))
p_rk = newid()
put(m_rkilt, RED, p=p_rk, l=3); keep[m_rkilt] = True
put(m_rkilt & (Y >= 21.0), RED_L, p=p_rk, l=3)

# Angled Cream Cloth Royal Shendyt Over-Kilt (CLOTH WRAPS detail: slopes up toward center in front, Y in [19.2..28.2])
ck_bot_f = 22.8 - (AX - 3.5) * 0.45
ck_bot_b = 19.5 + np.where(AX < 3.8, -1.8, 0.8)
m_ckilt = (Y < 28.2) & (AX < 9.5) & (AZ < 6.6) & (
    ((Z <= 0.0) & (Y >= ck_bot_f)) | ((Z > 0.0) & (Y >= ck_bot_b))
) & ~((AX > 8.2) & (AZ > 5.3))
p_ck = newid()
put(m_ckilt, WRP_L, p=p_ck, l=4); keep[m_ckilt] = True
# Diagonal pleat lines on cream kilt
ck_pleat = (np.abs((Y - 24.5) + 0.35 * AX) < 0.48)
put(m_ckilt & ck_pleat, WRP_D, p=p_ck, l=4)
# Back center cream tabard has a gold bottom border (BACK VIEW: |X| < 3.8, Y in [17.5..19.2], Z > 5.0)
put(m_ckilt & (Z > 5.0) & (AX < 3.8) & (Y < 19.2), GLD, p=p_ck, l=5)

# Thick Segmented Golden Pharaoh Waist Belt + Royal Blue Center Buckle (Y in [27.6..30.8], |X| < 9.6, |Z| < 6.8)
m_belt = (Y >= 27.6) & (Y < 30.8) & (AX < 9.6) & (AZ < 6.8) & ~((AX > 8.3) & (AZ > 5.5))
p_bl = newid()
put(m_belt, GLD, p=p_bl, l=5); keep[m_belt] = True
put(m_belt & (Y >= 29.4), GLD_L, p=p_bl, l=5)
put(m_belt & (np.abs(AX - 5.2) < 0.45), GLD_D, p=p_bl, l=5)
# Center Gold-Framed Royal Blue Belt Buckle (X=0, Y in [26.8..31.0], Z in [-7.6..-5.5])
m_bbuc = (AX < 3.0) & (Y >= 26.8) & (Y < 31.0) & (Z >= -7.5) & (Z < -5.4)
put(m_bbuc, GLD_L, p=p_bl, l=5); keep[m_bbuc] = True
m_bbuc_blu = (AX < 1.8) & (Y >= 27.8) & (Y < 30.2) & (Z >= -7.7) & (Z < -5.8)
put(m_bbuc_blu, BLU, p=p_bl, l=6); keep[m_bbuc_blu] = True

# Front Royal Blue & Gold Tabard with Crisp Golden Ankh Symbol (CLOTH WRAPS (TABARD) detail: Y in [14.0..27.4], |X| < 4.8)
tab_bot = np.where(AX < 2.4, 14.0, 15.8)
m_ftab = (Y >= tab_bot) & (Y < 27.4) & (AX < 4.8) & (Z >= -7.4) & (Z < -5.2)
p_ft = newid()
put(m_ftab, BLU, p=p_ft, l=5); keep[m_ftab] = True
put(m_ftab & (Y >= 24.5), BLU_L, p=p_ft, l=5)
# Stepped Gold Outer Border of Tabard
m_ftab_gld = m_ftab & ((AX >= 3.7) | (Y < tab_bot + 1.5))
put(m_ftab_gld, GLD, p=p_ft, l=6); keep[m_ftab_gld] = True
# Crisp Golden Ankh Symbol ('☥') in Center of Royal Blue Tabard (X=0, Y in [17.2..25.5], separated from gold border!)
ay_k = Y - 21.8
ankh_loop = (ay_k >= 1.5) & (ay_k < 3.9) & (AX < 1.55) & ~((ay_k >= 2.2) & (ay_k < 3.1) & (AX < 0.65))
ankh_neck = (ay_k >= 0.6) & (ay_k < 1.6) & (AX < 0.72)
ankh_bar  = (ay_k >= -0.2) & (ay_k < 0.7) & (AX < 2.25)
ankh_stem = (ay_k >= -4.2) & (ay_k < 0.0) & (AX < 0.72)
m_tab_ankh = m_ftab & (Z < -6.2) & (ankh_loop | ankh_neck | ankh_bar | ankh_stem)
put(m_tab_ankh, GLD_L, p=p_ft, l=6); keep[m_tab_ankh] = True

# ================================================================
# 3. SANDSTONE TORSO + WOODEN T-BAR ARMS + TARGET + PAULDRONS + ROYAL COLLAR & BACK CAPE (Y = 30.5..47.0)
# ================================================================
m_torso = (Y >= 30.5) & (Y < 44.8) & (AX < 9.0) & (AZ < 6.0) & ~((AX > 7.8) & (AZ > 4.8))
p_tr = newid()
put(m_torso, SND_L, p=p_tr, l=3)
put(m_torso & (AZ > 4.8) & (AX > 5.5), SND, p=p_tr, l=3)
t_seam = (np.abs(Y - 35.0) < 0.45) | (np.abs(Y - 39.8) < 0.45)
put(m_torso & t_seam, SND_D, p=p_tr, l=3)

# Horizontal Wooden T-Bar Arm Post (|X| in [8.8..21.2], Y in [35.0..39.8], |Z| < 2.9)
m_arms = (AX >= 8.8) & (AX < 21.2) & (Y >= 35.0) & (Y < 39.8) & (AZ < 2.9) & ~((np.abs(Y - 37.4) > 1.8) & (AZ > 2.0))
p_ar = newid()
put(m_arms, WD, p=p_ar, l=3)
put(m_arms & (Y >= 38.5), WD_L, p=p_ar, l=3)

# Front Circular/Octagonal Red & Cream Bullseye Target (centered at X=0, Y=36.5, Z in [-7.6, -5.5])
ty_t = Y - 36.5
r_tgt = np.sqrt(X ** 2 + ty_t ** 2)
m_tgt = (r_tgt < 6.0) & (Z >= -7.5) & (Z < -5.5)
p_tg = newid()
put(m_tgt, RED_L, p=p_tg, l=5); keep[m_tgt] = True
put(m_tgt & (r_tgt >= 1.9) & (r_tgt < 4.0), WRP_L, p=p_tg, l=5)
put(m_tgt & (r_tgt < 1.5), RED_L, p=p_tg, l=5)

# 2-Tiered Sandstone & Gold Shoulder Pauldrons with Meander Relief (SHOULDER ARMOR detail: |X| in [8.2..18.6], Y in [39.0..47.2])
sh_step = np.where(AX < 13.4, 0.0, 2.8)
sh_y0 = 40.6 - sh_step
sh_y1 = 47.0 - sh_step
m_pauld = (AX >= 8.2) & (AX < 18.6) & (Y >= sh_y0) & (Y < sh_y1) & (AZ < 6.4) & ~((AX > 17.4) & (AZ > 5.0))
p_pl = newid()
put(m_pauld, SND_L, p=p_pl, l=5); keep[m_pauld] = True
m_pl_gold = m_pauld & ((Y < sh_y0 + 1.8) | (AZ >= 5.2) | (AX >= 17.2) | ((np.abs(AX - 13.4) < 0.9) & (Y >= sh_y1 - 1.5)))
put(m_pl_gold, GLD, p=p_pl, l=6); keep[m_pl_gold] = True
put(m_pl_gold & (Y >= sh_y1 - 2.2), GLD_L, p=p_pl, l=6)
m_pl_meand = m_pauld & (Y >= sh_y1 - 1.6) & (AZ < 3.8) & ((np.abs(AX - 11.0) < 1.2) | (np.abs(AX - 15.6) < 1.2)) & (AZ > 1.2)
put(m_pl_meand, SND_D, p=p_pl, l=6)

# Egyptian Gold & Royal Blue Pectoral Collar + Central Red Ruby Gem (FRONT VIEW & 3/4 HERO: Y in [42.0..46.8], |X| < 8.6)
col_y = 42.0 + AX * 0.25
m_pcollar = (AX < 8.6) & (Y >= col_y) & (Y < 46.8) & (Z >= -7.6) & (Z < -4.2)
p_cl = newid()
put(m_pcollar, GLD, p=p_cl, l=5); keep[m_pcollar] = True
put(m_pcollar & (Y >= col_y + 1.4) & (Y < col_y + 2.8), BLU, p=p_cl, l=5)
# Central Gold-Framed Red Square Gem on Pectoral Collar (X=0, Y=44.2, Z in [-8.2..-5.8], with gold bottom bezel)
m_cgem_bz = (AX < 2.3) & (Y >= 42.2) & (Y < 46.2) & (Z >= -8.0) & (Z < -5.5)
put(m_cgem_bz, GLD_L, p=p_cl, l=6); keep[m_cgem_bz] = True
m_cgem_red = (AX < 1.25) & (Y >= 43.2) & (Y < 45.4) & (Z >= -8.3) & (Z < -6.0)
put(m_cgem_red, RED_L, p=p_cl, l=6); keep[m_cgem_red] = True

# Symmetric Stepped Crimson & Gold Back Cape (BACK VIEW: |X| < 6.0, Y in [26.0..45.2], Z in [5.6..7.8])
bcape_bot = 26.0 + np.floor(AX / 2.0) * 2.2
m_bcape = (AX < 6.0) & (Y >= bcape_bot) & (Y < 45.2) & (Z >= 5.6) & (Z < 7.8)
p_bc = newid()
put(m_bcape, RED, p=p_bc, l=5); keep[m_bcape] = True
put(m_bcape & ((Y < bcape_bot + 1.6) | (AX >= 4.8)), GLD, p=p_bc, l=6); keep[m_bcape] = True

# ================================================================
# 4. STRIPED GOLD & ROYAL-BLUE PHARAOH NEMES HEADDRESS + T-VISOR FACE + GOLDEN URAEUS COBRA (Y = 42.5..64.8)
# ================================================================
# Inner Gladiator/Pharaoh Face Core & Dark T-Visor Cavity (HELMET (NEMES) detail: Y in [46.8..56.5], |X| < 6.2)
m_hcore = (Y >= 46.8) & (Y < 57.0) & (AX < 6.2) & (Z >= -6.6) & (Z < 5.5)
p_hm = newid()
put(m_hcore, SND_L, p=p_hm, l=5)

m_visor_blk = (Z >= -7.2) & (Z < -4.0) & (Y >= 47.2) & (Y < 54.0) & (AX < 4.8)
put(m_visor_blk, BLK, st=False, p=p_hm, l=5); keep[m_visor_blk] = True
kind[(Z >= -7.4) & (Z < -5.8) & (Y >= 47.2) & (Y < 53.6) & (AX < 4.6)] = 0

m_cheeks = (Z >= -7.2) & (Z < -5.0) & (
    ((Y >= 47.2) & (Y < 49.8) & (AX >= 2.8) & (AX < 6.0)) |
    ((Y >= 49.8) & (Y < 51.4) & (AX >= 1.8) & (AX < 6.0)) |
    ((Y >= 51.4) & (Y < 53.6) & (AX >= 4.2) & (AX < 6.0))
)
m_nose_bar = (Z >= -7.3) & (Z < -5.0) & (AX < 1.0) & (Y >= 49.8) & (Y < 54.2)
m_hbrow = (Y >= 53.4) & (Y < 56.2) & (AX < 6.4) & (Z >= -7.5) & (Z < -4.2)
m_hgld = m_cheeks | m_nose_bar | m_hbrow
put(m_hgld, GLD, p=p_hm, l=6); keep[m_hgld] = True
put(m_hgld & (Y >= 54.4), GLD_L, p=p_hm, l=6)

# Flared Striped Gold & Royal Blue Pharaoh Nemes Headdress (HELMET (NEMES) detail, FRONT, RIGHT, BACK views!)
# Keep inner Corinthian face box (|X| < 6.2, Y < 56.2, Z < -2.5) free of blue Nemes stripes so golden cheeks stay crisp!
nem_w = np.interp(Y, [46.5, 51.0, 56.0, 60.5, 63.8], [10.6, 12.2, 11.4, 9.2, 5.8])
nem_z_front = np.interp(Y, [46.5, 56.0, 60.5, 63.8], [-5.2, -5.8, -7.2, -5.8])
nem_z_back  = np.interp(Y, [46.5, 52.0, 58.0, 63.8], [8.8, 9.6, 8.8, 6.2])
m_face_excl = (Y < 56.2) & (AX < 6.2) & (Z < -2.2)
m_nemes_crown = (Y >= 46.5) & (Y < 63.8) & (AX < nem_w) & (Z >= nem_z_front) & (Z < nem_z_back) & \
                ~m_face_excl & ~((AX > nem_w - 1.6) & (Z > nem_z_back - 1.8))

# Front Hanging Nemes Lappets framing the Face & Shoulders (|X| in [6.2..10.6], Y in [42.5..56.2], Z in [-7.4..-1.2])
m_nemes_lap = (AX >= 6.2) & (AX < 10.6) & (Y >= 42.5) & (Y < 56.2) & (Z >= -7.4) & (Z < -1.2) & \
              ~((AX > 9.4) & (Y < 45.5))
m_nemes = m_nemes_crown | m_nemes_lap
p_nm = newid()
# Alternating Horizontal Gold & Royal-Blue Stripes across the entire Nemes Headdress (every 2.2 bricks in Y!)
nem_stripe = ((np.floor((Y - 42.5) / 2.2) % 2) == 0)
put(m_nemes & nem_stripe, GLD, p=p_nm, l=6); keep[m_nemes] = True
put(m_nemes & nem_stripe & (Y >= 56.0), GLD_L, p=p_nm, l=6)
put(m_nemes & ~nem_stripe, BLU, p=p_nm, l=6)
put(m_nemes & ~nem_stripe & (Y >= 58.0), BLU_L, p=p_nm, l=6)

# Vertical Golden Spine / Pigtail Down the Center Back of the Nemes Headdress (BACK VIEW: |X| < 2.2, Y in [44.5..63.0], Z in [6.0..9.2])
m_nem_back_spine = (AX < 2.2) & (Y >= 44.5) & (Y < 63.0) & (Z >= 5.8) & (Z < nem_z_back + 0.8)
put(m_nem_back_spine, GLD, p=p_nm, l=7); keep[m_nem_back_spine] = True
put(m_nem_back_spine & (Y >= 54.0), GLD_L, p=p_nm, l=7)

# Golden Uraeus (Royal Cobra) with Red Ruby Gem on Forehead of Nemes Headdress (HELMET detail & RIGHT VIEW: X=0, Y in [55.8..63.8], Z in [-9.4..-5.5])
cobra_w = np.interp(Y, [55.8, 58.5, 61.5, 63.8], [1.4, 2.2, 3.0, 2.2])
m_cobra = (AX < cobra_w) & (Y >= 55.8) & (Y < 63.8) & (Z >= -9.2) & (Z < -5.5)
put(m_cobra, GLD, p=p_nm, l=7); keep[m_cobra] = True
put(m_cobra & (Y >= 59.5), GLD_L, p=p_nm, l=7)
# Red Square Ruby Gem set in the Center of the Golden Uraeus Cobra Hood (X=0, Y in [59.8..62.4], Z in [-9.5..-7.5])
m_cobra_red = (AX < 1.25) & (Y >= 59.8) & (Y < 62.4) & (Z >= -9.5) & (Z < -7.2)
put(m_cobra_red, RED_L, p=p_nm, l=8); keep[m_cobra_red] = True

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
    SND_L, SND, SND_D,
    GLD_L, GLD, GLD_D,
    BLU_L, BLU, BLU_D,
    WRP_L, WRP_D,
    RED_L, RED,
    WD_L, WD,
    BLK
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

    cen = (0, 33, 0); D = 124
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', -90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=74)
    for nm, a in (('rest_34', (cen, D, -32, 14)), ('rest_front', (cen, D, 0, 8)), ('rest_side', (cen, D, -90, 8)), ('rest_back', (cen, D, 180, 8)),
                  ('head34', ((0, 54, -2), 38, -20, 8)), ('face', ((-13, 42, -2), 32, -28, 18)), ('footfront', ((0, 23, -3), 36, -15, 6))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

RIG = [
    ('root', None, (0, 0, 0), (0, 11, 0)),
    ('post', 'root', (0, 11, 0), (0, 20, 0)),
    ('torso', 'post', (0, 20, 0), (0, 45, 0)),
    ('head', 'torso', (0, 45, 0), (0, 64, 0)),
    ('armL', 'torso', (9, 39, 0), (21, 38, 0)),
    ('armR', 'torso', (-9, 39, 0), (-21, 38, 0)),
]
OVR = [
    (solid & (Y < 11.5), 'root'),
    (solid & (Y >= 11.5) & (Y < 18.0) & (AX < 4.2), 'post'),
    (solid & (Y >= 14.0) & (Y < 45.5) & (AX <= 9.6), 'torso'),
    (solid & (Y >= 42.5) & ~((AX > 10.6) & (Y < 47.0)), 'head'),
    (solid & (X > 9.0) & (Y >= 34.0) & (Y < 47.0) & ~m_nemes, 'armL'),
    (solid & (X < -9.0) & (Y >= 34.0) & (Y < 47.0) & ~m_nemes, 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (5, 0, -3), 'head': (6, 0, 4)},
                 render='render' in argv)
print('BL_OK')
