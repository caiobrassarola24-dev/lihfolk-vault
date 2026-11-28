# Boxing Bag Training Dummy (stud-voxel brick pipeline) - Round 2.
# Reference = user concept sheet 1 (FRENTE, LADO ESQ., TRAS, LADO DIR. + 4 detail close-ups).
# GLOW: subtle
# Design coords: x right, y up, z back (front = -z). 1 voxel = 1 unit (= 2.5 studs in game).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', '..', 'scripts'), os.path.expanduser('~/.claude/skills/lihfolk-stud-voxel/scripts')) if os.path.exists(os.path.join(p, 'brick_rig.py'))))
import brick_rig
OUT = os.path.join(HERE, 'out_' + os.path.splitext(os.path.basename(__file__))[0]); REN = os.path.join(OUT, 'render'); os.makedirs(REN, exist_ok=True)
ID = 'BoxingDummy'

# Grid bounds: X in [-26, 20], Y in [0, 68], Z in [-16, 16]
lo = np.array((-26.0, -0.5, -16.0)); hi = np.array((20.0, 67.5, 16.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx, cy, cz, indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3)); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])

# Palette (14 solid colours)
RED_L, RED, RED_D = hx('f23838'), hx('cf2222'), hx('8e1414')        # punching bag, banner & base red stripe
WHT, CRM          = hx('f7f5f0'), hx('d8cfc2')                      # target white & dumbbell icon
TAN_L, TAN_D      = hx('f4c262'), hx('c48b32')                      # stitched leather patches & banner rings
WD_L, WD, WD_D    = hx('d6863e'), hx('a85f24'), hx('6e3b14')        # wooden gallows post, beam & brace
ST_L, ST, ST_D, ST_S = hx('c4cce0'), hx('848c9e'), hx('555a68'), hx('333640')  # chains, cuffs, rivets & heavy base
GLOW = {}

def put(m, rgb, k=1, st=True, p=0, l=0.0):
    col[m] = rgb; kind[m] = k; stud[m] = st; pid[m] = p; lvl[m] = l

NEXT = [10]
def newid(): NEXT[0] += 1; return NEXT[0]

# Key X coordinates: Post at X = -10.0, Bag at X = +6.2 -> clear 6-brick gap between post and bag!
POST_X = -10.0
BAG_X  = 6.2

# ================================================================
# 1. HEAVY IRON/STONE BASE PLATFORM (X in [-17.5, 15.5], Y in [0, 6.2], Z in [-9.2, 9.2])
# ================================================================
bx_c = (X + 1.0)
y_taper = np.clip(Y * 0.25, 0.0, 1.5)
m_base = (Y > -0.5) & (Y < 5.6) & (np.abs(bx_c) < (16.5 - y_taper)) & (AZ < (9.0 - y_taper)) & \
         ~((np.abs(bx_c) > (14.5 - y_taper)) & (AZ > (7.0 - y_taper)))
p_bs = newid()
put(m_base, ST_D, p=p_bs, l=1)
put(m_base & (Y >= 0.0) & (Y < 1.2), RED, p=p_bs, l=1)
put(m_base & (Y >= 4.4), ST, p=p_bs, l=1)

# Raised left & right bumper blocks on base (matching FRENTE & MODELO BLOCO)
m_bump_L = (Y >= 0.0) & (Y < 6.4) & (X > -17.0) & (X < -4.2) & (AZ < 8.4) & ~((X < -15.5) & (AZ > 6.8))
m_bump_R = (Y >= 0.0) & (Y < 6.4) & (X > 9.0) & (X < 14.8) & (AZ < 8.4) & ~((X > 13.4) & (AZ > 6.8))
m_bumps = m_bump_L | m_bump_R
put(m_bumps, ST, p=newid(), l=2)
put(m_bumps & (Y >= 5.0), ST_L, p=12, l=2)
put(m_bumps & (Y < 1.2), RED_L, p=12, l=2)
m_tray = (Y >= 4.4) & (Y < 5.8) & (X >= -4.2) & (X <= 9.0) & (AZ < 5.6)
put(m_tray, ST_S, p=p_bs, l=2)

