# Straw Hat Training Dummy (stud-voxel brick pipeline) - Round 3.
# Reference = user concept sheet (3/4 Hero, Frente, Direita, Tras, Esquerda + 3 close-ups).
# GLOW: subtle
# Design coords: x right (= dummy's LEFT), y up, z back (front = -z). 1 voxel = 1 unit (= 2.5 studs in game).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', '..', 'scripts'), os.path.expanduser('~/.claude/skills/lihfolk-stud-voxel/scripts')) if os.path.exists(os.path.join(p, 'brick_rig.py'))))
import brick_rig
OUT = os.path.join(HERE, 'out_' + os.path.splitext(os.path.basename(__file__))[0]); REN = os.path.join(OUT, 'render'); os.makedirs(REN, exist_ok=True)
ID = 'TrainingDummy'

# Grid bounds: X in [-28, 28], Y in [0, 72], Z in [-18, 18]
lo = np.array((-28.0, -0.5, -18.0)); hi = np.array((28.0, 71.5, 18.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx, cy, cz, indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3)); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

# Palette colours (16 total - matched to the concept's "Paleta de Cores")
CRM_L, CRM_D = hx('f2e0c4'), hx('d4bc9a')                          # cream burlap tunic & target white
STR_L, STR, STR_D = hx('facc48'), hx('e5a530'), hx('b87b1e')       # straw hat, neck ruff & shoulder rope braids
RED_L, RED_D = hx('e22c2c'), hx('9e1818')                          # target rings, hat ribbon, ragged red under-skirt
WD_L, WD, WD_D = hx('cc8b52'), hx('a56835'), hx('754520')          # wood: head, arms, post, back X-straps
ST_L, ST, ST_D, ST_S = hx('aeb6c8'), hx('767d8e'), hx('545968'), hx('323540')  # steel cuffs, bolts & stone base
GRS_L, GRS_D = hx('86da42'), hx('54a226')                          # grass tufts on stone base
GLOW = {}

def put(m, rgb, k=1, st=True, p=0, l=0.0):
    col[m] = rgb; kind[m] = k; stud[m] = st; pid[m] = p; lvl[m] = l

def h3(a, b, c, s=1.0):
    v = np.sin(np.floor(a / s) * 12.9898 + np.floor(b / s) * 78.233 + np.floor(c / s) * 37.719) * 43758.5453
    return v - np.floor(v)

NEXT = [10]
def newid(): NEXT[0] += 1; return NEXT[0]

# ================================================================
# 1. STONE PEDESTAL BASE (Y = 0..7) + KEYSTONE + BOLTS + GRASS TUFTS
# ================================================================
m_base1 = (Y > -0.5) & (Y < 4.0) & (AX < 14.5) & (AZ < 11.5) & ~((AX > 12.5) & (AZ > 9.5))
p_b1 = newid()
put(m_base1, ST, p=p_b1, l=1)
put(m_base1 & (Y < 1.0), ST_D, p=p_b1, l=1)
put(m_base1 & (Y >= 3.0) & (Y < 4.0), ST_L, p=p_b1, l=1)
put(m_base1 & ((np.abs((X + 3.0) % 6) < 0.45) | (np.abs((Z + 3.0) % 6) < 0.45)), ST_D, p=p_b1, l=1)

m_base2 = (Y >= 4.0) & (Y < 7.0) & (AX < 11.5) & (AZ < 9.2) & ~((AX > 9.5) & (AZ > 7.2))
p_b2 = newid()
put(m_base2, ST, p=p_b2, l=2)
put(m_base2 & (Y >= 6.0), ST_L, p=p_b2, l=2)
put(m_base2 & ((np.abs(X % 5.5) < 0.4) | (np.abs(Z % 5.5) < 0.4)), ST_D, p=p_b2, l=2)

