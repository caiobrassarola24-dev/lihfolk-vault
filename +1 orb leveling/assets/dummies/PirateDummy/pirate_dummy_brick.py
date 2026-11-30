# Pirate Dummy - Ocean/Pirate World Training Dummy (stud-voxel brick pipeline, Round 2 1:1 refinement).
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
ID = 'PirateDummy'
STUD_PNG = os.path.join(SKILL, 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-27, 27], Y in [0, 64], Z in [-16, 16]
lo = np.array((-27.0, -0.5, -16.0)); hi = np.array((27.0, 63.5, 16.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours + 2 emissive glow colours)
BAS_L, BAS        = hx('726a87'), hx('433e57')                      # Pedestal top slab/collar & slate body
BLK               = hx('161420')                                    # Eyepatch, eye socket, pedestal dark recess
WD_L, WD, WD_D    = hx('c9783a'), hx('9c5424'), hx('663414')        # Warm orange-brown wooden planks & grooves
GLD_L, GLD        = hx('ffe047'), hx('e3981c')                      # Gold hat trim, torso brackets, cuff studs, base corners
NVY_L, NVY_D      = hx('3b3d94'), hx('22235c')                      # Navy tricorne hat & arm cuffs
TEL_L, TEL        = hx('38e8d4'), hx('129c94')                      # Cyan-teal shell crest & pirate neckerchief
ORG               = hx('f5541f')                                    # Red-orange bandana & fluttering tails
RED               = hx('d92a26')                                    # Bullseye crimson target
CRM               = hx('ebc796')                                    # Braided rope belt & bone-wood pirate hook
WHT               = hx('f7f5f0')                                    # Bullseye white rings & buck teeth
GLOW = {2: hx('38fff2'), 3: hx('48ff5e')}                           # 2: cyan base glow strips; 3: neon green pirate eye

def put(m, rgb, k=1, st=True, p=0, l=0.0):
    col[m] = rgb; kind[m] = k; stud[m] = st; pid[m] = p; lvl[m] = l

def sd_cap(a, b, ra, rb, xs=X):
    a = np.array(a, float); b = np.array(b, float); ab = b - a
    t = np.clip(((xs - a[0]) * ab[0] + (Y - a[1]) * ab[1] + (Z - a[2]) * ab[2]) / max(ab.dot(ab), 1e-6), 0, 1)
    d = np.sqrt((xs - a[0] - ab[0] * t) ** 2 + (Y - a[1] - ab[1] * t) ** 2 + (Z - a[2] - ab[2] * t) ** 2)
    return d - (ra + (rb - ra) * t)

NEXT = [10]
def newid(): NEXT[0] += 1; return NEXT[0]

# ================================================================
# 1. SHARED OCEAN TECH-STONE PEDESTAL BASE + WOODEN POST & RIVETED COLLAR (Y = 0..20.5)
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

m_post = (Y >= 8.8) & (Y < 20.5) & (AX < 3.5) & (AZ < 3.5) & ~((AX > 2.7) & (AZ > 2.7))
p_pst = newid()
put(m_post, WD, p=p_pst, l=2)
put(m_post & (AX < 1.2), WD_L, p=p_pst, l=2)
put(m_post & ((np.abs(AX - 1.4) < 0.45) | (np.abs(AZ - 1.4) < 0.45)), WD_D, p=p_pst, l=2)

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
# 2. BRAIDED ROPE BELT + WOODEN CRATE TORSO + GOLD BRACKETS + BULLSEYE TARGET (Y = 18.8..35.4)
# ================================================================
# Chunky Braided Cream Rope Ring under Torso (Y in [18.8..21.6], |X| < 9.8, |Z| < 6.6)
m_rope = (Y >= 18.8) & (Y < 21.6) & (AX < 9.8) & (AZ < 6.6) & ~((AX > 8.6) & (AZ > 5.4))
p_rp = newid()
put(m_rope, CRM, p=p_rp, l=3); keep[m_rope] = True
rope_twist = (((np.floor((X + Y * 0.9 + Z) / 1.6)) % 2) == 0)
put(m_rope & rope_twist & (Y < 20.6), WD_L, p=p_rp, l=3)

# Wider Wooden Blocky Plank Torso (Y in [21.4..35.2], |X| < 9.4, |Z| < 5.8)
m_torso = (Y >= 21.4) & (Y < 35.2) & (AX < 9.4) & (AZ < 5.8) & ~((AX > 8.5) & (AZ > 4.9))
p_tr = newid()
put(m_torso, WD, p=p_tr, l=3)
put(m_torso & (Z < -4.2), WD_L, p=p_tr, l=3)
t_hseam = (np.abs(Y - 24.8) < 0.45) | (np.abs(Y - 28.4) < 0.45) | (np.abs(Y - 31.8) < 0.45)
t_vseam = (np.abs(AX - 4.8) < 0.45) & (Y < 31.8)
put(m_torso & (t_hseam | t_vseam), WD_D, p=p_tr, l=3)

# 4 Bold Gold L-Bracket Corner Reinforcements on Front + 2 Bottom Gold Brackets on Back
m_br_f = (Z >= -6.5) & (Z < -3.6) & (
    ((Y >= 21.2) & (Y < 24.8) & (AX >= 5.6) & (AX < 9.9)) |
    ((Y >= 31.6) & (Y < 35.2) & (AX >= 5.6) & (AX < 9.9))
) & ~((AX < 7.2) & (Y > 23.0) & (Y < 33.2))
m_br_b = (Z >= 3.6) & (Z < 6.5) & (Y >= 21.2) & (Y < 24.8) & (AX >= 5.6) & (AX < 9.9)
m_brack = m_br_f | m_br_b
p_bk = newid()
put(m_brack, GLD, p=p_bk, l=5); keep[m_brack] = True
put(m_brack & ((Y >= 33.6) | (Y >= 23.2) & (Y < 24.8)), GLD_L, p=p_bk, l=5)
m_br_riv = m_brack & (np.abs(AX - 8.2) < 0.6) & ((np.abs(Y - 22.8) < 0.6) | (np.abs(Y - 33.4) < 0.6))
put(m_br_riv, WD_D, p=p_bk, l=5)

# Larger Crisp Circular Stepped Red-and-White Bullseye Target on Front (X=0, Y=28.2, Z in [-7.2..-5.2])
r_tgt = np.sqrt(X ** 2 + (Y - 28.2) ** 2)
m_tgt = (r_tgt < 6.3) & (Z >= -7.2) & (Z < -5.2)
p_tg = newid()
put(m_tgt, RED, p=p_tg, l=5); keep[m_tgt] = True
put(m_tgt & (r_tgt >= 3.1) & (r_tgt < 4.8), WHT, p=p_tg, l=5)
put(m_tgt & (r_tgt >= 1.6) & (r_tgt < 3.1), RED, p=p_tg, l=5)
put(m_tgt & (r_tgt < 1.6), WHT, p=p_tg, l=5)

# ================================================================
# 3. WOODEN ARMS + NAVY/GOLD STUDDED CUFFS + CHUNKY PIRATE HOOK ON RIGHT ARM (-X)
# ================================================================
m_arms = (AX >= 9.0) & (AX < 19.6) & (Y >= 27.6) & (Y < 33.4) & (AZ < 3.1) & ~((np.abs(Y - 30.5) > 2.2) & (AZ > 2.3))
p_ar = newid()
put(m_arms, WD, p=p_ar, l=3)
put(m_arms & (Y >= 31.8), WD_L, p=p_ar, l=3)
put(m_arms & (np.abs(Y - 30.5) < 0.45), WD_D, p=p_ar, l=3)

# Navy Blue Cuffs with Chunky Gold Studs on BOTH arms (|X| in [11.8..17.2])
m_cuff = (AX >= 11.8) & (AX < 17.2) & (Y >= 26.6) & (Y < 34.4) & (AZ < 4.1) & ~((np.abs(Y - 30.5) > 3.3) & (AZ > 3.3))
p_cf = newid()
put(m_cuff, NVY_L, p=p_cf, l=4); keep[m_cuff] = True
put(m_cuff & (Y < 28.2), NVY_D, p=p_cf, l=4)
m_cstud = (AX >= 13.0) & (AX < 16.0) & (
    ((np.abs(Y - 30.5) < 1.7) & (AZ >= 3.5) & (AZ < 4.9)) |
    ((AZ < 1.7) & ((Y >= 33.8) & (Y < 35.2) | (Y >= 25.8) & (Y < 27.2)))
)
put(m_cstud, GLD_L, p=p_cf, l=5); keep[m_cstud] = True
put(m_cstud & (Y < 29.0), GLD, p=p_cf, l=5)

# Chunkier, Tighter Question-Mark Pirate Hook on RIGHT arm (-X side, curving directly up from outer cuff!)
hook_pts = [(-17.4, 33.0, 0.0), (-18.6, 36.2, 0.0), (-21.8, 39.2, 0.0), (-21.6, 43.0, 0.0), (-18.2, 44.2, 0.0), (-15.4, 41.6, 0.0), (-16.2, 39.4, 0.0)]
m_hook = np.zeros(n, bool)
for i, (a, b) in enumerate(zip(hook_pts, hook_pts[1:])):
    r0 = 1.65 if i < 4 else 1.45
    r1 = 1.55 if i < 4 else (1.3 if i == 4 else 1.0)
    m_hook |= sd_cap(a, b, r0, r1, xs=X) < 0
p_hk = newid()
put(m_hook, CRM, p=p_hk, l=5); keep[m_hook] = True
put(m_hook & ((Y < 36.8) | (Z > 0.7)), WD_L, p=p_hk, l=5)

# ================================================================
# 4. TEAL PIRATE NECKERCHIEF / SCARF (Y = 29.2..37.8)
# ================================================================
m_scarf_ring = (Y >= 34.8) & (Y < 37.8) & (AX < 8.4) & (AZ < 6.2) & ~((AX > 7.2) & (AZ > 5.0))
# Front-left (+X) hanging scarf knot & draping diagonal tail over left shoulder/chest corner
m_scarf_knot = (X >= 4.4) & (X < 10.2) & (Y >= 32.8) & (Y < 37.6) & (Z >= -7.4) & (Z < -3.2)
m_scarf_tail_f = (X >= 5.8) & (X < 10.0) & (Y >= 29.6) & (Y < 34.2) & (Z >= -6.8) & (Z < -3.8) & ((X - 5.6) > (33.0 - Y) * 0.45)
# Back triangular hanging neckerchief flap (matches Back view!)
bk_halfw = np.clip((Y - 29.4) * 0.78, 0.0, 6.2)
m_scarf_back = (Y >= 29.4) & (Y < 36.2) & (AX < bk_halfw) & (Z >= 4.8) & (Z < 7.6)
m_scarf = m_scarf_ring | m_scarf_knot | m_scarf_tail_f | m_scarf_back
p_sc = newid()
put(m_scarf, TEL, p=p_sc, l=5); keep[m_scarf] = True
put(m_scarf & ((Y >= 36.2) | (Z < -6.0) | (Z > 6.4)), TEL_L, p=p_sc, l=5)

# ================================================================
# 5. WOODEN HEAD + BUCK TEETH + CRISP EYEPATCH + GLOWING GREEN EYE + ORANGE BANDANA (Y = 37.6..48.4)
# ================================================================
m_head = (Y >= 37.6) & (Y < 47.6) & (AX < 6.8) & (AZ < 5.6) & ~((AX > 6.0) & (AZ > 4.8))
p_hd = newid()
put(m_head, WD, p=p_hd, l=4)
put(m_head & (Z < -4.2), WD_L, p=p_hd, l=4)
put(m_head & ((np.abs(Y - 40.6) < 0.45) | (np.abs(Y - 44.0) < 0.45) | ((np.abs(X) < 0.45) & (Y < 40.6))), WD_D, p=p_hd, l=4)

# Two Chunky White Peg/Buck Teeth on Lower Face (Z in [-6.2..-4.8])
m_teeth = (Y >= 38.0) & (Y < 40.2) & (Z >= -6.2) & (Z < -4.8) & (((X >= -3.8) & (X < -1.8)) | ((X >= 1.8) & (X < 3.8)))
put(m_teeth, WHT, p=p_hd, l=6); keep[m_teeth] = True

# Crisp Black Eyepatch over Dummy's RIGHT Eye (-X) + Clean Diagonal Strap (leaving warm wood gap around nose bridge!)
m_epatch = (X >= -5.6) & (X < -1.0) & (Y >= 40.6) & (Y < 44.6) & (Z >= -6.6) & (Z < -4.8) & ~((X < -4.6) & (Y < 41.4)) & ~((X > -1.8) & (Y < 41.4))
m_estrap = (Z >= -6.2) & (Z < -4.8) & (Y >= 39.2) & (Y < 45.6) & (X >= -6.8) & (X < 3.0) & (np.abs((Y - 42.6) - 0.48 * (X + 2.8)) < 0.65)
put(m_epatch | m_estrap, BLK, st=False, p=p_hd, l=6); keep[m_epatch | m_estrap] = True

# Bright Glowing Neon-Green Angry Eye on Dummy's LEFT (+X) with thin black outline & warm wood brow!
m_esock = (X >= 1.0) & (X < 5.4) & (Y >= 41.0) & (Y < 44.4) & (Z >= -6.0) & (Z < -4.4)
put(m_esock, BLK, st=False, p=p_hd, l=5); keep[m_esock] = True
m_geye = (X >= 1.6) & (X < 4.9) & (Y >= 41.4) & (Y < 43.6) & (Z >= -6.2) & (Z < -4.8) & ~((X < 2.4) & (Y > 42.8))
put(m_geye, GLOW[3], k=3, st=False, p=newid(), l=7)
# Slanted Angry Wooden Brow Ridge overhanging top of green eye
m_ebrow = (X >= 0.8) & (X < 5.8) & (Y >= 43.4) & (Y < 45.0) & (Z >= -6.4) & (Z < -4.6) & (Y >= 43.2 + (X - 1.2) * 0.22)
put(m_ebrow, WD_L, p=p_hd, l=6); keep[m_ebrow] = True

# Thick Red-Orange Pirate Bandana around Forehead & Back + 2 Crisp Fluttering Ribbon Tails on +X / Back
m_band = (Y >= 44.8) & (Y < 48.6) & (AX < 7.4) & (AZ < 6.4) & ~((AX > 6.4) & (AZ > 5.4))
m_bt1 = sd_cap((6.6, 46.2, 1.4), (13.6, 44.4, 4.4), 1.45, 0.95, xs=X) < 0
m_bt2 = sd_cap((6.4, 45.0, 0.6), (11.6, 39.8, 3.0), 1.45, 0.9, xs=X) < 0
m_band_all = m_band | m_bt1 | m_bt2
p_bn = newid()
put(m_band_all, ORG, p=p_bn, l=5); keep[m_band_all] = True

# ================================================================
# 6. NAVY PIRATE TRICORNE HAT + CRISP EDGE-ONLY GOLD BRIM TRIM + CYAN SCALLOP SHELL (Y = 47.8..60.6)
# ================================================================
# Sculpted Navy Tricorne Hat: wide upturned wings (|X| to 14.2), bold tall stepped front crest peak (Y to 60.4),
# and stepped rounded navy crown behind the front crest (matching Side view 1:1!)
hat_front_h = np.where(AX < 5.6, 60.4 - AX * 0.25, np.where(AX < 9.2, 59.0 - (AX - 5.6) * 1.95, 52.0 + (AX - 9.2) * 0.28))
hat_back_h  = np.where(AX < 5.2, 58.6 - AX * 0.30, np.where(AX < 9.0, 57.0 - (AX - 5.2) * 1.65, 50.8 + (AX - 9.0) * 0.25))
# Front upturned crest wall (Z in [-7.6..-3.0])
m_hfront = (Y >= 47.8) & (Y < hat_front_h) & (AX < 14.2) & (Z >= -7.6) & (Z < -2.6) & ~((AX > 10.6) & (Y < 49.4))
# Back upturned brim & crown (Z in [-2.8..7.2])
crn_top = np.where(AX < 7.8, 59.4 - np.maximum(0.0, Z + 2.4) * 0.62 - np.maximum(0.0, AX - 4.0) * 0.9, hat_back_h)
m_hback = (Y >= 48.0) & (Y < np.maximum(hat_back_h, crn_top)) & (AX < 13.6) & (Z >= -2.8) & (Z < 7.2) & ~(
    (AX >= 8.2) & (Z > 4.2)
) & ~((AX >= 9.4) & (Y < 49.4))
m_hat = m_hfront | m_hback
p_ht = newid()
put(m_hat, NVY_L, p=p_ht, l=5); keep[m_hat] = True
put(m_hat & ((Y < 50.2) | ((Z >= 4.2) & (Y < 52.4))), NVY_D, p=p_ht, l=5)

# CRISP EDGE-ONLY Gold Trim Rim! (Only along the front arch contour, side wingtips, and lower side brim — leaving the Navy crown cleanly NAVY in Side & Back views!)
m_hgold_front = m_hfront & ((Y >= hat_front_h - 1.8) | ((AX >= 12.2) & (Y >= 49.2)))
m_hgold_back  = m_hback & (Z >= 4.2) & ((Y >= hat_back_h - 1.8) | ((AX >= 11.4) & (Y >= 49.2)))
m_hgold_side  = m_hback & (AX >= 11.8) & (Y >= 49.0) & (Y < 52.8)
m_hat_gold = m_hgold_front | m_hgold_back | m_hgold_side
put(m_hat_gold, GLD_L, p=p_ht, l=6); keep[m_hat_gold] = True
put(m_hat_gold & (Y < 51.6), GLD, p=p_ht, l=6)

# Crisp Ribbed Cyan-Teal Scallop Shell Emblem centered on front hat peak (X=0, Y in [51.0..57.2], Z in [-9.2..-6.4])
sh_dy = Y - 51.0
sh_w = np.interp(sh_dy, [0.0, 1.4, 4.0, 6.2], [1.6, 3.6, 3.9, 2.2])
m_shell = (sh_dy >= 0.0) & (sh_dy < 6.2) & (AX < sh_w) & (Z >= -9.2) & (Z < -6.4)
p_sh = newid()
put(m_shell, TEL_L, p=p_sh, l=7); keep[m_shell] = True
# Sharp dark-teal radial grooves so scallop shell fan ribs pop vividly!
sh_ang = np.arctan2(X, np.maximum(sh_dy + 0.5, 0.2))
put(m_shell & (np.abs(np.sin(sh_ang * 6.0)) < 0.30) & (Z < -7.8) & (sh_dy >= 1.0), TEL, p=p_sh, l=7)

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
    BAS_L, BAS, BLK,
    WD_L, WD, WD_D,
    GLD_L, GLD,
    NVY_L, NVY_D,
    TEL_L, TEL,
    ORG, RED, CRM, WHT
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

    cen = (0, 30, 0); D = 112
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', 90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=70)
    for nm, a in (('rest_34', (cen, D, -34, 14)), ('rest_front', (cen, D, 0, 6)), ('rest_side', (cen, D, 90, 6)), ('rest_back', (cen, D, 180, 6)),
                  ('head34', ((0, 48, -2), 40, -22, 10))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

RIG = [
    ('root', None, (0, 0, 0), (0, 9, 0)),
    ('post', 'root', (0, 9, 0), (0, 19, 0)),
    ('torso', 'post', (0, 19, 0), (0, 36, 0)),
    ('head', 'torso', (0, 36, 0), (0, 60, 0)),
    ('armL', 'torso', (9, 30, 0), (19, 30, 0)),
    ('armR', 'torso', (-9, 30, 0), (-21, 38, 0)),
]
OVR = [
    (solid & (Y < 9.0), 'root'),
    (solid & (Y >= 9.0) & (Y < 19.0) & (AX < 5.2), 'post'),
    (solid & (Y >= 18.8) & (Y < 37.8) & (AX <= 10.2) & ~m_hook, 'torso'),
    (solid & (Y >= 37.6) & ~m_hook, 'head'),
    (solid & (X > 10.0) & (Y >= 25.0) & (Y < 36.0), 'armL'),
    (solid & ((X < -10.0) & (Y >= 25.0) & (Y < 36.0) | m_hook), 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (5, 0, -3), 'head': (6, 0, 4)},
                 render='render' in argv)
print('BL_OK')
