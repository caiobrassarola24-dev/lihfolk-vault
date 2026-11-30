"""Generate side-by-side comparison sheet (REF top row vs OURS bottom row) + 4-view turnaround."""
import os
import sys
from PIL import Image, ImageDraw

REF_DIR = r"C:\Users\caiom\.gemini\antigravity\brain\1ec6da75-0612-44be-b083-ebc41a494420\scratch\pinkfish_ref"
OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\pink_fish"
REND_DIR = os.path.join(OUT_DIR, "renders")

tag = sys.argv[1] if len(sys.argv) > 1 else "iter1"

ref_files = [
    ("REF t=0.00s", "clean_ref_00_0.00s.png"),
    ("REF t=0.25s", "clean_ref_01_0.25s.png"),
    ("REF t=0.50s", "clean_ref_02_0.50s.png"),
    ("REF t=0.75s", "clean_ref_03_0.75s.png"),
]
our_files = [
    (f"OURS ({tag}) f=01", "pf_pose_00_f01.png"),
    (f"OURS ({tag}) f=16", "pf_pose_01_f16.png"),
    (f"OURS ({tag}) f=31", "pf_pose_02_f31.png"),
    (f"OURS ({tag}) f=46", "pf_pose_03_f46.png"),
]

S = 440
sheet = Image.new("RGB", (S * 4, S * 2), (0, 0, 0))
dr = ImageDraw.Draw(sheet)

for c, (label, fn) in enumerate(ref_files):
    im = Image.open(os.path.join(REF_DIR, fn)).convert("RGB").resize((S, S), Image.LANCZOS)
    sheet.paste(im, (c * S, 0))
    dr.rectangle([c * S + 8, 8, c * S + 150, 30], fill=(20, 20, 20))
    dr.text((c * S + 14, 13), label, fill=(255, 220, 80))

for c, (label, fn) in enumerate(our_files):
    im = Image.open(os.path.join(REND_DIR, fn)).convert("RGB").resize((S, S), Image.LANCZOS)
    sheet.paste(im, (c * S, S))
    dr.rectangle([c * S + 8, S + 8, c * S + 190, S + 30], fill=(20, 20, 20))
    dr.text((c * S + 14, S + 13), label, fill=(100, 255, 160))

# Thin divider line between REF and OURS
dr.line([(0, S), (S * 4, S)], fill=(70, 70, 70), width=2)

cmp_path = os.path.join(OUT_DIR, f"compare_{tag}.png")
sheet.save(cmp_path)
print(f"Saved: {cmp_path}")

# 4-view turnaround sheet (2x2)
turns = [
    ("3/4 Hero View", "turn_34.png"),
    ("Side Profile",  "turn_side.png"),
    ("Front View",    "turn_front.png"),
    ("Top-3/4 View",  "turn_top.png"),
]
T = 440
tsheet = Image.new("RGB", (T * 2, T * 2), (10, 10, 16))
tdr = ImageDraw.Draw(tsheet)
for idx, (lbl, fn) in enumerate(turns):
    r, c = divmod(idx, 2)
    im = Image.open(os.path.join(REND_DIR, fn)).convert("RGB").resize((T, T), Image.LANCZOS)
    tsheet.paste(im, (c * T, r * T))
    tdr.rectangle([c * T + 8, r * T + 8, c * T + 150, r * T + 30], fill=(20, 20, 28))
    tdr.text((c * T + 14, r * T + 13), lbl, fill=(255, 200, 220))

t_path = os.path.join(OUT_DIR, f"turnaround_{tag}.png")
tsheet.save(t_path)
print(f"Saved: {t_path}")
