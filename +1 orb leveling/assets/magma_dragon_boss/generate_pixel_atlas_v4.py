"""
Hand-Crafted Procedural Pixel-Art Texture Atlas Generator — Magma Dragon Boss V4 Iter 2
Style: +1 Loot to Forge (Blockbench Cuboids + Crisp Nearest-Neighbor Pixel Art + Emissive Lava Cracks!)

Upgrades in Iter 2:
  - ZERO repeating "X" stamps! Clean chiseled basalt masonry (`basalt_plate`) + 2 subtle asymmetric thin volcanic
    fissure variants (`basalt_vein_a`, `basalt_vein_b`) with delicate 1px embers.
  - Real overlapping pointed/beveled pixel-art crimson DRAGON ARMOR SCALES (`crimson_scale`, `crimson_cracked`) —
    ZERO flat brick-wall grid!
  - Real hammered forged dark-bronze metal armor (`bronze_trim`, `bronze_rune`) with metallic diagonal shine & rivets
    — ZERO wooden plank look!
  - Cleaner fierce predatory dragon face (`head_side`, `head_top`, `head_front`) with razor-sharp glowing dragon eye,
    smoking nostrils, dark socket & zero competing cheek squiggle.
  - Richer high-contrast fiery red-orange-gold pixel-art crystal facets (`magma_crystal`) so Heart & Tail Mace pop!
"""
import os
import json
import math
import numpy as np
from PIL import Image

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\magma_dragon_boss"
TEX_DIR = os.path.join(OUT_DIR, "textures_v4")
os.makedirs(TEX_DIR, exist_ok=True)

W, H = 512, 512
alb = np.zeros((H, W, 3), dtype=np.uint8)
emi = np.zeros((H, W, 3), dtype=np.uint8)
REGIONS = {}


def hex_rgb(s):
    s = s.lstrip("#")
    return np.array([int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)], dtype=np.uint8)