# Front & Back center keystone plates (Y = 0..6.5, |X| < 4.6) + 2 square rivets
m_key = (Y > -0.5) & (Y < 6.5) & (AX < 4.6) & (AZ > 8.0) & (AZ < 12.2)
p_key = newid()
put(m_key, ST_D, p=p_key, l=3)
put(m_key & (Y >= 5.2), ST, p=p_key, l=3)
m_kbolts = (Y > 2.2) & (Y < 4.0) & (np.abs(AX - 2.0) < 0.85) & (AZ >= 11.5) & (AZ < 12.8)
put(m_kbolts, ST_L, p=newid(), l=4)

# Green grass tufts on the left/right stone ledges (Y = 4..10)
GRASS_CLUSTERS = [
    (-12.2, -6.2, 4.0, 5.0), (-10.8, -5.2, 4.0, 3.6), (-12.2, -4.8, 4.0, 2.8),
    (12.2, -6.2, 4.0, 5.0),  (10.8, -5.2, 4.0, 3.6),  (12.2, -4.8, 4.0, 2.8),
    (-12.2, 6.2, 4.0, 4.5),  (-10.8, 5.2, 4.0, 3.2),
    (12.2, 6.2, 4.0, 4.5),   (10.8, 5.2, 4.0, 3.2),
    (-9.2, -7.8, 7.0, 3.5),  (9.2, -7.8, 7.0, 3.5),
    (-9.2, 7.8, 7.0, 3.2),   (9.2, 7.8, 7.0, 3.2),
]
p_grs = newid()
for gx, gz, gy0, gh in GRASS_CLUSTERS:
    mg = (np.abs(X - gx) < 0.85) & (np.abs(Z - gz) < 0.85) & (Y >= gy0) & (Y < gy0 + gh)
    put(mg, GRS_D, p=p_grs, l=4)
    put(mg & (Y >= gy0 + gh * 0.45), GRS_L, p=p_grs, l=4)

# ================================================================
# 2. WOODEN POST BASE COLLAR (Y = 7..11) + CENTRAL POST (Y = 11..25)
# ================================================================
m_wbase = (Y >= 7.0) & (Y < 11.0) & (AX < 7.2) & (AZ < 6.2) & ~((AX > 6.0) & (AZ > 5.0))
p_wb = newid()
put(m_wbase, WD, p=p_wb, l=3)
put(m_wbase & ((Y >= 9.8) | (Z < -4.8)), WD_L, p=p_wb, l=3)
put(m_wbase & ((np.abs(AX - 2.4) < 0.38) | (Y < 7.8)), WD_D, p=p_wb, l=3)
m_wb_bolts_fb = (Y > 8.2) & (Y < 9.8) & (np.abs(AX - 3.2) < 0.85) & (AZ >= 5.8) & (AZ < 6.9)
m_wb_bolts_lr = (Y > 8.2) & (Y < 9.8) & (np.abs(AZ - 2.4) < 0.85) & (AX >= 6.8) & (AX < 7.9)
put(m_wb_bolts_fb | m_wb_bolts_lr, ST_D, p=newid(), l=4)

# Central vertical wooden post: Y = 11..26, |X| < 3.8, |Z| < 3.8
m_post = (Y >= 11.0) & (Y < 26.0) & (AX < 3.8) & (AZ < 3.8) & ~((AX > 3.0) & (AZ > 3.0))
p_post = newid()
put(m_post, WD, p=p_post, l=2)
put(m_post & (Z < -2.6) & (AX < 2.4) & (Y < 18.5), WD_L, p=p_post, l=2)
put(m_post & ((np.abs(X - 1.2) < 0.35) | (np.abs(X + 1.2) < 0.35)), WD_D, p=p_post, l=2)
put(m_post & (Y >= 18.5), WD_D, p=p_post, l=2)

