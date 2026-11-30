# Shark Captain Dummy - Ocean World Training Dummy (stud-voxel brick pipeline).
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
ID = 'SharkCaptainDummy'
STUD_PNG = os.path.join(SKILL, 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-24, 24], Y in [0, 62], Z in [-17, 17]
lo = np.array((-24.0, -0.5, -17.0)); hi = np.array((24.0, 61.5, 17.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours + 2 emissive glow colours)
BAS_L, BAS        = hx('726a87'), hx('433e57')                      # Pedestal top deck/collar & slate body
BLK               = hx('16192b')                                    # Eye sockets, gill slits & pedestal dark recess
WD_L, WD          = hx('b86b35'), hx('7d421a')                      # Wooden post
GLD_L, GLD        = hx('ffe047'), hx('e09619')                      # Gold epaulets, hat trim, hook emblem, coat trim & buttons
CT_L, CT_D        = hx('1e4299'), hx('122866')                      # Royal navy captain coat & pirate hat
SHK_L, SHK, SHK_D = hx('45b8f7'), hx('2682d6'), hx('1c5ba3')        # Cyan-blue fins, ocean-blue shark head/arms & shadow
BEL               = hx('bce6fc')                                    # Pale ice-blue shark snout underside & jaw
RED_L, RED_D      = hx('e02828'), hx('78121a')                      # Crimson admiral collar/hatband/target & dark open mouth
WHT               = hx('f7f5f0')                                    # Sharp white shark teeth & bullseye ring
GLOW = {2: hx('38fff2'), 3: hx('ffe838')}                           # 2: cyan base glow strips; 3: glowing angry yellow shark eyes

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

m_post = (Y >= 8.8) & (Y < 22.0) & (AX < 3.6) & (AZ < 3.6) & ~((AX > 2.8) & (AZ > 2.8))
p_pst = newid()
put(m_post, WD_L, p=p_pst, l=2)
put(m_post & ((np.abs(AX - 1.5) < 0.45) | (np.abs(AZ - 1.5) < 0.45)), WD, p=p_pst, l=2)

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
# 2. ROYAL NAVY ADMIRAL COAT + GOLD TRIM & BUTTONS + RED COLLAR + BULLSEYE + SHARK TAIL (Y = 17.5..41.5)
# ================================================================
# Flared Admiral Captain Coat with notched lower hem in center front & back
ct_w = 10.6 - np.clip((Y - 21.0) * 0.14, 0, 1.6)
ct_z = 6.8 - np.clip((Y - 21.0) * 0.08, 0, 1.0)
ct_bot = np.where((AX < 4.4) & (Z < 0.0), 23.2, np.where((AX < 3.8) & (Z >= 0.0), 23.6, 20.6))
m_coat = (Y >= ct_bot) & (Y < 37.8) & (AX < ct_w) & (AZ < ct_z) & ~((AX > ct_w - 1.4) & (AZ > ct_z - 1.4))
p_ct = newid()
put(m_coat, CT_L, p=p_ct, l=3); keep[m_coat] = True
put(m_coat & (Y < ct_bot + 2.4), CT_D, p=p_ct, l=3)
# Center back seam line
put(m_coat & (Z >= ct_z - 1.0) & (AX < 0.55), CT_D, p=p_ct, l=3)

# Crisp Golden Bottom Coat Trim Piping (follows notched hem on front, sides, and back!)
m_ct_trim = m_coat & (
    (Y < ct_bot + 1.5) |
    ((AX >= 4.2) & (AX < 5.4) & (Y < 24.4) & (Z < -3.0)) |
    ((AX >= 3.6) & (AX < 4.8) & (Y < 24.6) & (Z >= 3.0)) |
    ((Y >= 35.8) & (Z < -4.2))
)
put(m_ct_trim, GLD_L, p=p_ct, l=5); keep[m_ct_trim] = True

# 4 Gold Square Coat Buttons flanking the Chest Target (2 pairs on left & right!)
m_btn = (Z >= -7.6) & (Z < -5.8) & (AX >= 5.8) & (AX < 7.8) & (
    ((Y >= 26.8) & (Y < 28.8)) | ((Y >= 30.8) & (Y < 32.8))
)
put(m_btn, GLD_L, p=p_ct, l=6); keep[m_btn] = True

# Circular Gold-Framed Red-White-Red Bullseye Target on Chest (X=0, Y=29.6, Z in [-8.6..-6.2])
r_tgt = np.sqrt(X ** 2 + (Y - 29.6) ** 2)
m_tgt = (r_tgt < 5.8) & (Z >= -8.6) & (Z < -6.2)
p_tg = newid()
put(m_tgt, GLD_L, p=p_tg, l=6); keep[m_tgt] = True
put(m_tgt & (r_tgt >= 3.3) & (r_tgt < 4.7), RED_L, p=p_tg, l=6)
put(m_tgt & (r_tgt >= 1.7) & (r_tgt < 3.3), WHT, p=p_tg, l=6)
put(m_tgt & (r_tgt < 1.7), RED_L, p=p_tg, l=6)

# High Sweeping Crimson-Red Upturned Admiral Collar wrapping around Back & Sides of Shark Neck (Y = 34.4..41.6)
col_r = 7.4 + np.clip((Y - 34.4) * 0.55, 0, 3.6)
m_collar = (Y >= 34.4) & (Y < 41.6) & (
    ((AX / col_r) ** 2 + ((Z - 0.8) / (col_r * 0.82)) ** 2 < 1.0) &
    ((AX / (col_r - 2.0)) ** 2 + ((Z - 0.8) / ((col_r - 2.0) * 0.82)) ** 2 >= 1.0)
) & ~((Z < -4.2) & (AX < 5.2))
# Red lapels angling down the front sides toward chest
m_lapel = (Z >= -7.4) & (Z < -4.0) & (Y >= 32.8) & (Y < 39.2) & (AX >= 4.2 + (Y - 32.8) * 0.45) & (AX < 6.8 + (Y - 32.8) * 0.45)
m_col_all = m_collar | m_lapel
p_cl = newid()
put(m_col_all, RED_L, p=p_cl, l=5); keep[m_col_all] = True
put(m_col_all & (Y >= 40.4), GLD_L, p=p_cl, l=6)

# Forked Cyan-Blue Shark Tail Fin poking out beneath Back Coat Notch (Z in [5.5..14.6], Y in [16.5..25.0])
m_tstalk = sd_cap((0.0, 21.8, 5.2), (0.0, 21.2, 10.6), 2.1, 1.5, xs=X) < 0
# Upper and lower forked tail lobes (spread slightly in X too so the forked V reads cleanly in both Side AND Back views!)
m_tlobe_u = sd_cap((0.0, 21.2, 9.8), (0.0, 24.4, 14.6), 1.4, 0.7, xs=X) < 0
m_tlobe_d = sd_cap((0.0, 20.8, 9.8), (0.0, 16.4, 13.4), 1.4, 0.7, xs=X) < 0
# Subtle flaring fin wings visible from Back view
m_tlobe_bk = (Z >= 9.6) & (Z < 13.8) & (Y >= 17.5) & (Y < 23.2) & (AX < 4.6 - np.abs(Y - 20.0) * 0.45) & (AX > np.where(Y < 19.8, 1.2, 0.0)) & ((Z - 9.6) > AX * 0.5)
m_tail = m_tstalk | m_tlobe_u | m_tlobe_d | m_tlobe_bk
p_tl = newid()
put(m_tail, SHK_L, p=p_tl, l=4); keep[m_tail] = True
put(m_tail & (Y < 19.6), SHK, p=p_tl, l=4)

# ================================================================
# 3. STUBBY ARMS + GIANT GOLDEN FRINGED ADMIRAL EPAULETS + SHARK SHOULDER FINS
# ================================================================
# Stubby royal-blue captain sleeves angling outward & down (|X| in [9.4..17.6], Y in [22.8..32.6])
m_arm = sd_cap((9.6, 31.2, 0.0), (15.4, 24.6, 0.0), 3.4, 3.0) < 0
p_ar = newid()
put(m_arm, CT_L, p=p_ar, l=4); keep[m_arm] = True
# Bright gold cuff stripe + blue shark hand end
arm_t = (AX - 9.6) * 0.65 - (Y - 31.2) * 0.75
put(m_arm & (arm_t >= 5.6) & (arm_t < 7.2), GLD_L, p=p_ar, l=5)
put(m_arm & (arm_t >= 7.2), SHK, p=p_ar, l=4)

# Giant Golden Fringed Admiral Epaulets over both shoulders (|X| in [8.4..18.4], Y in [30.2..37.2], |Z| < 5.6)
ep_y0 = 30.2 + np.where(AX < 11.4, 2.2, 0.0)
ep_y1 = 36.8 - np.clip((AX - 13.0) * 0.35, 0, 2.0)
m_ep = (AX >= 8.4) & (AX < 18.4) & (Y >= ep_y0) & (Y < ep_y1) & (AZ < 5.4) & ~((AX > 17.0) & (AZ > 4.2))
p_ep = newid()
put(m_ep, GLD_L, p=p_ep, l=6); keep[m_ep] = True
# Vertical ridged golden tassel fringes along lower half of epaulets!
ep_ridge = ((np.floor((AX + AZ * 0.4) / 1.5) % 2) == 0)
put(m_ep & (Y < 34.4) & ep_ridge, GLD, p=p_ep, l=6)
put(m_ep & (Y >= 34.2) & (Y < 35.4) & (AX < 16.5), CT_L, p=p_ep, l=6)

# Pointed Cyan-Blue Shark Pectoral/Shoulder Fins poking upward behind epaulets!
m_sfin = (
    (sd_cap((10.4, 35.8, 0.4), (15.8, 41.8, 1.4), 1.7, 0.6) < 0) |
    (sd_cap((11.6, 35.6, 0.4), (14.4, 39.2, 1.0), 1.6, 0.9) < 0)
)
p_sf = newid()
put(m_sfin, SHK_L, p=p_sf, l=5); keep[m_sfin] = True
put(m_sfin & (Z > 1.2), SHK, p=p_sf, l=5)

# ================================================================
# 4. BLOCKY PROJECTING SHARK HEAD + OPEN TOOTHY JAW + YELLOW EYES + PIRATE HAT & DORSAL FIN (Y = 36.5..59.8)
# ================================================================
# Main Shark Head Block & Forward-Projecting Snout (Y in [36.8..47.4])
m_hmain = (Y >= 36.8) & (Y < 47.4) & (AX < 6.4) & (Z >= -7.4) & (Z < 6.2) & ~((AX > 5.4) & (Z > 5.0))
# Projecting upper shark snout thrusting far forward to Z = -13.4!
sn_w = np.interp(Z, [-13.4, -10.0, -6.5], [4.2, 5.6, 6.2])
sn_y0 = np.interp(Z, [-13.4, -10.5, -7.0], [43.2, 42.2, 42.0])
m_snout = (Z >= -13.4) & (Z < -6.4) & (Y >= sn_y0) & (Y < 46.6) & (AX < sn_w)
# Pale ice-blue lower jaw jutting forward under the open mouth (Z in [-10.8..-5.0], Y in [36.8..39.4])
m_ljaw = (Z >= -10.8) & (Z < -5.2) & (Y >= 36.8) & (Y < 39.2) & (AX < 5.6) & ~((Z < -9.4) & (AX > 4.4))
m_head_all = m_hmain | m_snout | m_ljaw
p_hd = newid()
put(m_head_all, SHK, p=p_hd, l=5); keep[m_head_all] = True
put(m_head_all & ((Y >= 45.2) | (Z < -10.4) & (Y >= 43.8)), SHK_L, p=p_hd, l=5)
put(m_head_all & ((Y < 39.6) & (Z < -4.0) | (Z < -10.2) & (Y < 43.8)), BEL, p=p_hd, l=5)
# 3 Dark Vertical Gill Slits on both shark cheeks!
m_gills = m_hmain & (AX >= 5.2) & (Y >= 40.2) & (Y < 44.2) & (
    (np.abs(Z + 4.4) < 0.45) | (np.abs(Z + 2.4) < 0.45) | (np.abs(Z + 0.4) < 0.45)
)
put(m_gills, BLK, p=p_hd, l=6)

# Wide-Open Dark Crimson Shark Mouth Cavity + Chunky White Upper & Lower Teeth!
m_mcav = (Y >= 38.8) & (Y < 42.6) & (AX < 4.6) & (Z >= -10.6) & (Z < -5.2)
put(m_mcav, RED_D, st=False, p=p_hd, l=6); keep[m_mcav] = True
# Carve front of mouth cavity recessed so teeth pop dramatically in 3D!
kind[(Y >= 39.0) & (Y < 42.2) & (AX < 4.4) & (Z >= -10.8) & (Z < -7.6)] = 0
# 3 Chunky White Upper Shark Teeth + 2 Chunky White Lower Teeth
m_uteeth = (Z >= -10.6) & (Z < -8.6) & (Y >= 40.4) & (Y < 42.6) & (
    (AX < 1.1) | ((AX >= 2.6) & (AX < 4.3))
)
m_lteeth = (Z >= -10.2) & (Z < -8.4) & (Y >= 38.6) & (Y < 40.4) & (
    (AX >= 1.2) & (AX < 3.0)
)
put(m_uteeth | m_lteeth, WHT, p=p_hd, l=7); keep[m_uteeth | m_lteeth] = True

# Angry Slanted Glowing Yellow Shark Eyes under Furrowed Brow (|X| in [2.2..5.8], Y in [43.2..45.2], Z in [-9.6..-6.4])
m_esock = (Y >= 43.0) & (Y < 45.6) & (AX >= 1.8) & (AX < 6.4) & (Z >= -9.8) & (Z < -6.2)
put(m_esock, BLK, st=False, p=p_hd, l=6); keep[m_esock] = True
m_eyes = (Y >= 43.4) & (Y < 45.0) & (AX >= 2.2) & (AX < 5.6) & (Z >= -9.8) & (Z < -6.6) & ~((AX < 3.0) & (Y > 44.2))
put(m_eyes, GLOW[3], k=3, st=False, p=newid(), l=8)
# Overhanging blue angry shark brow
m_brow = (Y >= 45.0) & (Y < 46.6) & (AX >= 1.2) & (AX < 6.6) & (Z >= -10.4) & (Z < -6.2)
put(m_brow, SHK_L, p=p_hd, l=7); keep[m_brow] = True

# Crimson Red Hatband (Y in [46.6..48.8])
m_hband = (Y >= 46.6) & (Y < 48.8) & (AX < 7.4) & (Z >= -8.4) & (Z < 6.8) & ~((AX > 6.4) & (Z > 5.8))
p_ht = newid()
put(m_hband, RED_L, p=p_ht, l=6); keep[m_hband] = True

# Navy Pirate Captain Hat with Stepped Gold Rim Trim & Center Golden Hook Emblem (Y in [48.6..58.8])
hat_top = np.where(AX < 5.2, 58.8 - AX * 0.25, np.where(AX < 8.4, 57.5 - (AX - 5.2) * 1.9, 51.6 + (AX - 8.4) * 0.2))
m_hat_brim = (Y >= 48.6) & (Y < hat_top) & (AX < 12.6) & (Z >= -8.6) & (Z < 7.2) & ~((AX > 8.6) & (AZ > 5.4)) & ~((AX > 7.2) & (Y > 54.0))
m_hat_crn = (Y >= 48.8) & (Y < 57.4) & (AX < 7.4) & (Z >= -6.4) & (Z < 6.8) & ((AX / 7.4) ** 2 + ((Y - 48.8) / 8.8) ** 2 < 1.15)
m_hat = m_hat_brim | m_hat_crn
put(m_hat, CT_L, p=p_ht, l=6); keep[m_hat] = True
put(m_hat & (Y < 50.6), CT_D, p=p_ht, l=6)
# Stepped Golden Outer Trim on Hat Arch & Side Wings
m_hat_gld = m_hat & ((Y >= hat_top - 1.8) | ((AX >= 10.6) & (Y >= 49.4)))
put(m_hat_gld, GLD_L, p=p_ht, l=7); keep[m_hat_gld] = True
put(m_hat_gld & (Y < 51.4), GLD, p=p_ht, l=7)

# Golden Pirate Hook Emblem centered on front hat peak (X=0, Y in [50.4..56.4], Z in [-9.6..-7.4])
eh_pts = [(0.0, 56.2, -8.8), (0.0, 52.8, -8.8), (-1.4, 51.2, -8.8), (-2.2, 52.4, -8.8), (-1.4, 53.6, -8.8)]
m_ehook = np.zeros(n, bool)
for a, b in zip(eh_pts, eh_pts[1:]):
    m_ehook |= sd_cap(a, b, 0.72, 0.72, xs=X) < 0
m_ehook |= (AX < 1.2) & (Y >= 55.4) & (Y < 56.8) & (Z >= -9.5) & (Z < -7.6)
put(m_ehook, GLD_L, p=p_ht, l=8); keep[m_ehook] = True

# Iconic Cyan-Blue Shark Dorsal Fin slicing straight UP & BACK through the top of the Captain Hat!
df_z0 = np.interp(Y, [51.0, 56.0, 60.4], [-1.5, 1.0, 5.2])
df_z1 = np.interp(Y, [51.0, 55.5, 60.4], [7.8, 8.6, 7.6])
m_dfin = (Y >= 51.0) & (Y < 60.4) & (Z >= df_z0) & (Z < df_z1) & (AX < np.interp(Y, [51.0, 58.0, 60.4], [1.9, 1.3, 0.8]))
put(m_dfin, SHK_L, p=p_hd, l=8); keep[m_dfin] = True
put(m_dfin & (Z >= df_z1 - 1.4), SHK, p=p_hd, l=8)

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
    GLD_L, GLD, CT_L, CT_D,
    SHK_L, SHK, SHK_D, BEL,
    RED_L, RED_D, WHT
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

    cen = (0, 30, 0); D = 124
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', 90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=74)
    for nm, a in (('rest_34', (cen, D, -34, 14)), ('rest_front', (cen, D, 0, 6)), ('rest_side', (cen, D, 90, 6)), ('rest_back', (cen, D, 180, 6)),
                  ('head34', ((0, 46, -4), 42, -24, 10))):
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
    ('head', 'torso', (0, 38, 0), (0, 59, 0)),
    ('armL', 'torso', (10, 32, 0), (16, 24, 0)),
    ('armR', 'torso', (-10, 32, 0), (-16, 24, 0)),
]
OVR = [
    (solid & (Y < 9.0), 'root'),
    (solid & (Y >= 9.0) & (Y < 20.6) & (AX < 5.2) & ~m_tail, 'post'),
    (solid & (m_coat | m_tgt | m_col_all | m_tail | m_btn), 'torso'),
    (solid & (Y >= 36.8) & ~(m_col_all | m_ep | m_sfin | m_arm), 'head'),
    (solid & (X > 8.4) & (m_ep | m_arm | m_sfin), 'armL'),
    (solid & (X < -8.4) & (m_ep | m_arm | m_sfin), 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (5, 0, -3), 'head': (6, 0, 4)},
                 render='render' in argv)
print('BL_OK')
