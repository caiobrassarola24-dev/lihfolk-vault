"""
Build V2 turnaround + closeup sheet, comparison stack vs concept sheet,
and normalized-bbox IoU overlap map for CrimsonDragon_Hytale V2.

Usage:
  python make_compare_and_iou.py r1
"""
import os
import sys
import json
from collections import deque
import numpy as np
from PIL import Image, ImageDraw

V2_DIR   = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\crimson_dragon_hytale_v2"
REN_DIR  = os.path.join(V2_DIR, "renders")
REF_DIR  = os.path.join(V2_DIR, "ref_crops")
REF_IMG  = r"C:\Users\caiom\.gemini\antigravity\brain\b2bb9719-2570-48fa-8c2d-27be959501ca\.user_uploaded\media_1796075686762_aa3f488b.jpg"


def _fill_interior_holes(mask: np.ndarray) -> np.ndarray:
    """Fill enclosed background pockets (e.g. dark mouth interior) via border floodfill."""
    h, w = mask.shape
    vis = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if not mask[0, x]:
            vis[0, x] = True
            q.append((0, x))
        if not mask[h - 1, x] and not vis[h - 1, x]:
            vis[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if not mask[y, 0] and not vis[y, 0]:
            vis[y, 0] = True
            q.append((y, 0))
        if not mask[y, w - 1] and not vis[y, w - 1]:
            vis[y, w - 1] = True
            q.append((y, w - 1))
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not vis[ny, nx] and not mask[ny, nx]:
                vis[ny, nx] = True
                q.append((ny, nx))
    return ~vis


def _keep_large_components(mask: np.ndarray, min_area: int = 20) -> np.ndarray:
    h, w = mask.shape
    out = np.zeros((h, w), dtype=bool)
    vis = np.zeros((h, w), dtype=bool)
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not vis[y, x]:
                comp = []
                q = deque([(y, x)])
                vis[y, x] = True
                while q:
                    cy, cx = q.popleft()
                    comp.append((cy, cx))
                    for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                        if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not vis[ny, nx]:
                            vis[ny, nx] = True
                            q.append((ny, nx))
                if len(comp) >= min_area:
                    for py, px in comp:
                        out[py, px] = True
    return out


def extract_ref_mask(path: str) -> np.ndarray:
    """Segment dragon foreground cleanly from JPEG reference crop (handling studio floor gradient)."""
    arr = np.array(Image.open(path).convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape
    edges = np.concatenate([arr[:, :5, :], arr[:, -5:, :]], axis=1)
    row_bg = np.median(edges, axis=1)
    diff = np.linalg.norm(arr - row_bg[:, None, :], axis=2)
    chroma = arr.max(axis=2) - arr.min(axis=2)
    m = (diff > 16.0) | ((diff > 10.0) & (chroma > 10.0))
    m = _keep_large_components(m, min_area=20)

    # Trim soft studio floor shadow/reflection strictly near the bottom edge
    bright_rows = np.where((m & (arr.max(axis=2) > 85.0)).any(axis=1))[0]
    if len(bright_rows) > 0:
        last_paw_y = int(bright_rows.max())
        for y in range(max(0, last_paw_y - 3), h):
            # In bottom floor contact zone, discard dim neutral shadow streaks (keep solid dark claws/crimson)
            is_bright_or_vivid = (arr[y].max(axis=1) > 78.0) | (chroma[y] > 20.0)
            if y > last_paw_y:
                m[y] = m[y] & is_bright_or_vivid & (diff[y] > 42.0)
            else:
                m[y] = m[y] & (is_bright_or_vivid | (diff[y] > 32.0))

    m = _keep_large_components(m, min_area=20)
    m = _fill_interior_holes(m)
    return m


def extract_render_mask(path: str) -> np.ndarray:
    """Segment 3D dragon foreground cleanly from studio render on uniform #15141A."""
    arr = np.array(Image.open(path).convert("RGB"), dtype=np.float32)
    corners = np.concatenate([arr[:10, :10].reshape(-1, 3), arr[:10, -10:].reshape(-1, 3)], axis=0)
    bg = np.median(corners, axis=0)
    diff = np.linalg.norm(arr - bg, axis=2)
    m = diff > 6.0
    m = _keep_large_components(m, min_area=25)
    m = _fill_interior_holes(m)
    return m


def tight_crop_mask(mask: np.ndarray) -> np.ndarray:
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return mask
    return mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def compute_and_draw_iou(round_tag: str) -> tuple[float, float]:
    pairs = [
        ("FRONT (ref_front vs view_front)", os.path.join(REF_DIR, "ref_front.png"), os.path.join(REN_DIR, "view_front.png")),
        ("SIDE L (ref_sideL vs view_left_side)", os.path.join(REF_DIR, "ref_sideL.png"), os.path.join(REN_DIR, "view_left_side.png")),
    ]
    panels = []
    scores = []
    target_h = 340

    for title, ref_p, ren_p in pairs:
        m_ref = tight_crop_mask(extract_ref_mask(ref_p))
        m_ren = tight_crop_mask(extract_render_mask(ren_p))

        rh, rw = m_ref.shape
        target_w = max(240, int(round(target_h * (rw / float(rh)))))

        r_img = Image.fromarray((m_ref.astype(np.uint8) * 255)).resize((target_w, target_h), Image.NEAREST)
        v_img = Image.fromarray((m_ren.astype(np.uint8) * 255)).resize((target_w, target_h), Image.NEAREST)

        r_bin = np.array(r_img) > 127
        v_bin = np.array(v_img) > 127

        inter = np.logical_and(r_bin, v_bin)
        union = np.logical_or(r_bin, v_bin)
        iou = float(inter.sum()) / float(max(1, union.sum()))
        scores.append(iou)

        # Color-coded overlap map: Green=match, Red=ref-only, Blue=3D-only, bg=#15141A
        vis = np.full((target_h, target_w, 3), (21, 20, 26), dtype=np.uint8)
        vis[inter] = (46, 204, 113)                          # Green: match
        vis[np.logical_and(r_bin, ~v_bin)] = (231, 76, 60)   # Red: ref-only
        vis[np.logical_and(~r_bin, v_bin)] = (52, 152, 219)  # Blue: 3D-only
        panels.append((title, iou, Image.fromarray(vis)))

    pad = 24
    hdr_h = 56
    ftr_h = 38
    total_w = sum(p[2].width for p in panels) + pad * 3
    total_h = hdr_h + target_h + ftr_h + pad

    canvas = Image.new("RGB", (total_w, total_h), (18, 17, 23))
    draw = ImageDraw.Draw(canvas)
    ver_label = "V3" if round_tag.startswith("v3_") else "V2"
    draw.text((pad, 14), f"CrimsonDragon {ver_label} Silhouette IoU ({round_tag})   [Normalized Bounding Boxes]", fill=(240, 232, 220))

    cx = pad
    for title, iou, pimg in panels:
        draw.text((cx, hdr_h - 20), f"{title}  ->  IoU = {iou:.4f} ({iou*100:.1f}%)", fill=(255, 205, 110))
        canvas.paste(pimg, (cx, hdr_h))
        draw.rectangle([cx - 1, hdr_h - 1, cx + pimg.width, hdr_h + pimg.height], outline=(65, 62, 78), width=1)
        cx += pimg.width + pad

    # Legend bar
    ly = hdr_h + target_h + 12
    lx = pad
    for color, lbl in [((46, 204, 113), "Match (Green)"), ((231, 76, 60), "Ref-only (Red)"), ((52, 152, 219), "3D-only (Blue)")]:
        draw.rectangle([lx, ly, lx + 14, ly + 14], fill=color)
        draw.text((lx + 20, ly), lbl, fill=(220, 218, 225))
        lx += 160

    iou_path = os.path.join(V2_DIR, f"iou_overlay_{round_tag}.png")
    canvas.save(iou_path)

    iou_front, iou_side = scores[0], scores[1]
    metrics_path = os.path.join(V2_DIR, f"iou_metrics_{round_tag}.json")
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "round_tag": round_tag,
                "iou_front": round(iou_front, 4),
                "iou_side": round(iou_side, 4),
                "iou_path": iou_path,
            },
            f,
            indent=2,
        )

    print(f"iou_front: {iou_front:.4f}")
    print(f"iou_side:  {iou_side:.4f}")
    print("Saved:", iou_path)
    print("Saved:", metrics_path)
    return iou_front, iou_side


