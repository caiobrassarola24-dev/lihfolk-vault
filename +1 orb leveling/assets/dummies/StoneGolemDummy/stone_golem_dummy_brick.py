# Mossy Magma Stone Golem Training Dummy (stud-voxel brick pipeline) - Round 2.
# Reference = user concept sheet 2 (FRENTE, LADO, TRASEIRA, 3/4, TOPO, BASE + 5 detail close-ups).
# GLOW: subtle
# Design coords: x right (= golem's LEFT), y up, z back (front = -z). 1 voxel = 1 unit (= 2.5 studs in game).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', '..', 'scripts'), os.path.expanduser('~/.claude/skills/lihfolk-stud-voxel/scripts')) if os.path.exists(os.path.join(p, 'brick_rig.py'))))
import brick_rig
OUT = os.path.join(HERE, 'out_' + os.path.splitext(os.path.basename(__file__))[0]); REN = os.path.join(OUT, 'render'); os.makedirs(REN, exist_ok=True)
ID = 'StoneGolemDummy'

# Grid bounds: X in [-30, 30], Y in [0, 64], Z in [-18, 18]
lo = np.array((-30.0, -0.5, -18.0)); hi = np.array((30.0, 63.5, 18.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx, cy, cz, indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3)); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

# Palette (16 solid colours - matched to "PALETA DE CORES" in concept 2)
ST_L, ST, ST_D, ST_S = hx('9e9ca8'), hx('767482'), hx('54525e'), hx('35333d')  # stone: lit / main / dark / seam
MOS_L, MOS_D         = hx('9be842'), hx('5fb424')                              # moss & grass tufts
WD_L, WD, WD_D       = hx('b5743c'), hx('8a5226'), hx('593214')                # wooden braces, banner rods & waist post
RED_L, RED_D         = hx('df3232'), hx('9e1b1b')                              # target rings & forearm banners
CRM_L, CRM_D         = hx('f4e3cc'), hx('d2baa0')                              # octagonal target plaque
MAG_L, MAG_D         = hx('ffd842'), hx('ff7814')                              # solid magma veins & banner emblem
GLOW = {2: hx('ff9614')}                                                       # recessed glowing eyes & deep magma core

def put(m, rgb, k=1, st=True, p=0, l=0.0):
    col[m] = rgb; kind[m] = k; stud[m] = st; pid[m] = p; lvl[m] = l

NEXT = [10]
def newid(): NEXT[0] += 1; return NEXT[0]

# ================================================================
# 1. SQUARE MASONRY STONE BASE ("BASE" top-down view: Y = 0..5.5, |X| < 15.5, |Z| < 13.5)
#    + MOSS PATCHES + STEPPED PYRAMID WAIST PEDESTAL (Y = 5.5..17.5) + MAGMA CRACKS
# ================================================================
m_base1 = (Y > -0.5) & (Y < 5.5) & (AX < 15.5) & (AZ < 13.5) & ~((AX > 14.0) & (AZ > 12.0))
p_b1 = newid()
put(m_base1, ST, p=p_b1, l=1)
put(m_base1 & (Y >= 4.3), ST_L, p=p_b1, l=1)
put(m_base1 & (Y < 1.0), ST_D, p=p_b1, l=1)
m_bseam = ((np.abs(AX - 5.2) < 0.55) | (np.abs(AZ - 4.5) < 0.55) | ((AX < 5.2) & (np.abs(X) < 0.45)))
put(m_base1 & m_bseam, ST_S, p=p_b1, l=1)

# Moss carpets & grass blades on the base slab corners
m_bmoss = (Y >= 4.4) & (Y < 6.2) & (AX < 15.2) & (AZ < 13.2) & (
    ((X < -8.0) & (Z < -6.0)) | ((X > 8.0) & (Z < -6.0)) |
    ((X < -9.0) & (Z > 6.0))  | ((X > 9.0) & (Z > 6.0))  |
    ((AX > 12.8) & (AZ < 4.0))
)
p_ms = newid()
put(m_bmoss, MOS_D, p=p_ms, l=2)
put(m_bmoss & (Y >= 5.2), MOS_L, p=p_ms, l=2)
for gx, gz, gh in ((-11.5, -8.5, 3.2), (-9.8, -9.5, 2.4), (11.5, -8.5, 3.0), (13.2, -6.5, 2.6)):
    mg = (np.abs(X - gx) < 0.85) & (np.abs(Z - gz) < 0.85) & (Y >= 5.5) & (Y < 5.5 + gh)
    put(mg, MOS_L, p=p_ms, l=3)

