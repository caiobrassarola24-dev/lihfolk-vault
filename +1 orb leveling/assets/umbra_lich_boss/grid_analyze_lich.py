"""Measure exact 6-view bounding boxes and key landmark ratios of the Umbra Lich Boss reference sheet."""
import os
import numpy as np
from PIL import Image

REF = r"C:\Users\caiom\.gemini\antigravity\brain\1ec6da75-0612-44be-b083-ebc41a494420\.user_uploaded\media_1796064992453_1b2c74a2.jpg"
im = np.array(Image.open(REF).convert("RGB"))
H, W, _ = im.shape
print(f"Ref size: {W}x{H}")

pw, ph = W // 3, H // 2
names = ["FRONT", "LEFT_SIDE", "BACK", "RIGHT_SIDE", "TOP", "HERO_34"]
for idx, name in enumerate(names):
    r, c = divmod(idx, 3)
    crop = im[r*ph + 8:(r+1)*ph - 8, c*pw + 8:(c+1)*pw - 8]
    bg = np.median(crop[:20, :20].reshape(-1, 3), axis=0)
    dist = np.linalg.norm(crop.astype(np.float32) - bg, axis=2)
    mask = dist > 18.0
    ys, xs = np.where(mask)
    if len(xs) == 0:
        continue
    x0, x1 = xs.min(), xs.max()
    y0, y1 = ys.min(), ys.max()
    bw, bh = x1 - x0, y1 - y0
    ch, cw = crop.shape[:2]
    print(f"{name:10s}: bbox_norm X=[{x0/cw:.3f}..{x1/cw:.3f}] Y_top=[{y0/ch:.3f}..{y1/ch:.3f}]  W/H={bw/bh:.3f}  (px {bw}x{bh})")
