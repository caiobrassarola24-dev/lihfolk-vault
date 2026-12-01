"""
CrimsonDragon_Hytale V2 (Round 3 Polish) — Calibrated Pixel-Art Texture Atlas Artist
Produces 512x512 100%-opaque RGB textures matching the turnaround reference:
  - textures/albedo.png
  - textures/emit.png
  - textures/atlas_regions.json

R3 Upgrades:
  - Deeper blood-crimson cellular dragon scales (#36060B..#C93836) for stronger emissive contrast.
  - 6 distinct organic cellular magma fissure tiles (crimson_magma..crimson_magma_f) replacing
    the harsh repeated 'Y' lightning sticks on tail segments & limbs.
  - 256x256 wing_membrane with stepped crimson cellular plates and softer thickness-varied
    warm amber-orange magma veins fading near the scalloped edge.
  - Clean chest_lava V-chevrons (removed unintended 1px vertical upward spikes).
  - Crisp segmented dark-crimson ventral scutes + golden-orange seams on belly_lava & tail_under.
  - Vivid glowing orange-yellow ember pixels inside both head_front & head_side nostrils.
  - Rich burnished metallic gold_trim with dark-bronze bevel borders (zero wood-grain streaks).
  - Smooth stepped ivory horn_bone (no noisy horizontal stripes) and toasted-ivory claw_cream.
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


# --- R3 Calibrated Palettes ---
CRIM_INK  = hx("#36060B")
CRIM_DK   = hx("#5D0C14")
CRIM_MID  = hx("#84151D")
CRIM_HI   = hx("#AA2127")
CRIM_SPEC = hx("#C93836")
CRIM_PAL  = (CRIM_INK, CRIM_DK, CRIM_MID, CRIM_HI, CRIM_SPEC)

PURP_INK  = hx("#150B20")
PURP_DK   = hx("#221232")
PURP_MID  = hx("#311B46")
PURP_HI   = hx("#42275E")
PURP_SPEC = hx("#543576")
PURP_PAL  = (PURP_INK, PURP_DK, PURP_MID, PURP_HI, PURP_SPEC)

GOLD_INK  = hx("#6B3508")
GOLD_DK   = hx("#9D520F")
GOLD_MID  = hx("#D47E19")
GOLD_HI   = hx("#F3A82D")
GOLD_SPEC = hx("#FFD35A")
GOLD_PAL  = (GOLD_INK, GOLD_DK, GOLD_MID, GOLD_HI, GOLD_SPEC)

BONE_INK  = hx("#785B46")
BONE_DK   = hx("#AB8B70")
BONE_MID  = hx("#CEB094")
BONE_HI   = hx("#E6CDB2")
BONE_SPEC = hx("#F2E0CA")
BONE_PAL  = (BONE_INK, BONE_DK, BONE_MID, BONE_HI, BONE_SPEC)

CLAW_SHAD = hx("#7F634B")
CLAW_DK   = hx("#9B795D")
CLAW_MID  = hx("#B69374")
CLAW_HI   = hx("#CFAF8E")
CLAW_SPEC = hx("#DFC2A3")

WIN_INK   = hx("#290409")
WIN_DK    = hx("#410810")
WIN_MID   = hx("#5B0E18")
WIN_HI    = hx("#761621")
WIN_SPEC  = hx("#8F212B")
WIN_PAL   = (WIN_INK, WIN_DK, WIN_MID, WIN_HI, WIN_SPEC)

LAVA_CHAR = hx("#4A090C")
LAVA_RIM  = hx("#8F1A06")
LAVA_DEEP = hx("#C42E00")
LAVA_MID  = hx("#EA5200")
LAVA_HOT  = hx("#FF860F")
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
    Organic overlapping Hytale cellular dragon scale plates with stepped 2-3 value tones
    and subtle rounded bevels (soft organic scales, no harsh brick grid).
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
            if bh <= 2:
                tier = 1
            elif bh >= 7:
                tier = 3

            # Organic 4x4 cellular dither inside scale
            cl = hhash(x // 4, y // 4, seed + 41) % 11
            t = tier
            if cl <= 1:
                t = max(1, t - 1)
            elif cl >= 9:
                t = min(3, t + 1)

            # Soft rounded scale overlap (no hard brick corners)
            corner_dist = (1 if cx in (0, scale_w - 1) else 0) + (1 if cy in (0, scale_h - 1) else 0)
            if cy == scale_h - 1 or cx == scale_w - 1:
                t = max(0 if not soft_seam else 1, tier - 1)
            elif corner_dist == 2:
                t = max(1, tier - 1)
            elif cy == 0 and 1 <= cx <= scale_w - 2:
                t = min(4, max(3, tier + 1)) if tier >= 2 else 2
            elif cx == 0 and 1 <= cy <= scale_h - 2:
                t = max(t, 3 if tier >= 2 else 2)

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
            val = 2.15 + (0.42 - ty * 0.78 if top_light else 0.0)
            if smooth:
                val += (c4 - 0.5) * 0.40 + (c2 - 0.5) * 0.14
            else:
                val += (c2 - 0.5) * 0.55 + (c4 - 0.5) * 0.25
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
                            col = LAVA_HOT if d <= cr * 0.48 else LAVA_MID
                            self._put(nx, ny, 5, col, 0.92 * dim)
                        else:
                            is_hot = (hhash(nx, ny, seed + 91) % max(hot_prob, 2)) == 0
                            if is_hot and d <= max(0.50, cr * 0.60):
                                col = LAVA_CORE if (idx % 11 == 0 and hot_prob <= 2) else LAVA_HOT
                                self._put(nx, ny, 5, col, 0.90 * dim)
                            else:
                                self._put(nx, ny, 4, LAVA_MID, 0.80 * dim)
                    elif d <= rr:
                        self._put(nx, ny, 3, LAVA_DEEP, 0.52 * dim)
                    elif d <= chr_r - 0.4:
                        self._put(nx, ny, 2, LAVA_RIM, 0.15 * dim)
                    elif d <= chr_r:
                        self._put(nx, ny, 1, LAVA_CHAR, 0.0)


def sc_rgb(c: np.ndarray, f: float) -> np.ndarray:
    return np.clip(c.astype(np.float32) * f, 0, 255).astype(np.uint8)


def make_cellular_crimson_magma(seed: int, n_cells: int = 4, vein_density: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """
    64x64 organic Voronoi cellular crimson dragon scales with softer, thickness-varied
    warm amber-to-orange magma fissures (NO repeated 'Y' lightning sticks!).
    """
    w, h = 64, 64
    a = np.zeros((h, w, 3), dtype=np.uint8)
    e = np.zeros((h, w, 3), dtype=np.uint8)
    tones = [CRIM_INK, CRIM_DK, CRIM_MID, CRIM_HI, CRIM_SPEC]

    pts: list[tuple[float, float]] = []
    for r in range(n_cells):
        for c in range(n_cells):
            jx = ((hhash(c, r, seed * 17 + 3) % 64) / 100.0 + 0.18) * (w / n_cells)
            jy = ((hhash(c, r, seed * 29 + 7) % 64) / 100.0 + 0.18) * (h / n_cells)
            pts.append((c * (w / n_cells) + jx, r * (h / n_cells) + jy))

    for y in range(h):
        edge_y = min(y, h - 1 - y) / 6.0
        for x in range(w):
            edge_x = min(x, w - 1 - x) / 6.0
            edge_fade = min(1.0, min(edge_x, edge_y))

            wx = x + 1.8 * math.sin(y * 0.16 + seed) + ((hhash(x // 2, y // 2, seed + 5) % 3) - 1) * 0.55
            wy = y + 1.8 * math.cos(x * 0.16 - seed) + ((hhash(x // 2, y // 2, seed + 11) % 3) - 1) * 0.55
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
            junc = max(0.0, 3.2 - (d3 - d2)) * 0.36
            cell_on = (hhash(cid, seed, 901) % 7) >= 2
            w_mod = (0.75 + 0.35 * math.sin(x * 0.11 + y * 0.09 + seed) + junc * 0.85) * vein_density * edge_fade

            if cell_on and diff < 0.88 * w_mod:
                if junc > 0.55 and (hhash(x, y, seed + 33) % 3 == 0):
                    col = LAVA_HOT
                    em = 0.86
                else:
                    col = LAVA_MID
                    em = 0.72
                a[y, x] = col
                e[y, x] = sc_rgb(col, em * edge_fade)
            elif cell_on and diff < 1.65 * w_mod:
                a[y, x] = LAVA_DEEP
                e[y, x] = sc_rgb(LAVA_DEEP, 0.45 * edge_fade)
            elif cell_on and diff < 2.35 * w_mod:
                a[y, x] = LAVA_RIM
                e[y, x] = sc_rgb(LAVA_RIM, 0.14 * edge_fade)
            else:
                cb = (hhash(cid, seed, 613) % 3) - 1
                m4 = hhash(x // 4, y // 4, seed + 733) % 13
                t = 2 + cb
                if m4 <= 2:
                    t -= 1
                elif m4 >= 11:
                    t += 1
                if diff < 4.2:
                    t = min(t, 1)
                t = int(np.clip(t, 0, 3))
                a[y, x] = tones[t]
    return a, e


# ==============================================================================
# 1. Crimson Dragon Scales (64x64) + 6 Distinct Cellular Magma Scale Tiles
# ==============================================================================
a_crim_plain = draw_dragon_scales(64, 64, CRIM_PAL, seed=101, scale_w=16, scale_h=16, soft_seam=True, border=False)

magma_variants = {}
for idx_m, mname in enumerate([
    "crimson_magma",
    "crimson_magma_b",
    "crimson_magma_c",
    "crimson_magma_d",
    "crimson_magma_e",
    "crimson_magma_f",
]):
    ma, me = make_cellular_crimson_magma(seed=210 + idx_m * 37, n_cells=4, vein_density=0.92 if idx_m % 2 == 0 else 0.80)
    magma_variants[mname] = (ma, me)
    cov = float(np.mean(me.max(axis=2) > 25))
    print(f"  {mname}: magma_coverage={cov*100:.1f}%")


# ==============================================================================
# 2. Royal Obsidian-Purple Armor (64x64) & Faceted Dorsal Spine (64x64)
# ==============================================================================
a_purp = draw_dragon_scales(64, 64, PURP_PAL, seed=404, scale_w=16, scale_h=16, soft_seam=True, border=False)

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
# 3. Burnished Metallic Gold Trim (64x64) with Dark-Bronze Bevel Borders
# ==============================================================================
a_gold = np.zeros((64, 64, 3), dtype=np.uint8)
gold_tones = [GOLD_INK, GOLD_DK, GOLD_MID, GOLD_HI, GOLD_SPEC]
for y in range(64):
    edge_d = min(y, 63 - y)
    for x in range(64):
        if edge_d <= 3:
            t = 0
        elif edge_d <= 7:
            t = 1
        elif edge_d <= 12:
            t = 2
        elif 24 <= y <= 39:
            t = 4 if ((x + y) // 8) % 3 == 0 else 3
        else:
            t = 3 if ((x // 4 + y // 4) % 4) != 0 else 2
        a_gold[y, x] = gold_tones[t]


# ==============================================================================
# 4. Recessed Obsidian Pauldron Backplate (128x128) — Deep Stepped Royal Purple
# ==============================================================================
a_paul = draw_bevel_cluster(128, 128, PURP_PAL, seed=707, border=False, top_light=True, smooth=True)
a_paul[0:4, :] = PURP_INK; a_paul[-4:, :] = PURP_INK
a_paul[:, 0:4] = PURP_INK; a_paul[:, -4:] = PURP_INK
a_paul[4:7, 4:124] = PURP_HI; a_paul[4:124, 4:7] = PURP_HI
a_paul[-7:-4, 4:124] = PURP_DK; a_paul[4:124, -7:-4] = PURP_DK


# ==============================================================================
# 5. High-Res Chest V-Chevron Lava Ribs (128x128) — Clean Blood-Crimson + Bold Arms
#    (Removed unintended 1px vertical upward spikes!)
# ==============================================================================
a_chest = draw_dragon_scales(128, 128, CRIM_PAL, seed=808, scale_w=16, scale_h=16, stagger=True, soft_seam=True, border=False)
lc_chest = LavaCanvas(a_chest, margin=3)
# Clean symmetric central vertical sternum channel
lc_chest.paint_crack_path([(63, 6), (63, 121)], core_r=1.85, rim_r=3.10, char_r=4.3, dim=0.95, seed=81, taper_start=True, taper_end=True, straight_core=True)
lc_chest.paint_crack_path([(64, 6), (64, 121)], core_r=1.85, rim_r=3.10, char_r=4.3, dim=0.95, seed=81, taper_start=True, taper_end=True, straight_core=True)
# 4 crisp symmetric V-chevron ribs (zero vertical upward ticks!)
for idx, y_v in enumerate((28, 56, 84, 112)):
    y_out = max(8, y_v - 22)
    y_mid = (y_v + y_out) // 2
    lc_chest.paint_crack_path(
        [(63, y_v), (36, y_mid), (8, y_out)],
        core_r=1.55, rim_r=2.65, char_r=3.8, dim=0.94, seed=83 + idx, taper_end=True, straight_core=True,
    )
    lc_chest.paint_crack_path(
        [(64, y_v), (91, y_mid), (119, y_out)],
        core_r=1.55, rim_r=2.65, char_r=3.8, dim=0.94, seed=83 + idx, taper_end=True, straight_core=True,
    )


# ==============================================================================
# 6. High-Res Belly Scutes & Segmented Molten Plate Seams (128x128)
# ==============================================================================
a_belly = draw_dragon_scales(128, 128, CRIM_PAL, seed=909, scale_w=32, scale_h=20, stagger=False, soft_seam=True, border=False)
# Darken inner ventral plate shading for crisp contrast with thin golden-orange seams
for y in range(128):
    if (y % 20) in (18, 19):
        a_belly[y, :] = CRIM_INK
lc_belly = LavaCanvas(a_belly, margin=3)
lc_belly.paint_crack_path([(63, 4), (63, 123)], core_r=1.55, rim_r=2.65, char_r=3.8, dim=0.92, seed=91, taper_start=True, taper_end=True, straight_core=True)
lc_belly.paint_crack_path([(64, 4), (64, 123)], core_r=1.55, rim_r=2.65, char_r=3.8, dim=0.92, seed=91, taper_start=True, taper_end=True, straight_core=True)
for idx, y_rib in enumerate((19, 39, 59, 79, 99, 117)):
    lc_belly.paint_crack_path(
        [(63, y_rib), (34, y_rib - 5), (8, max(5, y_rib - 10))],
        core_r=1.15, rim_r=2.05, char_r=3.0, dim=0.90, seed=120 + idx, taper_end=True, straight_core=True,
    )
    lc_belly.paint_crack_path(
        [(64, y_rib), (93, y_rib - 5), (119, max(5, y_rib - 10))],
        core_r=1.15, rim_r=2.05, char_r=3.0, dim=0.90, seed=120 + idx, taper_end=True, straight_core=True,
    )


# ==============================================================================
# 7. High-Res Wing Membrane (256x256) — Stepped Blood-Crimson Cellular Plates +
#    Softer Thickness-Varied Warm Orange-to-Amber Magma Veins
# ==============================================================================
def make_wing_membrane() -> tuple[np.ndarray, np.ndarray]:
    w, h = 256, 256
    a = np.zeros((h, w, 3), dtype=np.uint8)
    e = np.zeros((h, w, 3), dtype=np.uint8)

    cols, rows = 9, 9
    pts: list[tuple[float, float]] = []
    for r in range(rows):
        for c in range(cols):
            jx = ((hhash(c, r, 311) % 68) / 100.0 + 0.16) * (w / cols)
            jy = ((hhash(c, r, 419) % 68) / 100.0 + 0.16) * (h / rows)
            pts.append((c * (w / cols) + jx, r * (h / rows) + jy))

    wing_tones = [WIN_INK, WIN_DK, WIN_MID, WIN_HI, WIN_SPEC]
    for y in range(h):
        vy = 1.0 - y / (h - 1)  # 1 at top (leading edge), 0 at bottom (scallop rim)
        for x in range(w):
            ux = x / (w - 1)
            wx = x + 3.2 * math.sin(y * 0.08 + x * 0.03) + ((hhash(x // 4, y // 4, 17) % 5) - 2) * 0.70
            wy = y + 3.2 * math.cos(x * 0.08 - y * 0.03) + ((hhash(x // 4, y // 4, 29) % 5) - 2) * 0.70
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
            junc = max(0.0, 4.2 - (d3 - d2)) * 0.30

            # Smooth darkening & thinning near bone outer edges & bottom scallop rim
            rim_fade = 1.0
            if vy < 0.24:
                rim_fade *= max(0.25, vy / 0.24)
            if vy > 0.90:
                rim_fade *= max(0.45, (1.0 - vy) / 0.10)
            if ux < 0.08:
                rim_fade *= max(0.45, ux / 0.08)
            if ux > 0.90:
                rim_fade *= max(0.35, (1.0 - ux) / 0.10)

            w_mod = (0.78 + 0.26 * math.sin(x * 0.055 + y * 0.048) + junc * 0.72) * rim_fade

            if diff < 1.05 * w_mod:
                is_junc_hot = junc > 0.42 and (hhash(x // 2, y // 2, 503) % 4 == 0)
                if junc > 0.70 and rim_fade > 0.72 and (hhash(x, y, 509) % 3 == 0):
                    col = LAVA_CORE
                elif is_junc_hot and rim_fade > 0.62:
                    col = LAVA_HOT
                else:
                    col = LAVA_MID
                a[y, x] = col
                e[y, x] = sc_rgb(col, 0.80 * rim_fade)
            elif diff < 2.05 * w_mod:
                a[y, x] = LAVA_DEEP
                e[y, x] = sc_rgb(LAVA_DEEP, 0.52 * rim_fade)
            elif diff < 3.10 * w_mod:
                a[y, x] = LAVA_RIM
                e[y, x] = sc_rgb(LAVA_RIM, 0.20 * rim_fade)
            else:
                cell_bias = (hhash(cid, 7, 613) % 3) - 1
                m4 = hhash(x // 4, y // 4, 733) % 13
                t = 2 + cell_bias
                if m4 <= 2:
                    t -= 1
                elif m4 >= 11:
                    t += 1
                # Subtle stepped crimson cellular bevels
                if vy < 0.24:
                    rim_t = (0.24 - vy) / 0.24
                    if (hhash(x // 4, y // 4, 811) % 100) / 100.0 < rim_t * 0.80:
                        t -= 1
                if diff < 6.0:
                    t = min(t, 1)
                t = int(np.clip(t, 0, 4))
                a[y, x] = wing_tones[t]

    a[0, :] = WIN_INK; a[-1, :] = WIN_INK; a[:, 0] = WIN_INK; a[:, -1] = WIN_INK
    e[0, :] = 0; e[-1, :] = 0; e[:, 0] = 0; e[:, -1] = 0
    return a, e


a_wing, e_wing = make_wing_membrane()
wing_lava_frac = float(np.mean(e_wing.max(axis=2) > 30))
print(f"  wing_membrane (256x256): magma_vein_coverage={wing_lava_frac*100:.1f}%")


# ==============================================================================
# 8. Head Side (64x64) & Head Front (32x32) — Deep Crimson + Glowing Ember Nostrils
# ==============================================================================
a_hs = draw_dragon_scales(64, 64, CRIM_PAL, seed=1010, scale_w=16, scale_h=16, soft_seam=True, border=False)
e_hs = np.zeros((64, 64, 3), dtype=np.uint8)
brow_mason = draw_dragon_scales(64, 12, PURP_PAL, seed=1011, scale_w=16, scale_h=10, soft_seam=True, border=False)
a_hs[0:10, :] = brow_mason[0:10, :]
a_hs[0, :] = PURP_HI
a_hs[10, :] = PURP_INK
# Vivid glowing orange-yellow ember pixels inside recessed side nostril (set back cleanly from front edge)
a_hs[10:16, 4:11] = PURP_INK
a_hs[11:15, 5:10] = LAVA_CHAR
a_hs[12:14, 6:9] = LAVA_MID
a_hs[12:14, 6:8] = LAVA_HOT
a_hs[13, 7] = LAVA_CORE
e_hs[12:14, 6:9] = sc_rgb(LAVA_MID, 0.90)
e_hs[12:14, 6:8] = LAVA_HOT
e_hs[13, 7] = LAVA_CORE

a_hf = draw_dragon_scales(32, 32, CRIM_PAL, seed=1111, scale_w=10, scale_h=10, soft_seam=True, border=False)
e_hf = np.zeros((32, 32, 3), dtype=np.uint8)
nasal_mason = draw_dragon_scales(32, 8, PURP_PAL, seed=1112, scale_w=10, scale_h=8, soft_seam=True, border=False)
a_hf[0:7, :] = nasal_mason[0:7, :]
a_hf[0, :] = PURP_HI
a_hf[7, :] = PURP_INK
# Vivid glowing orange-yellow ember nostrils tucked symmetrically under nasal ridge
for nx in (3, 23):
    a_hf[7:12, nx:nx + 6] = PURP_INK
    a_hf[8:11, nx + 1:nx + 5] = LAVA_DEEP
    a_hf[8:10, nx + 2:nx + 4] = LAVA_HOT
    a_hf[9, nx + 2] = LAVA_CORE
    e_hf[8:11, nx + 1:nx + 5] = sc_rgb(LAVA_DEEP, 0.85)
    e_hf[8:10, nx + 2:nx + 4] = LAVA_HOT
    e_hf[9, nx + 2] = LAVA_CORE


# ==============================================================================
# 9. Horns, Claws & Teeth — Clean Stepped Ivory (No Noisy Banding, No White Blowout)
# ==============================================================================
a_horn = np.zeros((32, 32, 3), dtype=np.uint8)
bone_tones = [BONE_INK, BONE_DK, BONE_MID, BONE_HI, BONE_SPEC]
for y in range(32):
    ty = y / 31.0
    for x in range(32):
        # Clean smooth top-to-bottom voxel cluster shading with subtle ridge bevels
        c4 = (hhash(x // 4, y // 4, 1212) % 100) / 100.0
        val = 3.1 - ty * 1.45 + (c4 - 0.5) * 0.24
        idx = int(np.clip(round(val), 1, 4))
        a_horn[y, x] = bone_tones[idx]
a_horn[-1, :] = BONE_DK
a_horn[0, :] = BONE_SPEC

# Warm toasted-ivory voxel-stepped claw shading (#EAD3BA -> #8F7259, zero pure-white blowout!)
a_claw = np.zeros((32, 32, 3), dtype=np.uint8)
for y in range(32):
    ty = y / 31.0
    for x in range(32):
        grad = 0.72 * (1.0 - ty) + 0.28 * (1.0 - x / 31.0)
        cl4 = ((hhash(x // 4, y // 4, 1313) % 100) / 100.0 - 0.5) * 0.06
        val = grad + cl4
        if val >= 0.78:
            a_claw[y, x] = CLAW_SPEC
        elif val >= 0.56:
            a_claw[y, x] = CLAW_HI
        elif val >= 0.34:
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
for y in range(128):
    if (y % 16) in (14, 15):
        a_tu[y, :] = CRIM_INK
lc_tu = LavaCanvas(a_tu, margin=2)
# Crisp thin golden-orange center seam + 7 transverse segmented chevron plate seams
lc_tu.paint_crack_path([(31, 4), (31, 123)], core_r=0.95, rim_r=1.75, char_r=2.55, dim=0.92, seed=151, taper_start=True, taper_end=True, straight_core=True)
lc_tu.paint_crack_path([(32, 4), (32, 123)], core_r=0.95, rim_r=1.75, char_r=2.55, dim=0.92, seed=151, taper_start=True, taper_end=True, straight_core=True)
for idx, yy in enumerate((15, 31, 47, 63, 79, 95, 111)):
    span = 26 if idx < 4 else 20
    lc_tu.paint_crack_path([(31, yy), (31 - span, yy + 3)], core_r=0.85, rim_r=1.55, char_r=2.3, dim=0.88, seed=160 + idx, taper_end=True, straight_core=True)
    lc_tu.paint_crack_path([(32, yy), (32 + span, yy + 3)], core_r=0.85, rim_r=1.55, char_r=2.3, dim=0.88, seed=160 + idx, taper_end=True, straight_core=True)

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
reg("crimson_magma",   72,  140, 64,  64,  *magma_variants["crimson_magma"])
reg("crimson_magma_b", 140, 140, 64,  64,  *magma_variants["crimson_magma_b"])
reg("obsidian_purple", 208, 140, 64,  64,  a_purp)
reg("spine_purple",    276, 140, 64,  64,  a_spine)
reg("tail_under",      344, 140, 64,  128, lc_tu.a, lc_tu.e)
reg("tooth_white",     412, 148, 32,  32,  a_tooth)
reg("mouth_dark",      448, 148, 32,  32,  a_mouth)
reg("scale_dummy",     412, 184, 16,  16,  a_dum)

reg("wing_membrane",   4,   248, 256, 256, a_wing, e_wing)
reg("crimson_magma_c", 268, 276, 64,  64,  *magma_variants["crimson_magma_c"])
reg("crimson_magma_d", 336, 276, 64,  64,  *magma_variants["crimson_magma_d"])
reg("crimson_magma_e", 268, 344, 64,  64,  *magma_variants["crimson_magma_e"])
reg("crimson_magma_f", 336, 344, 64,  64,  *magma_variants["crimson_magma_f"])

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
reg_path = os.path.join(TEX_DIR, "atlas_regions.json")

Image.fromarray(alb, "RGB").save(alb_path)
Image.fromarray(emi, "RGB").save(emi_path)
with open(reg_path, "w", encoding="utf-8") as f:
    json.dump(REGIONS, f, indent=2)

print(f"V2 R3 Atlas generated ({W}x{H}, RGB opaque)! Tiles: {len(REGIONS)}")
print(f"  Albedo: {alb_path}")
print(f"  Emit:   {emi_path}")
print(f"  JSON:   {reg_path}")
