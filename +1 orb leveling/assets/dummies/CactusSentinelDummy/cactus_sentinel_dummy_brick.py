# Cactus Sentinel Dummy - Desert Training Dummy (stud-voxel brick pipeline).
# Reference = user concept sheet "Cactus Sentinel Dummy" (3/4 Hero, Front, Back, Left, Right + 4 Key Details).
# GLOW: subtle
# Design coords: x right (= dummy's LEFT), y up, z back (front = -z). 1 voxel = 1 unit (= 2.5 studs in game).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', '..', 'scripts'), os.path.expanduser('~/.claude/skills/lihfolk-stud-voxel/scripts')) if os.path.exists(os.path.join(p, 'brick_rig.py'))))
import brick_rig
OUT = os.path.join(HERE, 'out_' + os.path.splitext(os.path.basename(__file__))[0]); REN = os.path.join(OUT, 'render'); os.makedirs(REN, exist_ok=True)
ID = 'CactusSentinelDummy'
STUD_PNG = os.path.join(HERE, '..', '..', 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-28, 28], Y in [0, 66], Z in [-16, 16]
lo = np.array((-28.0, -0.5, -16.0)); hi = np.array((28.0, 65.5, 16.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours - matched to "Palette" in Cactus Sentinel Dummy sheet)
GRN_D, GRN, GRN_L = hx('397528'), hx('58a032'), hx('84ca42')        # cactus dark, main & highlight green
YLW_L, YLW        = hx('ffe474'), hx('f2ba42')                      # cactus spines, flower center & lantern trim
PNK_L, PNK, PNK_D = hx('ff88be'), hx('f04e94'), hx('bf2868')        # pink cactus flower petals
RED_L, RED        = hx('db4a3d'), hx('a83226')                      # desert red poncho, tabard & terracotta base rim
CRM_L, TAN_L, TAN = hx('faf0da'), hx('e8aa62'), hx('c48242')        # cream scarf/target/eyes & sandy orange rocks/pouch
WD_L, WD, WD_D    = hx('9c643c'), hx('704324'), hx('472814')        # wooden post, torso & dark lantern frame
GLOW = {2: hx('ffe87c')}                                            # glowing warm yellow desert lantern

def put(m, rgb, k=1, st=True, p=0, l=0.0):
    col[m] = rgb; kind[m] = k; stud[m] = st; pid[m] = p; lvl[m] = l

NEXT = [10]
def newid(): NEXT[0] += 1; return NEXT[0]

def cactus_icon_xy(xc, yc, sc=1.0):
    """3-branch saguaro cactus icon centered at (xc, yc) in X-Y plane."""
    dx = (X - xc) / sc; dy = (Y - yc) / sc; adx = np.abs(dx)
    trunk = (adx < 0.75) & (dy >= -2.6) & (dy < 2.6)
    arm_l = (dx > -2.3) & (dx <= -0.7) & (
        ((dy >= -0.6) & (dy < 0.5)) | ((dx > -2.3) & (dx < -1.2) & (dy >= -0.6) & (dy < 1.8))
    )
    arm_r = (dx >= 0.7) & (dx < 2.3) & (
        ((dy >= -0.2) & (dy < 0.9)) | ((dx > 1.2) & (dx < 2.3) & (dy >= -0.2) & (dy < 2.1))
    )
    return trunk | arm_l | arm_r

def cactus_icon_zy(zc, yc, sc=1.0):
    """3-branch saguaro cactus icon centered at (zc, yc) in Z-Y plane (for side pouch)."""
    dz = (Z - zc) / sc; dy = (Y - yc) / sc; adz = np.abs(dz)
    trunk = (adz < 0.75) & (dy >= -2.4) & (dy < 2.4)
    arm_l = (dz > -2.2) & (dz <= -0.7) & (
        ((dy >= -0.5) & (dy < 0.5)) | ((dz > -2.2) & (dz < -1.1) & (dy >= -0.5) & (dy < 1.6))
    )
    arm_r = (dz >= 0.7) & (dz < 2.2) & (
        ((dy >= -0.1) & (dy < 0.9)) | ((dz > 1.1) & (dz < 2.2) & (dy >= -0.1) & (dy < 1.9))
    )
    return trunk | arm_l | arm_r

# ================================================================
# 1. TERRACOTTA & SANDSTONE DESERT BASE + MINI CACTUS SPROUTS (Y = 0..12.5)
# ================================================================
# Bottom Terracotta Red-Orange Plinth (Y in [-0.5..2.4], |X| < 13.6, |Z| < 10.8)
m_b1 = (Y >= -0.5) & (Y < 2.4) & (AX < 13.6) & (AZ < 10.8) & ~((AX > 12.2) & (AZ > 9.4))
p_b1 = newid()
put(m_b1, RED, p=p_b1, l=1)
put(m_b1 & (Y >= 1.4), RED_L, p=p_b1, l=1)

# Stepped Sandy-Orange Desert Rock Slabs (Y in [2.4..7.8])
m_b2 = (Y >= 2.4) & (Y < 5.6) & (AX < 12.2) & (AZ < 9.4) & ~((AX > 10.8) & (AZ > 8.0))
m_b3 = (Y >= 5.6) & (Y < 7.8) & (AX < 9.4)  & (AZ < 7.4) & ~((AX > 8.0)  & (AZ > 6.0))
# Uneven desert sandstone boulders on corners of Tier 2
m_rocks = ((Y >= 5.4) & (Y < 8.4) & (X < -6.2) & (X > -11.0) & (Z > -7.8) & (Z < -3.0)) | \
          ((Y >= 5.4) & (Y < 7.8) & (X > 6.0)  & (X < 10.8)  & (Z > 2.5)  & (Z < 7.5))
p_b2 = newid()
put(m_b2 | m_b3 | m_rocks, TAN_L, p=p_b2, l=2)
put((m_b2 & (Y < 3.6)) | (m_b3 & (Y < 6.4)), TAN, p=p_b2, l=2)
put(m_rocks & (Y >= 7.2), CRM_L, p=p_b2, l=2)

# Mini Green Cactus Sprouts on Left & Right Corners of Desert Base (Front & 3/4 Hero: |X| ~ 9.2)
m_sprout_l = (np.abs(X + 9.2) < 1.3) & (np.abs(Z + 5.2) < 1.3) & (Y >= 5.6) & (Y < 11.8)
m_sprout_r = ((np.abs(X - 9.2) < 1.3) & (np.abs(Z + 4.8) < 1.3) & (Y >= 5.4) & (Y < 11.5)) | \
             ((np.abs(X - 10.6) < 0.9) & (np.abs(Z + 4.8) < 0.9) & (Y >= 7.2) & (Y < 10.2))
put(m_sprout_l | m_sprout_r, GRN, p=newid(), l=3)
put((m_sprout_l | m_sprout_r) & (Y >= 9.8), GRN_L, p=NEXT[0], l=3)

# ================================================================
# 2. WOODEN POST (Y = 7.5..22.5) + WOODEN TORSO (Y = 22.0..43.5)
# ================================================================
m_post = (Y >= 7.5) & (Y < 22.5) & (AX < 3.6) & (AZ < 3.6) & ~((AX > 2.8) & (AZ > 2.8))
p_pst = newid()
put(m_post, WD, p=p_pst, l=2)
put(m_post & ((np.abs(X - 1.2) < 0.4) | (np.abs(X + 1.2) < 0.4) | (Y > 19.5)), WD_D, p=p_pst, l=2)
put(m_post & (Z < -2.4) & (AX < 1.8), WD_L, p=p_pst, l=2)

m_torso = (Y >= 22.0) & (Y < 43.5) & (AX < 8.4) & (AZ < 5.8) & ~((AX > 7.2) & (AZ > 4.6))
p_tr = newid()
put(m_torso, WD, p=p_tr, l=3)
put(m_torso & ((np.abs(X % 3.5) < 0.42) | (Y < 23.5)), WD_D, p=p_tr, l=3)
put(m_torso & (Z < -4.5) & (Y >= 33.0), WD_L, p=p_tr, l=3)

# ================================================================
# 3. DOUBLE BRAIDED ROPE BELT + FRONT/BACK RED CACTUS BANNERS + LANTERN (-X) + SIDE POUCH (+X)
# ================================================================
# Double Braided Rope Belt around Waist (Y in [27.8..32.2], |X| < 9.2, |Z| < 6.6)
m_rope = (Y >= 27.8) & (Y < 32.2) & (AX < 9.2) & (AZ < 6.6) & ~((AX > 7.8) & (AZ > 5.2))
p_rp = newid()
put(m_rope, TAN, p=p_rp, l=4)
braid = (((np.floor((X + Y * 0.9 + Z) / 1.8)) % 2) == 0)
put(m_rope & braid, TAN_L, p=p_rp, l=4)
put(m_rope & (np.abs(Y - 30.0) < 0.48), WD_D, p=p_rp, l=4)

# Front & Back Hanging Red Loincloth Banners with Cream Cactus Icon (Y in [16.5..28.8], |X| < 5.2, |Z| in [5.2..7.2])
tatter_y = 16.8 + np.abs((AX - 2.4)) * 0.9 + 1.2 * ((np.floor(AX * 1.3) % 2) == 0)
m_loin = (AX < 5.2) & (Y >= tatter_y) & (Y < 28.8) & (AZ >= 5.0) & (AZ < 7.0)
p_ln = newid()
put(m_loin, RED, p=p_ln, l=5); keep[m_loin] = True
put(m_loin & (Y >= 25.5), RED_L, p=p_ln, l=5)
# Cream border & Cream Cactus Emblem on Front & Back Banners
m_loin_crm = m_loin & ((AX >= 4.0) | (Y < tatter_y + 1.2) | ((AZ >= 6.0) & cactus_icon_xy(0.0, 22.8, sc=1.0)))
put(m_loin_crm, CRM_L, p=p_ln, l=5)

# Hanging Desert Lantern on Dummy's RIGHT Hip (-X: X in [-13.6..-8.4], Y in [21.5..33.0], |Z| < 2.8)
lx_c, lz_c = -11.0, 0.0
m_lhook = (X >= -11.8) & (X < -8.2) & (Y >= 29.8) & (Y < 32.8) & (AZ < 1.2)
m_lcap_t = (np.abs(X - lx_c) < 2.7) & (np.abs(Z - lz_c) < 2.7) & (Y >= 28.2) & (Y < 30.2)
m_lcap_b = (np.abs(X - lx_c) < 2.7) & (np.abs(Z - lz_c) < 2.7) & (Y >= 21.5) & (Y < 23.5)
m_lbars  = (np.abs(np.abs(X - lx_c) - 2.1) < 0.65) & (np.abs(np.abs(Z - lz_c) - 2.1) < 0.65) & (Y >= 23.5) & (Y < 28.2)
p_lt = newid()
put(m_lhook | m_lcap_t | m_lcap_b | m_lbars, WD_D, p=p_lt, l=5)
put((m_lcap_t & (Y >= 29.2)) | (m_lcap_b & (Y >= 22.6)), TAN, p=p_lt, l=5)
# Glowing Warm Yellow Lantern Core inside cage
m_lglow = (np.abs(X - lx_c) < 2.0) & (np.abs(Z - lz_c) < 2.0) & (Y >= 23.5) & (Y < 28.2)
put(m_lglow, GLOW[2], k=2, st=False, p=newid(), l=6)

# Leather Side Pouch with 2 Hanging Straps & Green Cactus Icon on Dummy's LEFT Hip (+X: X in [8.0..12.6], Y in [21.5..30.5], |Z| < 3.8)
m_pstraps = (X >= 8.0) & (X < 11.2) & (Y >= 27.6) & (Y < 31.2) & (np.abs(AZ - 2.0) < 0.75)
put(m_pstraps, WD, p=newid(), l=5); keep[m_pstraps] = True

m_pouch = (X >= 8.2) & (X < 12.4) & (Y >= 21.5) & (Y < 28.4) & (AZ < 3.6) & ~((X > 11.5) & (AZ > 2.9))
p_pc = newid()
put(m_pouch, CRM_L, p=p_pc, l=5); keep[m_pouch] = True
put(m_pouch & ((Y < 22.5) | (X < 9.5) | (AZ >= 2.9)), TAN_L, p=p_pc, l=5)
# Pouch top flap + small corner studs + Green Cactus Icon on outer +X face (Side Pouch Detail)
m_pflap = (X >= 8.4) & (X < 12.6) & (Y >= 26.8) & (Y < 28.6) & (AZ < 3.7)
put(m_pflap, CRM_L, p=p_pc, l=5); keep[m_pflap] = True
put(m_pflap & (Y >= 27.8), TAN_L, p=p_pc, l=5)
m_pcactus = (X >= 11.4) & (X < 12.6) & cactus_icon_zy(0.0, 24.6, sc=0.92) & (Y >= 22.2) & (Y < 27.2)
put(m_pcactus, GRN, p=p_pc, l=6); keep[m_pcactus] = True

# ================================================================
# 4. SQUARE CREAM BULLSEYE TARGET PAD + V-SHAPED RED/CREAM DESERT PONCHO WITH TASSELS
# ================================================================
# Square Cream Target Pad on Front Chest (Target Pad Detail: X=0, Y=35.2, Z in [-7.4, -5.4])
ty_t = Y - 35.2
m_tpad = (AX < 5.5) & (np.abs(ty_t) < 5.5) & (Z >= -7.4) & (Z < -5.4) & ~((AX > 4.7) & (np.abs(ty_t) > 4.7))
p_tg = newid()
put(m_tpad, CRM_L, p=p_tg, l=5); keep[m_tpad] = True
# 4 dark wood corner pins on target pad
m_tpins = m_tpad & (Z < -6.4) & (np.abs(AX - 4.1) < 0.68) & (np.abs(np.abs(ty_t) - 4.1) < 0.68)
put(m_tpins, WD_D, p=p_tg, l=6)
# Concentric Red & Cream Bullseye Rings
r_tgt = np.sqrt(X ** 2 + ty_t ** 2)
m_tfront = m_tpad & (Z < -6.4) & ~m_tpins
put(m_tfront & (((r_tgt >= 3.1) & (r_tgt < 4.5)) | ((r_tgt >= 1.1) & (r_tgt < 2.1))), RED_L, p=p_tg, l=6)

# V-Shaped Layered Red & Cream Desert Poncho / Scarf with Hanging Fringe Tassels (Y in [36.0..48.2])
# Follows diagonal V-contour: center dips to Y=40.8 in front (leaving Target Pad completely clear!), rises to Y=45.5 at shoulders |X|=10
pon_bot_f = 40.8 + AX * 0.46
pon_bot_b = 35.8 + AX * 0.65
m_poncho = (AX < 10.6) & (AZ < 7.8) & (Y < 48.2) & (
    ((Z <= 0.0) & (Y >= pon_bot_f)) | ((Z > 0.0) & (Y >= pon_bot_b))
) & ~((AX > 9.0) & (AZ > 6.2))
p_pn = newid()
put(m_poncho, CRM_L, p=p_pn, l=5); keep[m_poncho] = True
# Diagonal V-shaped Red Bandana Collar (parallel to pon_bot_f in front, and upper collar in back!)
m_pon_red = m_poncho & (
    ((Z <= 0.0) & (Y >= pon_bot_f + 2.4)) |
    ((Z > 0.0)  & (Y >= 44.5 + AX * 0.18))
)
put(m_pon_red, RED_L, p=p_pn, l=6); keep[m_pon_red] = True
put(m_pon_red & (Y >= 46.6), RED, p=p_pn, l=6)
# Cream inner neck rim at very top of bandana (Y >= 47.0, |X| < 8.4)
put(m_poncho & (Y >= 47.0) & (AX < 8.4) & (Z < -5.5), CRM_L, p=p_pn, l=6)
# Red Saguaro Cactus Motif on Back Cream Poncho (Back view & Desert Cloth Detail: Z > 5.8, Y in [37.2..43.5])
m_back_cactus = m_poncho & (Z >= 6.2) & cactus_icon_xy(0.0, 40.4, sc=1.0) & (Y < 43.8)
put(m_back_cactus, RED_L, p=p_pn, l=6)

# Hanging Vertical Fringe Tassels under Poncho Sides & Back (Y in [36.5..43.0], keeping Front Target clear: AX >= 5.6)
tassel_col = (((np.floor((X + Z) * 0.85)) % 2) == 0)
m_tassels = tassel_col & (
    ((AX >= 5.8) & (AX < 10.2) & (AZ >= 5.8) & (AZ < 7.8) & (Y >= 37.2) & (Y < 43.2)) |
    ((AX >= 8.8) & (AX < 10.6) & (AZ < 6.4)  & (Y >= 37.8) & (Y < 43.5))
)
put(m_tassels, CRM_L, p=p_pn, l=5); keep[m_tassels] = True
put(m_tassels & (Y < 38.8), RED_L, p=p_pn, l=5)

# ================================================================
# 5. BENT SAGUARO CACTUS ARMS (ASYMMETRICAL FLOWER ON RIGHT ARM -X, SPINES ON LEFT ARM +X)
# ================================================================
# Horizontal arm segment (|X| in [8.4..23.2], Y in [35.5..41.8], |Z| < 3.6)
m_arm_h = (AX >= 8.4) & (AX < 23.2) & (Y >= 35.5) & (Y < 41.8) & (AZ < 3.6) & ~((np.abs(Y - 38.6) > 2.2) & (AZ > 2.5))
# Upward vertical cactus arm segment: -X arm up to Y=50.2, +X arm slightly taller up to Y=51.8
arm_top_y = np.where(X < 0, 50.2, 51.8)
ax_up = np.abs(AX - 20.0)
m_arm_v = (ax_up < 3.6) & (Y >= 36.5) & (Y < arm_top_y) & (AZ < 3.6) & ~((ax_up > 2.5) & (AZ > 2.5))
m_carm = m_arm_h | m_arm_v
p_ca = newid()
put(m_carm, GRN, p=p_ca, l=4)
# Vertical cactus ribs on arms
arm_rib = (np.abs(ax_up - 1.4) < 0.45) | (np.abs(AZ - 1.4) < 0.45)
put(m_carm & arm_rib, GRN_D, p=p_ca, l=4)
put(m_carm & (Y >= arm_top_y - 1.8), GRN_L, p=p_ca, l=4)

# Yellow Cactus Needles/Spines dotting both Cactus Arms + Top of Left (+X) Arm
m_aspines = (
    # Outer lateral spines
    ((AX >= 23.2) & (AX < 24.6) & (AZ < 0.8) & ((np.abs(Y - 40.5) < 0.8) | (np.abs(Y - 45.5) < 0.8) | (np.abs(Y - 49.0) < 0.8))) |
    # Inner arm spines
    ((AX >= 15.2) & (AX < 16.5) & (AZ < 0.8) & ((np.abs(Y - 44.5) < 0.8) | (np.abs(Y - 48.2) < 0.8))) |
    # Top spines on +X arm (viewer's right in Front view)
    ((X > 0) & (Y >= 51.6) & (Y < 53.2) & (AZ < 0.9) & ((np.abs(X - 18.5) < 0.8) | (np.abs(X - 21.5) < 0.8)))
)
put(m_aspines, YLW_L, st=False, p=p_ca, l=5); keep[m_aspines] = True

# Small Separated-Petal Pink Flower on Top of Dummy's RIGHT Cactus Arm (-X = -20.0, Y in [50.0..53.4], Z = 0)
fx_r = X + 20.0
m_af_petals = np.zeros(n, bool)
for ang_deg in range(0, 360, 60):
    ar = math.radians(ang_deg)
    px_c = -20.0 + 2.2 * math.cos(ar); pz_c = 2.2 * math.sin(ar)
    m_af_petals |= (np.abs(X - px_c) < 0.95) & (np.abs(Z - pz_c) < 0.95) & (Y >= 50.0) & (Y < 52.0)
m_af_center = (X < 0) & (np.abs(fx_r) < 1.2) & (AZ < 1.2) & (Y >= 50.0) & (Y < 53.4)
put(m_af_petals, PNK, p=newid(), l=5); keep[m_af_petals] = True
put(m_af_petals & (Y >= 51.0), PNK_L, p=NEXT[0], l=5)
put(m_af_center, YLW_L, p=NEXT[0], l=6); keep[m_af_center] = True

# ================================================================
# 6. RIBBED SAGUARO CACTUS HEAD + VERTICAL WHITE EYES + PINK FLOWER CROWN (Y = 47.5..64.0)
# ================================================================
m_head = (Y >= 47.5) & (Y < 59.6) & (AX < 7.6) & (AZ < 7.2) & ~((AX > 6.0) & (AZ > 5.6))
p_hd = newid()
put(m_head, GRN, p=p_hd, l=5)
put(m_head & (Y >= 57.8), GRN_L, p=p_hd, l=5)
# Vertical Cactus Rib Flutes around all 4 sides of the head
h_rib = ((AZ >= 5.6) & ((np.abs(AX - 2.4) < 0.48) | (np.abs(AX - 5.0) < 0.48) | (AX < 0.45))) | \
        ((AX >= 6.0) & ((np.abs(AZ - 2.2) < 0.48) | (np.abs(AZ - 4.6) < 0.48) | (AZ < 0.45)))
put(m_head & h_rib & (Y < 58.5), GRN_D, p=p_hd, l=5)
put(m_head & ~h_rib & (Z < -5.8) & (Y >= 49.0) & (Y < 58.0), GRN_L, p=p_hd, l=5)

# Two Vertical White Pill Eyes on Front of Cactus Head (Front & 3/4 Hero: |X| in [1.6..3.2], Y in [49.5..54.2])
m_eyes = (AX >= 1.6) & (AX < 3.2) & (Y >= 49.5) & (Y < 54.2) & (Z >= -7.6) & (Z < -6.2)
put(m_eyes, CRM_L, st=False, p=newid(), l=6); keep[m_eyes] = True

# Protruding Yellow Cactus Spines on Left & Right Sides of Head (|X| in [7.5..9.0])
m_hspines = (AX >= 7.5) & (AX < 9.0) & (AZ < 0.85) & ((np.abs(Y - 51.2) < 0.85) | (np.abs(Y - 55.8) < 0.85))
put(m_hspines, YLW_L, st=False, p=p_hd, l=6); keep[m_hspines] = True

# 6-Petal Separated Blocky Pink Flower Crown + Tall Yellow Stamen Cube (Flower Crown Detail: Y in [59.4..64.6])
m_fpetals = np.zeros(n, bool)
for ang_deg in range(0, 360, 60):
    ar = math.radians(ang_deg)
    px_c = 4.0 * math.cos(ar); pz_c = 4.0 * math.sin(ar)
    m_fpetals |= (np.abs(X - px_c) < 1.45) & (np.abs(Z - pz_c) < 1.45) & (Y >= 59.4) & (Y < 62.2)

p_fl = newid()
put(m_fpetals, PNK, p=p_fl, l=6); keep[m_fpetals] = True
put(m_fpetals & (Y >= 61.0), PNK_L, p=p_fl, l=6)
put(m_fpetals & (Y < 60.2), PNK_D, p=p_fl, l=6)
# Tall Bright Yellow Cube Stamen Center rising clearly above the Pink Petals (Y in [59.4..64.5], touching inner edge of petals!)
m_fcenter = (AX < 2.6) & (AZ < 2.6) & (Y >= 59.4) & (Y < 61.2) | ((AX < 2.1) & (AZ < 2.1) & (Y >= 59.4) & (Y < 64.5))
put(m_fcenter, YLW_L, p=p_fl, l=7); keep[m_fcenter] = True
put(m_fcenter & (Y < 61.5), YLW, p=p_fl, l=7)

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
    GRN_D, GRN, GRN_L,
    YLW_L, YLW,
    PNK_L, PNK, PNK_D,
    RED_L, RED,
    CRM_L, TAN_L, TAN,
    WD_L, WD, WD_D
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

    cen = (0, 32, 0); D = 122
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', -90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=72)
    for nm, a in (('rest_34', (cen, D, -32, 14)), ('rest_front', (cen, D, 0, 8)), ('rest_side', (cen, D, -90, 8)), ('rest_back', (cen, D, 180, 8)),
                  ('head34', ((0, 58, 0), 32, -22, 16)), ('face', ((0, 36, -4), 32, 0, 4)), ('footfront', ((10, 27, 0), 28, 90, 6))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

RIG = [
    ('root', None, (0, 0, 0), (0, 10, 0)),
    ('post', 'root', (0, 10, 0), (0, 22, 0)),
    ('torso', 'post', (0, 22, 0), (0, 47, 0)),
    ('head', 'torso', (0, 47, 0), (0, 63, 0)),
    ('armL', 'torso', (10, 38, 0), (20, 52, 0)),
    ('armR', 'torso', (-10, 38, 0), (-20, 51, 0)),
]
OVR = [
    (solid & (Y < 12.2), 'root'),
    (solid & (Y >= 12.2) & (Y < 22.0) & (AX < 4.5), 'post'),
    (solid & (Y >= 16.0) & (Y < 47.5) & (AX <= 13.8) & ~((AX > 11.2) & (Y >= 35.0)), 'torso'),
    (solid & (Y >= 47.5) & (AX < 10.0), 'head'),
    (solid & (X > 10.6) & (Y >= 35.0), 'armL'),
    (solid & (X < -10.6) & (Y >= 35.0), 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (5, 0, -3), 'head': (6, 0, 4), 'armL': (0, 0, 5), 'armR': (0, 0, -5)},
                 render='render' in argv)
print('BL_OK')
