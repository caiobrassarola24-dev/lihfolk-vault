"""
CrimsonDragon_Hytale V2 (Round 2 Overhaul) — Calibrated Pixel-Art Texture Atlas Artist
Produces 512x512 100%-opaque RGB textures matching the turnaround reference:
  - textures/albedo.png
  - textures/emit.png
  - textures/atlas_regions.json

R2 Upgrades:
  - True Hytale beveled dragon scale plates (#42080E..#E3493B) replacing dark brick mortar grids.
  - Deep royal dark plum-purple armor & spines (#180F24..#5B3D7D) eliminating washed-out grey-lavender.
  - Smooth warm metallic hammered gold_trim (#9A5D12..#FFD15C) eliminating wood-plank grooves.
  - High-res 256x256 wing_membrane with rich blood-crimson leather (#420A12..#912028), crisp ~19%
    fiery orange-red Voronoi lava veins concentrated in inner-mid panels and fading near rims.
  - High-res 128x128 chest_lava & belly_lava with razor-straight symmetric V-chevrons and
    segmented horizontal belly plate seams (zero bottom kink, zero yellow-greenish blowout).
  - Clean warm ivory-cream claw_cream (#EDE0C8 -> #B59C7E) with zero checkerboard dither.
  - Clean head_side / head_front with subtle dark recessed nostril slits (no square orange headlights).
"""
import os
import json
import math
import numpy as np
from PIL import Image

BASE_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\crimson_dragon_hytale_v2"
TEX_DIR = os.path.join(BASE_DIR, "textures")

W, H = 512, 512
alb = np.zeros((H, W, 3), dtype=np.uint8)
emi = np.zeros((H, W, 3), dtype=np.uint8)
REGIONS: dict[str, list[float]] = {}


def hx(s: str) -> np.ndarray:
    s = s.lstrip("#")
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.uint8)


