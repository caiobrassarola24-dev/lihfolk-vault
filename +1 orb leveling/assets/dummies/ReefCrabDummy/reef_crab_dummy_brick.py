# Reef Crab Dummy - Ocean World Training Dummy (stud-voxel brick pipeline, Round 2 1:1 refinement).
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

# Grid bounds: X in [-33, 33], Y in [0, 64], Z in [-17, 17]
lo = np.array((-33.0, -0.5, -17.0)); hi = np.array((33.0, 63.5, 17.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours + 2 emissive glow colours)
BAS_L, BAS        = hx('726a87'), hx('433e57')                      # Pedestal top deck/collar & slate body
NVY_D, NVY        = hx('161d3d'), hx('213c80')                      # Dark navy shadows/face & royal navy armor
WD_L, WD          = hx('b86b35'), hx('7d421a')                      # Wooden post
GLD_L             = hx('ffd63d')                                    # Bright gold target frame, clasps, eyestalks, base corners
PRP               = hx('aa4df0')                                    # Purple coral branch on dummy's LEFT (+X)
CRB_R, CRB_O      = hx('d41e28'), hx('f55a1e')                      # Deep crimson claw palm/target & coral-orange brim/armor trim
CRB_Y             = hx('ffa624')                                    # Bright orange-yellow pincer ridges & warm gold shading
TEL_L, TEL_D      = hx('24d4c6'), hx('108c8a')                      # Teal samurai helmet dome, pauldrons & pleated skirt
SHL_L, SHL_D      = hx('f7efe2'), hx('baa892')                      # Ivory-white ribbed scallop shells & darker rib grooves
PNK               = hx('f53d78')                                    # Hot pink coral branch on dummy's RIGHT (-X)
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
# 2. SCULPTED FLARED TEAL SAMURAI SKIRT + NAVY ARMORED TORSO + BIG GOLD/RED TARGET (Y = 18.6..40.0)
# ================================================================
# Sculpted flared teal battle skirt lobes dipping lower on sides (Y in [18.4..25.8])
sk_w = 10.6 + (25.8 - Y) * 0.42
sk_z = 6.2 + (25.8 - Y) * 0.24
sk_bot = np.where(AX < 4.4, 20.8, 18.6 + np.where(AX > 10.5, 1.0, 0.0))
m_skirt = (Y >= sk_bot) & (Y < 25.8) & (AX < sk_w) & (AZ < sk_z) & ~((AX > sk_w - 1.8) & (AZ > sk_z - 1.6))
p_sk = newid()
put(m_skirt, TEL_L, p=p_sk, l=3); keep[m_skirt] = True
put(m_skirt & (((np.floor(AX / 2.2) % 2) == 1) | (Y < sk_bot + 1.4)), TEL_D, p=p_sk, l=3)

# Wide Navy Armored Samurai Torso (Y in [22.4..39.6], |X| < 12.0, |Z| < 7.2)
t_w = 12.2 - np.clip((Y - 28.0) * 0.16, 0, 1.8)
m_torso = (Y >= 22.4) & (Y < 39.6) & (AX < t_w) & (AZ < 7.2) & ~((AX > t_w - 1.4) & (AZ > 5.6))
p_tr = newid()
put(m_torso, NVY, p=p_tr, l=3); keep[m_torso] = True
put(m_torso & (Y < 24.8), NVY_D, p=p_tr, l=3)

# Sweeping Dramatic Coral-Orange Armored Hem Trim (steps up cleanly in center front & back, flares wide!)
hem_y = np.where(AX < 4.6, 25.6, np.where(AX < 6.4, 24.4, 22.8))
m_hem = (Y >= hem_y) & (Y < hem_y + 2.0) & (AX < 13.4) & (AZ < 8.2) & ~((AX < 11.2) & (AZ < 6.2))
put(m_hem, CRB_O, p=p_tr, l=5); keep[m_hem] = True

# Vertical Gold Chest Harness Straps + Flanking Square Gold Clasps
m_strap = (AX >= 4.4) & (AX < 6.4) & (Y >= 35.0) & (Y < 40.0) & (Z >= -8.2) & (Z < -5.8)
m_clasp = (AX >= 6.4) & (AX < 9.6) & (Y >= 28.8) & (Y < 32.8) & (Z >= -8.8) & (Z < -6.2)
put(m_strap | m_clasp, GLD_L, p=p_tr, l=5); keep[m_strap | m_clasp] = True
put(m_clasp & (AX >= 7.2) & (AX < 8.8) & (Y >= 29.8) & (Y < 31.8) & (Z < -7.8), CRB_Y, p=p_tr, l=6)

# BIG BOLD Octagonal Gold & Crimson Bullseye Target (centered X=0, Y=30.8, Z in [-9.8..-6.8])
ty_t = np.abs(Y - 30.8)
d_oct = np.maximum(np.maximum(AX, ty_t), (AX + ty_t) * 0.72)
m_tgt = (d_oct < 6.7) & (Z >= -9.8) & (Z < -6.8)
p_tg = newid()
put(m_tgt, GLD_L, p=p_tg, l=6); keep[m_tgt] = True
put(m_tgt & (d_oct >= 3.4) & (d_oct < 5.3), CRB_R, p=p_tg, l=6)
put(m_tgt & (d_oct >= 1.8) & (d_oct < 3.4), GLD_L, p=p_tg, l=6)
put(m_tgt & (d_oct < 1.8), CRB_R, p=p_tg, l=6)

# ================================================================
# 3. TEAL & CORAL SHOULDER PAULDRONS + CRISP SEPARATED WHITE SCALLOP SHELLS (SHOULDERS & BACK)
# ================================================================
r_sh = np.sqrt(((AX - 13.0) / 5.6) ** 2 + ((Y - 37.6) / 5.6) ** 2 + (AZ / 7.4) ** 2)
m_pauld = (r_sh < 1.0) & (AX >= 9.0) & (Y >= 34.0)
p_pl = newid()
put(m_pauld, TEL_L, p=p_pl, l=5); keep[m_pauld] = True
put(m_pauld & ((np.abs(AX - 13.0) < 0.7) | (np.abs(AZ) < 0.7)) & (Y > 37.2), TEL_D, p=p_pl, l=5)
m_pl_rim = m_pauld & ((Y < 36.0) | (AX >= 16.4) | (AZ >= 5.8))
put(m_pl_rim, CRB_O, p=p_pl, l=6); keep[m_pl_rim] = True
put(m_pauld & (Y >= 35.6) & (Y < 36.8) & (AX >= 9.4), GLD_L, p=p_pl, l=6)

# 2 White Ribbed Scallop Shells angling up behind BOTH shoulders at ~45 deg!
sx_sh = AX - 13.8; sy_sh = Y - 41.2
u_sh = sx_sh - sy_sh * 0.52
v_sh = sy_sh + sx_sh * 0.30
r_ssh = np.sqrt(u_sh ** 2 + (v_sh - 0.8) ** 2)
ang_ssh = np.arctan2(u_sh, np.maximum(v_sh, 0.2))
m_sh_shld = (v_sh >= 0.0) & (r_ssh < 9.2) & (np.abs(ang_ssh) < 0.82) & (Z >= 1.6) & (Z < 7.2) & (AX >= 10.8)
p_ss = newid()
put(m_sh_shld, SHL_L, p=p_ss, l=6); keep[m_sh_shld] = True
put(m_sh_shld & (np.abs(np.sin(ang_ssh * 7.5)) < 0.30), SHL_D, p=p_ss, l=6)

# Back 3 CLEANLY SEPARATED White Scallop Shells on Navy Back (Z in [6.8..11.0])
# 1) Huge Central Fan Shell (hinge X=0, Y=29.2 -> fans up to Y=42.2)
by_c = Y - 29.2
r_bc = np.sqrt(X ** 2 + by_c ** 2)
ang_bc = np.arctan2(X, np.maximum(by_c, 0.2))
m_sh_bk_c = (by_c >= 0.0) & (r_bc < 12.6) & (np.abs(ang_bc) < 0.72) & (Z >= 6.8) & (Z < 10.6 - r_bc * 0.10)
put(m_sh_bk_c, SHL_L, p=p_ss, l=7); keep[m_sh_bk_c] = True
put(m_sh_bk_c & (np.abs(np.sin(ang_bc * 8.0)) < 0.32) & (Z >= 8.2), SHL_D, p=p_ss, l=7)
# Gold clasp at base of center back shell
m_bk_clasp = (AX < 2.2) & (Y >= 27.4) & (Y < 31.0) & (Z >= 7.2) & (Z < 11.2)
put(m_bk_clasp, GLD_L, p=p_tr, l=8); keep[m_bk_clasp] = True

# 2) Two Smaller Flanking Back Shells cleanly separated outward at |X|=9.2, Y=28.8!
by_s = Y - 28.4; bx_s = AX - 9.0
r_bs = np.sqrt(bx_s ** 2 + by_s ** 2)
ang_bs = np.arctan2(bx_s, np.maximum(by_s, 0.2))
m_sh_bk_s = (by_s >= 0.0) & (r_bs < 6.0) & (np.abs(ang_bs) < 0.80) & (Z >= 6.8) & (Z < 9.6) & ~m_sh_bk_c
put(m_sh_bk_s, SHL_L, p=p_ss, l=6); keep[m_sh_bk_s] = True
put(m_sh_bk_s & (np.abs(np.sin(ang_bs * 6.0)) < 0.32) & (Z >= 8.0), SHL_D, p=p_ss, l=6)

# ================================================================
# 4. HUGE CHUNKY VOLUMINOUS CRIMSON-TO-ORANGE CRAB PINCER CLAWS (|X| in [14.0..32.5])
# ================================================================
# Thick connector + HUGE bulbous crimson-red claw palm!
m_cjoint = sd_cap((11.8, 31.6, -0.5), (17.2, 30.8, -1.5), 3.8, 5.2, xs=AX) < 0
r_palm = np.sqrt(((AX - 20.6) / 6.4) ** 2 + ((Y - 30.8) / 7.2) ** 2 + ((Z + 2.2) / 6.4) ** 2)
m_palm = r_palm < 1.0

# Massive curved upper pincer jaw (arching high & far out to |X|=32.2 and curving forward-down!)
up_pts = [(20.8, 35.4, -2.2), (26.4, 38.0, -4.8), (30.6, 34.8, -7.4), (30.8, 31.2, -9.2)]
m_upjaw = np.zeros(n, bool)
for i, (a, b) in enumerate(zip(up_pts, up_pts[1:])):
    r0 = (4.0, 3.4, 2.5)[i]
    r1 = (3.4, 2.6, 1.4)[i]
    m_upjaw |= sd_cap(a, b, r0, r1, xs=AX) < 0

# Chunky curved lower pincer jaw (curving out & forward-up, creating a dramatic open C-mouth!)
lo_pts = [(20.8, 25.4, -2.2), (26.0, 23.0, -5.0), (29.4, 24.8, -7.8)]
m_lojaw = np.zeros(n, bool)
for i, (a, b) in enumerate(zip(lo_pts, lo_pts[1:])):
    r0 = (3.4, 2.6)[i]
    r1 = (2.6, 1.3)[i]
    m_lojaw |= sd_cap(a, b, r0, r1, xs=AX) < 0

# Inner serrated tooth nubs inside jaw gap
m_ctooth = (AX >= 25.0) & (AX < 28.0) & (Z >= -8.0) & (Z < -4.2) & (((Y >= 30.8) & (Y < 32.8)) | ((Y >= 25.4) & (Y < 27.4)))
m_claw = m_cjoint | m_palm | m_upjaw | m_lojaw | m_ctooth
# Clean open pincer mouth cavity
m_cgap = (AX >= 25.6) & (Y >= 27.2) & (Y < 31.4) & (Z >= -10.5) & (Z < -3.0)
m_claw = m_claw & ~m_cgap

p_cl = newid()
# Crisp gradient: Deep CRIMSON RED bulbous palm (|X| < 25.0), transitioning cleanly to CORAL ORANGE and YELLOW-ORANGE pincer jaws!
put(m_claw, CRB_R, p=p_cl, l=5); keep[m_claw] = True
put(m_claw & (AX >= 25.0), CRB_O, p=p_cl, l=5)
put(m_claw & (((AX >= 26.8) & (Y >= 32.8)) | ((AX >= 27.6) & (Y >= 23.4) & (Y < 26.4)) | ((AX >= 25.2) & (Y >= 36.8))), CRB_Y, p=p_cl, l=5)

# ================================================================
# 5. CRAB SAMURAI HEAD (TALLER CLEAR FACE!) + TEAL HELMET + CORAL BRIM + SPLAYED EYESTALKS + CORALS (Y = 39.2..61.8)
# ================================================================
# Tall clearly visible Dark-Royal-Blue Head Face (Y in [39.2..46.8], |X| < 6.4)
m_face = (Y >= 39.2) & (Y < 46.8) & (AX < 6.4) & (Z >= -7.0) & (Z < 5.0)
p_hd = newid()
put(m_face, NVY, p=p_hd, l=4); keep[m_face] = True
put(m_face & (Z < -5.2) & (Y >= 42.4), NVY_D, p=p_hd, l=4)
# Fierce Glowing Cyan Slanted Angry Eyes (clean dark navy brow strip between eyes & coral visor brim!)
m_eyes = (Z >= -7.5) & (Z < -5.8) & (AX >= 1.4) & (AX < 4.8) & (Y >= 40.6 + (AX - 1.4) * 0.30) & (Y < 42.6 + (AX - 1.4) * 0.30)
put(m_eyes, GLOW[2], k=2, st=False, p=newid(), l=7)

# Wide Domed Teal Samurai-Crab Helmet (Y in [45.0..53.2])
r_hdom = np.sqrt((AX / 8.8) ** 2 + ((Y - 45.0) / 8.2) ** 2 + (AZ / 7.6) ** 2)
m_hdom = (r_hdom < 1.0) & (Y >= 45.0)
put(m_hdom, TEL_L, p=p_hd, l=5); keep[m_hdom] = True
put(m_hdom & ((np.abs(AX - 3.2) < 0.55) | (np.abs(AZ - 2.8) < 0.55)), TEL_D, p=p_hd, l=5)

# Sweeping Coral-Orange Curved Samurai Helmet Visor Brim (cleanly ABOVE the glowing cyan eyes!)
brim_y = 45.2 + np.where(Z < -2.0, np.maximum(0.0, 2.2 - AX * 0.32), 0.2)
m_hbrim = (Y >= brim_y - 1.4) & (Y < brim_y + 1.2) & (AX < 10.2) & (AZ < 8.8) & ((AX / 10.2) ** 2 + (AZ / 8.8) ** 2 < 1.08) & ~((AX < 6.8) & (AZ < 5.8))
put(m_hbrim, CRB_O, p=p_hd, l=6); keep[m_hbrim] = True

# Crisp White Ribbed Scallop Shell Crest at Center Forehead + Gold Base (X=0, Y in [46.6..52.6], Z in [-9.4..-6.2])
csh_y = Y - 46.8
csh_w = np.interp(csh_y, [0.0, 1.5, 3.8, 5.8], [1.5, 3.2, 3.3, 1.8])
m_cshell = (csh_y >= 0.0) & (csh_y < 5.8) & (AX < csh_w) & (Z >= -9.4) & (Z < -6.2)
put(m_cshell, SHL_L, p=p_hd, l=7); keep[m_cshell] = True
put(m_cshell & (csh_y < 1.4), GLD_L, p=p_hd, l=7)
put(m_cshell & (np.abs(AX - 1.3) < 0.45) & (csh_y >= 1.6) & (Z < -8.0), SHL_D, p=p_hd, l=7)

# Two BOLD Splayed Golden Crab Eyestalks rising in a V from Helmet Crown with Glowing Yellow Square Tips!
m_stalk = sd_cap((2.4, 51.2, -2.0), (5.6, 58.6, -2.4), 1.05, 1.05, xs=AX) < 0
m_stip_box = (AX >= 4.0) & (AX < 7.6) & (Y >= 57.8) & (Y < 61.6) & (Z >= -4.4) & (Z < -0.6)
put(m_stalk | m_stip_box, CRB_Y, p=p_hd, l=6); keep[m_stalk | m_stip_box] = True
put(m_stip_box & (Y >= 59.6), GLD_L, p=p_hd, l=6)
m_stip_gl = (AX >= 4.8) & (AX < 6.8) & (Y >= 58.6) & (Y < 60.6) & (Z >= -4.8) & (Z < -2.6)
put(m_stip_gl, GLOW[3], k=3, st=False, p=newid(), l=8)

# Bold Asymmetrical Branching Reef Coral Antlers on Helmet Top:
p_cor = newid()
# 1) Dummy's RIGHT (-X): Vivid Hot Pink branching coral
m_c_pnk = (
    (sd_cap((-5.8, 50.0, 0.5), (-9.6, 55.2, 0.5), 1.35, 1.15, xs=X) < 0) |
    (sd_cap((-9.4, 55.0, 0.5), (-13.0, 57.6, 0.5), 1.15, 0.95, xs=X) < 0) |
    (sd_cap((-8.2, 53.6, 0.5), (-8.4, 60.4, 0.8), 1.2, 1.0, xs=X) < 0) |
    (sd_cap((-8.4, 57.0, 0.8), (-11.6, 59.8, 0.8), 1.0, 0.9, xs=X) < 0) |
    (sd_cap((-8.2, 52.8, 0.5), (-13.2, 53.4, 0.2), 1.1, 0.9, xs=X) < 0)
)
put(m_c_pnk, PNK, p=p_cor, l=7); keep[m_c_pnk] = True

# 2) Dummy's LEFT (+X): Vivid Violet-Purple branching coral
m_c_prp = (
    (sd_cap((5.8, 49.8, 1.0), (9.4, 54.8, 1.2), 1.35, 1.15, xs=X) < 0) |
    (sd_cap((9.2, 54.4, 1.2), (12.8, 56.8, 1.2), 1.15, 0.95, xs=X) < 0) |
    (sd_cap((8.2, 53.2, 1.2), (8.4, 59.2, 1.4), 1.2, 0.95, xs=X) < 0) |
    (sd_cap((9.0, 52.6, 1.0), (12.4, 53.0, 0.8), 1.05, 0.9, xs=X) < 0)
)
put(m_c_prp, PRP, p=p_cor, l=7); keep[m_c_prp] = True

# 3) Small Coral-Orange Front-Left Sprig (matches Side view!)
m_c_org = (
    (sd_cap((5.2, 49.4, -2.5), (7.4, 54.2, -3.6), 1.1, 0.9, xs=X) < 0) |
    (sd_cap((6.8, 52.6, -3.4), (9.0, 53.8, -5.4), 0.95, 0.85, xs=X) < 0)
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

    cen = (0, 31, 0); D = 122
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', 90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=80)
    for nm, a in (('rest_34', (cen, D, -34, 14)), ('rest_front', (cen, D, 0, 6)), ('rest_side', (cen, D, 90, 6)), ('rest_back', (cen, D, 180, 6)),
                  ('head34', ((0, 47, -2), 44, -22, 10))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

RIG = [
    ('root', None, (0, 0, 0), (0, 9, 0)),
    ('post', 'root', (0, 9, 0), (0, 19, 0)),
    ('torso', 'post', (0, 19, 0), (0, 40, 0)),
    ('head', 'torso', (0, 40, 0), (0, 61, 0)),
    ('armL', 'torso', (13, 33, 0), (29, 31, -4)),
    ('armR', 'torso', (-13, 33, 0), (-29, 31, -4)),
]
OVR = [
    (solid & (Y < 9.0), 'root'),
    (solid & (Y >= 9.0) & (Y < 19.2) & (AX < 5.2), 'post'),
    (solid & (Y >= 18.4) & (Y < 40.0) & (AX <= 14.0) & ~m_claw, 'torso'),
    (solid & (Y >= 39.2) & ~(m_pauld | m_sh_shld | m_claw), 'head'),
    (solid & (m_pauld | m_sh_shld), 'torso'),
    (solid & (X > 12.5) & m_claw, 'armL'),
    (solid & (X < -12.5) & m_claw, 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (5, 0, -3), 'head': (6, 0, 4)},
                 render='render' in argv)
print('BL_OK')