# ================================================================
# 2. POST IRON SOCKET COLLAR (X centered at POST_X = -10.0, Y = 6.0..14.0)
# ================================================================
px = X - POST_X
m_plinth = (Y >= 6.0) & (Y < 8.4) & (np.abs(px) < 5.2) & (AZ < 5.2) & ~((np.abs(px) > 4.2) & (AZ > 4.2))
put(m_plinth, WD_D, p=newid(), l=2)
put(m_plinth & (Y >= 7.4), WD, p=13, l=2)

soc_r = 4.7 - np.clip((Y - 8.4) * 0.12, 0.0, 0.7)
m_socket = (Y >= 8.4) & (Y < 14.0) & (np.abs(px) < soc_r) & (AZ < soc_r) & ~((np.abs(px) > soc_r - 1.0) & (AZ > soc_r - 1.0))
p_soc = newid()
put(m_socket, ST, p=p_soc, l=3)
put(m_socket & (Y >= 12.8), ST_L, p=p_soc, l=3)
put(m_socket & ((np.abs(px) > 3.4) & (AZ > 3.4)), ST_D, p=p_soc, l=3)
m_soc_riv = (Y >= 10.2) & (Y < 12.2) & (
    ((np.abs(px) < 0.95) & (AZ >= soc_r - 0.2) & (AZ < soc_r + 0.9)) |
    ((AZ < 0.95) & (np.abs(px) >= soc_r - 0.2) & (np.abs(px) < soc_r + 0.9))
)
put(m_soc_riv, ST_L, p=newid(), l=4)

# ================================================================
# 3. VERTICAL WOODEN POST (X = -10.0, Y = 14.0..63.2) + SLOPED TOP BEAM + DIAGONAL BRACE
# ================================================================
m_post = (Y >= 14.0) & (Y < 63.2) & (np.abs(px) < 3.4) & (AZ < 3.4) & ~((np.abs(px) > 2.6) & (AZ > 2.6))
p_pst = newid()
put(m_post, WD, p=p_pst, l=2)
put(m_post & ((Z < -2.2) | (Y >= 62.0)), WD_L, p=p_pst, l=2)
put(m_post & ((np.abs(px) < 0.42) | (np.abs(Z) < 0.42) | (Z > 2.3)), WD_D, p=p_pst, l=2)

# Diagonal wooden brace between post (X=-7, Y=46) and top beam (X=0, Y=56)
brace_d = np.abs((Y - 46.5) - 1.35 * (X + 7.2))
m_brace = (X >= -7.5) & (X < 0.5) & (Y >= 44.5) & (Y < 56.5) & (AZ < 2.3) & (brace_d < 2.5)
p_br = newid()
put(m_brace, WD, p=p_br, l=2)
put(m_brace & (brace_d > 1.5), WD_D, p=p_br, l=2)

# Top wooden beam: slopes slightly upward from left (Y_center = 56.8 at X=-15) to right (Y_center = 59.5 at X=+11.5)
beam_yc = 57.5 + np.clip((X + 10.0) * 0.1, -0.6, 1.8)
ay_bm = np.abs(Y - beam_yc)
m_beam = (X >= -15.0) & (X < 11.5) & (ay_bm < 3.1) & (AZ < 3.2) & ~((ay_bm > 2.3) & (AZ > 2.4))
p_bm = newid()
put(m_beam, WD, p=p_bm, l=3)
put(m_beam & ((Y >= beam_yc + 1.6) | (Z < -2.1)), WD_L, p=p_bm, l=3)
put(m_beam & ((ay_bm < 0.4) | (Y < beam_yc - 1.8)), WD_D, p=p_bm, l=3)

# Two heavy steel brackets on top beam:
# Left bracket around post junction: X in [-12.5, -7.2]
# Right bracket above punching bag:   X in [3.4, 8.8]
for bx0, bx1 in ((-12.5, -7.2), (3.4, 8.8)):
    bxc = 0.5 * (bx0 + bx1)
    byc = 57.5 + np.clip((bxc + 10.0) * 0.1, -0.6, 1.8)
    ay_bk = np.abs(Y - byc)
    m_brk = (X >= bx0) & (X < bx1) & (ay_bk < 4.0) & (AZ < 4.2) & ~((ay_bk > 3.0) & (AZ > 3.2))
    p_bk = newid()
    put(m_brk, ST, p=p_bk, l=4)
    put(m_brk & (Y >= byc + 2.4), ST_L, p=p_bk, l=4)
    put(m_brk & ((Y < byc - 2.6) | (np.abs(X - bx0) < 0.4) | (np.abs(X - bx1) < 0.4)), ST_D, p=p_bk, l=4)
    m_briv = (np.abs(X - bxc) < 0.9) & (ay_bk < 0.9) & (AZ >= 4.0) & (AZ < 5.0)
    put(m_briv, ST_L, p=newid(), l=5)

