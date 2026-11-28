# Goblin King - Premium Training-Area Creature (stud-voxel brick pipeline).
# Reference = user concept sheet "GOBLIN KING" (FRONT VIEW, 3/4 VIEW, SIDE VIEW, BACK VIEW, TOP VIEW + 5 detail close-ups).
# GLOW: subtle
# Design coords: x right (= character's LEFT), y up, z back (front = -z). 1 voxel = 1 unit (= 2.5 studs in game).
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, next(p for p in (os.path.join(HERE, '..', '..', 'scripts'), os.path.expanduser('~/.claude/skills/lihfolk-stud-voxel/scripts')) if os.path.exists(os.path.join(p, 'brick_rig.py'))))
import brick_rig
OUT = os.path.join(HERE, 'out_' + os.path.splitext(os.path.basename(__file__))[0]); REN = os.path.join(OUT, 'render'); os.makedirs(REN, exist_ok=True)
ID = 'GoblinKing'
STUD_PNG = os.path.join(HERE, '..', '..', 'assets', 'roblox_square_studs.png')

# Grid bounds: X in [-36, 36], Y in [0, 68], Z in [-24, 28]
lo = np.array((-36.0, -0.5, -24.0)); hi = np.array((36.0, 67.5, 28.0))
n = (hi - lo).astype(int)
cx = lo[0] + .5 + np.arange(n[0]); cy = lo[1] + .5 + np.arange(n[1]); cz = lo[2] + .5 + np.arange(n[2])
X, Y, Z = np.meshgrid(cx.astype(np.float32), cy.astype(np.float32), cz.astype(np.float32), indexing='ij')
AX = np.abs(X); AZ = np.abs(Z)

col = np.zeros((*n, 3), np.float32); kind = np.zeros(n, np.int8); stud = np.zeros(n, bool)
pid = np.zeros(n, np.int32); lvl = np.zeros(n, np.float32)

