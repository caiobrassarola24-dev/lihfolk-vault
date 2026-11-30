"""
Hand-Crafted Procedural Pixel-Art Texture Atlas Generator for Umbra Lich / Reaper World Boss
Style: +1 Loot to Forge (Blockbench Cuboids + Crisp Nearest-Neighbor Pixel Art + Emissive Cyan/Violet Glow!)

Outputs in OUT_DIR/textures/:
  - umbra_lich_albedo.png (512x512 crisp pixel-art sheet — sampled with Blender interpolation='Closest'!)
  - umbra_lich_emit.png   (512x512 matched emissive cyan/violet/magenta glow mask!)
  - atlas_regions.json    (exact UV rectangles for every named pixel-art tile!)
"""
import os
import json
import math
import numpy as np
from PIL import Image

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\umbra_lich_boss"
TEX_DIR = os.path.join(OUT_DIR, "textures")
os.makedirs(TEX_DIR, exist_ok=True)

W, H = 512, 512
alb = np.zeros((H, W, 3), dtype=np.uint8)
emi = np.zeros((H, W, 3), dtype=np.uint8)
REGIONS = {}


def hex_rgb(s):
    s = s.lstrip("#")
    return np.array([int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)], dtype=np.uint8)


# Curated Umbra Lich / Reaper +1 Loot to Forge Pixel-Art Palette
C = {
    "ink":          hex_rgb("#130C18"),  # Deep obsidian-violet 1px border outline
    "robe_ink":     hex_rgb("#1B1024"),  # Dark cloth fold outline
    "robe_dk":      hex_rgb("#2C1C3A"),  # Deep dark plum-charcoal upper robe
    "robe_mid":     hex_rgb("#4A2264"),  # Royal dark purple cloth
    "robe_hi":      hex_rgb("#6E2A96"),  # Lit amethyst-purple cloth bevel
    "robe_glow":    hex_rgb("#9E2CE0"),  # Vivid tattered lower-hem violet
    "robe_mag":     hex_rgb("#C844FF"),  # Electric neon-violet tattered edge tip
    "cloth_slate":  hex_rgb("#352840"),  # Dark weathered stone-purple slate under-skirt
    "brz_ink":      hex_rgb("#2A1812"),  # Antique dark bronze outline
    "brz_dk":       hex_rgb("#68422B"),  # Weathered bronze shadow
    "brz_mid":      hex_rgb("#A66F45"),  # Forged antique bronze
    "brz_hi":       hex_rgb("#D89E68"),  # Metallic bronze highlight
    "brz_spec":     hex_rgb("#F8D8A4"),  # Bright metal corner glint
    "bone_ink":     hex_rgb("#3D2B22"),  # Skeleton outline
    "bone_dk":      hex_rgb("#8B6E58"),  # Shaded ancient bone
    "bone_mid":     hex_rgb("#C8AE92"),  # Weathered lich bone
    "bone_hi":      hex_rgb("#E8D6BE"),  # Lit bone ridge
    "bone_spec":    hex_rgb("#FAF2E4"),  # Crisp ivory glint
    "cyan_dk":      hex_rgb("#0A7A76"),  # Deep spectral teal halo
    "cyan_mid":     hex_rgb("#1CE0C4"),  # Vivid necromancer cyan-teal rune
    "cyan_hi":      hex_rgb("#78FFF0"),  # Blazing pale cyan core
    "cyan_white":   hex_rgb("#E0FFFC"),  # White-hot eye/rune glint
    "blue_spec":    hex_rgb("#3896FF"),  # Electric spectral blue transition
    "viol_dk":      hex_rgb("#5E14A8"),  # Deep soul amethyst
    "viol_mid":     hex_rgb("#A22CFF"),  # Vivid glowing soul crystal purple
    "viol_hi":      hex_rgb("#DC78FF"),  # Bright magenta-lavender facet
    "viol_white":   hex_rgb("#FFE6FF"),  # White-hot soul crystal core
    "staff_dk":     hex_rgb("#261D2C"),
    "staff_mid":    hex_rgb("#40324A"),
    "staff_hi":     hex_rgb("#5D4C68"),
    "dummy_dk":     hex_rgb("#B4B8C2"),
    "dummy_mid":    hex_rgb("#E4E6EC"),
    "dummy_hi":     hex_rgb("#F8F9FC"),
}


