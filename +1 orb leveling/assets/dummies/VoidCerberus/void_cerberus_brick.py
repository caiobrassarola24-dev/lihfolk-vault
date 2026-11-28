# Void Cerberus - Three-Headed Premium Training-Area Creature (stud-voxel brick pipeline).
# Reference = user concept sheet "VOID CERBERUS" (FRONT, 3/4, SIDE, BACK, TOP + 4 detail close-ups).
# GLOW: subtle
# Design coords: x right, y up, z back (front = -z). 1 voxel = 1 unit (= 2.5 studs in game).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', '..', 'scripts'), os.path.expanduser('~/.claude/skills/lihfolk-stud-voxel/scripts')) if os.path.exists(os.path.join(p, 'brick_rig.py'))))
import brick_rig
OUT = os.path.join(HERE, 'out_' + os.path.splitext(os.path.basename(__file__))[0]); REN = os.path.join(OUT, 'render'); os.makedirs(REN, exist_ok=True)
ID = 'VoidCerberus'
STUD_PNG = os.path.join(HERE, '..', '..', 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-38, 38], Y in [0, 58], Z in [-42, 48]
lo = np.array((-38.0, -0.5, -42.0)); hi = np.array((38.0, 57.5, 48.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32); keep = np.zeros(n, bool)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours - matched to Void Cerberus sheet)
PRP_L, PRP, PRP_D, PRP_S = hx('583a7e'), hx('3f285e'), hx('291940'), hx('160c24')  # dark void-purple stone & hide
GLD_L, GLD, GLD_D        = hx('ffda66'), hx('efa62c'), hx('a86c14')                # royal gold chain, medallion, spiked cuffs & armor borders
MAG_L, MAG, MAG_D        = hx('ff94ff'), hx('df42ff'), hx('9818c8')                # glowing void magenta crystals, claws & cracks
WHT, CRM                 = hx('f8f0ff'), hx('d2c2e0')                              # sharp white wolf fangs
BLK                      = hx('0e0718')                                            # deep mouth/eye socket
GLOW = {2: hx('d42cff'), 3: hx('ff82ff')}                                          # glowing neon void-magenta eyes, mouth, claws, medallion & dorsal shards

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

NEXT = [10]
def newid(): NEXT[0] += 1; return NEXT[0]

# ================================================================
# 1. MUSCULAR QUADRUPED BODY, 3 NECKS, 4 LEGS & UPWARD-CURVED SCORPION/WOLF TAIL
# ================================================================
d_body = sd_ell((0, 21.5, -11.0), (16.5, 11.5, 12.5))                  # wide multi-neck chest
d_body = smin(d_body, sd_ell((0, 22.0, 2.5), (14.0, 10.5, 14.5)), 4.0) # mid ribcage
d_body = smin(d_body, sd_ell((0, 22.5, 16.0), (13.5, 10.5, 11.5)), 4.0)# haunches

# 3 Necks: Center Neck (straight forward/up) + Left/Right Side Necks (fanned outward to |X|=16.5)
d_neck_c = sd_chain([(0, 26, -15), (0, 34, -22)], [8.2, 7.2])
d_neck_s = sd_chain([(11.5, 23, -13), (16.5, 28, -21)], [6.8, 6.0])
d_body = smin(d_body, np.minimum(d_neck_c, d_neck_s), 3.0)

# 4 Muscular Legs planted wide
d_fleg = sd_chain([(14.5, 20.5, -12.5), (16.2, 12.0, -16.0), (16.8, 5.0, -18.5)], [7.6, 6.0, 5.6])
d_rleg = sd_chain([(13.5, 21.0,  15.5), (15.5, 12.5,  14.5), (15.8, 5.0,  16.0)], [7.8, 5.8, 5.4])
d_all = smin(d_body, np.minimum(d_fleg, d_rleg), 2.5)

# Upward-Curved Segmented Tail (SIDE VIEW & BACK VIEW: curves up to Y=42 at Z=39, then hooks slightly forward!)
TAIL_PTS = [(0, 22.5, 22.0), (0, 20.0, 31.0), (0, 24.5, 38.5), (0, 33.0, 41.5), (0, 41.0, 38.5), (0, 44.5, 32.5)]
d_tail = sd_chain(TAIL_PTS, [6.2, 5.2, 4.4, 3.8, 3.2, 2.4])
d_all = smin(d_all, d_tail, 2.5)

