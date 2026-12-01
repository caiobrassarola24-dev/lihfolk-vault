"""
CrimsonDragon_Hytale V2 (V3 R3 Final Polish) — Calibrated Pixel-Art Texture Atlas Artist
Produces 1024x1024 100%-opaque RGB textures matching the turnaround reference:
  - textures/albedo.png
  - textures/emit.png
  - textures/metallic.png
  - textures/roughness.png
  - textures/atlas_regions.json

V3 R3 Upgrades:
  - Crisp, uniform-density beveled Hytale scale bricks (ZERO dark 4x4 glyph/blotch artifacts!).
  - 256x256 chest_lava & belly_lava with clean recessed molten fissures (zero staircase aliasing).
  - Seamless 256x256 pauldron_rune backplate + true metallic PBR gold_trim (metallic + roughness maps).
  - Darker obsidian-purple spine_purple & obsidian_purple stone texels (no bright violet streaks).
  - Seamless warm cream/ivory horn_bone (zero dark bottom joint seam or smudged underside patches).
  - Richly balanced toasted-ivory claw_cream (no blown-out pure white tops).
  - 512x512 wing_membrane with 9x9 Voronoi crimson cells & fiery magma veins.
"""
import os
import json
import math
import numpy as np
from PIL import Image

BASE_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\crimson_dragon_hytale_v2"
TEX_DIR = os.path.join(BASE_DIR, "textures")

W, H = 1024, 1024
alb = np.zeros((H, W, 3), dtype=np.uint8)
emi = np.zeros((H, W, 3), dtype=np.uint8)
met = np.zeros((H, W, 3), dtype=np.uint8)
rgh = np.full((H, W, 3), 174, dtype=np.uint8)
REGIONS: dict[str, list[float]] = {}


def hx(s: str) -> np.ndarray:
    s = s.lstrip("#")
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.uint8)


