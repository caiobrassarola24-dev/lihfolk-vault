"""
High-Detail Hytale / Minecraft Dungeons Pixel-Art Atlas Engine (V2) for +1 Orbit Ocean Pets.
Eliminates ALL flat smooth squares by authoring authentic 16x16 / 32x32 hand-crafted pixel-cluster
materials (scales, carved stone, hammered gold, ribbed belly, coral pores, faceted crystal, organic skin)
with crisp 1px top highlight bevels, dark AO bottom/side rims, and zero blurry interpolation!
"""
import os
import json
import math
import numpy as np
from PIL import Image, ImageDraw

PETS_ROOT = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\pets"


def hx(s):
    s = s.lstrip("#")
    return np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.uint8)


def hhash(x, y, seed=1):
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFF


class AtlasBuilder:
    def __init__(self, tex_dir, size=512):
        self.tex_dir = tex_dir
        os.makedirs(tex_dir, exist_ok=True)
        self.W = size
        self.H = size
        self.alb = np.zeros((size, size, 3), dtype=np.uint8)
        self.emi = np.zeros((size, size, 3), dtype=np.uint8)
        self.regions = {}
        self.tile_px = {}

    def reg(self, name, x, y, w, h, a, e=None):
        self.alb[y:y + h, x:x + w] = a
        if e is not None:
            self.emi[y:y + h, x:x + w] = e
        pu, pv = 0.45 / self.W, 0.45 / self.H
        self.regions[name] = [x / self.W + pu, 1.0 - (y + h) / self.H + pv, (x + w) / self.W - pu, 1.0 - y / self.H - pv]
        self.tile_px[name] = (w, h)

    def make_pix(self, w, h, pal, seed=1, top_light=True, border=None, grain=0.85, cell=4, pattern="brick"):
        """
        Rich Hytale/Blockbench pixel-art tile authored at native 16x16 (for 64x64) -> 4x Nearest Neighbor!
        Every single pixel block has genuine tonal texture, micro-cracks, scales, ribs or hammered bevels!
        """
        gw = max(8, w // cell)
        gh = max(8, h // cell)
        grid = np.zeros((gh, gw, 3), dtype=np.uint8)
        n_c = len(pal)

        for y in range(gh):
            ty = y / max(gh - 1, 1)
            for x in range(gw):
                tx = x / max(gw - 1, 1)
                n1 = (hhash(x, y, seed) % 100) / 100.0
                n2 = (hhash(x // 2, y // 2, seed + 37) % 100) / 100.0
                val = 0.50
                if top_light:
                    val += (0.5 - ty) * 0.36
                val += ((n1 - 0.5) * 0.34 + (n2 - 0.5) * 0.22) * grain

                if pattern == "brick":
                    # Carved voxel masonry / armor plate micro-seams & bevels
                    if y in (0, 1): val += 0.24
                    if y == gh - 1: val -= 0.30
                    if x == 0 or x == gw - 1: val -= 0.18
                    if y == gh // 2 and (x % 4 != 0): val -= 0.22
                    if y == gh // 2 + 1 and (x % 4 != 0): val += 0.12
                    if ((x + (y // 4) * 3) % 6 == 0) and (2 < y < gh - 2): val -= 0.16
                elif pattern == "scale":
                    # Overlapping aquatic / reptile pixel-art scales!
                    sx = (x + (y // 4) * 2) % 4
                    sy = y % 4
                    if sy == 3 or (sx == 0 and sy >= 2): val -= 0.30
                    elif sy == 0 and sx in (1, 2): val += 0.22
                elif pattern == "rib":
                    # Segmented horizontal belly / shell / tentacle ribs!
                    ry = y % 4
                    if ry == 0: val += 0.24
                    elif ry == 3: val -= 0.32
                    if x in (0, gw - 1): val -= 0.22
                elif pattern == "metal":
                    # Hammered antique gold / bronze with crisp highlight glint & dark engraved inner groove!
                    if y == 0 or x == 0: val += 0.28
                    if y == gh - 1 or x == gw - 1: val -= 0.34
                    if (x == 2 or x == gw - 3) and (2 <= y <= gh - 3): val -= 0.18
                    if (y == 2 or y == gh - 3) and (2 <= x <= gw - 3): val -= 0.18
                    if (x + y) in (5, 6, 7) and (2 < x < gw - 3): val += 0.24
                elif pattern == "coral":
                    # Porous organic voxel coral / sponge speckles!
                    if (hhash(x, y, seed + 99) % 7) == 0: val -= 0.34
                    elif (hhash(x, y, seed + 131) % 8) == 0: val += 0.26
                    if y == 0: val += 0.22
                    if y == gh - 1: val -= 0.28
                elif pattern == "crystal":
                    # Faceted glowing crystal diagonal shimmer!
                    d = abs((x - gw * 0.35) + (y - gh * 0.35))
                    if d < 2.2: val += 0.38
                    elif d > 6.5: val -= 0.28
                    if x == 0 or y == 0: val += 0.20
                    if x == gw - 1 or y == gh - 1: val -= 0.26
                elif pattern == "organic":
                    # Soft mottled amphibian/cephalopod skin with crisp dark pixel edge AO!
                    if y == 0: val += 0.18
                    if y == gh - 1: val -= 0.24
                    if x == 0 or x == gw - 1: val -= 0.14
                    if (hhash(x // 2, y // 2, seed + 71) % 6) == 0: val += 0.16

                idx = int(np.clip(round(val * (n_c - 1)), 0, n_c - 1))
                grid[y, x] = pal[idx]

        if border is not None:
            dk, hi = border
            grid[0, :] = hi
            grid[-1, :] = dk
            grid[:, 0] = dk
            grid[:, -1] = dk
            # Crisp inner corner bevel highlights
            grid[1, 1] = hi
            grid[1, -2] = hi

        return np.array(Image.fromarray(grid, "RGB").resize((w, h), Image.NEAREST))

    def make_eye_tile(self, bg_hex, iris_dk="#129EB0", iris_hi="#38E5F0", glow_c="#75FAFF", pupil_hex="#081420", furious=False):
        ey_a = np.zeros((16, 16, 3), dtype=np.uint8)
        ey_e = np.zeros((16, 16, 3), dtype=np.uint8)
        ey_a[:, :] = hx(bg_hex)
        ey_a[1:15, 2:14] = hx("#0A0C18")
        ey_a[2:14, 1:15] = hx("#0A0C18")
        if furious:
            ey_a[4:13, 2:14] = hx(iris_dk); ey_e[4:13, 2:14] = hx(iris_dk)
            ey_a[5:11, 4:12] = hx(iris_hi); ey_e[5:11, 4:12] = hx(iris_hi)
            ey_a[6:10, 6:10] = hx(glow_c);  ey_e[6:10, 6:10] = hx(glow_c)
        else:
            ey_a[2:14, 3:13] = hx(iris_dk)
            ey_a[3:13, 4:12] = hx(iris_hi); ey_e[3:13, 4:12] = hx(iris_dk)
            ey_a[5:11, 5:11] = hx(pupil_hex)
            ey_a[11:13, 4:12] = hx(glow_c); ey_e[11:13, 4:12] = hx(iris_hi)
            ey_a[3:7, 4:8] = hx("#FFFFFF"); ey_e[3:7, 4:8] = hx("#C8FCFF")
            ey_a[10:12, 10:12] = hx("#D6FEFF"); ey_e[10:12, 10:12] = hx(iris_hi)
        a32 = np.array(Image.fromarray(ey_a, "RGB").resize((32, 32), Image.NEAREST))
        e32 = np.array(Image.fromarray(ey_e, "RGB").resize((32, 32), Image.NEAREST))
        return a32, e32

    def make_gem_tile(self, pal, emit_scale=0.68):
        ga = np.zeros((32, 32, 3), dtype=np.uint8)
        ge = np.zeros((32, 32, 3), dtype=np.uint8)
        for y in range(32):
            for x in range(32):
                if x < 16 and y < 16:
                    c = pal[min(3, len(pal) - 1)]
                elif x >= 16 and y < 16:
                    c = pal[min(2, len(pal) - 1)]
                elif x < 16:
                    c = pal[min(2, len(pal) - 1)]
                else:
                    c = pal[1]
                if abs(x - 16) + abs(y - 16) < 6:
                    c = pal[-1]
                if x in (0, 31) or y in (0, 31):
                    c = pal[0]
                ga[y, x] = c
                ge[y, x] = (c.astype(np.float32) * emit_scale).astype(np.uint8)
        return ga, ge

    def save(self, prefix):
        alb_p = os.path.join(self.tex_dir, f"{prefix}_albedo.png")
        emi_p = os.path.join(self.tex_dir, f"{prefix}_emit.png")
        reg_p = os.path.join(self.tex_dir, "atlas_regions.json")
        Image.fromarray(self.alb, "RGB").resize((self.W * 2, self.H * 2), Image.NEAREST).save(alb_p)
        Image.fromarray(self.emi, "RGB").resize((self.W * 2, self.H * 2), Image.NEAREST).save(emi_p)
        with open(reg_p, "w", encoding="utf-8") as f:
            json.dump({"regions": self.regions, "tile_px": self.tile_px}, f, indent=2)
        return alb_p, emi_p, reg_p


def compose_turnaround(out_dir, ren_dir, pet_name, ref_path, suffix="v2"):
    pw, ph = 768, 640
    sheet = Image.new("RGB", (pw * 2, ph * 3), (18, 17, 24))
    draw = ImageDraw.Draw(sheet)
    order = [("iso", 0, 0), ("front", 1, 0), ("sideL", 0, 1), ("back", 1, 1), ("sideR", 0, 2), ("top", 1, 2)]
    for nm, gx, gy in order:
        im = Image.open(os.path.join(ren_dir, f"{pet_name}_{nm}.png")).convert("RGB")
        sheet.paste(im, (gx * pw, gy * ph))
    lc = (70, 68, 84)
    draw.line([(pw, 0), (pw, ph * 3)], fill=lc, width=4)
    draw.line([(0, ph), (pw * 2, ph)], fill=lc, width=4)
    draw.line([(0, ph * 2), (pw * 2, ph * 2)], fill=lc, width=4)
    sheet_path = os.path.join(out_dir, f"sheet_{pet_name}_{suffix}.png")
    sheet.save(sheet_path)

    ref = Image.open(ref_path).convert("RGB")
    ref_r = ref.resize((sheet.width, int(ref.height * sheet.width / ref.width)), Image.LANCZOS)
    th = max(ref_r.height, sheet.height)
    sbs = Image.new("RGB", (ref_r.width + sheet.width + 24, th), (12, 11, 16))
    sbs.paste(ref_r, (0, (th - ref_r.height) // 2))
    sbs.paste(sheet, (ref_r.width + 24, (th - sheet.height) // 2))
    sbs_path = os.path.join(out_dir, f"side_by_side_{pet_name}_{suffix}.png")
    sbs.save(sbs_path)
    return sheet_path, sbs_path