def register(name, x, y, w, h, a_tile, e_tile=None):
    alb[y:y+h, x:x+w] = a_tile
    if e_tile is not None:
        emi[y:y+h, x:x+w] = e_tile
    pad_u = 0.22 / W
    pad_v = 0.22 / H
    u0 = x / W + pad_u
    u1 = (x + w) / W - pad_u
    v1 = 1.0 - (y / H) - pad_v
    v0 = 1.0 - ((y + h) / H) + pad_v
    REGIONS[name] = [u0, v0, u1, v1]


def rng_hash(x, y, seed=0):
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFF


def draw_frame_bevel(a, ink, dk, mid, hi, spec=None, rivets=False, inset=0, seed=11):
    h, w, _ = a.shape
    a[:, :] = mid
    for y in range(h):
        for x in range(w):
            hv = rng_hash(x, y, seed) % 17
            if hv == 0:
                a[y, x] = dk
            elif hv == 1:
                a[y, x] = hi
    a[0, :] = ink; a[-1, :] = ink; a[:, 0] = ink; a[:, -1] = ink
    if h > 4 and w > 4:
        a[1, 1:-1] = hi
        a[1:-1, 1] = hi
        a[-2, 1:-1] = dk
        a[1:-1, -2] = dk
        if spec is not None:
            a[1, 1] = spec; a[1, 2] = spec; a[2, 1] = spec
    if inset > 0 and h > inset * 2 + 4 and w > inset * 2 + 4:
        i = inset
        a[i, i:-i] = dk; a[-i-1, i:-i] = hi
        a[i:-i, i] = dk; a[i:-i, -i-1] = hi
    if rivets and w >= 12 and h >= 12:
        for rx, ry in ((3, 3), (w-4, 3), (3, h-4), (w-4, h-4)):
            a[ry, rx] = ink
            if ry > 1:
                a[ry-1, rx] = hi
            if rx + 1 < w - 1:
                a[ry, rx+1] = spec if spec is not None else hi


# ==================================================================
# ROW 0: 16 CORE 32x32 BLOCKBENCH PIXEL-ART TILES
# ==================================================================
def make_robe_dark():
    """Dark weathered charcoal-plum hood & upper mantle cloth with crisp vertical stitched folds!"""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["ink"], C["robe_ink"], C["robe_dk"], C["cloth_slate"], None, seed=13)
    for x in (8, 16, 24):
        a[2:30, x] = C["robe_ink"]
        a[2:30, x+1] = C["cloth_slate"]
    # Subtle ancient weave notches
    for y in (7, 15, 23):
        for x in range(3, 29, 6):
            a[y, x:x+2] = C["robe_mid"]
    return a, e


def make_robe_mid():
    """Moody dark gothic plum-charcoal cloak panel blooming into rich royal purple ONLY near the frayed lower edge!"""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    for y in range(32):
        vf = y / 31.0
        for x in range(32):
            hv = (rng_hash(x, y, 27) % 100) / 100.0
            v = vf + (hv - 0.5) * 0.14
            if v < 0.52:
                a[y, x] = C["robe_dk"]
            elif v < 0.78:
                a[y, x] = C["robe_mid"]
            elif v < 0.92:
                a[y, x] = C["robe_hi"]
            else:
                a[y, x] = C["robe_glow"]
                e[y, x] = C["viol_dk"] // 3
    for x in (7, 15, 23):
        a[2:30, x] = C["robe_ink"]
        a[2:30, x+1] = C["cloth_slate"]
    a[29:31, 2:30] = C["robe_glow"]; e[29:31, 2:30] = C["viol_dk"] // 2
    a[0, :] = C["ink"]; a[-1, :] = C["ink"]; a[:, 0] = C["ink"]; a[:, -1] = C["ink"]
    return a, e


