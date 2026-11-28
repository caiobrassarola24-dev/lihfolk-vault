# Infernal Dragon - Premium Training-Area Creature (stud-voxel brick pipeline).
# Reference = user concept sheet "INFERNAL DRAGON" (FRONT, BACK, SIDE, 3/4, TOP + 4 detail close-ups).
# GLOW: subtle
# Design coords: x right, y up, z back (front = -z). 1 voxel = 1 unit (= 2.5 studs in game).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', '..', 'scripts'), os.path.expanduser('~/.claude/skills/lihfolk-stud-voxel/scripts')) if os.path.exists(os.path.join(p, 'brick_rig.py'))))
import brick_rig
OUT = os.path.join(HERE, 'out_' + os.path.splitext(os.path.basename(__file__))[0]); REN = os.path.join(OUT, 'render'); os.makedirs(REN, exist_ok=True)
ID = 'InfernalDragon'
STUD_PNG = os.path.join(HERE, '..', '..', 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-66, 66], Y in [0, 74], Z in [-54, 62]
lo = np.array((-66.0, -0.5, -54.0)); hi = np.array((66.0, 73.5, 62.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours - matched to "COLOR PALETTE (REFERENCE)")
PRP_L, PRP, PRP_D = hx('634880'), hx('483260'), hx('2d1e3e')        # dark purple-slate armor scales & wing arms
RED_L, RED, RED_D = hx('d4382c'), hx('9e1f24'), hx('661216')        # crimson dragon hide & wing membranes
GLD_L, GLD, GLD_D = hx('ffd452'), hx('f2a222'), hx('b56c12')        # royal gold armor trim, cuffs, V-collar & horns
SLV_L, SLV_D      = hx('c4bacb'), hx('8e8496')                      # layered silver chest scale plates
IVR_L, IVR_D      = hx('f5e0ca'), hx('c9ae94')                      # ivory white blocky claws & fangs
LAV_Y, LAV_O      = hx('ffe048'), hx('ff7814')                      # solid bright yellow/orange lava veins & wing edge
BLK               = hx('160f20')                                    # deep crease
GLOW = {2: hx('ff6410'), 3: hx('ffc424'), 4: hx('fff49c')}          # glowing lava core, eyes, mouth, chest & wing diamond gems

def put(m, rgb, k=1, st=True, p=0, l=0.0):
    col[m] = rgb; kind[m] = k; stud[m] = st; pid[m] = p; lvl[m] = l

def sd_ell(c, r, xs=AX):
    px, py, pz = (xs - c[0]) / r[0], (Y - c[1]) / r[1], (Z - c[2]) / r[2]
    k0 = np.sqrt(px * px + py * py + pz * pz)
    k1 = np.sqrt((px / r[0]) ** 2 + (py / r[1]) ** 2 + (pz / r[2]) ** 2) + 1e-9
    return k0 * (k0 - 1) / k1

def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)

def sd_cap(a, b, ra, rb, xs=AX):
    a = np.array(a, float); b = np.array(b, float); ab = b - a
    t = np.clip(((xs - a[0]) * ab[0] + (Y - a[1]) * ab[1] + (Z - a[2]) * ab[2]) / ab.dot(ab), 0, 1)
    d = np.sqrt((xs - a[0] - ab[0] * t) ** 2 + (Y - a[1] - ab[1] * t) ** 2 + (Z - a[2] - ab[2] * t) ** 2)
    return d - (ra + (rb - ra) * t)

def sd_chain(pts, radii, xs=AX):
    d = np.full(n, 1e9, np.float32)
    for i in range(len(pts) - 1): d = np.minimum(d, sd_cap(pts[i], pts[i + 1], radii[i], radii[i + 1], xs))
    return d

def chain(pts, radii, xs=AX): return sd_chain(pts, radii, xs) <= 0

def box(x0, x1, y0, y1, z0, z1):
    return (AX >= x0) & (AX < x1) & (Y >= y0) & (Y < y1) & (Z >= z0) & (Z < z1)

NEXT = [10]
def newid(): NEXT[0] += 1; return NEXT[0]

