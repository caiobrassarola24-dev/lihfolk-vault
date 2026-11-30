"""Assemble CrimsonDragon_Hytale multi-view sheet and side-by-side comparison with reference."""
import os
from PIL import Image, ImageDraw

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\crimson_dragon_hytale"
REN_DIR = os.path.join(OUT_DIR, "renders")
BOSSES_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\bosses"
REF_IMG = r"C:\Users\caiom\.gemini\antigravity\brain\b2bb9719-2570-48fa-8c2d-27be959501ca\.user_uploaded\media_1796075686762_aa3f488b.jpg"

def build_sheet(suffix="iter1"):
    bg = (20, 19, 25)
    # 4 cols x 4 rows (Row1: Front, Left, Back, Right; Row2: Q_FL, Q_FR, Q_BL, Q_BR; Row3: Top, Bottom, Q_FL_large; Row4: 5 closeups)
    W = 1920
    # Row heights: R1=360, R2=360, R3=420, R4=300
    H = 360 + 360 + 420 + 300
    canvas = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(canvas)

    def paste_fit(path, x, y, w, h, label=None):
        if not os.path.exists(path):
            return
        im = Image.open(path).convert("RGB")
        im_aspect = im.width / im.height
        box_aspect = w / h
        if im_aspect > box_aspect:
            nw = w - 8
            nh = int(nw / im_aspect)
        else:
            nh = h - 8
            nw = int(nh * im_aspect)
        im_r = im.resize((nw, nh), Image.LANCZOS)
        canvas.paste(im_r, (x + (w - nw) // 2, y + (h - nh) // 2))
        draw.rectangle([x, y, x + w - 1, y + h - 1], outline=(55, 52, 65), width=2)
        if label:
            draw.text((x + 10, y + 8), label, fill=(235, 225, 210))

    r1 = [("view_front.png", "FRONT"), ("view_left_side.png", "LEFT SIDE"),
          ("view_back.png", "BACK"), ("view_right_side.png", "RIGHT SIDE")]
    for i, (fn, lb) in enumerate(r1):
        paste_fit(os.path.join(REN_DIR, fn), i * 480, 0, 480, 360, lb)

    r2 = [("view_q_fl.png", "3/4 FRONT-L"), ("view_q_fr.png", "3/4 FRONT-R"),
          ("view_q_bl.png", "3/4 BACK-L"), ("view_q_br.png", "3/4 BACK-R")]
    for i, (fn, lb) in enumerate(r2):
        paste_fit(os.path.join(REN_DIR, fn), i * 480, 360, 480, 360, lb)

    paste_fit(os.path.join(REN_DIR, "view_top.png"), 0, 720, 960, 420, "TOP")
    paste_fit(os.path.join(REN_DIR, "view_bottom.png"), 960, 720, 960, 420, "BOTTOM")

    r4 = [("c_head.png", "HEAD"), ("c_pauldron.png", "PAULDRON"),
          ("c_chest.png", "CHEST"), ("c_foot.png", "CLAW FOOT"), ("c_tail.png", "TAIL TRIDENT")]
    cw = W // len(r4)
    for i, (fn, lb) in enumerate(r4):
        paste_fit(os.path.join(REN_DIR, fn), i * cw, 1140, cw, 300, lb)

    sheet_path = os.path.join(OUT_DIR, f"sheet_{suffix}.png")
    canvas.save(sheet_path)
    canvas.save(os.path.join(BOSSES_DIR, "CrimsonDragon_Hytale_sheet.png"))

    if os.path.exists(REF_IMG):
        ref = Image.open(REF_IMG).convert("RGB")
        rw = W
        rh = int(rw * ref.height / ref.width)
        ref_r = ref.resize((rw, rh), Image.LANCZOS)
        comp = Image.new("RGB", (W, rh + 12 + H), (16, 15, 20))
        comp.paste(ref_r, (0, 0))
        d2 = ImageDraw.Draw(comp)
        d2.rectangle([0, rh, W, rh + 12], fill=(220, 95, 20))
        comp.paste(canvas, (0, rh + 12))
        comp_path = os.path.join(OUT_DIR, f"compare_{suffix}.png")
        comp.save(comp_path)
        print("Saved:", sheet_path, comp_path)

if __name__ == "__main__":
    import sys
    build_sheet(sys.argv[1] if len(sys.argv) > 1 else "iter1")
