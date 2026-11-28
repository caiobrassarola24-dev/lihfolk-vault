# Ninja Training Dummy - First World Training Dummy (stud-voxel brick pipeline).
# Reference = user concept sheet "NINJA TRAINING DUMMY" (3/4 HERO, FRONT, RIGHT, BACK, LEFT + 3 KEY DETAILS).
# GLOW: subtle
# Design coords: x right (= dummy's LEFT), y up, z back (front = -z). 1 voxel = 1 unit (= 2.5 studs in game).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', '..', 'scripts'), os.path.expanduser('~/.claude/skills/lihfolk-stud-voxel/scripts')) if os.path.exists(os.path.join(p, 'brick_rig.py'))))
import brick_rig
OUT = os.path.join(HERE, 'out_' + os.path.splitext(os.path.basename(__file__))[0]); REN = os.path.join(OUT, 'render'); os.makedirs(REN, exist_ok=True)
ID = 'NinjaTrainingDummy'
STUD_PNG = os.path.join(HERE, '..', '..', 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-26, 26], Y in [0, 66], Z in [-16, 16]
lo = np.array((-26.0, -0.5, -16.0)); hi = np.array((26.0, 65.5, 16.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours - matched to "PALETTE (FIRST WORLD)" in Ninja Training Dummy sheet)
WD_L, WD_M        = hx('f4d09c'), hx('d9a668')                      # Light wood plinth & ninja skin tone
WD, WD_D          = hx('965e32'), hx('663c1b')                      # Dark wood post, cross-arms & base corners
GRY_L, GRY, GRY_D = hx('d8dce4'), hx('969aa4'), hx('60636c')        # Gray stone base, silver forehead plate & shurikens
BLK_L, BLK, BLK_D = hx('424450'), hx('2a2b33'), hx('16171c')        # Charcoal-black ninja hood, mask & shoulder armor
BLU_L, BLU, BLU_D = hx('5c6e8c'), hx('42516a'), hx('2b3648')        # Slate-blue ninja gi tunic & lower skirt
RED_L, RED        = hx('d43b36'), hx('9e2422')                      # Crimson headband, obi belt & target rings
WRP_L             = hx('f6ecda')                                    # Cream forearm cloth wraps & target white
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

def shuriken_xy(xc, yc, rad=2.4):
    """Crisp 4-pointed voxel star shuriken in X-Y plane centered on exact voxel center (xc, yc)."""
    dx = np.abs(X - xc); dy = np.abs(Y - yc)
    star = ((dx < 0.45) & (dy < rad)) | ((dy < 0.45) & (dx < rad)) | ((dx < 1.35) & (dy < 1.35))
    hole = (dx < 0.45) & (dy < 0.45)
    return star, hole

# ================================================================
# 1. DOJO GRAY-STONE & WOOD MEANDER PEDESTAL BASE (Y = 0..11.4)
# ================================================================
m_b1 = (Y >= -0.5) & (Y < 6.6) & (AX < 13.6) & (AZ < 11.2) & ~((AX > 12.6) & (AZ > 10.2))
p_b1 = newid()
put(m_b1, GRY, p=p_b1, l=1); keep[m_b1] = True
put(m_b1 & (Y >= 5.2), GRY_L, p=p_b1, l=1)
put(m_b1 & (Y < 1.2), GRY_D, p=p_b1, l=1)
# Warm Wood Corner Pillars on Tier 1 Base (3/4 HERO & FRONT VIEW)
m_b1_wood_corn = m_b1 & (Y >= 1.2) & (Y < 5.4) & (AX >= 10.4) & (AZ >= 8.0)
put(m_b1_wood_corn, WD_M, p=p_b1, l=2); keep[m_b1_wood_corn] = True
put(m_b1_wood_corn & (Y < 2.5), WD, p=p_b1, l=2)

# Recessed Dark-Stone Side Panels with Carved Gray Greek Meander Squares
m_b1_pan_fb = (Y >= 1.2) & (Y < 5.4) & (AX < 10.4) & (AZ >= 9.6) & (AZ < 11.2)
m_b1_pan_lr = (Y >= 1.2) & (Y < 5.4) & (AZ < 8.0)  & (AX >= 12.0) & (AX < 13.6)
put(m_b1_pan_fb | m_b1_pan_lr, GRY_D, p=p_b1, l=1)
m_meand_fb = m_b1_pan_fb & (AZ >= 10.2) & meander_row_x(3.3, (-6.6, -2.2, 2.2, 6.6))
m_meand_lr = m_b1_pan_lr & (AX >= 12.6) & meander_row_z(3.3, (-4.6, 0.0, 4.6))
put(m_meand_fb | m_meand_lr, GRY, p=p_b1, l=2); keep[m_meand_fb | m_meand_lr] = True

# Tier 2: Gray Stone & Light Wood Step (Y in [6.6..9.4]) + Tier 3: Light Wood Post Collar (Y in [9.4..11.4])
m_b2 = (Y >= 6.6) & (Y < 9.4) & (AX < 10.8) & (AZ < 8.8) & ~((AX > 9.6) & (AZ > 7.6))
put(m_b2, GRY, p=newid(), l=2)
put(m_b2 & (Y >= 8.2), GRY_L, p=NEXT[0], l=2)

m_b3 = (Y >= 9.4) & (Y < 11.4) & (AX < 6.8) & (AZ < 6.2) & ~((AX > 5.8) & (AZ > 5.2))
put(m_b3, WD_L, p=newid(), l=3); keep[m_b3] = True
put(m_b3 & (Y < 10.2), WD_M, p=NEXT[0], l=3)

# ================================================================
# 2. WOODEN POST + SLATE-BLUE GI SKIRT WITH SILVER HOOK TRIM + RED OBI BELT & HANGING SHURIKEN (Y = 11.4..32.0)
# ================================================================
m_post = (Y >= 11.4) & (Y < 20.5) & (AX < 3.6) & (AZ < 3.6) & ~((AX > 2.8) & (AZ > 2.8))
p_pst = newid()
put(m_post, WD, p=p_pst, l=2)
put(m_post & ((np.abs(X) < 0.45) | (Y > 17.5)), WD_D, p=p_pst, l=2)

# Slate-Blue Ninja Gi Lower Skirt Flaps with Split Front/Back & Silver Meander Corner Trim (BELT & TAB detail: Y in [17.8..28.2])
gi_notch = ((AX < 1.1) & (Y < 23.5)) | ((np.abs(AX - 5.2) < 0.8) & (Y < 19.2))
m_giskirt = (Y >= 17.8) & (Y < 28.2) & (AX < 9.2) & (AZ < 6.2) & ~((AX > 8.0) & (AZ > 5.0)) & ~gi_notch
p_gs = newid()
put(m_giskirt, BLU, p=p_gs, l=3); keep[m_giskirt] = True
# Pleat grooves on gi skirt
put(m_giskirt & ((np.abs(AX - 3.6) < 0.45) | (np.abs(AX - 6.8) < 0.45)), BLU_D, p=p_gs, l=3)
put(m_giskirt & (Y >= 24.5), BLU_L, p=p_gs, l=3)
# Silver/Gray Greek Hook Trim along Bottom Outer Corners of Gi Skirt (BELT & TAB detail & BACK VIEW: |X| in [4.5..8.8], Y in [18.2..21.5])
m_gi_trim = m_giskirt & (Y < 21.5) & (AX >= 4.2) & (
    (Y < 19.2) | ((AX >= 6.8) & (Y < 21.4)) | ((Y >= 20.4) & (AX >= 5.2) & (AX < 7.6))
)
put(m_gi_trim, GRY_L, p=p_gs, l=4); keep[m_gi_trim] = True

# Double-Wrapped Red Obi Belt + Hanging Front Sash Knot (BELT & TAB detail: Y in [27.4..32.0])
belt_y0 = 27.4 - 0.08 * X
belt_y1 = 31.8 - 0.08 * X
m_belt = (Y >= belt_y0) & (Y < belt_y1) & (AX < 9.5) & (AZ < 6.6) & ~((AX > 8.2) & (AZ > 5.3))
p_bl = newid()
put(m_belt, RED, p=p_bl, l=4); keep[m_belt] = True
put(m_belt & (Y >= belt_y0 + 2.4), RED_L, p=p_bl, l=4)
put(m_belt & (np.abs(Y - (belt_y0 + 2.2)) < 0.42), WD_D, p=p_bl, l=4)

# Red Obi Belt Knot & Hanging Sash Tails on Front-Left (+X in [0.2..4.6], Y in [16.8..29.5], Z in [-7.6..-5.2])
m_bknot  = (X >= 1.0) & (X < 4.5) & (Y >= 26.2) & (Y < 29.8) & (Z >= -7.6) & (Z < -5.2)
m_btail1 = (X >= 1.5) & (X < 4.3) & (Y >= 16.8) & (Y < 26.5) & (Z >= -7.4) & (Z < -5.2)
m_btail2 = (X >= 0.0) & (X < 2.4) & (Y >= 23.2) & (Y < 27.6) & (Z >= -7.8) & (Z < -5.5)
put(m_bknot | m_btail1 | m_btail2, RED_L, p=p_bl, l=5); keep[m_bknot | m_btail1 | m_btail2] = True
put(m_btail1 & (Y < 19.5), RED, p=p_bl, l=5)

# Hanging 4-Point Silver Shuriken on a Tan Cord next to Belt Knot (BELT & TAB detail: centered on exact voxel X=5.5, Y=21.0!)
m_scord = (np.abs(X - 5.5) < 0.45) & (Y >= 22.5) & (Y < 28.0) & (Z >= -7.2) & (Z < -5.5)
put(m_scord, WD_M, p=p_bl, l=5); keep[m_scord] = True
sh_star, sh_hole = shuriken_xy(5.5, 21.0, rad=2.4)
m_bshur = sh_star & ~sh_hole & (Z >= -7.6) & (Z < -5.6)
put(m_bshur, GRY_L, p=newid(), l=6); keep[m_bshur] = True
put(sh_hole & (Z >= -7.4) & (Z < -5.6), BLK_D, p=NEXT[0], l=6)

# ================================================================
# 3. SLATE-BLUE GI TORSO + TARGET + BANDAGE-WRAPPED ARMS + BLACK SHOULDER PADS + BACK SHURIKEN CAPE (Y = 31.2..46.8)
# ================================================================
m_torso = (Y >= 31.2) & (Y < 45.2) & (AX < 8.8) & (AZ < 5.8) & ~((AX > 7.6) & (AZ > 4.6))
p_tr = newid()
put(m_torso, BLU, p=p_tr, l=3)
put(m_torso & (Y >= 41.5), BLU_L, p=p_tr, l=3)
put(m_torso & (AZ > 4.6) & (AX > 5.5), BLU_D, p=p_tr, l=3)

# Front Circular/Octagonal Red & Cream Bullseye Target (centered at X=0, Y=37.4, Z in [-7.4, -5.4])
ty_t = Y - 37.4
r_tgt = np.sqrt(X ** 2 + ty_t ** 2)
m_tgt = (r_tgt < 5.8) & (Z >= -7.3) & (Z < -5.3)
p_tg = newid()
put(m_tgt, WRP_L, p=p_tg, l=5); keep[m_tgt] = True
put(m_tgt & (((r_tgt >= 3.4) & (r_tgt < 5.0)) | ((r_tgt >= 1.1) & (r_tgt < 2.4))), RED_L, p=p_tg, l=5)

# Horizontal Wooden Cross-Arms + Cream Bandage Wraps around Forearms (SHOLDER WRAPS detail: |X| in [8.6..21.5], Y in [34.8..40.0])
ay_arm = np.abs(Y - 37.4)
m_arms = (AX >= 8.6) & (AX < 21.5) & (ay_arm < 2.5) & (AZ < 2.5) & ~((ay_arm > 1.8) & (AZ > 1.8))
p_ar = newid()
put(m_arms, WD, p=p_ar, l=3)
put(m_arms & (Y >= 38.6), WD_M, p=p_ar, l=3)
put(m_arms & (Y < 35.8), WD_D, p=p_ar, l=3)

# Thick Cream Cloth Bandage Wraps on Forearms (SHOLDER WRAPS detail: |X| in [12.0..19.5], leaving ~1.8 bricks of dark wood tip!)
m_arm_wraps = (AX >= 12.0) & (AX < 19.5) & (ay_arm < 2.9) & (AZ < 2.9) & ~((ay_arm > 2.1) & (AZ > 2.1))
put(m_arm_wraps, WRP_L, p=p_ar, l=4); keep[m_arm_wraps] = True
wrap_line = (np.abs((AX - 14.5) + 0.32 * (Y - 37.4)) < 0.48) | (np.abs((AX - 17.0) - 0.32 * (Y - 37.4)) < 0.48)
put(m_arm_wraps & wrap_line, WD_L, p=p_ar, l=4)

# 2-Tiered Charcoal-Black Shinobi Shoulder Armor Pads (SHOLDER WRAPS detail: |X| in [8.0..16.8], Y in [39.6..46.8])
sh_step = np.where(AX < 12.6, 0.0, 2.2)
sh_y0 = 41.2 - sh_step
sh_y1 = 46.6 - sh_step
m_pauld = (AX >= 8.0) & (AX < 16.8) & (Y >= sh_y0) & (Y < sh_y1) & (AZ < 6.0) & ~((AX > 15.6) & (AZ > 4.6))
p_pl = newid()
put(m_pauld, BLK, p=p_pl, l=5); keep[m_pauld] = True
put(m_pauld & (Y >= sh_y1 - 1.6), BLK_L, p=p_pl, l=5)
put(m_pauld & (Y < sh_y0 + 1.2), BLK_D, p=p_pl, l=5)

# Back V-Pointed Gi Collar/Cape with Silver Border & 4-Point Silver Shuriken Emblem (BACK VIEW: |X| < 7.6, Y in [31.5..45.2], Z in [5.4..7.4])
bgi_bot = 31.8 + AX * 1.15
m_bgi = (AX < 7.6) & (Y >= bgi_bot) & (Y < 45.2) & (Z >= 5.4) & (Z < 7.4)
p_bg = newid()
put(m_bgi, BLU, p=p_bg, l=5); keep[m_bgi] = True
put(m_bgi & (Y < bgi_bot + 1.6), GRY_L, p=p_bg, l=5)
# 4-Point Silver Shuriken Emblem in Center of Back Gi Panel (BACK VIEW: centered on exact voxel X=0.5, Y=40.0!)
bsh_star, bsh_hole = shuriken_xy(0.5, 40.0, rad=2.4)
put(m_bgi & (Z >= 6.4) & bsh_star & ~bsh_hole, GRY_L, p=p_bg, l=6); keep[m_bgi & bsh_star] = True
put(m_bgi & (Z >= 6.4) & bsh_hole, BLU_D, p=p_bg, l=6)

# ================================================================
# 4. CHARCOAL-BLACK NINJA HOOD & MASK + TAN FACE OPENING WITH INVERTED-L EYES + RED HEADBAND & FOREHEAD PLATE (Y = 45.2..64.2)
# ================================================================
# Rounded Charcoal-Black Ninja Hood & Lower Face Mask (HEAD / HOOD detail: Y in [45.2..63.8], |X| < 7.8, |Z| < 7.4)
hood_tap = np.clip((Y - 58.5) * 0.55, 0.0, 3.2)
m_hood = (Y >= 45.2) & (Y < 63.8) & (AX < (7.8 - hood_tap)) & (AZ < (7.4 - hood_tap)) & \
         ~((AX > (6.4 - hood_tap)) & (AZ > (6.0 - hood_tap)))
p_hd = newid()
put(m_hood, BLK, p=p_hd, l=5); keep[m_hood] = True
put(m_hood & (Y >= 60.0), BLK_L, p=p_hd, l=5)
put(m_hood & ((Y < 47.0) | ((Y >= 50.2) & (Y < 51.4) & (Z < -5.5))), BLK_D, p=p_hd, l=5)

# Recessed Warm-Tan Face Opening + Two Black Inverted-L Ninja Eyes (HEAD / HOOD detail: Y in [51.4..55.6], |X| < 5.2)
kind[(Y >= 51.4) & (Y < 55.6) & (AX < 5.0) & (Z >= -7.6) & (Z < -5.8)] = 0
m_face_skin = (Y >= 51.2) & (Y < 55.8) & (AX < 5.2) & (Z >= -6.2) & (Z < -4.2)
put(m_face_skin, WD_L, st=False, p=p_hd, l=5); keep[m_face_skin] = True
# Black Inverted-L Eyes (vertical pupil bar |X| in [1.6..3.2], Y in [51.6..54.6] + top outer brow tick |X| in [2.6..4.0], Y in [53.8..54.8])
m_neyes = (Z >= -6.4) & (Z < -4.2) & (
    ((AX >= 1.6) & (AX < 3.0) & (Y >= 51.4) & (Y < 54.6)) |
    ((AX >= 2.6) & (AX < 4.0) & (Y >= 53.6) & (Y < 54.6))
)
put(m_neyes, BLK_D, st=False, p=p_hd, l=6); keep[m_neyes] = True

# Crimson Red Ninja Headband + Silver Metal Forehead Plate with 4-Point Black Shuriken Icon (HEAD / HOOD detail: Y in [55.5..59.4])
m_hband = (Y >= 55.5) & (Y < 59.4) & (AX < 8.2) & (AZ < 7.8) & ~((AX > 6.8) & (AZ > 6.4))
p_hb = newid()
put(m_hband, RED_L, p=p_hb, l=6); keep[m_hband] = True
put(m_hband & (Y < 56.5), RED, p=p_hb, l=6)

# Silver Metal Forehead Plate (X in [-3.0..4.0], Y in [55.5..59.4], Z in [-8.4..-6.2])
m_fplate = (X >= -3.0) & (X < 4.0) & (Y >= 55.5) & (Y < 59.4) & (Z >= -8.4) & (Z < -6.2)
put(m_fplate, GRY_L, p=p_hb, l=7); keep[m_fplate] = True
# Crisp 1-Voxel-Thin 4-Point Black Shuriken Star Engraved on Forehead Plate (centered on exact voxel X=0.5, Y=57.0!)
dx_fp = np.abs(X - 0.5); dy_fp = np.abs(Y - 57.0)
fp_star = ((dx_fp < 0.45) & (dy_fp < 1.45)) | ((dy_fp < 0.45) & (dx_fp < 1.45))
put(m_fplate & (Z < -7.4) & fp_star, BLK_D, st=False, p=p_hb, l=7); keep[m_fplate & fp_star] = True

# Asymmetrical Flowing Red Headband Knot & Twin Ribbons on Dummy's Right Side (-X in [-13.8..-7.6], Y in [48.2..58.8])
# Viewer's left in 3/4 HERO & FRONT VIEW, and back-side in RIGHT/LEFT/BACK views!
m_hbknot = (X >= -10.5) & (X < -7.6) & (Y >= 55.2) & (Y < 58.6) & (Z >= -1.5) & (Z < 3.5)
# Upper shorter ribbon flaring out & back (X in [-13.6..-9.5], Y in [53.2..57.5], Z in [0.0..5.2])
rib1_y = 56.5 + (X + 9.5) * 0.45
m_hbrib1 = (X >= -13.6) & (X < -9.2) & (np.abs(Y - rib1_y) < 1.6) & (Z >= 0.0) & (Z < 4.8)
# Lower longer ribbon sweeping down & out (X in [-13.2..-9.0], Y in [48.2..55.5], Z in [-1.0..4.2])
rib2_x = -9.5 + (55.5 - Y) * (-0.38)
m_hbrib2 = (Y >= 48.2) & (Y < 55.6) & (np.abs(X - rib2_x) < 1.7) & (Z >= -0.8) & (Z < 3.8)
m_hbtails = m_hbknot | m_hbrib1 | m_hbrib2
put(m_hbtails, RED_L, p=p_hb, l=6); keep[m_hbtails] = True
put(m_hbtails & (Y < 51.5), RED, p=p_hb, l=6)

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
    WD_L, WD_M,
    WD, WD_D,
    GRY_L, GRY, GRY_D,
    BLK_L, BLK, BLK_D,
    BLU_L, BLU, BLU_D,
    RED_L, RED,
    WRP_L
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

    cen = (0, 32, 0); D = 122
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', -90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=72)
    for nm, a in (('rest_34', (cen, D, -32, 14)), ('rest_front', (cen, D, 0, 8)), ('rest_side', (cen, D, -90, 8)), ('rest_back', (cen, D, 180, 8)),
                  ('head34', ((0, 54, -2), 36, -18, 8)), ('face', ((-14, 39, -2), 30, -28, 14)), ('footfront', ((2, 24, -3), 34, -10, 6))):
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
    ('armL', 'torso', (9, 38, 0), (21, 38, 0)),
    ('armR', 'torso', (-9, 38, 0), (-21, 38, 0)),
]
OVR = [
    (solid & (Y < 11.5), 'root'),
    (solid & (Y >= 11.5) & (Y < 18.0) & (AX < 4.2), 'post'),
    (solid & (Y >= 16.5) & (Y < 45.2) & (AX <= 9.6), 'torso'),
    (solid & (Y >= 45.2), 'head'),
    (solid & (X > 9.0) & (Y >= 34.0) & (Y < 46.8), 'armL'),
    (solid & (X < -9.0) & (Y >= 34.0) & (Y < 46.8), 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (5, 0, -3), 'head': (6, 0, 4)},
                 render='render' in argv)
print('BL_OK')
