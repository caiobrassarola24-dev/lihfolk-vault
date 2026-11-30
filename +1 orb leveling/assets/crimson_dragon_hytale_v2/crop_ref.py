"""
Cleanly crop the 18 reference turnaround & closeup panels from
media_1796075686762_aa3f488b.jpg (1024x512) into ref_crops/.
Uses automated separator-line detection with clean border trimming so zero
border pixels bleed into any crop.
"""
import os
import numpy as np
from PIL import Image

REF_PATH = r"C:\Users\caiom\.gemini\antigravity\brain\b2bb9719-2570-48fa-8c2d-27be959501ca\.user_uploaded\media_1796075686762_aa3f488b.jpg"
OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\crimson_dragon_hytale_v2\ref_crops"


def detect_horizontal_separators(gray: np.ndarray) -> list[int]:
    """Find bright, low-variance horizontal border lines spanning the full width."""
    row_mean = gray.mean(axis=1)
    row_std = gray.std(axis=1)
    candidates = [y for y in range(gray.shape[0]) if row_mean[y] > 60.0 and row_std[y] < 20.0]
    # Group contiguous lines and take peak brightness per separator
    groups = []
    for y in candidates:
        if not groups or y > groups[-1][-1] + 3:
            groups.append([y])
        else:
            groups[-1].append(y)
    return [max(g, key=lambda y: row_mean[y]) for g in groups]


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    im = Image.open(REF_PATH).convert("RGB")
    arr = np.array(im, dtype=np.float32)
    gray = arr.mean(axis=2)

    h_lines = detect_horizontal_separators(gray)
    # Expected 5 horizontal lines: top, row1-2, row2-3, row3-4, bottom
    if len(h_lines) != 5:
        h_lines = [3, 134, 273, 419, 508]

    # Exact clean interior vertical & horizontal bounds (excluding 1px gray lines + dark gutters)
    row_y = [
        (h_lines[0] + 2, h_lines[1] - 1),
        (h_lines[1] + 2, h_lines[2] - 1),
        (h_lines[2] + 2, h_lines[3] - 1),
        (h_lines[3] + 2, h_lines[4] - 1),
    ]

    panels = [
        # Row 1: Orthographic views
        ("ref_front.png",   (5,   row_y[0][0], 244,  row_y[0][1])),
        ("ref_sideL.png",   (247, row_y[0][0], 510,  row_y[0][1])),
        ("ref_back.png",    (513, row_y[0][0], 760,  row_y[0][1])),
        ("ref_sideR.png",   (764, row_y[0][0], 1019, row_y[0][1])),
        # Row 2: 3/4 views
        ("ref_q_fl.png",    (5,   row_y[1][0], 256,  row_y[1][1])),
        ("ref_q_fr.png",    (259, row_y[1][0], 510,  row_y[1][1])),
        ("ref_q_bl.png",    (513, row_y[1][0], 761,  row_y[1][1])),
        ("ref_q_br.png",    (764, row_y[1][0], 1019, row_y[1][1])),
        # Row 3: Top & Bottom views
        ("ref_top.png",     (5,   row_y[2][0], 516,  row_y[2][1])),
        ("ref_bottom.png",  (519, row_y[2][0], 1019, row_y[2][1])),
        # Row 4: Closeups (each card has its own 1px frame + 1-2px dark gutter)
        ("ref_c_head.png",         (5,   row_y[3][0], 186,  row_y[3][1])),
        ("ref_c_horns_back.png",   (191, row_y[3][0], 292,  row_y[3][1])),
        ("ref_c_pauldron.png",     (298, row_y[3][0], 419,  row_y[3][1])),
        ("ref_c_chest.png",        (424, row_y[3][0], 538,  row_y[3][1])),
        ("ref_c_wing.png",         (544, row_y[3][0], 674,  row_y[3][1])),
        ("ref_c_foot.png",         (680, row_y[3][0], 780,  row_y[3][1])),
        ("ref_c_tail_spines.png",  (786, row_y[3][0], 891,  row_y[3][1])),
        ("ref_c_tail_trident.png", (897, row_y[3][0], 1019, row_y[3][1])),
    ]

    for fname, box in panels:
        crop = im.crop(box)
        out_path = os.path.join(OUT_DIR, fname)
        crop.save(out_path)
        print(f"Saved {fname:24s} {crop.size[0]}x{crop.size[1]} box={box}")

    print(f"Done: {len(panels)} crops saved to {OUT_DIR}")


if __name__ == "__main__":
    main()
