import os, sys
from PIL import Image, ImageDraw

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\koi_fish"
REF_DIR = r"C:\Users\caiom\.gemini\antigravity\brain\1ec6da75-0612-44be-b083-ebc41a494420\scratch\koi_ref_zoom"

tag = sys.argv[1] if len(sys.argv) > 1 else "iter1"

refs = [
    ("REF t=8.05s", os.path.join(REF_DIR, "koi_full_00_8.05s.png")),
    ("REF t=8.30s", os.path.join(REF_DIR, "koi_full_01_8.30s.png")),
    ("REF t=8.55s", os.path.join(REF_DIR, "koi_full_02_8.55s.png")),
    ("REF t=8.80s", os.path.join(REF_DIR, "koi_full_03_8.80s.png")),
]
ours = [
    (f"OURS ({tag}) P0", os.path.join(OUT_DIR, "renders", "koi_pose_00_f01.png")),
    (f"OURS ({tag}) P1", os.path.join(OUT_DIR, "renders", "koi_pose_01_f09.png")),
    (f"OURS ({tag}) P2", os.path.join(OUT_DIR, "renders", "koi_pose_02_f16.png")),
    (f"OURS ({tag}) P3", os.path.join(OUT_DIR, "renders", "koi_pose_03_f23.png")),
]

SZ = 460
sheet = Image.new("RGB", (SZ * 4, SZ * 2), (0, 0, 0))
dr = ImageDraw.Draw(sheet)

for col, (lbl, p) in enumerate(refs):
    im = Image.open(p).convert("RGB").resize((SZ, SZ), Image.Resampling.LANCZOS)
    sheet.paste(im, (col * SZ, 0))
    dr.rectangle([col * SZ + 6, 6, col * SZ + 170, 28], fill=(30, 30, 30))
    dr.text((col * SZ + 12, 10), lbl, fill=(255, 220, 40))

for col, (lbl, p) in enumerate(ours):
    im = Image.open(p).convert("RGB").resize((SZ, SZ), Image.Resampling.LANCZOS)
    sheet.paste(im, (col * SZ, SZ))
    dr.rectangle([col * SZ + 6, SZ + 6, col * SZ + 190, SZ + 28], fill=(30, 30, 30))
    dr.text((col * SZ + 12, SZ + 10), lbl, fill=(80, 255, 160))

out_cmp = os.path.join(OUT_DIR, f"compare_{tag}.png")
sheet.save(out_cmp)

# Also build 2x2 turnaround sheet
turns = [
    ("3/4 Front", os.path.join(OUT_DIR, "renders", "turn_34_front.png")),
    ("Side",      os.path.join(OUT_DIR, "renders", "turn_side.png")),
    ("Front",     os.path.join(OUT_DIR, "renders", "turn_front.png")),
    ("Top",       os.path.join(OUT_DIR, "renders", "turn_top.png")),
]
tsheet = Image.new("RGB", (SZ * 2, SZ * 2), (18, 18, 22))
tdr = ImageDraw.Draw(tsheet)
for idx, (lbl, p) in enumerate(turns):
    r, c = divmod(idx, 2)
    im = Image.open(p).convert("RGB").resize((SZ, SZ), Image.Resampling.LANCZOS)
    tsheet.paste(im, (c * SZ, r * SZ))
    tdr.rectangle([c * SZ + 6, r * SZ + 6, c * SZ + 150, r * SZ + 28], fill=(20, 20, 24))
    tdr.text((c * SZ + 12, r * SZ + 10), lbl, fill=(255, 255, 255))
out_turn = os.path.join(OUT_DIR, f"turnaround_{tag}.png")
tsheet.save(out_turn)
print("Saved:", out_cmp, "and", out_turn)