# ================================================================
# 3. TATTERED RED UNDER-CLOTH / SKIRT (Y = 17.5..27.5)
# ================================================================
m_sk_outer = (AX < 8.0) & (AZ < 6.6) & ~((AX > 6.8) & (AZ > 5.4))
m_sk_inner = (AX < 6.6) & (AZ < 5.2)
ang_sk = np.arctan2(Z, X)
strip_id = np.floor((ang_sk + math.pi) / (2 * math.pi / 28))
sh = h3(strip_id, 5.0, 2.0, 1.0)
y_bot_outer = 17.5 + np.floor(sh * 5.0)
strip_gap = ((np.floor((X + Z) / 1.8) % 4) == 0) & (Y < 21.5)
m_skirt = m_sk_outer & (Y >= y_bot_outer) & (Y < 27.0) & ~strip_gap
p_sk = newid()
put(m_skirt, RED_L, p=p_sk, l=3)
m_skirt_in = m_sk_inner & (Y >= 19.5) & (Y < 27.0)
put(m_skirt_in & ~m_skirt, RED_D, p=p_sk, l=3)
put(m_skirt & ((Y < y_bot_outer + 0.9) | (Y > 24.2) | (Z > 4.5)), RED_D, p=p_sk, l=3)

# ================================================================
# 4. TORSO: WOODEN SHOULDER CORE + CREAM BURLAP TUNIC (Y = 23.5..45.2) + FRONT BULLSEYE TARGET + BACK X-ROPE
# ================================================================
# Inner wooden shoulder/torso block (visible at top-left/right corners of the cream vest in Close-up 2 & 3)
m_torso_wood = (Y >= 26.0) & (Y < 45.2) & (AX < 9.4) & (AZ < 6.6) & ~((AX > 8.2) & (AZ > 5.4))
put(m_torso_wood, WD, p=newid(), l=3)

tunic_col_id = np.floor((X + 16.0) / 2.0) + np.floor((Z + 16.0) / 2.0) * 19
th = h3(tunic_col_id, 3.0, 7.0, 1.0)
y_tunic_bot = 23.5 + np.floor(th * 3.0)
# Cream tunic covers front, back, and sides cleanly; slightly notched at top shoulder corners so wood frame peeks out
tx_lim = np.where(Y > 42.5, 8.8, 9.5)
tz_lim = np.where(Y > 43.2, 6.8, 7.5)
m_tunic = (Y >= y_tunic_bot) & (Y < 45.0) & (AX < tx_lim) & (AZ < tz_lim) & ~((AX > tx_lim - 1.4) & (AZ > tz_lim - 1.4))
m_notch_L = (X < -6.8) & (Y < 27.5) & (Y > 25.0) & (Z < -5.2)
m_notch_R = (X > 6.8) & (Y < 28.5) & (Y > 26.0) & (Z < -5.2)
m_tunic = m_tunic & ~(m_notch_L | m_notch_R)

p_tun = newid()
put(m_tunic, CRM_L, p=p_tun, l=4)
put(m_tunic & (((AX > 8.0) & (AZ > 4.8)) | (Y < y_tunic_bot + 0.9)), CRM_D, p=p_tun, l=4)

# FRONT BULLSEYE TARGET (Close-up 2: crisp 2x2/3x3 red center dot, clean white ring, bold outer red ring)
r_tgt = np.sqrt(X ** 2 + (Y - 35.0) ** 2)
m_tgt_z = (Z < -6.2) & (Z > -8.0) & (Y >= 27.0) & (Y < 43.0) & (AX < 7.8)
m_tgt_center_red = m_tgt_z & (np.maximum(AX, np.abs(Y - 35.0)) < 1.35)
m_tgt_mid_white  = m_tgt_z & ~m_tgt_center_red & (r_tgt < 4.0)
m_tgt_outer_red  = m_tgt_z & (r_tgt >= 4.0) & (r_tgt < 6.8)

p_tgt = newid()
put(m_tgt_outer_red, RED_L, p=p_tgt, l=5)
put(m_tgt_outer_red & (Y < 30.0) & (r_tgt > 5.6), RED_D, p=p_tgt, l=5)
put(m_tgt_mid_white, CRM_L, p=p_tgt, l=5)
put(m_tgt_center_red, RED_L, p=p_tgt, l=5)