C = {
    "ink":          hex_rgb("#140F14"),  # Crisp 1px pixel-art border outline
    "bas_dk":       hex_rgb("#241D24"),  # Deep obsidian basalt shadow
    "bas_mid":      hex_rgb("#3A313A"),  # Core volcanic basalt
    "bas_hi":       hex_rgb("#584B57"),  # Chiseled bevel top-left highlight
    "bas_spec":     hex_rgb("#746574"),  # Sharp corner glint
    "crim_ink":     hex_rgb("#320A0E"),  # Crimson dark outline
    "crim_dk":      hex_rgb("#661619"),  # Shaded blood-crimson scale
    "crim_mid":     hex_rgb("#9E2924"),  # Core vivid crimson armor
    "crim_hi":      hex_rgb("#C8402C"),  # Sunlit crimson bevel highlight
    "crim_spec":    hex_rgb("#E4603C"),  # Top pixel catchlight
    "brz_ink":      hex_rgb("#2A160B"),  # Dark iron-bronze outline
    "brz_dk":       hex_rgb("#6E3E1E"),  # Hammered dark bronze shadow
    "brz_mid":      hex_rgb("#AE6D38"),  # Forged metallic bronze base
    "brz_hi":       hex_rgb("#DC9B5A"),  # Metallic specular bronze
    "brz_spec":     hex_rgb("#FCE0A6"),  # Bright metal corner glint
    "bone_ink":     hex_rgb("#483020"),  # Bone outline
    "bone_dk":      hex_rgb("#966B4A"),  # Shaded weathered bone
    "bone_mid":     hex_rgb("#D0A276"),  # Warm bone base
    "bone_hi":      hex_rgb("#ECCFA8"),  # Sunlit bone highlight
    "bone_spec":    hex_rgb("#FAF0DC"),  # Crisp ivory glint
    "ivory_dk":     hex_rgb("#B8A488"),
    "ivory_mid":    hex_rgb("#EDE0C4"),
    "ivory_hi":     hex_rgb("#FFF9EE"),
    "claw_dk":      hex_rgb("#221A20"),
    "claw_mid":     hex_rgb("#463A44"),
    "claw_hi":      hex_rgb("#6E5F6C"),
    "claw_spec":    hex_rgb("#907E8E"),
    "lava_halo":    hex_rgb("#6C1404"),  # Heated charred rock rim
    "lava_deep":    hex_rgb("#C42406"),  # Deep molten lava red
    "lava_mid":     hex_rgb("#FA5C08"),  # Blazing orange magma
    "lava_hot":     hex_rgb("#FFC824"),  # Hot golden-yellow core
    "lava_white":   hex_rgb("#FFF49C"),  # White-hot center pixel
    "ember_dk":     hex_rgb("#88240A"),
    "ember_mid":    hex_rgb("#D85412"),
    "ember_hi":     hex_rgb("#FF8E20"),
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


def draw_frame_bevel(a, ink, dk, mid, hi, spec=None, rivets=False, inset=0, seed=13):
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


def draw_pixel_crack(a, e, pts, core_hot=True, glow_halo=True, thick=1, dim_factor=1.0):
    h, w, _ = a.shape
    pix = []
    for k in range(len(pts) - 1):
        x0, y0 = pts[k]
        x1, y1 = pts[k + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            px = int(round(x0 + (x1 - x0) * s / steps))
            py = int(round(y0 + (y1 - y0) * s / steps))
            pix.append((px, py))

    def sc(col, f):
        return np.clip(col.astype(np.float32) * f, 0, 255).astype(np.uint8)

    if glow_halo:
        for px, py in pix:
            for dy in range(-thick - 1, thick + 2):
                for dx in range(-thick - 1, thick + 2):
                    nx, ny = px + dx, py + dy
                    if 1 <= nx < w - 1 and 1 <= ny < h - 1:
                        dist = abs(dx) + abs(dy)
                        if dist == thick + 1:
                            a[ny, nx] = C["lava_halo"]
                            e[ny, nx] = np.maximum(e[ny, nx], sc(C["lava_deep"], 0.25 * dim_factor))
                        elif dist <= thick:
                            a[ny, nx] = C["lava_deep"]
                            e[ny, nx] = np.maximum(e[ny, nx], sc(C["lava_deep"], 0.75 * dim_factor))
    for idx, (px, py) in enumerate(pix):
        if 1 <= px < w - 1 and 1 <= py < h - 1:
            a[py, px] = C["lava_mid"]
            e[py, px] = sc(C["lava_mid"], dim_factor)
            if core_hot and (idx % 3 == 1):
                a[py, px] = C["lava_hot"]
                e[py, px] = sc(C["lava_hot"], dim_factor)
    if core_hot:
        for px, py in pts[1:-1]:
            if 1 <= px < w - 1 and 1 <= py < h - 1:
                a[py, px] = C["lava_white"]
                e[py, px] = sc(C["lava_hot"], dim_factor)


# ==================================================================
# ROW 0: 16 CORE 32x32 BLOCKBENCH PIXEL-ART TILES
# ==================================================================
def make_basalt_plate():
    """Clean chiseled dark volcanic basalt armor block — ZERO lava X's!"""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["ink"], C["bas_dk"], C["bas_mid"], C["bas_hi"], C["bas_spec"], rivets=True, seed=13)
    # Beveled inner armor panel + subtle chiseled diagonal metallic glint
    a[5:27, 5:27] = C["bas_mid"]
    a[5, 5:27] = C["bas_dk"]; a[26, 5:27] = C["bas_hi"]
    a[5:27, 5] = C["bas_dk"]; a[5:27, 26] = C["bas_hi"]
    # Subtle chipped volcanic stone hairline dark cracks (non-emissive!)
    for (x, y) in ((8, 12), (9, 13), (10, 13), (11, 14), (20, 19), (21, 20), (22, 21), (22, 22)):
        a[y, x] = C["ink"]
        a[y-1, x] = C["bas_hi"]
    return a, e


def make_basalt_vein_a():
    """Subtle asymmetric 1px ember seam tucked near bottom-left corner of dark basalt armor (NO giant X!)."""
    a, e = make_basalt_plate()
    draw_pixel_crack(a, e, [(2, 22), (8, 24), (14, 21), (21, 25), (27, 28)], core_hot=False, glow_halo=True, thick=0, dim_factor=0.72)
    draw_pixel_crack(a, e, [(14, 21), (16, 15)], core_hot=False, glow_halo=False, thick=0, dim_factor=0.65)
    return a, e


def make_basalt_vein_b():
    """Second subtle asymmetric volcanic crevice hugging upper edge (organic variety, zero X!)."""
    a, e = make_basalt_plate()
    draw_pixel_crack(a, e, [(4, 8), (11, 6), (18, 10), (26, 9)], core_hot=False, glow_halo=True, thick=0, dim_factor=0.68)
    return a, e


def make_basalt_joint_lava():
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    for y in range(32):
        for x in range(32):
            d = max(abs(x - 15.5) / 14.5, abs(y - 15.5) / 14.5)
            d += ((rng_hash(x, y, 7) % 100) / 100.0 - 0.5) * 0.16
            if d > 0.86:
                a[y, x] = C["bas_dk"]
            elif d > 0.68:
                a[y, x] = C["lava_halo"]; e[y, x] = C["lava_deep"] // 2
            elif d > 0.46:
                a[y, x] = C["lava_deep"]; e[y, x] = C["lava_deep"]
            elif d > 0.24:
                a[y, x] = C["lava_mid"];  e[y, x] = C["lava_mid"]
            else:
                a[y, x] = C["lava_hot"];  e[y, x] = C["lava_hot"]
    a[0, :] = C["ink"]; a[-1, :] = C["ink"]; a[:, 0] = C["ink"]; a[:, -1] = C["ink"]
    return a, e


def make_crimson_scale():
    """TRUE OVERLAPPING POINTED V-SHAPED DRAGON ARMOR SCALES (NO flat brick wall!)"""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    a[:, :] = C["crim_dk"]
    # Overlapping pointed dragon scale shields (V-bottom dragon scales with top ridge highlight & dark overlap shadow!)
    for row in range(-1, 4):
        y0 = row * 9
        off = 5 if (row % 2 == 1) else 0
        for col in range(-1, 4):
            x0 = col * 10 + off
            for dy in range(11):
                for dx in range(10):
                    px, py = x0 + dx, y0 + dy
                    if not (0 <= px < 32 and 0 <= py < 32):
                        continue
                    # Pointed shield bottom profile: widest at top, V-point at dy=9..10 center dx=4..5
                    cx = abs(dx - 4.5)
                    max_y = 10.2 - cx * 1.15
                    if dy > max_y:
                        continue
                    if dy >= max_y - 1.15:
                        a[py, px] = C["crim_ink"]
                    elif dy >= max_y - 2.2:
                        a[py, px] = C["crim_dk"]
                    elif dy <= 1.5 and cx < 3.5:
                        a[py, px] = C["crim_hi"]
                        if dy == 1 and cx < 1.5:
                            a[py, px] = C["crim_spec"]
                    elif cx < 1.2 and dy < 6:
                        a[py, px] = C["crim_hi"]  # Central raised dragon scale keel!
                    else:
                        a[py, px] = C["crim_mid"]
    # Clean dark outer armor frame
    a[0, :] = C["crim_ink"]; a[-1, :] = C["crim_ink"]; a[:, 0] = C["crim_ink"]; a[:, -1] = C["crim_ink"]
    return a, e


def make_crimson_cracked():
    """Crimson overlapping dragon scales with a delicate thin fiery ember seam peeking beneath one scale row!"""
    a, e = make_crimson_scale()
    draw_pixel_crack(a, e, [(4, 18), (11, 22), (18, 19), (26, 23)], core_hot=False, glow_halo=True, thick=0, dim_factor=0.78)
    return a, e


def make_bronze_rune():
    """Iconic forged dark-bronze square rune buckle with glowing orange-gold rune core!"""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["brz_ink"], C["brz_dk"], C["brz_mid"], C["brz_hi"], C["brz_spec"], rivets=True, seed=21)
    # Recessed dark iron bezel + blazing square-diamond rune core!
    a[6:26, 6:26] = C["brz_ink"]
    a[7:25, 7:25] = C["brz_dk"]
    a[8:24, 8:24] = C["lava_deep"]; e[8:24, 8:24] = C["lava_deep"]
    a[10:22, 10:22] = C["lava_mid"]; e[10:22, 10:22] = C["lava_mid"]
    a[12:20, 12:20] = C["lava_hot"]; e[12:20, 12:20] = C["lava_hot"]
    a[14:18, 14:18] = C["lava_white"]; e[14:18, 14:18] = C["lava_white"]
    for cx, cy in ((8, 8), (23, 8), (8, 23), (23, 23)):
        a[cy, cx] = C["brz_ink"]; e[cy, cx] = 0
    return a, e


