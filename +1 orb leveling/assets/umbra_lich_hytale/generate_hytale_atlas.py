"""
High-Detail 1:1 Opaque Pixel-Art Atlas for 3D Sculpted Necromancer Lich Boss (matching media_1796075665512_ed389282.jpg).
- 100% opaque (all tattered cape edges, crown teeth, skull eye sockets, bronze frames and runes are REAL 3D sculpted geometry!).
- Rich Hytale / Minecraft Dungeons pixel-cluster shading with crisp edge bevels, weathered bone cracks,
  deep slate-purple forged iron, antique brushed bronze, Greek meander trim, vibrant purple-to-magenta cape fabric,
  faceted emerald green gems, and glowing magenta/green necromancer runes.
- Authored at 512x512 -> upscaled 2x Nearest Neighbor to 1024x1024 for razor-sharp pixels in Blender & Roblox Studio.
"""
import os
import json
import numpy as np
from PIL import Image

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\umbra_lich_hytale"
TEX_DIR = os.path.join(OUT_DIR, "textures")
os.makedirs(TEX_DIR, exist_ok=True)

W, H = 512, 512
alb = np.zeros((H, W, 3), dtype=np.uint8)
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
    alb[y:y + h, x:x + w] = a
    if e is not None:
        emi[y:y + h, x:x + w] = e
    pu = 0.35 / W
    pv = 0.35 / H
    REGIONS[name] = [x / W + pu, 1.0 - (y + h) / H + pv, (x + w) / W - pu, 1.0 - y / H - pv]