# ================================================================
# 4. LEFT HANGING RED BANNER WITH WHITE DUMBBELL ICON (X in [-23.0, -13.4], Y in [30.0, 49.5])
# ================================================================
m_brod = (X >= -23.8) & (X < -13.0) & (np.abs(Y - 48.0) < 1.2) & (AZ < 1.2)
put(m_brod, WD_D, p=newid(), l=3)
m_bcol = (np.abs(px) < 3.9) & (Y >= 46.4) & (Y < 49.6) & (AZ < 3.9) & ~((np.abs(px) > 3.0) & (AZ > 3.0))
put(m_bcol, ST_D, p=newid(), l=4)
m_bloops = ((np.abs(X + 21.4) < 1.0) | (np.abs(X + 15.6) < 1.0)) & (Y >= 46.0) & (Y < 49.8) & (AZ < 1.8)
put(m_bloops, TAN_L, p=newid(), l=4)
put(m_bloops & (Y < 47.2), TAN_D, p=19, l=4)

bn_x = X + 18.5
notch_y = 30.0 + np.clip(2.8 - np.abs(np.abs(bn_x) - 2.1) * 1.35, 0.0, 2.8)
m_banner = (np.abs(bn_x) < 4.2) & (Y >= notch_y) & (Y < 47.2) & (AZ < 0.9)
p_bn = newid()
put(m_banner, RED, p=p_bn, l=4)
put(m_banner & ((np.abs(bn_x) > 3.2) | (Y >= 45.8)), RED_L, p=p_bn, l=4)
put(m_banner & (Y < notch_y + 1.1), RED_D, p=p_bn, l=4)

by_d = np.abs(Y - 39.5)
m_db_bar   = (np.abs(bn_x) < 1.4) & (by_d < 0.65)
m_db_inner = (np.abs(np.abs(bn_x) - 1.8) < 0.55) & (by_d < 2.2)
m_db_outer = (np.abs(np.abs(bn_x) - 2.8) < 0.55) & (by_d < 1.4)
m_dumbbell = (m_db_bar | m_db_inner | m_db_outer) & (AZ < 1.2)
put(m_dumbbell, WHT, p=newid(), l=5)

# ================================================================
# 5. SWIVEL MOUNT + 4 SEPARATED STEEL CHAINS (X centered at BAG_X = +6.2, Y in [43.0, 55.5])
# ================================================================
bx_bag = X - BAG_X
r_bag = np.sqrt(bx_bag ** 2 + Z ** 2)

# Top swivel ring under right beam bracket (Y = 52.0..55.5)
m_swiv = (Y >= 52.0) & (Y < 55.5) & (r_bag < 2.4)
put(m_swiv, ST, p=newid(), l=4)
put(m_swiv & (Y >= 53.8), ST_D, p=22, l=4)
m_hook = (Y >= 49.8) & (Y < 52.5) & (r_bag < 1.6)
put(m_hook, ST_L, p=22, l=5)

# 4 distinct, well-separated chain strands from (BAG_X ± 1.2, 50.5, ±1.2) to (BAG_X ± 4.8, 42.8, ±4.8)
p_ch = newid()
for sx in (-1.0, 1.0):
    for sz in (-1.0, 1.0):
        t_ch = np.clip((50.5 - Y) / 7.7, 0.0, 1.0)
        cx_t = BAG_X + sx * (1.1 + 3.8 * t_ch)
        cz_t = sz * (1.1 + 3.8 * t_ch)
        d_ch = np.sqrt((X - cx_t) ** 2 + (Z - cz_t) ** 2)
        m_ch = (Y >= 42.5) & (Y < 50.8) & (d_ch < 1.05)
        link_step = ((np.floor((Y - 42.5) / 1.6) % 2) == 0)
        put(m_ch & link_step, ST_L, p=p_ch, l=5)
        put(m_ch & ~link_step, ST, p=p_ch, l=5)