def make_bronze_trim():
    """REAL FORGED HAMMERED DARK-BRONZE METAL ARMOR PLATE (metallic diagonal sheen + dark iron border + rivets — ZERO wood plank look!)."""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["brz_ink"], C["brz_dk"], C["brz_mid"], C["brz_hi"], C["brz_spec"], rivets=True, inset=4, seed=29)
    # Crisp forged metallic inner plate with diagonal specular sheen streak!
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
    # Central dark forged steel bolt trim
    a[15:17, 6:26] = C["brz_ink"]
    a[17, 6:26]    = C["brz_hi"]
    return a, e


def make_bone_seg():
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["bone_ink"], C["bone_dk"], C["bone_mid"], C["bone_hi"], C["bone_spec"], rivets=False, seed=31)
    for y in range(2, 30):
        a[y, 3:6] = C["bone_hi"]
        a[y, 26:29] = C["bone_dk"]
    a[10, 2:30] = C["bone_dk"]; a[11, 2:30] = C["bone_hi"]
    a[21, 2:30] = C["bone_dk"]; a[22, 2:30] = C["bone_hi"]
    a[5:9, 15] = C["bone_ink"]; a[8:10, 16] = C["bone_dk"]
    return a, e


def make_ivory_fang():
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    for y in range(32):
        col = C["ivory_dk"] if y < 6 else (C["ivory_mid"] if y < 22 else C["ivory_hi"])
        a[y, :] = col
    a[:, 0] = C["bone_ink"]; a[:, -1] = C["bone_ink"]; a[0, :] = C["bone_ink"]; a[-1, :] = C["ivory_hi"]
    a[6:28, 3:7] = C["ivory_hi"]
    a[2:24, 26:30] = C["ivory_dk"]
    return a, e