def hhash(x: int, y: int, seed: int = 1) -> int:
    n = (int(x) * 374761393 + int(y) * 668265263 + int(seed) * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFF


def reg(name: str, x: int, y: int, w: int, h: int, a: np.ndarray, e: np.ndarray | None = None) -> None:
    assert a.shape == (h, w, 3), f"{name} albedo shape mismatch {a.shape}"
    assert x >= 0 and y >= 0 and x + w <= W and y + h <= H, f"{name} out of bounds"
    alb[y:y + h, x:x + w] = a
    if e is not None:
        assert e.shape == (h, w, 3), f"{name} emit shape mismatch {e.shape}"
        emi[y:y + h, x:x + w] = e
    pu = 0.35 / W
    pv = 0.35 / H
    REGIONS[name] = [
        round(x / W + pu, 8),
        round(1.0 - (y + h) / H + pv, 8),
        round((x + w) / W - pu, 8),
        round(1.0 - y / H - pv, 8),
    ]


# --- R2 Calibrated Palettes ---
CRIM_INK  = hx("#480910")
CRIM_DK   = hx("#73121A")
CRIM_MID  = hx("#9E1B24")
CRIM_HI   = hx("#C62A30")
CRIM_SPEC = hx("#E0483B")
CRIM_PAL  = (CRIM_INK, CRIM_DK, CRIM_MID, CRIM_HI, CRIM_SPEC)

PURP_INK  = hx("#160D22")
PURP_DK   = hx("#231533")
PURP_MID  = hx("#311E46")
PURP_HI   = hx("#422A5C")
PURP_SPEC = hx("#553875")
PURP_PAL  = (PURP_INK, PURP_DK, PURP_MID, PURP_HI, PURP_SPEC)

GOLD_INK  = hx("#75440B")
GOLD_DK   = hx("#9C6014")
GOLD_MID  = hx("#D18B24")
GOLD_HI   = hx("#EBB036")
GOLD_SPEC = hx("#FFD35E")
GOLD_PAL  = (GOLD_INK, GOLD_DK, GOLD_MID, GOLD_HI, GOLD_SPEC)

BONE_INK  = hx("#5E4332")
BONE_DK   = hx("#99765C")
BONE_MID  = hx("#C9A68B")
BONE_HI   = hx("#E8D1B8")
BONE_SPEC = hx("#F7EBDA")
BONE_PAL  = (BONE_INK, BONE_DK, BONE_MID, BONE_HI, BONE_SPEC)

CLAW_SHAD = hx("#9C8268")
CLAW_DK   = hx("#B59C7E")
CLAW_MID  = hx("#D2BCA0")
CLAW_HI   = hx("#E8D8BE")
CLAW_SPEC = hx("#F3E8D4")

WIN_INK   = hx("#33060C")
WIN_DK    = hx("#4A0A14")
WIN_MID   = hx("#63111C")
WIN_HI    = hx("#7B1823")
WIN_SPEC  = hx("#92212B")
WIN_PAL   = (WIN_INK, WIN_DK, WIN_MID, WIN_HI, WIN_SPEC)

LAVA_CHAR = hx("#520B0E")
LAVA_RIM  = hx("#961D07")
LAVA_DEEP = hx("#C92E00")
LAVA_MID  = hx("#EE4F00")
LAVA_HOT  = hx("#FF830D")
LAVA_CORE = hx("#FFB224")

MOUTH_DK  = hx("#0A0205")
MOUTH_MID = hx("#13050A")
MOUTH_HI  = hx("#1C070E")


def draw_dragon_scales(
    w: int,
    h: int,
    pal: tuple[np.ndarray, ...],
    seed: int = 1,
    scale_w: int = 16,
    scale_h: int = 16,
    stagger: bool = True,
    soft_seam: bool = True,
    border: bool = False,
) -> np.ndarray:
    """
    Clean beveled Hytale dragon scale plates with soft 2x2/4x4 painterly cluster tone
    variation and subtle dark-tinted seams (no heavy black brick mortar grid!).
    """
    ink, dk, mid, hi, spec = pal
    tones = [ink, dk, mid, hi, spec]
    a = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(h):
        row = y // scale_h
        cy = y % scale_h
        shift = (scale_w // 2) if (stagger and (row % 2 == 1)) else 0
        for x in range(w):
            sx = x + shift
            col = sx // scale_w
            cx = sx % scale_w

            bh = hhash(col, row, seed) % 10
            tier = 2
            if bh <= 1:
                tier = 1
            elif bh >= 8:
                tier = 3

            # Subtle organic 2x2 scale texture without dark static noise
            cl = hhash(x // 2, y // 2, seed + 41) % 13
            t = tier
            if cl <= 1:
                t = max(1, t - 1)
            elif cl >= 11:
                t = min(3, t + 1)

            # Overlapping bevel seam (clean tonal Hytale scale shading, zero dark brick mortar!)
            if cy == scale_h - 1 or cx == scale_w - 1:
                t = max(1, tier - 1) if soft_seam else 0
            elif cy == 0 and 1 <= cx <= scale_w - 2:
                t = min(4, max(3, tier + 1)) if tier >= 2 else 2
            elif cx == 0 and 1 <= cy <= scale_h - 2:
                t = max(t, 3 if tier >= 2 else 2)
            elif cy == scale_h - 2 or cx == scale_w - 2:
                t = max(1, min(t, tier))

            a[y, x] = tones[t]

    if border and w >= 8 and h >= 8:
        a[0, :] = dk
        a[-1, :] = dk
        a[:, 0] = dk
        a[:, -1] = dk
    return a


def draw_bevel_cluster(
    w: int,
    h: int,
    pal: tuple[np.ndarray, ...],
    seed: int = 1,
    border: bool = True,
    top_light: bool = True,
    smooth: bool = False,
) -> np.ndarray:
    """Crisp Hytale cluster bevel surface without noisy static."""
    ink, dk, mid, hi, spec = pal
    tones = [ink, dk, mid, hi, spec]
    a = np.zeros((h, w, 3), dtype=np.uint8)
    for y in range(h):
        ty = y / max(h - 1, 1)
        for x in range(w):
            c4 = (hhash(x // 4, y // 4, seed) % 100) / 100.0
            c2 = (hhash(x // 2, y // 2, seed + 37) % 100) / 100.0
            val = 2.20 + (0.40 - ty * 0.72 if top_light else 0.0)
            if smooth:
                val += (c4 - 0.5) * 0.55 + (c2 - 0.5) * 0.25
            else:
                val += (c2 - 0.5) * 0.70 + (c4 - 0.5) * 0.30
            idx = int(np.clip(round(val), 1, 3))
            a[y, x] = tones[idx]
    if border and w >= 8 and h >= 8:
        a[0, :] = dk
        a[-1, :] = dk
        a[:, 0] = dk
        a[:, -1] = dk
        a[1, 1:-1] = hi
        a[1:-1, 1] = hi
        a[-2, 1:-1] = dk
        a[1:-1, -2] = dk
        a[1, 1] = spec
    return a


class LavaCanvas:
    """Heat-priority compositor with tapered fiery veins."""

    def __init__(self, a: np.ndarray, e: np.ndarray | None = None, margin: int = 2):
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

    def paint_crack_path(
        self,
        pts: list[tuple[int, int]],
        core_r: float = 0.85,
        rim_r: float = 1.45,
        char_r: float = 2.05,
        dim: float = 0.92,
        seed: int = 1,
        hot_prob: int = 4,
        taper_start: bool = False,
        taper_end: bool = False,
        straight_core: bool = False,
    ) -> None:
        pix: list[tuple[int, int]] = []
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            prev = None
            for s in range(steps + 1):
                t = s / steps
                px = int(round(x0 + (x1 - x0) * t))
                py = int(round(y0 + (y1 - y0) * t))
                if prev is not None and (px != prev[0] and py != prev[1]):
                    pix.append((px, prev[1]))
                pix.append((px, py))
                prev = (px, py)

        n_pix = max(len(pix) - 1, 1)
        rad = int(math.ceil(char_r)) + 1
        for idx, (px, py) in enumerate(pix):
            u = idx / n_pix
            scale = 1.0
            if taper_start and u < 0.22:
                scale *= 0.45 + 0.55 * (u / 0.22)
            if taper_end and u > 0.74:
                scale *= 0.40 + 0.60 * ((1.0 - u) / 0.26)
            cr = core_r * scale
            rr = rim_r * scale
            chr_r = char_r * (0.65 + 0.35 * scale)

            for dy in range(-rad, rad + 1):
                for dx in range(-rad, rad + 1):
                    d = math.hypot(dx, dy)
                    nx, ny = px + dx, py + dy
                    if d <= cr:
                        if straight_core:
                            col = LAVA_CORE if d <= cr * 0.42 else LAVA_HOT
                            self._put(nx, ny, 5, col, 0.98 * dim)
                        else:
                            is_hot = (hhash(nx, ny, seed + 91) % max(hot_prob, 2)) == 0
                            if is_hot and d <= max(0.50, cr * 0.60):
                                col = LAVA_CORE if (idx % 9 == 0 and hot_prob <= 2) else LAVA_HOT
                                self._put(nx, ny, 5, col, 0.96 * dim)
                            else:
                                self._put(nx, ny, 4, LAVA_MID, 0.88 * dim)
                    elif d <= rr:
                        self._put(nx, ny, 3, LAVA_DEEP, 0.62 * dim)
                    elif d <= chr_r - 0.4:
                        self._put(nx, ny, 2, LAVA_RIM, 0.18 * dim)
                    elif d <= chr_r:
                        self._put(nx, ny, 1, LAVA_CHAR, 0.0)


def sc_rgb(c: np.ndarray, f: float) -> np.ndarray:
    return np.clip(c.astype(np.float32) * f, 0, 255).astype(np.uint8)


# ==============================================================================
# 1. Crimson Dragon Scales (64x64) + Selective Fiery Magma Fissures
# ==============================================================================
a_crim_plain = draw_dragon_scales(64, 64, CRIM_PAL, seed=101, scale_w=16, scale_h=16, soft_seam=True, border=False)

# crimson_magma: ~84% crimson scales, ~16% fiery orange-amber veins + warm rim
a_mag1 = draw_dragon_scales(64, 64, CRIM_PAL, seed=202, scale_w=16, scale_h=16, soft_seam=True, border=False)
lc1 = LavaCanvas(a_mag1, margin=2)
lc1.paint_crack_path(
    [(11, 7), (16, 16), (24, 16), (24, 24), (32, 24), (36, 32), (36, 40), (44, 40), (48, 48), (54, 55)],
    core_r=0.88, rim_r=1.42, char_r=2.00, dim=0.95, seed=21, hot_prob=3,
    taper_start=True, taper_end=True,
)
lc1.paint_crack_path(
    [(24, 24), (18, 32), (12, 32), (8, 40), (6, 48)],
    core_r=0.72, rim_r=1.22, char_r=1.75, dim=0.88, seed=22, hot_prob=4,
    taper_end=True,
)
lc1.paint_crack_path(
    [(32, 24), (40, 16), (48, 16), (55, 11)],
    core_r=0.72, rim_r=1.20, char_r=1.75, dim=0.88, seed=23, hot_prob=4,
    taper_end=True,
)
lc1.paint_crack_path([(35, 31), (37, 33)], core_r=1.05, rim_r=1.60, char_r=2.10, dim=0.96, seed=24, hot_prob=2)

# crimson_magma_b: distinct asymmetric crack (~84% crimson scales, ~16% fiery veins)
a_mag2 = draw_dragon_scales(64, 64, CRIM_PAL, seed=303, scale_w=16, scale_h=16, soft_seam=True, border=False)
lc2 = LavaCanvas(a_mag2, margin=2)
lc2.paint_crack_path(
    [(42, 7), (42, 16), (34, 16), (34, 24), (26, 32), (26, 40), (18, 48), (12, 55)],
    core_r=0.85, rim_r=1.38, char_r=1.95, dim=0.94, seed=31, hot_prob=3,
    taper_start=True, taper_end=True,
)
lc2.paint_crack_path(
    [(26, 32), (38, 32), (46, 40), (54, 40)],
    core_r=0.72, rim_r=1.22, char_r=1.75, dim=0.88, seed=32, hot_prob=4,
    taper_end=True,
)
lc2.paint_crack_path(
    [(11, 13), (18, 13), (18, 22), (11, 28)],
    core_r=0.68, rim_r=1.15, char_r=1.68, dim=0.84, seed=35, hot_prob=4,
    taper_start=True, taper_end=True,
)
lc2.paint_crack_path([(26, 31), (28, 33)], core_r=1.02, rim_r=1.55, char_r=2.05, dim=0.94, seed=34, hot_prob=2)

for label, lc in [("crimson_magma", lc1), ("crimson_magma_b", lc2)]:
    crim_frac = float(np.mean(lc.heat == 0))
    lava_frac = float(np.mean(lc.heat >= 3))
    print(f"  {label}: crimson={crim_frac*100:.1f}%, lava={lava_frac*100:.1f}%")


# ==============================================================================
# 2. Royal Obsidian-Purple Armor (64x64) & Faceted Dorsal Spine (64x64)
# ==============================================================================
a_purp = draw_dragon_scales(64, 64, PURP_PAL, seed=404, scale_w=16, scale_h=16, soft_seam=True, border=False)

# spine_purple (64x64): rich royal dark-purple faceted spine ridge (NO grey-lavender flats!)
a_spine = draw_bevel_cluster(64, 64, PURP_PAL, seed=505, border=False, top_light=True, smooth=True)
for y in range(64):
    ty = y / 63.0
    for x in range(64):
        dx = abs(x - 31.5)
        if dx <= 3.0 and y <= 54:
            a_spine[y, x] = PURP_SPEC if y < 22 else PURP_HI
        elif dx <= 9.0 and y <= 56:
            a_spine[y, x] = PURP_HI if x >= 32 else PURP_MID
        elif ty > 0.72:
            if (hhash(x // 2, y // 2, 507) % 3) != 0:
                a_spine[y, x] = PURP_DK
a_spine[0, :] = PURP_DK; a_spine[-1, :] = PURP_INK
a_spine[:, 0] = PURP_DK; a_spine[:, -1] = PURP_DK


# ==============================================================================
# 3. Smooth Metallic Gold Trim (64x64) for 3D Pauldron Bars (NO wood-plank stripes!)
# ==============================================================================
a_gold = draw_bevel_cluster(64, 64, GOLD_PAL, seed=606, border=False, top_light=True, smooth=True)
# Subtle warm metallic bevel highlight near top-left edges, warm bronze bevel at bottom-right
a_gold[0:2, :] = GOLD_HI
a_gold[:, 0:2] = GOLD_HI
a_gold[-2:, :] = GOLD_DK
a_gold[:, -2:] = GOLD_DK
a_gold[0, 0] = GOLD_SPEC; a_gold[1, 1] = GOLD_SPEC


# ==============================================================================
# 4. Recessed Obsidian Pauldron Backplate (128x128) — Clean Deep Royal Purple
# ==============================================================================
a_paul = draw_bevel_cluster(128, 128, PURP_PAL, seed=707, border=False, top_light=True, smooth=True)
# Subtle stepped armor contour lines (no noisy brick mortar, no orange strip)
a_paul[0:4, :] = PURP_INK; a_paul[-4:, :] = PURP_INK
a_paul[:, 0:4] = PURP_INK; a_paul[:, -4:] = PURP_INK
a_paul[4:7, 4:124] = PURP_HI; a_paul[4:124, 4:7] = PURP_HI
a_paul[-7:-4, 4:124] = PURP_DK; a_paul[4:124, -7:-4] = PURP_DK


# ==============================================================================
# 5. High-Res Chest V-Chevron Lava Ribs (128x128) — Razor-Straight Symmetric!
# ==============================================================================
a_chest = draw_dragon_scales(128, 128, CRIM_PAL, seed=808, scale_w=16, scale_h=16, stagger=False, soft_seam=True, border=False)
lc_chest = LavaCanvas(a_chest, margin=3)
# Razor-straight symmetric central vertical sternum channel (zero kink!)
lc_chest.paint_crack_path([(63, 6), (63, 121)], core_r=2.1, rim_r=3.3, char_r=4.6, dim=1.0, seed=81, taper_start=True, taper_end=True, straight_core=True)
lc_chest.paint_crack_path([(64, 6), (64, 121)], core_r=2.1, rim_r=3.3, char_r=4.6, dim=1.0, seed=81, taper_start=True, taper_end=True, straight_core=True)
# 4 crisp symmetric V-chevron ribs
for idx, y_v in enumerate((28, 56, 84, 112)):
    y_out = max(8, y_v - 22)
    y_mid = (y_v + y_out) // 2
    lc_chest.paint_crack_path(
        [(63, y_v), (36, y_mid), (8, y_out)],
        core_r=1.75, rim_r=2.85, char_r=4.0, dim=0.98, seed=83 + idx, taper_end=True, straight_core=True,
    )
    lc_chest.paint_crack_path(
        [(64, y_v), (91, y_mid), (119, y_out)],
        core_r=1.75, rim_r=2.85, char_r=4.0, dim=0.98, seed=83 + idx, taper_end=True, straight_core=True,
    )
    if idx in (1, 2):
        lc_chest.paint_crack_path(
            [(32, y_mid), (32, max(8, y_mid - 10))],
            core_r=1.15, rim_r=2.00, char_r=2.9, dim=0.88, seed=103 + idx, taper_end=True, straight_core=True,
        )
        lc_chest.paint_crack_path(
            [(95, y_mid), (95, max(8, y_mid - 10))],
            core_r=1.15, rim_r=2.00, char_r=2.9, dim=0.88, seed=103 + idx, taper_end=True, straight_core=True,
        )


# ==============================================================================
# 6. High-Res Belly Scutes & Segmented Molten Plate Seams (128x128)
# ==============================================================================
a_belly = draw_dragon_scales(128, 128, CRIM_PAL, seed=909, scale_w=32, scale_h=20, stagger=False, soft_seam=True, border=False)
lc_belly = LavaCanvas(a_belly, margin=3)
# Continuous bold glowing molten centerline
lc_belly.paint_crack_path([(63, 4), (63, 123)], core_r=2.2, rim_r=3.5, char_r=4.8, dim=1.0, seed=91, taper_start=True, taper_end=True, straight_core=True)
lc_belly.paint_crack_path([(64, 4), (64, 123)], core_r=2.2, rim_r=3.5, char_r=4.8, dim=1.0, seed=91, taper_start=True, taper_end=True, straight_core=True)
# 6 clean segmented horizontal chevron plate seams spanning full width
for idx, y_rib in enumerate((19, 39, 59, 79, 99, 117)):
    lc_belly.paint_crack_path(
        [(63, y_rib), (34, y_rib - 5), (8, max(5, y_rib - 10))],
        core_r=1.60, rim_r=2.65, char_r=3.8, dim=0.96, seed=120 + idx, taper_end=True, straight_core=True,
    )
    lc_belly.paint_crack_path(
        [(64, y_rib), (93, y_rib - 5), (119, max(5, y_rib - 10))],
        core_r=1.60, rim_r=2.65, char_r=3.8, dim=0.96, seed=120 + idx, taper_end=True, straight_core=True,
    )


# ==============================================================================
# 7. High-Res Wing Membrane (256x256) — Rich Blood-Crimson + Thin Fiery Voronoi Veins
#    Strongest glow in inner-to-mid panels, fading smoothly toward crimson-indigo rim!
# ==============================================================================
def make_wing_membrane() -> tuple[np.ndarray, np.ndarray]:
    w, h = 256, 256
    a = np.zeros((h, w, 3), dtype=np.uint8)
    e = np.zeros((h, w, 3), dtype=np.uint8)

    cols, rows = 8, 8
    pts: list[tuple[float, float]] = []
    for r in range(rows):
        for c in range(cols):
            jx = ((hhash(c, r, 311) % 70) / 100.0 + 0.15) * (w / cols)
            jy = ((hhash(c, r, 419) % 70) / 100.0 + 0.15) * (h / rows)
            pts.append((c * (w / cols) + jx, r * (h / rows) + jy))

    wing_tones = [WIN_INK, WIN_DK, WIN_MID, WIN_HI, WIN_SPEC]
    for y in range(h):
        # v in PNG: y=0 is top of wing (v=1), y=255 is bottom scalloped rim (v=0)
        vy = 1.0 - y / (h - 1)
        for x in range(w):
            ux = x / (w - 1)
            # Subtle organic domain warp for realistic leather fissures
            wx = x + 3.6 * math.sin(y * 0.075 + x * 0.028) + ((hhash(x // 4, y // 4, 17) % 5) - 2) * 0.75
            wy = y + 3.6 * math.cos(x * 0.075 - y * 0.028) + ((hhash(x // 4, y // 4, 29) % 5) - 2) * 0.75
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
            junc = max(0.0, 4.5 - (d3 - d2)) * 0.30

            # Concentrate bright magma veins in inner-mid panel; fade gently near bottom scalloped rim & far outer tip
            rim_fade = 1.0
            if vy < 0.22:
                rim_fade *= max(0.28, vy / 0.22)
            if ux > 0.86:
                rim_fade *= max(0.32, (1.0 - ux) / 0.14)
            w_mod = (0.86 + 0.24 * math.sin(x * 0.06 + y * 0.05) + junc * 0.65) * rim_fade

            if diff < 1.15 * w_mod:
                is_junc_hot = junc > 0.45 and (hhash(x // 2, y // 2, 503) % 4 == 0)
                if junc > 0.72 and rim_fade > 0.75 and (hhash(x, y, 509) % 3 == 0):
                    col = LAVA_CORE
                elif is_junc_hot and rim_fade > 0.65:
                    col = LAVA_HOT
                else:
                    col = LAVA_MID
                a[y, x] = col
                e[y, x] = sc_rgb(col, 0.90 * rim_fade)
            elif diff < 2.10 * w_mod:
                a[y, x] = LAVA_DEEP
                e[y, x] = sc_rgb(LAVA_DEEP, 0.62 * rim_fade)
            elif diff < 3.05 * w_mod:
                a[y, x] = LAVA_RIM
                e[y, x] = sc_rgb(LAVA_RIM, 0.25 * rim_fade)
            else:
                cell_bias = (hhash(cid, 7, 613) % 3) - 1
                m4 = hhash(x // 4, y // 4, 733) % 13
                t = 2 + cell_bias
                if m4 <= 2:
                    t -= 1
                elif m4 >= 11:
                    t += 1
                # Smooth dark crimson-indigo gradient near scalloped rim (no hard horizontal line)
                if vy < 0.24:
                    rim_t = (0.24 - vy) / 0.24
                    if (hhash(x // 4, y // 4, 811) % 100) / 100.0 < rim_t * 0.85:
                        t -= 1
                if diff < 6.5:
                    t = min(t, 2)
                t = int(np.clip(t, 0, 4))
                a[y, x] = wing_tones[t]

    a[0, :] = WIN_INK; a[-1, :] = WIN_INK; a[:, 0] = WIN_INK; a[:, -1] = WIN_INK
    e[0, :] = 0; e[-1, :] = 0; e[:, 0] = 0; e[:, -1] = 0
    return a, e


a_wing, e_wing = make_wing_membrane()
wing_lava_frac = float(np.mean(e_wing.max(axis=2) > 30))
print(f"  wing_membrane (256x256): magma_vein_coverage={wing_lava_frac*100:.1f}%")


# ==============================================================================
# 8. Head Side (64x64) & Head Front (32x32) — Clean Scales + Dark Recessed Nostril Slits
# ==============================================================================
a_hs = draw_dragon_scales(64, 64, CRIM_PAL, seed=1010, scale_w=16, scale_h=16, soft_seam=True, border=False)
e_hs = np.zeros((64, 64, 3), dtype=np.uint8)
brow_mason = draw_dragon_scales(64, 12, PURP_PAL, seed=1011, scale_w=16, scale_h=10, soft_seam=True, border=False)
a_hs[0:10, :] = brow_mason[0:10, :]
a_hs[0, :] = PURP_HI
a_hs[10, :] = PURP_INK
# Subtle recessed dark nostril slot tucked under upper-front brow bevel (NO square dots!)
a_hs[10:14, 2:7] = PURP_INK
a_hs[11:13, 3:6] = hx("#2B060B")
a_hs[12, 4] = hx("#691206")
e_hs[12, 4] = hx("#330702")

a_hf = draw_dragon_scales(32, 32, CRIM_PAL, seed=1111, scale_w=10, scale_h=10, soft_seam=True, border=False)
e_hf = np.zeros((32, 32, 3), dtype=np.uint8)
nasal_mason = draw_dragon_scales(32, 8, PURP_PAL, seed=1112, scale_w=10, scale_h=8, soft_seam=True, border=False)
a_hf[0:7, :] = nasal_mason[0:7, :]
a_hf[0, :] = PURP_HI
a_hf[7, :] = PURP_INK
# Subtle recessed dark corner nostril slits tucked directly under nasal ridge
for nx in (3, 24):
    a_hf[8:11, nx:nx + 5] = PURP_INK
    a_hf[9:10, nx + 1:nx + 4] = hx("#2B060B")
    a_hf[9, nx + 2] = hx("#691206")
    e_hf[9, nx + 2] = hx("#330702")


# ==============================================================================
# 9. Horns, Claws & Teeth — Clean Ivory Cream (NO checkerboard dither, NO harsh black rims)
# ==============================================================================
a_horn = draw_bevel_cluster(32, 32, BONE_PAL, seed=1212, border=False, top_light=True, smooth=True)
for yr in (8, 16, 24):
    a_horn[yr, :] = BONE_DK
    a_horn[yr - 1, :] = BONE_HI
    for x in range(2, 30, 4):
        a_horn[yr - 1, x:x + 2] = BONE_SPEC

# Smooth warm ivory-cream claw shading (#EDE0C8 -> #B59C7E), zero checkerboard dither, zero black border
a_claw = np.zeros((32, 32, 3), dtype=np.uint8)
for y in range(32):
    ty = y / 31.0
    for x in range(32):
        grad = 0.78 * (1.0 - ty) + 0.22 * (1.0 - x / 31.0)
        cl4 = ((hhash(x // 4, y // 4, 1313) % 100) / 100.0 - 0.5) * 0.08
        val = grad + cl4
        if val >= 0.76:
            a_claw[y, x] = CLAW_SPEC
        elif val >= 0.52:
            a_claw[y, x] = CLAW_HI
        elif val >= 0.28:
            a_claw[y, x] = CLAW_MID
        else:
            a_claw[y, x] = CLAW_DK
a_claw[-2:, :] = CLAW_SHAD
a_claw[:, -1] = CLAW_SHAD
a_claw[0:2, :] = CLAW_HI
a_claw[:, 0] = CLAW_HI

a_tooth = draw_bevel_cluster(32, 32, (BONE_DK, BONE_MID, BONE_HI, BONE_SPEC, BONE_SPEC), seed=1414, border=False, top_light=True, smooth=True)


# ==============================================================================
# 10. Mouth Cavity (32x32) & Lava Core (32x32)
# ==============================================================================
a_mouth = np.full((32, 32, 3), MOUTH_DK, dtype=np.uint8)
for y in range(32):
    for x in range(32):
        c4 = hhash(x // 4, y // 4, 1455) % 5
        a_mouth[y, x] = MOUTH_DK if c4 <= 2 else (MOUTH_MID if c4 == 3 else MOUTH_HI)

a_core = np.full((32, 32, 3), LAVA_DEEP, dtype=np.uint8)
a_core[2:-2, 2:-2] = LAVA_MID
a_core[6:-6, 6:-6] = LAVA_HOT
a_core[10:-10, 10:-10] = LAVA_CORE
e_core = a_core.copy()


# ==============================================================================
# 11. Segmented Tail Underside (64x128) & Scale Dummy (16x16)
# ==============================================================================
a_tu = draw_dragon_scales(64, 128, CRIM_PAL, seed=1515, scale_w=16, scale_h=16, stagger=False, soft_seam=True, border=False)
lc_tu = LavaCanvas(a_tu, margin=2)
lc_tu.paint_crack_path([(31, 4), (31, 123)], core_r=1.60, rim_r=2.60, char_r=3.60, dim=0.96, seed=151, taper_start=True, taper_end=True, straight_core=True)
lc_tu.paint_crack_path([(32, 4), (32, 123)], core_r=1.60, rim_r=2.60, char_r=3.60, dim=0.96, seed=151, taper_start=True, taper_end=True, straight_core=True)
for idx, yy in enumerate((16, 32, 48, 64, 80, 96, 112)):
    span = 24 if idx < 4 else 18
    lc_tu.paint_crack_path([(31, yy), (31 - span, yy + 3)], core_r=1.10, rim_r=1.95, char_r=2.8, dim=0.88, seed=160 + idx, taper_end=True, straight_core=True)
    lc_tu.paint_crack_path([(32, yy), (32 + span, yy + 3)], core_r=1.10, rim_r=1.95, char_r=2.8, dim=0.88, seed=160 + idx, taper_end=True, straight_core=True)

a_dum = np.full((16, 16, 3), hx("#DDE0E8"), dtype=np.uint8)
a_dum[0, :] = hx("#9FA4B2"); a_dum[-1, :] = hx("#9FA4B2")
a_dum[:, 0] = hx("#9FA4B2"); a_dum[:, -1] = hx("#9FA4B2")


# ==============================================================================
# Pack High-Res Atlas Cleanly on 512x512 (4px gutters, zero overlaps)
# ==============================================================================
reg("chest_lava",      4,   4,   128, 128, lc_chest.a, lc_chest.e)
reg("belly_lava",      136, 4,   128, 128, lc_belly.a, lc_belly.e)
reg("pauldron_rune",   268, 4,   128, 128, a_paul)
reg("head_side",       400, 4,   64,  64,  a_hs, e_hs)
reg("gold_trim",       400, 72,  64,  64,  a_gold)
reg("head_front",      468, 4,   32,  32,  a_hf, e_hf)
reg("horn_bone",       468, 40,  32,  32,  a_horn)
reg("claw_cream",      468, 76,  32,  32,  a_claw)
reg("lava_core",       468, 112, 32,  32,  a_core, e_core)

reg("crimson_plain",   4,   140, 64,  64,  a_crim_plain)
reg("crimson_magma",   72,  140, 64,  64,  lc1.a, lc1.e)
reg("crimson_magma_b", 140, 140, 64,  64,  lc2.a, lc2.e)
reg("obsidian_purple", 208, 140, 64,  64,  a_purp)
reg("spine_purple",    276, 140, 64,  64,  a_spine)
reg("tail_under",      344, 140, 64,  128, lc_tu.a, lc_tu.e)
reg("tooth_white",     412, 148, 32,  32,  a_tooth)
reg("mouth_dark",      448, 148, 32,  32,  a_mouth)
reg("scale_dummy",     412, 184, 16,  16,  a_dum)

reg("wing_membrane",   4,   248, 256, 256, a_wing, e_wing)

REQUIRED_TILES = [
    "crimson_plain", "crimson_magma", "crimson_magma_b", "obsidian_purple",
    "spine_purple", "gold_trim", "pauldron_rune", "chest_lava", "belly_lava",
    "wing_membrane", "head_side", "head_front", "horn_bone", "claw_cream",
    "tooth_white", "mouth_dark", "lava_core", "tail_under", "scale_dummy",
]
assert set(REGIONS.keys()) == set(REQUIRED_TILES), f"Tile mismatch: {set(REGIONS.keys()) ^ set(REQUIRED_TILES)}"

os.makedirs(TEX_DIR, exist_ok=True)
alb_path = os.path.join(TEX_DIR, "albedo.png")
emi_path = os.path.join(TEX_DIR, "emit.png")
reg_path = os.path.join(TEX_DIR, "atlas_regions.json")

Image.fromarray(alb, "RGB").save(alb_path)
Image.fromarray(emi, "RGB").save(emi_path)
with open(reg_path, "w", encoding="utf-8") as f:
    json.dump(REGIONS, f, indent=2)

print(f"V2 R2 Atlas generated ({W}x{H}, RGB opaque)! Tiles: {len(REGIONS)}")
print(f"  Albedo: {alb_path}")
print(f"  Emit:   {emi_path}")
print(f"  JSON:   {reg_path}")