# ================================================================
# 1. BODY, NECK, TAIL & 4 LEGS (Blocky purple-red armored dragon torso)
# ================================================================
d_body = sd_ell((0, 20.0, -10.0), (13.5, 11.5, 13.0))                 # broad chest
d_body = smin(d_body, sd_ell((0, 20.5, 4.0), (12.5, 10.5, 15.0)), 4)  # mid barrel
d_body = smin(d_body, sd_ell((0, 19.5, 17.0), (11.5, 10.0, 11.0)), 4) # hips
NECK = [(0, 24, -15), (0, 32, -20), (0, 39, -24), (0, 43, -28)]
d_body = smin(d_body, sd_chain(NECK, [9.5, 8.2, 7.4, 7.0]), 3.5)

# Tail curving back and slightly up at the tip (Z = 20..53)
TAIL = [(0, 18.5, 20), (0, 14.2, 30), (0, 11.0, 40), (0, 10.5, 48), (0, 14.0, 53)]
d_tail = sd_chain(TAIL, [9.0, 7.2, 5.6, 4.4, 3.6])
d_body = smin(d_body, d_tail, 3.0)

# Front & Rear Legs: planted wide and strong
d_fleg = sd_chain([(13.5, 21.0, -12.0), (16.5, 13.0, -15.0), (18.0, 5.5, -18.5)], [7.6, 6.2, 5.8])
d_rleg = sd_chain([(12.5, 19.5, 15.0), (15.5, 12.5, 13.0), (16.5, 5.5, 15.5)], [8.0, 6.2, 5.6])
d_all = smin(d_body, np.minimum(d_fleg, d_rleg), 2.5)

m_core = (d_all < 0) & (Y >= 0.0)
p_bd = newid()
put(m_core, RED, p=p_bd, l=1)
# Dark purple armor plates over upper back, neck, upper tail & outer legs
m_upper_armor = m_core & ((Y > 18.0) | (AX > 11.5)) & (d_all > -3.0)
put(m_upper_armor, PRP, p=p_bd, l=2)
put(m_upper_armor & (Y > 28.0), PRP_L, p=p_bd, l=2)
# Blocky scale grid seams & glowing lava cracks on belly/flanks/tail
grid_seam = ((np.abs(X % 4.0) < 0.45) | (np.abs(Y % 4.0) < 0.45) | (np.abs(Z % 4.5) < 0.45)) & (d_all > -1.8)
put(m_core & grid_seam & ~m_upper_armor, RED_D, p=p_bd, l=1)
put(m_upper_armor & grid_seam, PRP_D, p=p_bd, l=2)

# Glowing lava cracks on lower belly, neck sides & tail underside (CHEST ARMOR DETAIL & TAIL DETAIL)
lava_vein = (np.abs(np.sin(X * 0.55 + Z * 0.45) + np.cos(Y * 0.6 - Z * 0.35)) < 0.24) & (d_all > -1.6)
m_belly_lava = m_core & lava_vein & ((Y < 19.5) | ((Z < -14.0) & (AX > 4.5))) & (Z < 22.0)
put(m_belly_lava, LAV_O, p=p_bd, l=2); keep[m_belly_lava] = True
put(m_belly_lava & (np.abs(np.sin(X * 0.55 + Z * 0.45)) < 0.12), LAV_Y, p=p_bd, l=2)

# Segmented Tail Rings & Glowing Lava Seams (TAIL DETAIL: Z in [22..52])
tail_mask = (d_tail < 0.5) & (Z >= 22.0)
tail_seg_seam = tail_mask & (np.abs((Z - 22.0) % 4.5) < 0.75)
put(tail_mask & (Y >= 11.5), PRP, p=newid(), l=3)
put(tail_mask & (Y < 11.5), RED, p=12, l=3)
put(tail_seg_seam & (Y < 14.0), LAV_Y, p=12, l=3); keep[tail_seg_seam] = True
put(tail_seg_seam & (Y >= 14.0), PRP_D, p=12, l=3)

