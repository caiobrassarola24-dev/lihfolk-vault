# Reef Crab Dummy - Ocean World Training Dummy (stud-voxel brick pipeline).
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
ID = 'ReefCrabDummy'
STUD_PNG = os.path.join(SKILL, 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-30, 30], Y in [0, 62], Z in [-16, 16]
lo = np.array((-30.0, -0.5, -16.0)); hi = np.array((30.0, 61.5, 16.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours + 2 emissive glow colours)
BAS_L, BAS        = hx('726a87'), hx('433e57')                      # Pedestal top deck/collar & slate body
NVY_D, NVY        = hx('161d3d'), hx('223b7a')                      # Dark navy shadows/face & royal navy armor
WD_L, WD          = hx('b86b35'), hx('7d421a')                      # Wooden post
GLD_L             = hx('ffd43d')                                    # Bright gold target frame, clasps, eyestalks, base corners
PRP               = hx('a84de8')                                    # Purple coral branch on dummy's LEFT (+X)
CRB_R, CRB_O      = hx('cf242b'), hx('f25c22')                      # Crimson claw base/target & coral-orange brim/armor trim
CRB_Y             = hx('ffa624')                                    # Bright orange-yellow pincer highlights & warm gold shading
TEL_L, TEL_D      = hx('24cfc0'), hx('128a88')                      # Teal samurai helmet dome, pauldrons & pleated skirt
SHL_L, SHL_D      = hx('f7efe2'), hx('c9baa6')                      # Ivory-white ribbed scallop shells & grooves
PNK               = hx('f24178')                                    # Hot pink coral branch on dummy's RIGHT (-X)
GLOW = {2: hx('38fff2'), 3: hx('fff585')}                           # 2: cyan eyes & base glow strips; 3: yellow-white eyestalk tips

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
put(m_bcorn, CRB_Y, p=p_bc, l=3); keep[m_bcorn] = True
put(m_bcorn & (Y >= 7.0), GLD_L, p=p_bc, l=3)
# Small front-center gold accent clasp on Reef Crab pedestal
m_bclasp = (Y >= 5.4) & (Y < 7.8) & (AX < 1.8) & (Z >= -10.8) & (Z < -8.6)
put(m_bclasp, GLD_L, p=p_bc, l=3); keep[m_bclasp] = True

m_sock = (Y >= 7.4) & (Y < 9.0) & (AX < 4.8) & (AZ < 4.8) & ((AX + AZ) < 8.2)
put(m_sock, BAS, p=newid(), l=2)

m_post = (Y >= 8.8) & (Y < 20.5) & (AX < 3.6) & (AZ < 3.6) & ~((AX > 2.8) & (AZ > 2.8))
p_pst = newid()
put(m_post, WD_L, p=p_pst, l=2)
put(m_post & ((np.abs(AX - 1.5) < 0.45) | (np.abs(AZ - 1.5) < 0.45)), WD, p=p_pst, l=2)

m_pband = (Y >= 11.8) & (Y < 15.0) & (AX < 4.5) & (AZ < 4.5) & ~((AX > 3.7) & (AZ > 3.7))
p_pb = newid()
put(m_pband, BAS_L, p=p_pb, l=3); keep[m_pband] = True
put(m_pband & (Y < 12.7), BAS, p=p_pb, l=3)
m_priv = (Y >= 12.8) & (Y < 14.1) & (
    ((AZ >= 4.1) & (AZ < 5.1) & (np.abs(AX - 2.0) < 0.75)) |
    ((AX >= 4.1) & (AX < 5.1) & (np.abs(AZ - 2.0) < 0.75))
)
put(m_priv, BAS, p=p_pb, l=4); keep[m_priv] = True

# ================================================================
# 2. FLARED TEAL SAMURAI SKIRT + NAVY ARMORED TORSO + GOLD/RED BULLSEYE TARGET (Y = 18.6..39.5)
# ================================================================
# Flared wavy teal battle skirt underneath armor (Y in [18.6..25.6])
sk_w = 10.2 + (25.6 - Y) * 0.32
sk_z = 6.2 + (25.6 - Y) * 0.22
sk_bot = 19.0 + np.where(AX < 3.5, 0.8, 0.0) - 0.8 * ((np.floor(AX / 2.2) % 2) == 0)
m_skirt = (Y >= sk_bot) & (Y < 25.6) & (AX < sk_w) & (AZ < sk_z) & ~((AX > sk_w - 1.8) & (AZ > sk_z - 1.6))
p_sk = newid()
put(m_skirt, TEL_L, p=p_sk, l=3); keep[m_skirt] = True
put(m_skirt & (((np.floor(AX / 2.0) % 2) == 1) | (Y < 20.5)), TEL_D, p=p_sk, l=3)

# Wide Navy Armored Samurai Torso (Y in [22.6..38.8], |X| < 11.4, |Z| < 7.2)
t_w = 11.4 - np.clip((Y - 29.0) * 0.14, 0, 1.5)
m_torso = (Y >= 22.6) & (Y < 38.8) & (AX < t_w) & (AZ < 7.0) & ~((AX > t_w - 1.4) & (AZ > 5.6))
p_tr = newid()
put(m_torso, NVY, p=p_tr, l=3); keep[m_torso] = True
put(m_torso & (Y < 25.0), NVY_D, p=p_tr, l=3)

# Sweeping Coral-Orange Armored Hem Trim (wavy step up in center front & back)
hem_y = 23.0 + np.where(AX < 4.5, 2.2, 0.0)
m_hem = (Y >= hem_y) & (Y < hem_y + 1.8) & (AX < 12.2) & (AZ < 7.8) & ~((AX < 10.4) & (AZ < 6.0))
put(m_hem, CRB_O, p=p_tr, l=5); keep[m_hem] = True

# Vertical Gold Chest Harness Straps + Flanking Square Gold Clasps
m_strap = (AX >= 4.2) & (AX < 6.2) & (Y >= 34.0) & (Y < 39.2) & (Z >= -8.0) & (Z < -5.8)
m_clasp = (AX >= 5.6) & (AX < 8.6) & (Y >= 28.4) & (Y < 32.0) & (Z >= -8.6) & (Z < -6.2)
put(m_strap | m_clasp, GLD_L, p=p_tr, l=5); keep[m_strap | m_clasp] = True
put(m_clasp & (AX >= 6.4) & (AX < 7.8) & (Y >= 29.4) & (Y < 31.0) & (Z < -7.6), CRB_Y, p=p_tr, l=6)

# Octagonal Gold & Crimson Bullseye Target (centered X=0, Y=30.2, Z in [-9.4..-6.8])
ty_t = np.abs(Y - 30.2)
d_oct = np.maximum(np.maximum(AX, ty_t), (AX + ty_t) * 0.72)
m_tgt = (d_oct < 5.7) & (Z >= -9.4) & (Z < -6.8)
p_tg = newid()
put(m_tgt, GLD_L, p=p_tg, l=6); keep[m_tgt] = True
put(m_tgt & (d_oct >= 2.8) & (d_oct < 4.4), CRB_R, p=p_tg, l=6)
put(m_tgt & (d_oct >= 1.5) & (d_oct < 2.8), GLD_L, p=p_tg, l=6)
put(m_tgt & (d_oct < 1.5), CRB_R, p=p_tg, l=6)

# ================================================================
# 3. TEAL & CORAL SHOULDER PAULDRONS + WHITE SCALLOP SHELLS (SHOULDERS & BACK)
# ================================================================
# Domed Teal Shoulder Pauldrons with Coral-Orange Rims (|X| in [8.8..17.6], Y in [33.5..42.8], |Z| < 7.6)
r_sh = np.sqrt(((AX - 12.6) / 5.4) ** 2 + ((Y - 36.8) / 5.6) ** 2 + (AZ / 7.2) ** 2)
m_pauld = (r_sh < 1.0) & (AX >= 8.6) & (Y >= 33.4)
p_pl = newid()
put(m_pauld, TEL_L, p=p_pl, l=5); keep[m_pauld] = True
put(m_pauld & ((np.abs(AX - 12.6) < 0.7) | (np.abs(AZ) < 0.7)) & (Y > 36.5), TEL_D, p=p_pl, l=5)
# Coral-orange lower & front/back rim borders on pauldrons
m_pl_rim = m_pauld & ((Y < 35.4) | (AX >= 15.8) | (AZ >= 5.6))
put(m_pl_rim, CRB_O, p=p_pl, l=6); keep[m_pl_rim] = True
put(m_pauld & (Y >= 35.0) & (Y < 36.2) & (AX >= 9.0), GLD_L, p=p_pl, l=6)

# White Ribbed Scallop Shells rising behind both shoulders (|X| in [11.0..18.6], Y in [40.2..49.2], Z in [1.0..7.2])
sx_sh = AX - 13.8; sy_sh = Y - 40.4
# Tilt shell slightly outward as Y increases
u_sh = sx_sh - sy_sh * 0.45
v_sh = sy_sh + sx_sh * 0.25
r_ssh = np.sqrt(u_sh ** 2 + (v_sh - 1.0) ** 2)
ang_ssh = np.arctan2(u_sh, np.maximum(v_sh, 0.2))
m_sh_shld = (v_sh >= 0.0) & (r_ssh < 8.4) & (np.abs(ang_ssh) < 0.85) & (Z >= 1.4) & (Z < 6.8) & (AX >= 10.6)
p_ss = newid()
put(m_sh_shld, SHL_L, p=p_ss, l=6); keep[m_sh_shld] = True
put(m_sh_shld & (np.abs(np.sin(ang_ssh * 7.0)) < 0.25), SHL_D, p=p_ss, l=6)

# Back 3 White Scallop Shells (1 Large Center + 2 Flanking Smaller Shells on Back, Z in [6.4..10.2])
# Large center fan shell (hinge at X=0, Y=29.0, fanning up to Y=41.5, |X| < 8.0)
by_c = Y - 28.5
r_bc = np.sqrt(X ** 2 + by_c ** 2)
ang_bc = np.arctan2(X, np.maximum(by_c, 0.2))
m_sh_bk_c = (by_c >= 0.0) & (r_bc < 11.8) & (np.abs(ang_bc) < 0.78) & (Z >= 6.4) & (Z < 9.8 - r_bc * 0.12)
put(m_sh_bk_c, SHL_L, p=p_ss, l=6); keep[m_sh_bk_c] = True
put(m_sh_bk_c & (np.abs(np.sin(ang_bc * 8.0)) < 0.25) & (Z >= 7.8), SHL_D, p=p_ss, l=6)
# Gold clasp at base of center back shell
m_bk_clasp = (AX < 2.0) & (Y >= 26.8) & (Y < 30.2) & (Z >= 6.8) & (Z < 10.0)
put(m_bk_clasp, GLD_L, p=p_tr, l=7); keep[m_bk_clasp] = True

# Two smaller flanking back shells (hinges at |X|=7.6, Y=28.0)
by_s = Y - 27.6; bx_s = AX - 7.6
r_bs = np.sqrt(bx_s ** 2 + by_s ** 2)
ang_bs = np.arctan2(bx_s, np.maximum(by_s, 0.2))
m_sh_bk_s = (by_s >= 0.0) & (r_bs < 6.4) & (np.abs(ang_bs) < 0.85) & (Z >= 6.4) & (Z < 9.2)
put(m_sh_bk_s, SHL_L, p=p_ss, l=5); keep[m_sh_bk_s] = True
put(m_sh_bk_s & (np.abs(np.sin(ang_bs * 6.0)) < 0.26) & (Z >= 7.6), SHL_D, p=p_ss, l=5)

# ================================================================
# 4. MASSIVE CHUNKY RED-TO-ORANGE CRAB PINCER CLAWS (|X| in [13.5..29.6])
# ================================================================
# Arm connector & bulbous crimson-red claw palm
m_cjoint = sd_cap((11.5, 31.0, 0.0), (16.5, 30.0, -1.0), 3.4, 4.4, xs=AX) < 0
r_palm = np.sqrt(((AX - 19.2) / 5.4) ** 2 + ((Y - 29.8) / 6.2) ** 2 + ((Z + 1.8) / 5.4) ** 2)
m_palm = r_palm < 1.0

# Upper massive curved pincer jaw (arching outward to |X|=29.2 and hooking forward-down)
up_pts = [(19.5, 33.8, -1.8), (24.6, 36.2, -4.4), (27.8, 33.4, -7.2), (27.6, 29.8, -8.8)]
m_upjaw = np.zeros(n, bool)
for a, b in zip(up_pts, up_pts[1:]):
    r0 = 3.2 if a == up_pts[0] else (2.7 if a == up_pts[1] else 2.0)
    r1 = 2.8 if b == up_pts[1] else (2.1 if b == up_pts[2] else 1.1)
    m_upjaw |= sd_cap(a, b, r0, r1, xs=AX) < 0

# Lower shorter curved pincer jaw (curving outward and slightly up, leaving crisp open V-gap!)
lo_pts = [(19.5, 25.4, -1.8), (24.2, 23.4, -4.6), (26.8, 25.0, -7.4)]
m_lojaw = np.zeros(n, bool)
for a, b in zip(lo_pts, lo_pts[1:]):
    r0 = 2.8 if a == lo_pts[0] else 2.2
    r1 = 2.2 if b == lo_pts[1] else 1.1
    m_lojaw |= sd_cap(a, b, r0, r1, xs=AX) < 0

# Inner serrated teeth nubs inside jaw gap
m_ctooth = (AX >= 22.8) & (AX < 25.6) & (Z >= -7.8) & (Z < -4.2) & (((Y >= 29.6) & (Y < 31.4)) | ((Y >= 25.4) & (Y < 27.0)))
m_claw = m_cjoint | m_palm | m_upjaw | m_lojaw | m_ctooth
# Carve crisp inner mouth cavity so open pincer reads dramatically in Front & 3/4 views
m_cgap = (AX >= 23.6) & (Y >= 26.8) & (Y < 30.2) & (Z >= -9.5) & (Z < -3.5)
m_claw = m_claw & ~m_cgap

p_cl = newid()
put(m_claw, CRB_R, p=p_cl, l=5); keep[m_claw] = True
# Vibrant red -> coral-orange -> orange-yellow gradient outward along the claws!
put(m_claw & ((AX >= 22.0) | (Z < -4.5)), CRB_O, p=p_cl, l=5)
put(m_claw & (((AX >= 24.4) & (Y >= 31.5)) | ((AX >= 25.6) & (Y >= 23.8) & (Y < 26.5)) | (Y >= 35.6)), CRB_Y, p=p_cl, l=5)

# ================================================================
# 5. CRAB SAMURAI HEAD + TEAL HELMET + CORAL BRIM + EYESTALKS + CORAL ANTLERS (Y = 38.4..59.5)
# ================================================================
# Dark navy blocky face tucked under helmet brim
m_face = (Y >= 38.4) & (Y < 45.2) & (AX < 5.8) & (Z >= -6.6) & (Z < 4.8)
p_hd = newid()
put(m_face, NVY, p=p_hd, l=4); keep[m_face] = True
put(m_face & (Z < -4.8) & (Y >= 41.2), NVY_D, p=p_hd, l=4)
# Glowing Cyan Slanted Angry Eyes
m_eyes = (Z >= -7.1) & (Z < -5.6) & (AX >= 1.2) & (AX < 4.5) & (Y >= 40.6 + (AX - 1.2) * 0.35) & (Y < 42.6 + (AX - 1.2) * 0.35)
put(m_eyes, GLOW[2], k=2, st=False, p=newid(), l=7)

# Teal Samurai-Crab Helmet Dome (Y in [43.2..51.2])
r_hdom = np.sqrt((AX / 8.2) ** 2 + ((Y - 43.2) / 8.0) ** 2 + (AZ / 7.2) ** 2)
m_hdom = (r_hdom < 1.0) & (Y >= 43.2)
put(m_hdom, TEL_L, p=p_hd, l=5); keep[m_hdom] = True
put(m_hdom & ((np.abs(AX - 3.0) < 0.55) | (np.abs(AZ - 2.6) < 0.55)), TEL_D, p=p_hd, l=5)

# Sweeping Coral-Orange Curved Samurai Helmet Brim (arches over forehead, flares wide over ears & back)
brim_y = 43.6 + np.where(Z < -2.0, np.maximum(0.0, 2.2 - AX * 0.35), 0.2)
m_hbrim = (Y >= brim_y - 1.6) & (Y < brim_y + 1.0) & (AX < 9.6) & (AZ < 8.4) & ((AX / 9.6) ** 2 + (AZ / 8.4) ** 2 < 1.08) & ~((AX < 6.4) & (AZ < 5.6))
put(m_hbrim, CRB_O, p=p_hd, l=6); keep[m_hbrim] = True

# Small White Ribbed Scallop Shell Crest at Center Forehead + Gold Base (X=0, Y in [45.0..50.8], Z in [-9.0..-5.8])
csh_y = Y - 45.2
csh_w = np.interp(csh_y, [0.0, 1.5, 3.6, 5.4], [1.4, 2.9, 3.0, 1.6])
m_cshell = (csh_y >= 0.0) & (csh_y < 5.6) & (AX < csh_w) & (Z >= -8.8) & (Z < -5.8)
put(m_cshell, SHL_L, p=p_hd, l=7); keep[m_cshell] = True
put(m_cshell & (csh_y < 1.4), GLD_L, p=p_hd, l=7)
put(m_cshell & (np.abs(AX - 1.2) < 0.45) & (csh_y >= 1.6) & (Z < -7.5), SHL_D, p=p_hd, l=7)

# Two Splayed Golden Crab Eyestalks rising from Helmet Crown with Glowing Yellow Square Tips!
m_stalk = sd_cap((2.2, 49.5, -2.0), (4.6, 56.8, -2.4), 0.95, 0.95, xs=AX) < 0
m_stip_box = (AX >= 3.2) & (AX < 6.4) & (Y >= 56.0) & (Y < 59.4) & (Z >= -4.2) & (Z < -0.6)
put(m_stalk | m_stip_box, CRB_Y, p=p_hd, l=6); keep[m_stalk | m_stip_box] = True
put(m_stip_box & (Y >= 57.6), GLD_L, p=p_hd, l=6)
m_stip_gl = (AX >= 3.9) & (AX < 5.7) & (Y >= 56.8) & (Y < 58.6) & (Z >= -4.5) & (Z < -2.4)
put(m_stip_gl, GLOW[3], k=3, st=False, p=newid(), l=8)

# Asymmetrical Branching Coral Antlers on Helmet Top:
# 1) Dummy's RIGHT (-X, viewer's left in Front, right in Back): Hot Pink branching coral
p_cor = newid()
m_c_pnk = (
    (sd_cap((-5.2, 48.2, 0.5), (-8.8, 53.5, 0.5), 1.15, 0.95, xs=X) < 0) |
    (sd_cap((-8.6, 53.2, 0.5), (-11.6, 55.4, 0.5), 0.95, 0.8, xs=X) < 0) |
    (sd_cap((-7.6, 51.8, 0.5), (-7.8, 58.2, 0.8), 1.0, 0.85, xs=X) < 0) |
    (sd_cap((-7.8, 55.2, 0.8), (-10.6, 57.8, 0.8), 0.85, 0.75, xs=X) < 0) |
    (sd_cap((-7.6, 51.0, 0.5), (-11.8, 51.8, 0.2), 0.9, 0.75, xs=X) < 0)
)
put(m_c_pnk, PNK, p=p_cor, l=7); keep[m_c_pnk] = True

# 2) Dummy's LEFT (+X, viewer's right in Front, left in Back): Violet-Purple branching coral
m_c_prp = (
    (sd_cap((5.2, 48.0, 1.0), (8.6, 52.8, 1.2), 1.15, 0.95, xs=X) < 0) |
    (sd_cap((8.4, 52.5, 1.2), (11.4, 54.6, 1.2), 0.95, 0.8, xs=X) < 0) |
    (sd_cap((7.4, 51.4, 1.2), (7.6, 57.0, 1.4), 1.0, 0.8, xs=X) < 0) |
    (sd_cap((8.2, 50.8, 1.0), (11.2, 51.2, 0.8), 0.85, 0.75, xs=X) < 0)
)
put(m_c_prp, PRP, p=p_cor, l=7); keep[m_c_prp] = True

# 3) Small Coral-Orange Front-Left Sprig (visible in Side view!)
m_c_org = (
    (sd_cap((4.8, 47.6, -2.5), (6.8, 52.2, -3.5), 0.95, 0.75, xs=X) < 0) |
    (sd_cap((6.2, 50.6, -3.2), (8.2, 51.8, -5.0), 0.8, 0.7, xs=X) < 0)
)
put(m_c_org, CRB_O, p=p_cor, l=7); keep[m_c_org] = True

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
    BAS_L, BAS, NVY_D, NVY,
    WD_L, WD, GLD_L, PRP,
    CRB_R, CRB_O, CRB_Y,
    TEL_L, TEL_D, SHL_L, SHL_D, PNK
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

    cen = (0, 30, 0); D = 132
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', 90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=78)
    for nm, a in (('rest_34', (cen, D, -34, 14)), ('rest_front', (cen, D, 0, 6)), ('rest_side', (cen, D, 90, 6)), ('rest_back', (cen, D, 180, 6)),
                  ('head34', ((0, 46, -2), 44, -22, 10))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

RIG = [
    ('root', None, (0, 0, 0), (0, 9, 0)),
    ('post', 'root', (0, 9, 0), (0, 19, 0)),
    ('torso', 'post', (0, 19, 0), (0, 39, 0)),
    ('head', 'torso', (0, 39, 0), (0, 59, 0)),
    ('armL', 'torso', (12, 33, 0), (26, 30, -4)),
    ('armR', 'torso', (-12, 33, 0), (-26, 30, -4)),
]
OVR = [
    (solid & (Y < 9.0), 'root'),
    (solid & (Y >= 9.0) & (Y < 19.2) & (AX < 5.2), 'post'),
    (solid & (Y >= 18.6) & (Y < 39.2) & (AX <= 13.5) & ~m_claw, 'torso'),
    (solid & (Y >= 38.6) & ~(m_pauld | m_sh_shld | m_claw), 'head'),
    (solid & m_sh_shld, 'torso'),
    (solid & (X > 12.0) & m_claw, 'armL'),
    (solid & (X < -12.0) & m_claw, 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (5, 0, -3), 'head': (6, 0, 4)},
                 render='render' in argv)
print('BL_OK')
