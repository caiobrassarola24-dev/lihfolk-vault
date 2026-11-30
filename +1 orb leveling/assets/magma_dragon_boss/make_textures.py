"""
High-Contrast Volcanic Chiseled Stone & Velvety Magma-Veined Wing Textures (V2 Iter 2):
  - basalt_albedo/emissive: Crisp high-contrast beveled volcanic stone masonry tiles with warm edge
    highlights, dark mortar recesses & sparse fiery orange molten fissures!
  - crimson_armor_albedo/emissive: Deep weathered blood-crimson beveled armor tiles with dark seams & glowing lava cracks!
  - wing_albedo/emissive: Rich velvety volcanic crimson dragon leather with dark border depth, organic
    wrinkles & crisp sparse branching orange-gold lava veins!
"""
import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\magma_dragon_boss\textures"
os.makedirs(OUT_DIR, exist_ok=True)


def _fbm(rng, size, freqs=(16, 48, 128)):
    acc = np.zeros((size, size), np.float32)
    w_sum = 0.0
    for idx, f in enumerate(freqs):
        w = 0.55 ** idx
        arr = rng.randn(f, f).astype(np.float32)
        arr = (arr - arr.min()) / (arr.max() - arr.min() + 1e-6)
        im = Image.fromarray((arr * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC)
        acc += (np.array(im).astype(np.float32) / 255.0) * w
        w_sum += w
    return acc / w_sum


def make_wing_textures(size=1024):
    rng = np.random.RandomState(77)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    noise = _fbm(rng, size, (12, 36, 110, 240))

    fibers = 0.5 + 0.5 * np.sin(xx * 68.0 + noise * 5.2) * np.cos(yy * 18.0 + noise * 3.0)
    side_dark = 0.68 + 0.32 * np.sin(xx * math.pi)
    vert_warm = 0.72 + 0.34 * (yy ** 1.15)

    r = np.clip((0.50 + 0.24 * noise + 0.07 * fibers) * side_dark * vert_warm, 0.16, 0.80)
    g = np.clip((0.10 + 0.06 * noise + 0.02 * fibers) * side_dark * vert_warm, 0.03, 0.22)
    b = np.clip((0.10 + 0.05 * noise) * side_dark, 0.03, 0.18)

    crease_img = Image.new("L", (size, size), 0)
    cdr = ImageDraw.Draw(crease_img)
    for _ in range(34):
        cx, cy = rng.uniform(0, size), rng.uniform(0, size)
        ang = rng.uniform(0, math.tau)
        pts = [(cx, cy)]
        for _s in range(rng.randint(5, 10)):
            ang += rng.uniform(-0.7, 0.7)
            cx += math.cos(ang) * rng.uniform(18, 44)
            cy += math.sin(ang) * rng.uniform(18, 44)
            pts.append((cx, cy))
        cdr.line(pts, fill=190, width=2)
    crease = np.array(crease_img.filter(ImageFilter.GaussianBlur(1.4))).astype(np.float32) / 255.0

    vein_img = Image.new("L", (size, size), 0)
    dr = ImageDraw.Draw(vein_img)

    def draw_crack(x0, y0, ang, length, width, depth):
        if depth <= 0 or length < 30:
            return
        steps = max(4, int(length / 26))
        cx, cy = x0, y0
        pts = [(cx, cy)]
        for _s in range(steps):
            ang += rng.uniform(-0.48, 0.48)
            step_l = length / steps
            cx += math.cos(ang) * step_l
            cy += math.sin(ang) * step_l
            pts.append((cx, cy))
            if depth > 1 and rng.rand() < 0.24:
                b_ang = ang + rng.choice([-1, 1]) * rng.uniform(0.55, 1.15)
                draw_crack(cx, cy, b_ang, length * rng.uniform(0.30, 0.50), max(1, width - 1), depth - 1)
        dr.line(pts, fill=255, width=max(1, int(width)))

    draw_crack(0.18 * size, 0.24 * size, 0.88, 300, 3, depth=2)
    draw_crack(0.76 * size, 0.40 * size, 2.15, 330, 3, depth=2)
    draw_crack(0.14 * size, 0.72 * size, 0.12, 360, 4, depth=2)
    draw_crack(0.56 * size, 0.74 * size, -0.08, 340, 4, depth=2)

    vc = np.array(vein_img.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255.0
    vh = np.array(vein_img.filter(ImageFilter.GaussianBlur(5.5))).astype(np.float32) / 255.0
    vw = np.array(vein_img.filter(ImageFilter.GaussianBlur(15.0))).astype(np.float32) / 255.0

    er = np.clip(vw * 0.50 + vh * 1.00 + vc * 1.00, 0.0, 1.0)
    eg = np.clip(vw * 0.08 + vh * 0.34 + vc * 0.76, 0.0, 1.0)
    eb = np.clip(vc * 0.14, 0.0, 1.0)

    ar = np.clip(r * (1.0 - 0.32 * crease) + er * 0.38, 0.0, 1.0)
    ag = np.clip(g * (1.0 - 0.32 * crease) + eg * 0.26, 0.0, 1.0)
    ab = np.clip(b * (1.0 - 0.32 * crease) + eb * 0.08, 0.0, 1.0)

    Image.fromarray((np.stack([ar, ag, ab], axis=-1) * 255).astype(np.uint8)).save(os.path.join(OUT_DIR, "wing_albedo.png"))
    Image.fromarray((np.stack([er, eg, eb], axis=-1) * 255).astype(np.uint8)).save(os.path.join(OUT_DIR, "wing_emissive.png"))


def make_chiseled_masonry_textures(prefix, base_rgb, glow_ratio=0.22, size=512):
    """Crisp beveled volcanic ashlar stone tiles with per-brick shade variation, warm bevel edge catchlight,
    dark mortar grooves & glowing molten magma veins tucked inside selected mortar joints!
    """
    rng = np.random.RandomState(303 if prefix == "basalt" else 404)
    noise = _fbm(rng, size, (24, 64, 160))

    cols_n, rows_n = 6, 6
    bw, bh = size // cols_n, size // rows_n

    tile_val = np.ones((size, size), np.float32)
    edge_hi = np.zeros((size, size), np.float32)
    seam_img = Image.new("L", (size, size), 0)
    glow_img = Image.new("L", (size, size), 0)
    sdr = ImageDraw.Draw(seam_img)
    gdr = ImageDraw.Draw(glow_img)

    for r_i in range(rows_n):
        y0 = r_i * bh
        y1 = min(size, y0 + bh)
        off = (bw // 2) if (r_i % 2 == 1) else 0
        for c_i in range(-1, cols_n + 1):
            x0 = c_i * bw + off
            x1 = x0 + bw
            cx0, cx1 = max(0, x0), min(size, x1)
            if cx1 <= cx0:
                continue
            # Per-brick tonal variation (gives authentic chiseled voxel stone block richness!)
            shade = rng.uniform(0.76, 1.24)
            tile_val[y0:y1, cx0:cx1] = shade
            # Subtle lighter top/left bevel highlight inside each stone brick!
            if y0 + 5 < y1:
                edge_hi[y0 + 3 : y0 + 7, cx0:cx1] = 0.22
            if cx0 + 5 < cx1:
                edge_hi[y0:y1, cx0 + 3 : cx0 + 6] = np.maximum(edge_hi[y0:y1, cx0 + 3 : cx0 + 6], 0.16)

            # Dark mortar recess around brick
            sdr.rectangle([x0, y0, x1, y1], outline=235, width=4)
            # Selected mortar seams glow with molten orange magma!
            if rng.rand() < glow_ratio:
                gdr.line([(x0 + 4, y0), (x1 - 4, y0)], fill=245, width=3)
            if rng.rand() < glow_ratio * 0.85:
                gdr.line([(x0, y0 + 4), (x0, y1 - 4)], fill=235, width=3)

    seam = np.array(seam_img.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255.0
    gc = np.array(glow_img.filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32) / 255.0
    gh = np.array(glow_img.filter(ImageFilter.GaussianBlur(4.2))).astype(np.float32) / 255.0

    br, bg, bb = base_rgb
    mod = tile_val * (0.82 + 0.36 * noise)
    ar = np.clip((br * mod + edge_hi * 0.18) * (1.0 - 0.62 * seam) + gh * 0.45, 0.0, 1.0)
    ag = np.clip((bg * mod + edge_hi * 0.13) * (1.0 - 0.62 * seam) + gh * 0.14, 0.0, 1.0)
    ab = np.clip((bb * mod + edge_hi * 0.11) * (1.0 - 0.62 * seam) + gh * 0.02, 0.0, 1.0)

    er = np.clip(gh * 0.90 + gc * 1.00, 0.0, 1.0)
    eg = np.clip(gh * 0.28 + gc * 0.70, 0.0, 1.0)
    eb = np.clip(gc * 0.10, 0.0, 1.0)

    Image.fromarray((np.stack([ar, ag, ab], axis=-1) * 255).astype(np.uint8)).save(os.path.join(OUT_DIR, f"{prefix}_albedo.png"))
    Image.fromarray((np.stack([er, eg, eb], axis=-1) * 255).astype(np.uint8)).save(os.path.join(OUT_DIR, f"{prefix}_emissive.png"))


if __name__ == "__main__":
    make_wing_textures(1024)
    make_chiseled_masonry_textures("basalt", (0.28, 0.22, 0.24), glow_ratio=0.22, size=512)
    make_chiseled_masonry_textures("crimson_armor", (0.56, 0.18, 0.16), glow_ratio=0.20, size=512)
    print("V2 Iter 2 chiseled masonry & wing textures generated in:", OUT_DIR)