def build_sheet_and_compare(round_tag: str) -> str:
    bg = (21, 20, 26)
    W = 1920
    # 4 rows:
    #   R1: 4 ortho views @ 480x260
    #   R2: 4 3/4 views   @ 480x260
    #   R3: 2 top/bot     @ 960x440
    #   R4: 7 closeups    @ ~274x224
    r1_h, r2_h, r3_h, r4_h = 260, 260, 440, 224
    H = r1_h + r2_h + r3_h + r4_h
    canvas = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(canvas)

    def paste_fit(path: str, x: int, y: int, w: int, h: int, label: str | None = None) -> None:
        if os.path.exists(path):
            im = Image.open(path).convert("RGB")
            im_aspect = im.width / float(im.height)
            box_aspect = w / float(h)
            if im_aspect > box_aspect:
                nw = w - 4
                nh = int(round(nw / im_aspect))
            else:
                nh = h - 4
                nw = int(round(nh * im_aspect))
            im_r = im.resize((nw, nh), Image.LANCZOS)
            canvas.paste(im_r, (x + (w - nw) // 2, y + (h - nh) // 2))
        draw.rectangle([x, y, x + w - 1, y + h - 1], outline=(55, 52, 65), width=2)
        if label:
            draw.text((x + 10, y + 8), label, fill=(235, 225, 210))

    r1 = [
        ("view_front.png",      "FRONT"),
        ("view_left_side.png",  "LEFT SIDE"),
        ("view_back.png",       "BACK"),
        ("view_right_side.png", "RIGHT SIDE"),
    ]
    for i, (fn, lb) in enumerate(r1):
        paste_fit(os.path.join(REN_DIR, fn), i * 480, 0, 480, r1_h, lb)

    r2 = [
        ("view_q_fl.png", "3/4 FRONT-L"),
        ("view_q_fr.png", "3/4 FRONT-R"),
        ("view_q_bl.png", "3/4 BACK-L"),
        ("view_q_br.png", "3/4 BACK-R"),
    ]
    for i, (fn, lb) in enumerate(r2):
        paste_fit(os.path.join(REN_DIR, fn), i * 480, r1_h, 480, r2_h, lb)

    paste_fit(os.path.join(REN_DIR, "view_top.png"),    0,   r1_h + r2_h, 960, r3_h, "TOP")
    paste_fit(os.path.join(REN_DIR, "view_bottom.png"), 960, r1_h + r2_h, 960, r3_h, "BOTTOM")

    r4 = [
        ("c_head.png",       "HEAD"),
        ("c_horns_back.png", "HORNS BACK"),
        ("c_pauldron.png",   "PAULDRON"),
        ("c_chest.png",      "CHEST"),
        ("c_wing.png",       "WING"),
        ("c_foot.png",       "CLAW FOOT"),
        ("c_tail.png",       "TAIL TRIDENT"),
    ]
    y4 = r1_h + r2_h + r3_h
    cw = W // len(r4)
    for i, (fn, lb) in enumerate(r4):
        x4 = i * cw
        w4 = (W - x4) if i == len(r4) - 1 else cw
        paste_fit(os.path.join(REN_DIR, fn), x4, y4, w4, r4_h, lb)

    sheet_name = f"sheet_{round_tag}.png" if round_tag.startswith("v3_") else f"sheet_v2_{round_tag}.png"
    sheet_path = os.path.join(V2_DIR, sheet_name)
    canvas.save(sheet_path)
    print("Saved:", sheet_path)

    ref = Image.open(REF_IMG).convert("RGB")
    rw = W
    rh = int(round(rw * ref.height / float(ref.width)))
    ref_r = ref.resize((rw, rh), Image.LANCZOS)

    div_h = 14
    comp = Image.new("RGB", (W, rh + div_h + H), (16, 15, 20))
    comp.paste(ref_r, (0, 0))
    d2 = ImageDraw.Draw(comp)
    d2.rectangle([0, rh, W, rh + div_h], fill=(230, 98, 20))
    comp.paste(canvas, (0, rh + div_h))

    comp_name = f"compare_{round_tag}.png" if round_tag.startswith("v3_") else f"compare_v2_{round_tag}.png"
    comp_path = os.path.join(V2_DIR, comp_name)
    comp.save(comp_path)
    print("Saved:", comp_path)
    return comp_path


def main():
    round_tag = sys.argv[1] if len(sys.argv) > 1 else "r1"
    build_sheet_and_compare(round_tag)
    compute_and_draw_iou(round_tag)


if __name__ == "__main__":
    main()