# Faceted Glowing Golden-Orange Diamond Flame Tail Tip (TAIL DETAIL: Z in [49..60], Y in [10..24])
tz_c = Z - 54.0; ty_c = Y - 16.5
d_t_spade = (AX / 4.2) + np.abs(ty_c - 0.55 * tz_c) / 6.5 + np.abs(tz_c) / 6.5
m_tspade = (d_t_spade < 1.0) & (Z >= 48.0)
p_tsp = newid()
put(m_tspade, LAV_O, p=p_tsp, l=5); keep[m_tspade] = True
put(m_tspade & ((Y > 16.5) | (AX < 1.8)), LAV_Y, p=p_tsp, l=5)
put(m_tspade & (d_t_spade < 0.65), GLOW[3], k=3, st=False, p=p_tsp, l=6)

# ================================================================
# 2. LAYERED SILVER CHEST SCALES + GOLDEN V-COLLAR + GLOWING DIAMOND CHEST GEM (CHEST ARMOR DETAIL)
# ================================================================
# Layered silver-grey chevron plates down the front of neck & chest (|X| < 7.5, Y in [12..38], Z in [-27..-15])
z_front_neck = np.interp(Y, [12, 18, 25, 33, 39], [-18.5, -22.5, -24.0, -25.5, -28.0])
m_silver_chest = (AX < (7.2 - np.clip((22.0 - Y) * 0.25, 0.0, 3.2))) & (Y >= 11.5) & (Y < 38.0) & \
                 (Z >= z_front_neck - 2.2) & (Z < z_front_neck + 2.5)
p_slv = newid()
put(m_silver_chest, SLV_L, p=p_slv, l=4)
# Chevron V-grooves on silver chest plates every 3.2 bricks in Y
chev_y = (Y - 0.35 * AX) % 3.2
put(m_silver_chest & (chev_y < 0.75), SLV_D, p=p_slv, l=4)

# Heavy Golden V-Collar across the chest + Center Diamond Medallion (centered at X=0, Y=22.5, Z=-24.5)
v_collar_y = 22.2 + 0.55 * AX
m_vcollar = (AX < 13.5) & (np.abs(Y - v_collar_y) < 2.2) & (Z >= -25.8) & (Z < -16.0) & (d_all < 2.2)
p_vc = newid()
put(m_vcollar, GLD, p=p_vc, l=5); keep[m_vcollar] = True
put(m_vcollar & (Y >= v_collar_y + 0.6), GLD_L, p=p_vc, l=5)
put(m_vcollar & (Y < v_collar_y - 0.8), GLD_D, p=p_vc, l=5)

# Center Golden Diamond Medallion + Glowing Yellow-Orange Diamond Gem (X=0, Y=22.5, Z=-26.8..-21.5)
d_cgem = (AX / 5.5) + (np.abs(Y - 22.5) / 5.5)
m_cgem_frame = (d_cgem < 1.0) & (Z >= -26.5) & (Z < -21.5)
put(m_cgem_frame, GLD, p=p_vc, l=6); keep[m_cgem_frame] = True
put(m_cgem_frame & (Y >= 22.5), GLD_L, p=p_vc, l=6)
put(m_cgem_frame & (d_cgem >= 0.82) & (Y < 22.5), GLD_D, p=p_vc, l=6)
m_cgem_core = (d_cgem < 0.58) & (Z >= -26.8) & (Z < -22.8)
put(m_cgem_core, GLOW[3], k=3, st=False, p=newid(), l=7)

# ================================================================
# 3. GOLD-TRIMMED PURPLE SHOULDER PAULDRONS + FOREARM GOLD BRACERS + BLOCKY IVORY CLAWS
# ================================================================
# Stepped Purple & Gold Pauldrons over front shoulders (|X| in [11.5..22.5], Y in [19.0..28.5], Z in [-20.0..-7.5])
m_pauld = (AX >= 11.5) & (AX < 22.5) & (Y >= 19.0) & (Y < 28.5) & (Z >= -20.0) & (Z < -7.5) & \
          ((d_fleg < 2.2) & (d_fleg > -2.0))
p_pld = newid()
put(m_pauld, PRP, p=p_pld, l=5)
put(m_pauld & (Y >= 26.2), PRP_L, p=p_pld, l=5)
# Thick Gold Borders & Studs on Shoulder Pauldrons
m_pauld_gld = m_pauld & ((Y < 21.0) | (Y >= 27.0) | (np.abs(Z + 19.2) < 1.2) | (np.abs(Z + 8.5) < 1.2) | (np.abs(AX - 17.0) < 0.9))
put(m_pauld_gld, GLD, p=p_pld, l=6)
put(m_pauld_gld & (Y >= 26.5), GLD_L, p=p_pld, l=6)

