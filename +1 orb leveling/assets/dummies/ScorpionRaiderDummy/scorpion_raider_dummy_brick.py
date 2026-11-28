# Scorpion Raider Dummy - Desert Arena Training Dummy (stud-voxel brick pipeline).
# Reference = user concept sheet "SCORPION RAIDER DUMMY" (3/4 HERO, FRONT, RIGHT, BACK, LEFT + 3 KEY DETAILS).
# GLOW: subtle
# Design coords: x right (= dummy's LEFT), y up, z back (front = -z). 1 voxel = 1 unit (= 2.5 studs in game).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', '..', 'scripts'), os.path.expanduser('~/.claude/skills/lihfolk-stud-voxel/scripts')) if os.path.exists(os.path.join(p, 'brick_rig.py'))))
import brick_rig
OUT = os.path.join(HERE, 'out_' + os.path.splitext(os.path.basename(__file__))[0]); REN = os.path.join(OUT, 'render'); os.makedirs(REN, exist_ok=True)
ID = 'ScorpionRaiderDummy'
STUD_PNG = os.path.join(HERE, '..', '..', 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-26, 26], Y in [0, 75], Z in [-16, 16]
lo = np.array((-26.0, -0.5, -16.0)); hi = np.array((26.0, 74.5, 16.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours - matched to "PALETTE (DESERT)" in Scorpion Raider sheet)
SND_L, SND, SND_D = hx('f7e2ae'), hx('e8c886'), hx('cca260')        # Sandstone light & dark
BRZ_L, BRZ        = hx('b87c44'), hx('8e5829')                      # Bronze metal & scorpion tail segments
GLD_L, GLD, GLD_D = hx('ffd65c'), hx('eba62e'), hx('b27516')        # Gold trim, claws, stinger & sigil
RED_L, RED, RED_D = hx('cb2c30'), hx('961c20'), hx('641014')        # Crimson cloth scarf, turban, cape & tabard
WRP_L, WRP_D      = hx('faf0d8'), hx('ded0b2')                      # Sand cloth waist wraps & target rings
WD, WD_D          = hx('6e4424'), hx('452814')                      # Dark wood post, arms & pteruges
TRQ               = hx('24c8b8')                                    # Turquoise square gems
BLK               = hx('18110c')                                    # Dark helmet visor cavity
# Wait: 3+2+3+3+2+2+1+1 = 17, let's combine RED_D into WD_D/BRZ so PAL is exactly 16 colours!
GLOW = {}

def put(m, rgb, k=1, st=True, p=0, l=0.0):
    col[m] = rgb; kind[m] = k; stud[m] = st; pid[m] = p; lvl[m] = l

def sd_cap(a, b, ra, rb, xs=AX):
    a = np.array(a, float); b = np.array(b, float); ab = b - a
    t = np.clip(((xs - a[0]) * ab[0] + (Y - a[1]) * ab[1] + (Z - a[2]) * ab[2]) / ab.dot(ab), 0, 1)
    d = np.sqrt((xs - a[0] - ab[0] * t) ** 2 + (Y - a[1] - ab[1] * t) ** 2 + (Z - a[2] - ab[2] * t) ** 2)
    return d - (ra + (rb - ra) * t)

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
# 1. GREEK-MEANDER ARENA PEDESTAL BASE WITH TURQUOISE CORNER GEMS (Y = 0..11.4)
# ================================================================
m_b1 = (Y >= -0.5) & (Y < 6.6) & (AX < 13.6) & (AZ < 11.2) & ~((AX > 12.6) & (AZ > 10.2))
p_b1 = newid()
put(m_b1, GLD, p=p_b1, l=1); keep[m_b1] = True
put(m_b1 & (Y >= 5.2), GLD_L, p=p_b1, l=1)
put(m_b1 & (Y < 1.2), GLD_D, p=p_b1, l=1)

# Recessed Darker Side Panels with Carved Greek Meander Squares
m_b1_pan_fb = (Y >= 1.2) & (Y < 5.4) & (AX < 10.2) & (AZ >= 9.6) & (AZ < 11.2)
m_b1_pan_lr = (Y >= 1.2) & (Y < 5.4) & (AZ < 7.8)  & (AX >= 12.0) & (AX < 13.6)
put(m_b1_pan_fb | m_b1_pan_lr, WD, p=p_b1, l=1)
m_meand_fb = m_b1_pan_fb & (AZ >= 10.2) & meander_row_x(3.3, (-6.6, -2.2, 2.2, 6.6))
m_meand_lr = m_b1_pan_lr & (AX >= 12.6) & meander_row_z(3.3, (-4.6, 0.0, 4.6))
put(m_meand_fb | m_meand_lr, SND_D, p=p_b1, l=2); keep[m_meand_fb | m_meand_lr] = True

# Turquoise Square Gems on the 4 Corner Pillars of the Pedestal (3/4 HERO, FRONT, RIGHT, LEFT)
m_bcorn_trq = (Y >= 2.1) & (Y < 4.5) & (
    ((AX >= 11.1) & (AX < 12.5) & (AZ >= 10.2) & (AZ < 11.4)) |
    ((AZ >= 8.7)  & (AZ < 10.1) & (AX >= 12.6) & (AX < 13.8))
)
put(m_bcorn_trq, TRQ, p=p_b1, l=3); keep[m_bcorn_trq] = True

# Tier 2: Light Sandstone Step (Y in [6.6..9.4]) + Tier 3: Gold Post Collar (Y in [9.4..11.4])
m_b2 = (Y >= 6.6) & (Y < 9.4) & (AX < 10.8) & (AZ < 8.8) & ~((AX > 9.6) & (AZ > 7.6))
put(m_b2, SND_L, p=newid(), l=2)
put(m_b2 & (Y < 7.6), SND, p=NEXT[0], l=2)

m_b3 = (Y >= 9.4) & (Y < 11.4) & (AX < 6.8) & (AZ < 6.2) & ~((AX > 5.8) & (AZ > 5.2))
put(m_b3, GLD, p=newid(), l=3); keep[m_b3] = True
put(m_b3 & (Y >= 10.4), GLD_L, p=NEXT[0], l=3)

# ================================================================
# 2. WOODEN POST + PTERUGES + SCORPION SIGIL TABARD + CLOTH WRAPS & TURQUOISE BELT GEM (Y = 11.4..31.2)
# ================================================================
m_post = (Y >= 11.4) & (Y < 20.5) & (AX < 3.6) & (AZ < 3.6) & ~((AX > 2.8) & (AZ > 2.8))
p_pst = newid()
put(m_post, WD, p=p_pst, l=2)
put(m_post & ((np.abs(X) < 0.45) | (Y > 17.5)), WD_D, p=p_pst, l=2)
put(m_post & (Z < -2.4) & (AX < 2.0), BRZ_L, p=p_pst, l=2)

# Gladiator Leather Pteruges Skirt Strips (Y in [18.0..25.5], |X| < 8.6, |Z| < 5.8)
pt_bot = 18.2 + 1.0 * ((np.floor((AX + 0.5) / 2.2) % 2) == 0)
m_pter = (Y >= pt_bot) & (Y < 25.5) & (AX < 8.6) & (AZ < 5.8) & ~((AX > 7.4) & (AZ > 4.6))
p_pt = newid()
put(m_pter, WD, p=p_pt, l=3)
pt_groove = ((np.abs((X + 8.8) % 2.2) < 0.48) & (AZ > 4.5)) | ((np.abs((Z + 6.0) % 2.2) < 0.48) & (AX > 7.2))
put(m_pter & pt_groove, WD_D, p=p_pt, l=3)
put(m_pter & ~pt_groove & (Y >= 22.5), BRZ, p=p_pt, l=3)

# Pointed Crimson Tabard with Gold Notched Hem & Crisp Golden Scorpion Sigil (CLOTH TABARD detail: Y in [13.5..25.8], |X| < 5.4)
tab_bot = 13.5 + AX * 0.72
m_floin = (Y >= tab_bot) & (Y < 25.8) & (AX < 5.4) & (Z >= -7.0) & (Z < -5.0)
p_fln = newid()
put(m_floin, RED, p=p_fln, l=4); keep[m_floin] = True
put(m_floin & (Y >= 23.2), RED_L, p=p_fln, l=4)
# Stepped Gold Border along Bottom & Sides of Tabard
m_floin_border = m_floin & ((AX >= 4.3) | (Y < tab_bot + 1.5))
put(m_floin_border, GLD, p=p_fln, l=5); keep[m_floin_border] = True

# Crisp Separated Pixel-Art Golden Scorpion Sigil on Front Tabard (CLOTH TABARD detail)
# Grid centers: X at +-0.5, +-1.5, +-2.5, +-3.5; Y at integers 16.0, 17.0, 18.0, 19.0, 20.0, 21.0, 22.0, 23.0, 24.0
m_scorp_body = (AX < 1.0) & (Y >= 16.5) & (Y < 21.5)
# Curved scorpion tail arching up from body (Y=22, 23, 24) & hooking left
m_scorp_tail = ((X > 0.0) & (X < 1.2) & (Y >= 21.5) & (Y < 24.5)) | \
               ((X > -1.2) & (X < 1.2) & (Y >= 23.5) & (Y < 24.5))
# Raised left/right pincer claws at |X|=2.5 (separated from body at |X|=0.5 by red gap at |X|=1.5!)
m_scorp_claw = ((AX >= 2.0) & (AX < 3.2) & (Y >= 20.5) & (Y < 23.5)) | \
               ((AX >= 1.0) & (AX < 2.2) & (Y >= 20.5) & (Y < 21.5))
# Two separated pairs of side legs at integer Y=19.0 and Y=17.0 (with red gap at Y=18.0!)
m_scorp_legs = (AX >= 1.0) & (AX < 3.2) & ((np.abs(Y - 19.0) < 0.45) | (np.abs(Y - 17.0) < 0.45))
m_scorp_sigil = m_floin & (Z < -6.0) & (m_scorp_body | m_scorp_tail | m_scorp_claw | m_scorp_legs)
put(m_scorp_sigil, GLD_L, p=p_fln, l=5); keep[m_scorp_sigil] = True

# Crisscrossed Sand Cloth Waist Wraps (Y in [24.8..31.2], |X| < 9.5, |Z| < 6.8)
wrap_top = 30.8 + 0.12 * X
wrap_bot = 24.8 - 0.10 * X
m_wraps = (Y >= wrap_bot) & (Y < wrap_top) & (AX < 9.5) & (AZ < 6.8) & ~((AX > 8.2) & (AZ > 5.5))
p_wr = newid()
put(m_wraps, WRP_L, p=p_wr, l=4); keep[m_wraps] = True
diag_seam = (np.abs((Y - 27.8) - 0.22 * X) < 0.48) | (np.abs((Y - 26.8) + 0.20 * X) < 0.48)
put(m_wraps & diag_seam, WRP_D, p=p_wr, l=4)

# Gold-Framed Square Turquoise Belt Buckle Gem on Front of Cloth Wraps (X=0, Y=27.8, Z in [-7.8..-5.5])
m_bbuc = (AX < 2.4) & (np.abs(Y - 27.8) < 2.4) & (Z >= -7.6) & (Z < -5.4)
put(m_bbuc, GLD, p=p_wr, l=5); keep[m_bbuc] = True
put(m_bbuc & (Y >= 27.8), GLD_L, p=p_wr, l=5)
m_bgem = (AX < 1.3) & (np.abs(Y - 27.8) < 1.3) & (Z >= -7.9) & (Z < -5.8)
put(m_bgem, TRQ, p=p_wr, l=6); keep[m_bgem] = True

# ================================================================
# 3. SANDSTONE TORSO + SCORPION PINCER CLAW ARMS + PAULDRONS + RED SCARF & SYMMETRIC BACK CAPE
# ================================================================
m_torso = (Y >= 30.5) & (Y < 44.8) & (AX < 9.0) & (AZ < 6.0) & ~((AX > 7.8) & (AZ > 4.8))
p_tr = newid()
put(m_torso, SND_L, p=p_tr, l=3)
put(m_torso & (AZ > 4.8) & (AX > 5.5), SND, p=p_tr, l=3)
t_seam = (np.abs(Y - 35.0) < 0.45) | (np.abs(Y - 39.8) < 0.45) | ((np.abs(AX - 4.5) < 0.45) & (Z > 4.5))
put(m_torso & t_seam, SND_D, p=p_tr, l=3)

# Front Circular/Octagonal Red & Cream Bullseye Target (centered at X=0, Y=36.8, Z in [-7.6, -5.5])
ty_t = Y - 36.8
r_tgt = np.sqrt(X ** 2 + ty_t ** 2)
m_tgt = (r_tgt < 6.0) & (Z >= -7.5) & (Z < -5.5)
p_tg = newid()
put(m_tgt, RED_L, p=p_tg, l=5); keep[m_tgt] = True
put(m_tgt & (r_tgt >= 1.9) & (r_tgt < 4.0), WRP_L, p=p_tg, l=5)
put(m_tgt & (r_tgt < 1.5), RED_L, p=p_tg, l=5)

# Dark-Wood Arm Post (|X| in [8.8..18.5], Y in [34.8..39.8], |Z| < 2.8) + Golden Scorpion Pincer Claws (CLAW ARM detail!)
m_arms = (AX >= 8.8) & (AX < 18.5) & (Y >= 34.8) & (Y < 39.8) & (AZ < 2.8) & ~((np.abs(Y - 37.3) > 1.8) & (AZ > 2.0))
p_ar = newid()
put(m_arms, WD, p=p_ar, l=3)
put(m_arms & (Y < 36.0), WD_D, p=p_ar, l=3)

# Golden Scorpion Pincer Claws at End of Each Arm (CLAW ARM detail: |X| in [16.0..23.8], Y in [28.0..38.8], |Z| < 2.8)
# Wrist hub at (|X|=18.8, Y=35.8) splitting into Outer Pincer Finger (|X|=21..23.6, curving down/in to |X|=21.2, Y=28.2)
# and Inner Pincer Thumb (|X|=16.4..18.8, curving down/out to |X|=17.8, Y=28.8)
m_claw_hub = sd_cap((17.5, 36.8, 0.0), (20.5, 35.8, 0.0), 2.5, 2.4) <= 0
m_claw_out = (sd_cap((20.5, 35.8, 0.0), (22.6, 32.5, 0.0), 2.1, 1.6) <= 0) | \
             (sd_cap((22.6, 32.5, 0.0), (21.2, 28.4, 0.0), 1.6, 0.75) <= 0)
m_claw_in  = (sd_cap((18.2, 34.8, 0.0), (17.0, 31.8, 0.0), 1.7, 1.35) <= 0) | \
             (sd_cap((17.0, 31.8, 0.0), (18.2, 28.8, 0.0), 1.35, 0.7) <= 0)
m_pincers = (m_claw_hub | m_claw_out | m_claw_in) & (AZ < 2.5)
p_clw = newid()
put(m_pincers, GLD, p=p_clw, l=5); keep[m_pincers] = True
put(m_pincers & (Y >= 34.5), GLD_L, p=p_clw, l=5)
put(m_pincers & ((Y < 31.2) | ((np.abs(AX - 20.5) < 0.5) & (Y >= 33.5))), BRZ, p=p_clw, l=5)

# 2-Tiered Gladiator Sandstone & Gold Shoulder Pauldrons with Turquoise Square Gem (|X| in [8.2..18.6], Y in [38.8..47.2])
sh_step = np.where(AX < 13.4, 0.0, 2.8)
sh_y0 = 40.6 - sh_step
sh_y1 = 47.0 - sh_step
m_pauld = (AX >= 8.2) & (AX < 18.6) & (Y >= sh_y0) & (Y < sh_y1) & (AZ < 6.4) & ~((AX > 17.4) & (AZ > 5.0))
p_pl = newid()
put(m_pauld, SND_L, p=p_pl, l=5); keep[m_pauld] = True
m_pl_gold = m_pauld & ((Y < sh_y0 + 1.8) | (AZ >= 5.2) | (AX >= 17.2) | ((np.abs(AX - 13.4) < 0.9) & (Y >= sh_y1 - 1.5)))
put(m_pl_gold, GLD, p=p_pl, l=6); keep[m_pl_gold] = True
put(m_pl_gold & (Y >= sh_y1 - 2.2), GLD_L, p=p_pl, l=6)
# Turquoise Square Gem set into Outer Top Plate of Each Shoulder Pauldron (3/4 HERO & FRONT VIEW: |X| in [14.4..16.6])
m_pl_trq = (AX >= 14.4) & (AX < 16.6) & (Y >= sh_y1 - 1.5) & (Y < sh_y1 + 0.4) & (AZ < 1.5)
put(m_pl_trq, TRQ, p=p_pl, l=7); keep[m_pl_trq] = True

# Thick Red Neck Scarf + Symmetric V-Pointed Red Back Cape with Gold Meander Trim & Turquoise Gem (FRONT & BACK views!)
sc_bot_f = 41.2 + AX * 0.35
m_scarf = (Y >= sc_bot_f) & (Y < 47.2) & (AX < 8.6) & (AZ < 6.8) & ~((AX > 7.2) & (AZ > 5.4))
p_sc = newid()
put(m_scarf, RED, p=p_sc, l=5); keep[m_scarf] = True
put(m_scarf & (Y >= 45.6), RED_L, p=p_sc, l=5)
put(m_scarf & (np.abs(Y - 44.2) < 0.45), WD_D, p=p_sc, l=5)

# Symmetric V-Pointed Red Back Cape (BACK VIEW: |X| < 7.8, Y in [26.2..45.2], Z in [5.6..7.8])
bcape_bot = 26.2 + AX * 1.15
m_bcape = (AX < 7.8) & (Y >= bcape_bot) & (Y < 45.2) & (Z >= 5.6) & (Z < 7.8)
put(m_bcape, RED, p=p_sc, l=5); keep[m_bcape] = True
put(m_bcape & (np.abs(AX - 3.6) < 0.45), WD_D, p=p_sc, l=5)
# Stepped Golden Meander Border along V-Pointed Bottom Hem of Back Cape
m_bcape_gld = m_bcape & (Y < bcape_bot + 2.4) & (
    (Y < bcape_bot + 1.1) | (((np.floor(AX / 1.6)) % 2) == 0)
)
put(m_bcape_gld, GLD, p=p_sc, l=6); keep[m_bcape_gld] = True
put(m_bcape_gld & (Z >= 6.8), GLD_L, p=p_sc, l=6)
# Gold-Framed Turquoise Gem at Top-Center of Back Cape (BACK VIEW: X=0, Y=41.5, Z in [6.5..8.2])
m_bcape_bz = (AX < 2.2) & (np.abs(Y - 41.5) < 2.2) & (Z >= 6.2) & (Z < 8.1)
put(m_bcape_bz, GLD, p=p_sc, l=6); keep[m_bcape_bz] = True
m_bcape_trq = (AX < 1.2) & (np.abs(Y - 41.5) < 1.2) & (Z >= 6.6) & (Z < 8.4)
put(m_bcape_trq, TRQ, p=p_sc, l=7); keep[m_bcape_trq] = True

# ================================================================
# 4. RAIDER HELMET + RED TURBAN WITH FOREHEAD TURQUOISE GEM + OVERARCHING SCORPION STINGER TAIL CREST (Y = 46.8..74.0)
# ================================================================
m_hcore = (Y >= 46.8) & (Y < 58.5) & (AX < 6.8) & (AZ < 6.8) & ~((AX > 5.4) & (AZ > 5.4))
p_hm = newid()
put(m_hcore, SND_L, p=p_hm, l=5)
put(m_hcore & (Z > 1.5), SND, p=p_hm, l=5)

# Dark Corinthian T-Visor Cavity on Front of Helmet + Bright Golden Eye Pupils (HELMET (RAIDER) detail)
m_visor_blk = (Z >= -7.2) & (Z < -4.0) & (Y >= 47.2) & (Y < 54.2) & (AX < 5.2)
put(m_visor_blk, BLK, st=False, p=p_hm, l=5); keep[m_visor_blk] = True
kind[(Z >= -7.4) & (Z < -5.8) & (Y >= 47.2) & (Y < 53.8) & (AX < 5.0)] = 0
# Small 1x1 Bright Golden Eye Pupils at exact voxel center (|X|=2.5, Y=52.0, Z=-5.5) inside Dark Eye Slits (HELMET (RAIDER) detail!)
m_raider_eyes = (np.abs(AX - 2.5) < 0.45) & (np.abs(Y - 52.0) < 0.45) & (Z >= -6.0) & (Z < -4.8)
put(m_raider_eyes, GLD_L, st=False, p=p_hm, l=6); keep[m_raider_eyes] = True

m_cheeks = (Z >= -7.2) & (Z < -5.0) & (
    ((Y >= 47.2) & (Y < 49.8) & (AX >= 3.0) & (AX < 6.8)) |
    ((Y >= 49.8) & (Y < 51.5) & (AX >= 1.9) & (AX < 6.8)) |
    ((Y >= 51.5) & (Y < 53.8) & (AX >= 4.5) & (AX < 6.8))
)
m_nose_bar = (Z >= -7.3) & (Z < -5.0) & (AX < 1.0) & (Y >= 49.8) & (Y < 54.4)
m_hbrow = (Y >= 53.6) & (Y < 56.2) & (AX < 7.2) & (Z >= -7.6) & (Z < -4.2) & ~((AX > 6.0) & (Y > 55.2))
m_hside_gld = (Y >= 52.8) & (Y < 55.4) & (AX >= 5.6) & (AX < 7.2) & (AZ < 5.8)
m_hgld = m_cheeks | m_nose_bar | m_hbrow | m_hside_gld
put(m_hgld, GLD, p=p_hm, l=6); keep[m_hgld] = True
put(m_hgld & (Y >= 54.6), GLD_L, p=p_hm, l=6)
put(m_hgld & (Y < 48.5), GLD_D, p=p_hm, l=6)

# Crimson Raider Turban / Headwrap Crown + Back Cloth Drape + Gold-Framed Turquoise Forehead Gem (HELMET detail & RIGHT/LEFT)
m_turban = (Y >= 55.8) & (Y < 60.2) & (AX < 6.8) & (AZ < 6.8) & ~((AX > 5.4) & (AZ > 5.4)) & \
           ~((Y >= 58.6) & ((AX > 5.2) | (AZ > 5.2)))
# Red cloth tails draping down the back & sides of the neck from the turban (RIGHT & LEFT views)
m_turban_drape = (AX < 7.2) & (AX >= 4.2) & (Z >= 1.5) & (Z < 7.4) & (Y >= 46.5) & (Y < 56.8)
put(m_turban | m_turban_drape, RED, p=p_hm, l=6); keep[m_turban | m_turban_drape] = True
put(m_turban & (Y >= 58.2), RED_L, p=p_hm, l=6)
put((m_turban | m_turban_drape) & (np.abs(Y - 57.4) < 0.45), WD_D, p=p_hm, l=6)

# Gold-Framed Turquoise Gem on Forehead of Raider Helmet (HELMET detail: X=0, Y=57.4, Z in [-8.2..-5.5])
m_hgem_bz = (AX < 2.3) & (np.abs(Y - 57.4) < 2.3) & (Z >= -7.8) & (Z < -5.2)
put(m_hgem_bz, GLD, p=p_hm, l=7); keep[m_hgem_bz] = True
put(m_hgem_bz & (Y >= 57.4), GLD_L, p=p_hm, l=7)
m_hgem_trq = (AX < 1.25) & (np.abs(Y - 57.4) < 1.25) & (Z >= -8.2) & (Z < -5.8)
put(m_hgem_trq, TRQ, p=p_hm, l=7); keep[m_hgem_trq] = True

# GIANT OVERARCHING SEGMENTED SCORPION STINGER TAIL CREST (3/4 HERO, RIGHT, LEFT, BACK views!)
# Arches from back of helmet (Z=+6.0, Y=53.5) -> out & up (Z=+11.5, Y=60.5) -> over top (Z=+4.5, Y=71.2) -> front bulb (Z=-2.5, Y=70.5)
TAIL_ARC = [
    (0.0, 53.5,  5.8),
    (0.0, 56.5,  9.8),
    (0.0, 61.5, 11.6),
    (0.0, 67.2, 10.2),
    (0.0, 71.0,  6.2),
    (0.0, 71.6,  0.8),
    (0.0, 70.0, -3.5),
]
m_stail = np.zeros(n, bool)
for i in range(len(TAIL_ARC) - 1):
    m_stail |= (sd_cap(TAIL_ARC[i], TAIL_ARC[i + 1], 2.8, 2.6) <= 0)
m_stail &= (AX < 2.6)
p_st = newid()
put(m_stail, WD, p=p_st, l=7); keep[m_stail] = True
# Segmented radial rings along the scorpion tail arc (Visible on SIDE, 3/4 & BACK views!)
tail_ang = np.arctan2(Y - 62.5, Z - 3.5)
tail_mod = (tail_ang * 5.8) % 2.0
put(m_stail & (tail_mod >= 0.7) & (tail_mod < 1.65), BRZ, p=p_st, l=7)
# Golden segment divider bands + narrow outer dorsal ridge (leaving side faces clearly segmented!)
m_stail_gld = m_stail & ((tail_mod < 0.42) | (np.sqrt((Y - 62.5) ** 2 + (Z - 3.5) ** 2) >= 10.1))
put(m_stail_gld, GLD, p=p_st, l=7); keep[m_stail_gld] = True

# Crimson Sub-Stinger Venom Bulb at Front-Top of Arch (Z in [-4.5..0.5], Y in [67.8..72.5])
m_sbulb = m_stail & (Z < 0.5) & (Y >= 67.5)
put(m_sbulb, RED, p=p_st, l=7); keep[m_sbulb] = True
put(m_sbulb & (Y >= 70.5), RED_L, p=p_st, l=7)

# Sharp Downward-Curving Golden Scorpion Stinger Barb poised above Forehead (Z in [-7.6..-2.8], Y in [62.2..70.5])
m_stinger = (
    (sd_cap((0.0, 69.5, -3.5), (0.0, 66.2, -6.2), 2.1, 1.4) <= 0) |
    (sd_cap((0.0, 66.2, -6.2), (0.0, 62.4, -4.8), 1.4, 0.55) <= 0)
) & (AX < 2.0)
put(m_stinger, GLD, p=p_st, l=8); keep[m_stinger] = True
put(m_stinger & ((Y >= 66.5) | (Z < -5.5)), GLD_L, p=p_st, l=8)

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
    BRZ_L, BRZ,
    GLD_L, GLD, GLD_D,
    RED_L, RED,
    WRP_L, WRP_D,
    WD, WD_D,
    TRQ, BLK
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

    cen = (0, 35, 0); D = 132
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', -90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=78)
    for nm, a in (('rest_34', (cen, D, -32, 14)), ('rest_front', (cen, D, 0, 8)), ('rest_side', (cen, D, -90, 8)), ('rest_back', (cen, D, 180, 8)),
                  ('head34', ((0, 53, -2), 34, -20, 8)), ('face', ((-18, 35, -2), 32, -26, 12)), ('footfront', ((0, 22, -3), 36, -15, 6))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

RIG = [
    ('root', None, (0, 0, 0), (0, 11, 0)),
    ('post', 'root', (0, 11, 0), (0, 20, 0)),
    ('torso', 'post', (0, 20, 0), (0, 46, 0)),
    ('head', 'torso', (0, 46, 0), (0, 72, 0)),
    ('armL', 'torso', (9, 39, 0), (22, 32, 0)),
    ('armR', 'torso', (-9, 39, 0), (-22, 32, 0)),
]
OVR = [
    (solid & (Y < 11.5), 'root'),
    (solid & (Y >= 11.5) & (Y < 18.2) & (AX < 4.2), 'post'),
    (solid & (Y >= 13.5) & (Y < 47.0) & (AX <= 9.6), 'torso'),
    (solid & (Y >= 46.8), 'head'),
    (solid & (X > 9.0) & (Y >= 27.5) & (Y < 47.2), 'armL'),
    (solid & (X < -9.0) & (Y >= 27.5) & (Y < 47.2), 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (5, 0, -3), 'head': (6, 0, 4)},
                 render='render' in argv)
print('BL_OK')
