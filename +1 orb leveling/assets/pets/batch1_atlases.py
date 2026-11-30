"""Generate bespoke 1:1 Pixel-Art Atlases for Batch 1: TempleTurtlePet, NautilusPet, AbyssAnglerPet."""
import os
import sys
import math
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from pet_common import AtlasBuilder, PETS_ROOT, hx, hhash


def make_temple_turtle_atlas():
    out_dir = os.path.join(PETS_ROOT, "temple_turtle")
    ab = AtlasBuilder(os.path.join(out_dir, "textures"))

    EM_DARK = [hx("#08292B"), hx("#0D4245"), hx("#145E5E"), hx("#1E7D78"), hx("#2DA398")]
    GOLD    = [hx("#8A4E10"), hx("#BA721C"), hx("#E39C2E"), hx("#FFC64F"), hx("#FFE68A")]
    CYAN    = [hx("#0D697D"), hx("#169BB3"), hx("#2BE0ED"), hx("#7AF9FF"), hx("#D4FFFF")]
    MINT    = [hx("#196B5E"), hx("#269982"), hx("#3EC4A3"), hx("#6FE6C3"), hx("#A8F7DD")]
    CREAM   = [hx("#8C734B"), hx("#B89B6C"), hx("#DEC392"), hx("#F5E2B8"), hx("#FFF5D6")]
    PINK    = [hx("#8C2438"), hx("#BF3B4F"), hx("#E85D6D"), hx("#FF8A96"), hx("#FFB8BF")]
    MOSS    = [hx("#294D22"), hx("#437532"), hx("#68A148"), hx("#96C761")]

    # 1. HERO SHELL TOP DOME (64x64 -> 256x256): Dark Emerald plates + Golden Sun-Star center + Cyan Wave Swirls!
    sp = np.zeros((64, 64, 3), dtype=np.uint8)
    se = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            dx, dy = (x - 31.5) / 31.5, (y - 31.5) / 31.5
            r = math.sqrt(dx * dx + dy * dy)
            n = (hhash(x, y, 201) % 100) / 100.0
            val = 0.35 + (1.0 - min(1.0, r)) * 0.25 + (n - 0.5) * 0.25
            sp[y, x] = EM_DARK[int(np.clip(round(val * 4), 0, 4))]
            # Hexagonal plate groove borders
            ang = math.atan2(dy, dx)
            if 0.36 <= r <= 0.41 or (r > 0.40 and abs((ang % (math.pi / 3)) - math.pi / 6) < 0.08):
                sp[y, x] = EM_DARK[0]

    # Center Radiant Golden Sun-Burst Diamond + Glowing Cyan Gem Center!
    for y in range(64):
        for x in range(64):
            d = abs(x - 31.5) + abs(y - 31.5)
            if d <= 10.5:
                if d <= 3.5:
                    sp[y, x] = CYAN[3]; se[y, x] = CYAN[2]
                elif d <= 5.5:
                    sp[y, x] = GOLD[3]
                elif d <= 7.5:
                    sp[y, x] = EM_DARK[1]
                elif d <= 9.5:
                    sp[y, x] = GOLD[3]
                else:
                    sp[y, x] = EM_DARK[0]
    # 8 Golden sun-ray dots around center diamond
    for k in range(8):
        a = k * math.pi / 4.0
        px = int(round(31.5 + math.cos(a) * 11.5))
        py = int(round(31.5 + math.sin(a) * 11.5))
        sp[py - 1:py + 2, px - 1:px + 2] = GOLD[3]

    # 6 Bright Turquoise Wave Swirls on the 6 Outer Shell Plates!
    for k in range(6):
        a = math.radians(k * 60 + 30)
        scx = 31.5 + math.cos(a) * 20.0
        scy = 31.5 + math.sin(a) * 20.0
        for t in np.linspace(0, 2.3 * math.pi, 42):
            rr = 1.2 + t * 0.82
            wx = int(round(scx + math.cos(t + a) * rr))
            wy = int(round(scy + math.sin(t + a) * rr))
            if 2 <= wx < 62 and 2 <= wy < 62:
                sp[wy - 1:wy + 1, wx - 1:wx + 1] = CYAN[2]
                sp[wy, wx] = GOLD[3] if t > 4.8 else CYAN[3]
                se[wy, wx] = CYAN[1]

    sp256 = np.array(Image.fromarray(sp, "RGB").resize((256, 256), Image.NEAREST))
    se256 = np.array(Image.fromarray(se, "RGB").resize((256, 256), Image.NEAREST))
    ab.reg("shell_top", 0, 0, 256, 256, sp256, se256)

    # 2. Golden Rim & Temple Stone + Golden Square Buckle
    ab.reg("gold", 256, 0, 64, 64, ab.make_pix(64, 64, GOLD, seed=11, border=(GOLD[0], GOLD[4])))
    bk = ab.make_pix(64, 64, GOLD, seed=13, border=(GOLD[0], GOLD[4]))
    bk[12:52, 12:52] = GOLD[0]; bk[18:46, 18:46] = GOLD[3]; bk[26:38, 26:38] = GOLD[1]
    ab.reg("gold_buckle", 320, 0, 64, 64, bk)
    ab.reg("moss_gold", 384, 0, 64, 64, ab.make_pix(64, 64, MOSS, seed=17, border=(MOSS[0], GOLD[3])))
    ab.reg("cream", 448, 0, 64, 64, ab.make_pix(64, 64, CREAM, seed=21, border=(CREAM[0], CREAM[4])))

    # 3. Mint Skin & Mint Flipper with Golden Spiral Rune!
    ab.reg("mint", 256, 64, 64, 64, ab.make_pix(64, 64, MINT, seed=25, border=(MINT[0], MINT[4])))
    fl = ab.make_pix(64, 64, MINT, seed=29, border=(MINT[0], MINT[4]))
    # Crisp Golden Aztec Spiral on flipper!
    fl[10:16, 14:50] = GOLD[3]; fl[10:50, 44:50] = GOLD[3]
    fl[44:50, 14:50] = GOLD[3]; fl[22:50, 14:20] = GOLD[3]
    fl[22:28, 14:38] = GOLD[3]; fl[22:38, 32:38] = GOLD[3]; fl[32:38, 24:38] = GOLD[3]
    ab.reg("flipper_rune", 320, 64, 64, 64, fl)

    # 4. Pink Coral Tubes, Cyan Gem, Cute Cyan Pixel Eye, Dark Teal Under-rim
    ab.reg("pink_coral", 384, 64, 64, 64, ab.make_pix(64, 64, PINK, seed=33, border=(PINK[0], PINK[4])))
    ab.reg("em_dark", 448, 64, 64, 64, ab.make_pix(64, 64, EM_DARK, seed=37, border=(EM_DARK[0], EM_DARK[4])))
    ga, ge = ab.make_gem_tile(CYAN, emit_scale=0.75)
    ab.reg("cyan_gem", 256, 128, 32, 32, ga, ge)
    ea, ee = ab.make_eye_tile("#3EC4A3", "#129EB0", "#38E5F0", "#7AF9FF")
    ab.reg("eye_front", 288, 128, 32, 32, ea, ee)
    return ab.save("temple_turtle")