m_core = (d_all < 0) & (Y >= 0.0)
p_bd = newid()
put(m_core, PRP, p=p_bd, l=1)
put(m_core & (Y >= 26.0), PRP_L, p=p_bd, l=1)
# Blocky dark-purple stone grid seams
grid_s = ((np.abs(X % 4.0) < 0.45) | (np.abs(Y % 4.0) < 0.45) | (np.abs(Z % 4.5) < 0.45)) & (d_all > -1.8)
put(m_core & grid_s, PRP_D, p=p_bd, l=1)

# Glowing Void-Magenta Energy Cracks across Chest, Legs & Underbelly (COLLAR & RUNE DETAIL + SIDE VIEW)
void_crk = (np.abs(np.sin(X * 0.5 + Z * 0.45) + np.cos(Y * 0.55 - Z * 0.35)) < 0.22) & (d_all > -1.5)
# Plus explicit Y-shaped glowing crack on upper chest above medallion (X=0, Y=22..29, Z<-21)
y_crack = (Z < -19.5) & (Y >= 21.5) & (Y < 29.0) & (
    ((AX < 0.9) & (Y < 25.5)) |
    ((np.abs(AX - (Y - 25.0) * 0.9) < 0.9) & (Y >= 25.0))
)
m_void_veins = (m_core & void_crk & (Y < 25.0)) | (m_core & y_crack)
put(m_void_veins, MAG, p=p_bd, l=2); keep[m_void_veins] = True
put(m_void_veins & (y_crack | (np.abs(np.sin(X * 0.5 + Z * 0.45)) < 0.1)), MAG_L, p=p_bd, l=2)

# Segmented Tail Armor Rings & Glowing Magenta Seams + Crystal Tail Blade Tip (SIDE VIEW)
m_tmask = (d_tail < 0.4) & (Z >= 23.0)
t_angle = np.arctan2(Y - 31.0, Z - 31.0)
t_seg = (np.abs((t_angle * 10.0) % 2.2) < 0.45)
put(m_tmask & t_seg, MAG_L, p=newid(), l=3); keep[m_tmask & t_seg] = True
# Glowing Magenta Crystal Blade Tip at end of curved tail (Y in [41..47], Z in [27..35])
m_ttip = (AX < 2.2) & (Y >= 40.5) & (Y < 47.0) & (Z >= 26.5) & (Z < 35.0) & \
         (np.abs(Y - 43.5 - 0.35 * (Z - 31.0)) < 3.2 - 0.3 * np.abs(Z - 31.0))
put(m_ttip, MAG_L, k=2, st=False, p=newid(), l=5)

