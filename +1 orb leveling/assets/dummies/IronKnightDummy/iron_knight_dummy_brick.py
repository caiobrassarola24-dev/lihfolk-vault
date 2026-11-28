# Horned Iron & Cyan Crystal Knight Training Dummy (stud-voxel brick pipeline) - Round 2.
# Reference = user concept sheet 3 (FRENTE, LADO ESQ., TRASEIRA, LADO DIR., 3/4 ESQ., 3/4 DIR. + 4 detail close-ups).
# GLOW: subtle
# Design coords: x right (= dummy's LEFT), y up, z back (front = -z). 1 voxel = 1 unit (= 2.5 studs in game).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', '..', 'scripts'), os.path.expanduser('~/.claude/skills/lihfolk-stud-voxel/scripts')) if os.path.exists(os.path.join(p, 'brick_rig.py'))))
import brick_rig
OUT = os.path.join(HERE, 'out_' + os.path.splitext(os.path.basename(__file__))[0]); REN = os.path.join(OUT, 'render'); os.makedirs(REN, exist_ok=True)
ID = 'IronKnightDummy'

# Grid bounds: X in [-28, 28], Y in [0, 68], Z in [-16, 16]
lo = np.array((-28.0, -0.5, -16.0)); hi = np.array((28.0, 67.5, 16.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx, cy, cz, indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3)); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

# Palette (16 solid colours - matched to "PALETA DE CORES (REFERENCIA)" in concept 3)
WD_L, WD, WD_D       = hx('d48d46'), hx('a8672a'), hx('6b3c14')                # warm wood: post, arms, torso frame
IR_L, IR, IR_D       = hx('686e82'), hx('4a4e5e'), hx('2e313d')                # dark gunmetal iron helmet, base & armor
SLV_L, SLV, SLV_D    = hx('dce6f7'), hx('a6b0c4'), hx('7c8598')                # light silver steel horns, cuffs & brow
CYN_L, CYN           = hx('a8f6ff'), hx('1ec8ff')                              # glowing cyan crystal & rune accents
BLU_L, BLU, BLU_D    = hx('2482f0'), hx('145ec2'), hx('0c3c88')                # royal blue hanging pickaxe banners
CRM_L, RED_L         = hx('f4e8d8'), hx('e43232')                              # target plaque white/cream & red rings
GLOW = {2: hx('22d8ff')}                                                       # glowing cyan eyes, forehead crystal & rune slots

def put(m, rgb, k=1, st=True, p=0, l=0.0):
    col[m] = rgb; kind[m] = k; stud[m] = st; pid[m] = p; lvl[m] = l

NEXT = [10]
def newid(): NEXT[0] += 1; return NEXT[0]

# ================================================================
# 1. 2-TIER DARK IRON & SILVER STONE BASE (Y = 0..10.5)
# ================================================================
m_base1 = (Y > -0.5) & (Y < 5.2) & (AX < 12.8) & (AZ < 10.5) & ~((AX > 11.2) & (AZ > 8.9))
p_b1 = newid()
put(m_base1, IR, p=p_b1, l=1)
put(m_base1 & (Y < 1.2), IR_D, p=p_b1, l=1)
put(m_base1 & (Y >= 4.0), IR_L, p=p_b1, l=1)
m_b1_corners = m_base1 & (AX > 7.5) & (AZ > 5.5) & (Y >= 3.6)
m_b1_center  = (Y >= 0.0) & (Y < 5.4) & (AX < 4.8) & (AZ > 7.5) & (AZ < 11.0)
put(m_b1_corners | (m_b1_center & (Y >= 3.8)), SLV, p=newid(), l=2)
put(m_b1_center & (Y < 3.8), IR_L, p=12, l=2)
put(m_base1 & ((np.abs(AX - 4.8) < 0.42) | (np.abs(AZ - 4.2) < 0.42)), IR_D, p=p_b1, l=1)

m_base2 = (Y >= 5.2) & (Y < 10.2) & (AX < 9.5) & (AZ < 8.2) & ~((AX > 8.0) & (AZ > 6.7))
p_b2 = newid()
put(m_base2, IR, p=p_b2, l=2)
put(m_base2 & (Y >= 8.6) & (AX < 5.2), SLV_L, p=p_b2, l=2)
put(m_base2 & (Y >= 8.6) & (AX >= 5.2), IR_L, p=p_b2, l=2)
put(m_base2 & ((np.abs(AX - 4.8) < 0.42) | (Y < 6.0)), IR_D, p=p_b2, l=2)
m_b2_riv = (Y >= 6.8) & (Y < 8.2) & (
    ((np.abs(AX - 6.8) < 0.75) & (AZ >= 7.8) & (AZ < 8.8)) |
    ((np.abs(AZ - 5.2) < 0.75) & (AX >= 9.1) & (AX < 10.1))
)
put(m_b2_riv, SLV, p=newid(), l=3)

