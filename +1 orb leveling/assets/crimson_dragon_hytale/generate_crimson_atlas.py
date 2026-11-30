"""
Hand-Crafted Pixel-Art Texture Atlas for Crimson Magma Dragon Boss (Iteration 2).
Refinements over Iter 1:
  - Richer, deeper crimson scale armor with THINNER, more selective fiery orange-red magma cracks
    (so crimson armor dominates over glowing lines, matching the reference!).
  - Fixed `head_side`: removed duplicate 2D eye & smile line (only glowing nostril + crimson scales + purple brow).
  - Richer dark blood-crimson `wing_membrane` with organic multi-scale molten veins (less blown-out yellow).
  - Deeper plum-purple `obsidian_purple` & `spine_purple` dorsal ridge contrast.
  - High-contrast single-map `chest_lava` V-chevron breastplate.
"""
import os
import json
import math
import numpy as np
from PIL import Image

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\crimson_dragon_hytale"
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
    pu = 0.25 / W
    pv = 0.25 / H
    REGIONS[name] = [x / W + pu, 1.0 - (y + h) / H + pv, (x + w) / W - pu, 1.0 - y / H - pv]


CRIM_INK  = hx("#2A060B")
CRIM_DK   = hx("#580E14")
CRIM_MID  = hx("#8E1C1E")
CRIM_HI   = hx("#BA2D26")
CRIM_SPEC = hx("#D94732")

PURP_INK  = hx("#120B1A")
PURP_DK   = hx("#241732")
PURP_MID  = hx("#3C2752")
PURP_HI   = hx("#5A3E78")
PURP_SPEC = hx("#7A599E")

GOLD_INK  = hx("#4A2607")
GOLD_DK   = hx("#8C5214")
GOLD_MID  = hx("#CC8524")
GOLD_HI   = hx("#F2B43A")
GOLD_SPEC = hx("#FFE37A")

BONE_INK  = hx("#4A3428")
BONE_DK   = hx("#967159")
BONE_MID  = hx("#C9A589")
BONE_HI   = hx("#EBD1B5")
BONE_SPEC = hx("#FAF0E1")

LAVA_RIM  = hx("#5E1004")
LAVA_DEEP = hx("#C22604")
LAVA_MID  = hx("#F55808")
LAVA_HOT  = hx("#FFB81C")
LAVA_CORE = hx("#FFEC82")

MOUTH_DK  = hx("#120508")
MOUTH_MID = hx("#2B0910")


def draw_bevel_noise(w, h, pal, seed=1, border=True, scale_rows=False):
    ink, dk, mid, hi, spec = pal
    a = np.zeros((h, w, 3), dtype=np.uint8)
    a[:, :] = mid
    for y in range(h):
        for x in range(w):
            hv = hhash(x, y, seed) % 19
            if hv <= 2:
                a[y, x] = dk
            elif hv == 3:
                a[y, x] = hi
            if scale_rows:
                # Overlapping Hytale pixel scale pattern (chunkier 8x8 tiles with dark bottom shadow)
                row = y // 8
                cx = (x + (4 if row % 2 else 0)) % 8
                cy = y % 8
                if cy == 7 or cx == 7:
                    a[y, x] = dk
                elif cy == 0 and 1 <= cx <= 5:
                    a[y, x] = hi
    if border and w >= 8 and h >= 8:
        a[0, :] = ink; a[-1, :] = ink; a[:, 0] = ink; a[:, -1] = ink
        a[1, 1:-1] = hi
        a[1:-1, 1] = hi
        a[-2, 1:-1] = dk
        a[1:-1, -2] = dk
        a[1, 1] = spec
    return a


def draw_line_crack(a, e, pts, thick=1, dim=1.0):
    h, w, _ = a.shape
    pix = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            px = int(round(x0 + (x1 - x0) * s / steps))
            py = int(round(y0 + (y1 - y0) * s / steps))
            pix.append((px, py))

    def sc(c, f):
        return np.clip(c.astype(np.float32) * f, 0, 255).astype(np.uint8)

    for px, py in pix:
        for dy in range(-thick - 1, thick + 2):
            for dx in range(-thick - 1, thick + 2):
                nx, ny = px + dx, py + dy
                if 1 <= nx < w - 1 and 1 <= ny < h - 1:
                    if abs(dx) + abs(dy) <= thick + 1:
                        a[ny, nx] = LAVA_RIM
                        e[ny, nx] = np.maximum(e[ny, nx], sc(LAVA_DEEP, 0.25 * dim))
    for px, py in pix:
        for dy in range(-thick + 1, thick):
            for dx in range(-thick + 1, thick):
                nx, ny = px + dx, py + dy
                if 1 <= nx < w - 1 and 1 <= ny < h - 1:
                    a[ny, nx] = LAVA_MID
                    e[ny, nx] = np.maximum(e[ny, nx], sc(LAVA_MID, 0.80 * dim))
    for idx, (px, py) in enumerate(pix):
        if 1 <= px < w - 1 and 1 <= py < h - 1:
            c_col = LAVA_CORE if (idx % 6 == 0) else LAVA_HOT
            a[py, px] = c_col
            e[py, px] = np.maximum(e[py, px], sc(c_col, 0.90 * dim))