# Pedestal Tier 2 (Y = 5.5..11.5, |X| < 10.5, |Z| < 8.5)
m_ped2 = (Y >= 5.5) & (Y < 11.5) & (AX < 10.5) & (AZ < 8.5) & ~((AX > 9.0) & (AZ > 7.0))
p_p2 = newid()
put(m_ped2, ST, p=p_p2, l=2)
put(m_ped2 & (Y >= 10.2), ST_L, p=p_p2, l=2)
put(m_ped2 & ((np.abs(AX - 3.6) < 0.45) | (np.abs(Y - 8.5) < 0.45)), ST_D, p=p_p2, l=2)
m_p2_mag = m_ped2 & (X > 3.5) & (X < 9.2) & (Z < -4.5) & (np.abs((Y - 6.0) - 0.85 * (X - 3.8)) < 1.0)
put(m_p2_mag, MAG_D, p=p_p2, l=3)
put(m_p2_mag & (np.abs((Y - 6.0) - 0.85 * (X - 3.8)) < 0.5), MAG_L, p=p_p2, l=3)

# Pedestal Tier 3 (Y = 11.5..17.5, |X| < 6.8, |Z| < 5.8) with wooden side blocks & moss drip
m_ped3 = (Y >= 11.5) & (Y < 17.5) & (AX < 6.8) & (AZ < 5.8) & ~((AX > 5.4) & (AZ > 4.4))
p_p3 = newid()
put(m_ped3, ST, p=p_p3, l=3)
put(m_ped3 & (AX > 3.2) & (Y < 15.5), WD, p=p_p3, l=3)
put(m_ped3 & (Y >= 16.2) & (AX < 3.2) & (Z < 0), MOS_L, p=p_p3, l=3)
put(m_ped3 & ((np.abs(AX - 2.8) < 0.42) | (Y < 12.4)), ST_D, p=p_p3, l=3)

# ================================================================
# 2. MAGMA-CRACKED WAIST SPINE PILLAR (Y = 17.5..24.5, |X| < 3.5, |Z| < 3.5)
# ================================================================
m_waist = (Y >= 17.5) & (Y < 24.5) & (AX < 3.5) & (AZ < 3.5) & ~((AX > 2.7) & (AZ > 2.7))
p_wst = newid()
put(m_waist, WD_D, p=p_wst, l=3)
put(m_waist & (Y >= 21.5), WD, p=p_wst, l=3)
m_wmag = m_waist & (Y >= 18.2) & (Y < 21.2) & ((np.abs((Y - 19.6) - 0.4 * X) < 1.0) | (np.abs((Y - 19.6) + 0.4 * Z) < 0.95))
put(m_wmag, MAG_D, p=p_wst, l=4)
put(m_wmag & (np.abs(Y - 19.6) < 0.6), MAG_L, p=p_wst, l=4)

# ================================================================
# 3. GOLEM STONE TORSO (Y = 24.0..44.0) + OCTAGONAL TARGET SHIELD + BACK WOODEN BRACE
# ================================================================
# Tapered stone torso: narrow waist (|X| < 6.8 at Y=24..30) widening to chest (|X| < 9.2 at Y=30..44) so there is a wide gap to the arms!
tx_w = np.where(Y < 30.0, 6.8, 9.2)
tz_w = np.where(Y < 30.0, 5.4, 6.4)
m_torso = (Y >= 24.0) & (Y < 43.8) & (AX < tx_w) & (AZ < tz_w) & ~((AX > tx_w - 1.4) & (AZ > tz_w - 1.4))
p_tr = newid()
put(m_torso, ST, p=p_tr, l=4)
put(m_torso & (Y >= 41.5), ST_L, p=p_tr, l=4)
put(m_torso & ((np.abs(Y - 29.5) < 0.48) | (np.abs(Y - 35.5) < 0.48) | (np.abs(AX - 3.8) < 0.45)), ST_D, p=p_tr, l=4)
# Wooden upper-chest shoulder collar (Detail Close-up 2: visible around top-left/right of octagonal target at |X| = 6.5..9.8, Y = 37..43)
m_f_wood = (Y >= 36.8) & (Y < 42.8) & (AX >= 6.2) & (AX < 9.8) & (AZ < 6.6) & ~((AX > 8.6) & (AZ > 5.4))
put(m_f_wood, WD, p=newid(), l=5)
# Diagonal magma crack on left/right chest ribs
m_tmag = m_torso & (AX > 5.8) & (Z < -3.0) & (np.abs((Y - 33.0) - 0.65 * (AX - 5.8)) < 0.85)
put(m_tmag, MAG_D, p=p_tr, l=5)
put(m_tmag & (np.abs((Y - 33.0) - 0.65 * (AX - 5.8)) < 0.42), MAG_L, p=p_tr, l=5)