# ================================================================
# 2. WOODEN POST (Y = 10.2..26.0) + CLEAN HEAVY STEEL BOLT COLLAR (Detail Close-up 4)
# ================================================================
m_wplinth = (Y >= 10.2) & (Y < 12.6) & (AX < 6.4) & (AZ < 5.6) & ~((AX > 5.2) & (AZ > 4.4))
put(m_wplinth, WD, p=newid(), l=3)
put(m_wplinth & (Y >= 11.6), WD_L, p=14, l=3)

m_post = (Y >= 12.0) & (Y < 26.0) & (AX < 3.8) & (AZ < 3.8) & ~((AX > 3.0) & (AZ > 3.0))
p_pst = newid()
put(m_post, WD, p=p_pst, l=2)
put(m_post & (Z < -2.6) & (AX < 2.2), WD_L, p=p_pst, l=2)
put(m_post & ((np.abs(X - 1.2) < 0.38) | (np.abs(X + 1.2) < 0.38) | (Y > 23.0)), WD_D, p=p_pst, l=2)

# Clean Heavy Silver-Steel Collar Bracket with Center Bolt (Detail Close-up 4: Y in [14.5..18.5], pure silver-steel with bevelled top/bottom & center bolt)
m_pcollar = (Y >= 14.5) & (Y < 18.5) & (AX < 4.7) & (AZ < 4.7) & ~((AX > 3.7) & (AZ > 3.7))
p_pc = newid()
put(m_pcollar, SLV, p=p_pc, l=4)
put(m_pcollar & (Y >= 17.5), SLV_L, p=p_pc, l=4)
put(m_pcollar & (Y < 15.4), SLV_D, p=p_pc, l=4)
m_pc_bolt = (np.abs(Y - 16.5) < 0.95) & (
    ((AX < 0.95) & (AZ >= 4.4) & (AZ < 5.5)) |
    ((AZ < 0.95) & (AX >= 4.4) & (AX < 5.5))
)
put(m_pc_bolt, SLV_L, p=newid(), l=5)

# ================================================================
# 3. ARMORED TORSO (Y = 25.0..45.2) + FRONT BULLSEYE PLAQUE + BACK ARMOR PLATE
# ================================================================
m_waist_ir = (Y >= 25.0) & (Y < 28.8) & (AX < 9.4) & (AZ < 6.8) & ~((AX > 8.0) & (AZ > 5.4))
p_wir = newid()
put(m_waist_ir, IR, p=p_wir, l=3)
put(m_waist_ir & (Y >= 27.6), IR_L, p=p_wir, l=3)
put(m_waist_ir & ((Y < 26.0) | (np.abs(AX - 4.2) < 0.42)), IR_D, p=p_wir, l=3)

m_utorso = (Y >= 28.8) & (Y < 45.0) & (AX < 9.2) & (AZ < 6.4) & ~((AX > 7.8) & (AZ > 5.0))
p_ut = newid()
put(m_utorso, WD, p=p_ut, l=4)
put(m_utorso & (Z < -4.5) & (Y >= 42.5), WD_L, p=p_ut, l=4)
put(m_utorso & (Z > 0.5) & (Y < 37.2), IR, p=p_ut, l=4)
put(m_utorso & (Z > 0.5) & ((np.abs(Y - 33.0) < 0.45) | (np.abs(AX - 4.0) < 0.45)), IR_D, p=p_ut, l=4)
m_back_plate = (Z >= 5.0) & (Z < 7.0) & (
    ((Y >= 38.5) & (Y < 44.8) & (AX < 8.8)) |
    ((Y >= 35.2) & (Y < 38.5) & (AX < 5.6))
)
put(m_back_plate, CRM_L, p=newid(), l=5)
put(m_back_plate & (Y < 36.2), WD_L, p=19, l=5)
m_tbolts = (Z < -5.6) & (Z >= -7.0) & (np.abs(AX - 7.2) < 0.85) & ((np.abs(Y - 30.8) < 0.85) | (np.abs(Y - 43.0) < 0.85))
put(m_tbolts, SLV_L, p=newid(), l=5)