def make_voronoi_lava(w, h, base_pal, seed=42, n_pts=9, crack_thresh=1.05, dim=0.58, scale_bg=True):
    a = draw_bevel_noise(w, h, base_pal, seed=seed, border=True, scale_rows=scale_bg)
    e = np.zeros((h, w, 3), dtype=np.uint8)
    pts = []
    cols = max(2, int(round(math.sqrt(n_pts * w / h))))
    rows = max(2, int(round(n_pts / cols)))
    for r in range(rows):
        for c in range(cols):
            jx = ((hhash(c, r, seed + 11) % 76) / 100.0 + 0.12) * (w / cols)
            jy = ((hhash(c, r, seed + 29) % 76) / 100.0 + 0.12) * (h / rows)
            pts.append((c * (w / cols) + jx, r * (h / rows) + jy))

    for y in range(1, h - 1):
        for x in range(1, w - 1):
            d1, d2 = 1e9, 1e9
            for px, py in pts:
                d = math.hypot(x - px, y - py)
                if d < d1:
                    d2 = d1; d1 = d
                elif d < d2:
                    d2 = d
            diff = d2 - d1
            if diff < crack_thresh * 0.45:
                col = LAVA_HOT if ((x + y) % 4 == 0) else LAVA_MID
                a[y, x] = col
                e[y, x] = np.clip(col.astype(np.float32) * dim, 0, 255).astype(np.uint8)
            elif diff < crack_thresh:
                a[y, x] = LAVA_DEEP
                e[y, x] = np.clip(LAVA_DEEP.astype(np.float32) * (0.75 * dim), 0, 255).astype(np.uint8)
            elif diff < crack_thresh * 1.55:
                a[y, x] = LAVA_RIM
                e[y, x] = np.clip(LAVA_DEEP.astype(np.float32) * (0.18 * dim), 0, 255).astype(np.uint8)
    return a, e


CRIM_PAL = (CRIM_INK, CRIM_DK, CRIM_MID, CRIM_HI, CRIM_SPEC)
PURP_PAL = (PURP_INK, PURP_DK, PURP_MID, PURP_HI, PURP_SPEC)
GOLD_PAL = (GOLD_INK, GOLD_DK, GOLD_MID, GOLD_HI, GOLD_SPEC)
BONE_PAL = (BONE_INK, BONE_DK, BONE_MID, BONE_HI, BONE_SPEC)

# 1. Crimson Scales (plain + thinner, richer magma cracks)
a_crim_plain = draw_bevel_noise(64, 64, CRIM_PAL, seed=10, border=True, scale_rows=True)
reg("crimson_plain", 0, 0, 64, 64, a_crim_plain)

a_crim_mag, e_crim_mag = make_voronoi_lava(64, 64, CRIM_PAL, seed=21, n_pts=8, crack_thresh=1.10, dim=0.55)
reg("crimson_magma", 64, 0, 64, 64, a_crim_mag, e_crim_mag)

a_crim_mag2, e_crim_mag2 = make_voronoi_lava(64, 64, CRIM_PAL, seed=37, n_pts=6, crack_thresh=0.95, dim=0.50)
reg("crimson_magma_b", 128, 0, 64, 64, a_crim_mag2, e_crim_mag2)

# 2. Dark Plum-Purple Armor & Dorsal Spines
a_purp = draw_bevel_noise(64, 64, PURP_PAL, seed=44, border=True, scale_rows=True)
reg("obsidian_purple", 192, 0, 64, 64, a_purp)

a_spine = draw_bevel_noise(32, 32, PURP_PAL, seed=55, border=True, scale_rows=False)
a_spine[2:-2, 13:19] = PURP_HI
a_spine[2:7, 15:17] = PURP_SPEC
reg("spine_purple", 256, 0, 32, 32, a_spine)

# 3. Pauldron Gold-Trimmed Spiral Rune Plate (64x64)
a_paul = draw_bevel_noise(64, 64, PURP_PAL, seed=66, border=False, scale_rows=False)
e_paul = np.zeros((64, 64, 3), dtype=np.uint8)
a_paul[0:2, :] = PURP_INK; a_paul[-2:, :] = PURP_INK; a_paul[:, 0:2] = PURP_INK; a_paul[:, -2:] = PURP_INK