# ================================================================
# 6. PUNCHING BAG (X centered at +6.2, Z centered at 0.0, Y in [9.5, 45.8])
#    + TOP/BOTTOM STEEL BANDS & LUGS + FRONT TARGET + NON-OVERLAPPING STITCHED PATCHES
# ================================================================
r_oct = np.maximum(r_bag, (np.abs(bx_bag) + AZ) * 0.73)

m_bot_loop = (Y >= 9.0) & (Y < 10.8) & (r_bag < 1.6)
put(m_bot_loop, ST, p=newid(), l=4)

r_bcap = 3.4 + np.clip((Y - 10.8) / 3.8, 0.0, 1.0) * 3.8
m_bcap = (Y >= 10.8) & (Y < 14.6) & (r_oct < r_bcap)
p_bc = newid()
put(m_bcap, ST_D, p=p_bc, l=3)
put(m_bcap & (Y < 12.2), ST_S, p=p_bc, l=3)

# Main red leather bag cylinder (Y = 14.6..42.8, radius 7.1)
m_bag = (Y >= 14.6) & (Y < 42.8) & (r_oct < 7.1)
p_bg = newid()
put(m_bag, RED, p=p_bg, l=3)
put(m_bag & (bx_bag < 1.5) & (Z < -2.8), RED_L, p=p_bg, l=3)
put(m_bag & ((bx_bag > 4.2) | (Z > 4.2)), RED_D, p=p_bg, l=3)

# Domed red leather top cap (Y = 42.8..45.6)
r_tcap = 6.6 - np.clip((Y - 42.8) / 2.8, 0.0, 1.0) * 3.0
m_tcap = (Y >= 42.8) & (Y < 45.6) & (r_oct < r_tcap)
put(m_tcap, RED, p=p_bg, l=3)
put(m_tcap & (Z < 0), RED_L, p=p_bg, l=3)

# Top Steel Strap Band (Y = 38.0..42.8) & Bottom Steel Strap Band (Y = 14.6..19.2)
for by0, by1 in ((38.0, 42.8), (14.6, 19.2)):
    m_band = (Y >= by0) & (Y < by1) & (r_oct >= 5.9) & (r_oct < 7.4)
    p_bd = newid()
    put(m_band, ST_D, p=p_bd, l=4)
    put(m_band & ((Y >= by1 - 0.9) | (Y < by0 + 0.9)), ST_S, p=p_bd, l=4)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            lx = BAG_X + sx * 4.8; lz = sz * 4.8
            m_lug = (Y >= by0 - 0.3) & (Y < by1 + 0.5) & (np.abs(X - lx) < 1.6) & (np.abs(Z - lz) < 1.6) & (r_oct >= 5.8) & (r_oct < 7.9)
            put(m_lug, ST, p=p_bd, l=5)
            put(m_lug & (Y >= by1 - 0.6), ST_L, p=p_bd, l=5)
            byc = 0.5 * (by0 + by1)
            m_lriv = (np.abs(Y - byc) < 0.8) & (np.abs(X - lx) < 1.0) & (np.abs(Z - lz) < 1.0) & (r_oct >= 7.2) & (r_oct < 8.4)
            put(m_lriv, ST_L, p=newid(), l=6)

# FRONT BULLSEYE TARGET ON PUNCHING BAG (centered at bx_bag = +1.0, Y = 26.8, radius 5.5 -> clearly below/right of upper-left stitch!)
tx_c = bx_bag - 1.0
ty_c = Y - 26.8
r_tgt = np.sqrt(tx_c ** 2 + ty_c ** 2)
m_bsurf = (Z < -4.8) & (r_oct >= 6.0) & (r_oct < 7.5) & (Y >= 19.5) & (Y < 35.0)
m_t_dot   = m_bsurf & (r_tgt < 1.5)
m_t_w1    = m_bsurf & (r_tgt >= 1.5) & (r_tgt < 2.9)
m_t_r1    = m_bsurf & (r_tgt >= 2.9) & (r_tgt < 4.2)
m_t_w2    = m_bsurf & (r_tgt >= 4.2) & (r_tgt < 5.6)
p_tg = newid()
put(m_t_w2 | m_t_w1, WHT, p=p_tg, l=5)
put(m_t_r1 | m_t_dot, RED_L, p=p_tg, l=5)

