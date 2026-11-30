"""Compare Umbra Lich Boss (+1 Loot to Forge Pixel-Voxel) 6 views directly against reference sheet!"""
import os, sys
from PIL import Image, ImageDraw

REF_PATH = r"C:\Users\caiom\.gemini\antigravity\brain\1ec6da75-0612-44be-b083-ebc41a494420\.user_uploaded\media_1796064992453_1b2c74a2.jpg"
OUT_DIR  = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\umbra_lich_boss"
REN_DIR  = os.path.join(OUT_DIR, "renders")
tag = sys.argv[1] if len(sys.argv) > 1 else "iter1"

views = [
    ("FRONT",      "view_front.png"),
    ("LEFT SIDE",  "view_left_side.png"),
    ("BACK",       "view_back.png"),
    ("RIGHT SIDE", "view_right_side.png"),
    ("TOP",        "view_top.png"),
    ("HERO 3/4",   "view_hero_34.png"),
]

S = 512
ours = Image.new("RGB", (S * 3, S * 2), (21, 20, 26))
dr = ImageDraw.Draw(ours)
for idx, (lbl, fn) in enumerate(views):
    r, c = divmod(idx, 3)
    im = Image.open(os.path.join(REN_DIR, fn)).convert("RGB").resize((S, S), Image.LANCZOS)
    ours.paste(im, (c * S, r * S))
    dr.rectangle([c * S + 10, r * S + 10, c * S + 145, r * S + 34], fill=(12, 12, 16))
    dr.text((c * S + 18, r * S + 16), lbl, fill=(140, 255, 240))
for x in (S, S * 2):
    dr.line([(x, 0), (x, S * 2)], fill=(8, 8, 12), width=3)
dr.line([(0, S), (S * 3, S)], fill=(8, 8, 12), width=3)

sheet_p = os.path.join(OUT_DIR, f"sheet_6views_{tag}.png")
ours.save(sheet_p)

ref_im = Image.open(REF_PATH).convert("RGB").resize((S * 3, S * 2), Image.LANCZOS)
cmp = Image.new("RGB", (S * 3, S * 4 + 12), (10, 10, 14))
cmp.paste(ref_im, (0, 0))
cmp.paste(ours, (0, S * 2 + 12))
cdr = ImageDraw.Draw(cmp)
cdr.rectangle([0, S * 2, S * 3, S * 2 + 12], fill=(170, 60, 255))
cdr.rectangle([10, 10, 235, 38], fill=(15, 15, 18))
cdr.text((18, 18), "REFERENCE CONCEPT SHEET", fill=(255, 220, 80))
cdr.rectangle([10, S * 2 + 22, 410, S * 2 + 50], fill=(15, 15, 18))
cdr.text((18, S * 2 + 30), f"+1 LOOT TO FORGE PIXEL-VOXEL ({tag})", fill=(120, 255, 230))

cmp_p = os.path.join(OUT_DIR, f"compare_6views_{tag}.png")
cmp.save(cmp_p)
print("Saved:", sheet_p, cmp_p)