def paint_gold_rect(arr, x0, y0, x1, y1):
    arr[y0:y1, x0:x1] = GOLD_MID
    arr[y0, x0:x1] = GOLD_HI
    arr[y0:y1, x0] = GOLD_HI
    arr[y1-1, x0:x1] = GOLD_DK
    arr[y0:y1, x1-1] = GOLD_DK
    arr[y0, x0] = GOLD_SPEC

paint_gold_rect(a_paul, 3, 3, 61, 8)
paint_gold_rect(a_paul, 3, 56, 61, 61)
paint_gold_rect(a_paul, 3, 3, 8, 61)
paint_gold_rect(a_paul, 56, 3, 61, 61)
paint_gold_rect(a_paul, 13, 13, 51, 18)
paint_gold_rect(a_paul, 46, 13, 51, 51)
paint_gold_rect(a_paul, 13, 46, 51, 51)
paint_gold_rect(a_paul, 13, 24, 18, 51)
paint_gold_rect(a_paul, 13, 24, 38, 29)
paint_gold_rect(a_paul, 33, 24, 38, 39)
paint_gold_rect(a_paul, 24, 34, 38, 39)
for rx, ry in ((5, 5), (58, 5), (5, 58), (58, 58)):
    a_paul[ry, rx] = GOLD_SPEC
reg("pauldron_rune", 288, 0, 64, 64, a_paul, e_paul)

# 4. Gold Trim solid (32x32)
a_gold = draw_bevel_noise(32, 32, GOLD_PAL, seed=77, border=True, scale_rows=False)
reg("gold_trim", 256, 32, 32, 32, a_gold)

# 5. Chest V-Chevron Lava Ribs (64x64 — crisp dark crimson with blazing V ribs!)
a_chest = draw_bevel_noise(64, 64, CRIM_PAL, seed=88, border=True, scale_rows=True)
e_chest = np.zeros((64, 64, 3), dtype=np.uint8)
draw_line_crack(a_chest, e_chest, [(31, 4), (31, 60)], thick=2, dim=0.95)
draw_line_crack(a_chest, e_chest, [(32, 4), (32, 60)], thick=2, dim=0.95)
for y_base in (14, 28, 42, 54):
    draw_line_crack(a_chest, e_chest, [(31, y_base), (16, y_base - 8), (5, y_base - 11)], thick=1, dim=0.90)
    draw_line_crack(a_chest, e_chest, [(32, y_base), (47, y_base - 8), (58, y_base - 11)], thick=1, dim=0.90)
reg("chest_lava", 352, 0, 64, 64, a_chest, e_chest)

# 6. Molten Belly Scutes (64x64)
a_belly, e_belly = make_voronoi_lava(64, 64, CRIM_PAL, seed=99, n_pts=10, crack_thresh=1.15, dim=0.72)
draw_line_crack(a_belly, e_belly, [(31, 2), (31, 61)], thick=2, dim=0.95)
for y_rib in (10, 22, 34, 46, 56):
    draw_line_crack(a_belly, e_belly, [(31, y_rib), (10, y_rib - 4)], thick=1, dim=0.85)
    draw_line_crack(a_belly, e_belly, [(31, y_rib), (53, y_rib - 4)], thick=1, dim=0.85)
reg("belly_lava", 416, 0, 64, 64, a_belly, e_belly)

# 7. Wing Membrane (128x128 — rich dark maroon-crimson with crisp organic orange-red lava veins!)
WIN_INK  = hx("#24050A")
WIN_DK   = hx("#4A0B14")
WIN_MID  = hx("#731520")
WIN_HI   = hx("#94202B")
WIN_SPEC = hx("#A82732")
a_wing, e_wing = make_voronoi_lava(128, 128, (WIN_INK, WIN_DK, WIN_MID, WIN_HI, WIN_SPEC),
                                   seed=123, n_pts=36, crack_thresh=1.25, dim=0.78, scale_bg=False)