# TAN CROSS-STITCHED BATTLE SCARS (Close-up 3: 3 crisp separated bars over a thin dark seam, completely clear of the target!)
p_st = newid()
# 1) Upper-left front stitch scar: centered at bx_bag = -4.8, Y = 33.8
st1_u = (bx_bag + 4.8) * 0.86 + (Y - 33.8) * 0.50
st1_v = -(bx_bag + 4.8) * 0.50 + (Y - 33.8) * 0.86
m_scar1_seam = (Z < -2.0) & (r_oct >= 6.1) & (r_oct < 7.4) & (np.abs(st1_u) < 0.55) & (np.abs(st1_v) < 3.4) & (r_tgt > 6.2)
m_scar1_bars = (Z < -2.0) & (r_oct >= 6.3) & (r_oct < 7.7) & (np.abs(st1_u) < 1.6) & (r_tgt > 6.0) & (
    (np.abs(st1_v - 2.1) < 0.48) | (np.abs(st1_v) < 0.48) | (np.abs(st1_v + 2.1) < 0.48)
)
put(m_scar1_seam, RED_D, p=p_st, l=5)
put(m_scar1_bars, TAN_L, p=p_st, l=6)

# 2) Back stitch scar ("TRAS" view: centered at bx_bag = 0.0, Y = 29.5, Z > +4.8)
st2_u = bx_bag * 0.86 - (Y - 29.5) * 0.50
st2_v = bx_bag * 0.50 + (Y - 29.5) * 0.86
m_scar2_seam = (Z > 4.6) & (r_oct >= 6.1) & (r_oct < 7.4) & (np.abs(st2_u) < 0.6) & (np.abs(st2_v) < 3.6)
m_scar2_bars = (Z > 4.6) & (r_oct >= 6.3) & (r_oct < 7.7) & (np.abs(st2_u) < 1.7) & (
    (np.abs(st2_v - 2.2) < 0.48) | (np.abs(st2_v) < 0.48) | (np.abs(st2_v + 2.2) < 0.48)
)
put(m_scar2_seam, RED_D, p=p_st, l=5)
put(m_scar2_bars, TAN_L, p=p_st, l=6)

# ================================================================
# SEAMS, FLOOD FILL & PALETTE SNAP
# ================================================================
solid = kind > 0
reach = np.zeros(n, bool)
reach[int(POST_X - lo[0]), 3, int(0 - lo[2])] = True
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
    RED_L, RED, RED_D,
    WHT, CRM,
    TAN_L, TAN_D,
    WD_L, WD, WD_D,
    ST_L, ST, ST_D, ST_S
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

    cen = (-2.0, 32.0, 0.0); D = 124
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', -90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=76)
    for nm, a in (('rest_34', (cen, D, -28, 14)), ('rest_front', (cen, D, 0, 6)), ('rest_side', (cen, D, -90, 6)), ('rest_back', (cen, D, 180, 6)),
                  ('head34', ((6.2, 52.0, 0), 42, -28, 10)), ('face', ((6.2, 28.5, 0), 44, 0, 4)), ('footfront', ((-18.5, 39.5, 0), 42, -18, 6))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

# Rig: base/frame + swinging chain + punching bag + hanging banner
RIG = [
    ('root', None, (POST_X, 0, 0), (POST_X, 58, 0)),
    ('chains', 'root', (BAG_X, 55, 0), (BAG_X, 44, 0)),
    ('bag', 'chains', (BAG_X, 44, 0), (BAG_X, 10, 0)),
    ('banner', 'root', (-18.5, 48, 0), (-18.5, 30, 0)),
]
OVR = [
    (solid, 'root'),
    (solid & (X > -2.0) & (Y >= 43.0) & (Y < 55.0), 'chains'),
    (solid & (X > -2.0) & (Y >= 8.5) & (Y < 45.2), 'bag'),
    (solid & (X < -13.2) & (Y >= 29.0) & (Y < 48.0), 'banner'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'chains': (0, 0, 8), 'bag': (0, 0, 12)},
                 render='render' in argv)
print('BL_OK')