# BACK X-ROPE HARNESS ("Tras" view: thick golden-brown crossed ropes + lower waist rope band, flush on sides!)
d_diag1 = np.abs((Y - 35.8) - (-0.76 * X))
d_diag2 = np.abs((Y - 35.8) - (0.76 * X))
m_xrope_back = (Z >= 6.4) & (Z < 8.2) & (AX < 8.8) & (Y >= 29.0) & (Y < 42.6) & ((d_diag1 < 1.55) | (d_diag2 < 1.55) | (np.abs(Y - 29.8) < 1.05))
p_xr = newid()
put(m_xrope_back, STR, p=p_xr, l=5)
twist = ((np.floor(X + Y) % 2) == 0)
put(m_xrope_back & twist, WD_L, p=p_xr, l=5)
put(m_xrope_back & (Y < 29.8), WD, p=p_xr, l=5)

# ================================================================
# 5. HORIZONTAL WOODEN CROSS-ARMS (Close-up 3: wood -> yellow braided rope -> wood -> iron cuff + bolts -> wood end)
# ================================================================
ay = np.abs(Y - 35.8); az = AZ
m_arm_log = (AX >= 9.0) & (AX < 25.0) & (ay < 4.3) & (az < 4.3) & ((ay + az) < 6.8)
p_arm = newid()
put(m_arm_log, WD, p=p_arm, l=4)
put(m_arm_log & (Y > 37.5) & (az < 2.6), WD_L, p=p_arm, l=4)
put(m_arm_log & ((np.abs(Y - 35.8) < 0.42) | (np.abs(Z) < 0.42) | (Y < 32.8)), WD_D, p=p_arm, l=4)
r_end = np.sqrt((Y - 35.8) ** 2 + Z ** 2)
put(m_arm_log & (AX > 24.0) & (r_end > 2.0) & (r_end < 3.1), WD_D, p=p_arm, l=4)

# Braided yellow/gold rope coil (Close-up 3: |X| = 11.2..13.8, bright golden chevron braid)
m_srope = (AX >= 11.2) & (AX < 13.8) & (ay < 5.0) & (az < 5.0) & ((ay + az) < 7.8)
p_sr = newid()
put(m_srope, STR, p=p_sr, l=5)
ang_arm = np.arctan2(Z, Y - 35.8)
braid_step = ((np.floor((ang_arm + math.pi) / (math.pi / 6)) + np.floor((AX - 11.2) / 1.3)) % 2 == 0)
put(m_srope & braid_step, STR_L, p=p_sr, l=5)
put(m_srope & (Y < 32.2), STR_D, p=p_sr, l=5)

# Blue-grey octagonal iron cuff band (Close-up 3: |X| in [18.4, 22.8])
m_cuff = (AX >= 18.4) & (AX < 22.8) & (ay < 5.3) & (az < 5.3) & ((ay + az) < 8.4)
p_cf = newid()
put(m_cuff, ST, p=p_cf, l=5)
put(m_cuff & (Y > 38.2), ST_L, p=p_cf, l=5)
put(m_cuff & ((Y < 33.0) | (np.abs(AX - 18.7) < 0.35) | (np.abs(AX - 22.5) < 0.35)), ST_D, p=p_cf, l=5)

# Uniform 2x2 square metal bolts/rivets on iron cuff (centered at |X| = 20.6)
m_bolt_x = (np.abs(AX - 20.6) < 0.95)
m_bolts_front_back = m_bolt_x & (ay < 0.95) & (az >= 5.1) & (az < 6.1)
m_bolts_top_bot    = m_bolt_x & (az < 0.95) & (ay >= 5.1) & (ay < 6.1)
m_bolts_diag       = m_bolt_x & (np.abs(ay - 3.5) < 0.95) & (np.abs(az - 3.5) < 0.95) & ((ay + az) >= 7.6) & ((ay + az) < 9.3)
put(m_bolts_front_back | m_bolts_top_bot | m_bolts_diag, ST_L, p=newid(), l=6)

