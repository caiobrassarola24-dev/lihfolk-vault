"""
1:1 Pixel-Art RGBA Atlas for Necromancer Lich Boss (matching user reference sheet).
Features:
  - 512x512 base authored pixel art (upscaled 2x Nearest Neighbor -> 1024x1024 for Roblox).
  - RGBA Alpha Cutout channel for jagged pixel-stepped tattered purple cape strips!
  - Exact reference palette:
      * Bone: warm aged ivory -> tan -> brown cracks
      * Iron Armor: dark charcoal slate-purple iron with subtle stone/metal grain
      * Bronze/Gold Trim: weathered antique bronze with Greek meander key pattern on crown/collar
      * Neon Green Glow: eyes, chest diamond, staff orb, back trident rune, cuff/tasset/buckle runes
      * Neon Magenta/Purple Glow: pauldron runes & jagged pauldron tips
"""
import os
import json
import numpy as np
from PIL import Image

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\umbra_lich_hytale"
TEX_DIR = os.path.join(OUT_DIR, "textures")
os.makedirs(TEX_DIR, exist_ok=True)

W, H = 512, 512
alb = np.zeros((H, W, 4), dtype=np.uint8)
alb[:, :, 3] = 255
emi = np.zeros((H, W, 3), dtype=np.uint8)
REGIONS = {}


def hx(s):
    s = s.lstrip("#")
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.uint8)


def hhash(x, y, seed=1):
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFF


def reg(name, x, y, w, h, a, e=None):
    if a.shape[2] == 3:
        alb[y:y + h, x:x + w, :3] = a
        alb[y:y + h, x:x + w, 3] = 255
    else:
        alb[y:y + h, x:x + w] = a
    if e is not None:
        emi[y:y + h, x:x + w] = e
    pu = 0.3 / W
    pv = 0.3 / H
    REGIONS[name] = [x / W + pu, 1.0 - (y + h) / H + pv, (x + w) / W - pu, 1.0 - y / H - pv]


