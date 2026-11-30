"""Extract and calibrate the 6 turnaround views of the Umbra Lich reference sheet.

Crops the 6 panels from the 1024x682 concept sheet, scales uniformly by 1.30x into
DEFAULT_WINDOWS-compatible canvases (removing the bottom-right R6 scale dummy in hero),
extracts clean foreground masks preserving dark gothic cloak recesses + thin chains/fingers,
and builds lich_reference.npz + lich-reference-grid.png.
"""
from pathlib import Path
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, os.environ.get('PET_TOOLKIT', str(Path(__file__).resolve().parents[2] / 'scripts')))
import ref_sheet

RAW_BOXES = {
    'front': (2,   2,   339, 338),
    'left':  (343, 2,   680, 338),
    'back':  (684, 2,  1022, 338),
    'right': (2,   342, 339, 680),
    'top':   (343, 342, 680, 680),
    'hero':  (684, 342, 1022, 680),
}

# Match lod_optimize.DEFAULT_WINDOWS so all renders stay perfectly framed and centered.
TARGET_SIZES = {
    'front': (520, 460),
    'left':  (560, 460),
    'back':  (520, 460),
    'right': (560, 460),
    'top':   (520, 520),
    'hero':  (580, 480),
}
SCALE = 1.30


def lich_foreground_mask(rgb, name):
    """Extract clean single-component silhouette on dark-charcoal studio backdrop."""
    bg = ref_sheet.estimate_bg_color(rgb)
    f = rgb.astype('float32')
    diff = np.linalg.norm(f - bg[None, None, :], axis=2)
    r, g, b = f[:, :, 0], f[:, :, 1], f[:, :, 2]
    chroma = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
    # Dark gothic purple robes still carry purple chroma or darker/lighter contrast vs backdrop.
    mask = (diff >= 14.5) | ((chroma >= 11.0) & (diff >= 9.0))
    # Suppress border noise (2px frame edges).
    mask[:3, :] = False
    mask[-3:, :] = False
    mask[:, :3] = False
    mask[:, -3:] = False
    # Remove the tiny white R6 scale dummy in the lower-right corner of the hero panel.
    if name == 'hero':
        h, w = mask.shape
        y0, x0, x1 = int(h * 0.84), int(w * 0.62), int(w * 0.78)
        sub_r, sub_g, sub_b = r[y0:, x0:x1], g[y0:, x0:x1], b[y0:, x0:x1]
        mask[y0:, x0:x1] &= ~((sub_r > 120) & (sub_g > 120) & (sub_b > 120) & (np.abs(sub_r - sub_b) < 28))
    mask = ndi.binary_closing(mask, iterations=2)
    mask = ndi.binary_opening(mask, iterations=1)
    pieces, n = ndi.label(mask)
    if n == 0:
        raise RuntimeError(f"Empty mask for view {name}")
    counts = np.bincount(pieces.ravel())
    counts[0] = 0
    # Keep the main body PLUS any thin dangling chain piece within 18px of the main component.
    main_lbl = int(counts.argmax())
    main = pieces == main_lbl
    near_main = ndi.binary_dilation(main, iterations=16)
    keep = main.copy()
    for lbl in range(1, n + 1):
        if lbl == main_lbl:
            continue
        if counts[lbl] >= 25 and np.any((pieces == lbl) & near_main):
            keep |= (pieces == lbl)
    keep = ndi.binary_closing(keep, iterations=2)
    keep = ndi.binary_fill_holes(keep)
    return keep