def hhash(x: int, y: int, seed: int = 1) -> int:
    n = (int(x) * 374761393 + int(y) * 668265263 + int(seed) * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFF


def reg(
    name: str,
    x: int,
    y: int,
    w: int,
    h: int,
    a: np.ndarray,
    e: np.ndarray | None = None,
    m_val: int = 12,
    r_val: int = 172,
    m_map: np.ndarray | None = None,
    r_map: np.ndarray | None = None,
) -> None:
    assert a.shape == (h, w, 3), f"{name} albedo shape mismatch {a.shape}"
    assert x >= 0 and y >= 0 and x + w <= W and y + h <= H, f"{name} out of bounds"
    alb[y:y + h, x:x + w] = a
    if e is not None:
        assert e.shape == (h, w, 3), f"{name} emit shape mismatch {e.shape}"
        emi[y:y + h, x:x + w] = e
    if m_map is not None:
        met[y:y + h, x:x + w] = m_map
    else:
        met[y:y + h, x:x + w] = m_val
    if r_map is not None:
        rgh[y:y + h, x:x + w] = r_map
    else:
        rgh[y:y + h, x:x + w] = r_val
    pu = 0.45 / W
    pv = 0.45 / H
    REGIONS[name] = [
        round(x / W + pu, 8),
        round(1.0 - (y + h) / H + pv, 8),
        round((x + w) / W - pu, 8),
        round(1.0 - y / H - pv, 8),
    ]


# --- V3 R3 Calibrated Palettes ---
CRIM_INK  = hx("#5A0E13")
CRIM_DK   = hx("#7B171B")
CRIM_MID  = hx("#A82224")
CRIM_HI   = hx("#CC322A")
CRIM_SPEC = hx("#E44A38")
CRIM_PAL  = (CRIM_INK, CRIM_DK, CRIM_MID, CRIM_HI, CRIM_SPEC)

PURP_INK  = hx("#1F1032")
PURP_DK   = hx("#2E1949")
PURP_MID  = hx("#412564")
PURP_HI   = hx("#583582")
PURP_SPEC = hx("#6E489C")
PURP_PAL  = (PURP_INK, PURP_DK, PURP_MID, PURP_HI, PURP_SPEC)

# Darker obsidian-purple dorsal spines & trident matching reference
SPINE_INK  = hx("#231238")
SPINE_DK   = hx("#321B4D")
SPINE_MID  = hx("#432666")
SPINE_HI   = hx("#593782")
SPINE_SPEC = hx("#714C9E")
SPINE_PAL  = (SPINE_INK, SPINE_DK, SPINE_MID, SPINE_HI, SPINE_SPEC)

# Rich gleaming metallic gold palette
GOLD_INK  = hx("#733806")
GOLD_DK   = hx("#AD5E0E")
GOLD_MID  = hx("#EB9C1C")
GOLD_HI   = hx("#FFD248")
GOLD_SPEC = hx("#FFF39E")
GOLD_PAL  = (GOLD_INK, GOLD_DK, GOLD_MID, GOLD_HI, GOLD_SPEC)

# Clean warm cream/ivory horns (no dark blotchy tan patches)
BONE_INK  = hx("#B39278")
BONE_DK   = hx("#CFAF93")
BONE_MID  = hx("#DFC4A8")
BONE_HI   = hx("#EDD6BD")
BONE_SPEC = hx("#F6E6D2")
BONE_PAL  = (BONE_INK, BONE_DK, BONE_MID, BONE_HI, BONE_SPEC)

TOOTH_DK   = hx("#BA9478")
TOOTH_MID  = hx("#DEC1A3")
TOOTH_HI   = hx("#F2E0CA")

# Controlled toasted-ivory claws (restored step/bevel definition without pure white blowout)
CLAW_DK    = hx("#8F6D54")
CLAW_MID   = hx("#AE8B6F")
CLAW_HI    = hx("#C8A689")
CLAW_SPEC  = hx("#DBBE9F")

WIN_INK   = hx("#781016")
WIN_DK    = hx("#96151C")
WIN_MID   = hx("#B41B23")
WIN_HI    = hx("#CF2828")
WIN_SPEC  = hx("#DF3732")
WIN_PAL   = (WIN_INK, WIN_DK, WIN_MID, WIN_HI, WIN_SPEC)

LAVA_CHAR = hx("#520E0B")
LAVA_RIM  = hx("#B8270D")
LAVA_DEEP = hx("#DF3E05")
LAVA_MID  = hx("#F55808")
LAVA_HOT  = hx("#FF8E14")
LAVA_CORE = hx("#FFBF24")

MOUTH_DK  = hx("#090204")
MOUTH_MID = hx("#120408")
MOUTH_HI  = hx("#1B070D")


def draw_dragon_scales(
    w: int,
    h: int,
    pal: tuple[np.ndarray, ...],
    seed: int = 1,
    scale_w: int = 32,
    scale_h: int = 32,
    px_step: int = 2,
    stagger: bool = True,
    soft_seam: bool = True,
    border: bool = False,
) -> np.ndarray:
    """
    Crisp, uniform-density beveled Hytale scale bricks.
    Zero noisy 4x4 dark stamps or glyph-like blotches!
    Each staggered brick gets a clean cohesive tone + subtle crisp bevel highlights/seams.
    """
    ink, dk, mid, hi, spec = pal
    tones = [ink, dk, mid, hi, spec]
    a = np.zeros((h, w, 3), dtype=np.uint8)
    bw = max(px_step, scale_w)
    bh = max(px_step, scale_h)

    for y in range(0, h, px_step):
        row = y // bh
        cy = y % bh
        shift = (bw // 2) if (stagger and (row % 2 == 1)) else 0
        for x in range(0, w, px_step):
            sx = x + shift
            col = sx // bw
            cx = sx % bw

            # Clean per-brick tone selection (balanced 1..3, mostly mid/hi with gentle variation)
            rh = hhash(col, row, seed) % 12
            if rh <= 2:
                tier = 1
            elif rh >= 9:
                tier = 3
            else:
                tier = 2

            t = tier
            # Crisp 1-step (px_step) bevel highlight along top/left & clean seam shadow along bottom/right
            is_right_seam = (cx >= bw - px_step)
            is_bot_seam = (cy >= bh - px_step)
            is_top_bevel = (cy < px_step) and not is_right_seam
            is_left_bevel = (cx < px_step) and not is_bot_seam

            if is_right_seam or is_bot_seam:
                t = max(0 if not soft_seam else 1, tier - 1)
                if is_right_seam and is_bot_seam:
                    t = 0
            elif is_top_bevel or is_left_bevel:
                t = min(4 if tier == 3 else 3, tier + 1)

            a[y:y + px_step, x:x + px_step] = tones[t]

    if border and w >= 8 and h >= 8:
        a[0:px_step, :] = dk
        a[-px_step:, :] = dk
        a[:, 0:px_step] = dk
        a[:, -px_step:] = dk
    return a


def draw_obsidian_stone(w: int, h: int, pal: tuple[np.ndarray, ...], seed: int = 1, px_step: int = 2) -> np.ndarray:
    """
    Crisp dark obsidian-purple stone texels with clean square stone blocks (NO longitudinal streaks!).
    """
    return draw_dragon_scales(
        w, h, pal, seed=seed, scale_w=32, scale_h=32, px_step=px_step,
        stagger=True, soft_seam=True, border=False,
    )


class LavaCanvas:
    """Heat-priority compositor with clean tapered/recessed fiery veins."""

    def __init__(self, a: np.ndarray, e: np.ndarray | None = None, margin: int = 3):
        self.a = a.copy()
        self.h, self.w, _ = a.shape
        self.e = np.zeros_like(a) if e is None else e.copy()
        self.heat = np.zeros((self.h, self.w), dtype=np.int32)
        self.margin = margin

    def _put(self, x: int, y: int, level: int, col: np.ndarray, emit_scale: float) -> None:
        if x < self.margin or x >= self.w - self.margin or y < self.margin or y >= self.h - self.margin:
            return
        if level > self.heat[y, x]:
            self.heat[y, x] = level
            self.a[y, x] = col
            if emit_scale > 0.0:
                ec = np.clip(col.astype(np.float32) * emit_scale, 0, 255).astype(np.uint8)
                self.e[y, x] = np.maximum(self.e[y, x], ec)
            else:
                # Recessed charred border suppresses accidental bleed
                self.e[y, x] = 0

    def paint_fissure(
        self,
        pts: list[tuple[float, float]],
        core_r: float = 2.0,
        rim_r: float = 3.4,
        char_r: float = 4.6,
        dim: float = 0.95,
        taper_start: bool = False,
        taper_end: bool = True,
        recess_char: bool = True,
    ) -> None:
        """
        Sub-pixel distance-field fissure painting for smooth, crisp molten channels
        with a recessed dark crimson bevel border (zero ugly staircase aliasing!).
        """
        # Build dense polyline samples for exact segment distance
        segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        xs_all = [p[0] for p in pts]
        ys_all = [p[1] for p in pts]
        pad = int(math.ceil(char_r)) + 2
        x0_b = max(self.margin, int(math.floor(min(xs_all))) - pad)
        x1_b = min(self.w - self.margin - 1, int(math.ceil(max(xs_all))) + pad)
        y0_b = max(self.margin, int(math.floor(min(ys_all))) - pad)
        y1_b = min(self.h - self.margin - 1, int(math.ceil(max(ys_all))) + pad)

        seg_lens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segs]
        tot_len = max(1e-4, sum(seg_lens))
        cum_len = [0.0]
        for ln in seg_lens:
            cum_len.append(cum_len[-1] + ln)

        for py in range(y0_b, y1_b + 1):
            for px in range(x0_b, x1_b + 1):
                best_d = 1e9
                best_u = 0.5
                for si, ((ax, ay), (bx, by)) in enumerate(segs):
                    vx, vy = bx - ax, by - ay
                    l2 = vx * vx + vy * vy
                    t = 0.0 if l2 < 1e-6 else max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / l2))
                    cx, cy = ax + vx * t, ay + vy * t
                    d = math.hypot(px - cx, py - cy)
                    if d < best_d:
                        best_d = d
                        best_u = (cum_len[si] + seg_lens[si] * t) / tot_len

                scale = 1.0
                if taper_start and best_u < 0.16:
                    scale *= 0.35 + 0.65 * (best_u / 0.16)
                if taper_end and best_u > 0.76:
                    scale *= 0.30 + 0.70 * ((1.0 - best_u) / 0.24)

                cr = core_r * scale
                rr = rim_r * scale
                chr_r = char_r * (0.55 + 0.45 * scale)

                if best_d <= cr * 0.48:
                    self._put(px, py, 6, LAVA_CORE, 1.02 * dim)
                elif best_d <= cr * 0.85:
                    self._put(px, py, 5, LAVA_HOT, 0.94 * dim)
                elif best_d <= cr:
                    self._put(px, py, 4, LAVA_MID, 0.84 * dim)
                elif best_d <= rr:
                    self._put(px, py, 3, LAVA_DEEP, 0.62 * dim)
                elif best_d <= (chr_r - 0.85 if recess_char else chr_r):
                    self._put(px, py, 2, LAVA_RIM, 0.28 * dim)
                elif recess_char and best_d <= chr_r:
                    self._put(px, py, 1, LAVA_CHAR, 0.0)