def hx(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# Palette (16 solid colours - matched to "COLOR PALETTE" in Goblin King sheet)
GRN_L, GRN, GRN_D = hx('7ec436'), hx('5c9c24'), hx('3b6b14')        # goblin green skin
PRP_L, PRP, PRP_D = hx('963ce0'), hx('6d24ad'), hx('322248')        # royal purple armor & dark slate-purple breastplate
CHR_D             = hx('1d1828')                                    # deep charcoal inner armor
FUR_L, FUR_D      = hx('e4d6f2'), hx('b8a4cc')                      # pale lavender-white fur/stone collar, cape hem & leg cuffs
GLD_L, GLD, GLD_D = hx('ffe268'), hx('f5b024'), hx('b57812')        # royal gold crown, chains, belt & armor trim
RED_L, RED, RED_D = hx('f22e3e'), hx('be1826'), hx('7e0e18')        # crimson cape, tabard, rubies
IVR               = hx('f5ead8')                                    # ivory tusks
GLOW = {2: hx('d8ff24'), 3: hx('ff3242')}                           # glowing yellow-green goblin eyes & glowing ruby gems

def put(m, rgb, k=1, st=True, p=0, l=0.0):
    col[m] = rgb; kind[m] = k; stud[m] = st; pid[m] = p; lvl[m] = l

NEXT = [10]
def newid(): NEXT[0] += 1; return NEXT[0]

# ================================================================
# 1. ROYAL CRIMSON CAPE WITH WHITE CRENELLATED HEM & GOLDEN CROWN EMBLEM (BACK VIEW & Detail 4)
# ================================================================
# Cape flares from shoulders (Y=45, |X|<17, Z=7) down to the ground (Y=0..2, |X|<28, Z=17)
cape_t = np.clip((46.0 - Y) / 46.0, 0.0, 1.0)
cape_w = 15.5 + 12.0 * cape_t
cape_z = 6.8 + 9.5 * (cape_t ** 1.1) + 1.2 * np.cos(X * 0.35)
m_cape = (Y >= 0.0) & (Y < 45.5) & (AX < cape_w) & (Z >= cape_z - 2.2) & (Z < cape_z + 1.2)
p_cp = newid()
put(m_cape, RED, p=p_cp, l=1)
# Vertical pleats on cape
pleat = np.sin(X * 0.55)
put(m_cape & (pleat > 0.45), RED_L, p=p_cp, l=1)
put(m_cape & (pleat < -0.45), RED_D, p=p_cp, l=1)

# Chunky White/Lavender Crenellated Bottom Hem of Cape (Y in [0.0..4.5])
hem_step = 3.2 + 1.4 * ((np.floor((AX + 1.5) / 3.0) % 2) == 0)
m_cape_hem = m_cape & ((Y < hem_step) | (AX > cape_w - 2.0))
put(m_cape_hem, FUR_L, p=p_cp, l=2)
put(m_cape_hem & (Y < 1.2), FUR_D, p=p_cp, l=2)

# Golden Crown Emblem in Center of Back Cape (BACK VIEW & Detail Close-up 4: centered at X=0, Y=24..34)
cy_em = Y - 24.5
m_em_base = (AX < 6.2) & (cy_em >= 0.0) & (cy_em < 2.5)
m_em_mid  = (AX < 2.2) & (cy_em >= 2.5) & (cy_em < 8.2) & (AX < 2.4 - (cy_em - 5.0) * 0.4)
m_em_side = (AX >= 3.2) & (AX < 7.5) & (cy_em >= 2.5) & (cy_em < 6.8) & (np.abs(AX - (3.5 + (cy_em - 2.5) * 0.6)) < 1.8)
m_crown_emblem = m_cape & (Z >= cape_z - 0.8) & (m_em_base | m_em_mid | m_em_side)
put(m_crown_emblem, GLD, p=p_cp, l=3)
put(m_crown_emblem & (cy_em >= 4.5), GLD_L, p=p_cp, l=3)

# ================================================================
# 2. WIDE STOCKY LEGS + LAVENDER SHIN CUFFS + GOLD-AND-RED TOE BOOTS (Y = 0..22)
# ================================================================
lx = AX - 10.8
# Boots (Y = 0..5.5, |lx| < 5.8, Z in [-10.0, 5.5])
m_boots = (Y >= -0.5) & (Y < 5.5) & (np.abs(lx) < 5.8) & (Z >= -10.2) & (Z < 5.5) & ~((np.abs(lx) > 4.6) & (Z < -8.6))
p_bt = newid()
put(m_boots, PRP_D, p=p_bt, l=2)
# Gold & Red Toe Cap on front of each boot (FRONT VIEW: |lx| < 3.6, Y in [0..4.2], Z in [-10.6..-6.5])
m_toe_gld = (Y >= -0.5) & (Y < 4.2) & (np.abs(lx) < 3.6) & (Z >= -10.6) & (Z < -6.5)
m_toe_red = (Y >= -0.5) & (Y < 3.2) & (np.abs(lx) < 2.2) & (Z >= -10.8) & (Z < -7.0)
put(m_toe_gld, GLD, p=p_bt, l=3)
put(m_toe_red, RED, p=p_bt, l=4)

# Greaves & Thighs (Y = 5.5..22.0, |lx| < 5.2, Z in [-7.5, 5.5])
m_legs = (Y >= 5.5) & (Y < 22.0) & (np.abs(lx) < 5.2) & (Z >= -7.5) & (Z < 5.5) & ~((np.abs(lx) > 4.0) & (np.abs(Z + 1.0) > 5.2))
p_lg = newid()
put(m_legs, PRP_D, p=p_lg, l=2)
put(m_legs & (Y < 7.0), CHR_D, p=p_lg, l=2)
# Chunky Pale-Lavender Crenellated Shin/Knee Cuff Band (Y in [7.2..11.5])
cuff_step = (Y >= 7.2) & (Y < 10.5 + 1.2 * ((np.floor((lx + 6.0) / 2.5) % 2) == 0))
m_leg_cuff = (np.abs(lx) < 5.7) & (Z >= -8.2) & (Z < 5.8) & cuff_step & ~((np.abs(lx) > 4.5) & (np.abs(Z + 1.0) > 5.6))
put(m_leg_cuff, FUR_L, p=p_lg, l=3)
put(m_leg_cuff & (Y < 8.4), FUR_D, p=p_lg, l=3)

# ================================================================
# 3. ARMORED TORSO + PURPLE TASSETS + RUBY GOLD BELT + CRIMSON TABARD + CHEST GOLD CHAIN (Y = 16..46)
# ================================================================
# Purple Tasset Skirt over upper thighs/hips (Y in [15.5..22.5], |X| in [4.5..16.2], Z in [-8.6, 6.2])
m_tassets = (Y >= 15.5) & (Y < 22.5) & (AX >= 4.2) & (AX < (16.5 - (Y - 15.5) * 0.25)) & (Z >= -8.6) & (Z < 6.2) & \
            ~((AX > 14.5) & (AZ > 5.0))
p_ts = newid()
put(m_tassets, PRP, p=p_ts, l=3)
put(m_tassets & (Y >= 20.5), PRP_L, p=p_ts, l=3)
put(m_tassets & ((np.abs(Y - 18.8) < 0.45) | (np.abs(AX - 10.5) < 0.45)), PRP_D, p=p_ts, l=3)

# Broad Dark Slate-Purple Armored Chest & Belly (Y in [21.5..44.5], |X| < 13.8, Z in [-8.2, 6.5])
m_torso = (Y >= 21.5) & (Y < 44.5) & (AX < 13.8) & (Z >= -8.2) & (Z < 6.5) & ~((AX > 12.0) & (AZ > 5.2))
p_tr = newid()
put(m_torso, PRP_D, p=p_tr, l=3)
put(m_torso & ((np.abs(X % 4.5) < 0.45) | (np.abs(Y % 4.5) < 0.45)), CHR_D, p=p_tr, l=3)

# Studded Golden Belt + Octagonal Ruby Buckle + Pointed Crimson & Gold Loincloth Tabard (Detail Close-up 3)
m_belt = (Y >= 21.5) & (Y < 26.2) & (AX < 14.4) & (Z >= -9.0) & (Z < 6.8) & ~((AX > 12.6) & (AZ > 5.6))
p_blt = newid()
put(m_belt, PRP, p=p_blt, l=4)
put(m_belt & ((Y >= 25.0) | (Y < 22.5)), GLD, p=p_blt, l=4)
# Gold pyramid studs along the belt (|X| = 6.5, 9.8, 12.5)
m_bstuds = (np.abs(Y - 23.8) < 0.95) & (Z >= -9.6) & (Z < -8.0) & (
    (np.abs(AX - 6.5) < 0.95) | (np.abs(AX - 9.8) < 0.95) | (np.abs(AX - 12.6) < 0.95)
)
put(m_bstuds, GLD_L, p=p_blt, l=5)

# Central Golden Buckle Frame + Glowing Red Ruby Gem (centered at X=0, Y=23.8, Z in [-10.5, -7.8])
m_buckle = (AX < 4.6) & (np.abs(Y - 23.8) < 3.6) & (Z >= -10.2) & (Z < -7.5) & ~((AX > 3.6) & (np.abs(Y - 23.8) > 2.6))
put(m_buckle, GLD, p=p_blt, l=5)
put(m_buckle & (Y >= 25.5), GLD_L, p=p_blt, l=5)
m_bruby = (AX < 2.6) & (np.abs(Y - 23.8) < 2.0) & (Z >= -10.8) & (Z < -8.5)
put(m_bruby, RED_L, k=3, st=False, p=newid(), l=6)

# Hanging Pointed Crimson & Gold Tabard / Loincloth below Buckle (X in [-4.5, 4.5], Y in [8.5..21.2], Z in [-9.8, -7.2])
tab_y_bot = 8.5 + AX * 0.85
m_tabard = (AX < 4.5) & (Y >= tab_y_bot) & (Y < 21.0) & (Z >= -9.6) & (Z < -7.2)
p_tb = newid()
put(m_tabard, RED, p=p_tb, l=4)
put(m_tabard & (np.abs(X) < 0.45), RED_D, p=p_tb, l=4)
# Thick Gold Border & 2 Gold Corner Studs on Tabard
m_tab_gld = m_tabard & ((AX >= 3.2) | (Y < tab_y_bot + 1.4) | ((np.abs(AX - 2.0) < 0.7) & (np.abs(Y - (tab_y_bot + 2.8)) < 0.7)))
put(m_tab_gld, GLD, p=p_tb, l=5)
put(m_tab_gld & (Y >= 15.0), GLD_L, p=p_tb, l=5)

# Heavy Golden Link Chain Necklace across Upper Chest (Detail Close-up 3: Y = 33.5 + 0.055 * X^2, |X| < 11.5, Z in [-9.8, -7.2])
chain_y = 33.2 + 0.055 * (X ** 2)
m_cchain = (AX < 11.2) & (np.abs(Y - chain_y) < 1.85) & (Z >= -9.8) & (Z < -7.2)
p_ch = newid()
put(m_cchain, GLD, p=p_ch, l=5)
link_alt = ((np.floor((X + 12.0) / 2.2) % 2) == 0)
put(m_cchain & link_alt & (Y >= chain_y), GLD_L, p=p_ch, l=5)
put(m_cchain & ~link_alt & (Y < chain_y), GLD_D, p=p_ch, l=5)

# ================================================================
# 4. WHITE FUR/STONE COLLAR MANTLE + MASSIVE PURPLE & GOLD PAULDRONS (WITH RUBY GEMS) + GREEN ARMS & BRACERS
# ================================================================
# Pale Lavender-White Stepped Fur/Stone Mantle framing the neck & upper back (|X| in [6.5..14.0], Y in [34.5..48.5], and across upper back)
m_fur_front = (AX >= 7.0) & (AX < 13.8) & (Y >= 34.5) & (Y < 48.5) & (Z >= -9.5) & (Z < 7.5) & \
              ~((AX < 8.5) & (Y < 39.0))
m_fur_back  = (AX < 15.5) & (Y >= 41.5) & (Y < 48.5) & (Z >= 3.5) & (Z < 9.5)
m_fur = m_fur_front | m_fur_back
p_fr = newid()
put(m_fur, FUR_L, p=p_fr, l=5)
put(m_fur & ((Y < 37.5) | ((np.floor((X + Y) / 2.5) % 3) == 0)), FUR_D, p=p_fr, l=5)

# Massive Stepped Royal-Purple Shoulder Pauldrons with Gold Bottom Rim, Studs & Top Red Ruby Gem (Detail Close-up 2)
# Centered at |X| = 19.2, Y in [32.5..48.0], Z in [-8.4, 8.4]
px_sh = AX - 19.2
sh_top_y = 48.0 - np.clip((px_sh + 4.5) * 0.52, 0.0, 7.2) - np.clip((AZ - 4.2) * 0.55, 0.0, 3.8)
sh_bot_y = 33.0 - np.clip((px_sh + 4.0) * 0.25, 0.0, 2.5)
m_pauld = (AX >= 13.0) & (AX < 26.5) & (Y >= sh_bot_y) & (Y < sh_top_y) & (AZ < 8.4) & ~((AX > 24.8) & (AZ > 6.5))
p_pl = newid()
put(m_pauld, PRP, p=p_pl, l=5)
put(m_pauld & (Y >= sh_top_y - 2.2), PRP_L, p=p_pl, l=5)
put(m_pauld & ((np.abs(Z) < 0.45) | (np.abs(AX - 19.5) < 0.45)), PRP_D, p=p_pl, l=5)

# Thick Golden Bottom Rim + 2 Gold Pyramid Studs on Lower Purple Plate of Pauldrons (Detail Close-up 2)
m_pl_rim   = m_pauld & ((Y < sh_bot_y + 2.0) | ((Y < sh_bot_y + 3.0) & (np.abs(AZ - 7.4) < 1.1)))
m_pl_studs = (Y >= sh_bot_y + 2.8) & (Y < sh_bot_y + 4.8) & (
    ((np.abs(Z + 7.8) < 1.2) & ((np.abs(AX - 16.5) < 1.0) | (np.abs(AX - 21.5) < 1.0))) |
    ((AX >= 24.8) & (AX < 26.6) & ((np.abs(Z + 3.5) < 1.0) | (np.abs(Z - 3.5) < 1.0)))
)
m_pl_gold = m_pl_rim | m_pl_studs
put(m_pl_gold, GLD, p=p_pl, l=6)
put(m_pl_gold & (Y >= 34.5), GLD_L, p=p_pl, l=6)

# Glowing Red Ruby Gem in Compact Gold Bezel on Top-Outer Slope of Each Pauldron (Detail Close-up 2)
m_sruby_bezel = (AX >= 19.8) & (AX < 24.2) & (Y >= 41.2) & (Y < 45.2) & (AZ < 2.8) & (Y < sh_top_y + 1.0)
put(m_sruby_bezel, GLD, p=p_pl, l=6)
m_sruby_core = (AX >= 20.6) & (AX < 24.5) & (Y >= 42.0) & (Y < 44.8) & (AZ < 1.9) & (Y < sh_top_y + 1.4)
put(m_sruby_core, RED_L, k=3, st=False, p=newid(), l=7)

# Muscular Green Goblin Upper Arms, Purple/Gold Studded Bracers & Clenched Green Fists (|X| in [16.5..26.5], Y in [11.5..33.5])
ax_arm = AX - 21.0
az_arm = Z + 0.5
# Green upper bicep (Y in [26.5..33.5])
m_bicep = (np.abs(ax_arm) < 4.5) & (Y >= 26.5) & (Y < 33.8) & (np.abs(az_arm) < 4.8) & ~((np.abs(ax_arm) > 3.5) & (np.abs(az_arm) > 3.8))
p_arm = newid()
put(m_bicep, GRN, p=p_arm, l=4)
put(m_bicep & (Z < -1.5), GRN_L, p=p_arm, l=4)
put(m_bicep & (Y < 28.0), GRN_D, p=p_arm, l=4)

# Purple & Gold Studded Forearm Bracers (Y in [17.5..27.0], |ax_arm| < 5.2)
m_bracer = (np.abs(ax_arm) < 5.2) & (Y >= 17.5) & (Y < 27.0) & (np.abs(az_arm) < 5.4) & ~((np.abs(ax_arm) > 4.0) & (np.abs(az_arm) > 4.2))
p_brc = newid()
put(m_bracer, PRP, p=p_brc, l=5)
put(m_bracer & ((Y >= 25.0) | (Y < 19.5)), GLD, p=p_brc, l=5)
# Gold pyramid studs on bracer panels
m_br_studs = (np.abs(Y - 22.2) < 1.0) & (
    ((np.abs(ax_arm - 2.2) < 0.9) & (np.abs(az_arm) >= 4.8) & (np.abs(az_arm) < 6.0)) |
    ((np.abs(az_arm + 1.8) < 0.9) & (ax_arm >= 4.6) & (ax_arm < 5.8))
)
put(m_br_studs, GLD_L, p=p_brc, l=6)

# Clenched Green Goblin Fists (Y in [11.0..18.0], |ax_arm| < 4.6)
m_fists = (np.abs(ax_arm) < 4.6) & (Y >= 11.0) & (Y < 18.0) & (np.abs(az_arm) < 4.8) & ~((np.abs(ax_arm) > 3.5) & (np.abs(az_arm) > 3.7))
put(m_fists, GRN, p=p_arm, l=4)
put(m_fists & (Z < -1.5) & (Y >= 13.5), GRN_L, p=p_arm, l=4)
put(m_fists & ((Y < 12.5) | (np.abs(ax_arm) < 0.45)), GRN_D, p=p_arm, l=4)

# ================================================================
# 5. GOBLIN HEAD + IVORY TUSKS + POINTED EARS + GOLDEN RUBY CROWN (Detail Close-up 1)
# ================================================================
# Blocky Green Goblin Head (Y in [42.5..54.5], |X| < 6.8, Z in [-9.2, 4.0])
m_head = (Y >= 42.5) & (Y < 54.5) & (AX < 6.8) & (Z >= -9.2) & (Z < 4.0) & ~((AX > 5.6) & (np.abs(Z + 2.6) > 5.4))
p_hd = newid()
put(m_head, GRN, p=p_hd, l=5)
put(m_head & (Z < -6.5) & (Y >= 45.0), GRN_L, p=p_hd, l=5)
put(m_head & ((Y < 44.0) | (np.abs(Y - 45.5) < 0.45)), GRN_D, p=p_hd, l=5)

# Broad Goblin Nose & Scowling Brow (X in [-2.2, 2.2], Y in [46.8..51.5], Z in [-10.4, -8.5])
m_nose = (AX < 2.2) & (Y >= 46.8) & (Y < 50.2) & (Z >= -10.4) & (Z < -8.5)
m_hbrow = (AX < 6.6) & (Y >= 50.2) & (Y < 52.8) & (Z >= -10.2) & (Z < -8.0)
put(m_nose | m_hbrow, GRN_L, p=p_hd, l=6)
put(m_hbrow & (Y < 51.0), GRN_D, p=p_hd, l=6)
# Grimacing mouth crease between the two ivory tusks
m_mouth_line = (AX < 3.8) & (Y >= 45.0) & (Y < 46.0) & (Z >= -9.5) & (Z < -8.2)
put(m_mouth_line, CHR_D, st=False, p=p_hd, l=6)

# Recessed Glowing Yellow-Green Goblin Eyes (Detail Close-up 1: |X| in [2.0..5.2], Y in [48.2..50.4], Z in [-9.6..-7.5])
m_ecav = (AX >= 1.9) & (AX < 5.3) & (Y >= 48.0) & (Y < 50.4) & (Z >= -9.6) & (Z < -7.5)
kind[m_ecav] = 0
m_eyes = (AX >= 2.1) & (AX < 5.1) & (Y >= 48.2) & (Y < 50.2) & (Z >= -8.8) & (Z < -7.0)
put(m_eyes, GLOW[2], k=2, st=False, p=newid(), l=6)

# Two Large Upward-Jutting Ivory Lower Tusks (Detail Close-up 1: |X| in [3.2..5.6], Y in [43.0..48.5], Z in [-10.6..-8.4])
tusk_w = 1.2 - np.clip((Y - 43.5) * 0.14, 0.0, 0.7)
m_tusks = (np.abs(AX - 4.3) < tusk_w) & (Y >= 43.0) & (Y < 48.4) & (Z >= -10.6) & (Z < -8.4)
put(m_tusks, IVR, p=newid(), l=6)

# Long Pointed Green Goblin Ears sweeping outward, upward & slightly backward (|X| in [6.5..15.4], Y in [46.5..54.5])
ear_y_bot = 46.8 + (AX - 6.5) * 0.55
ear_y_top = 51.4 + (AX - 6.5) * 0.38
ear_z_c   = -2.8 + (AX - 6.5) * 0.35
ear_z_w   = 2.6 - np.clip((AX - 6.5) * 0.22, 0.0, 1.8)
m_ears = (AX >= 6.5) & (AX < 15.4) & (Y >= ear_y_bot) & (Y < ear_y_top) & (np.abs(Z - ear_z_c) < ear_z_w)
put(m_ears, GRN, p=p_hd, l=6)
put(m_ears & (Y >= ear_y_top - 1.2), GRN_L, p=p_hd, l=6)
put(m_ears & (Y < ear_y_bot + 1.0), GRN_D, p=p_hd, l=6)

# Golden Royal Crown with 5 Spires & Front/Side Red Rubies (Detail Close-up 1: Y in [52.5..62.5], |X| < 7.4, Z in [-9.8, 4.6])
m_cband = (Y >= 52.5) & (Y < 57.2) & (AX < 7.4) & (Z >= -9.8) & (Z < 4.6) & ~((AX > 6.0) & (np.abs(Z + 2.6) > 5.8))
# Crown Spires: center front spire up to Y=62.5 (|X|<2.4), side-front & side-back spires up to Y=60.5 (|X| in [4.5..7.4], Z in [-9.8..4.6]), back spire up to Y=60.0
m_cspire_c = (Y >= 57.2) & (Y < 62.5) & (AX < (2.5 - (Y - 57.2) * 0.25)) & (Z >= -9.8) & (Z < -5.8)
m_cspire_s = (Y >= 57.2) & (Y < 60.6) & (AX >= 4.6) & (AX < 7.4) & (Z >= -9.8) & (Z < 4.6) & ((Z < -5.8) | (Z > 0.8) | (np.abs(Z + 2.6) < 1.6))
m_cspire_b = (Y >= 57.2) & (Y < 60.2) & (AX < 2.2) & (Z >= 1.2) & (Z < 4.6)
m_crown = m_cband | m_cspire_c | m_cspire_s | m_cspire_b
p_crn = newid()
put(m_crown, GLD, p=p_crn, l=7)
put(m_crown & (Y >= 57.5), GLD_L, p=p_crn, l=7)
put(m_crown & (Y < 53.5), GLD_D, p=p_crn, l=7)

# Rectangular Glowing Red Ruby Gems set into the Front Center & Sides of the Golden Crown
m_cruby_f = (AX < 1.5) & (Y >= 54.0) & (Y < 59.0) & (Z >= -10.5) & (Z < -8.5)
m_cruby_s = (AX >= 5.2) & (AX < 7.8) & (Y >= 54.2) & (Y < 57.5) & ((Z < -7.5) | (np.abs(Z + 2.6) < 1.5)) & (Z >= -10.2) & (Z < 4.8)
put(m_cruby_f | m_cruby_s, RED_L, k=3, st=False, p=newid(), l=8)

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
    GRN_L, GRN, GRN_D,
    PRP_L, PRP, PRP_D,
    CHR_D,
    FUR_L, FUR_D,
    GLD_L, GLD, GLD_D,
    RED_L, RED, RED_D,
    IVR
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

    cen = (0, 30, 0); D = 128
    for nm, az, el in (('ortho_front', 0, 0), ('ortho_side', -90, 0), ('ortho_back', 180, 0), ('ortho_top', 0, 89.9)):
        if not ONLY or nm in ONLY: view(nm, cen, 220, az, el, ortho=76)
    for nm, a in (('rest_34', (cen, D, -32, 14)), ('rest_front', (cen, D, 0, 8)), ('rest_side', (cen, D, -90, 8)), ('rest_back', (cen, D, 180, 8)),
                  ('head34', ((0, 50, -4), 38, -18, 8)), ('face', ((0, 27, -5), 42, 0, 4)), ('footfront', ((-20, 40, -2), 40, -24, 10))):
        if ONLY and nm not in ONLY: continue
        view(nm, *a)

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = [a for a in argv if a != 'render']
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, ID + '.blend'))
if 'render' in argv: render_all()

