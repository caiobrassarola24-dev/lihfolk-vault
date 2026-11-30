"""
Refined 1024x1024 PBR Albedo & Emissive Maps (Iteration 2) for the Magma Dragon Boss:
  - Wing Membrane: 92% rich velvety volcanic crimson dragon leather (#7B1F20 -> #481114 edges)
    with organic dark veins + ONLY 2-3 delicate branching fiery molten-orange lava cracks!
  - Basalt Stone Armor: Chiseled dark charcoal-slate blocks (#382C2E) with fine dark seams & subtle rare orange hairline embers.
  - Crimson Armor Plates: Rich dark volcanic blood-crimson plates (#842420) with subtle weathered stone variation & delicate ember veins.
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

    # Subtle vertical stretched leather striations (like real bat/dragon wing skin!)
    fibers = 0.5 + 0.5 * np.sin(xx * 72.0 + noise * 5.0) * np.cos(yy * 18.0 + noise * 3.0)
    # Dark edge vignette near spar attachment sides (x near 0 & 1) and top (y near 0)
    side_dark = 0.72 + 0.28 * np.sin(xx * math.pi)
    vert_warm = 0.70 + 0.35 * (yy ** 1.2)

    # Rich deep velvety volcanic crimson leather (matches ref_front / ref_left_side / ref_hero_34!)
    r = np.clip((0.46 + 0.22 * noise + 0.07 * fibers) * side_dark * vert_warm, 0.14, 0.76)
    g = np.clip((0.09 + 0.06 * noise + 0.02 * fibers) * side_dark * vert_warm, 0.03, 0.20)
    b = np.clip((0.09 + 0.05 * noise) * side_dark, 0.03, 0.16)

    # Subtle dark organic crackle creases across leather (non-glowing texture richness!)
    crease_img = Image.new("L", (size, size), 0)
    cdr = ImageDraw.Draw(crease_img)
    for _ in range(28):
        cx, cy = rng.uniform(0, size), rng.uniform(0, size)
        ang = rng.uniform(0, math.tau)
        pts = [(cx, cy)]
        for _s in range(rng.randint(5, 10)):
            ang += rng.uniform(-0.7, 0.7)
            cx += math.cos(ang) * rng.uniform(20, 48)
            cy += math.sin(ang) * rng.uniform(20, 48)
            pts.append((cx, cy))
        cdr.line(pts, fill=180, width=2)
    crease = np.array(crease_img.filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32) / 255.0

    # DELICATE, SPARSE, CRISP MOLTEN ORANGE-GOLD LAVA VEINS (ONLY 3 main cracks + lower tattered ember!)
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
            if depth > 1 and rng.rand() < 0.22:
                b_ang = ang + rng.choice([-1, 1]) * rng.uniform(0.55, 1.15)
                draw_crack(cx, cy, b_ang, length * rng.uniform(0.30, 0.50), max(1, width - 1), depth - 1)
        dr.line(pts, fill=255, width=max(1, int(width)))

    # Sparse iconic cracks matching REF wings: delicate branching magma veins inside crimson leather (NO neon rim outline!)
    draw_crack(0.18 * size, 0.25 * size, 0.85, 290, 3, depth=2)
    draw_crack(0.76 * size, 0.42 * size, 2.15, 320, 3, depth=2)
    draw_crack(0.14 * size, 0.72 * size, 0.14, 340, 3, depth=2)
    draw_crack(0.56 * size, 0.74 * size, -0.10, 320, 3, depth=2)

    vc = np.array(vein_img.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255.0
    vh = np.array(vein_img.filter(ImageFilter.GaussianBlur(5.0))).astype(np.float32) / 255.0
    vw = np.array(vein_img.filter(ImageFilter.GaussianBlur(14.0))).astype(np.float32) / 255.0

    # Deep saturated fiery orange -> gold core (NEVER washed-out pale yellow!)
    er = np.clip(vw * 0.50 + vh * 1.00 + vc * 1.00, 0.0, 1.0)
    eg = np.clip(vw * 0.08 + vh * 0.32 + vc * 0.72, 0.0, 1.0)
    eb = np.clip(vc * 0.12, 0.0, 1.0)

    ar = np.clip(r * (1.0 - 0.30 * crease) + er * 0.35, 0.0, 1.0)
    ag = np.clip(g * (1.0 - 0.30 * crease) + eg * 0.25, 0.0, 1.0)
    ab = np.clip(b * (1.0 - 0.30 * crease) + eb * 0.08, 0.0, 1.0)

    Image.fromarray((np.stack([ar, ag, ab], axis=-1) * 255).astype(np.uint8)).save(os.path.join(OUT_DIR, "wing_albedo.png"))
    Image.fromarray((np.stack([er, eg, eb], axis=-1) * 255).astype(np.uint8)).save(os.path.join(OUT_DIR, "wing_emissive.png"))


def make_stone_textures(prefix, base_rgb, crack_count=6, size=512):
    rng = np.random.RandomState(111 if prefix == "basalt" else 222)
    noise = _fbm(rng, size, (16, 48, 128))

    # Crisp dark stone-brick masonry joints
    seam_img = Image.new("L", (size, size), 0)
    sdr = ImageDraw.Draw(seam_img)
    step = size // 4
    for row in range(4):
        y = row * step
        sdr.line([(0, y), (size, y)], fill=175, width=3)
        off = (step // 2) if (row % 2 == 1) else 0
        for col in range(5):
            x = (col * step + off) % size
            sdr.line([(x, y), (x, y + step)], fill=160, width=3)
    seam = np.array(seam_img.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255.0

    # Subtle sparse hairline molten magma fractures (clean, NOT noisy!)
    cr_img = Image.new("L", (size, size), 0)
    dr = ImageDraw.Draw(cr_img)
    for _ in range(crack_count):
        cx, cy = rng.uniform(0, size), rng.uniform(0, size)
        ang = rng.uniform(0, math.tau)
        pts = [(cx, cy)]
        for _s in range(rng.randint(4, 7)):
            ang += rng.uniform(-0.6, 0.6)
            cx += math.cos(ang) * rng.uniform(16, 30)
            cy += math.sin(ang) * rng.uniform(16, 30)
            pts.append((cx, cy))
        dr.line(pts, fill=240, width=2)
    cc = np.array(cr_img.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255.0
    ch = np.array(cr_img.filter(ImageFilter.GaussianBlur(3.5))).astype(np.float32) / 255.0

    br, bg, bb = base_rgb
    var = 0.80 + 0.42 * noise
    ar = np.clip(br * var * (1.0 - 0.42 * seam) + ch * 0.32, 0.0, 1.0)
    ag = np.clip(bg * var * (1.0 - 0.42 * seam) + ch * 0.10, 0.0, 1.0)
    ab = np.clip(bb * var * (1.0 - 0.42 * seam) + ch * 0.02, 0.0, 1.0)

    er = np.clip(ch * 0.85 + cc * 1.0, 0.0, 1.0)
    eg = np.clip(ch * 0.25 + cc * 0.65, 0.0, 1.0)
    eb = np.clip(cc * 0.08, 0.0, 1.0)

    Image.fromarray((np.stack([ar, ag, ab], axis=-1) * 255).astype(np.uint8)).save(os.path.join(OUT_DIR, f"{prefix}_albedo.png"))
    Image.fromarray((np.stack([er, eg, eb], axis=-1) * 255).astype(np.uint8)).save(os.path.join(OUT_DIR, f"{prefix}_emissive.png"))


if __name__ == "__main__":
    make_wing_textures(1024)
    make_stone_textures("basalt", (0.29, 0.23, 0.25), crack_count=6, size=512)
    make_stone_textures("crimson_armor", (0.56, 0.18, 0.16), crack_count=5, size=512)
    print("Iter 2 refined textures generated in:", OUT_DIR)