def make_nautilus_atlas():
    out_dir = os.path.join(PETS_ROOT, "nautilus")
    ab = AtlasBuilder(os.path.join(out_dir, "textures"))

    NAVY    = [hx("#121738"), hx("#1D2659"), hx("#2B3B80"), hx("#3E54A8"), hx("#5A73CC")]
    GOLD    = [hx("#8A4E16"), hx("#BF7324"), hx("#E69C3A"), hx("#FFC966"), hx("#FFF0B0")]
    CREAM   = [hx("#9E7A4A"), hx("#CCA670"), hx("#F0CE97"), hx("#FFE8BD"), hx("#FFF8E0")]
    MINT    = [hx("#277566"), hx("#3CA38D"), hx("#5CCEB3"), hx("#8CF0D5"), hx("#C4FFF0")]
    EMERALD = [hx("#085936"), hx("#11945A"), hx("#26D482"), hx("#63FAAD"), hx("#BAFFD9")]

    # 1. Royal Aztec Nautilus Shell Tapestry (64x64 -> 128x128): Cobalt-Navy + Cream-Gold Concentric Diamonds!
    tp = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            n = (hhash(x, y, 301) % 100) / 100.0
            tp[y, x] = NAVY[int(np.clip(round((0.45 + (n - 0.5) * 0.35) * 4), 0, 4))]
    # Gold side vertical border stripes
    tp[:, 0:6] = GOLD[2]; tp[:, 58:64] = GOLD[2]
    tp[:, 6:8] = CREAM[3]; tp[:, 56:58] = CREAM[3]
    tp[0:5, :] = GOLD[3]; tp[59:64, :] = GOLD[1]
    # Center Bold Aztec Diamond Medallion
    for y in range(64):
        for x in range(64):
            d = abs(x - 31.5) + abs(y - 31.5)
            if 15 <= d <= 18:
                tp[y, x] = GOLD[3]
            elif 11 <= d < 15:
                tp[y, x] = CREAM[3]
            elif 6 <= d < 11:
                tp[y, x] = NAVY[2]
            elif d < 6:
                tp[y, x] = GOLD[3] if d > 2.5 else CREAM[4]
    tp128 = np.array(Image.fromarray(tp, "RGB").resize((128, 128), Image.NEAREST))
    ab.reg("shell_tapestry", 0, 0, 128, 128, tp128)

    # 2. Side Spiral Face (64x64 -> 128x128): Golden-Cream Spiral Whorl over Cobalt Navy!
    sw = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            dx, dy = x - 31.5, y - 31.5
            r = math.sqrt(dx * dx + dy * dy)
            ang = math.atan2(dy, dx)
            # Logarithmic spiral band value
            sv = ((r * 0.42 - ang / (2 * math.pi) * 4.5) % 1.0)
            if sv < 0.46:
                sw[y, x] = NAVY[2] if (hhash(x, y, 307) % 3) else NAVY[1]
            elif sv < 0.72:
                sw[y, x] = GOLD[2]
            else:
                sw[y, x] = CREAM[3]
    sw128 = np.array(Image.fromarray(sw, "RGB").resize((128, 128), Image.NEAREST))
    ab.reg("shell_spiral", 128, 0, 128, 128, sw128)

    # 3. Gold Band, Cream Rib, Navy Plate, Side Fin Diamond, Mint Skin, Emerald Gem, Eye
    ab.reg("gold", 256, 0, 64, 64, ab.make_pix(64, 64, GOLD, seed=41, border=(GOLD[0], GOLD[4])))
    ab.reg("cream", 320, 0, 64, 64, ab.make_pix(64, 64, CREAM, seed=43, border=(CREAM[0], CREAM[4])))
    ab.reg("navy", 384, 0, 64, 64, ab.make_pix(64, 64, NAVY, seed=47, border=(NAVY[0], NAVY[4])))
    ab.reg("mint", 448, 0, 64, 64, ab.make_pix(64, 64, MINT, seed=51, border=(MINT[0], MINT[4])))

    # Dorsal block with dark navy dot
    db = ab.make_pix(64, 64, CREAM, seed=53, border=(GOLD[1], CREAM[4]))
    db[22:42, 22:42] = NAVY[1]
    ab.reg("dorsal_block", 256, 64, 64, 64, db)

    # Side fin (navy + gold rim + concentric diamond)
    fn = ab.make_pix(64, 64, NAVY, seed=57, border=(GOLD[2], CREAM[3]))
    fn[16:48, 16:48] = GOLD[3]; fn[22:42, 22:42] = NAVY[2]; fn[28:36, 28:36] = CREAM[3]
    ab.reg("side_fin", 320, 64, 64, 64, fn)

    ga, ge = ab.make_gem_tile(EMERALD, emit_scale=0.75)
    ab.reg("emerald_gem", 384, 64, 32, 32, ga, ge)
    ea, ee = ab.make_eye_tile("#5CCEB3", "#129EB0", "#38E5F0", "#7AF9FF")
    ab.reg("eye_front", 416, 64, 32, 32, ea, ee)
    return ab.save("nautilus")