# FRONT BULLSEYE TARGET PLAQUE (Detail Close-up 3: centered at X = 0, Y = 36.8, Z in [-8.0, -5.8])
ty_t = Y - 36.8
m_plaque = (Z >= -7.9) & (Z < -5.8) & (AX < 6.8) & (np.abs(ty_t) < 6.8) & ~((AX > 5.4) & (np.abs(ty_t) > 5.4))
p_plq = newid()
put(m_plaque, CRM_L, p=p_plq, l=5)
r_tgt = np.sqrt(X ** 2 + ty_t ** 2)
m_pfront = m_plaque & (Z < -6.8)
m_t_dot = m_pfront & (np.maximum(AX, np.abs(ty_t)) < 1.35)
m_t_w1  = m_pfront & ~m_t_dot & (r_tgt < 3.6)
m_t_r1  = m_pfront & (r_tgt >= 3.6) & (r_tgt < 6.0)
put(m_t_r1 | m_t_dot, RED_L, p=p_plq, l=6)
put(m_t_w1, CRM_L, p=p_plq, l=6)

# ================================================================
# 4. HORIZONTAL CROSS-ARMS + SILVER SHOULDER BLOCKS (WITH CYAN RUNE SLOTS)
#    + OUTER CUFFS + HANGING BLUE PICKAXE BANNERS (|X| = 9.0..26.5)
# ================================================================
m_sh_blk = (AX >= 9.0) & (AX < 13.4) & (Y >= 33.5) & (Y < 45.8) & (AZ < 5.0) & ~((np.abs(Y - 39.6) > 5.0) & (AZ > 3.8))
p_sb = newid()
put(m_sh_blk, SLV, p=p_sb, l=5)
put(m_sh_blk & (Y >= 44.0), SLV_L, p=p_sb, l=5)
put(m_sh_blk & (Y < 35.0), IR_L, p=p_sb, l=5)
m_sh_cyn = (np.abs(AX - 11.2) < 1.0) & (Y >= 35.5) & (Y < 38.0) & (Z >= -5.2) & (Z < -3.8)
put(m_sh_cyn, CYN_L, k=2, st=False, p=newid(), l=6)

ay_arm = np.abs(Y - 41.2)
m_arm = (AX >= 13.2) & (AX < 26.0) & (ay_arm < 3.0) & (AZ < 3.0) & ~((ay_arm > 2.2) & (AZ > 2.2))
p_ar = newid()
put(m_arm, WD, p=p_ar, l=4)
put(m_arm & ((Y >= 42.8) | (Z < -2.0)), WD_L, p=p_ar, l=4)
put(m_arm & ((Y < 39.2) | (np.abs(Y - 41.2) < 0.38)), WD_D, p=p_ar, l=4)

m_astrap = (AX >= 15.5) & (AX < 17.5) & (ay_arm < 3.5) & (AZ < 3.5) & ~((ay_arm > 2.6) & (AZ > 2.6))
put(m_astrap, IR_D, p=newid(), l=5)

m_acuff = (AX >= 19.8) & (AX < 23.4) & (ay_arm < 4.1) & (AZ < 4.1) & ~((ay_arm > 3.1) & (AZ > 3.1))
p_acf = newid()
put(m_acuff, SLV, p=p_acf, l=5)
put(m_acuff & (Y >= 43.8), SLV_L, p=p_acf, l=5)
put(m_acuff & (Y < 38.4), SLV_D, p=p_acf, l=5)
m_atip = (AX >= 25.6) & (AX < 26.6) & (ay_arm < 1.4) & (AZ < 1.4)
put(m_atip, SLV_L, p=p_acf, l=5)

# HANGING ROYAL BLUE BANNERS WITH BOLD WHITE CROSSED PICKAXES (centered at |X| = 18.6, Y in [19.0, 38.5])
bx_bn = AX - 18.6
m_brings = ((np.abs(bx_bn + 3.0) < 0.9) | (np.abs(bx_bn - 3.0) < 0.9)) & (Y >= 36.5) & (Y < 39.0) & (AZ < 1.8)
put(m_brings, IR_D, p=newid(), l=5)

abx = np.abs(bx_bn)
y_bn_bot = np.where(abx < 1.8, 19.0 + abx * 2.4, 23.3 - (abx - 1.8) * 1.3)
m_bban = (abx < 4.6) & (Y >= y_bn_bot) & (Y < 37.2) & (AZ < 1.0)
p_bbn = newid()
put(m_bban, BLU, p=p_bbn, l=5)
put(m_bban & ((abx >= 3.5) | (Y >= 35.8)), BLU_L, p=p_bbn, l=5)
put(m_bban & ((Y < y_bn_bot + 1.1) | ((Y >= 34.8) & (Y < 35.8))), BLU_D, p=p_bbn, l=5)