def make_obsidian_claw():
    """Sleek chiseled dark obsidian talon / stag-antler tile (clean dark ridge + bright specular bevel, NO glowing orange ticks!)."""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["ink"], C["claw_dk"], C["claw_mid"], C["claw_hi"], C["claw_spec"], rivets=False, seed=41)
    for y in range(2, 30):
        a[y, 12:15] = C["claw_hi"]
        a[y, 15:17] = C["claw_spec"] if (y % 5 != 0) else C["claw_hi"]
        a[y, 17:22] = C["claw_dk"]
    # Subtle horizontal horn growth ridges
    for ry in (8, 16, 24):
        a[ry, 2:30] = C["ink"]
        a[ry+1, 2:30] = C["claw_hi"]
    return a, e


def make_magma_crystal():
    """Rich high-contrast fiery red-orange-gold pixel-art crystal facet (prevents yellow washout!)."""
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    for y in range(32):
        for x in range(32):
            d = (abs(x - 15.5) / 14.0) + (abs(y - 15.5) / 15.5)
            if d < 0.22:
                col = C["lava_white"]; ec = C["lava_hot"]
            elif d < 0.48:
                col = C["lava_hot"];   ec = C["lava_hot"]
            elif d < 0.80:
                col = C["lava_mid"];   ec = C["lava_mid"]
            elif d < 1.10:
                col = C["lava_deep"];  ec = C["lava_deep"]
            else:
                col = C["lava_halo"];  ec = C["lava_halo"]
            a[y, x] = col
            e[y, x] = ec
    # Crisp dark volcanic rim & bright facet edge glint
    for i in range(4, 15):
        a[i, 15 - (i - 4) // 2] = C["lava_white"]
    a[0, :] = C["lava_halo"]; a[-1, :] = C["lava_halo"]; a[:, 0] = C["lava_halo"]; a[:, -1] = C["lava_halo"]
    return a, e


def make_belly_ember():
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    for row in range(4):
        y0 = row * 8
        a[y0, :] = C["ink"]
        a[y0+1, :] = C["ember_hi"]; e[y0+1, :] = C["ember_hi"] // 2
        a[y0+2:y0+5, :] = C["ember_mid"]; e[y0+2:y0+5, :] = C["ember_mid"] // 2
        a[y0+5:y0+7, :] = C["ember_dk"]; e[y0+5:y0+7, :] = C["ember_dk"] // 3
        a[y0+7, :] = C["ink"]
        a[y0+2:y0+5, 11:21] = C["lava_hot"]; e[y0+2:y0+5, 11:21] = C["lava_mid"]
    a[:, 0] = C["ink"]; a[:, -1] = C["ink"]
    return a, e


def make_basalt_dark():
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["ink"], C["ink"], C["bas_dk"], C["bas_mid"], None, rivets=False)
    return a, e