def make_abyss_angler_atlas():
    out_dir = os.path.join(PETS_ROOT, "abyss_angler")
    ab = AtlasBuilder(os.path.join(out_dir, "textures"))

    NAVY    = [hx("#0A0D24"), hx("#11193D"), hx("#1A275C"), hx("#25397D"), hx("#3650A3")]
    CYAN    = [hx("#0D7B91"), hx("#1BB8CC"), hx("#42F0FF"), hx("#99FAFF"), hx("#E0FFFF")]
    PURPLE  = [hx("#3B1059"), hx("#631E91"), hx("#8C30C7"), hx("#B84FF5"), hx("#DC8CFF")]
    TEAL    = [hx("#0D6969"), hx("#189C96"), hx("#2ED1C6"), hx("#66F2E4")]
    YELLOW  = [hx("#A66008"), hx("#D98E14"), hx("#FFC424"), hx("#FFE566")]
    FANG    = [hx("#8A6D4E"), hx("#C2A078"), hx("#E8CCA2"), hx("#FFF0D1")]
    THROAT  = [hx("#29061A"), hx("#590C36"), hx("#96185A"), hx("#D92982")]

    # 1. Bioluminescent Navy Fish Body (64x64 -> 256x256 polar map): Glowing Cyan Flank Diamonds & Lateral Dots!
    bp = np.zeros((64, 64, 3), dtype=np.uint8)
    be = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            n = (hhash(x // 2, y // 2, 401) % 100) / 100.0
            bp[y, x] = NAVY[int(np.clip(round((0.42 + (n - 0.5) * 0.35) * 4), 0, 4))]

    # Left, Right & Back Glowing Cyan Diamonds!
    for (dcx, dcy, rad) in [(14, 32, 7), (50, 32, 7), (32, 50, 5), (32, 16, 4)]:
        for y in range(64):
            for x in range(64):
                d = abs(x - dcx) + abs(y - dcy)
                if rad - 2 <= d <= rad or d <= 2:
                    bp[y, x] = CYAN[2]; be[y, x] = CYAN[2]
                    if d <= 1:
                        bp[y, x] = CYAN[3]; be[y, x] = CYAN[3]
    # Glowing Lateral-Line Cyan Pixel Dots sweeping around lower body!
    for ang_deg in range(0, 360, 20):
        ar = math.radians(ang_deg)
        px = int(round(31.5 + math.cos(ar) * 24))
        py = int(round(31.5 + math.sin(ar) * 24))
        if 2 <= px < 62 and 2 <= py < 62:
            bp[py - 1:py + 1, px - 1:px + 1] = CYAN[2]
            be[py - 1:py + 1, px - 1:px + 1] = CYAN[2]

    bp256 = np.array(Image.fromarray(bp, "RGB").resize((256, 256), Image.NEAREST))
    be256 = np.array(Image.fromarray(be, "RGB").resize((256, 256), Image.NEAREST))
    ab.reg("body_bio", 0, 0, 256, 256, bp256, be256)

    # 2. Solid Navy, Purple Fin & Purple Foot Spiral, Teal Fin, Golden Stalk, Cyan Lantern, Fang, Throat, Magenta Angry Eye!
    ab.reg("navy", 256, 0, 64, 64, ab.make_pix(64, 64, NAVY, seed=61, border=(NAVY[0], NAVY[4])))
    ab.reg("purple", 320, 0, 64, 64, ab.make_pix(64, 64, PURPLE, seed=63, border=(PURPLE[0], PURPLE[4])))
    pf = ab.make_pix(64, 64, PURPLE, seed=65, border=(PURPLE[0], PURPLE[4]))
    pf[14:50, 14:50] = PURPLE[0]; pf[20:44, 20:44] = PURPLE[3]; pf[28:36, 28:36] = PURPLE[1]
    ab.reg("purple_foot", 384, 0, 64, 64, pf)
    ab.reg("teal_fin", 448, 0, 64, 64, ab.make_pix(64, 64, TEAL, seed=67, border=(TEAL[0], TEAL[3])))

    ab.reg("yellow_stalk", 256, 64, 64, 64, ab.make_pix(64, 64, YELLOW, seed=71, border=(YELLOW[0], YELLOW[3])))
    lt = ab.make_pix(64, 64, CYAN[1:], seed=73, border=(CYAN[1], CYAN[4]), grain=0.4)
    ab.reg("lantern_glow", 320, 64, 64, 64, lt, lt)
    ab.reg("fang", 384, 64, 64, 64, ab.make_pix(64, 64, FANG, seed=75, border=(FANG[0], FANG[3]), grain=0.45))
    th = ab.make_pix(64, 64, THROAT, seed=77, grain=0.5)
    ab.reg("throat", 448, 64, 64, 64, th, (th.astype(np.float32) * 0.45).astype(np.uint8))

    ea, ee = ab.make_eye_tile("#1A275C", "#B81474", "#FF38B8", "#FFB8EA", furious=True)
    ab.reg("eye_magenta", 256, 128, 32, 32, ea, ee)
    return ab.save("abyss_angler")


if __name__ == "__main__":
    print("TURTLE:", make_temple_turtle_atlas()[0])
    print("NAUTILUS:", make_nautilus_atlas()[0])
    print("ANGLER:", make_abyss_angler_atlas()[0])
    print("BATCH1_ATLASES_OK")