# Double Golden Forearm Cuffs / Bracers (|X| in [13.5..23.5], Y in [8.0..15.5], Z in [-23.5..-12.5])
m_bracer = (AX >= 13.0) & (AX < 23.5) & (Y >= 8.0) & (Y < 15.8) & (Z >= -24.0) & (Z < -12.0) & ((d_fleg < 1.8) & (d_fleg > -1.5))
p_brc = newid()
put(m_bracer, GLD, p=p_brc, l=5)
put(m_bracer & ((np.abs(Y - 11.8) < 1.1) & (AX > 18.0)), PRP, p=p_brc, l=5)
put(m_bracer & (Y >= 14.2), GLD_L, p=p_brc, l=5)
put(m_bracer & (Y < 9.2), GLD_D, p=p_brc, l=5)

# Front & Rear Feet: 3 thick crimson/purple toes + big blocky Ivory White Claws!
for (fx_c, fz_c, tw) in ((18.0, -19.5, 7.2), (16.5, 15.0, 6.6)):
    m_foot_pad = (np.abs(AX - fx_c) < tw) & (Y >= 0.0) & (Y < 5.5) & (Z >= fz_c - 4.5) & (Z < fz_c + 5.5)
    put(m_foot_pad, RED, p=newid(), l=3)
    put(m_foot_pad & (Y >= 4.0), PRP, p=18, l=3)
    # 3 distinct toes + ivory claws sticking forward
    for ti, tx_off in enumerate((-4.4, 0.0, 4.4)):
        tcx = fx_c + tx_off * (tw / 7.0)
        m_toe = (np.abs(AX - tcx) < 1.85) & (Y >= 0.0) & (Y < 5.2) & (Z >= fz_c - 8.2) & (Z < fz_c - 3.5)
        put(m_toe, RED_L, p=newid(), l=4)
        put(m_toe & (Y >= 3.8), PRP_L, p=19, l=4)
        # Blocky Ivory Claw in front of each toe
        m_claw = (np.abs(AX - tcx) < 1.75) & (Y >= 0.0) & (Y < 4.4) & (Z >= fz_c - 12.2) & (Z < fz_c - 7.8) & \
                 (Y < 4.4 - np.clip((-Z + fz_c - 9.0) * 0.7, 0.0, 2.4))
        put(m_claw, IVR_L, p=newid(), l=5)
        put(m_claw & (Y < 1.2), IVR_D, p=20, l=5)

# ================================================================
# 4. DRAGON HEAD: PURPLE ARMOR + FOREHEAD DIAMOND GEM + GLOWING MOUTH/EYES + SEGMENTED GOLD HORNS (HEAD DETAIL)
# ================================================================
# Cranium & Upper Snout (Y in [41.0..53.5], Z in [-49.0..-26.0])
snout_w = np.interp(Z, [-49, -42, -35, -26], [5.2, 6.8, 9.5, 9.0])
snout_top = np.interp(Z, [-49, -40, -33, -26], [47.2, 48.5, 52.8, 52.0])
m_upper_head = (AX < snout_w) & (Y >= 41.5) & (Y < snout_top) & (Z >= -49.0) & (Z < -26.0) & \
               ~((AX > snout_w - 1.4) & (Y > snout_top - 1.4))
p_hd = newid()
put(m_upper_head, PRP, p=p_hd, l=5)
put(m_upper_head & (Y >= snout_top - 1.8), PRP_L, p=p_hd, l=5)
put(m_upper_head & ((np.abs(X % 3.5) < 0.4) | (Y < 42.8)), PRP_D, p=p_hd, l=5)
# Nostril cutouts on front of snout
m_nostril = (np.abs(AX - 2.6) < 1.0) & (Y >= 45.2) & (Y < 47.0) & (Z >= -49.2) & (Z < -46.8)
put(m_nostril, BLK, st=False, p=p_hd, l=5)