# ================================================================
# 2. PAWS WITH GLOWING MAGENTA CRYSTAL CLAWS + SPIKED GOLDEN WRIST/ANKLE CUFFS (PAW DETAIL)
# ================================================================
for (fx_c, fz_c, tw) in ((16.8, -19.0, 6.8), (15.8, 15.5, 6.4)):
    # Foot block
    m_foot = (np.abs(AX - fx_c) < tw) & (Y >= 0.0) & (Y < 5.2) & (Z >= fz_c - 4.5) & (Z < fz_c + 5.2)
    p_ft = newid()
    put(m_foot, PRP, p=p_ft, l=3)
    put(m_foot & (Y >= 3.8), PRP_L, p=p_ft, l=3)
    # 3 Distinct Boxy Toes with Dark Gaps + 3 Separate Pointed Glowing Magenta Crystal Claws (PAW DETAIL)
    for tx_off in (-4.4, 0.0, 4.4):
        tcx = fx_c + tx_off * (tw / 6.6)
        m_toe = (np.abs(AX - tcx) < 1.55) & (Y >= 0.0) & (Y < 4.8) & (Z >= fz_c - 8.2) & (Z < fz_c - 3.5)
        p_to = newid()
        put(m_toe, PRP, p=p_to, l=4)
        put(m_toe & (Y >= 3.4), PRP_L, p=p_to, l=4)
        put(m_toe & (np.abs(AX - tcx) >= 1.15), PRP_D, p=p_to, l=4)
        # Tapered individual glowing magenta claw in front of each toe
        claw_hw = 1.15 - np.clip((-Z + fz_c - 8.0) * 0.14, 0.0, 0.45)
        m_claw = (np.abs(AX - tcx) < claw_hw) & (Y >= 0.0) & (Y < 3.8) & (Z >= fz_c - 11.6) & (Z < fz_c - 7.8) & \
                 (Y < 3.8 - np.clip((-Z + fz_c - 8.2) * 0.72, 0.0, 2.4))
        put(m_claw, MAG_L, k=3, st=False, p=newid(), l=5)

    # Spiked Golden Cuff Band around Wrist/Ankle (PAW DETAIL: Y in [6.5..11.2])
    m_cuff = (np.abs(AX - fx_c) < tw + 0.6) & (Y >= 6.5) & (Y < 10.2) & (Z >= fz_c - 5.2) & (Z < fz_c + 5.5) & \
             ((d_fleg < 1.8) | (d_rleg < 1.8))
    p_cf = newid()
    put(m_cuff, GLD, p=p_cf, l=5); keep[m_cuff] = True
    put(m_cuff & (Y < 7.5), GLD_D, p=p_cf, l=5)
    # Upward-pointing Golden Spikes on top rim of the cuff (Y in [9.8..13.5])
    for sp_x in (fx_c - 4.5, fx_c, fx_c + 4.5):
        m_sp = (np.abs(AX - sp_x) < (1.6 - (Y - 9.8) * 0.35)) & (Y >= 9.8) & (Y < 13.5) & (Z >= fz_c - 5.8) & (Z < fz_c - 2.2)
        put(m_sp, GLD_L, p=p_cf, l=6); keep[m_sp] = True

# ================================================================
# 3. GOLD-TRIMMED HEXAGONAL SHOULDER & HIP ARMOR PLATES (ARMOR DETAIL & SIDE VIEW)
# ================================================================
for (ac_z, ac_y, ar_z, ar_y) in ((-6.0, 22.5, 7.5, 6.5), (15.5, 22.5, 7.2, 6.2)):
    dz_a = Z - ac_z; dy_a = Y - ac_y
    d_hex = np.maximum(np.abs(dz_a) / ar_z, (np.abs(dz_a) * 0.5 + np.abs(dy_a)) / ar_y)
    m_aplate = (d_hex < 1.0) & (AX >= 12.0) & (AX < 22.8) & (d_all < 1.8) & (d_all > -1.8)
    p_ap = newid()
    put(m_aplate, PRP, p=p_ap, l=5); keep[m_aplate] = True
    # Clean Golden Border around Hexagonal Armor Plate
    put(m_aplate & (d_hex >= 0.78), GLD, p=p_ap, l=6)
    put(m_aplate & (d_hex >= 0.78) & (Y > ac_y), GLD_L, p=p_ap, l=6)
    # Two Small Glowing Magenta Crystal Studs inside Armor Plate (ARMOR DETAIL)
    m_astud = m_aplate & (d_hex < 0.65) & ((np.abs(dz_a - 2.4) < 0.95) | (np.abs(dz_a + 2.4) < 0.95)) & (np.abs(dy_a) < 1.05)
    put(m_astud, MAG_L, p=p_ap, l=6)

# ================================================================
# 4. GOLDEN CHAIN NECKLACE + GLOWING MAGENTA DIAMOND CHEST MEDALLION (COLLAR & RUNE DETAIL)
# ================================================================
# Golden Link Chain Draped across Front Chest (Y = 17.5 + 0.045 * X^2, |X| < 12.5, Z in [-25.0, -18.0])
ch_y = 17.8 + 0.048 * (X ** 2)
m_chain = (AX < 12.5) & (np.abs(Y - ch_y) < 1.7) & (Z >= -24.8) & (Z < -17.5) & (d_all < 2.5)
p_chn = newid()
put(m_chain, GLD, p=p_chn, l=5)
put(m_chain & ((np.floor((X + 14.0) / 2.2) % 2) == 0), GLD_L, p=p_chn, l=5)

