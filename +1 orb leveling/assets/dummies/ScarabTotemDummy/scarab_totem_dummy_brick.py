# Scarab Totem Dummy - Desert Training Dummy (stud-voxel brick pipeline).
# Reference = user concept sheet "Scarab Totem Dummy" (FRONT, BACK, LEFT, RIGHT, 3/4 HERO + 3 DETAILS).
# GLOW: subtle
# Design coords: x right (= dummy's LEFT), y up, z back (front = -z). 1 voxel = 1 unit (= 2.5 studs in game).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', '..', 'scripts'), os.path.expanduser('~/.claude/skills/lihfolk-stud-voxel/scripts')) if os.path.exists(os.path.join(p, 'brick_rig.py'))))
import brick_rig
OUT = os.path.join(HERE, 'out_' + os.path.splitext(os.path.basename(__file__))[0]); REN = os.path.join(OUT, 'render'); os.makedirs(REN, exist_ok=True)
ID = 'ScarabTotemDummy'
STUD_PNG = os.path.join(HERE, '..', '..', 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-30, 30], Y in [0, 68], Z in [-18, 18]
lo = np.array((-30.0, -0.5, -18.0)); hi = np.array((30.0, 67.5, 18.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours - matched to "PALETTE (MAIN)")
BLU_L, BLU, BLU_D = hx('2f4b85'), hx('1c305c'), hx('0f1b38')        # Dark Lapis Blue carapace, head & base tier
TRQ_L, TRQ, TRQ_D = hx('62f0e4'), hx('24c4b8'), hx('12857c')        # Turquoise scarab gems & wing feathers
GLD_L, GLD, GLD_D = hx('ffdc5c'), hx('f2b228'), hx('b87a14')        # Royal Egyptian Gold horns, collar, wing trim & bezels
SND_L, SND, SND_D = hx('f7dc9c'), hx('dfc888'), hx('bfa05a')        # Sandstone column & torso
BRN_L, BRN        = hx('a86c46'), hx('754629')                      # Desert Brown stepped plinth & carved Ankh glyphs
RED_T, WHT_T      = hx('d8303c'), hx('f8f0dc')                      # Target Red & Target White
GLOW = {2: hx('64fff5')}                                            # Glowing turquoise-cyan scarab eyes

def put(m, rgb, k=1, st=True, p=0, l=0.0):
    col[m] = rgb; kind[m] = k; stud[m] = st; pid[m] = p; lvl[m] = l

NEXT = [10]
def newid(): NEXT[0] += 1; return NEXT[0]

def ankh_xy(xc, yc, w_sc=1.0):
    """Carved Egyptian Ankh symbol centered at (xc, yc) in X-Y plane."""
    dx = np.abs(X - xc) / w_sc; dy = Y - yc
    loop = (dy >= 1.2) & (dy < 3.8) & (dx < 1.45) & ~((dy >= 1.9) & (dy < 3.0) & (dx < 0.65))
    bar  = (dy >= 0.3) & (dy < 1.2) & (dx < 1.95)
    stem = (dy >= -3.0) & (dy < 0.5) & (dx < 0.62)
    return loop | bar | stem

def ankh_zy(zc, yc):
    """Carved Egyptian Ankh symbol centered at (zc, yc) in Z-Y plane."""
    dz = np.abs(Z - zc); dy = Y - yc
    loop = (dy >= 1.2) & (dy < 3.8) & (dz < 1.45) & ~((dy >= 1.9) & (dy < 3.0) & (dz < 0.65))
    bar  = (dy >= 0.3) & (dy < 1.2) & (dz < 1.95)
    stem = (dy >= -3.0) & (dy < 0.5) & (dz < 0.62)
    return loop | bar | stem

# ================================================================
# 1. 3-TIER EGYPTIAN PEDESTAL BASE + TURQUOISE DIAMOND MEDALLIONS (Y = 0..12.0)
# ================================================================
# Tier 1: Wide Desert Brown Stone Plinth (Y in [-0.5..3.8], |X| < 14.6, |Z| < 11.6)
m_b1 = (Y >= -0.5) & (Y < 3.8) & (AX < 14.6) & (AZ < 11.6) & ~((AX > 12.8) & (AZ > 9.8))
p_b1 = newid()
put(m_b1, BRN, p=p_b1, l=1)
put(m_b1 & (Y >= 2.6), BRN_L, p=p_b1, l=1)
# Stone block joint seams on brown base
b1_seam = (np.abs(AX - 4.8) < 0.45) | (np.abs(AX - 9.6) < 0.45) | (np.abs(AZ - 4.6) < 0.45) | (Y < 0.8)
put(m_b1 & b1_seam, BLU_D, p=p_b1, l=1)

# Tier 2: Gold Lower Band (Y in [3.8..5.6]) + Dark Lapis Blue Tier (Y in [5.6..8.8])
m_b2_gld = (Y >= 3.8) & (Y < 5.6) & (AX < 13.2) & (AZ < 10.4) & ~((AX > 11.6) & (AZ > 8.8))
p_b2 = newid()
put(m_b2_gld, GLD, p=p_b2, l=2); keep[m_b2_gld] = True
put(m_b2_gld & (Y >= 4.8), GLD_L, p=p_b2, l=2)

m_b2_blu = (Y >= 5.6) & (Y < 8.8) & (AX < 12.2) & (AZ < 9.4) & ~((AX > 10.6) & (AZ > 7.8))
put(m_b2_blu, BLU, p=p_b2, l=2)
put(m_b2_blu & (Y >= 7.8), BLU_L, p=p_b2, l=2)
put(m_b2_blu & (Y < 6.4), BLU_D, p=p_b2, l=2)

# Tier 3: Upper Gold Pedestal Cap (Y in [8.8..11.6], |X| < 9.8, |Z| < 7.8)
m_b3 = (Y >= 8.8) & (Y < 11.6) & (AX < 9.8) & (AZ < 7.8) & ~((AX > 8.4) & (AZ > 6.4))
put(m_b3, GLD, p=newid(), l=3); keep[m_b3] = True
put(m_b3 & (Y >= 10.4), GLD_L, p=NEXT[0], l=3)
put(m_b3 & ((np.abs(AX - 3.6) < 0.42) | (np.abs(AZ - 3.2) < 0.42)), GLD_D, p=NEXT[0], l=3)

# Left & Right Side Stepped Turquoise & Gold Straps down the Pedestal (LEFT & RIGHT views: |Z| < 2.6)
m_side_strap = (AZ < 2.6) & (
    ((Y >= 0.0) & (Y < 4.2)  & (AX >= 13.0) & (AX < 15.2)) |
    ((Y >= 3.8) & (Y < 9.0)  & (AX >= 11.2) & (AX < 13.6)) |
    ((Y >= 8.6) & (Y < 11.8) & (AX >= 8.8)  & (AX < 10.6))
)
put(m_side_strap, GLD, p=newid(), l=4); keep[m_side_strap] = True
put(m_side_strap & (AZ < 1.5), TRQ, p=NEXT[0], l=4)
put(m_side_strap & (AZ < 0.8) & (Y >= 4.5), TRQ_L, p=NEXT[0], l=4)

# Front & Back Gold-Framed Turquoise Diamond Medallion on Base (DETAILS 3, FRONT, BACK: X=0, Y=5.4, |Z| in [9.0..12.2])
d_bdia = (AX / 4.4) + (np.abs(Y - 5.4) / 4.4)
m_bdia_f = (d_bdia < 1.0) & (AZ >= 9.0) & (AZ < 12.0) & (Y >= 0.5)
p_bdm = newid()
put(m_bdia_f, GLD, p=p_bdm, l=4); keep[m_bdia_f] = True
put(m_bdia_f & (Y >= 5.4), GLD_L, p=p_bdm, l=4)
m_bdia_c = (d_bdia < 0.56) & (AZ >= 9.6) & (AZ < 12.5) & (Y >= 1.2)
put(m_bdia_c, TRQ, p=p_bdm, l=5); keep[m_bdia_c] = True
put(m_bdia_c & (d_bdia < 0.32), TRQ_L, p=p_bdm, l=5)

# ================================================================
# 2. CARVED SANDSTONE ANKH PILLAR (Y = 11.6..22.8)
# ================================================================
m_pillar = (Y >= 11.6) & (Y < 22.8) & (AX < 7.4) & (AZ < 5.8) & ~((AX > 6.2) & (AZ > 4.6))
p_pil = newid()
put(m_pillar, SND, p=p_pil, l=3); keep[m_pillar] = True
put(m_pillar & (Y >= 21.2), SND_L, p=p_pil, l=3)
# Clean vertical sandstone panel divider grooves at |X| = 2.9 on front/back
pil_groove = ((np.abs(AX - 2.9) < 0.42) & (AZ > 4.6)) | ((np.abs(AZ - 2.6) < 0.42) & (AX > 5.8))
put(m_pillar & pil_groove, SND_D, p=p_pil, l=3)

# Crisp Separated Carved Ankh Glyphs: center Ankh (X=0) + side-panel Ankhs (X=+-5.0, slimmer) + Left/Right Ankh (Z=0)
m_ankh_fb = m_pillar & (AZ >= 4.8) & ~pil_groove & (
    (ankh_xy(0.0, 17.0, 0.95) & (AX < 2.4)) |
    (ankh_xy(-5.0, 17.0, 0.72) & (X < -3.4) & (X > -6.2)) |
    (ankh_xy(5.0, 17.0, 0.72)  & (X > 3.4)  & (X < 6.2))
)
m_ankh_lr = m_pillar & (AX >= 6.0) & ~pil_groove & (ankh_zy(0.0, 17.0) & (AZ < 2.2))
put(m_ankh_fb | m_ankh_lr, BRN_L, p=p_pil, l=3)

# ================================================================
# 3. SANDSTONE TORSO + HIEROGLYPH FLANK COLUMNS + GOLD-FRAMED BULLSEYE TARGET (Y = 22.8..39.8)
# ================================================================
m_torso = (Y >= 22.8) & (Y < 39.8) & (AX < 9.6) & (AZ < 6.4) & ~((AX > 8.2) & (AZ > 5.0))
p_tr = newid()
put(m_torso, SND, p=p_tr, l=4); keep[m_torso] = True
put(m_torso & (Z < -4.8) & (Y >= 36.5), SND_L, p=p_tr, l=4)
# Subtle vertical hieroglyph groove on front side panels (DETAILS 2: |X| = 7.6, Y in [25..36.5], Z < -5.4)
hiero = (Z < -5.4) & (np.abs(AX - 7.6) < 0.75) & (Y >= 25.0) & (Y < 36.5) & (((np.floor(Y * 0.85)) % 2) == 0)
put(m_torso & hiero, SND_D, p=p_tr, l=4)

# Dark Blue & Gold Lower Side Wing-Support Brackets (3/4 HERO: |X| in [8.5..12.2], Y in [23.2..28.8], |Z| < 4.2)
m_sbrack = (AX >= 8.5) & (AX < 12.0) & (Y >= 23.2) & (Y < 28.8) & (AZ < 4.0) & (AX < 12.0 - np.clip((26.0 - Y) * 0.6, 0.0, 2.5))
put(m_sbrack, BLU, p=newid(), l=4)
put(m_sbrack & ((Y >= 27.4) | (AX >= 10.8)), GLD, p=NEXT[0], l=4); keep[m_sbrack] = True

# Octagonal Gold-Framed Bullseye Target (DETAILS 2 & FRONT: centered at X=0, Y=30.8, Z in [-8.4, -5.8])
ty_t = Y - 30.8
d_oct = np.maximum(np.maximum(AX, np.abs(ty_t)), (AX + np.abs(ty_t)) * 0.72)
m_tframe = (d_oct < 7.2) & (Z >= -8.0) & (Z < -5.6)
p_tg = newid()
put(m_tframe, GLD, p=p_tg, l=5); keep[m_tframe] = True
put(m_tframe & (ty_t >= 0.0), GLD_L, p=p_tg, l=5)
put(m_tframe & (ty_t < -4.5), GLD_D, p=p_tg, l=5)

r_tgt = np.sqrt(X ** 2 + ty_t ** 2)
m_tface = (d_oct < 5.8) & (Z >= -8.4) & (Z < -6.2)
put(m_tface, WHT_T, p=p_tg, l=6); keep[m_tface] = True
# Exact ring sequence from DETAILS 2: White outer -> Red ring -> White ring -> Red ring -> Small White center dot
m_t_r_out = m_tface & (r_tgt >= 3.8) & (r_tgt < 5.3)
m_t_r_in  = m_tface & (r_tgt >= 1.1) & (r_tgt < 2.5)
put(m_t_r_out | m_t_r_in, RED_T, p=p_tg, l=6)

# ================================================================
# 4. OUTSPREAD EGYPTIAN SCARAB WINGS WITH MEANDER GOLD TIPS & TURQUOISE FEATHERS (|X| = 9.2..27.5)
# ================================================================
# Stepped lower wing diagonal from (|X|=9.2, Y=28.5) up to (|X|=26.5, Y=38.5)
wx = AX - 9.2
w_bot_y = 28.5 + np.floor(np.clip(wx, 0.0, 18.0) / 3.2) * 1.85
m_wing = (AX >= 9.2) & (AX < 25.8) & (Y >= w_bot_y) & (Y < 43.2) & (AZ < 2.6)
p_wg = newid()
# Default lower feather zone: alternating Turquoise & Dark Blue vertical feather columns
f_col = ((np.floor((AX - 9.2) / 2.2) % 2) == 0)
put(m_wing & f_col, TRQ, p=p_wg, l=4); keep[m_wing & f_col] = True
put(m_wing & f_col & (Y >= 35.0), TRQ_L, p=p_wg, l=4)
put(m_wing & ~f_col, BLU, p=p_wg, l=4)
# Upper Dark-Blue Wing Covert Band (Y in [38.8..41.8])
put(m_wing & (Y >= 38.8) & (Y < 41.8), BLU, p=p_wg, l=5)
put(m_wing & (Y >= 40.5) & (Y < 41.8), BLU_L, p=p_wg, l=5)
# Gold Horizontal Wing Bars (top bar Y>=41.8, mid divider Y in [37.0..38.8], stepped bottom gold border Y < w_bot_y + 2.0)
m_wgold = m_wing & ((Y >= 41.6) | ((Y >= 37.0) & (Y < 38.8)) | (Y < w_bot_y + 2.0) | (AX < 11.2))
put(m_wgold, GLD, p=p_wg, l=5); keep[m_wgold] = True
put(m_wgold & (Y >= 41.6), GLD_L, p=p_wg, l=5)

# Curled Stepped Golden Meander Wingtips at Outer Ends (|X| in [23.5..27.6], Y in [38.0..45.2], |Z| < 2.6)
m_wtip = (AZ < 2.6) & (
    ((AX >= 23.5) & (AX < 27.6) & (Y >= 39.2) & (Y < 45.2)) &
    ~((AX >= 24.4) & (AX < 26.0) & (Y >= 40.6) & (Y < 43.2))
)
put(m_wtip, GLD, p=p_wg, l=6); keep[m_wtip] = True
put(m_wtip & (Y >= 43.2), GLD_L, p=p_wg, l=6)

# ================================================================
# 5. ROYAL SCALLOPED PECTORAL COLLAR + TURQUOISE CHEST GEM + CONVEX BACK SCARAB SHELL
# ================================================================
# Front Royal Dark-Blue & Gold Scalloped Collar (Y in [37.5..45.2], |X| < 10.6, Z in [-8.6..-4.0])
col_bot_y = 37.5 + np.abs((AX - 5.2)) * 0.75
m_collar = (AX < 10.6) & (Y >= col_bot_y) & (Y < 45.2) & (Z >= -8.6) & (Z < -3.5) & ~((AX > 9.2) & (Z < -7.2))
p_cl = newid()
put(m_collar, BLU, p=p_cl, l=5)
put(m_collar & (Y >= 43.6), BLU_L, p=p_cl, l=5)
m_col_gold = m_collar & ((Y < col_bot_y + 2.0) | ((AX >= 9.0) & (Y < 44.2)))
put(m_col_gold, GLD, p=p_cl, l=6); keep[m_col_gold] = True
put(m_col_gold & (Y >= 42.5), GLD_L, p=p_cl, l=6)

# Central Vertical Hexagonal Turquoise Gem on Chest Collar (X=0, Y in [39.2..45.5], Z in [-9.4..-6.5])
m_cgem_bz = (AX < 2.8) & (Y >= 38.6) & (Y < 45.8) & (Z >= -9.0) & (Z < -6.2) & ((AX + np.abs(Y - 42.2) * 0.55) < 3.6)
put(m_cgem_bz, GLD, p=p_cl, l=6); keep[m_cgem_bz] = True
m_cgem = (AX < 1.8) & (Y >= 39.6) & (Y < 44.8) & (Z >= -9.5) & (Z < -6.8) & ((AX + np.abs(Y - 42.2) * 0.5) < 2.6)
put(m_cgem, TRQ_L, p=p_cl, l=7); keep[m_cgem] = True
put(m_cgem & (Y < 41.5), TRQ, p=p_cl, l=7)

# Convex Back Scarab Beetle Carapace / Elytra (BACK, LEFT, RIGHT views: Y in [22.5..47.5], |X| < 10.8, Z in [4.5..11.6])
sy_s = (Y - 35.5) / 12.5
sx_s = AX / 10.8
r_scarab = sx_s ** 2 + sy_s ** 2
z_scarab = 5.0 + 6.2 * np.clip(1.0 - r_scarab, 0.0, 1.0)
m_scarab = (r_scarab < 1.0) & (Z >= 4.5) & (Z < z_scarab) & (Y >= 22.8) & (Y < 47.6)
p_sc = newid()
put(m_scarab, BLU, p=p_sc, l=5)
put(m_scarab & (Y >= 38.0) & (Z >= z_scarab - 1.8), BLU_L, p=p_sc, l=5)
# Gold rim, central elytra suture line (|X| < 1.05), & curved thorax band (Y ~ 41.2)
thorax_y = 41.5 - 0.12 * (AX ** 1.6)
m_sc_gold = m_scarab & ((r_scarab >= 0.80) | ((AX < 1.05) & (Y < 41.8)) | (np.abs(Y - thorax_y) < 1.05))
put(m_sc_gold, GLD, p=p_sc, l=6); keep[m_sc_gold] = True
put(m_sc_gold & (Y >= 38.0), GLD_L, p=p_sc, l=6)
# Top-Back Scarab Turquoise Gem (BACK view: X=0, Y=44.0, Z in [8.2..11.2])
d_bgem = (AX / 2.6) + (np.abs(Y - 44.0) / 2.8)
m_bgem_bz = (d_bgem < 1.0) & (Z >= 7.5) & (Z < z_scarab + 0.8)
put(m_bgem_bz, GLD_L, p=p_sc, l=6); keep[m_bgem_bz] = True
m_bgem_c = (d_bgem < 0.62) & (Z >= 8.2) & (Z < z_scarab + 1.3)
put(m_bgem_c, TRQ_L, p=p_sc, l=7); keep[m_bgem_c] = True

# ================================================================
# 6. SCARAB HEAD + GLOWING CYAN EYES + GOLDEN MANDIBLE HORNS + FOREHEAD TURQUOISE SCARAB GEM (Y = 46..66)
# ================================================================
m_head = (Y >= 46.0) & (Y < 56.2) & (AX < 8.4) & (Z >= -7.8) & (Z < 6.4) & ~((AX > 6.8) & (AZ > 5.0))
p_hd = newid()
put(m_head, BLU, p=p_hd, l=5)
put(m_head & (Y >= 53.2), BLU_L, p=p_hd, l=5)
put(m_head & ((Y < 47.4) | (np.abs(AX - 3.2) < 0.42)), BLU_D, p=p_hd, l=5)

# Stepped Dark-Blue Overhanging Brow (DETAILS 1: Y in [51.5..55.8], Z in [-8.6..-6.0])
m_hbrow = (Y >= 51.5) & (Y < 55.6) & (AX < 7.8) & (Z >= -8.6) & (Z < -6.0) & ~((AX > 6.2) & (Y > 54.2))
put(m_hbrow, BLU_L, p=p_hd, l=6)
put(m_hbrow & (Y < 52.5), BLU_D, p=p_hd, l=6)

# Small Outward-Curled Golden Cheek / Shoulder Flanges flanking the Head (|X| in [8.2..12.4], Y in [47.8..51.8], clear of lower collar!)
m_cheek_hrn = (AZ < 2.8) & (
    ((AX >= 8.2) & (AX < 11.4) & (Y >= 47.8) & (Y < 50.0)) |
    ((AX >= 9.8) & (AX < 12.4) & (Y >= 49.4) & (Y < 51.8))
)
put(m_cheek_hrn, GLD, p=newid(), l=6); keep[m_cheek_hrn] = True
put(m_cheek_hrn & (Y >= 50.0), GLD_L, p=NEXT[0], l=6)

# Two Recessed Glowing Cyan-Turquoise Scarab Eyes (DETAILS 1: |X| in [1.4..4.8], Y in [48.6..51.4])
m_ecav = (Y >= 48.4) & (Y < 51.5) & (AX >= 1.2) & (AX < 5.0) & (Z >= -8.0) & (Z < -5.2)
kind[m_ecav] = 0
m_eyes = (Y >= 48.6) & (Y < 51.3) & (AX >= 1.4) & (AX < 4.8) & (Z >= -6.8) & (Z < -4.8)
put(m_eyes, GLOW[2], k=2, st=False, p=newid(), l=6)

# Golden V-Shaped Forehead Crest + Rounded Turquoise Scarab Gem + Curved Golden Pincers (DETAILS 1: Y in [53.5..65.8])
v_crest_y = 53.5 + AX * 0.65
m_vcrest = (AX < 5.8) & (Y >= v_crest_y) & (Y < v_crest_y + 3.2) & (Z >= -8.8) & (Z < -1.5)
p_cr = newid()
put(m_vcrest, GLD, p=p_cr, l=7); keep[m_vcrest] = True
put(m_vcrest & (Y >= v_crest_y + 1.6), GLD_L, p=p_cr, l=7)

# Rounded Turquoise Scarab Gem nestled inside Golden V-Crest (X=0, Y in [56.2..61.2], Z in [-8.4..-2.5])
d_hgem = ((AX / 2.8) ** 2) + (((Y - 58.5) / 2.8) ** 2) + (((Z + 5.2) / 3.2) ** 2)
m_hgem = (d_hgem < 1.0) & (Y >= 55.8)
put(m_hgem, TRQ, p=p_cr, l=7); keep[m_hgem] = True
put(m_hgem & (Y >= 58.8), TRQ_L, p=p_cr, l=7)

# Two Large Inward-Curved Golden Scarab Pincer Horns (DETAILS 1: |X| in [3.5..9.6], Y in [55.5..65.8], Z in [-5.2..-0.5])
m_pincers = (Z >= -5.2) & (Z < -0.6) & (
    ((AX >= 4.2) & (AX < 8.2) & (Y >= 55.5) & (Y < 58.6)) |
    ((AX >= 6.0) & (AX < 9.6) & (Y >= 58.0) & (Y < 62.5)) |
    ((AX >= 4.8) & (AX < 8.6) & (Y >= 61.8) & (Y < 64.5)) |
    ((AX >= 3.4) & (AX < 6.8) & (Y >= 63.6) & (Y < 65.8))
)
put(m_pincers, GLD, p=p_cr, l=7); keep[m_pincers] = True
put(m_pincers & ((Y >= 61.5) | (Z < -3.2)), GLD_L, p=p_cr, l=7)
put(m_pincers & (Y < 57.0), GLD_D, p=p_cr, l=7)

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
    BLU_L, BLU, BLU_D,
    TRQ_L, TRQ, TRQ_D,
    GLD_L, GLD, GLD_D,
    SND_L, SND, SND_D,
    BRN_L, BRN,
    RED_T, WHT_T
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
    b2.inputs['Emission Strength'].default_value = 5.0; gm.diffuse_color = cl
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
    sc.world = sc.world or bpy.data.worlds.new('W'); sc.world.color = (.88, .84, .78)
    for attr in ('use_gtao', 'use_raytracing'):
        try: setattr(sc.eevee, attr, True)
        except Exception: pass
    me = bpy.data.meshes.new('G'); s = 3000
    me.from_pydata([(-s, -s, -.5), (s, -s, -.5), (s, s, -.5), (-s, s, -.5)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new('Ground', me); sc.collection.objects.link(g)
    gm = bpy.data.materials.new('Gnd'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.76, .68, .55, 1)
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
                  ('head34', ((0, 55, -2), 38, -18, 10)), ('face', ((0, 31, -4), 36, 0, 4)), ('footfront', ((0, 7, -3), 42, -24, 12))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

RIG = [
    ('root', None, (0, 0, 0), (0, 12, 0)),
    ('pillar', 'root', (0, 12, 0), (0, 23, 0)),
    ('torso', 'pillar', (0, 23, 0), (0, 46, 0)),
    ('head', 'torso', (0, 46, 0), (0, 65, 0)),
    ('wingL', 'torso', (10, 38, 0), (27, 42, 0)),
    ('wingR', 'torso', (-10, 38, 0), (-27, 42, 0)),
]
OVR = [
    (solid & (Y < 11.8), 'root'),
    (solid & (Y >= 11.8) & (Y < 22.8), 'pillar'),
    (solid & (Y >= 22.8) & (Y < 46.2) & (AX <= 11.0), 'torso'),
    (solid & (Y >= 46.2), 'head'),
    (solid & (X > 10.6) & (Y >= 23.0) & (Y < 46.0), 'wingL'),
    (solid & (X < -10.6) & (Y >= 23.0) & (Y < 46.0), 'wingR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (4, 0, -3), 'head': (6, 0, 3), 'wingL': (0, 0, 6), 'wingR': (0, 0, -6)},
                 render='render' in argv)
print('BL_OK')