# Lower Roaring Jaw (Y in [31.2..40.5], Z in [-46.5..-27.0], angled wide open at front)
jaw_y_bot = np.interp(Z, [-46.5, -38.0, -28.0], [31.2, 33.6, 37.8])
jaw_y_top = jaw_y_bot + 3.8
jaw_w     = np.interp(Z, [-46.5, -38.0, -28.0], [4.6, 6.0, 7.6])
m_jaw = (AX < jaw_w) & (Y >= jaw_y_bot) & (Y < jaw_y_top) & (Z >= -46.5) & (Z < -28.0)
p_jw = newid()
put(m_jaw, PRP, p=p_jw, l=4)
put(m_jaw & (Y < jaw_y_bot + 1.4), PRP_D, p=p_jw, l=4)

# Glowing Molten Fire Recessed Inside Mouth Cavity & Throat (behind front lower lip & fangs: Z in [-44.2..-28.5])
m_mouth_fire = (AX < (jaw_w - 1.4)) & (Y >= jaw_y_top - 0.8) & (Y < 41.8) & (Z >= -44.2) & (Z < -28.5)
put(m_mouth_fire, GLOW[3], k=3, st=False, p=newid(), l=5)

# Sharp Ivory Fangs along Upper Snout & Lower Jaw rims (HEAD DETAIL)
p_fng = newid()
for zf, fh in ((-47.5, 3.4), (-44.2, 2.5), (-41.0, 2.4), (-37.8, 2.2)):
    xf = float(np.interp(zf, [-49, -42, -35], [4.4, 5.8, 7.8]))
    m_uf = (np.abs(AX - xf) < 0.85) & (np.abs(Z - zf) < 0.85) & (Y >= 41.8 - fh) & (Y < 42.0)
    put(m_uf, IVR_L, st=False, p=p_fng, l=6)
# Front upper corner fangs
m_uf_front = (np.abs(AX - 2.2) < 0.75) & (Z >= -48.6) & (Z < -47.0) & (Y >= 39.2) & (Y < 41.8)
put(m_uf_front, IVR_L, st=False, p=p_fng, l=6)
for zf, fh in ((-45.2, 3.0), (-41.8, 2.3), (-38.5, 2.0)):
    xf = float(np.interp(zf, [-46.5, -38.0], [3.6, 5.0]))
    jy = float(np.interp(zf, [-46.5, -38.0], [35.0, 37.2]))
    m_lf = (np.abs(AX - xf) < 0.8) & (np.abs(Z - zf) < 0.8) & (Y >= jy) & (Y < jy + fh)
    put(m_lf, IVR_L, st=False, p=p_fng, l=6)

# Slanted Glowing Orange-Yellow Angry Eyes (HEAD DETAIL: |X| in [3.2..8.2], Y in [45.0..48.4], Z in [-40.8..-35.2])
m_eye_sock = (AX >= 3.0) & (AX < 8.4) & (Y >= 44.8) & (Y < 48.4) & (Z >= -40.8) & (Z < -35.2)
put(m_eye_sock, BLK, st=False, p=p_hd, l=5)
eye_slant = 45.1 + 0.44 * (AX - 3.2)
m_eyes = (AX >= 3.2) & (AX < 8.1) & (Y >= eye_slant) & (Y < eye_slant + 2.3) & (Z >= -40.5) & (Z < -35.6)
put(m_eyes, GLOW[3], k=3, st=False, p=newid(), l=6)

# Heavy Angry Purple Brow + Golden Forehead Diamond Gem (HEAD DETAIL: centered at X=0, Y=50.5, Z=-40.5)
m_brow_ridge = (AX < 8.8) & (Y >= 47.8) & (Y < 53.0) & (Z >= -41.5) & (Z < -34.5) & (Y >= 47.2 + 0.35 * AX)
put(m_brow_ridge, PRP_L, p=p_hd, l=6)
d_hgem = (AX / 3.4) + (np.abs(Y - 50.5) / 3.2)
m_hgem_frame = (d_hgem < 1.0) & (Z >= -42.5) & (Z < -38.5)
put(m_hgem_frame, GLD, p=newid(), l=7); keep[m_hgem_frame] = True
put(m_hgem_frame & (Y >= 50.5), GLD_L, p=25, l=7)
put(m_hgem_frame & (d_hgem < 0.52) & (Z < -40.2), GLOW[3], k=3, st=False, p=25, l=7)