def make_jaw_side():
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["bone_ink"], C["bone_dk"], C["bone_mid"], C["bone_hi"], C["bone_spec"])
    a[1:4, 1:31] = C["lava_deep"]; e[1:4, 1:31] = C["lava_deep"]
    a[2, 3:29] = C["lava_mid"];    e[2, 3:29] = C["lava_mid"]
    a[4, 1:31] = C["bone_ink"]
    for x in (8, 16, 24):
        a[5:30, x] = C["bone_dk"]
        a[5:30, x+1] = C["bone_hi"]
    return a, e


def make_scale_dummy():
    a = np.zeros((32, 32, 3), dtype=np.uint8)
    e = np.zeros((32, 32, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["dummy_dk"], C["dummy_dk"], C["dummy_mid"], C["dummy_hi"], None)
    return a, e


# ==================================================================
# ROW 1-2: DEDICATED HERO PIXEL-ART FACES (DRAGON SKULL, FOREARM, CHEST, THROAT!)
# ==================================================================
def make_head_side():
    """64x48 CUSTOM HAND-PIXELATED DRAGON HEAD SIDE — ULTRA-CLEAN & PREDATORY!"""
    w, h = 64, 48
    a = np.zeros((h, w, 3), dtype=np.uint8)
    e = np.zeros((h, w, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["ink"], C["bas_dk"], C["bas_mid"], C["bas_hi"], None)

    # Top angled crimson skull armor scales
    for y in range(2, 16):
        for x in range(14, 62):
            if y < 13 or (x > 26 and y < 16):
                a[y, x] = C["crim_mid"] if (y > 4) else C["crim_hi"]
                if (x + y) % 9 == 0:
                    a[y, x] = C["crim_dk"]
    # Fierce dark-outlined crimson brow slanting sharply DOWN toward the snout (left)!
    for x in range(8, 48):
        by = 11 + max(0, (36 - x) // 4)
        a[by-2:by+2, x] = C["crim_hi"]
        a[by+2, x] = C["ink"]

    # Deep dark obsidian eye socket shifted cleanly toward front corner (x=8..36) so ONE SINGLE EYE wraps cleanly to front!
    a[15:29, 6:36] = C["ink"]
    a[16:28, 7:35] = C["bas_dk"]

    # ONE SINGLE BLAZING PREDATORY SLANTED PIXEL-ART FIERY DRAGON EYE!
    eye_pts = [
        (8, 23), (9, 23), (10, 22), (11, 22), (12, 21), (13, 21), (14, 20), (15, 20),
        (16, 19), (17, 19), (18, 18), (19, 18), (20, 17), (21, 17), (22, 17), (23, 17), (24, 17),
    ]
    for ex, ey in eye_pts:
        a[ey-1:ey+4, ex] = C["lava_deep"]; e[ey-1:ey+4, ex] = C["lava_deep"]
        a[ey:ey+3, ex]   = C["lava_mid"];  e[ey:ey+3, ex]   = C["lava_mid"]
    a[19:23, 13:20] = C["lava_hot"];   e[19:23, 13:20] = C["lava_hot"]
    a[20:22, 14:19] = C["lava_white"]; e[20:22, 14:19] = C["lava_white"]
    a[19:23, 15]    = C["lava_deep"];  e[19:23, 15]    = C["lava_mid"]

    # Chiseled dark basalt cheek/jaw plates (NO competing neon squiggle under eye!)
    a[31, 2:62] = C["ink"]
    a[32, 2:62] = C["bas_hi"]
    for x in range(8, 58, 10):
        a[32:44, x] = C["ink"]
        a[32:44, x+1] = C["bas_hi"]
    # Crimson armored jaw-hinge shield plate behind eye
    a[32:43, 44:61] = C["crim_dk"]
    a[33:41, 46:59] = C["crim_mid"]
    a[33, 46:59]    = C["crim_hi"]
    a[44:48, :]     = C["ink"]
    return a, e


def make_head_top():
    w, h = 48, 64
    a = np.zeros((h, w, 3), dtype=np.uint8)
    e = np.zeros((h, w, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["ink"], C["bas_dk"], C["bas_mid"], C["bas_hi"], None)
    a[22:61, 3:45] = C["crim_mid"]
    for y in range(22, 60, 8):
        a[y, 3:45] = C["crim_ink"]
        a[y+1, 3:45] = C["crim_hi"]
    for nx in (8, 34):
        a[6:13, nx:nx+6] = C["ink"]
        a[7:12, nx+1:nx+5] = C["bas_dk"]
        a[9:11, nx+2:nx+4] = C["lava_deep"]; e[9:11, nx+2:nx+4] = C["lava_deep"]
    for y in range(10, 54):
        a[y, 22:26] = C["lava_halo"]
        a[y, 23:25] = C["lava_mid"]; e[y, 23:25] = C["lava_mid"]
        if y % 4 == 0:
            a[y, 23:25] = C["lava_hot"]; e[y, 23:25] = C["lava_hot"]
    return a, e


def make_head_front():
    w, h = 48, 48
    a = np.zeros((h, w, 3), dtype=np.uint8)
    e = np.zeros((h, w, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["ink"], C["bas_dk"], C["bas_mid"], C["bas_hi"], C["bas_spec"])
    a[2:12, 2:46] = C["crim_mid"]
    a[2:5, 4:44]  = C["crim_hi"]
    a[12, 2:46]   = C["ink"]
    for nx in (8, 30):
        a[18:30, nx:nx+10] = C["ink"]
        a[20:28, nx+2:nx+8] = C["bas_dk"]
        a[23:27, nx+3:nx+7] = C["lava_deep"]; e[23:27, nx+3:nx+7] = C["lava_deep"]
        a[24:26, nx+4:nx+6] = C["lava_mid"];  e[24:26, nx+4:nx+6] = C["lava_mid"]
    a[4:16, 22:26] = C["lava_mid"]; e[4:16, 22:26] = C["lava_mid"]
    a[6:13, 23:25] = C["lava_hot"]; e[6:13, 23:25] = C["lava_hot"]
    a[40:47, 1:47] = C["ink"]
    return a, e


def make_forearm_front():
    """48x64 LAYERED CRIMSON CHEVRON GAUNTLET with crisp tapered volcanic magma fissure down the center!"""
    w, h = 48, 64
    a = np.zeros((h, w, 3), dtype=np.uint8)
    e = np.zeros((h, w, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["crim_ink"], C["crim_dk"], C["crim_mid"], C["crim_hi"], None)
    # 5 bold V-chevron layered crimson gauntlet armor plates!
    for row in range(5):
        y0 = 4 + row * 11
        for x in range(2, 46):
            vy = y0 + abs(x - 24) // 4
            if vy < 60:
                a[vy, x] = C["crim_ink"]
                if vy + 1 < 61:
                    a[vy+1, x] = C["crim_hi"]
                if vy - 1 >= 2:
                    a[vy-1, x] = C["crim_dk"]
    # Chiseled dark basalt side armor trim
    a[2:62, 1:7]   = C["bas_mid"]; a[2:62, 7]  = C["ink"]
    a[2:62, 41:47] = C["bas_mid"]; a[2:62, 40] = C["ink"]
    # Clean organic molten fissure tapering downward toward wrist!
    draw_pixel_crack(a, e, [(24, 12), (22, 22), (25, 33), (23, 45), (24, 59)], core_hot=True, glow_halo=True, thick=1, dim_factor=0.95)
    return a, e


def make_chest_plate():
    """64x64 CLEAN DARK VOLCANIC CHEST ARMOR with focused recessed fiery heart cavity ONLY behind the 3D crystal heart!"""
    w, h = 64, 64
    a = np.zeros((h, w, 3), dtype=np.uint8)
    e = np.zeros((h, w, 3), dtype=np.uint8)
    draw_frame_bevel(a, C["ink"], C["bas_dk"], C["bas_mid"], C["bas_hi"], None)
    for y in range(10, 60, 12):
        a[y, 2:62] = C["ink"]
        a[y+1, 2:62] = C["bas_hi"]
    # Tight focused diamond lava cavity right behind the 3D Magma Heart!
    for y in range(64):
        for x in range(64):
            d = (abs(x - 31.5) / 14.0) + (abs(y - 28.0) / 18.0)
            if d < 0.45:
                a[y, x] = C["lava_hot"];  e[y, x] = C["lava_hot"]
            elif d < 0.78:
                a[y, x] = C["lava_mid"];  e[y, x] = C["lava_mid"]
            elif d < 1.05:
                a[y, x] = C["lava_deep"]; e[y, x] = C["lava_deep"]
            elif d < 1.22:
                a[y, x] = C["lava_halo"]; e[y, x] = C["lava_deep"] // 3
    return a, e


def make_throat_scales():
    w, h = 48, 64
    a = np.zeros((h, w, 3), dtype=np.uint8)
    e = np.zeros((h, w, 3), dtype=np.uint8)
    a[:, :] = C["bas_dk"]
    for row in range(6):
        y0 = 2 + row * 10
        a[y0:y0+8, 4:44] = C["brz_mid"]
        a[y0+1:y0+6, 10:38] = C["bone_mid"]
        a[y0+1, 10:38] = C["bone_hi"]
        a[y0+6:y0+8, 6:42] = C["brz_dk"]
        a[y0, 4:44] = C["ink"]; a[y0+8, 4:44] = C["ink"]
        a[y0+8:y0+10, 21:27] = C["lava_deep"]; e[y0+8:y0+10, 21:27] = C["lava_deep"]
        a[y0+9, 22:26]       = C["lava_mid"];  e[y0+9, 22:26]       = C["lava_mid"]
    a[:, 0:3] = C["crim_dk"]; a[:, 45:48] = C["crim_dk"]
    a[:, 3] = C["ink"]; a[:, 44] = C["ink"]
    return a, e


# ==================================================================
# ROW 4-9: TWO HUGE 128x128 -> 256x256 PIXEL-ART WING MEMBRANE BAYS!
# ==================================================================
def make_wing_bay_pixel_art(variant=1):
    S = 128
    a = np.zeros((S, S, 3), dtype=np.uint8)
    e = np.zeros((S, S, 3), dtype=np.uint8)

    for y in range(S):
        vf = y / float(S - 1)
        for x in range(S):
            uf = x / float(S - 1)
            edge_dist = min(uf, 1.0 - uf, vf * 1.4)
            fold = math.sin(uf * math.pi * 6.0 + vf * 1.8) * 0.14
            hv = (rng_hash(x, y, 50 + variant) % 100) / 100.0
            val = edge_dist * 1.8 + vf * 0.55 + fold + (hv - 0.5) * 0.22
            if edge_dist < 0.045:
                a[y, x] = C["crim_ink"]
            elif val < 0.44:
                a[y, x] = C["crim_dk"]
            elif val < 0.88:
                a[y, x] = C["crim_mid"]
            elif val < 1.22:
                a[y, x] = C["crim_hi"]
            else:
                a[y, x] = C["crim_spec"] if (hv > 0.58) else C["crim_hi"]

    if variant == 1:
        veins = [
            ([(4, 84), (22, 76), (40, 82), (58, 70), (78, 78), (96, 68), (114, 74), (124, 70)], True, 1),
            ([(16, 46), (38, 52), (58, 44), (80, 50), (102, 42), (118, 48)], True, 1),
            ([(58, 70), (58, 44)], True, 1),
            ([(40, 82), (34, 102), (42, 118)], False, 1),
            ([(78, 78), (84, 98), (78, 116)], False, 1),
            ([(96, 68), (102, 42)], False, 1),
        ]
    else:
        veins = [
            ([(4, 78), (26, 86), (48, 72), (68, 82), (90, 70), (108, 80), (124, 74)], True, 1),
            ([(14, 48), (36, 40), (60, 48), (86, 38), (108, 46), (120, 42)], True, 1),
            ([(48, 72), (60, 48)], True, 1),
            ([(90, 70), (86, 38)], False, 1),
            ([(26, 86), (20, 108)], False, 1),
            ([(68, 82), (64, 106), (72, 118)], False, 1),
        ]

    for pts, hot, th in veins:
        draw_pixel_crack(a, e, pts, core_hot=hot, glow_halo=True, thick=th, dim_factor=0.92)

    for idx in range(68):
        ex = 8 + (rng_hash(idx, 11, variant * 17) % 112)
        ey = 24 + (rng_hash(idx, 29, variant * 31) % 94)
        if ey < 56 and (idx % 3 != 0):
            continue
        is_hot = (idx % 4 == 0)
        a[ey, ex] = C["lava_hot"] if is_hot else C["lava_mid"]
        e[ey, ex] = C["lava_hot"] if is_hot else C["lava_mid"]
        if is_hot and ex + 1 < S - 2 and ey + 1 < S - 2:
            a[ey, ex+1] = C["lava_deep"]; e[ey, ex+1] = C["lava_deep"]
            a[ey+1, ex] = C["lava_deep"]; e[ey+1, ex] = C["lava_deep"]

    a2 = np.repeat(np.repeat(a, 2, axis=0), 2, axis=1)
    e2 = np.repeat(np.repeat(e, 2, axis=0), 2, axis=1)
    return a2, e2


def main():
    row0_makers = [
        ("basalt_plate",      make_basalt_plate),
        ("basalt_vein_a",     make_basalt_vein_a),
        ("basalt_joint_lava", make_basalt_joint_lava),
        ("crimson_scale",     make_crimson_scale),
        ("crimson_cracked",   make_crimson_cracked),
        ("bronze_rune",       make_bronze_rune),
        ("bronze_trim",       make_bronze_trim),
        ("bone_seg",          make_bone_seg),
        ("ivory_fang",        make_ivory_fang),
        ("obsidian_claw",     make_obsidian_claw),
        ("magma_crystal",     make_magma_crystal),
        ("belly_ember",       make_belly_ember),
        ("basalt_dark",       make_basalt_dark),
        ("jaw_side",          make_jaw_side),
        ("scale_dummy",       make_scale_dummy),
        ("basalt_vein_b",     make_basalt_vein_b),
    ]
    for i, (name, fn) in enumerate(row0_makers):
        a, e = fn()
        register(name, i * 32, 0, 32, 32, a, e)

    a, e = make_head_side();     register("head_side",     0,   32, 64, 48, a, e)
    a, e = make_head_top();      register("head_top",      64,  32, 48, 64, a, e)
    a, e = make_head_front();    register("head_front",    112, 32, 48, 48, a, e)
    # Dedicated front cranium face with symmetric fierce glowing eyes tucked right at outer edges above snout!
    ac, ec = make_head_front()
    ac[16:30, 2:14] = C["ink"]; ac[16:30, 34:46] = C["ink"]
    for ex0, ex1 in ((3, 12), (36, 45)):
        ac[19:27, ex0:ex1] = C["lava_deep"]; ec[19:27, ex0:ex1] = C["lava_deep"]
        ac[20:26, ex0+1:ex1-1] = C["lava_mid"]; ec[20:26, ex0+1:ex1-1] = C["lava_mid"]
        ac[21:25, ex0+2:ex1-2] = C["lava_hot"]; ec[21:25, ex0+2:ex1-2] = C["lava_hot"]
    # Clear lower nostrils on cranium front (snout carries the nostrils!)
    ac[16:40, 14:34] = C["bas_mid"]; ec[16:40, 14:34] = 0
    register("cranium_front", 320, 32, 48, 48, ac, ec)
    a, e = make_forearm_front(); register("forearm_front", 160, 32, 48, 64, a, e)
    a, e = make_chest_plate();   register("chest_plate",   208, 32, 64, 64, a, e)
    a, e = make_throat_scales(); register("throat_scales", 272, 32, 48, 64, a, e)

    a, e = make_wing_bay_pixel_art(1); register("wing_bay_1", 0,   128, 256, 256, a, e)
    a, e = make_wing_bay_pixel_art(2); register("wing_bay_2", 256, 128, 256, 256, a, e)

    alb_p = os.path.join(TEX_DIR, "magma_dragon_v4_albedo.png")
    emi_p = os.path.join(TEX_DIR, "magma_dragon_v4_emit.png")
    reg_p = os.path.join(TEX_DIR, "atlas_regions.json")

    Image.fromarray(alb).save(alb_p)
    Image.fromarray(emi).save(emi_p)
    with open(reg_p, "w", encoding="utf-8") as f:
        json.dump(REGIONS, f, indent=2)

    print(f"PIXEL ATLAS V4 ITER2 GENERATED: {len(REGIONS)} tiles -> {alb_p}")


if __name__ == "__main__":
    main()