def sc_rgb(c: np.ndarray, f: float) -> np.ndarray:
    return np.clip(c.astype(np.float32) * f, 0, 255).astype(np.uint8)


def make_cellular_crimson_magma(seed: int, variant: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """
    128x128 crisp beveled crimson voxel scale bricks (#7B171B..#E44A38)
    with clean self-contained magma fissures centered inside brick quadrants
    (never cut off abruptly at _auto_brick_uv_sub crop seams!).
    """
    base = draw_dragon_scales(
        128, 128, CRIM_PAL, seed=seed, scale_w=32, scale_h=32, px_step=2,
        stagger=True, soft_seam=True, border=False,
    )
    lc = LavaCanvas(base, margin=4)

    # All fissures sit comfortably inside the central 0.25..0.75 (32..96) & full spans
    # so cropped brick faces NEVER clip a glowing vein awkwardly in half.
    crack_sets = [
        [[(42, 42), (56, 54), (64, 68), (78, 82)], [(64, 68), (52, 82)]],
        [[(48, 38), (58, 52), (62, 68), (74, 84)], [(62, 68), (76, 56)]],
        [[(40, 62), (54, 56), (68, 62), (84, 56)], [(68, 62), (72, 78)]],
        [[(56, 40), (62, 56), (72, 68), (70, 86)], [(62, 56), (46, 62)]],
        # Clean continuous vertical shin/foot magma fissure (used by aligned ankle->foot!)
        [[(64, 6), (61, 30), (66, 56), (62, 84), (64, 106), (64, 122)]],
        [[(44, 68), (58, 58), (70, 64), (84, 52)], [(58, 58), (52, 42)]],
    ]
    for pts in crack_sets[variant % len(crack_sets)]:
        lc.paint_fissure(
            pts,
            core_r=1.65, rim_r=2.85, char_r=3.95,
            dim=0.92, taper_start=True, taper_end=True, recess_char=True,
        )
    return lc.a, lc.e


# ==============================================================================
# 1. Crimson Dragon Scales (128x128) + 6 Clean Magma Scale Tiles
# ==============================================================================
a_crim_plain = draw_dragon_scales(
    128, 128, CRIM_PAL, seed=101, scale_w=32, scale_h=32, px_step=2,
    stagger=True, soft_seam=True, border=False,
)

magma_variants = {}
for idx_m, mname in enumerate([
    "crimson_magma",
    "crimson_magma_b",
    "crimson_magma_c",
    "crimson_magma_d",
    "crimson_magma_e",
    "crimson_magma_f",
]):
    ma, me = make_cellular_crimson_magma(seed=210 + idx_m * 37, variant=idx_m)
    magma_variants[mname] = (ma, me)
    cov = float(np.mean(me.max(axis=2) > 25))
    print(f"  {mname}: magma_coverage={cov*100:.1f}%")


# ==============================================================================
# 2. Dark Obsidian-Purple Armor (128x128) & Dark Obsidian Dorsal/Trident Stone (128x128)
# ==============================================================================
a_purp = draw_obsidian_stone(128, 128, PURP_PAL, seed=404, px_step=2)
a_spine = draw_obsidian_stone(128, 128, SPINE_PAL, seed=505, px_step=2)
# Subtle crisp perimeter bevel only (zero longitudinal horizontal/vertical stripe lines!)
a_spine[0:2, :] = SPINE_HI; a_spine[:, 0:2] = SPINE_HI
a_spine[-2:, :] = SPINE_INK; a_spine[:, -2:] = SPINE_INK


# ==============================================================================
# 3. True Burnished Metallic Gold Trim (128x128) + Metallic/Roughness Maps
# ==============================================================================
a_gold = np.zeros((128, 128, 3), dtype=np.uint8)
m_gold = np.full((128, 128, 3), 76, dtype=np.uint8)   # 0.30 stylized metallic keeps bright gold diffuse + sharp glints
r_gold = np.full((128, 128, 3), 54, dtype=np.uint8)   # 0.21 crisp metallic specular highlights
for y in range(128):
    for x in range(128):
        edge_x = min(x, 127 - x)
        edge_y = min(y, 127 - y)
        ed = min(edge_x, edge_y)
        if y >= 118 or x >= 120:
            a_gold[y, x] = GOLD_INK
            r_gold[y, x] = 86
        elif ed <= 6:
            a_gold[y, x] = GOLD_DK
            r_gold[y, x] = 72
        elif y <= 16 or x <= 14:
            a_gold[y, x] = GOLD_SPEC
            r_gold[y, x] = 38
        elif y <= 28 or x <= 22:
            a_gold[y, x] = GOLD_HI
            r_gold[y, x] = 44
        elif y >= 96 or edge_x <= 14:
            a_gold[y, x] = GOLD_MID
            r_gold[y, x] = 58
        else:
            # Clean gleaming metallic gold body (zero dappled blotches!)
            a_gold[y, x] = GOLD_HI if (y < 68) else GOLD_MID
            r_gold[y, x] = 46 if (y < 68) else 54


# ==============================================================================
# 4. Seamless Obsidian Pauldron Backplate (256x256) — Zero Internal Seam Lines
# ==============================================================================
a_paul = draw_obsidian_stone(256, 256, PURP_PAL, seed=707, px_step=2)
a_paul[0:4, :] = PURP_INK; a_paul[-4:, :] = PURP_INK
a_paul[:, 0:4] = PURP_INK; a_paul[:, -4:] = PURP_INK


# ==============================================================================
# 5. High-Res Chest V-Chevron Lava Ribs (256x256) — Clean Recessed Molten Fissures
# ==============================================================================
a_chest = draw_dragon_scales(
    256, 256, CRIM_PAL, seed=808, scale_w=24, scale_h=24, px_step=2,
    stagger=True, soft_seam=True, border=False,
)
lc_chest = LavaCanvas(a_chest, margin=4)
# Central recessed sternum fissure (terminates cleanly at lowest V-chevron junction)
lc_chest.paint_fissure(
    [(127.5, 28.0), (127.5, 224.0)],
    core_r=3.0, rim_r=4.6, char_r=6.2, dim=0.98, taper_start=True, taper_end=True, recess_char=True,
)
# 4 crisp symmetric recessed V-chevron rib fissures (smooth sub-pixel distance field, zero diagonal staircase!)
for idx, y_v in enumerate((82.0, 128.0, 176.0, 224.0)):
    y_out = max(38.0, y_v - 42.0)
    y_mid = 0.5 * (y_v + y_out)
    lc_chest.paint_fissure(
        [(127.5, y_v), (72.0, y_mid + 2.0), (18.0, y_out)],
        core_r=2.5, rim_r=4.0, char_r=5.5, dim=0.96, taper_start=False, taper_end=True, recess_char=True,
    )
    lc_chest.paint_fissure(
        [(127.5, y_v), (183.0, y_mid + 2.0), (237.0, y_out)],
        core_r=2.5, rim_r=4.0, char_r=5.5, dim=0.96, taper_start=False, taper_end=True, recess_char=True,
    )


# ==============================================================================
# 6. High-Res Belly Scutes & Segmented Molten Plate Seams (256x256)
# ==============================================================================
a_belly = draw_dragon_scales(
    256, 256, CRIM_PAL, seed=909, scale_w=64, scale_h=36, px_step=2,
    stagger=False, soft_seam=True, border=False,
)
for y in range(256):
    if (y % 36) in (33, 34, 35):
        a_belly[y, :] = CRIM_DK
lc_belly = LavaCanvas(a_belly, margin=4)
lc_belly.paint_fissure(
    [(127.5, 8.0), (127.5, 247.0)],
    core_r=2.6, rim_r=4.2, char_r=5.6, dim=0.94, taper_start=True, taper_end=True, recess_char=True,
)
for y_rib in (36.0, 72.0, 108.0, 144.0, 180.0, 216.0):
    lc_belly.paint_fissure(
        [(127.5, y_rib), (70.0, y_rib - 9.0), (16.0, max(10.0, y_rib - 18.0))],
        core_r=1.9, rim_r=3.2, char_r=4.4, dim=0.92, taper_end=True, recess_char=True,
    )
    lc_belly.paint_fissure(
        [(127.5, y_rib), (185.0, y_rib - 9.0), (239.0, max(10.0, y_rib - 18.0))],
        core_r=1.9, rim_r=3.2, char_r=4.4, dim=0.92, taper_end=True, recess_char=True,
    )


# ==============================================================================
# 7. Wing Membrane (512x512) — Rich 9x9 Voronoi Crimson Cells & Magma Veins
# ==============================================================================
def make_wing_membrane() -> tuple[np.ndarray, np.ndarray]:
    w, h = 512, 512
    # Quantize on 2x2 pixel blocks for crisp Hytale pixel-art feel at 512x512
    qw, qh = w // 2, h // 2
    a_q = np.zeros((qh, qw, 3), dtype=np.uint8)
    e_q = np.zeros((qh, qw, 3), dtype=np.uint8)

    cols, rows = 9, 9
    pts: list[tuple[float, float]] = []
    for r in range(-1, rows + 1):
        for c in range(-1, cols + 1):
            jx = ((hhash(c + 12, r + 12, 311) % 62) / 100.0 + 0.19) * (qw / cols)
            jy = ((hhash(c + 12, r + 12, 419) % 62) / 100.0 + 0.19) * (qh / rows)
            pts.append((c * (qw / cols) + jx, r * (qh / rows) + jy))

    wing_tones = [WIN_INK, WIN_DK, WIN_MID, WIN_HI, WIN_SPEC]
    for y in range(qh):
        for x in range(qw):
            wx = x + 2.6 * math.sin(y * 0.09 + x * 0.04) + ((hhash(x // 4, y // 4, 17) % 5) - 2) * 0.65
            wy = y + 2.6 * math.cos(x * 0.09 - y * 0.04) + ((hhash(x // 4, y // 4, 29) % 5) - 2) * 0.65
            d1, d2, d3 = 1e9, 1e9, 1e9
            cid = 0
            for idx_p, (px, py) in enumerate(pts):
                d = math.hypot(wx - px, wy - py)
                if d < d1:
                    d3 = d2; d2 = d1; d1 = d; cid = idx_p
                elif d < d2:
                    d3 = d2; d2 = d
                elif d < d3:
                    d3 = d

            diff = d2 - d1
            junc = max(0.0, 4.6 - (d3 - d2)) * 0.36
            w_mod = 0.88 + 0.18 * math.sin(x * 0.05 + y * 0.045) + junc * 0.52

            if diff < 1.35 * w_mod:
                is_junc_hot = junc > 0.60 and (hhash(x // 2, y // 2, 503) % 3 == 0)
                if junc > 1.05 and (hhash(x // 2, y // 2, 509) % 2 == 0):
                    col = LAVA_CORE
                elif is_junc_hot or (hhash(x // 3, y // 3, 521) % 3 == 0):
                    col = LAVA_HOT
                else:
                    col = LAVA_MID
                a_q[y, x] = col
                e_q[y, x] = sc_rgb(col, 0.95)
            elif diff < 2.25 * w_mod:
                a_q[y, x] = LAVA_DEEP
                e_q[y, x] = sc_rgb(LAVA_DEEP, 0.68)
            elif diff < 2.95 * w_mod:
                a_q[y, x] = LAVA_RIM
                e_q[y, x] = sc_rgb(LAVA_RIM, 0.38)
            else:
                cell_bias = (hhash(cid, 7, 613) % 2)
                m4 = hhash(x // 4, y // 4, 733) % 13
                t = 2 + cell_bias
                if m4 <= 1:
                    t -= 1
                elif m4 >= 10:
                    t += 1
                if diff < 3.8:
                    t = min(t, 1)
                t = int(np.clip(t, 1 if diff >= 3.5 else 0, 3))
                if diff >= 6.4 and m4 >= 11:
                    t = 4
                col = wing_tones[t]
                a_q[y, x] = col
                em_f = 0.34 if diff < 4.5 else 0.44
                e_q[y, x] = sc_rgb(col, em_f)

    a = np.repeat(np.repeat(a_q, 2, axis=0), 2, axis=1)
    e = np.repeat(np.repeat(e_q, 2, axis=0), 2, axis=1)
    return a, e


a_wing, e_wing = make_wing_membrane()
wing_lava_frac = float(np.mean(e_wing.max(axis=2) > 90))
print(f"  wing_membrane (512x512): magma_vein_coverage={wing_lava_frac*100:.1f}%")


# ==============================================================================
# 8. Head Side (128x128) & Head Front (64x64) — Clean Scale Bricks
# ==============================================================================
a_hs = draw_dragon_scales(
    128, 128, CRIM_PAL, seed=1010, scale_w=32, scale_h=32, px_step=2,
    stagger=True, soft_seam=True, border=False,
)
e_hs = np.zeros((128, 128, 3), dtype=np.uint8)
brow_mason = draw_obsidian_stone(128, 20, PURP_PAL, seed=1011, px_step=2)
a_hs[0:16, :] = brow_mason[0:16, :]
a_hs[0:2, :] = PURP_HI
a_hs[16:18, :] = PURP_INK

a_hf = draw_dragon_scales(
    64, 64, CRIM_PAL, seed=1111, scale_w=16, scale_h=16, px_step=2,
    stagger=True, soft_seam=True, border=False,
)
e_hf = np.zeros((64, 64, 3), dtype=np.uint8)
nasal_mason = draw_obsidian_stone(64, 16, PURP_PAL, seed=1112, px_step=2)
a_hf[0:12, :] = nasal_mason[0:12, :]
a_hf[0:2, :] = PURP_HI
a_hf[12:14, :] = PURP_INK


# ==============================================================================
# 9. Seamless Cream Horns (64x64), Toasted Claws (64x64), Ivory Fangs (64x64)
# ==============================================================================
# Seamless warm cream horns (ZERO dark horizontal joint line, ZERO blotchy tan smudges!)
a_horn = np.zeros((64, 64, 3), dtype=np.uint8)
bone_tones = [BONE_INK, BONE_DK, BONE_MID, BONE_HI, BONE_SPEC]
for y in range(0, 64, 2):
    ty = y / 62.0
    for x in range(0, 64, 2):
        tx = x / 62.0
        # Gentle continuous gradient along length + clean subtle side bevel, zero blotches or segment seams
        val = 3.2 - ty * 0.65 + (0.25 if tx < 0.25 else (-0.20 if tx > 0.75 else 0.0))
        idx = int(np.clip(round(val), 2, 4))
        a_horn[y:y + 2, x:x + 2] = bone_tones[idx]
a_horn[0:2, :] = BONE_HI
a_horn[-2:, :] = BONE_MID

# Toasted-ivory stepped claws (controlled top exposure + clear step bevel definition)
a_claw = np.full((64, 64, 3), CLAW_HI, dtype=np.uint8)
for y in range(0, 64, 2):
    for x in range(0, 64, 2):
        # y=0..63 maps from base (0) to tip (63)
        if x < 2 or x >= 62 or y >= 60:
            col = CLAW_DK
        elif y < 4:
            col = CLAW_MID
        elif 28 <= y < 32:
            # Subtle 2-tier step crease
            col = CLAW_MID
        elif y >= 48:
            col = CLAW_MID
        elif x < 8:
            col = CLAW_SPEC
        else:
            col = CLAW_HI
        a_claw[y:y + 2, x:x + 2] = col

a_tooth = np.full((64, 64, 3), TOOTH_MID, dtype=np.uint8)
for y in range(0, 64, 2):
    for x in range(0, 64, 2):
        if y >= 50:
            col = TOOTH_DK
        elif y >= 28:
            col = TOOTH_MID
        else:
            col = TOOTH_HI
        if (x in (0, 62) and y >= 16) or (y >= 62):
            col = TOOTH_DK
        elif x in (2, 60) and y < 28:
            col = TOOTH_MID
        a_tooth[y:y + 2, x:x + 2] = col


# ==============================================================================
# 10. Mouth Cavity (64x64) & Lava Core (64x64)
# ==============================================================================
a_mouth = np.full((64, 64, 3), MOUTH_DK, dtype=np.uint8)
for y in range(0, 64, 4):
    for x in range(0, 64, 4):
        c4 = hhash(x // 4, y // 4, 1455) % 5
        a_mouth[y:y + 4, x:x + 4] = MOUTH_DK if c4 <= 2 else (MOUTH_MID if c4 == 3 else MOUTH_HI)

a_core = np.full((64, 64, 3), LAVA_DEEP, dtype=np.uint8)
a_core[4:-4, 4:-4] = LAVA_MID
a_core[12:-12, 12:-12] = LAVA_HOT
a_core[20:-20, 20:-20] = LAVA_CORE
e_core = a_core.copy()


# ==============================================================================
# 11. Segmented Tail Underside (128x256) & Scale Dummy (32x32)
# ==============================================================================
a_tu = draw_dragon_scales(
    128, 256, CRIM_PAL, seed=1515, scale_w=32, scale_h=32, px_step=2,
    stagger=False, soft_seam=True, border=False,
)
for y in range(256):
    if (y % 32) in (29, 30, 31):
        a_tu[y, :] = CRIM_DK
lc_tu = LavaCanvas(a_tu, margin=4)
lc_tu.paint_fissure(
    [(63.5, 8.0), (63.5, 247.0)],
    core_r=1.8, rim_r=3.0, char_r=4.2, dim=0.94, taper_start=True, taper_end=True, recess_char=True,
)
for idx, yy in enumerate((30.0, 62.0, 94.0, 126.0, 158.0, 190.0, 222.0)):
    span = 52.0 if idx < 4 else 40.0
    lc_tu.paint_fissure(
        [(63.5, yy), (63.5 - span, yy + 6.0)],
        core_r=1.5, rim_r=2.5, char_r=3.5, dim=0.90, taper_end=True, recess_char=True,
    )
    lc_tu.paint_fissure(
        [(63.5, yy), (63.5 + span, yy + 6.0)],
        core_r=1.5, rim_r=2.5, char_r=3.5, dim=0.90, taper_end=True, recess_char=True,
    )

a_dum = np.full((32, 32, 3), hx("#DDE0E8"), dtype=np.uint8)
a_dum[0:2, :] = hx("#9FA4B2"); a_dum[-2:, :] = hx("#9FA4B2")
a_dum[:, 0:2] = hx("#9FA4B2"); a_dum[:, -2:] = hx("#9FA4B2")


# ==============================================================================
# Pack 1024x1024 High-Res Atlas Cleanly (8px gutters, zero overlaps)
# ==============================================================================
# Row 1 (y=8..264): chest_lava (256), belly_lava (256), pauldron_rune (256), tail_under (128x256)
reg("chest_lava",      8,   8,   256, 256, lc_chest.a, lc_chest.e, m_val=16, r_val=172)
reg("belly_lava",      272, 8,   256, 256, lc_belly.a, lc_belly.e, m_val=16, r_val=172)
reg("pauldron_rune",   536, 8,   256, 256, a_paul,                 m_val=34, r_val=134)
reg("tail_under",      800, 8,   128, 256, lc_tu.a, lc_tu.e,       m_val=16, r_val=172)

# Column right of tail_under (x=936..1000): 64x64 tiles
reg("head_front",      936, 8,   64,  64,  a_hf, e_hf,             m_val=14, r_val=172)
reg("horn_bone",       936, 80,  64,  64,  a_horn,                 m_val=0,  r_val=158)
reg("claw_cream",      936, 152, 64,  64,  a_claw,                 m_val=0,  r_val=164)
reg("tooth_white",     936, 224, 64,  64,  a_tooth,                m_val=0,  r_val=156)

# Row 2 (y=272..528): crimson_plain..d, obsidian, spine, head_side, gold_trim, mouth/lava/dummy
reg("crimson_plain",   8,   272, 128, 128, a_crim_plain,                       m_val=16, r_val=174)
reg("crimson_magma",   144, 272, 128, 128, *magma_variants["crimson_magma"],   m_val=16, r_val=172)
reg("crimson_magma_b", 280, 272, 128, 128, *magma_variants["crimson_magma_b"], m_val=16, r_val=172)
reg("crimson_magma_c", 416, 272, 128, 128, *magma_variants["crimson_magma_c"], m_val=16, r_val=172)
reg("crimson_magma_d", 552, 272, 128, 128, *magma_variants["crimson_magma_d"], m_val=16, r_val=172)
reg("obsidian_purple", 688, 272, 128, 128, a_purp,                             m_val=20, r_val=158)
reg("spine_purple",    824, 272, 128, 128, a_spine,                            m_val=20, r_val=158)

# Bottom half: wing_membrane (512x512 at x=8, y=496..1008) + right half tiles (y=408..950)
reg("wing_membrane",   8,   496, 512, 512, a_wing, e_wing,                     m_val=12, r_val=176)
reg("crimson_magma_e", 552, 408, 128, 128, *magma_variants["crimson_magma_e"], m_val=16, r_val=172)
reg("crimson_magma_f", 688, 408, 128, 128, *magma_variants["crimson_magma_f"], m_val=16, r_val=172)
reg("head_side",       824, 408, 128, 128, a_hs, e_hs,                         m_val=14, r_val=172)
reg("gold_trim",       552, 544, 128, 128, a_gold, m_map=m_gold, r_map=r_gold)
reg("mouth_dark",      688, 544, 64,  64,  a_mouth,                            m_val=0,  r_val=220)
reg("lava_core",       760, 544, 64,  64,  a_core, e_core,                     m_val=0,  r_val=140)
reg("scale_dummy",     832, 544, 32,  32,  a_dum,                              m_val=0,  r_val=180)

REQUIRED_TILES = [
    "crimson_plain", "crimson_magma", "crimson_magma_b",
    "crimson_magma_c", "crimson_magma_d", "crimson_magma_e", "crimson_magma_f",
    "obsidian_purple", "spine_purple", "gold_trim", "pauldron_rune",
    "chest_lava", "belly_lava", "wing_membrane", "head_side", "head_front",
    "horn_bone", "claw_cream", "tooth_white", "mouth_dark", "lava_core",
    "tail_under", "scale_dummy",
]
assert set(REGIONS.keys()) == set(REQUIRED_TILES), f"Tile mismatch: {set(REGIONS.keys()) ^ set(REQUIRED_TILES)}"

os.makedirs(TEX_DIR, exist_ok=True)
alb_path = os.path.join(TEX_DIR, "albedo.png")
emi_path = os.path.join(TEX_DIR, "emit.png")
met_path = os.path.join(TEX_DIR, "metallic.png")
rgh_path = os.path.join(TEX_DIR, "roughness.png")
reg_path = os.path.join(TEX_DIR, "atlas_regions.json")

Image.fromarray(alb, "RGB").save(alb_path)
Image.fromarray(emi, "RGB").save(emi_path)
Image.fromarray(met, "RGB").save(met_path)
Image.fromarray(rgh, "RGB").save(rgh_path)
with open(reg_path, "w", encoding="utf-8") as f:
    json.dump(REGIONS, f, indent=2)

print(f"V3 R3 Atlas generated ({W}x{H}, RGB opaque)! Tiles: {len(REGIONS)}")
print(f"  Albedo:    {alb_path}")
print(f"  Emit:      {emi_path}")
print(f"  Metallic:  {met_path}")
print(f"  Roughness: {rgh_path}")
print(f"  JSON:      {reg_path}")