# Bold White Crossed Pickaxes Emblem (⚒) on front & back of blue banner
by_p = Y - 29.8
d_h1 = np.abs(by_p - bx_bn)
d_h2 = np.abs(by_p + bx_bn)
m_handles = ((d_h1 < 0.82) | (d_h2 < 0.82)) & (abx < 3.1) & (np.abs(by_p) < 3.1)
d_head1 = np.abs((by_p - 2.3) + 0.85 * (bx_bn - 2.0))
d_head2 = np.abs((by_p - 2.3) - 0.85 * (bx_bn + 2.0))
m_pheads = ((d_head1 < 0.88) & (bx_bn > 0.5) & (bx_bn < 3.5) & (by_p > 0.2) & (by_p < 3.6)) | \
           ((d_head2 < 0.88) & (bx_bn < -0.5) & (bx_bn > -3.5) & (by_p > 0.2) & (by_p < 3.6))
m_pickaxes = m_bban & (m_handles | m_pheads)
put(m_pickaxes, SLV_L, p=newid(), l=6)

# ================================================================
# 5. HORNED IRON HELMET HEAD + PEAKED SILVER BROW + DIAMOND FOREHEAD CRYSTAL + INWARD-CURVED SILVER HORNS
# ================================================================
m_head = (Y >= 45.0) & (Y < 56.0) & (AX < 7.4) & (AZ < 6.4) & ~((AX > 6.0) & (AZ > 5.0))
p_hd = newid()
put(m_head, IR, p=p_hd, l=5)
put(m_head & ((Y < 46.5) | (np.abs(AX - 3.0) < 0.4) | (Z > 4.2)), IR_D, p=p_hd, l=5)
put(m_head & (Y >= 46.2) & (Y < 48.8) & (AX < 2.2) & (Z < -5.0), IR_L, p=p_hd, l=5)

# Two Recessed Glowing Cyan Eyes (Detail Close-up 1)
m_ecav = (Y >= 49.2) & (Y < 52.2) & (AX >= 1.3) & (AX < 4.7) & (Z >= -6.5) & (Z < -4.2)
kind[m_ecav] = 0
m_eyes = (Y >= 49.4) & (Y < 51.8) & (AX >= 1.5) & (AX < 4.5) & (Z >= -5.4) & (Z < -3.8)
put(m_eyes, CYN_L, k=2, st=False, p=newid(), l=6)

# Glowing Cyan Side Temple Vents (Detail Close-up 2)
m_tvents = (Y >= 49.5) & (Y < 52.2) & (AX >= 6.0) & (AX < 7.5) & (AZ < 1.3)
put(m_tvents, CYN_L, k=2, st=False, p=27, l=6)

# Heavy Silver Brow & Peaked Gable Helmet Crown (Detail Close-up 1: peaked gable rising to Y=62.5 at X=0!)
m_brow = (Y >= 52.5) & (Y < 58.2) & (AX < 8.4) & (AZ < 7.0) & ~((AX > 7.0) & (AZ > 5.6)) & (
    (Z < -4.5) | (Z > 4.5) | ((AX > 6.4) & (Y >= 54.0)) | (Y >= 56.2)
)
# Peaked gable ridge from Y=57.5 up to Y=62.5 (width narrows from |X|=6.5 at Y=57.5 to |X|=1.2 at Y=62.5)
gable_xlim = 6.5 - (Y - 57.5) * 1.05
m_top_crest = (Y >= 57.5) & (Y < 62.6) & (AX < gable_xlim) & (AZ < 6.4) & ~((AX > gable_xlim - 1.2) & (AZ > 4.8))
m_helmet_slv = m_brow | m_top_crest
p_hm = newid()
put(m_helmet_slv, SLV, p=p_hm, l=6)
put(m_helmet_slv & ((Y >= 58.2) | ((Z < -5.8) & (Y >= 55.5))), SLV_L, p=p_hm, l=6)
put(m_helmet_slv & (Y < 53.5), SLV_D, p=p_hm, l=6)

