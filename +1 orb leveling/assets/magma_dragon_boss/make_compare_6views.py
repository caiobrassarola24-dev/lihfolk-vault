"""Assemble 6-panel concept sheet + Side-by-Side vs Ref + Quantitative Silhouette Overlay (IoU %)!"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw

REF_PATH = r"C:\Users\caiom\.gemini\antigravity\brain\1ec6da75-0612-44be-b083-ebc41a494420\.user_uploaded\media_1796054617707_9736d073.jpg"
OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\magma_dragon_boss"
REN_DIR = os.path.join(OUT_DIR, "renders")
GRID_DIR = os.path.join(OUT_DIR, "grid_analysis")

tag = sys.argv[1] if len(sys.argv) > 1 else "v2_iter1"

views = [
    ("FRONT",      "front",      "view_front.png"),
    ("LEFT SIDE",  "left_side",  "view_left_side.png"),
    ("BACK",       "back",       "view_back.png"),
    ("RIGHT SIDE", "right_side", "view_right_side.png"),
    ("TOP",        "top",        "view_top.png"),
    ("HERO 3/4",   "hero_34",    "view_hero_34.png"),
]

S = 512
ours_sheet = Image.new("RGB", (S * 3, S * 2), (24, 24, 28))
dr = ImageDraw.Draw(ours_sheet)
for idx, (lbl, _k, fn) in enumerate(views):
    r, c = divmod(idx, 3)
    im = Image.open(os.path.join(REN_DIR, fn)).convert("RGB").resize((S, S), Image.LANCZOS)
    ours_sheet.paste(im, (c * S, r * S))
    dr.rectangle([c * S + 10, r * S + 10, c * S + 145, r * S + 34], fill=(15, 15, 20))
    dr.text((c * S + 18, r * S + 16), lbl, fill=(255, 200, 120))
for x in (S, S * 2):
    dr.line([(x, 0), (x, S * 2)], fill=(12, 12, 16), width=3)
dr.line([(0, S), (S * 3, S)], fill=(12, 12, 16), width=3)

sheet_p = os.path.join(OUT_DIR, f"sheet_6views_{tag}.png")
ours_sheet.save(sheet_p)

ref_im = Image.open(REF_PATH).convert("RGB").resize((S * 3, S * 2), Image.LANCZOS)
cmp = Image.new("RGB", (S * 3, S * 4 + 12), (10, 10, 14))
cmp.paste(ref_im, (0, 0))
cmp.paste(ours_sheet, (0, S * 2 + 12))
cdr = ImageDraw.Draw(cmp)
cdr.rectangle([0, S * 2, S * 3, S * 2 + 12], fill=(255, 120, 30))
cdr.rectangle([10, 10, 235, 38], fill=(15, 15, 18))
cdr.text((18, 18), "REFERENCE CONCEPT SHEET", fill=(255, 220, 80))
cdr.rectangle([10, S * 2 + 22, 290, S * 2 + 50], fill=(15, 15, 18))
cdr.text((18, S * 2 + 30), f"OUR GRID-MAPPED MODEL ({tag})", fill=(100, 255, 160))

cmp_p = os.path.join(OUT_DIR, f"compare_6views_{tag}.png")
cmp.save(cmp_p)

# --- AUTOMATED SILHOUETTE OVERLAY (REF=MAGENTA vs OURS=CYAN, MATCH=WHITE!) ---
ov_S = 440
ov_sheet = Image.new("RGB", (ov_S * 4, ov_S), (16, 16, 20))
odr = ImageDraw.Draw(ov_sheet)
for idx, (lbl, key, fn) in enumerate(views[:3] + [views[4]]):  # Front, Left Side, Back, Top
    rmask = np.array(Image.open(os.path.join(GRID_DIR, f"mask_{key}.png")).convert("L")) > 128
    # Crop ref mask tightly & normalize into ov_S box centered with 10% margin
    rys, rxs = np.where(rmask)
    rcrop = Image.fromarray((rmask[rys.min():rys.max()+1, rxs.min():rxs.max()+1] * 255).astype(np.uint8))

    oim = np.array(Image.open(os.path.join(REN_DIR, fn)).convert("RGB")).astype(np.float32)
    bg_o = np.median(oim[:10, :10], axis=(0, 1))
    omask = np.sqrt(((oim - bg_o) ** 2).sum(axis=2)) > 20.0
    # Exclude dark floor row reflections if any
    oys, oxs = np.where(omask)
    ocrop = Image.fromarray((omask[oys.min():oys.max()+1, oxs.min():oxs.max()+1] * 255).astype(np.uint8))

    # Fit BOTH to exact same 360px height (preserving true aspect ratio!) aligned at bottom-center!
    def fit_bottom(mask_im, target_h=360):
        mw, mh = mask_im.size
        sc = target_h / float(mh)
        nw = min(ov_S - 20, int(round(mw * sc)))
        nh = int(round(mh * (nw / float(mw)))) if nw == ov_S - 20 else target_h
        rs = mask_im.resize((nw, nh), Image.NEAREST)
        canv = Image.new("L", (ov_S, ov_S), 0)
        canv.paste(rs, ((ov_S - nw) // 2, ov_S - 25 - nh))
        return np.array(canv) > 128

    m_r = fit_bottom(rcrop)
    m_o = fit_bottom(ocrop)
    inter = (m_r & m_o).sum()
    union = (m_r | m_o).sum()
    iou = 100.0 * inter / max(1, union)
    print(f"  Silhouette IoU [{lbl:10s}]: {iou:5.1f}% (Ref W/H={rcrop.size[0]/rcrop.size[1]:.2f}, Ours W/H={ocrop.size[0]/ocrop.size[1]:.2f})")

    rgb = np.zeros((ov_S, ov_S, 3), dtype=np.uint8)
    rgb[:] = (18, 18, 22)
    rgb[m_r & ~m_o] = (230, 50, 160)   # Magenta = Missing from Ours (Ref only)
    rgb[m_o & ~m_r] = (40, 210, 230)   # Cyan = Extra in Ours
    rgb[m_r & m_o]  = (235, 240, 245)  # White = Perfect Match!
    ov_sheet.paste(Image.fromarray(rgb), (idx * ov_S, 0))
    odr.rectangle([idx * ov_S + 8, 8, idx * ov_S + 230, 32], fill=(10, 10, 14))
    odr.text((idx * ov_S + 14, 14), f"{lbl} | IoU={iou:.1f}%", fill=(255, 230, 100))

ov_p = os.path.join(OUT_DIR, f"overlay_iou_{tag}.png")
ov_sheet.save(ov_p)
print("Saved:", sheet_p, cmp_p, ov_p)