# Vertical Diamond Golden Medallion + Glowing Neon-Magenta Diamond Core (X=0, Y in [11.5..22.5], Z in [-26.2, -21.0])
d_med = (AX / 4.2) + (np.abs(Y - 17.0) / 5.8)
m_med_frame = (d_med < 1.0) & (Z >= -25.8) & (Z < -20.5)
put(m_med_frame, GLD, p=p_chn, l=6)
put(m_med_frame & (Y >= 17.0), GLD_L, p=p_chn, l=6)
m_med_core = (d_med < 0.62) & (Z >= -26.5) & (Z < -21.5)
put(m_med_core, GLOW[3], k=3, st=False, p=newid(), l=7)

# ================================================================
# 5. THREE SNARLING WOLF HEADS: CENTER MAIN HEAD + LEFT & RIGHT ANGLED SIDE HEADS (HEAD CLOSE-UP)
# ================================================================
def build_wolf_head(cx0, cy0, cz0, yaw_deg=0.0, scale=1.0):
    """Builds a blocky snarling Cerberus wolf head at (cx0, cy0, cz0) rotated by yaw_deg around Y."""
    ca = math.cos(math.radians(yaw_deg)); sa = math.sin(math.radians(yaw_deg))
    dx = (X - cx0) / scale; dy = (Y - cy0) / scale; dz = (Z - cz0) / scale
    hx_ = dx * ca - dz * sa
    hz_ = dx * sa + dz * ca
    ahx = np.abs(hx_)

    # Cranium (hz_ in [-6..+5], dy in [-2..+9], ahx < 6.8) + Upper Snout (hz_ in [-14..-5], dy in [-0.6..+4.8], ahx < 4.6)
    m_cran  = (ahx < 6.8) & (dy >= -2.0) & (dy < 8.8) & (hz_ >= -6.5) & (hz_ < 5.0) & ~((ahx > 5.5) & (dy > 7.4))
    m_snout = (ahx < (4.6 - np.clip((-hz_ - 6.0) * 0.12, 0.0, 1.0))) & (dy >= -0.6) & (dy < 4.6) & (hz_ >= -14.2) & (hz_ < -5.5)
    # Dark Nose Tip at front of snout
    m_nose  = (ahx < 2.2) & (dy >= 2.2) & (dy < 5.0) & (hz_ >= -14.8) & (hz_ < -12.0)
    # Wide-Open Roaring Lower Jaw (hz_ in [-12.8..-2.5], angled down at front to dy = -7.8)
    jaw_y0  = -7.8 + (hz_ + 13.0) * 0.34
    m_jaw   = (ahx < 4.1) & (dy >= jaw_y0) & (dy < jaw_y0 + 3.0) & (hz_ >= -12.8) & (hz_ < -2.5)

    p_wh = newid()
    put(m_cran | m_snout | m_jaw, PRP, p=p_wh, l=5)
    put((m_cran & (dy >= 6.8)) | (m_snout & (dy >= 3.2)), PRP_L, p=p_wh, l=5)
    put(m_nose | (m_cran & (dy < 0.0)) | (m_jaw & (dy < jaw_y0 + 1.2)), PRP_D, p=p_wh, l=5)

    # Glowing Neon-Magenta Mouth Interior & Tongue (recessed behind front teeth & inside lower jaw walls)
    m_mouth = (ahx < 2.8) & (dy >= jaw_y0 + 1.8) & (dy < -0.4) & (hz_ >= -11.4) & (hz_ < -3.5)
    put(m_mouth, GLOW[3], k=3, st=False, p=newid(), l=6)

    # Sharp White Upper & Lower Wolf Fangs (HEAD CLOSE-UP)
    m_ufangs = (np.abs(ahx - 3.2) < 0.85) & (dy >= -3.6) & (dy < -0.3) & (
        (np.abs(hz_ + 12.6) < 0.85) | (np.abs(hz_ + 9.6) < 0.75) | (np.abs(hz_ + 6.8) < 0.75)
    )
    m_lfangs = (np.abs(ahx - 2.9) < 0.8) & (dy >= jaw_y0 + 2.4) & (dy < jaw_y0 + 5.2) & (
        (np.abs(hz_ + 11.6) < 0.8) | (np.abs(hz_ + 8.6) < 0.75)
    )
    put(m_ufangs | m_lfangs, WHT, st=False, p=newid(), l=6)

    # Slanted Glowing Neon-Magenta Angry Eyes (HEAD CLOSE-UP)
    eye_y = 3.2 + 0.45 * (ahx - 2.0)
    m_esock = (ahx >= 1.8) & (ahx < 5.8) & (dy >= 2.8) & (dy < 6.0) & (hz_ >= -7.8) & (hz_ < -4.5)
    put(m_esock, BLK, st=False, p=p_wh, l=5)
    m_weyes = (ahx >= 2.0) & (ahx < 5.5) & (dy >= eye_y) & (dy < eye_y + 1.8) & (hz_ >= -7.5) & (hz_ < -4.8)
    put(m_weyes, GLOW[3], k=3, st=False, p=newid(), l=6)

    # Glowing Neon-Magenta Forehead Diamond Rune (HEAD CLOSE-UP: centered at hx_=0, dy=6.8, hz_=-7.0)
    d_frune = (ahx / 2.4) + (np.abs(dy - 6.6) / 2.2)
    m_frune_ring = (d_frune >= 0.45) & (d_frune < 1.0) & (hz_ >= -7.6) & (hz_ < -5.2)
    put(m_frune_ring, GLOW[3], k=3, st=False, p=newid(), l=7)

    # Swept-Back Pointed Dark-Purple Wolf Ears with Golden Outer Trim + Small Golden Center Horn (HEAD CLOSE-UP)
    ear_t  = np.clip((dy - 8.2) / 6.5, 0.0, 1.0)
    ear_w  = 2.2 - 1.55 * ear_t
    ear_zc = -1.0 + 2.4 * ear_t
    m_ears = (np.abs(ahx - (4.8 + 0.4 * ear_t)) < ear_w) & (dy >= 8.2) & (dy < 14.8) & (np.abs(hz_ - ear_zc) < (2.5 - 1.2 * ear_t))
    put(m_ears, PRP, p=p_wh, l=6)
    # Gold border along outer/top edges of ears
    m_ear_gold = m_ears & ((ahx >= (4.8 + 0.4 * ear_t) + ear_w - 0.95) | (dy >= 13.0) | (hz_ < ear_zc - 1.3))
    put(m_ear_gold, GLD, p=p_wh, l=7); keep[m_ear_gold] = True
    put(m_ear_gold & (dy >= 11.8), GLD_L, p=p_wh, l=7)
    # Small Golden Center Horn between the ears
    m_chorn = (ahx < (1.6 - np.clip((dy - 8.5) * 0.35, 0.0, 1.2))) & (dy >= 8.5) & (dy < 12.2) & (hz_ >= -4.8) & (hz_ < -1.5)
    put(m_chorn, GLD_L, p=p_wh, l=7); keep[m_chorn] = True