def make_org(w, h, pal, seed=1, top_light=True, cracks=False, folds=0, border=None, grain=1.0):
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(h):
        ty = y / max(h - 1, 1)
        for x in range(w):
            n1 = (hhash(x // 2, y // 2, seed) % 100) / 100.0
            n2 = (hhash(x, y, seed + 77) % 100) / 100.0
            val = 0.52
            if top_light:
                val += (0.5 - ty) * 0.34
            if folds > 0:
                val += np.sin(x * (folds * np.pi / w) + (seed % 5)) * 0.16
            val += ((n1 - 0.5) * 0.28 + (n2 - 0.5) * 0.12) * grain
            if y == 0 and top_light:
                val += 0.16
            elif y == h - 1 and top_light:
                val -= 0.18
            if cracks and ((hhash(x // 2, y, seed + 313) % 27) == 0) and 2 < y < h - 2:
                val -= 0.32
            idx = int(np.clip(round(val * (len(pal) - 1)), 0, len(pal) - 1))
            arr[y, x] = pal[idx]
    if border is not None:
        b_dk, b_hi = border
        arr[0, :] = b_hi
        arr[-1, :] = b_dk
        arr[:, 0] = b_dk
        arr[:, -1] = b_dk
    return arr


# Curated Reference Palettes (6 tones each for rich Hytale pixel depth)
BONE_PAL  = [hx("#4A372B"), hx("#7A6250"), hx("#A88F79"), hx("#CFB8A1"), hx("#EBDCC8"), hx("#FAF2E6")]
IRON_PAL  = [hx("#120E19"), hx("#201A2B"), hx("#322A42"), hx("#483D5E"), hx("#61537D"), hx("#7D6E9C")]
BRZ_PAL   = [hx("#3D2312"), hx("#693F21"), hx("#965E33"), hx("#C2824A"), hx("#E0A76E"), hx("#F5CE9A")]
CAPE_DK   = [hx("#0E0617"), hx("#1A0B2B"), hx("#281042"), hx("#3A185E"), hx("#4F2180"), hx("#662BA3")]
CAPE_TIP  = [hx("#30124D"), hx("#4D1C7A"), hx("#6F28AD"), hx("#9338DE"), hx("#B552F7"), hx("#D485FF")]
GRN_PAL   = [hx("#0A3B11"), hx("#166E1F"), hx("#25B32E"), hx("#4AE344"), hx("#80FF69"), hx("#B8FFAC")]
MAG_PAL   = [hx("#360A52"), hx("#5E148C"), hx("#8F22CF"), hx("#BE42FA"), hx("#DF7DFF"), hx("#F2BAFF")]
DARK_CAV  = [hx("#040207"), hx("#090610"), hx("#100A1A")]
MOSS_PAL  = [hx("#09140C"), hx("#112615"), hx("#1B3B21"), hx("#285430")]

# 1. Ancient Weathered Bone (64x64) + Bone Joint Band (32x32) + Bright Tooth Ivory (32x32)
reg("bone", 0, 0, 64, 64, make_org(64, 64, BONE_PAL[1:], seed=11, cracks=True, grain=0.58))
vb = make_org(32, 32, BONE_PAL[1:], seed=21, cracks=True, grain=0.55)
vb[14:18, :] = BONE_PAL[0]; vb[12:14, :] = BONE_PAL[5]
reg("bone_band", 64, 0, 32, 32, vb)
reg("tooth", 64, 32, 32, 32, make_org(32, 32, BONE_PAL[3:], seed=25, grain=0.35))

# 2. Dark Forged Slate-Purple Iron (64x64) + Beveled Iron Armor Plate (64x64) + Deep Void Cavity (32x32)
reg("iron", 96, 0, 64, 64, make_org(64, 64, IRON_PAL, seed=31, cracks=True, border=(IRON_PAL[0], IRON_PAL[4])))
ir_p = make_org(64, 64, IRON_PAL, seed=35, cracks=True, border=(IRON_PAL[0], IRON_PAL[5]))
for rx in (4, 59):
    for ry in (4, 59):
        ir_p[ry - 1:ry + 2, rx - 1:rx + 2] = BRZ_PAL[3]
reg("iron_plate", 160, 0, 64, 64, ir_p)
reg("cavity", 224, 0, 32, 32, make_org(32, 32, DARK_CAV, seed=39, top_light=False, grain=0.4))

# 3. Brushed Antique Bronze (64x64) + Engraved Greek Meander Band (64x16) + Boot Sole (32x32)
reg("bronze", 256, 0, 64, 64, make_org(64, 64, BRZ_PAL, seed=45, border=(BRZ_PAL[0], BRZ_PAL[5])))

meand = make_org(64, 16, IRON_PAL, seed=49)
meand[0:2, :] = BRZ_PAL[4]; meand[14:16, :] = BRZ_PAL[1]
for mx in range(2, 62, 12):
    meand[3:13, mx:mx + 10] = BRZ_PAL[3]
    meand[5:11, mx + 2:mx + 8] = IRON_PAL[1]
    meand[5:9, mx + 4:mx + 6] = BRZ_PAL[4]
    meand[9:11, mx + 2:mx + 4] = IRON_PAL[1]
    meand[3:5, mx + 8:mx + 10] = IRON_PAL[1]
reg("meander", 320, 0, 64, 16, meand)

sole = make_org(32, 32, IRON_PAL, seed=53, border=(IRON_PAL[0], IRON_PAL[3]))
sole[4:28, 4:28] = IRON_PAL[0]
sole[6:26, 6:26] = IRON_PAL[2]
sole[10:22, 10:22] = IRON_PAL[0]
sole[12:20, 12:20] = IRON_PAL[3]
reg("boot_sole", 320, 16, 32, 32, sole)

# 4. Faceted Emerald Green Gem (32x32) + Solid Glowing Green Rune Core (32x32) + Glowing Green Eye (16x16)
gg = np.zeros((32, 32, 3), dtype=np.uint8)
gg_e = np.zeros((32, 32, 3), dtype=np.uint8)
for y in range(32):
    for x in range(32):
        dx, dy = x - 16, y - 16
        if dx <= 0 and dy <= 0:
            c, ec = GRN_PAL[4], GRN_PAL[2]
        elif dx > 0 and dy <= 0:
            c, ec = GRN_PAL[3], GRN_PAL[2]
        elif dx <= 0 and dy > 0:
            c, ec = GRN_PAL[2], GRN_PAL[1]
        else:
            c, ec = GRN_PAL[1], GRN_PAL[1]
        if abs(dx) + abs(dy) < 6:
            c = GRN_PAL[5] if (dx <= 0 and dy <= 0) else GRN_PAL[3]
            ec = GRN_PAL[3]
        gg[y, x] = c; gg_e[y, x] = ec
reg("green_gem", 384, 0, 32, 32, gg, gg_e)

gr_run = make_org(32, 32, GRN_PAL[2:], seed=61, grain=0.5)
reg("green_glow", 416, 0, 32, 32, gr_run, gr_run)

eye_a = np.zeros((16, 16, 3), dtype=np.uint8)
eye_e = np.zeros((16, 16, 3), dtype=np.uint8)
eye_a[:, :] = GRN_PAL[2]; eye_e[:, :] = GRN_PAL[2]
eye_a[3:13, 3:13] = GRN_PAL[4]; eye_e[3:13, 3:13] = GRN_PAL[3]
eye_a[5:11, 5:11] = GRN_PAL[5]; eye_e[5:11, 5:11] = GRN_PAL[4]
reg("eye_green", 448, 0, 16, 16, eye_a, eye_e)

# 5. Pauldron Plate with Sharp Magenta Rune (48x48) — matching Front, Top & Close-up 1!
pr_a = make_org(48, 48, IRON_PAL, seed=71, border=(BRZ_PAL[1], BRZ_PAL[3]))
pr_e = np.zeros((48, 48, 3), dtype=np.uint8)
# Crisp Necromancer angular rune in bright violet-magenta
pr_a[10:13, 14:34] = MAG_PAL[4]; pr_e[10:13, 14:34] = MAG_PAL[3]
pr_a[35:38, 14:34] = MAG_PAL[4]; pr_e[35:38, 14:34] = MAG_PAL[3]
for i in range(25):
    x1 = 24 - int((i - 12) * 0.45)
    x2 = 24 + int((i - 12) * 0.45)
    pr_a[11 + i, x1 - 1:x1 + 2] = MAG_PAL[3]; pr_e[11 + i, x1 - 1:x1 + 2] = MAG_PAL[2]
    if 6 <= i <= 18:
        pr_a[11 + i, x2 - 1:x2 + 2] = MAG_PAL[3]; pr_e[11 + i, x2 - 1:x2 + 2] = MAG_PAL[2]
pr_a[22:26, 22:26] = MAG_PAL[5]; pr_e[22:26, 22:26] = MAG_PAL[3]
reg("pauldron_rune", 0, 64, 48, 48, pr_a, pr_e)

# 6. Magenta Spike Crystal (32x32)
mg = make_org(32, 32, MAG_PAL[:4], seed=75)
mg_e = np.zeros((32, 32, 3), dtype=np.uint8)
for y in range(32):
    ty = y / 31.0
    if ty < 0.35:
        mg[y, :] = MAG_PAL[3]; mg_e[y, :] = MAG_PAL[2]
    elif ty < 0.72:
        mg[y, :] = MAG_PAL[1]; mg_e[y, :] = MAG_PAL[1]
    else:
        mg[y, :] = MAG_PAL[0]
reg("mag_gem", 48, 64, 32, 32, mg, mg_e)

# 7. Cuff & Tasset Iron Plate with Clean Emerald Spiral/U-Rune (32x32 — matching Close-up 4!)
cf_a = make_org(32, 32, IRON_PAL, seed=81, border=(BRZ_PAL[1], BRZ_PAL[3]))
cf_e = np.zeros((32, 32, 3), dtype=np.uint8)
# Reference wrist cuff rune (U-shaped angular green meander!)
cf_a[8:24, 8:11] = GRN_PAL[3]; cf_e[8:24, 8:11] = GRN_PAL[2]
cf_a[21:24, 8:24] = GRN_PAL[3]; cf_e[21:24, 8:24] = GRN_PAL[2]
cf_a[8:24, 21:24] = GRN_PAL[3]; cf_e[8:24, 21:24] = GRN_PAL[2]
cf_a[8:11, 13:24] = GRN_PAL[4]; cf_e[8:11, 13:24] = GRN_PAL[3]
cf_a[14:17, 13:18] = GRN_PAL[4]; cf_e[14:17, 13:18] = GRN_PAL[3]
reg("cuff_rune", 80, 64, 32, 32, cf_a, cf_e)

# 8. Tasset Shield Plate with Emerald Rune (32x48)
ts_a = make_org(32, 48, IRON_PAL, seed=85, border=(BRZ_PAL[1], BRZ_PAL[3]))
ts_e = np.zeros((48, 32, 3), dtype=np.uint8)
ts_a[8:40, 14:18] = GRN_PAL[3]; ts_e[8:40, 14:18] = GRN_PAL[2]
ts_a[12:15, 8:24] = GRN_PAL[4]; ts_e[12:15, 8:24] = GRN_PAL[3]
ts_a[15:24, 8:11] = GRN_PAL[3]; ts_e[15:24, 8:11] = GRN_PAL[2]
ts_a[15:24, 21:24] = GRN_PAL[3]; ts_e[15:24, 21:24] = GRN_PAL[2]
ts_a[28:31, 10:22] = GRN_PAL[3]; ts_e[28:31, 10:22] = GRN_PAL[2]
reg("tasset_rune", 112, 64, 32, 48, ts_a, ts_e)

# 9. Front Center Tabard / Stole with Emerald Trident Rune (32x64)
st_a = make_org(32, 64, IRON_PAL, seed=91, border=(BRZ_PAL[1], BRZ_PAL[3]))
st_e = np.zeros((64, 32, 3), dtype=np.uint8)
st_a[10:54, 14:18] = GRN_PAL[3]; st_e[10:54, 14:18] = GRN_PAL[2]
st_a[14:32, 8:11] = GRN_PAL[3]; st_e[14:32, 8:11] = GRN_PAL[2]
st_a[14:32, 21:24] = GRN_PAL[3]; st_e[14:32, 21:24] = GRN_PAL[2]
st_a[30:33, 8:24] = GRN_PAL[4]; st_e[30:33, 8:24] = GRN_PAL[3]
st_a[8:13, 13:19] = GRN_PAL[4]; st_e[8:13, 13:19] = GRN_PAL[3]
reg("front_stole", 144, 64, 32, 64, st_a, st_e)

# 10. Opaque Rich Purple Cape Fabric (Upper Dark -> Lower Vivid Magenta-Purple!) for REAL 3D Stepped Cape Strips!
cp_dk = make_org(64, 64, CAPE_DK, seed=101, folds=6)
reg("cape_dark", 176, 64, 64, 64, cp_dk)

cp_grad = np.zeros((96, 64, 3), dtype=np.uint8)
for y in range(96):
    ty = y / 95.0
    for x in range(64):
        n1 = (hhash(x // 2, y // 2, 109) % 100) / 100.0
        fold = np.sin(x * 0.48) * 0.18
        if ty < 0.72:
            pal = CAPE_DK
            val = 0.22 + ty * 0.60 + (n1 - 0.5) * 0.22 + fold
        else:
            pal = CAPE_TIP
            val = 0.18 + ((ty - 0.72) / 0.28) * 0.78 + (n1 - 0.5) * 0.20 + fold
        idx = int(np.clip(round(val * (len(pal) - 1)), 0, len(pal) - 1))
        cp_grad[y, x] = pal[idx]
reg("cape_grad", 240, 64, 64, 96, cp_grad)

# Cape Glowing Tip Brick (32x32)
reg("cape_tip", 304, 64, 32, 32, make_org(32, 32, CAPE_TIP[1:], seed=115, grain=0.75))

# 11. Dark Purple Crown Dome Interior (32x32) & Iron Chain (32x32)
reg("crown_dome", 336, 64, 32, 32, make_org(32, 32, CAPE_DK[:4], seed=121))
chn = np.zeros((32, 32, 3), dtype=np.uint8)
chn[:, :] = DARK_CAV[0]
for cy in range(2, 30, 8):
    chn[cy:cy + 6, 8:24] = IRON_PAL[4]
    chn[cy + 1:cy + 5, 11:21] = DARK_CAV[0]
    chn[cy, 8:24] = IRON_PAL[5]
reg("chain", 368, 64, 32, 32, chn)

# 12. Dark Shadowed Moss/Robe Under-collar Trim (32x32)
reg("moss_trim", 400, 64, 32, 32, make_org(32, 32, MOSS_PAL, seed=131, grain=0.65))

Image.fromarray(alb, mode="RGB").resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(TEX_DIR, "lich_hytale_albedo.png"))
Image.fromarray(emi, mode="RGB").resize((W * 2, H * 2), Image.NEAREST).save(os.path.join(TEX_DIR, "lich_hytale_emit.png"))

with open(os.path.join(TEX_DIR, "atlas_regions.json"), "w", encoding="utf-8") as f:
    json.dump(REGIONS, f, indent=2)

print("SCULPT_ATLAS_OK", len(REGIONS), "tiles ->", TEX_DIR)