# Segmented Curved Golden Bull Horns + Glowing Inner Crest Horns (HEAD DETAIL & FRONT VIEW)
# Golden socket base at (|X|=8.5, Y=50.5, Z=-33.0) -> sweeps out to |X|=16.5 -> curves up/in to tip (|X|=13.5, Y=64.5, Z=-25.0)
HORN_PTS = [(8.0, 50.5, -33.5), (13.5, 53.0, -31.5), (16.5, 57.5, -29.0), (15.8, 62.0, -26.8), (13.2, 65.5, -25.0)]
m_horn = chain(HORN_PTS, [3.6, 3.2, 2.7, 2.0, 0.9])
p_hrn = newid()
put(m_horn, GLD, p=p_hrn, l=7)
put(m_horn & (Y >= 58.0), GLD_L, p=p_hrn, l=7)
# Dark gold segment grooves along the horns
horn_seg = ((np.floor((AX + Y * 0.8) / 2.6) % 2) == 0)
put(m_horn & horn_seg & (Y < 61.0), GLD_D, p=p_hrn, l=7)

# Inner Glowing Flame Crest Horns between the main golden horns (|X| in [3.5..6.5], Y in [52..63], Z in [-34..-24])
INNER_HORN = [(4.0, 52.0, -33.0), (5.2, 57.5, -28.5), (5.5, 62.5, -24.0)]
m_ihorn = chain(INNER_HORN, [2.2, 1.6, 0.7])
put(m_ihorn, LAV_O, p=newid(), l=7); keep[m_ihorn] = True
put(m_ihorn & (Y >= 57.0), LAV_Y, p=27, l=7)

# ================================================================
# 5. DORSAL FLAME SPINES ALONG NECK, BACK & TAIL (BACK & SIDE VIEWS)
# ================================================================
SPINES = [
    (0, 46.5, -27.0, 5.5), (0, 41.0, -21.5, 6.0), (0, 35.0, -15.5, 6.5),
    (0, 31.0, -7.0,  6.5), (0, 30.5,  2.0,  6.2), (0, 29.5, 11.0,  5.8),
    (0, 26.5, 20.0,  5.2), (0, 20.0, 29.0,  4.6), (0, 15.5, 38.0,  4.0), (0, 13.5, 45.5, 3.5)
]
p_spn = newid()
for sx_c, sy_c, sz_c, sh_l in SPINES:
    m_sp = chain([(0, sy_c - 1.5, sz_c), (0, sy_c + sh_l * 0.6, sz_c + 1.5), (0, sy_c + sh_l, sz_c + 3.2)], [2.1, 1.4, 0.55])
    put(m_sp, LAV_O, p=p_spn, l=6); keep[m_sp] = True
    put(m_sp & (Y >= sy_c + sh_l * 0.4), LAV_Y, p=p_spn, l=6)

# ================================================================
# 6. MASSIVE ARMORED BAT WINGS + GOLDEN WRIST DIAMOND GEM + BRANCHING LAVA VEINS (WING DETAIL)
# ================================================================
# Wing Shoulder Joint S_ = (11, 29, -8) -> Wrist Apex W_ = (28, 58, -3.5) -> Outer Tip F0 = (64, 35.5, 15.5)
S_ = (11.0, 29.0, -8.0)
E_ = (18.0, 43.0, -6.0)
W_ = (28.0, 58.0, -3.5)
M_ = (48.0, 52.5,  5.5)
F0 = (64.0, 35.5, 15.5)
F1 = (53.0, 17.0, 14.5)
F2 = (37.5, 15.0, 13.5)
F3 = (23.0, 17.0, 12.0)
F4 = (11.5, 23.0,  9.0)