# ================================================================
# 6. YELLOW STRAW NECK RUFF / COLLAR (Y = 44.5..47.8)
# ================================================================
ang_nk = np.arctan2(Z, X)
nk_tuft = np.floor((ang_nk + math.pi) / (2 * math.pi / 24))
nh = h3(nk_tuft, 9.0, 4.0, 1.0)
nk_rx = 8.4 + nh * 1.1
nk_rz = 6.8 + nh * 1.0
m_neck_ruff = (Y >= 44.5) & (Y < 47.6) & (AX < nk_rx) & (AZ < nk_rz) & ~((AX > nk_rx - 1.5) & (AZ > nk_rz - 1.5))
p_nr = newid()
put(m_neck_ruff, STR, p=p_nr, l=5)
put(m_neck_ruff & (Y >= 46.2) & (Z < 0), STR_L, p=p_nr, l=5)
put(m_neck_ruff & ((Y < 45.3) | ((nk_tuft % 3) == 0)), STR_D, p=p_nr, l=5)

# ================================================================
# 7. BLOCKY FACELESS WARM-WOOD HEAD (Y = 47.2..55.5)
# ================================================================
m_head = (Y >= 47.2) & (Y < 55.5) & (AX < 7.4) & (AZ < 6.5) & ~((AX > 6.2) & (AZ > 5.3))
p_hd = newid()
put(m_head, WD_L, p=p_hd, l=5)
put(m_head & ((AX > 5.2) | (Z > 3.5) | (np.abs(AX - 3.8) < 0.35)), WD, p=p_hd, l=5)
put(m_head & ((Y > 53.8) | (Y < 48.0)), WD_D, p=p_hd, l=5)

# ================================================================
# 8. STRAW HAT: CHUNKY STEPPED BRIM (Y = 53.8..58.5) + RED RIBBON (Y = 58.0..61.4) + BLOCKY STEPPED CROWN (Y = 61.4..67.5)
# ================================================================
ang_hat = np.arctan2(Z, X)
brim_sec = np.floor((ang_hat + math.pi) / (2 * math.pi / 24))
bh = h3(brim_sec, 11.0, 6.0, 1.0)
r_brim = np.sqrt((X / 1.08) ** 2 + (Z / 0.96) ** 2)
# Alternating long/short square straw tufts around the perimeter (Close-up 1)
r_max = 14.2 + np.floor(bh * 3.0) * 1.15 + ((brim_sec % 2) * 0.7)
y_brim_bot = 55.8 - np.clip(np.floor((r_brim - 7.0) / 3.0) * 0.9, 0.0, 2.2) - ((brim_sec % 3 == 0) & (r_brim > 12.0)) * 0.8
y_brim_top = y_brim_bot + 3.2
m_brim = (r_brim >= 4.8) & (r_brim < r_max) & (Y >= y_brim_bot) & (Y < y_brim_top)
p_brim = newid()
put(m_brim, STR, p=p_brim, l=6)
put(m_brim & (Y >= y_brim_top - 1.2), STR_L, p=p_brim, l=6)
put(m_brim & ((Y < y_brim_bot + 1.0) | ((brim_sec % 2 == 0) & (r_brim > 11.8))), STR_D, p=p_brim, l=6)

# Red hat ribbon band: Y = 58.0..61.4, radius ~10.6
r_crown = np.sqrt((X / 1.06) ** 2 + (Z / 0.95) ** 2)
m_ribbon = (Y >= 58.0) & (Y < 61.4) & (r_crown < 10.6)
p_rib = newid()
put(m_ribbon, RED_L, p=p_rib, l=7)
put(m_ribbon & ((Y < 58.8) | (Z > 7.5) | ((brim_sec % 4 == 0) & (r_crown > 9.4))), RED_D, p=p_rib, l=7)