# Back wooden brace ("TRASEIRA": Y = 37.5..42.2, Z in [5.0, 7.6]) + 2 vertical steel brackets
m_back_beam = (Y >= 37.5) & (Y < 42.2) & (AX < 9.8) & (Z >= 5.0) & (Z < 7.6)
p_bb = newid()
put(m_back_beam, WD, p=p_bb, l=5)
put(m_back_beam & (Y >= 40.8), WD_L, p=p_bb, l=5)
put(m_back_beam & ((Y < 38.4) | (np.abs(Y - 39.8) < 0.35)), WD_D, p=p_bb, l=5)
m_b_straps = (Y >= 37.0) & (Y < 42.6) & (np.abs(AX - 5.4) < 1.2) & (Z >= 4.8) & (Z < 8.1)
put(m_b_straps, ST_D, p=newid(), l=6)
put(m_b_straps & (np.abs(Y - 39.8) < 0.85) & (Z >= 7.4), ST_L, p=19, l=6)
m_back_moss = ((Y >= 42.0) & (Y < 43.8) & (AX < 4.2) & (Z > 4.2) & (Z < 7.4)) | \
              ((Y >= 23.5) & (Y < 25.5) & (AX < 3.2) & (Z > 2.8) & (Z < 5.6))
put(m_back_moss, MOS_L, p=p_ms, l=5)

# FRONT OCTAGONAL BULLSEYE TARGET PLAQUE (Detail Close-up 2: centered at X = 0, Y = 34.0, Z in [-8.8, -6.0])
ty_sh = Y - 34.0
r_oct_sh = np.maximum(np.maximum(AX, np.abs(ty_sh)), (AX + np.abs(ty_sh)) * 0.72)
m_shield = (Z >= -8.8) & (Z < -6.0) & (r_oct_sh < 8.0)
p_sh = newid()
put(m_shield, CRM_L, p=p_sh, l=5)
put(m_shield & ((Z > -7.2) | (r_oct_sh >= 6.9)), CRM_D, p=p_sh, l=5)
r_tgt = np.sqrt(X ** 2 + ty_sh ** 2)
m_sh_front = m_shield & (Z < -7.5)
m_t_dot = m_sh_front & (np.maximum(AX, np.abs(ty_sh)) < 1.45)
m_t_w1  = m_sh_front & ~m_t_dot & (r_tgt < 3.85)
m_t_r1  = m_sh_front & (r_tgt >= 3.85) & (r_tgt < 6.5)
put(m_t_r1 | m_t_dot, RED_L, p=p_sh, l=6)
put(m_t_w1, CRM_L, p=p_sh, l=6)

# ================================================================
# 4. CASTLE-TURRET STONE HEAD + GLOWING ORANGE EYES + HUGGING MOSS CROWN (Y = 43.5..59.2)
# ================================================================
m_head = (Y >= 43.5) & (Y < 52.0) & (AX < 6.5) & (AZ < 5.6) & ~((AX > 5.4) & (AZ > 4.5))
p_hd = newid()
put(m_head, ST, p=p_hd, l=5)
put(m_head & ((Y < 45.0) | (Y > 50.2) | (np.abs(AX - 2.5) < 0.38)), ST_D, p=p_hd, l=5)

# Two recessed glowing orange rectangular eyes (Detail Close-up 1)
m_eye_cav = (Y >= 47.0) & (Y < 49.8) & (AX >= 1.3) & (AX < 4.4) & (Z >= -5.8) & (Z < -3.8)
kind[m_eye_cav] = 0
m_eyes = (Y >= 47.2) & (Y < 49.5) & (AX >= 1.5) & (AX < 4.2) & (Z >= -4.8) & (Z < -3.5)
put(m_eyes, MAG_L, k=2, st=False, p=newid(), l=6)