def make_robe_tatter_violet():
    """Dark weathered purple robe strip transitioning smoothly into vivid glowing violet ONLY on the lower 30% frayed fang!"""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    for y in range(32):
        vf = y / 31.0
        for x in range(32):
            hv = (rng_hash(x, y, 39) % 100) / 100.0
            v = vf + (hv - 0.5) * 0.16
            if v < 0.42:
                a[y, x] = C["robe_dk"]
            elif v < 0.68:
                a[y, x] = C["robe_mid"]
            elif v < 0.84:
                a[y, x] = C["robe_hi"]
            elif v < 0.94:
                a[y, x] = C["robe_glow"]; e[y, x] = C["viol_dk"] // 2
            else:
                a[y, x] = C["robe_mag"];  e[y, x] = C["viol_mid"] // 2
    for x in (10, 21):
        a[1:31, x] = C["robe_ink"]
        a[1:31, x+1] = C["robe_mid"]
    for (hx, hy) in ((6, 18), (16, 14), (25, 22)):
        a[hy:hy+3, hx:hx+2] = C["ink"]; e[hy:hy+3, hx:hx+2] = 0
    a[0, :] = C["ink"]; a[-1, :] = C["ink"]; a[:, 0] = C["ink"]; a[:, -1] = C["ink"]
    return a, e


def make_robe_hood_trim():
    """Dark purple hood panel bordered with ornate hammered bronze trim & geometric arcane stitching!"""
    a, e = make_robe_dark()
    # Ornate bronze border trim along bottom/front edge
    a[25:31, 1:31] = C["brz_mid"]
    a[25, 1:31]    = C["brz_ink"]
    a[26, 2:30]    = C["brz_hi"]
    a[30, 1:31]    = C["brz_ink"]
    for x in range(4, 28, 6):
        a[27:29, x:x+3] = C["brz_dk"]
        a[28, x+1]      = C["cyan_mid"]; e[28, x+1] = C["cyan_mid"]
    return a, e


def make_rune_stole_cyan():
    """ICONIC UMBRA LICH RUNE STOLE: Dark slate-violet cloth framed by hammered bronze trim + BLAZING CYAN GEOMETRIC NECROMANCER RUNES!"""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    a[:, :] = C["cloth_slate"]
    # Hammered bronze borders on left & right edges!
    a[:, 0] = C["brz_ink"]; a[:, 1:4] = C["brz_mid"]; a[:, 1] = C["brz_hi"]; a[:, 4] = C["brz_ink"]
    a[:, 31] = C["brz_ink"]; a[:, 28:31] = C["brz_mid"]; a[:, 28] = C["brz_dk"]; a[:, 27] = C["brz_ink"]
    a[0, :] = C["brz_ink"]; a[-1, :] = C["brz_ink"]
    # Crisp glowing cyan-teal geometric labyrinth/necromancer rune motif down center!
    def glow_px(y0, y1, x0, x1, hot=False):
        a[y0:y1, x0:x1] = C["cyan_hi"] if hot else C["cyan_mid"]
        e[y0:y1, x0:x1] = C["cyan_hi"] if hot else C["cyan_mid"]
    # Top square glyph
    glow_px(4, 6, 11, 21); glow_px(4, 12, 11, 13); glow_px(4, 12, 19, 21); glow_px(10, 12, 11, 17)
    glow_px(7, 9, 14, 18, hot=True)
    # Central vertical arcane conduit
    glow_px(12, 20, 15, 17)
    # Bottom diamond-key glyph
    glow_px(20, 22, 10, 22); glow_px(20, 28, 10, 12); glow_px(20, 28, 20, 22); glow_px(26, 28, 12, 20)
    glow_px(23, 25, 14, 18, hot=True)
    return a, e


def make_bronze_trim():
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["brz_ink"], C["brz_dk"], C["brz_mid"], C["brz_hi"], C["brz_spec"], rivets=True, inset=4, seed=51)
    a[5:27, 5:27] = C["brz_mid"]
    for y in range(6, 26):
        for x in range(6, 26):
            d = x + y
            if 18 <= d <= 22:
                a[y, x] = C["brz_hi"]
            elif d == 17:
                a[y, x] = C["brz_spec"]
            elif d >= 38:
                a[y, x] = C["brz_dk"]
    a[15:17, 6:26] = C["brz_ink"]
    a[17, 6:26]    = C["brz_hi"]
    return a, e