# Tall Vertical Diamond Glowing Cyan Forehead Crystal (Detail Close-up 1: centered at X=0, Y=56.5, extending from Y=51.5 to Y=61.5!)
dy_cr = (Y - 56.5) * 0.58
d_dia = AX + np.abs(dy_cr)
m_crys_frame = (Z >= -7.9) & (Z < -5.6) & (d_dia < 3.9) & (Y >= 51.2) & (Y < 62.2)
put(m_crys_frame, SLV_L, p=p_hm, l=7)
m_crys_core = (Z >= -8.6) & (Z < -6.2) & (d_dia < 2.75) & (Y >= 51.6) & (Y < 61.4)
put(m_crys_core, CYN, k=2, st=False, p=27, l=7)

# Curved Silver Bull Horns with Inward-Hooked Tips (FRENTE & Detail Close-up 1)
m_hsock = (AX >= 7.2) & (AX < 10.2) & (Y >= 49.8) & (Y < 55.2) & (AZ < 3.4) & ~((np.abs(Y - 52.5) > 2.0) & (AZ > 2.4))
put(m_hsock, IR_D, p=newid(), l=6)
m_horns = (
    ((AX >= 9.8)  & (AX < 13.6) & (Y >= 50.8) & (Y < 54.5) & (AZ < 2.8)) |
    ((AX >= 11.2) & (AX < 14.4) & (Y >= 53.5) & (Y < 58.5) & (AZ < 2.6)) |
    ((AX >= 10.2) & (AX < 13.6) & (Y >= 58.0) & (Y < 61.2) & (AZ < 2.2)) |
    ((AX >= 8.8)  & (AX < 12.2) & (Y >= 60.8) & (Y < 63.4) & (AZ < 1.8))
)
p_hrn = newid()
put(m_horns, SLV, p=p_hrn, l=7)
put(m_horns & ((Y >= 58.8) | (Z < -1.2)), SLV_L, p=p_hrn, l=7)
put(m_horns & (Y < 52.2), SLV_D, p=p_hrn, l=7)
m_hcyn = (AX >= 13.6) & (AX < 14.6) & (Y >= 54.2) & (Y < 57.5) & (AZ < 1.3)
put(m_hcyn, CYN_L, k=2, st=False, p=27, l=7)

# ================================================================
# SEAMS, FLOOD FILL & PALETTE SNAP
# ================================================================
solid = kind > 0
reach = np.zeros(n, bool)
reach[n[0] // 2, 15, n[2] // 2] = True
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
    WD_L, WD, WD_D,
    IR_L, IR, IR_D,
    SLV_L, SLV, SLV_D,
    CYN_L, CYN,
    BLU_L, BLU, BLU_D,
    CRM_L, RED_L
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
    for sx in (1, -1):
        L = bpy.data.objects.new('EyeL%d' % sx, bpy.data.lights.new('EyeL%d' % sx, 'POINT')); sc.collection.objects.link(L)
        L.data.energy = 700; L.data.color = (.15, .85, 1.0); L.data.shadow_soft_size = 1.0
        L.location = B(2.8 * sx, 50.8, -5.8)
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

    cen = (0, 33, 0); D = 122
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', -90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=74)
    for nm, a in (('rest_34', (cen, D, -32, 14)), ('rest_front', (cen, D, 0, 8)), ('rest_side', (cen, D, -90, 8)), ('rest_back', (cen, D, 180, 8)),
                  ('head34', ((0, 54, 0), 40, -24, 10)), ('face', ((0, 36.8, -3), 42, 0, 4)), ('footfront', ((0, 16.5, -2), 28, -20, 6))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

# Rig: base -> post -> torso -> head / armL / armR
RIG = [
    ('root', None, (0, 0, 0), (0, 12, 0)),
    ('post', 'root', (0, 12, 0), (0, 25, 0)),
    ('torso', 'post', (0, 25, 0), (0, 45, 0)),
    ('head', 'torso', (0, 45, 0), (0, 63, 0)),
    ('armL', 'torso', (9, 41, 0), (26, 41, 0)),
    ('armR', 'torso', (-9, 41, 0), (-26, 41, 0)),
]
OVR = [
    (solid & (Y < 12.6), 'root'),
    (solid & (Y >= 12.6) & (Y < 25.0) & (AX < 5.5), 'post'),
    (solid & (Y >= 25.0) & (Y < 45.0) & (AX <= 9.5), 'torso'),
    (solid & (Y >= 45.0), 'head'),
    (solid & (X > 9.0) & (Y >= 18.0) & (Y < 46.5), 'armL'),
    (solid & (X < -9.0) & (Y >= 18.0) & (Y < 46.5), 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (5, 0, -3), 'head': (6, 0, 4)},
                 render='render' in argv)
print('BL_OK')