# Overhanging Crenellated Castle Battlement Crown (Y = 51.2..58.8, |X| < 8.2, |Z| < 7.0)
m_merlon_cut = (Y >= 55.6) & (((AX < 2.2) & (AZ > 4.0)) | ((AZ < 1.8) & (AX > 5.0)) | ((AX < 5.2) & (AZ < 4.2)))
m_crown = (Y >= 51.2) & (Y < 58.8) & (AX < 8.2) & (AZ < 7.0) & ~((AX > 7.0) & (AZ > 5.8)) & ~m_merlon_cut
p_cr = newid()
put(m_crown, ST, p=p_cr, l=6)
put(m_crown & (Y >= 57.0), ST_L, p=p_cr, l=6)
put(m_crown & ((Y < 52.3) | (np.abs(AX - 3.5) < 0.42) | (np.abs(AZ - 3.0) < 0.42)), ST_D, p=p_cr, l=6)

# Hugging Moss on right side of castle crown (Detail Close-up 1: replaces/coats the top-right front stone blocks and drips 2 bricks onto the brow, never a floating slab!)
m_cmoss = m_crown & (X > 0.2) & (X < 7.8) & (Z < 0.5) & (
    (Y >= 55.0) | ((Z < -5.2) & (Y >= 52.0 + np.abs(X - 3.8) * 0.6))
)
put(m_cmoss, MOS_D, p=p_ms, l=7)
put(m_cmoss & (Y >= 54.2), MOS_L, p=p_ms, l=7)
# Small glowing magma crack right under the moss drip on the right brow (Detail Close-up 1: X in [2.5..4.5], Y in [51.2..52.8], Z < -5.2)
m_brow_mag = m_crown & (X >= 2.6) & (X < 4.4) & (Y >= 51.2) & (Y < 52.8) & (Z < -5.2)
put(m_brow_mag, MAG_L, p=p_cr, l=7)