def make_bronze_rune_cyan():
    """Forged antique bronze square rune clasp inlaid with a BLAZING CYAN-TEAL ARCANE GEM (Scythe mount, Staff bands, Hood crown)!"""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["brz_ink"], C["brz_dk"], C["brz_mid"], C["brz_hi"], C["brz_spec"], rivets=True, seed=57)
    a[6:26, 6:26] = C["brz_ink"]
    a[7:25, 7:25] = C["brz_dk"]
    a[8:24, 8:24] = C["cyan_dk"];  e[8:24, 8:24] = C["cyan_dk"]
    a[10:22, 10:22] = C["cyan_mid"]; e[10:22, 10:22] = C["cyan_mid"]
    a[12:20, 12:20] = C["cyan_hi"];  e[12:20, 12:20] = C["cyan_hi"]
    a[14:18, 14:18] = C["cyan_white"]; e[14:18, 14:18] = C["cyan_white"]
    for cx, cy in ((8, 8), (23, 8), (8, 23), (23, 23)):
        a[cy, cx] = C["brz_ink"]; e[cy, cx] = 0
    return a, e


def make_bronze_rune_violet():
    """Forged bronze shoulder clasp with subtle violet arcane square rune!"""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["brz_ink"], C["brz_dk"], C["brz_mid"], C["brz_hi"], C["brz_spec"], rivets=True, seed=61)
    a[7:25, 7:25] = C["brz_ink"]
    a[9:23, 9:23] = C["viol_dk"]; e[9:23, 9:23] = C["viol_dk"]
    a[11:21, 11:21] = C["viol_mid"]; e[11:21, 11:21] = C["viol_mid"]
    a[13:19, 13:19] = C["viol_hi"]; e[13:19, 13:19] = C["viol_hi"]
    return a, e


def make_bone_seg():
    """Weathered ancient Lich bone (ribs, fingers, shoulder horns, spine) with crisp 1px dark outline & fossil cracks!"""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["bone_ink"], C["bone_dk"], C["bone_mid"], C["bone_hi"], C["bone_spec"], rivets=False, seed=71)
    for y in range(2, 30):
        a[y, 3:6] = C["bone_hi"]
        a[y, 26:29] = C["bone_dk"]
    a[10, 2:30] = C["bone_dk"]; a[11, 2:30] = C["bone_hi"]
    a[21, 2:30] = C["bone_dk"]; a[22, 2:30] = C["bone_hi"]
    a[5:9, 15] = C["bone_ink"]; a[8:10, 16] = C["bone_dk"]
    return a, e


def make_soul_crystal_purple():
    """BLAZING FACETED AMETHYST-VIOLET SOUL CRYSTAL (for the floating chest Soul Heart)!"""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    for y in range(32):
        for x in range(32):
            d = (abs(x - 15.5) / 14.0) + (abs(y - 15.5) / 15.5)
            if d < 0.24:
                col = C["viol_white"]; ec = C["viol_white"]
            elif d < 0.50:
                col = C["viol_hi"];    ec = C["viol_hi"]
            elif d < 0.84:
                col = C["viol_mid"];   ec = C["viol_mid"]
            else:
                col = C["viol_dk"];    ec = C["viol_dk"]
            a[y, x] = col
            e[y, x] = ec
    for i in range(4, 15):
        a[i, 15 - (i - 4) // 2] = C["viol_white"]
    a[0, :] = C["robe_ink"]; a[-1, :] = C["robe_ink"]; a[:, 0] = C["robe_ink"]; a[:, -1] = C["robe_ink"]
    return a, e


def make_void_core():
    """Deep dark purple-black void inside hood & ribcage cavity with subtle mystical violet aura!"""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    for y in range(32):
        for x in range(32):
            d = math.hypot(x - 15.5, y - 15.5) / 15.5
            if d < 0.35:
                a[y, x] = C["viol_dk"]; e[y, x] = C["viol_dk"] // 2
            elif d < 0.65:
                a[y, x] = C["robe_ink"]
            else:
                a[y, x] = C["ink"]
    return a, e


def make_staff_dark():
    """Weathered dark ironwood/obsidian Scythe Staff grain with subtle vertical fluting!"""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["ink"], C["staff_dk"], C["staff_mid"], C["staff_hi"], None, seed=83)
    for x in (6, 14, 22):
        a[2:30, x] = C["ink"]
        a[2:30, x+1] = C["staff_hi"]
    return a, e


