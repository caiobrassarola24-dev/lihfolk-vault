"""
Overlay a calibrated 20x20 coordinate grid (0.00..1.00, 0.05 ticks) over ALL 6 reference views
and extract exact silhouette bounding boxes, aspect ratios, and cross-section measurements!
"""
import os
import numpy as np
from PIL import Image, ImageDraw

REF_PATH = r"C:\Users\caiom\.gemini\antigravity\brain\1ec6da75-0612-44be-b083-ebc41a494420\.user_uploaded\media_1796054617707_9736d073.jpg"
OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\magma_dragon_boss\grid_analysis"
os.makedirs(OUT_DIR, exist_ok=True)

im = Image.open(REF_PATH).convert("RGB")
W, H = im.size
print(f"Reference sheet size: {W}x{H}")

# Locate exact black divider lines separating the 3x2 panels!
arr = np.array(im)
# Top row vs bottom row horizontal divider around H//2
row_means = arr.mean(axis=(1, 2))
mid_y = H // 2
h_div = int(np.argmin(row_means[mid_y - 30 : mid_y + 30]) + mid_y - 30)

# Top row vertical dividers (3 panels: Front, Left Side, Back)
top_col_means = arr[:h_div].mean(axis=(0, 2))
v1_top = int(np.argmin(top_col_means[W // 3 - 30 : W // 3 + 30]) + W // 3 - 30)
v2_top = int(np.argmin(top_col_means[2 * W // 3 - 30 : 2 * W // 3 + 30]) + 2 * W // 3 - 30)

# Bottom row vertical dividers (3 panels: Right Side, Top, Hero 3/4)
bot_col_means = arr[h_div + 4 :].mean(axis=(0, 2))
v1_bot = int(np.argmin(bot_col_means[W // 3 - 30 : W // 3 + 30]) + W // 3 - 30)
v2_bot = int(np.argmin(bot_col_means[2 * W // 3 - 60 : 2 * W // 3 + 60]) + 2 * W // 3 - 60)

print(f"Detected dividers: h_div={h_div} | top v=({v1_top}, {v2_top}) | bot v=({v1_bot}, {v2_bot})")

panels = [
    ("front",      (0,      0,      v1_top, h_div)),
    ("left_side",  (v1_top, 0,      v2_top, h_div)),
    ("back",       (v2_top, 0,      W,      h_div)),
    ("right_side", (0,      h_div,  v1_bot, H)),
    ("top",        (v1_bot, h_div,  v2_bot, H)),
    ("hero_34",    (v2_bot, h_div,  W,      H)),
]

S = 680  # Crisp upscaled square grid view per panel for exact coordinate reading!


def draw_grid_panel(crop_im, name):
    # Preserve exact aspect ratio inside SxS canvas, or scale directly with grid in normalized [0..1] panel space!
    cw, ch = crop_im.size
    # Detect foreground dragon silhouette vs dark charcoal studio background (~30,30,34)
    ca = np.array(crop_im).astype(np.float32)
    bg = np.median(ca[:12, :12], axis=(0, 1))
    dist = np.sqrt(((ca - bg) ** 2).sum(axis=2))
    # Ignore 4px border frame
    mask = np.zeros((ch, cw), bool)
    mask[4 : ch - 4, 4 : cw - 4] = dist[4 : ch - 4, 4 : cw - 4] > 22.0
    ys, xs = np.where(mask)
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    bw, bh = x1 - x0, y1 - y0
    print(f"  [{name:10s}] panel={cw}x{ch} | dragon bbox x={x0}..{x1} ({x0/cw:.3f}..{x1/cw:.3f}), y={y0}..{y1} ({y0/ch:.3f}..{y1/ch:.3f}) | W/H aspect={bw/bh:.3f}")

    # Normalize into a clean 10-unit tall world-height grid (y=0.0 at ground/bottom of dragon, y=10.0 at top of dragon!)
    # That way EVERY view shares the EXACT SAME metric unit scale!
    # Keep original aspect ratio!
    scale = (S - 80) / max(cw, ch)
    nw, nh = int(round(cw * scale)), int(round(ch * scale))
    ox, oy = (S - nw) // 2, (S - nh) // 2
    canvas = Image.new("RGB", (S, S), (18, 18, 22))
    resized = crop_im.resize((nw, nh), Image.LANCZOS)
    canvas.paste(resized, (ox, oy))

    # Map dragon bbox into canvas coords
    bx0, bx1 = ox + x0 * scale, ox + x1 * scale
    by0, by1 = oy + y0 * scale, oy + y1 * scale
    b_cx = (bx0 + bx1) * 0.5
    b_h = by1 - by0
    # 1 grid unit = b_h / 10.0 (so dragon total height in FRONT/SIDE/BACK = EXACTLY 10.00 units!)
    u_px = b_h / 10.0

    # Overlay semi-transparent calibrated grid anchored at dragon's ground line (Z = 0 at by1) & centerline (X = 0 at b_cx)!
    overlay = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(overlay)

    # Vertical grid lines from -8 to +8 units around center b_cx (every 0.5 units minor, 1.0 units major)
    for k in range(-16, 17):
        gx = b_cx + k * 0.5 * u_px
        if gx < 0 or gx >= S:
            continue
        is_zero = (k == 0)
        is_maj = (k % 2 == 0)
        col = (255, 80, 80, 170) if is_zero else ((0, 235, 255, 115) if is_maj else (0, 235, 255, 45))
        dr.line([(gx, 0), (gx, S)], fill=col, width=2 if is_zero else 1)
        if is_maj:
            dr.text((gx + 2, 4), f"{k//2:+d}", fill=(0, 255, 255, 230))
            dr.text((gx + 2, S - 16), f"{k//2:+d}", fill=(0, 255, 255, 230))

    # Horizontal grid lines from -1 to +11 units measured UP from ground line (by1 = Z=0.0, by0 = Z=10.0)!
    for k in range(-2, 23):
        gy = by1 - k * 0.5 * u_px
        if gy < 0 or gy >= S:
            continue
        is_zero = (k == 0)
        is_top = (k == 20)
        is_maj = (k % 2 == 0)
        col = (80, 255, 100, 190) if is_zero else ((255, 220, 40, 150) if is_top else ((255, 220, 40, 105) if is_maj else (255, 220, 40, 42)))
        dr.line([(0, gy), (S, gy)], fill=col, width=2 if (is_zero or is_top) else 1)
        if is_maj:
            dr.text((4, gy - 12), f"Z={k//2}", fill=(255, 235, 90, 240))
            dr.text((S - 34, gy - 12), f"{k//2}", fill=(255, 235, 90, 240))

    # Draw exact silhouette bounding box in bright magenta
    dr.rectangle([bx0, by0, bx1, by1], outline=(255, 60, 220, 180), width=1)
    dr.rectangle([45, 20, 260, 44], fill=(0, 0, 0, 180))
    dr.text((52, 26), f"{name.upper()} (W={bw/bh*10:.2f}u, H=10.0u)", fill=(255, 255, 255, 255))

    out_im = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")
    out_im.save(os.path.join(OUT_DIR, f"grid_{name}.png"))

    # Also save clean binary silhouette mask for automated IoU overlap verification later!
    sil_im = Image.fromarray((mask * 255).astype(np.uint8))
    sil_im.save(os.path.join(OUT_DIR, f"mask_{name}.png"))
    return out_im


grid_ims = []
for nm, box in panels:
    crop = im.crop(box)
    grid_ims.append(draw_grid_panel(crop, nm))

# Assemble full 3x2 gridded overview sheet!
sheet = Image.new("RGB", (S * 3, S * 2), (10, 10, 14))
for idx, gim in enumerate(grid_ims):
    r, c = divmod(idx, 3)
    sheet.paste(gim, (c * S, r * S))
sheet.save(os.path.join(OUT_DIR, "REF_GRID_6VIEWS.png"))
print("Saved calibrated grid images in:", OUT_DIR)