# Add mottled Hytale membrane texture variation inside cells
for y in range(2, 126):
    for x in range(2, 126):
        if e_wing[y, x, 0] == 0:
            hv = hhash(x // 2, y // 2, 777) % 11
            if hv <= 2:
                a_wing[y, x] = WIN_DK
            elif hv == 3:
                a_wing[y, x] = WIN_HI
reg("wing_membrane", 0, 64, 128, 128, a_wing, e_wing)

# 8. Head Side (64x64 — NO duplicate 2D eye or smile! Clean snout crimson scales + glowing nostril + dark purple brow)
a_hs = draw_bevel_noise(64, 64, CRIM_PAL, seed=131, border=True, scale_rows=True)
e_hs = np.zeros((64, 64, 3), dtype=np.uint8)
a_hs[1:11, 1:-1] = PURP_MID
a_hs[1:3, 1:-1] = PURP_HI
a_hs[9:11, 1:-1] = PURP_DK
# Glowing magma nostril near front tip (x=6..12, y=18..24)
a_hs[18:24, 6:12] = PURP_INK
a_hs[19:23, 7:11] = LAVA_DEEP
e_hs[19:23, 7:11] = LAVA_DEEP
a_hs[20:22, 8:10] = LAVA_MID
e_hs[20:22, 8:10] = LAVA_MID
# Subtle vertical magma crack near back jaw joint (not under snout!)
draw_line_crack(a_hs, e_hs, [(56, 36), (52, 48), (55, 58)], thick=1, dim=0.50)
reg("head_side", 128, 64, 64, 64, a_hs, e_hs)

# 9. Head Front (32x32)
a_hf = draw_bevel_noise(32, 32, CRIM_PAL, seed=141, border=True, scale_rows=True)
e_hf = np.zeros((32, 32, 3), dtype=np.uint8)
a_hf[1:7, 1:-1] = PURP_MID
a_hf[1:3, 1:-1] = PURP_HI
for nx in (6, 21):
    a_hf[14:21, nx:nx+5] = PURP_INK
    a_hf[15:20, nx+1:nx+4] = LAVA_DEEP
    e_hf[15:20, nx+1:nx+4] = LAVA_DEEP
    a_hf[16:19, nx+2:nx+3] = LAVA_HOT
    e_hf[16:19, nx+2:nx+3] = LAVA_HOT
reg("head_front", 192, 64, 32, 32, a_hf, e_hf)

# 10. Horns, Claws & Teeth
a_horn = draw_bevel_noise(32, 32, BONE_PAL, seed=151, border=True, scale_rows=False)
for yr in (8, 16, 24):
    a_horn[yr, 2:-2] = BONE_DK
    a_horn[yr - 1, 2:-2] = BONE_HI
reg("horn_bone", 224, 64, 32, 32, a_horn)

a_claw = draw_bevel_noise(32, 32, BONE_PAL, seed=161, border=True, scale_rows=False)
a_claw[2:6, 2:10] = BONE_SPEC
reg("claw_cream", 256, 64, 32, 32, a_claw)

a_tooth = draw_bevel_noise(16, 16, (BONE_DK, BONE_MID, BONE_HI, BONE_SPEC, BONE_SPEC), seed=171, border=True, scale_rows=False)
reg("tooth_white", 288, 64, 16, 16, a_tooth)

# 11. Mouth cavity & Lava Core (eyes + tail gem)
a_mouth = np.full((16, 16, 3), MOUTH_DK, dtype=np.uint8)
a_mouth[3:-3, 3:-3] = MOUTH_MID
reg("mouth_dark", 304, 64, 16, 16, a_mouth)

a_core = np.full((32, 32, 3), LAVA_MID, dtype=np.uint8)
a_core[4:-4, 4:-4] = LAVA_HOT
a_core[10:-10, 10:-10] = LAVA_CORE
e_core = a_core.copy()
reg("lava_core", 320, 64, 32, 32, a_core, e_core)

# 12. Tail Underside
a_tu = draw_bevel_noise(32, 64, CRIM_PAL, seed=181, border=True, scale_rows=True)
e_tu = np.zeros((64, 32, 3), dtype=np.uint8)
draw_line_crack(a_tu, e_tu, [(15, 2), (15, 61)], thick=2, dim=0.80)
for yy in (12, 26, 40, 52):
    draw_line_crack(a_tu, e_tu, [(15, yy), (4, yy + 3)], thick=1, dim=0.65)
    draw_line_crack(a_tu, e_tu, [(15, yy), (27, yy + 3)], thick=1, dim=0.65)
reg("tail_under", 352, 64, 32, 64, a_tu, e_tu)

# 13. Scale dummy gray
a_dum = np.full((16, 16, 3), hx("#DDE0E8"), dtype=np.uint8)
a_dum[0, :] = hx("#9FA4B2"); a_dum[-1, :] = hx("#9FA4B2"); a_dum[:, 0] = hx("#9FA4B2"); a_dum[:, -1] = hx("#9FA4B2")
reg("scale_dummy", 288, 80, 16, 16, a_dum)

Image.fromarray(alb, "RGB").save(os.path.join(TEX_DIR, "crimson_dragon_albedo.png"))
Image.fromarray(emi, "RGB").save(os.path.join(TEX_DIR, "crimson_dragon_emit.png"))
with open(os.path.join(TEX_DIR, "atlas_regions.json"), "w", encoding="utf-8") as f:
    json.dump(REGIONS, f, indent=2)

print("Atlas Iter 2 generated! Tiles:", len(REGIONS))