def main():
    img_path = Path(sys.argv[1])
    out_dir = Path(__file__).parent
    stem = 'lich'
    src = Image.open(img_path).convert('RGB')

    max_w = max(w for w, _ in TARGET_SIZES.values()) + 16
    max_h = max(h for _, h in TARGET_SIZES.values()) + 16
    sheet = Image.new('RGB', (3 * max_w, 2 * max_h), '#1d1c24')
    draw = ImageDraw.Draw(sheet)

    packed = {}
    summary = {}
    for i, (name, raw_box) in enumerate(RAW_BOXES.items()):
        crop = src.crop(raw_box)
        arr = np.asarray(crop)
        bg_med = tuple(int(round(v)) for v in ref_sheet.estimate_bg_color(arr))
        # Paint over the tiny white R6 dummy in hero with local backdrop before resizing.
        if name == 'hero':
            arr = arr.copy()
            hh, ww = arr.shape[:2]
            ry0, rx0, rx1 = int(hh * 0.86), int(ww * 0.64), int(ww * 0.78)
            sub = arr[ry0:, rx0:rx1]
            rf, gf, bf = sub[:, :, 0].astype('int16'), sub[:, :, 1].astype('int16'), sub[:, :, 2].astype('int16')
            white = (rf > 110) & (gf > 110) & (bf > 110) & (np.abs(rf - bf) < 30)
            white = ndi.binary_dilation(white, iterations=3)
            sub[white] = bg_med
            crop = Image.fromarray(arr)

        tw, th = TARGET_SIZES[name]
        nw, nh = round(crop.width * SCALE), round(crop.height * SCALE)
        resized = crop.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas = Image.new('RGB', (tw, th), bg_med)
        px0 = (tw - nw) // 2
        py0 = (th - nh) // 2
        canvas.paste(resized, (px0, py0))

        rgb = np.asarray(canvas)
        mask = lich_foreground_mask(rgb, name)
        # Erode thick silhouette borders by 2px (anti-halo), while preserving thin features (staff, chains, fingers)!
        dt = ndi.distance_transform_edt(mask)
        local_max_dt = ndi.maximum_filter(dt, size=11)
        inner = (dt >= 2.2) | ((dt >= 0.9) & (local_max_dt < 6.5))
        if not np.any(inner):
            inner = mask
        _, nearest = ndi.distance_transform_edt(~inner, return_indices=True)
        sdf = dt - ndi.distance_transform_edt(~mask)
        packed[name] = rgb[tuple(nearest)]
        packed[name + '_sdf'] = sdf.astype('float32')
        packed[name + '_mask'] = mask

        ys, xs = np.nonzero(mask)
        bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        summary[name] = {
            'panel_size': [tw, th],
            'fg_bbox_xyxy': bbox,
            'fg_center_x': round(0.5 * (bbox[0] + bbox[2]), 1),
            'fg_bottom_y': bbox[3],
            'fg_height_px': bbox[3] - bbox[1],
            'fg_width_px': bbox[2] - bbox[0],
            'fg_pixels': int(len(xs)),
        }
        print(f"VIEW {name:6s} panel={tw}x{th} bbox={bbox} "
              f"cx={summary[name]['fg_center_x']} bottom_y={bbox[3]} "
              f"w={bbox[2]-bbox[0]} h={bbox[3]-bbox[1]}")

        ox, oy = (i % 3) * max_w, (i // 3) * max_h
        masked_vis = np.where(mask[..., None], rgb, 24).astype('uint8')
        sheet.paste(Image.fromarray(masked_vis), (ox, oy))
        for j in range(25, tw, 25):
            draw.line((ox + j, oy, ox + j, oy + th), fill='#524e5d')
            draw.text((ox + j + 2, oy + 2), str(j), fill='#ffdca0')
        for j in range(25, th, 25):
            draw.line((ox, oy + j, ox + tw, oy + j), fill='#524e5d')
            draw.text((ox + 2, oy + j + 1), str(j), fill='#ffdca0')
        draw.text((ox + 6, oy + th - 14), name.upper(), fill='#ffffff')

    grid_path = out_dir / f"{stem}-reference-grid.png"
    npz_path = out_dir / f"{stem}_reference.npz"
    meta_path = out_dir / f"{stem}_reference_meta.json"
    sheet.save(grid_path)
    np.savez_compressed(npz_path, **packed)
    meta_path.write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(f"REF_OK npz={npz_path} grid={grid_path} meta={meta_path}")


if __name__ == '__main__':
    main()