# ================================================================
# 5. SPLAYED MOSSY STONE ARMS + JAGGED MAGMA CRACKS + HANGING RED TARGET BANNERS
# ================================================================
# Arms splay outward from shoulder (|X|=15.0) to forearm/fist (|X|=21.2) leaving a clear gap to the waist/torso!
for sx in (-1.0, 1.0):
    # Compact shoulder joint bridge at Y=37.0..41.5, |X|=9.2..12.2
    m_sbridge = (X * sx >= 9.0) & (X * sx < 12.2) & (Y >= 36.8) & (Y < 41.5) & (AZ < 4.0)
    put(m_sbridge, WD_D, p=newid(), l=4)

    # Stone Shoulder Pauldron: centered at |X| = 15.2, Y in [34.5, 46.8], Z in [-6.2, 6.2]
    sh_x = X * sx - 15.2
    m_shld = (np.abs(sh_x) < 4.4) & (Y >= 34.5) & (Y < 46.8) & (AZ < 6.0) & ~((np.abs(sh_x) > 3.3) & (AZ > 4.9))
    p_shl = newid()
    put(m_shld, ST, p=p_shl, l=5)
    put(m_shld & ((np.abs(sh_x) < 0.42) | (np.abs(Y - 40.5) < 0.42) | (Y < 35.8)), ST_D, p=p_shl, l=5)
    # Jagged diagonal magma crack at lower shoulder corner (Detail Close-up 3)
    sh_crk = np.abs((Y - 36.2) - (0.75 * sh_x - 0.35 * Z))
    m_sh_mag = m_shld & (Y < 39.2) & (sh_crk < 0.95) & ((sh_x < -0.5) | (Z < -2.5))
    put(m_sh_mag, MAG_D, p=p_shl, l=6)
    put(m_sh_mag & (sh_crk < 0.48), MAG_L, p=p_shl, l=6)

    # Thick Green Moss Cap + Grass Blades on top of Shoulder Pauldron (Y = 43.2..49.8)
    moss_drop = 44.2 - 1.5 * np.abs(np.sin(Z * 0.7 + sx))
    m_sh_moss = m_shld & (Y >= moss_drop)
    m_sh_top  = (np.abs(sh_x) < 4.4) & (AZ < 6.0) & (Y >= 46.5) & (Y < 47.6) & ~((np.abs(sh_x) > 3.3) & (AZ > 4.9))
    put(m_sh_moss | m_sh_top, MOS_D, p=p_ms, l=6)
    put((m_sh_moss | m_sh_top) & (Y >= 45.4), MOS_L, p=p_ms, l=6)
    for gx_off, gz_off, gh in ((-1.2, -1.8, 3.2), (1.2, 1.5, 2.8)):
        mg = (np.abs(sh_x - gx_off) < 0.85) & (np.abs(Z - gz_off) < 0.85) & (Y >= 47.2) & (Y < 47.2 + gh)
        put(mg, MOS_L, p=p_ms, l=7)

    # Narrow Elbow Stone Joint at |X| = 18.2, Y in [31.2, 35.2]
    el_x = X * sx - 18.2
    m_elbow = (np.abs(el_x) < 3.0) & (Y >= 31.2) & (Y < 35.2) & (AZ < 4.2)
    put(m_elbow, ST_D, p=newid(), l=5)
    el_crk = np.abs((Y - 33.0) - 0.5 * el_x)
    put(m_elbow & (el_crk < 0.75), MAG_L, p=24, l=6)

    # Splayed Stone Forearm & Clenched Fist: centered at |X| = 21.0, Y in [18.5, 31.8], Z in [-6.0, 5.6]
    fa_x = X * sx - 21.0
    fa_z = Z + 0.2
    m_forearm = (np.abs(fa_x) < 4.8) & (Y >= 18.5) & (Y < 31.8) & (np.abs(fa_z) < 5.8) & ~((np.abs(fa_x) > 3.6) & (np.abs(fa_z) > 4.6))
    m_fist_cut = (Y < 21.0) & (fa_x < -0.4) & (np.abs(fa_z) < 2.2)
    m_forearm &= ~m_fist_cut
    p_fa = newid()
    put(m_forearm, ST, p=p_fa, l=5)
    put(m_forearm & (Y >= 29.8), ST_L, p=p_fa, l=5)
    put(m_forearm & ((np.abs(fa_x) < 0.42) | (Y < 20.5) | (np.abs(Y - 24.5) < 0.42)), ST_D, p=p_fa, l=5)

    # Jagged V-shaped glowing magma crack on lower outer forearm (Detail Close-up 5 & LADO view: Y in [21.5..27.5])
    v_crk = np.abs((Y - 24.0) - (0.85 * np.abs(fa_z + 1.0) - 0.4 * fa_x))
    m_fa_mag = m_forearm & (v_crk < 0.95) & ((fa_x > 0.5) | (np.abs(fa_z) > 3.2))
    put(m_fa_mag, MAG_D, p=p_fa, l=6)
    put(m_fa_mag & (v_crk < 0.48), MAG_L, p=p_fa, l=6)

    # Wooden wrist strap on the BACK of the forearm ("TRASEIRA" view: Y in [24.0..27.5], Z > 4.0)
    m_fa_strap = (np.abs(fa_x) < 5.1) & (Y >= 24.0) & (Y < 27.5) & (fa_z >= 3.8) & (fa_z < 6.4)
    put(m_fa_strap, WD, p=newid(), l=6)
    put(m_fa_strap & (Y < 25.0), WD_D, p=26, l=6)

    # HANGING RED FOREARM BANNER WITH CRISP GOLDEN TARGET EMBLEM (Detail Close-up 4)
    bn_cx = 21.0 * sx
    bn_dx = X - bn_cx
    m_frod = (np.abs(bn_dx) < 4.6) & (Y >= 29.0) & (Y < 31.2) & (Z >= -7.5) & (Z < -5.3)
    put(m_frod, WD, p=newid(), l=6)
    put(m_frod & (Y >= 30.2), WD_L, p=27, l=6)
    m_fbrk = (np.abs(np.abs(bn_dx) - 2.4) < 0.85) & (Y >= 28.6) & (Y < 31.6) & (Z >= -7.8) & (Z < -5.1)
    put(m_fbrk, ST_D, p=newid(), l=7)
    put(m_fbrk & (Y >= 29.6) & (Y < 30.6) & (Z < -7.2), ST_L, p=28, l=7)

    # Red swallowtail banner hanging from rod down to Y = 14.5 (Z in [-7.3, -5.6])
    f_notch_y = 14.5 + np.clip(2.8 - np.abs(np.abs(bn_dx) - 1.9) * 1.4, 0.0, 2.8)
    m_fban = (np.abs(bn_dx) < 3.8) & (Y >= f_notch_y) & (Y < 29.2) & (Z >= -7.3) & (Z < -5.5)
    p_fb = newid()
    put(m_fban, RED_L, p=p_fb, l=6)
    put(m_fban & ((Y < f_notch_y + 1.0) | (Y > 28.0)), RED_D, p=p_fb, l=6)

    # Crisp Golden Crosshair / Target Emblem on front of red banner (Detail Close-up 4: circle ring + 4 outer ticks + center dot!)
    by_e = Y - 22.8
    r_emb = np.sqrt(bn_dx ** 2 + by_e ** 2)
    m_emb_ring  = (r_emb >= 1.55) & (r_emb < 2.45)
    m_emb_ticks = (((np.abs(bn_dx) < 0.55) & (np.abs(by_e) >= 2.2) & (np.abs(by_e) < 3.6)) |
                   ((np.abs(by_e) < 0.55) & (np.abs(bn_dx) >= 2.2) & (np.abs(bn_dx) < 3.4)))
    m_emb_dot   = (r_emb < 0.65)
    m_emblem = m_fban & (Z < -6.0) & (m_emb_ring | m_emb_ticks | m_emb_dot)
    put(m_emblem, MAG_L, p=p_fb, l=7)

