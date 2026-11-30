# Shark Captain Dummy - Ocean World Training Dummy (stud-voxel brick pipeline, Round 2 1:1 refinement).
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

# Grid bounds: X in [-25, 25], Y in [0, 64], Z in [-19, 19]
lo = np.array((-25.0, -0.5, -19.0)); hi = np.array((25.0, 63.5, 19.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours + 2 emissive glow colours)
BAS_L, BAS        = hx('726a87'), hx('433e57')                      # Pedestal top deck/collar & slate body
BLK               = hx('141729')                                    # Eye sockets, gill slits & pedestal dark recess
WD_L, WD          = hx('b86b35'), hx('7d421a')                      # Wooden post
GLD_L, GLD        = hx('ffe047'), hx('e09619')                      # Gold epaulets, hat trim, hook emblem, coat trim & buttons
CT_L, CT_D        = hx('1c3f96'), hx('10245e')                      # Royal navy captain coat & pirate hat
SHK_L, SHK, SHK_D = hx('45bbf7'), hx('2684d9'), hx('1a5ba3')        # Cyan-blue fins, ocean-blue shark head/arms & shadow
BEL               = hx('bce8fc')                                    # Pale ice-blue shark snout underside & jaw
RED_L, RED_D      = hx('e32929'), hx('731018')                      # Crimson admiral collar/hatband/target & dark open mouth
WHT               = hx('f7f5f0')                                    # Sharp white shark teeth & bullseye ring
GLOW = {2: hx('38fff2'), 3: hx('ffeb38')}                           # 2: cyan base glow strips; 3: glowing angry yellow shark eyes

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
# 1. SHARED OCEAN TECH-STONE PEDESTAL BASE + WOODEN POST & RIVETED COLLAR (Y = 0..22.0)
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
# 2. ROYAL NAVY ADMIRAL COAT + GOLD TRIM & BUTTONS + HIGH RED COLLAR + BIG BULLSEYE + SHARK TAIL
# ================================================================
ct_w = 11.4 - np.clip((Y - 21.0) * 0.14, 0, 1.6)
ct_z = 7.0 - np.clip((Y - 21.0) * 0.08, 0, 1.0)
ct_bot = np.where((AX < 4.6) & (Z < 0.0), 23.4, np.where((AX < 4.0) & (Z >= 0.0), 24.0, 20.6))
m_coat = (Y >= ct_bot) & (Y < 38.2) & (AX < ct_w) & (AZ < ct_z) & ~((AX > ct_w - 1.4) & (AZ > ct_z - 1.4))
p_ct = newid()
put(m_coat, CT_L, p=p_ct, l=3); keep[m_coat] = True
put(m_coat & (Y < ct_bot + 2.4), CT_D, p=p_ct, l=3)
put(m_coat & (Z >= ct_z - 1.0) & (AX < 0.55), CT_D, p=p_ct, l=3)

# Crisp Golden Bottom Coat Hem Piping
m_ct_trim = m_coat & (
    (Y < ct_bot + 1.5) |
    ((AX >= 4.4) & (AX < 5.6) & (Y < 24.8) & (Z < -3.0)) |
    ((AX >= 3.8) & (AX < 5.0) & (Y < 25.2) & (Z >= 3.0))
)
put(m_ct_trim, GLD_L, p=p_ct, l=5); keep[m_ct_trim] = True

# 4 Crisp Gold Square Coat Buttons cleanly separated outside the big target!
m_btn = (Z >= -7.8) & (Z < -6.0) & (AX >= 7.2) & (AX < 9.2) & (
    ((Y >= 26.8) & (Y < 28.8)) | ((Y >= 30.8) & (Y < 32.8))
)
put(m_btn, GLD_L, p=p_ct, l=6); keep[m_btn] = True

# BIGGER BOLD Circular Gold-Framed Red-White-Red Bullseye Target on Chest (X=0, Y=29.8, radius 6.7!)
r_tgt = np.sqrt(X ** 2 + (Y - 29.8) ** 2)
m_tgt = (r_tgt < 6.7) & (Z >= -9.0) & (Z < -6.2)
p_tg = newid()
put(m_tgt, GLD_L, p=p_tg, l=6); keep[m_tgt] = True
put(m_tgt & (r_tgt >= 3.8) & (r_tgt < 5.5), RED_L, p=p_tg, l=6)
put(m_tgt & (r_tgt >= 2.0) & (r_tgt < 3.8), WHT, p=p_tg, l=6)
put(m_tgt & (r_tgt < 2.0), RED_L, p=p_tg, l=6)

# DRAMATIC HIGH TALL CRIMSON-RED UPTURNED ADMIRAL COLLAR wrapping high around back & sides of Shark Neck!
col_r = 7.4 + np.clip((Y - 34.4) * 0.50, 0, 4.4)
m_collar = (Y >= 34.4) & (Y < 43.2) & (
    ((AX / col_r) ** 2 + ((Z - 0.6) / (col_r * 0.86)) ** 2 < 1.0) &
    ((AX / (col_r - 2.3)) ** 2 + ((Z - 0.6) / ((col_r - 2.3) * 0.86)) ** 2 >= 1.0)
) & ~((Z < -4.2) & (AX < 5.4))
# Bold crimson front lapels curving down into the chest behind the target
m_lapel = (Z >= -7.8) & (Z < -4.0) & (Y >= 33.4) & (Y < 41.2) & (AX >= 4.4 + (Y - 33.4) * 0.45) & (AX < 7.2 + (Y - 33.4) * 0.45)
m_col_all = m_collar | m_lapel
p_cl = newid()
put(m_col_all, RED_L, p=p_cl, l=5); keep[m_col_all] = True
put(m_col_all & (Y >= 41.8), GLD_L, p=p_cl, l=6)

# Sleek Diagonal Forked Cyan-Blue Shark Tail Fin emerging cleanly from Back Coat Notch (Z in [5.5..16.2])
m_tstalk = sd_cap((0.0, 21.8, 5.2), (0.0, 20.6, 11.4), 2.1, 1.4, xs=X) < 0
# Sleek crisp V-forked tail blades
m_tlobe_u = sd_cap((0.0, 20.8, 10.6), (0.0, 25.0, 16.4), 1.5, 0.65, xs=X) < 0
m_tlobe_d = sd_cap((0.0, 20.4, 10.6), (0.0, 15.8, 14.8), 1.5, 0.65, xs=X) < 0
# Subtle flaring V-flukes visible in Back view
m_tfluke = (sd_cap((0.0, 20.6, 10.8), (4.4, 17.6, 14.2), 1.35, 0.65) < 0)
m_tail = m_tstalk | m_tlobe_u | m_tlobe_d | m_tfluke
p_tl = newid()
put(m_tail, SHK_L, p=p_tl, l=4); keep[m_tail] = True
put(m_tail & (Y < 19.2), SHK, p=p_tl, l=4)

# ================================================================
# 3. STUBBY ARMS + GIANT SOLID-GOLD FRINGED EPAULETS + TALL SHARK SHOULDER FINS
# ================================================================
m_arm = sd_cap((10.4, 31.4, 0.0), (16.4, 24.4, 0.0), 3.6, 3.2) < 0
p_ar = newid()
put(m_arm, CT_L, p=p_ar, l=4); keep[m_arm] = True
arm_t = (AX - 10.4) * 0.65 - (Y - 31.4) * 0.75
put(m_arm & (arm_t >= 5.6) & (arm_t < 7.4), GLD_L, p=p_ar, l=5)
put(m_arm & (arm_t >= 7.4), SHK, p=p_ar, l=4)

# Giant Pure Golden Fringed Admiral Epaulets (NO blue stripe cutting through! Clean gold cap + ridged tassels!)
ep_y0 = 30.2 + np.where(AX < 12.0, 2.2, 0.0)
ep_y1 = 37.6 - np.clip((AX - 13.4) * 0.35, 0, 2.2)
m_ep = (AX >= 9.0) & (AX < 19.6) & (Y >= ep_y0) & (Y < ep_y1) & (AZ < 5.6) & ~((AX > 18.0) & (AZ > 4.4))
p_ep = newid()
put(m_ep, GLD_L, p=p_ep, l=6); keep[m_ep] = True
ep_ridge = ((np.floor((AX + AZ * 0.3) / 1.5) % 2) == 0)
put(m_ep & (Y < 34.8) & ep_ridge, GLD, p=p_ep, l=6)
put(m_ep & (Y >= 34.4) & (Y < 35.4) & (Z < -4.2), GLD, p=p_ep, l=6)

# Tall Crisp Pointed Cyan-Blue Shark Pectoral/Shoulder Fins poking upward behind epaulets!
m_sfin = (
    (sd_cap((11.0, 36.2, 0.4), (17.2, 43.2, 1.4), 2.0, 0.65) < 0) |
    (sd_cap((12.4, 36.0, 0.4), (15.4, 40.4, 1.0), 1.9, 1.0) < 0)
)
p_sf = newid()
put(m_sfin, SHK_L, p=p_sf, l=5); keep[m_sfin] = True
put(m_sfin & (Z > 1.4), SHK, p=p_sf, l=5)

# ================================================================
# 4. PROJECTING WEDGE SHARK SNOUT + OPEN TOOTHY JAW + BLAZING YELLOW EYES + NAVY PIRATE HAT & BIG DORSAL FIN
# ================================================================
m_hmain = (Y >= 37.2) & (Y < 48.0) & (AX < 6.8) & (Z >= -7.8) & (Z < 6.4) & ~((AX > 5.8) & (Z > 5.2))
# DRAMATIC FORWARD-PROJECTING WEDGE SHARK SNOUT (narrower center ridge so glowing yellow eyes blaze on BOTH sides in Front view!)
sn_w = np.interp(Z, [-16.2, -12.2, -8.0], [3.0, 4.4, 5.4])
sn_y0 = np.interp(Z, [-16.2, -12.0, -7.6], [43.6, 42.6, 42.4])
sn_y1 = np.interp(Z, [-16.2, -11.4, -7.6], [45.0, 45.4, 46.2])
m_snout = (Z >= -16.2) & (Z < -6.8) & (Y >= sn_y0) & (Y < sn_y1) & (AX < sn_w)
# Pale ice-blue lower jaw cleanly recessed UNDER the projecting snout (Z in [-11.4..-5.0], Y in [36.8..39.0])
m_ljaw = (Z >= -11.4) & (Z < -5.2) & (Y >= 36.8) & (Y < 39.0) & (AX < 6.0) & ~((Z < -9.8) & (AX > 4.6))
m_head_all = m_hmain | m_snout | m_ljaw
p_hd = newid()
put(m_head_all, SHK, p=p_hd, l=5); keep[m_head_all] = True
put(m_head_all & ((Y >= 45.4) | ((Z < -11.2) & (Y >= 44.0))), SHK_L, p=p_hd, l=5)
put(m_head_all & (((Y < 39.2) & (Z < -4.2)) | ((Z < -11.2) & (Y < 44.0))), BEL, p=p_hd, l=5)
# 3 Dark Vertical Gill Slits on both shark cheeks!
m_gills = m_hmain & (AX >= 5.6) & (Y >= 40.6) & (Y < 44.6) & (
    (np.abs(Z + 4.4) < 0.45) | (np.abs(Z + 2.4) < 0.45) | (np.abs(Z + 0.4) < 0.45)
)
put(m_gills, BLK, p=p_hd, l=6)

# Wide-Open Deep Dark Crimson Shark Mouth Cavity + TALL CHUNKY White Upper & Lower Teeth!
m_mcav = (Y >= 38.6) & (Y < 43.2) & (AX < 5.2) & (Z >= -11.2) & (Z < -5.2)
put(m_mcav, RED_D, st=False, p=p_hd, l=6); keep[m_mcav] = True
kind[(Y >= 38.8) & (Y < 42.6) & (AX < 5.0) & (Z >= -11.4) & (Z < -8.2)] = 0
m_uteeth = (Z >= -11.4) & (Z < -9.2) & (Y >= 40.4) & (Y < 43.0) & (
    (AX < 1.1) | ((AX >= 2.8) & (AX < 4.7))
)
m_lteeth = (Z >= -11.0) & (Z < -9.0) & (Y >= 38.6) & (Y < 40.5) & (
    (AX >= 1.2) & (AX < 3.1)
)
put(m_uteeth | m_lteeth, WHT, p=p_hd, l=7); keep[m_uteeth | m_lteeth] = True

# BLAZING ANGRY SLANTED GLOWING YELLOW SHARK EYES protruding cleanly ABOVE & BESIDE the snout (Front, 3/4, AND Side views!)
m_esock = (Y >= 44.2) & (Y < 47.0) & (AX >= 2.4) & (AX < 7.2) & (Z >= -12.6) & (Z < -6.6)
put(m_esock, BLK, st=False, p=p_hd, l=6); keep[m_esock] = True
m_eyes = (Y >= 44.6) & (Y < 46.4) & (AX >= 2.8) & (AX < 7.0) & (Z >= -12.8) & (Z < -7.2) & ~((AX < 3.6) & (Y > 45.6))
put(m_eyes, GLOW[3], k=3, st=False, p=newid(), l=8)
# Sharp overhanging blue brow ridge
m_brow = (Y >= 46.4) & (Y < 47.6) & (AX >= 1.6) & (AX < 7.4) & (Z >= -13.0) & (Z < -6.2)
put(m_brow, SHK_L, p=p_hd, l=7); keep[m_brow] = True

# Crimson Red Hatband (Y in [47.4..49.6])
m_hband = (Y >= 47.4) & (Y < 49.6) & (AX < 7.8) & (Z >= -8.8) & (Z < 7.0) & ~((AX > 6.8) & (Z > 6.0))
p_ht = newid()
put(m_hband, RED_L, p=p_ht, l=6); keep[m_hband] = True

# ROYAL NAVY PIRATE ADMIRAL HAT + CRISP EDGE-ONLY GOLD RIM TRIM + GOLDEN HOOK EMBLEM (Y in [49.4..60.4])
hat_front_h = np.where(AX < 5.4, 60.2 - AX * 0.30, np.where(AX < 9.0, 58.6 - (AX - 5.4) * 1.85, 52.0 + (AX - 9.0) * 0.25))
hat_back_h  = np.where(AX < 5.0, 58.6 - AX * 0.30, np.where(AX < 8.8, 57.0 - (AX - 5.0) * 1.60, 51.2 + (AX - 8.8) * 0.22))
m_hfront = (Y >= 49.4) & (Y < hat_front_h) & (AX < 13.6) & (Z >= -9.0) & (Z < -3.0) & ~((AX > 10.0) & (Y < 50.8))
crn_top = np.where(AX < 7.8, 59.0 - np.maximum(0.0, Z + 2.6) * 0.58 - np.maximum(0.0, AX - 4.0) * 0.85, hat_back_h)
m_hback = (Y >= 49.4) & (Y < np.maximum(hat_back_h, crn_top)) & (AX < 13.0) & (Z >= -3.2) & (Z < 7.4) & ~((AX >= 8.4) & (Z > 4.4)) & ~((AX >= 9.6) & (Y < 50.8))
m_hat = m_hfront | m_hback
put(m_hat, CT_L, p=p_ht, l=6); keep[m_hat] = True
put(m_hat & (Y < 51.2), CT_D, p=p_ht, l=6)
# EDGE-ONLY Golden Hat Brim Trim (thin crisp front & back edge rim only, keeping hat body RICH ROYAL NAVY in Side & Back views!)
m_hgold_front = m_hfront & (Z < -6.4) & ((Y >= hat_front_h - 1.8) | ((AX >= 11.6) & (Y >= 50.6)))
m_hgold_back  = m_hback & (Z >= 4.8) & ((Y >= hat_back_h - 1.8) | ((AX >= 11.0) & (Y >= 50.6)))
m_hgold_side  = m_hback & (AX >= 11.4) & (Y >= 50.4) & (Y < 53.0)
m_hat_gld = m_hgold_front | m_hgold_back | m_hgold_side
put(m_hat_gld, GLD_L, p=p_ht, l=7); keep[m_hat_gld] = True
put(m_hat_gld & (Y < 52.2), GLD, p=p_ht, l=7)

# Crisp Golden Pirate Hook Emblem centered on Navy Front Peak (cleanly separated from gold rim!)
eh_pts = [(0.4, 57.0, -9.4), (0.4, 53.0, -9.4), (-1.4, 51.4, -9.4), (-2.4, 52.8, -9.4), (-1.6, 54.0, -9.4)]
m_ehook = np.zeros(n, bool)
for a, b in zip(eh_pts, eh_pts[1:]):
    m_ehook |= sd_cap(a, b, 0.78, 0.78, xs=X) < 0
m_ehook |= (np.abs(X - 0.4) < 1.2) & (Y >= 56.2) & (Y < 57.6) & (Z >= -10.0) & (Z < -8.0)
put(m_ehook, GLD_L, p=p_ht, l=8); keep[m_ehook] = True

# BIG BOLD Pointed Cyan-Blue Shark Dorsal Fin slicing dramatically UP & BACK through the Captain Hat!
df_z0 = np.interp(Y, [52.0, 57.5, 62.6], [-2.8, 2.2, 8.8])
df_z1 = np.interp(Y, [52.0, 58.0, 62.6], [8.8, 10.6, 10.2])
m_dfin = (Y >= 52.0) & (Y < 62.6) & (Z >= df_z0) & (Z < df_z1) & (AX < np.interp(Y, [52.0, 59.0, 62.6], [2.4, 1.5, 0.85]))
put(m_dfin, SHK_L, p=p_hd, l=8); keep[m_dfin] = True
put(m_dfin & (Z >= df_z1 - 1.6), SHK, p=p_hd, l=8)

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

    cen = (0, 31, 0); D = 114
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', 90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=74)
    for nm, a in (('rest_34', (cen, D, -34, 14)), ('rest_front', (cen, D, 0, 6)), ('rest_side', (cen, D, 90, 6)), ('rest_back', (cen, D, 180, 6)),
                  ('head34', ((0, 47, -5), 42, -24, 10))):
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
    ('head', 'torso', (0, 38, 0), (0, 61, 0)),
    ('armL', 'torso', (11, 32, 0), (17, 24, 0)),
    ('armR', 'torso', (-11, 32, 0), (-17, 24, 0)),
]
OVR = [
    (solid & (Y < 9.0), 'root'),
    (solid & (Y >= 9.0) & (Y < 20.6) & (AX < 5.2) & ~m_tail, 'post'),
    (solid & (m_coat | m_tgt | m_col_all | m_tail | m_btn), 'torso'),
    (solid & (Y >= 37.0) & ~(m_col_all | m_ep | m_sfin | m_arm), 'head'),
    (solid & (X > 8.8) & (m_ep | m_arm | m_sfin), 'armL'),
    (solid & (X < -8.8) & (m_ep | m_arm | m_sfin), 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (5, 0, -3), 'head': (6, 0, 4)},
                 render='render' in argv)
print('BL_OK')