def wing_tri(A, Bv, Cv, scal=0.18, veins=True):
    A = np.array(A, float); Bv = np.array(Bv, float); Cv = np.array(Cv, float)
    e1 = Bv - A; e2 = Cv - A; nr = np.cross(e1, e2); nr /= (np.linalg.norm(nr) + 1e-9)
    G = np.array([[e1 @ e1, e1 @ e2], [e1 @ e2, e2 @ e2]]); Gi = np.linalg.inv(G)
    mn = np.minimum(np.minimum(A, Bv), Cv) - 2.5; mx = np.maximum(np.maximum(A, Bv), Cv) + 2.5
    sel = (AX >= mn[0]) & (AX < mx[0]) & (Y >= mn[1]) & (Y < mx[1]) & (Z >= mn[2]) & (Z < mx[2])
    I = np.argwhere(sel)
    if not len(I): return
    Pp = np.stack([np.abs(cx[I[:, 0]]), cy[I[:, 1]], cz[I[:, 2]]], 1) - A
    dist = Pp @ nr; b = np.stack([Pp @ e1, Pp @ e2], 1) @ Gi.T; u, v = b[:, 0], b[:, 1]; tt = u + v
    a = np.where(tt > 1e-6, v / np.maximum(tt, 1e-6), 0)
    lim = 1.0 - scal * (np.sin(np.pi * a) ** 2)
    ok = (np.abs(dist) < 1.15) & (u >= -0.02) & (v >= -0.02) & (tt <= lim)
    hgt = np.linalg.norm(np.cross(e1, e2)) / (np.linalg.norm(Cv - Bv) + 1e-9)
    gap = (lim - tt) * hgt
    I = I[ok]; gap = gap[ok]; tt = tt[ok]; a = a[ok]
    m = np.zeros(n, bool); m[tuple(I.T)] = True
    free = m & (kind == 0)
    put(free, RED, st=True, p=50, l=0); keep[free] = True
    g_arr = np.zeros(n, np.float32); g_arr[tuple(I.T)] = gap
    t_arr = np.zeros(n, np.float32); t_arr[tuple(I.T)] = tt
    a_arr = np.zeros(n, np.float32); a_arr[tuple(I.T)] = a
    # Subtle dark crimson scale grid near top of membrane panel
    put(free & (t_arr < 0.35), RED_D, st=True, p=50, l=0)
    # Crisp Y-Branching Lava Veins across membrane panel + fiery trailing edge (WING DETAIL)
    if veins:
        stem = (t_arr < 0.56) & (np.abs(a_arr - 0.50) < 0.055)
        fork = (t_arr >= 0.50) & (np.abs(np.abs(a_arr - 0.50) - (t_arr - 0.48) * 0.65) < 0.055)
        vein_m = stem | fork
        vein_c = ((t_arr < 0.56) & (np.abs(a_arr - 0.50) < 0.028)) | \
                 ((t_arr >= 0.50) & (np.abs(np.abs(a_arr - 0.50) - (t_arr - 0.48) * 0.65) < 0.028))
        put(free & vein_m & (g_arr > 2.5), LAV_O, st=True, p=50, l=1)
        put(free & vein_c & (g_arr > 3.0), LAV_Y, st=True, p=50, l=1)
        put(free & (g_arr < 4.5), LAV_O, st=True, p=50, l=1)
        put(free & (g_arr < 2.2), LAV_Y, st=True, p=50, l=1)

# Fill wing membrane panels
wing_tri(W_, M_, F0, scal=0.05, veins=False)
for A_, B_, C_, sc in ((W_, F0, F1, 0.18), (W_, F1, F2, 0.20), (W_, F2, F3, 0.20), (W_, F3, F4, 0.16)):
    wing_tri(A_, B_, C_, sc, veins=True)
wing_tri(S_, W_, F4, scal=0.0, veins=True)

# Thick Purple Armored Wing Leading-Edge Arm & Arch + Dark Finger Struts (WING DETAIL)
p_wa = newid()
m_warm = chain([S_, E_, W_, M_, F0], [3.5, 3.2, 3.2, 2.5, 1.4])
put(m_warm, PRP, p=p_wa, l=5)
put(m_warm & (Y > 44.0), PRP_L, p=p_wa, l=5)
put(m_warm & ((np.floor((AX + Y) / 4.0) % 2) == 0), PRP_D, p=p_wa, l=5)
for f_pt in (F1, F2, F3):
    m_fstrut = chain([W_, f_pt], [2.0, 1.0])
    put(m_fstrut, PRP_D, p=p_wa, l=4)