# ================================================================
# SEAMS, FLOOD FILL & PALETTE SNAP
# ================================================================
solid = kind > 0
reach = np.zeros(n, bool)
reach[n[0] // 2, 10, n[2] // 2] = True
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
    ST_L, ST, ST_D, ST_S,
    MOS_L, MOS_D,
    WD_L, WD, WD_D,
    RED_L, RED_D,
    CRM_L, CRM_D,
    MAG_L, MAG_D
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
    b2.inputs['Emission Strength'].default_value = 4.5; gm.diffuse_color = cl
    o.data.materials.append(gm); o.color = cl; GL.append(o)
print('VOX_OK', int((kind > 0).sum()), 'bricks', len(body.data.polygons), 'faces')

def B(x, y, z): return Vector((x, z, y))
def render_all():
    sc = bpy.context.scene
    ENG = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items.keys() else 'BLENDER_EEVEE_NEXT'
    for sx in (1, -1):
        L = bpy.data.objects.new('EyeL%d' % sx, bpy.data.lights.new('EyeL%d' % sx, 'POINT')); sc.collection.objects.link(L)
        L.data.energy = 800; L.data.color = (1.0, .55, .12); L.data.shadow_soft_size = 1.0
        L.location = B(2.8 * sx, 48.2, -5.2)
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

    cen = (0, 31, 0); D = 124
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', -90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=76)
    for nm, a in (('rest_34', (cen, D, -32, 14)), ('rest_front', (cen, D, 0, 8)), ('rest_side', (cen, D, -90, 8)), ('rest_back', (cen, D, 180, 8)),
                  ('head34', ((0, 51, 0), 40, -22, 10)), ('face', ((0, 34, -3), 42, 0, 4)), ('footfront', ((-21.0, 23.5, -3), 38, -14, 6))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

# Rig: base -> waist -> torso -> head / armL / armR
RIG = [
    ('root', None, (0, 0, 0), (0, 17, 0)),
    ('waist', 'root', (0, 17, 0), (0, 24, 0)),
    ('torso', 'waist', (0, 24, 0), (0, 44, 0)),
    ('head', 'torso', (0, 44, 0), (0, 59, 0)),
    ('armL', 'torso', (10, 41, 0), (21, 20, 0)),
    ('armR', 'torso', (-10, 41, 0), (-21, 20, 0)),
]
OVR = [
    (solid & (Y < 17.5), 'root'),
    (solid & (Y >= 17.5) & (Y < 24.0) & (AX < 5.0), 'waist'),
    (solid & (Y >= 24.0) & (Y < 44.0) & (AX <= 10.0), 'torso'),
    (solid & (Y >= 43.5) & (AX < 9.5), 'head'),
    (solid & (X > 9.8) & (Y >= 14.0), 'armL'),
    (solid & (X < -9.8) & (Y >= 14.0), 'armR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'torso': (5, 0, -3), 'head': (6, 0, 4), 'armL': (-12, 0, 6), 'armR': (12, 0, -6)},
                 render='render' in argv)
print('BL_OK')