RIG = [
    ('root', None, (0, 0, 0), (0, 22, 0)),
    ('torso', 'root', (0, 22, 0), (0, 44, 0)),
    ('head', 'torso', (0, 44, -2), (0, 62, -2)),
    ('armL', 'torso', (14, 42, 0), (22, 12, 0)),
    ('armR', 'torso', (-14, 42, 0), (-22, 12, 0)),
    ('legL', 'root', (11, 21, 0), (11, 0, -2)),
    ('legR', 'root', (-11, 21, 0), (-11, 0, -2)),
    ('cape', 'torso', (0, 44, 7), (0, 2, 16)),
]
OVR = [
    (solid, 'torso'),
    (solid & (Z >= 6.0) & (Y < 45.0), 'cape'),
    (solid & (Y >= 43.0) & (AX < 15.5) & (Z < 6.0), 'head'),
    (solid & (X > 13.5) & (Y >= 11.0) & (Z < 7.0), 'armL'),
    (solid & (X < -13.5) & (Y >= 11.0) & (Z < 7.0), 'armR'),
    (solid & (X >= 4.5) & (X <= 17.0) & (Y < 21.5) & (Z < 6.0), 'legL'),
    (solid & (X <= -4.5) & (X >= -17.0) & (Y < 21.5) & (Z < 6.0), 'legR'),
]
brick_rig.export(ID, OUT, lo, kind, col, RIG, OVR, glow=GLOW,
                 pose={'head': (8, 0, 0), 'armL': (-15, 0, 6), 'armR': (15, 0, -6)},
                 render='render' in argv)
print('BL_OK')
