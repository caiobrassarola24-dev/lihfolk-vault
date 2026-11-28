# Ancient Stone Golem - Premium Training-Area Creature (stud-voxel brick pipeline).
# Reference = user concept sheet "ANCIENT STONE GOLEM" (FRONT, 3/4, SIDE, BACK, TOP + 4 detail close-ups).
# GLOW: subtle
# Design coords: x right (= golem's LEFT), y up, z back (front = -z). 1 voxel = 1 unit (= 2.5 studs in game).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', '..', 'scripts'), os.path.expanduser('~/.claude/skills/lihfolk-stud-voxel/scripts')) if os.path.exists(os.path.join(p, 'brick_rig.py'))))
import brick_rig
OUT = os.path.join(HERE, 'out_' + os.path.splitext(os.path.basename(__file__))[0]); REN = os.path.join(OUT, 'render'); os.makedirs(REN, exist_ok=True)
ID = 'AncientStoneGolem'
STUD_PNG = os.path.join(HERE, '..', '..', 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-38, 38], Y in [0, 62], Z in [-22, 24]
lo = np.array((-38.0, -0.5, -22.0)); hi = np.array((38.0, 61.5, 24.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours - matched to "COLOR PALETTE (GUIDE)")
ST_L, ST, ST_D, ST_S = hx('9b8ab8'), hx('786696'), hx('544470'), hx('33284a')  # ancient lavender-purple stone
GLD_L, GLD, GLD_D    = hx('ffda5c'), hx('e8a428'), hx('a86c14')                # antique gold trim, cuffs, crest & foot plates
RUN_Y, RUN_O         = hx('fff268'), hx('ffb81c')                              # glowing golden spiral runes & chest diamond
CRY_L, CRY, CRY_D    = hx('f294ff'), hx('d238ff'), hx('8e14b8')                # glowing magenta-purple crystal clusters
MOS_L, MOS_D         = hx('7ec838'), hx('4a881e')                              # ancient green moss & hanging vines
TAB_P, TAB_D         = hx('623288'), hx('3f1c5c')                              # back royal rune banner
GLOW = {2: hx('ffbe1e'), 3: hx('fff068'), 4: hx('dc38ff')}                     # 2/3: golden eyes/core/runes; 4: purple crystals

def put(m, rgb, k=1, st=True, p=0, l=0.0):
    col[m] = rgb; kind[m] = k; stud[m] = st; pid[m] = p; lvl[m] = l

def sd_cap(a, b, ra, rb, xs=AX):
    a = np.array(a, float); b = np.array(b, float); ab = b - a
    t = np.clip(((xs - a[0]) * ab[0] + (Y - a[1]) * ab[1] + (Z - a[2]) * ab[2]) / ab.dot(ab), 0, 1)
    d = np.sqrt((xs - a[0] - ab[0] * t) ** 2 + (Y - a[1] - ab[1] * t) ** 2 + (Z - a[2] - ab[2] * t) ** 2)
    return d - (ra + (rb - ra) * t)

def crystal(a, b, ra, rb):
    d = sd_cap(a, b, ra, rb)
    m = d <= 0
    put(m, CRY, p=newid(), l=7)
    put(m & (Y > 0.5 * (a[1] + b[1])), CRY_L, p=NEXT[0], l=7)
    put(m & (d < -0.55), GLOW[4], k=4, st=False, p=NEXT[0], l=7)

def spiral_rune_xy(xc, yc, r_half):
    """Boxy square-spiral rune ('回' / spiral pattern from Detail Preview 4) in the X-Y plane around (|X|=xc, Y=yc)."""
    dx = AX - xc; dy = Y - yc
    ax_d = np.abs(dx); ay_d = np.abs(dy)
    outer_ring = (np.maximum(ax_d, ay_d) >= r_half - 1.1) & (np.maximum(ax_d, ay_d) < r_half)
    inner_hook = (np.maximum(ax_d, ay_d) < r_half - 2.1) & (np.maximum(ax_d, ay_d) >= r_half - 3.1)
    gap_cut    = (dy < -r_half + 2.2) & (dx > 0.5) & (dx < r_half - 1.1)
    bridge     = (np.abs(dy + r_half - 2.1) < 0.65) & (dx >= -r_half + 2.1) & (dx < 0.8)
    return (outer_ring & ~gap_cut) | inner_hook | bridge

def spiral_rune_zy(zc, yc, r_half):
    """Boxy square-spiral rune in the Z-Y plane on the outer lateral face."""
    dz = Z - zc; dy = Y - yc
    az_d = np.abs(dz); ay_d = np.abs(dy)
    outer_ring = (np.maximum(az_d, ay_d) >= r_half - 1.1) & (np.maximum(az_d, ay_d) < r_half)
    inner_hook = (np.maximum(az_d, ay_d) < r_half - 2.1) & (np.maximum(az_d, ay_d) >= r_half - 3.1)
    return outer_ring | inner_hook

NEXT = [10]
def newid(): NEXT[0] += 1; return NEXT[0]

# ================================================================
# 1. WIDE PILLAR LEGS + GOLDEN TOE PLATES + FOOT PURPLE CRYSTALS + MOSS (Y = 0..22)
# ================================================================
lx = AX - 11.2
# Wide Stone Feet (Y in [0..6.5], |lx| < 6.4, Z in [-10.0, 6.5])
m_feet = (Y >= -0.5) & (Y < 6.5) & (np.abs(lx) < 6.4) & (Z >= -10.0) & (Z < 6.5) & ~((np.abs(lx) > 5.0) & (np.abs(Z + 1.8) > 6.8))
p_ft = newid()
put(m_feet, ST, p=p_ft, l=1)
put(m_feet & (Y >= 5.0), ST_L, p=p_ft, l=1)
put(m_feet & ((np.abs(lx) < 0.45) | (np.abs(Z + 2.0) < 0.45)), ST_D, p=p_ft, l=1)

# Golden Toe & Side Trim Plates along the base of the feet (Y in [0..3.6])
m_foot_gold = m_feet & (Y < 3.6) & ((Z < -8.2) | (np.abs(lx) > 5.0) | ((np.abs(lx - 3.2) < 1.1) & (Z < -6.5)) | ((np.abs(lx + 3.2) < 1.1) & (Z < -6.5)))
put(m_foot_gold, GLD, p=p_ft, l=2)
put(m_foot_gold & (Y >= 2.4), GLD_L, p=p_ft, l=2)

# Glowing Purple Crystal Cluster sprouting from top-front of each foot (FRONT & 3/4 views: |X|=12.2, Y=5.5..11.8, Z=-6.5)
crystal((12.4, 5.5, -6.5), (13.2, 11.8, -7.5), 2.2, 0.7)
crystal((10.5, 5.5, -6.2), (9.8,  9.5,  -7.0), 1.5, 0.6)

# Pillar Legs / Thighs (Y in [6.5..22.5], |lx| < 5.2, Z in [-6.8, 5.6])
m_legs = (Y >= 6.5) & (Y < 22.5) & (np.abs(lx) < 5.2) & (Z >= -6.8) & (Z < 5.6) & ~((np.abs(lx) > 4.0) & (np.abs(Z + 0.6) > 5.0))
p_lg = newid()
put(m_legs, ST, p=p_lg, l=2)
put(m_legs & ((np.abs(Y - 13.5) < 0.45) | (np.abs(lx) < 0.45)), ST_D, p=p_lg, l=2)
# Angled Golden Hip Band at top of thighs (Y in [18.5..21.8])
hip_band_y = 18.8 + 0.25 * lx
m_hip_gold = m_legs & (np.abs(Y - hip_band_y) < 1.35)
put(m_hip_gold, GLD, p=p_lg, l=3)
put(m_hip_gold & (Y >= hip_band_y), GLD_L, p=p_lg, l=3)
# Hanging Green Moss on inner/outer thigh joints (Y in [11.5..18.5])
m_leg_moss = m_legs & (Y >= 12.0) & (Y < 18.5) & (((lx < -3.2) & (Z < -3.5)) | ((lx > 3.4) & (np.abs(Z) < 2.5)))
put(m_leg_moss, MOS_D, p=newid(), l=3)
put(m_leg_moss & (Y >= 15.5), MOS_L, p=15, l=3)

# ================================================================
# 2. COLOSSAL STONE TORSO + BLAZING GOLDEN DIAMOND CHEST CORE + BACK RUNE BANNER (Y = 18..50)
# ================================================================
# Tapered titan stone torso: narrow waist (|X|<7.5 at Y=18..25) flaring to massive upper chest/back (|X|<13.5 at Y=30..48)
tx_w = np.interp(Y, [18, 25, 32, 46, 50], [6.8, 8.2, 13.5, 13.8, 10.5])
tz_w = np.interp(Y, [18, 25, 32, 46, 50], [5.4, 6.2,  8.8,  9.0,  7.2])
m_torso = (Y >= 18.0) & (Y < 50.0) & (AX < tx_w) & (AZ < tz_w) & ~((AX > tx_w - 1.8) & (AZ > tz_w - 1.8))
p_tr = newid()
put(m_torso, ST, p=p_tr, l=3)
put(m_torso & (Y >= 44.0), ST_L, p=p_tr, l=3)
put(m_torso & ((np.abs(X % 4.5) < 0.45) | (np.abs(Y % 4.5) < 0.45) | (np.abs(Z % 4.5) < 0.45)), ST_D, p=p_tr, l=3)

# Green Moss Vines hanging down right chest & shoulder-neck joints (FRONT & 3/4 Hero views: X in [-11.5..-6.0], Y in [34..49])
m_ch_moss = m_torso & (
    ((X < -6.0) & (X > -12.2) & (Y >= 34.5 + np.abs(X + 9.0) * 1.6) & (Z < -4.2)) |
    ((X > 6.5)  & (X < 12.2)  & (Y >= 40.0 + np.abs(X - 9.2) * 1.4) & (Z < -4.2)) |
    ((AX >= 6.8) & (AX < 12.5) & (Y >= 45.0) & (Z >= -5.0) & (Z < 3.5))
)
put(m_ch_moss, MOS_D, p=15, l=4)
put(m_ch_moss & (Y >= 42.5), MOS_L, p=15, l=4)

# GIANT BLAZING GOLDEN DIAMOND CHEST CORE (Detail Preview 2: centered at X=0, Y=32.5, Z in [-10.8, -7.2])
d_cdia = (AX / 7.0) + (np.abs(Y - 32.5) / 7.0)
m_cdia_frame = (d_cdia < 1.0) & (Z >= -10.4) & (Z < -7.0)
p_cd = newid()
put(m_cdia_frame, GLD, p=p_cd, l=5)
put(m_cdia_frame & (Y >= 32.5), GLD_L, p=p_cd, l=5)
put(m_cdia_frame & ((d_cdia > 0.82) & ((Y < 32.5) | (AX < 1.4) | (np.abs(Y - 32.5) < 1.4))), GLD_D, p=p_cd, l=5)
# Blazing Golden-Yellow Diamond Core inside Frame
m_cdia_glow = (d_cdia < 0.62) & (Z >= -10.8) & (Z < -7.5)
put(m_cdia_glow, RUN_O, p=p_cd, l=6)
put(m_cdia_glow & (d_cdia < 0.46), GLOW[3], k=3, st=False, p=newid(), l=7)

# BACK SHIELD-SHAPED PURPLE & GOLD RUNE BANNER (BACK VIEW: |X| < 7.8, Y in [20..45], Z in [7.5, 10.5])
ban_y_bot = 19.5 + AX * 0.95
m_bban = (AX < 7.6) & (Y >= ban_y_bot) & (Y < 45.2) & (Z >= 7.2) & (Z < 10.2)
p_bb = newid()
put(m_bban, TAB_P, p=p_bb, l=5)
put(m_bban & ((AX >= 6.0) | (Y < ban_y_bot + 1.6) | (Y >= 43.8)), GLD, p=p_bb, l=5)
# Glowing Diamond + Double Downward Chevron Rune in Center of Back Banner (BACK VIEW: centered at X=0, Y=35.5 & Y=29.0)
d_brun1 = AX + np.abs(Y - 36.5)
d_brun2 = np.abs((Y - 29.0) - (AX - 3.2))
m_brune = m_bban & (Z >= 8.8) & (
    ((d_brun1 >= 2.0) & (d_brun1 < 3.4)) |
    ((d_brun2 < 0.95) & (AX < 3.6) & (Y < 32.5))
)
put(m_brune, RUN_Y, p=p_bb, l=6)

# ================================================================
# 3. LOW-SET BLOCKY STONE HEAD + GOLDEN FOREHEAD CREST + GLOWING YELLOW EYES (Detail Preview 1)
# ================================================================
# Head sits forward between the massive shoulders: Y in [38.5..53.0], |X| < 7.2, Z in [-13.5, -2.0]
m_head = (Y >= 38.5) & (Y < 52.8) & (AX < 7.2) & (Z >= -13.5) & (Z < -2.0) & ~((AX > 5.8) & (Z < -12.0))
p_hd = newid()
put(m_head, ST, p=p_hd, l=5)
put(m_head & (Y >= 49.5), ST_L, p=p_hd, l=5)
put(m_head & ((Y < 40.5) | (np.abs(AX - 2.4) < 0.42) | (np.abs(Y - 46.5) < 0.42)), ST_D, p=p_hd, l=5)

# Heavy Furrowed Stone Brow & Central Nose Block (Detail Preview 1: Y in [42.0..50.4], Z in [-14.8, -11.5])
m_hnose = (AX < 2.2) & (Y >= 42.0) & (Y < 46.8) & (Z >= -14.6) & (Z < -12.0)
m_hbrow = (AX < 6.8) & (Y >= 46.5) & (Y < 50.4) & (Z >= -14.8) & (Z < -11.5) & ~((AX > 5.6) & (Y > 49.0))
put(m_hnose | m_hbrow, ST_L, p=p_hd, l=6)
put(m_hbrow & ((Y < 47.5) | ((AX < 0.75) & (Y >= 47.5) & (Z < -13.5))), ST_D, p=p_hd, l=6)

# Two Recessed Glowing Golden-Yellow Eyes (Detail Preview 1: |X| in [2.0..5.4], Y in [43.5..46.4], Z in [-13.8..-11.2])
m_ecav = (AX >= 1.9) & (AX < 5.5) & (Y >= 43.4) & (Y < 46.5) & (Z >= -13.8) & (Z < -11.2)
kind[m_ecav] = 0
m_eyes = (AX >= 2.1) & (AX < 5.3) & (Y >= 43.6) & (Y < 46.2) & (Z >= -12.8) & (Z < -10.5)
put(m_eyes, GLOW[3], k=3, st=False, p=newid(), l=7)

# Stepped Golden Forehead & Cranium Crest Ridge (Detail Preview 1 & TOP VIEW: |X| < 2.4, Y in [48.0..55.2], Z in [-14.6, 5.5])
m_gcrest = (AX < 2.4) & (
    ((Y >= 48.0) & (Y < 54.5) & (Z >= -14.6) & (Z < -10.5)) |
    ((Y >= 51.5) & (Y < 55.2) & (Z >= -12.5) & (Z < -2.0)) |
    ((Y >= 48.5) & (Y < 52.2) & (Z >= -4.0)  & (Z < 8.5))
)
put(m_gcrest, GLD, p=newid(), l=7)
put(m_gcrest & (Y >= 53.0), GLD_L, p=20, l=7)
put(m_gcrest & (AX < 0.9) & (Z < -13.5) & (np.abs(Y - 50.8) < 1.0), GLD_D, p=20, l=7)

# ================================================================
# 4. MASSIVE SHOULDER PAULDRONS + GORILLA FOREARMS WITH GOLDEN SPIRAL RUNES, MOSS & PURPLE CRYSTALS
# ================================================================
# Shoulder Pauldron Block centered at (|X| = 19.5, Y = 41.5, Z = -1.0)
sh_x = AX - 19.5
sh_z = Z + 1.0
m_shld = (np.abs(sh_x) < 6.2) & (Y >= 34.5) & (Y < 48.5) & (np.abs(sh_z) < 7.4) & ~((np.abs(sh_x) > 4.8) & (np.abs(sh_z) > 5.8))
p_sh = newid()
put(m_shld, ST, p=p_sh, l=5)
put(m_shld & (Y >= 46.5), ST_L, p=p_sh, l=5)
put(m_shld & ((np.abs(sh_x) < 0.45) | (np.abs(sh_z) < 0.45)), ST_D, p=p_sh, l=5)

# Thick Golden Trim Border around Bottom & Sides of Shoulder Pauldrons (Y in [34.5..37.2])
m_sh_gold = m_shld & ((Y < 37.0) | ((np.abs(sh_x - 4.8) < 1.2) & (Y < 44.0)))
put(m_sh_gold, GLD, p=p_sh, l=6)
put(m_sh_gold & (Y >= 35.8), GLD_L, p=p_sh, l=6)

# Glowing Golden Square-Spiral Rune ('回') on Front & Outer faces of Shoulder Pauldron (Detail Preview 4)
m_srune_f = m_shld & (sh_z < -5.5) & spiral_rune_xy(19.5, 42.0, 4.2)
m_srune_s = m_shld & (sh_x > 4.4)  & spiral_rune_zy(-1.0, 42.0, 4.2)
put(m_srune_f | m_srune_s, RUN_Y, p=p_sh, l=6)

# Green Moss Carpet on inner top of Shoulder + 3 Tall Glowing Purple Crystal Shards on Top (Detail Preview 3)
m_sh_moss = m_shld & (Y >= 44.5) & ((sh_x < 0.5) | (np.abs(sh_z - 3.0) < 2.5))
put(m_sh_moss, MOS_D, p=15, l=6)
put(m_sh_moss & (Y >= 46.8), MOS_L, p=15, l=6)
# 3 Purple Crystal Shards erupting from top of each shoulder
crystal((19.5, 46.5, -1.5), (21.5, 57.5, -2.5), 3.0, 0.8)
crystal((22.5, 45.5,  1.5), (25.2, 53.5,  2.5), 2.3, 0.7)
crystal((16.8, 46.5,  1.0), (15.5, 52.8,  1.8), 2.0, 0.7)

# Elbow Connector Joint (|X| = 22.8, Y in [28.5..35.5], Z = -1.5)
m_elbow = (np.abs(AX - 22.8) < 4.5) & (Y >= 28.5) & (Y < 35.5) & (np.abs(Z + 1.5) < 5.2)
put(m_elbow, ST_D, p=newid(), l=4)

# Colossal Gorilla Forearm & Stone Fist reaching down to Y = 3.5 (centered at |X| = 25.5, Y in [3.5..30.5], Z = -2.5)
fa_x = AX - 25.5
fa_z = Z + 2.5
m_forearm = (np.abs(fa_x) < 6.8) & (Y >= 3.5) & (Y < 30.5) & (np.abs(fa_z) < 7.4) & \
            ~((np.abs(fa_x) > 5.2) & (np.abs(fa_z) > 5.8)) & ~((Y < 6.5) & (np.abs(fa_x) > 5.0))
p_fa = newid()
put(m_forearm, ST, p=p_fa, l=5)
put(m_forearm & (Y >= 14.5) & (fa_z < -5.5), ST_L, p=p_fa, l=5)
# Curled Stone Finger Knuckle Grooves at bottom of Fist (Y in [3.5..14.0])
knuckle_seam = (Y < 14.0) & ((np.abs(Y - 13.5) < 0.55) | (np.abs(fa_x - 1.8) < 0.55) | (np.abs(fa_x + 1.8) < 0.55) | (Y < 5.5))
put(m_forearm & knuckle_seam, ST_D, p=p_fa, l=5)

# Thick Golden Forearm Cuff Band (Y in [24.8..28.2]) + Hanging Moss Vines + Purple Wrist Crystals
m_fa_gold = (np.abs(fa_x) < 7.2) & (Y >= 24.8) & (Y < 28.2) & (np.abs(fa_z) < 7.8) & ~((np.abs(fa_x) > 5.6) & (np.abs(fa_z) > 6.2))
put(m_fa_gold, GLD, p=p_fa, l=6)
put(m_fa_gold & (Y >= 26.8), GLD_L, p=p_fa, l=6)

# Green Moss Band & Hanging Vines on Upper Outer Forearm (Y in [21.5..31.0])
m_fa_moss = ((np.abs(fa_x) < 7.2) & (np.abs(fa_z) < 7.8) & (Y >= 27.8) & (Y < 30.8) & (fa_x > -2.0)) | \
            (m_forearm & (fa_x > 4.5) & (Y >= 19.0 + np.abs(fa_z) * 0.9) & (Y < 28.5))
put(m_fa_moss, MOS_D, p=15, l=6)
put(m_fa_moss & (Y >= 28.2), MOS_L, p=15, l=6)

# Glowing Purple Crystal Cluster on Top-Outer Wrist of Forearm (|X| = 27.5, Y = 29..36, Z = -2.5)
crystal((27.5, 29.0, -3.0), (29.5, 36.5, -3.8), 2.4, 0.7)
crystal((24.8, 29.0, -1.0), (24.2, 34.2, -0.5), 1.8, 0.6)

# Glowing Golden Square-Spiral Rune ('回') on Front & Outer faces of Forearm (Y centered at 19.2)
m_frune_f = m_forearm & (fa_z < -5.6) & spiral_rune_xy(25.5, 19.2, 4.4)
m_frune_s = m_forearm & (fa_x > 5.0)  & spiral_rune_zy(-2.5, 19.2, 4.4)
put(m_frune_f | m_frune_s, RUN_Y, p=p_fa, l=6)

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
col[dark & (kind == 1)] *= .80
col = np.clip(col, 0, 1)

PAL = np.array([
    ST_L, ST, ST_D, ST_S,
    GLD_L, GLD, GLD_D,
    RUN_Y, RUN_O,
    CRY_L, CRY, CRY_D,
    MOS_L, MOS_D,
    TAB_P, TAB_D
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
    b2.inputs['Emission Strength'].default_value = 4.5; gm.diffuse_color = cl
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
    sc.world = sc.world or bpy.data.worlds.new('W'); sc.world.color = (.75, .8, .9)
    for attr in ('use_gtao', 'use_raytracing'):
        try: setattr(sc.eevee, attr, True)
        except Exception: pass
    me = bpy.data.meshes.new('G'); s = 3000
    me.from_pydata([(-s, -s, -.5), (s, -s, -.5), (s, s, -.5), (-s, s, -.5)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new('Ground', me); sc.collection.objects.link(g)
    gm = bpy.data.materials.new('Gnd'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.26, .4, .2, 1)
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
        sc.render.film_transparent = False; keep = tuple(sc.world.color); sc.world.color = (0, 0, 0); sh.background_type = 'WORLD'
        body.color = (0, 0, 0, 1)
        sc.render.filepath = p[:-4] + '_glow.png'; bpy.ops.render.render(write_still=True)
        sc.world.color = keep; g.hide_render = False

    cen = (0, 28, 0); D = 132
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', -90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=78)
    for nm, a in (('rest_34', (cen, D, -32, 14)), ('rest_front', (cen, D, 0, 8)), ('rest_side', (cen, D, -90, 8)), ('rest_back', (cen, D, 180, 8)),
                  ('head34', ((0, 46, -8), 38, -20, 10)), ('face', ((0, 32.5, -6), 38, -12, 4)), ('footfront', ((-21, 44, -2), 42, -26, 12))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

RIG = [
    ('root', None, (0, 0, 0), (0, 20, 0)),
    ('torso', 'root', (0, 20, 0), (0, 48, 0)),
    ('head', 'torso', (0, 42, -6), (0, 54, -10)),
    ('armL', 'torso', (15, 42, -1), (26, 5, -2)),
    ('armR', 'torso', (-15, 42, -1), (-26, 5, -2)),
    ('legL', 'root', (11, 21, 0), (11, 0, -2)),
    ('legR', 'root', (-11, 21, 0), (-11, 0, -2)),
]
OVR = [
    (solid, 'torso'),
    (solid & (Y >= 38.5) & (AX < 8.5) & (Z < -1.5), 'head'),
    (solid & (X > 13.5), 'armL'),
    (solid & (X < -13.5), 'armR'),
    (solid & (X >= 4.0) & (X <= 18.0) & (Y < 22.0), 'legL'),
    (solid & (X <= -4.0) & (X >= -18.0) & (Y < 22.0), 'legR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'head': (8, 0, 0), 'armL': (-15, 0, 6), 'armR': (15, 0, -6)},
                 render='render' in argv)
print('BL_OK')