def make_chain_bronze():
    """Heavy forged bronze chain link pixel texture!"""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    a[:, :] = C["brz_dk"]
    a[2:30, 4:28] = C["brz_mid"]
    a[2:30, 5:8]  = C["brz_hi"]
    a[8:24, 11:21] = C["ink"]
    a[0:2, :] = C["brz_ink"]; a[30:32, :] = C["brz_ink"]
    a[:, 0:3] = C["brz_ink"]; a[:, 29:32] = C["brz_ink"]
    return a, e


def make_skull_knee():
    """32x32 HAND-PIXELATED BONE SKULL KNEE-GUARD (for the twin skulls peeking through the front robe!)."""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["bone_ink"], C["bone_dk"], C["bone_mid"], C["bone_hi"], C["bone_spec"], seed=91)
    # Brow shadow & cheekbones
    a[9:11, 4:28] = C["bone_hi"]
    # Dark eye sockets with tiny spectral cyan glint!
    for ex in (6, 19):
        a[11:19, ex:ex+7] = C["ink"]
        a[12:18, ex+1:ex+6] = C["robe_ink"]
        a[14:16, ex+3:ex+5] = C["cyan_mid"]; e[14:16, ex+3:ex+5] = C["cyan_dk"]
    # Inverted triangle nasal cavity
    a[18:23, 14:18] = C["ink"]; a[17:19, 15:17] = C["ink"]
    # Skull teeth row along bottom
    a[24:30, 7:25] = C["bone_hi"]
    for tx in (10, 14, 18, 22):
        a[24:30, tx] = C["bone_ink"]
    a[24, 7:25] = C["bone_ink"]
    return a, e


def make_scale_dummy():
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["dummy_dk"], C["dummy_dk"], C["dummy_mid"], C["dummy_hi"], None)
    return a, e