# Golden Diamond Gem & Claw at Wing Wrist Apex W_ = (26.5, 56.5, -4.0) (WING DETAIL)
d_wgem = (np.abs(AX - W_[0]) / 4.2) + (np.abs(Y - W_[1] + 1.5) / 4.2)
m_wgem_frame = (d_wgem < 1.0) & (np.abs(Z - W_[2]) < 3.4)
put(m_wgem_frame, GLD, p=newid(), l=6)
put(m_wgem_frame & (Y >= W_[1] - 1.0), GLD_L, p=30, l=6)
m_wgem_core = (d_wgem < 0.55) & (np.abs(Z - W_[2]) < 3.8)
put(m_wgem_core, GLOW[3], k=3, st=False, p=newid(), l=7)
# Golden Wing Thumb Claw at top of wrist
m_wclaw = chain([(W_[0] - 1.5, W_[1] + 1.0, W_[2]), (W_[0] - 4.2, W_[1] + 4.2, W_[2] - 1.0)], [2.0, 0.7])
put(m_wclaw, GLD_L, p=30, l=6)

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
col[dark & (kind == 1) & ~keep] *= .78
col = np.clip(col, 0, 1)

PAL = np.array([
    PRP_L, PRP, PRP_D,
    RED_L, RED, RED_D,
    GLD_L, GLD, GLD_D,
    SLV_L, SLV_D,
    IVR_L, IVR_D,
    LAV_Y, LAV_O,
    BLK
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

    cen = (0, 30, 0); D = 195
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', -90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 300, az, el, ortho=132)
    for nm, a in (('rest_34', (cen, D, -32, 14)), ('rest_front', (cen, D, 0, 10)), ('rest_side', (cen, D, -90, 10)), ('rest_back', (cen, D, 180, 10)),
                  ('head34', ((0, 48, -36), 62, -26, 10)), ('face', ((0, 24, -22), 54, -15, 6)), ('footfront', ((32, 42, 4), 72, -12, 8))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

RIG = [
    ('root', None, (0, 0, 0), (0, 20, 0)),
    ('chest', 'root', (0, 20, 4), (0, 24, -18)),
    ('neck', 'chest', (0, 24, -18), (0, 42, -28)),
    ('head', 'neck', (0, 42, -28), (0, 48, -48)),
    ('tail', 'root', (0, 19, 20), (0, 14, 55)),
    ('wingL', 'chest', (11, 29, -8), (62, 34, 15)),
    ('wingR', 'chest', (-11, 29, -8), (-62, 34, 15)),
    ('legFL', 'chest', (15, 20, -14), (18, 0, -20)),
    ('legFR', 'chest', (-15, 20, -14), (-18, 0, -20)),
    ('legBL', 'root', (14, 19, 15), (16, 0, 15)),
    ('legBR', 'root', (-14, 19, 15), (-16, 0, 15)),
]
OVR = [
    (solid, 'chest'),
    (solid & (Z >= 20.0), 'tail'),
    (solid & (Y >= 33.0) & (Z < -25.0), 'head'),
    (solid & (Y >= 24.0) & (Y < 42.0) & (Z >= -26.0) & (Z < -14.0) & (AX < 10.5), 'neck'),
    (solid & (X > 11.0) & (Y >= 14.0) & (Z > -10.0), 'wingL'),
    (solid & (X < -11.0) & (Y >= 14.0) & (Z > -10.0), 'wingR'),
    (solid & (X > 10.5) & (Y < 26.0) & (Z <= -5.0), 'legFL'),
    (solid & (X < -10.5) & (Y < 26.0) & (Z <= -5.0), 'legFR'),
    (solid & (X > 10.5) & (Y < 24.0) & (Z > 5.0) & (Z < 24.0), 'legBL'),
    (solid & (X < -10.5) & (Y < 24.0) & (Z > 5.0) & (Z < 24.0), 'legBR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'head': (10, 0, 0), 'wingL': (0, 0, 10), 'wingR': (0, 0, -10), 'tail': (0, 12, 0)},
                 render='render' in argv)
print('BL_OK')