# Blocky stepped straw hat crown (Close-up 1: 3 distinct stepped tiers + chunky 2x2 block texture on top)
m_crown1 = (Y >= 61.4) & (Y < 63.6) & (r_crown < 10.2)
m_crown2 = (Y >= 63.6) & (Y < 65.6) & (r_crown < 9.1)
top_block_h = h3(np.floor(X / 2.0), np.floor(Z / 2.0), 13.0, 1.0)
y_top_lim = 66.6 + (top_block_h > 0.45) * 0.8
m_crown3 = (Y >= 65.6) & (Y < y_top_lim) & (r_crown < 7.6)
m_crown = m_crown1 | m_crown2 | m_crown3
p_crn = newid()
put(m_crown, STR, p=p_crn, l=7)
put(m_crown & (Y >= 64.8), STR_L, p=p_crn, l=7)
crown_rib = ((brim_sec % 2) == 0) & (r_crown > 8.0) & (Y < 65.4)
put(m_crown & crown_rib, STR_D, p=p_crn, l=7)

# ================================================================
# SEAMS, LIGHTING & 16-COLOUR PALETTE SNAP
# ================================================================
solid = kind > 0
reach = np.zeros(n, bool)
reach[n[0] // 2, 20, n[2] // 2] = True
while True:
    r2 = reach.copy()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if dx or dy or dz:
                    r2 |= np.roll(reach, (dx, dy, dz), (0, 1, 2))
    r2 &= solid
    if np.array_equal(r2, reach):
        break
    reach = r2
drop = solid & ~reach
if drop.any():
    print('DROP_FLOATING', int(drop.sum()), 'bricks')
    kind[drop] = 0; solid = kind > 0

dark = np.zeros(n, bool)
for ax in range(3):
    for s in (1, -1):
        np_ = np.roll(pid, s, axis=ax); nl = np.roll(lvl, s, axis=ax)
        dark |= (pid > 0) & (np_ > 0) & (np_ != pid) & (nl > lvl)
col[dark & (kind == 1)] *= .82
col = np.clip(col, 0, 1)

PAL = np.array([
    CRM_L, CRM_D,
    STR_L, STR, STR_D,
    RED_L, RED_D,
    WD_L, WD, WD_D,
    ST_L, ST, ST_D, ST_S,
    GRS_L, GRS_D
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

STUD_PNG = os.path.join(HERE, '..', '..', 'assets', 'roblox_square_studs.png')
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

    cen = (0, 34, 0); D = 122
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', -90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, (0, 34, 0), 220, az, el, ortho=78)
    for nm, a in (('rest_34', (cen, D, -32, 14)), ('rest_front', (cen, D, 0, 8)), ('rest_side', (cen, D, -90, 8)), ('rest_back', (cen, D, 180, 8)),
                  ('head34', ((0, 59, 0), 52, -26, 12)), ('face', ((0, 34.5, -3), 46, 0, 4)), ('footfront', ((-16.5, 35.8, 0), 34, -26, 8))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

# Rig: base -> post -> torso -> head / armL / armR
RIG = [
    ('root', None, (0, 0, 0), (0, 11, 0)),
    ('post', 'root', (0, 11, 0), (0, 24, 0)),
    ('torso', 'post', (0, 24, 0), (0, 45, 0)),
    ('head', 'torso', (0, 45, 0), (0, 67, 0)),
    ('armL', 'torso', (9, 36, 0), (25, 36, 0)),
    ('armR', 'torso', (-9, 36, 0), (-25, 36, 0)),
]
OVR = [
    (solid & (Y < 11.0), 'root'),
    (solid & (Y >= 11.0) & (Y < 24.0) & (AX < 4.2) & (AZ < 4.2), 'post'),
    (solid & (Y >= 17.5) & (Y < 45.0) & (AX <= 9.6), 'torso'),
    (solid & (Y >= 44.5), 'head'),
    (solid & (X > 9.0) & (Y >= 29.0) & (Y < 44.0), 'armL'),
    (solid & (X < -9.0) & (Y >= 29.0) & (Y < 44.0), 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (6, 0, -4), 'head': (8, 0, 6)},
                 render='render' in argv)
print('BL_OK')