# ==================================================================
# ROW 1-2: DEDICATED HERO FACE & SPECTRAL SCYTHE BLADE PIXEL-ART TILES!
# ==================================================================
def make_lich_skull_front():
    """64x64 ULTRA-CRISP HAND-PIXELATED UMBRA LICH SKULL FACE (Glowing Cyan Eyes + Nose + Grinning Upper Teeth!)."""
    w, h = 64, 64
    a = np.zeros((h, w, 3), dtype=np.uint8)
    e = np.zeros((h, w, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["bone_ink"], C["bone_dk"], C["bone_mid"], C["bone_hi"], C["bone_spec"], seed=99)

    # Chiseled forehead & heavy angry brow ridge
    a[6:18, 8:56] = C["bone_hi"]
    a[18:22, 6:58] = C["bone_spec"]
    a[22, 6:58] = C["bone_ink"]
    # Vertical forehead crack
    a[6:16, 31] = C["bone_ink"]; a[10:15, 32] = C["bone_dk"]

    # Deep dark angled eye sockets + BLAZING SPECTRAL CYAN-TEAL EYES!
    for sgn, ex0 in ((-1, 10), (1, 38)):
        a[22:38, ex0:ex0+16] = C["ink"]
        a[24:36, ex0+2:ex0+14] = C["robe_ink"]
        # Blazing cyan-teal eye fire!
        cx = ex0 + (9 if sgn < 0 else 7)
        a[26:34, cx-4:cx+4] = C["cyan_dk"];    e[26:34, cx-4:cx+4] = C["cyan_dk"]
        a[27:33, cx-3:cx+3] = C["cyan_mid"];   e[27:33, cx-3:cx+3] = C["cyan_mid"]
        a[28:32, cx-2:cx+2] = C["cyan_hi"];    e[28:32, cx-2:cx+2] = C["cyan_hi"]
        a[29:31, cx-1:cx+1] = C["cyan_white"]; e[29:31, cx-1:cx+1] = C["cyan_white"]

    # Sculpted cheekbones & hollow nasal cavity
    a[37:44, 6:18]  = C["bone_hi"]
    a[37:44, 46:58] = C["bone_hi"]
    a[36:47, 27:37] = C["ink"]
    a[33:37, 29:35] = C["ink"]
    a[38:46, 31:33] = C["bone_dk"]  # Nasal septum!

    # Upper skeleton grin / sharp teeth along bottom (y=48..62)
    a[47:62, 12:52] = C["bone_hi"]
    a[47, 12:52] = C["bone_ink"]
    for tx in range(16, 50, 6):
        a[48:62, tx] = C["bone_ink"]
        a[48:62, tx+1] = C["bone_spec"]
    a[58:63, 12:52] = C["ink"]
    return a, e


def make_scythe_blade_pixel_art():
    """256x128 (128x64 nearest-upscaled 2x!) ULTRA-CRISP SPECTRAL SCYTHE BLADE:
    Left (u=0) = Base at Scythe Mount (BLAZING CYAN-TEAL!) -> Mid (ELECTRIC BLUE-VIOLET) -> Right Tip (u=1, NEON MAGENTA-PURPLE!)
    Top (v=1, y=0) = Armored Dark Metal + Bronze Spine -> Bottom (v=0, y=63) = Blazing Crystal Razor Edge!
    """
    bw, bh = 128, 64
    a = np.zeros((bh, bw, 3), dtype=np.uint8)
    e = np.zeros((bh, bw, 3), dtype=np.uint8)

    def lerp_col(c0, c1, t):
        t = max(0.0, min(1.0, t))
        return np.clip(c0.astype(np.float32) * (1.0 - t) + c1.astype(np.float32) * t, 0, 255).astype(np.uint8)

    for y in range(bh):
        vf = y / float(bh - 1)  # 0 = top outer spine, 1 = bottom razor edge
        for x in range(bw):
            uf = x / float(bw - 1)  # 0 = base near mount (cyan!), 1 = tip (neon magenta-violet!)
            # Crisp 6-band stepped pixel-art spectral gradient along blade length!
            if uf < 0.34:
                base = lerp_col(C["cyan_hi"], C["cyan_mid"], uf / 0.34)
            elif uf < 0.58:
                base = lerp_col(C["cyan_mid"], C["blue_spec"], (uf - 0.34) / 0.24)
            elif uf < 0.80:
                base = lerp_col(C["blue_spec"], C["viol_mid"], (uf - 0.58) / 0.22)
            else:
                base = lerp_col(C["viol_mid"], C["robe_mag"], (uf - 0.80) / 0.20)

            # Crystal diagonal facet bands & dithered pixel energy!
            hv = (rng_hash(x, y, 105) % 100) / 100.0
            facet = math.sin((uf * 9.0 + vf * 2.5) * math.pi)
            if vf < 0.18:
                # Armored dark metallic & weathered bronze top spine!
                if y <= 1:
                    a[y, x] = C["ink"]
                elif vf < 0.10:
                    a[y, x] = C["brz_mid"] if ((x // 8) % 2 == 0) else C["staff_hi"]
                else:
                    a[y, x] = C["ink"] if (y == 10) else C["staff_dk"]
            elif vf < 0.34:
                # Deep shaded crystal bevel right under spine
                col = (base.astype(np.float32) * 0.52).astype(np.uint8)
                a[y, x] = col
                e[y, x] = (col.astype(np.float32) * 0.65).astype(np.uint8)
            elif vf < 0.78:
                # Mid glowing faceted spectral crystal blade!
                boost = 1.15 if (facet > 0.25) else 0.86
                col = np.clip(base.astype(np.float32) * boost, 0, 255).astype(np.uint8)
                if hv > 0.90:
                    col = lerp_col(col, C["cyan_white"] if uf < 0.5 else C["viol_white"], 0.45)
                a[y, x] = col
                e[y, x] = col
            else:
                # RAZOR WHITE-HOT BLAZING CUTTING EDGE!
                hot_col = C["cyan_white"] if uf < 0.45 else (C["viol_white"] if uf > 0.72 else C["cyan_hi"])
                col = lerp_col(base, hot_col, 0.55 if vf < 0.90 else 0.88)
                a[y, x] = col
                e[y, x] = col

    # Crisp dark bevel notch ticks along top armor spine!
    for x in range(6, bw - 6, 12):
        a[2:9, x] = C["ink"]
        a[2:8, x+1] = C["brz_hi"]

    a2 = np.repeat(np.repeat(a, 2, axis=0), 2, axis=1)
    e2 = np.repeat(np.repeat(e, 2, axis=0), 2, axis=1)
    return a2, e2


def make_scythe_spur_pixel_art():
    """128x128 (64x64 upscaled 2x!) VIOLET-TO-MAGENTA REAR SPECTRAL SCYTHE SPUR BLADE!"""
    S = 64
    a = np.zeros((S, S, 3), dtype=np.uint8)
    e = np.zeros((S, S, 3), dtype=np.uint8)
    for y in range(S):
        vf = y / float(S - 1)
        for x in range(S):
            uf = x / float(S - 1)
            if vf < 0.16:
                a[y, x] = C["brz_mid"] if y > 1 else C["ink"]
            elif vf < 0.40:
                a[y, x] = C["viol_dk"]; e[y, x] = C["viol_dk"]
            elif vf < 0.80:
                a[y, x] = C["viol_mid"] if (uf < 0.55) else C["robe_mag"]
                e[y, x] = a[y, x]
            else:
                a[y, x] = C["viol_hi"] if vf < 0.90 else C["viol_white"]
                e[y, x] = a[y, x]
    a2 = np.repeat(np.repeat(a, 2, axis=0), 2, axis=1)
    e2 = np.repeat(np.repeat(e, 2, axis=0), 2, axis=1)
    return a2, e2


def main():
    row0_makers = [
        ("robe_dark",           make_robe_dark),
        ("robe_mid",            make_robe_mid),
        ("robe_tatter_violet",  make_robe_tatter_violet),
        ("robe_hood_trim",      make_robe_hood_trim),
        ("rune_stole_cyan",     make_rune_stole_cyan),
        ("bronze_trim",         make_bronze_trim),
        ("bronze_rune_cyan",    make_bronze_rune_cyan),
        ("bronze_rune_violet",  make_bronze_rune_violet),
        ("bone_seg",            make_bone_seg),
        ("soul_crystal_purple", make_soul_crystal_purple),
        ("void_core",           make_void_core),
        ("staff_dark",          make_staff_dark),
        ("chain_bronze",        make_chain_bronze),
        ("skull_knee",          make_skull_knee),
        ("scale_dummy",         make_scale_dummy),
        ("robe_back_stole",     make_rune_stole_cyan),
    ]
    for i, (name, fn) in enumerate(row0_makers):
        a, e = fn()
        register(name, i * 32, 0, 32, 32, a, e)

    a, e = make_lich_skull_front(); register("lich_skull_front", 0, 32, 64, 64, a, e)
    a, e = make_scythe_blade_pixel_art(); register("scythe_blade", 0, 128, 256, 128, a, e)
    a, e = make_scythe_spur_pixel_art();  register("scythe_spur", 256, 128, 128, 128, a, e)

    alb_p = os.path.join(TEX_DIR, "umbra_lich_albedo.png")
    emi_p = os.path.join(TEX_DIR, "umbra_lich_emit.png")
    reg_p = os.path.join(TEX_DIR, "atlas_regions.json")

    Image.fromarray(alb).save(alb_p)
    Image.fromarray(emi).save(emi_p)
    with open(reg_p, "w", encoding="utf-8") as f:
        json.dump(REGIONS, f, indent=2)

    print(f"UMBRA LICH PIXEL ATLAS GENERATED: {len(REGIONS)} tiles -> {alb_p}")


if __name__ == "__main__":
    main()