def make_org(w, h, pal, seed=1, top_light=True, cracks=False, folds=0, border=None):
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(h):
        ty = y / max(h - 1, 1)
        for x in range(w):
            n1 = (hhash(x // 2, y // 2, seed) % 100) / 100.0
            n2 = (hhash(x, y, seed + 77) % 100) / 100.0
            val = 0.54
            if top_light:
                val += (0.5 - ty) * 0.34
            if folds > 0:
                val += np.sin(x * (folds * np.pi / w) + (seed % 5)) * 0.16
            val += (n1 - 0.5) * 0.24 + (n2 - 0.5) * 0.10
            if y <= 1 and top_light:
                val += 0.12
            if y >= h - 2 and top_light:
                val -= 0.14
            if cracks and ((hhash(x // 2, y, seed + 313) % 31) == 0) and 2 < y < h - 2:
                val -= 0.30
            idx = int(np.clip(round(val * (len(pal) - 1)), 0, len(pal) - 1))
            arr[y, x] = pal[idx]
    if border is not None:
        b_dk, b_hi = border
        arr[0:2, :] = b_hi
        arr[-2:, :] = b_dk
        arr[:, 0:2] = b_dk
        arr[:, -2:] = b_dk
    return arr


# Exact Reference Palettes
BONE_PAL  = [hx("#3D2B22"), hx("#6E5442"), hx("#9C806A"), hx("#C7AD93"), hx("#E3D3BE"), hx("#F7EFE2")]
IRON_PAL  = [hx("#15121B"), hx("#262030"), hx("#3B334A"), hx("#524763"), hx("#6B5E7E"), hx("#87799E")]
BRZ_PAL   = [hx("#3E2514"), hx("#6B4223"), hx("#996234"), hx("#C2834A"), hx("#E0A66A"), hx("#F5CC95")]
CAPE_PAL  = [hx("#1A0C26"), hx("#2C1342"), hx("#431B66"), hx("#5C258C"), hx("#7733B5"), hx("#9347D9")]
GRN_PAL   = [hx("#0A4A16"), hx("#168726"), hx("#29CC3A"), hx("#5EF55E"), hx("#A8FFA3"), hx("#E8FFE6")]
MAG_PAL   = [hx("#4A0E6B"), hx("#7A1AA8"), hx("#AD2EE0"), hx("#D459FF"), hx("#EC9EFF"), hx("#FAD9FF")]
DARK_CAV  = [hx("#07040B"), hx("#0E0914"), hx("#150E1F")]

# 1. Fierce Necromancer Skull Front (32x32) — glowing NEON GREEN eyes inside dark sockets, deep nose, fangs
sk = make_org(32, 32, BONE_PAL, seed=10, cracks=True)
sk_e = np.zeros((32, 32, 3), dtype=np.uint8)
for y in range(10, 18):
    for x in range(4, 12):
        if not (y == 10 and x >= 10) and not (y == 11 and x == 11):
            sk[y, x] = DARK_CAV[0]; sk[y, 31 - x] = DARK_CAV[0]
for y in range(12, 16):
    for x in range(6, 10):
        sk[y, x] = GRN_PAL[3]; sk_e[y, x] = GRN_PAL[3]
        sk[y, 31 - x] = GRN_PAL[3]; sk_e[y, 31 - x] = GRN_PAL[3]
sk[13:15, 7:9] = GRN_PAL[5]; sk_e[13:15, 7:9] = GRN_PAL[5]
sk[13:15, 23:25] = GRN_PAL[5]; sk_e[13:15, 23:25] = GRN_PAL[5]
sk[9, 4:10] = BONE_PAL[5]; sk[9, 22:28] = BONE_PAL[5]
sk[10, 10:13] = BONE_PAL[4]; sk[10, 19:22] = BONE_PAL[4]
sk[19:25, 4:8] = BONE_PAL[1]; sk[19:25, 24:28] = BONE_PAL[1]
sk[3:8, 15] = BONE_PAL[0]; sk[5:9, 16] = BONE_PAL[1]
sk[17:22, 13:15] = DARK_CAV[0]; sk[17:22, 17:19] = DARK_CAV[0]
sk[17:21, 15:17] = BONE_PAL[2]
for tx in range(7, 25, 3):
    ht = 6 if tx in (7, 22) else 5
    sk[32 - ht:32, tx:tx + 2] = BONE_PAL[5]
    if tx + 2 < 25:
        sk[26:32, tx + 2] = DARK_CAV[0]
reg("skull_front", 0, 0, 32, 32, sk, sk_e)

# 2. Bone General (64x64) & Vertebrae (32x32)
reg("bone", 32, 0, 64, 64, make_org(64, 64, BONE_PAL, seed=24, cracks=True))
vb = make_org(32, 32, BONE_PAL, seed=34, cracks=True)
vb[14:18, :] = BONE_PAL[0]; vb[12:14, :] = BONE_PAL[5]
reg("bone_band", 96, 0, 32, 32, vb)

# 3. Dark Iron Armor Plate (64x64) + Dark Cavity (32x32)
ir = make_org(64, 64, IRON_PAL, seed=42, cracks=True, border=(IRON_PAL[0], IRON_PAL[4]))
for rx in (5, 58):
    for ry in (5, 58):
        ir[ry - 1:ry + 2, rx - 1:rx + 2] = IRON_PAL[5]
reg("iron", 128, 0, 64, 64, ir)
reg("cavity", 192, 0, 32, 32, make_org(32, 32, DARK_CAV, seed=44, top_light=False))

# 4. Bronze Trim (64x64) + Greek Meander Crown/Collar Trim (64x16)!
brz = make_org(64, 64, BRZ_PAL, seed=55, border=(BRZ_PAL[0], BRZ_PAL[5]))
reg("bronze", 224, 0, 64, 64, brz)

meand = make_org(64, 16, IRON_PAL, seed=58)
meand[0:3, :] = BRZ_PAL[3]; meand[13:16, :] = BRZ_PAL[2]
for mx in range(2, 62, 12):
    # Classic Greek meander square spiral in bronze!
    meand[3:13, mx:mx + 10] = BRZ_PAL[2]
    meand[5:11, mx + 2:mx + 8] = IRON_PAL[1]
    meand[5:9, mx + 4:mx + 6] = BRZ_PAL[4]
    meand[9:11, mx + 2:mx + 4] = IRON_PAL[1]
    meand[3:5, mx + 8:mx + 10] = IRON_PAL[1]
reg("meander", 288, 0, 64, 16, meand)

# 5. Boot Sole Detail (32x32 — matches Bottom view!)
sole = make_org(32, 32, IRON_PAL, seed=61, border=(IRON_PAL[0], IRON_PAL[3]))
sole[4:28, 4:28] = IRON_PAL[0]
sole[6:26, 6:26] = IRON_PAL[2]
sole[9:23, 9:23] = IRON_PAL[1]
sole[11:21, 11:21] = IRON_PAL[3]
reg("boot_sole", 288, 16, 32, 32, sole)

# 6. Pauldron Armor Plate with Glowing MAGENTA/PURPLE Rune (32x32)
pr_a = make_org(32, 32, IRON_PAL, seed=71, border=(BRZ_PAL[2], BRZ_PAL[4]))
pr_e = np.zeros((32, 32, 3), dtype=np.uint8)
# Angular magenta rune sigil
pts_mag = [
    (10, 8, 22, 10), (10, 8, 12, 16), (12, 14, 22, 16),
    (20, 14, 22, 24), (10, 22, 22, 24), (15, 6, 17, 26),
]
for x0, y0, x1, y1 in pts_mag:
    pr_a[y0:y1, x0:x1] = MAG_PAL[3]; pr_e[y0:y1, x0:x1] = MAG_PAL[3]
pr_a[14:18, 14:18] = MAG_PAL[5]; pr_e[14:18, 14:18] = MAG_PAL[5]
reg("pauldron_rune", 352, 0, 32, 32, pr_a, pr_e)

# 7. Neon Green Gem Faceted (32x32) & Dark-Purple-to-Magenta Spike Crystal (32x32)
gg = make_org(32, 32, GRN_PAL, seed=81)
for y in range(32):
    for x in range(32):
        d = abs(x - 16) + abs(y - 16)
        if d < 5: gg[y, x] = GRN_PAL[5]
        elif d < 11: gg[y, x] = GRN_PAL[4]
        elif d > 17: gg[y, x] = GRN_PAL[1]
reg("green_gem", 384, 0, 32, 32, gg, gg)

mg = make_org(32, 32, MAG_PAL, seed=85)
mg_e = np.zeros((32, 32, 3), dtype=np.uint8)
for y in range(32):
    ty = y / 31.0
    for x in range(32):
        if ty < 0.35:
            mg[y, x] = MAG_PAL[4]; mg_e[y, x] = MAG_PAL[3]
        elif ty < 0.70:
            mg[y, x] = MAG_PAL[2]; mg_e[y, x] = MAG_PAL[2]
        else:
            mg[y, x] = MAG_PAL[0]; mg_e[y, x] = MAG_PAL[0]
reg("mag_gem", 416, 0, 32, 32, mg, mg_e)

# 8. Cuff & Tasset Iron Plate with Bronze Border & Glowing GREEN Rune (32x32)
cr_a = make_org(32, 32, IRON_PAL, seed=91, border=(BRZ_PAL[1], BRZ_PAL[3]))
cr_e = np.zeros((32, 32, 3), dtype=np.uint8)
# Clean geometric necromancer rune inside dark iron plate
cr_a[7:25, 14:18] = GRN_PAL[3]; cr_e[7:25, 14:18] = GRN_PAL[3]
cr_a[7:10, 9:23] = GRN_PAL[4]; cr_e[7:10, 9:23] = GRN_PAL[4]
cr_a[13:16, 10:22] = GRN_PAL[3]; cr_e[13:16, 10:22] = GRN_PAL[3]
cr_a[22:25, 11:21] = GRN_PAL[2]; cr_e[22:25, 11:21] = GRN_PAL[2]
reg("green_rune_plate", 448, 0, 32, 32, cr_a, cr_e)

# 9. Front Stole / Tabard with Neon Green Trident Rune (32x64)
st_a = make_org(32, 64, IRON_PAL, seed=101, border=(BRZ_PAL[2], BRZ_PAL[4]))
st_e = np.zeros((64, 32, 3), dtype=np.uint8)
st_a[:, 0:3] = BRZ_PAL[3]; st_a[:, 29:32] = BRZ_PAL[3]
# Center glowing green trident rune
st_a[10:52, 14:18] = GRN_PAL[3]; st_e[10:52, 14:18] = GRN_PAL[3]
st_a[14:32, 8:11] = GRN_PAL[3]; st_e[14:32, 8:11] = GRN_PAL[3]
st_a[14:32, 21:24] = GRN_PAL[3]; st_e[14:32, 21:24] = GRN_PAL[3]
st_a[30:33, 8:24] = GRN_PAL[4]; st_e[30:33, 8:24] = GRN_PAL[4]
st_a[8:13, 13:19] = GRN_PAL[5]; st_e[8:13, 13:19] = GRN_PAL[5]
reg("front_stole", 0, 64, 32, 64, st_a, st_e)

# 10. Jagged Tattered Purple Cape Panels (ALPHA CUTOUT for authentic pixel-stepped jagged silhouettes!)
def make_cape_panel(w, h, seed, center_trident=False):
    rgb = make_org(w, h, CAPE_PAL, seed=seed, folds=7)
    alpha = np.full((h, w), 255, dtype=np.uint8)
    em = np.zeros((h, w, 3), dtype=np.uint8)
    # Taper top corners softly & cut deep jagged pixel-stepped ribbons along bottom & outer edges!
    for y in range(h):
        ty = y / max(h - 1, 1)
        if not center_trident and ty < 0.25:
            # Slight organic shoulder taper at top corners so panels never stick out as flat squares
            cut_x = int((0.25 - ty) * 28)
            if cut_x > 0:
                alpha[y, :cut_x] = 0
                alpha[y, w - cut_x:] = 0
    for x in range(w):
        # Deep sharp jagged pixel-stepped V-ribbons!
        wave = 18 * abs(np.sin(x * (4.0 * np.pi / w) + seed * 0.25))
        notch = (hhash(x // 2, 3, seed) % 12)
        bot_y = int(h - 3 - wave - notch)
        if x < 5 or x >= w - 5:
            bot_y -= (hhash(x, 11, seed) % 18)
        for y in range(max(0, bot_y - 20), min(h, bot_y)):
            t = (y - (bot_y - 20)) / 20.0
            if t > 0.55:
                rgb[y, x] = CAPE_PAL[5] if t > 0.82 else CAPE_PAL[4]
        if bot_y < h:
            alpha[max(0, bot_y):, x] = 0
    # Side ragged pixel bites along lower 2/3 of strips
    for y in range(h // 3, h):
        if (hhash(1, y // 3, seed + 5) % 3) == 0:
            alpha[y, 0:3] = 0
        if (hhash(2, y // 3, seed + 9) % 3) == 0:
            alpha[y, w - 3:w] = 0

    if center_trident:
        cx = w // 2
        # Top diamond node
        for dy in range(-5, 6):
            dx = 5 - abs(dy)
            rgb[18 + dy, cx - dx:cx + dx + 1] = GRN_PAL[4]
            em[18 + dy, cx - dx:cx + dx + 1] = GRN_PAL[4]
        # Vertical spine + upper trident prongs + lower chevron
        rgb[24:74, cx - 2:cx + 2] = GRN_PAL[3]; em[24:74, cx - 2:cx + 2] = GRN_PAL[3]
        for i in range(16):
            rgb[32 + i, cx - 16 + i:cx - 13 + i] = GRN_PAL[3]; em[32 + i, cx - 16 + i:cx - 13 + i] = GRN_PAL[3]
            rgb[32 + i, cx + 13 - i:cx + 16 - i] = GRN_PAL[3]; em[32 + i, cx + 13 - i:cx + 16 - i] = GRN_PAL[3]
        for i in range(11):
            rgb[52 + i, cx - 11 + i:cx - 9 + i] = GRN_PAL[2]; em[52 + i, cx - 11 + i:cx - 9 + i] = GRN_PAL[2]
            rgb[52 + i, cx + 9 - i:cx + 11 - i] = GRN_PAL[2]; em[52 + i, cx + 9 - i:cx + 11 - i] = GRN_PAL[2]

    out = np.dstack([rgb, alpha])
    return out, em


cp_c, cp_ce = make_cape_panel(64, 96, seed=111, center_trident=True)
reg("cape_center", 32, 64, 64, 96, cp_c, cp_ce)
cp_s, cp_se = make_cape_panel(64, 96, seed=123, center_trident=False)
reg("cape_side", 96, 64, 64, 96, cp_s, cp_se)

# 11. Solid Purple Cape Top Fold (64x64, opaque for upper cape caps/thickness)
reg("cape_solid", 160, 64, 64, 64, make_org(64, 64, CAPE_PAL, seed=131, folds=6))

# 12. Iron Chain Tile (32x32)
chn = np.zeros((32, 32, 3), dtype=np.uint8)
chn[:, :] = DARK_CAV[0]
for cy in range(2, 30, 8):
    chn[cy:cy + 6, 8:24] = IRON_PAL[4]
    chn[cy + 1:cy + 5, 11:21] = DARK_CAV[0]
    chn[cy, 8:24] = IRON_PAL[5]
reg("chain", 224, 64, 32, 32, chn)

# Save 2x Nearest-Neighbor upscaled PNGs (1024x1024)
Image.fromarray(alb, mode="RGBA").resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(TEX_DIR, "lich_hytale_albedo.png"))
Image.fromarray(emi, mode="RGB").resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(TEX_DIR, "lich_hytale_emit.png"))

with open(os.path.join(TEX_DIR, "atlas_regions.json"), "w", encoding="utf-8") as f:
    json.dump(REGIONS, f, indent=2)

print("NECRO_ATLAS_OK", len(REGIONS), "tiles ->", TEX_DIR)