# Build the 3 Wolf Heads:
# 1) Center Main Head (tallest & largest, scale 1.05, at X=0, Y=35.5, Z=-22.5)
build_wolf_head(0.0, 35.5, -22.5, yaw_deg=0.0, scale=1.05)
# 2) Right Head (-X = -17.5, Y=28.5, Z=-20.5, angled right by -24 deg)
build_wolf_head(-17.5, 28.5, -20.5, yaw_deg=-24.0, scale=0.88)
# 3) Left Head (+X = +17.5, Y=28.5, Z=-20.5, angled left by +24 deg)
build_wolf_head(17.5, 28.5, -20.5, yaw_deg=24.0, scale=0.88)

# ================================================================
# 6. JAGGED GLOWING MAGENTA VOID CRYSTAL SHARDS ALONG SPINE & BACK (SIDE VIEW & TOP VIEW)
# ================================================================
# Center row + Left/Right flanking rows of jagged magenta crystals tilting upward and backward
CRYSTAL_ROWS = [
    # Center dorsal row: (x, y0, z0, dx, dy, dz, r0, r1)
    (0.0, 33.0, -13.0, 0.0, 11.5, 4.5, 3.2, 0.8),
    (0.0, 31.0,  -4.0, 0.0, 12.0, 5.0, 3.4, 0.8),
    (0.0, 30.0,   5.0, 0.0, 10.5, 4.5, 3.0, 0.8),
    (0.0, 29.0,  13.5, 0.0,  9.0, 4.0, 2.6, 0.7),
    (0.0, 26.0,  21.0, 0.0,  7.0, 3.5, 2.2, 0.7),
    # Flanking rows (mirrored automatically since sd_cap uses AX):
    (6.8, 30.0, -10.0, 2.5,  8.5, 3.5, 2.5, 0.7),
    (7.2, 29.0,  -1.0, 2.5,  8.5, 3.5, 2.5, 0.7),
    (6.8, 28.5,   8.0, 2.2,  7.5, 3.0, 2.2, 0.7),
]
p_cr = newid()
for cx0, cy0, cz0, cdx, cdy, cdz, cr0, cr1 in CRYSTAL_ROWS:
    d_cr = sd_cap((cx0, cy0, cz0), (cx0 + cdx, cy0 + cdy, cz0 + cdz), cr0, cr1)
    m_cr = d_cr <= 0
    put(m_cr, MAG, p=p_cr, l=6); keep[m_cr] = True
    put(m_cr & (Y >= cy0 + cdy * 0.45), MAG_L, p=p_cr, l=6)
    put(m_cr & (d_cr < -0.6), GLOW[2], k=2, st=False, p=p_cr, l=7)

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
    PRP_L, PRP, PRP_D, PRP_S,
    GLD_L, GLD, GLD_D,
    MAG_L, MAG, MAG_D,
    WHT, CRM,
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
    b2.inputs['Emission Strength'].default_value = 4.8; gm.diffuse_color = cl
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

    cen = (0, 24, 0); D = 138
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', -90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 240, az, el, ortho=88)
    for nm, a in (('rest_34', (cen, D, -32, 14)), ('rest_front', (cen, D, 0, 8)), ('rest_side', (cen, D, -90, 8)), ('rest_back', (cen, D, 180, 8)),
                  ('head34', ((0, 36, -24), 48, -20, 8)), ('face', ((0, 19, -20), 42, 0, 4)), ('footfront', ((-16.8, 6, -21), 36, -18, 8))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

RIG = [
    ('root', None, (0, 0, 0), (0, 22, 0)),
    ('chest', 'root', (0, 22, 4), (0, 23, -15)),
    ('headC', 'chest', (0, 26, -15), (0, 42, -32)),
    ('headL', 'chest', (12, 23, -13), (20, 34, -28)),
    ('headR', 'chest', (-12, 23, -13), (-20, 34, -28)),
    ('tail', 'root', (0, 22, 22), (0, 44, 34)),
    ('legFL', 'chest', (15, 20, -12), (17, 0, -22)),
    ('legFR', 'chest', (-15, 20, -12), (-17, 0, -22)),
    ('legBL', 'root', (14, 20, 15), (16, 0, 14)),
    ('legBR', 'root', (-14, 20, 15), (-16, 0, 14)),
]
OVR = [
    (solid, 'chest'),
    (solid & (Z >= 22.0), 'tail'),
    (solid & (AX < 10.5) & (Y >= 26.5) & (Z < -14.0), 'headC'),
    (solid & (X >= 10.5) & (Y >= 21.0) & (Z < -14.0), 'headL'),
    (solid & (X <= -10.5) & (Y >= 21.0) & (Z < -14.0), 'headR'),
    (solid & (X > 9.5) & (Y < 21.0) & (Z <= 0.0), 'legFL'),
    (solid & (X < -9.5) & (Y < 21.0) & (Z <= 0.0), 'legFR'),
    (solid & (X > 9.5) & (Y < 21.0) & (Z > 0.0) & (Z < 23.0), 'legBL'),
    (solid & (X < -9.5) & (Y < 21.0) & (Z > 0.0) & (Z < 23.0), 'legBR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'headC': (10, 0, 0), 'headL': (6, -12, 0), 'headR': (6, 12, 0), 'tail': (-12, 0, 0)},
                 render='render' in argv)
print('BL_OK')
