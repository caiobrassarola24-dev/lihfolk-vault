"""
V2 High-Detail Hytale Pixel-Art Atlas Generator for ALL 10 Ocean Mythic Pets!
ZERO flat smooth squares — every tile has rich hand-crafted pixel clusters, scales, hammered gold,
carved stone, ribbed bellies, porous coral, faceted crystal & crisp 1px top/bottom bevel rims!
"""
import os
import sys
import math
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from pet_common import AtlasBuilder, PETS_ROOT, hx, hhash


def make_coral_crab_v2():
    ab = AtlasBuilder(os.path.join(PETS_ROOT, "coral_crab", "textures"))
    RED_SHELL  = [hx("#8A1520"), hx("#BD232B"), hx("#E33B2E"), hx("#F55833"), hx("#FF7E42"), hx("#FFA85C")]
    ORG_RIM    = [hx("#8C320C"), hx("#C44E15"), hx("#EB7724"), hx("#FF9C38"), hx("#FFC05E"), hx("#FFE08A")]
    CREAM_PAT  = [hx("#DE8333"), hx("#F5B049"), hx("#FFD675"), hx("#FFF2B8")]
    CLAW_RED   = [hx("#781220"), hx("#AD1D2E"), hx("#DC2E3B"), hx("#F24B4B"), hx("#FF7366")]
    PINCER_GLD = [hx("#994B12"), hx("#CC7121"), hx("#F2A541"), hx("#FFC966"), hx("#FFE699")]
    INDIGO     = [hx("#120E1F"), hx("#1E1833"), hx("#2E274A"), hx("#413866"), hx("#5A4F87")]
    STAR_GLD   = [hx("#A6500E"), hx("#D97B18"), hx("#F7B32B"), hx("#FFD954"), hx("#FFF296")]
    CYAN_CORAL = [hx("#0A556B"), hx("#1485A3"), hx("#24BAD1"), hx("#4CE3ED"), hx("#8CF7FC")]
    PINK_CORAL = [hx("#75123D"), hx("#AD215C"), hx("#DE3E80"), hx("#F76AA3"), hx("#FFA1C8")]
    LEG_TEAL   = [hx("#09525E"), hx("#138491"), hx("#24B8C2"), hx("#4CE0E6"), hx("#85F5F7")]
    EMERALD    = [hx("#0A5E3B"), hx("#14945C"), hx("#28CF7E"), hx("#5CF2A4"), hx("#B3FFD4")]

    sp = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            dx, dy = (x - 31.5) / 31.5, (y - 31.5) / 31.5
            r = math.sqrt(dx * dx + dy * dy)
            n = (hhash(x, y, 101) % 100) / 100.0
            val = 0.40 + (1.0 - min(1.0, r)) * 0.25 + (n - 0.5) * 0.28
            if r > 0.78: val += 0.22
            if ((x + y) % 4 == 0) and (x % 2 == 0): val -= 0.14
            sp[y, x] = RED_SHELL[int(np.clip(round(val * 5), 0, 5))]
    def dd(dcx, dcy, rad, oc, mc, ic, dc):
        for y in range(64):
            for x in range(64):
                d = abs(x - dcx) + abs(y - dcy)
                if d == rad + 1: sp[y, x] = RED_SHELL[0]
                elif d <= rad:
                    sp[y, x] = oc if d >= rad - 1 else (mc if d >= rad - 3 else (ic if d >= rad - 4 else dc))
    dd(31, 31, 11, CREAM_PAT[2], RED_SHELL[3], CREAM_PAT[3], ORG_RIM[2])
    for fx, fy, fr in [(31, 13, 6), (31, 49, 6), (13, 31, 6), (49, 31, 6)]:
        dd(fx, fy, fr, CREAM_PAT[2], RED_SHELL[3], CREAM_PAT[3], ORG_RIM[3])
    for fx, fy in [(17, 17), (45, 17), (17, 45), (45, 45)]:
        dd(fx, fy, 4, CREAM_PAT[2], ORG_RIM[2], CREAM_PAT[3], RED_SHELL[3])
    ab.reg("shell_top", 0, 0, 256, 256, np.array(Image.fromarray(sp, "RGB").resize((256, 256), Image.NEAREST)))

    rim = ab.make_pix(64, 64, ORG_RIM, seed=21, border=(ORG_RIM[0], ORG_RIM[5]), pattern="brick")
    rim[16:48, 28:36] = ORG_RIM[4]
    ab.reg("rim_orange", 256, 0, 64, 64, rim)
    ab.reg("claw_red", 320, 0, 64, 64, ab.make_pix(64, 64, CLAW_RED, seed=31, border=(CLAW_RED[0], CLAW_RED[4]), pattern="scale"))
    cr = ab.make_pix(64, 64, CLAW_RED, seed=35, border=(CLAW_RED[0], CLAW_RED[4]), pattern="brick")
    cr[12:52, 12:52] = CLAW_RED[0]; cr[16:48, 16:48] = CREAM_PAT[2]; cr[22:42, 22:42] = CLAW_RED[2]; cr[28:36, 28:36] = CREAM_PAT[3]
    ab.reg("claw_rune", 384, 0, 64, 64, cr)
    ab.reg("pincer_gold", 448, 0, 64, 64, ab.make_pix(64, 64, PINCER_GLD, seed=41, border=(PINCER_GLD[0], PINCER_GLD[4]), pattern="rib"))
    ab.reg("body_indigo", 256, 64, 64, 64, ab.make_pix(64, 64, INDIGO, seed=51, border=(INDIGO[0], INDIGO[4]), pattern="brick"))
    st = ab.make_pix(64, 64, STAR_GLD, seed=61, border=(STAR_GLD[0], STAR_GLD[4]), pattern="coral")
    ab.reg("starfish_gold", 320, 64, 64, 64, st)
    ea, ee = ab.make_eye_tile("#E03A2F", "#129EB0", "#38E5F0", "#75FAFF")
    ab.reg("eye_front", 384, 64, 32, 32, ea, ee)
    ga, ge = ab.make_gem_tile(EMERALD, emit_scale=0.72)
    ab.reg("gem_emerald", 416, 64, 32, 32, ga, ge)
    ab.reg("coral_cyan", 256, 128, 64, 64, ab.make_pix(64, 64, CYAN_CORAL, seed=71, border=(CYAN_CORAL[0], CYAN_CORAL[4]), pattern="coral"))
    ab.reg("coral_pink", 320, 128, 64, 64, ab.make_pix(64, 64, PINK_CORAL, seed=81, border=(PINK_CORAL[0], PINK_CORAL[4]), pattern="coral"))
    ab.reg("leg_teal", 384, 128, 64, 64, ab.make_pix(64, 64, LEG_TEAL, seed=91, border=(LEG_TEAL[0], LEG_TEAL[4]), pattern="scale"))
    ab.reg("leg_red", 448, 128, 64, 64, ab.make_pix(64, 64, CLAW_RED, seed=95, border=(CLAW_RED[0], CLAW_RED[4]), pattern="rib"))
    ab.save("coral_crab")


def make_temple_turtle_v2():
    ab = AtlasBuilder(os.path.join(PETS_ROOT, "temple_turtle", "textures"))
    EM_DARK = [hx("#062124"), hx("#0B3B3E"), hx("#135C5C"), hx("#1F827B"), hx("#32AD9F")]
    GOLD    = [hx("#7D440D"), hx("#B56C18"), hx("#E39C2E"), hx("#FFC64F"), hx("#FFE894")]
    CYAN    = [hx("#0D697D"), hx("#169BB3"), hx("#2BE0ED"), hx("#7AF9FF"), hx("#D4FFFF")]
    MINT    = [hx("#145C50"), hx("#228C77"), hx("#3EC4A3"), hx("#6FE6C3"), hx("#A8F7DD")]
    CREAM   = [hx("#7D6440"), hx("#AD8E61"), hx("#DEC392"), hx("#F5E2B8"), hx("#FFF5D6")]
    PINK    = [hx("#7A1D2F"), hx("#B83348"), hx("#E85D6D"), hx("#FF8A96"), hx("#FFB8BF")]
    MOSS    = [hx("#21401B"), hx("#3D6E2C"), hx("#68A148"), hx("#96C761")]

    sp = np.zeros((64, 64, 3), dtype=np.uint8)
    se = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            dx, dy = (x - 31.5) / 31.5, (y - 31.5) / 31.5
            r = math.sqrt(dx * dx + dy * dy)
            n = (hhash(x, y, 201) % 100) / 100.0
            val = 0.36 + (1.0 - min(1.0, r)) * 0.25 + (n - 0.5) * 0.30
            if (x % 3 == 0 and y % 3 == 0): val -= 0.16
            sp[y, x] = EM_DARK[int(np.clip(round(val * 4), 0, 4))]
            ang = math.atan2(dy, dx)
            if 0.36 <= r <= 0.42 or (r > 0.40 and abs((ang % (math.pi / 3)) - math.pi / 6) < 0.09):
                sp[y, x] = EM_DARK[0]
    for y in range(64):
        for x in range(64):
            d = abs(x - 31.5) + abs(y - 31.5)
            if d <= 10.5:
                if d <= 3.5: sp[y, x] = CYAN[3]; se[y, x] = CYAN[2]
                elif d <= 5.5: sp[y, x] = GOLD[3]
                elif d <= 7.5: sp[y, x] = EM_DARK[1]
                elif d <= 9.5: sp[y, x] = GOLD[3]
                else: sp[y, x] = EM_DARK[0]
    for k in range(8):
        a = k * math.pi / 4.0
        px, py = int(round(31.5 + math.cos(a) * 11.5)), int(round(31.5 + math.sin(a) * 11.5))
        sp[py - 1:py + 2, px - 1:px + 2] = GOLD[3]
    for k in range(6):
        a = math.radians(k * 60 + 30)
        scx, scy = 31.5 + math.cos(a) * 20.0, 31.5 + math.sin(a) * 20.0
        for t in np.linspace(0, 2.3 * math.pi, 44):
            rr = 1.2 + t * 0.82
            wx, wy = int(round(scx + math.cos(t + a) * rr)), int(round(scy + math.sin(t + a) * rr))
            if 2 <= wx < 62 and 2 <= wy < 62:
                sp[wy - 1:wy + 1, wx - 1:wx + 1] = CYAN[2]
                sp[wy, wx] = GOLD[3] if t > 4.8 else CYAN[3]
                se[wy, wx] = CYAN[1]
    ab.reg("shell_top", 0, 0, 256, 256,
           np.array(Image.fromarray(sp, "RGB").resize((256, 256), Image.NEAREST)),
           np.array(Image.fromarray(se, "RGB").resize((256, 256), Image.NEAREST)))

    ab.reg("gold", 256, 0, 64, 64, ab.make_pix(64, 64, GOLD, seed=11, border=(GOLD[0], GOLD[4]), pattern="metal"))
    bk = ab.make_pix(64, 64, GOLD, seed=13, border=(GOLD[0], GOLD[4]), pattern="metal")
    bk[12:52, 12:52] = GOLD[0]; bk[18:46, 18:46] = GOLD[3]; bk[26:38, 26:38] = GOLD[1]
    ab.reg("gold_buckle", 320, 0, 64, 64, bk)
    ab.reg("moss_gold", 384, 0, 64, 64, ab.make_pix(64, 64, MOSS, seed=17, border=(MOSS[0], GOLD[3]), pattern="brick"))
    ab.reg("cream", 448, 0, 64, 64, ab.make_pix(64, 64, CREAM, seed=21, border=(CREAM[0], CREAM[4]), pattern="rib"))
    ab.reg("mint", 256, 64, 64, 64, ab.make_pix(64, 64, MINT, seed=25, border=(MINT[0], MINT[4]), pattern="scale"))
    fl = ab.make_pix(64, 64, MINT, seed=29, border=(MINT[0], MINT[4]), pattern="scale")
    fl[10:16, 14:50] = GOLD[3]; fl[10:50, 44:50] = GOLD[3]; fl[44:50, 14:50] = GOLD[3]
    fl[22:50, 14:20] = GOLD[3]; fl[22:28, 14:38] = GOLD[3]; fl[22:38, 32:38] = GOLD[3]; fl[32:38, 24:38] = GOLD[3]
    ab.reg("flipper_rune", 320, 64, 64, 64, fl)
    ab.reg("pink_coral", 384, 64, 64, 64, ab.make_pix(64, 64, PINK, seed=33, border=(PINK[0], PINK[4]), pattern="coral"))
    ab.reg("em_dark", 448, 64, 64, 64, ab.make_pix(64, 64, EM_DARK, seed=37, border=(EM_DARK[0], EM_DARK[4]), pattern="brick"))
    ga, ge = ab.make_gem_tile(CYAN, emit_scale=0.75)
    ab.reg("cyan_gem", 256, 128, 32, 32, ga, ge)
    ea, ee = ab.make_eye_tile("#3EC4A3", "#129EB0", "#38E5F0", "#7AF9FF")
    ab.reg("eye_front", 288, 128, 32, 32, ea, ee)
    ab.save("temple_turtle")


def make_nautilus_v2():
    ab = AtlasBuilder(os.path.join(PETS_ROOT, "nautilus", "textures"))
    NAVY    = [hx("#0E1330"), hx("#1A2354"), hx("#2B3B80"), hx("#3E54A8"), hx("#5A73CC")]
    GOLD    = [hx("#7D4410"), hx("#BA6E1E"), hx("#E69C3A"), hx("#FFC966"), hx("#FFF0B0")]
    CREAM   = [hx("#8F6D3F"), hx("#C29B65"), hx("#F0CE97"), hx("#FFE8BD"), hx("#FFF8E0")]
    MINT    = [hx("#1F6356"), hx("#359681"), hx("#5CCEB3"), hx("#8CF0D5"), hx("#C4FFF0")]
    EMERALD = [hx("#085936"), hx("#11945A"), hx("#26D482"), hx("#63FAAD"), hx("#BAFFD9")]

    # Rich Aztec Cobalt & Gold Diamond Tapestry (ZERO plain cream strips!)
    tp = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            n = (hhash(x // 2, y // 2, 301) % 100) / 100.0
            tp[y, x] = NAVY[int(np.clip(round((0.42 + (n - 0.5) * 0.40) * 4), 0, 4))]
            if y % 8 == 0: tp[y, x] = NAVY[0]
    tp[:, 0:7] = GOLD[2]; tp[:, 57:64] = GOLD[2]
    tp[:, 7:10] = CREAM[3]; tp[:, 54:57] = CREAM[3]
    tp[0:6, :] = GOLD[3]; tp[58:64, :] = GOLD[1]
    for y in range(64):
        for x in range(64):
            d = abs(x - 31.5) + abs(y - 31.5)
            if 16 <= d <= 20: tp[y, x] = GOLD[3]
            elif 12 <= d < 16: tp[y, x] = CREAM[3]
            elif 7 <= d < 12: tp[y, x] = NAVY[1]
            elif d < 7: tp[y, x] = GOLD[3] if d > 3 else CREAM[4]
    ab.reg("shell_tapestry", 0, 0, 128, 128, np.array(Image.fromarray(tp, "RGB").resize((128, 128), Image.NEAREST)))

    # Bold 2.6-Turn Golden/Cobalt Spiral Whorl with crisp dark mortar grooves!
    sw = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            dx, dy = x - 31.5, y - 31.5
            r = math.sqrt(dx * dx + dy * dy)
            ang = math.atan2(dy, dx)
            sv = ((r * 0.11 - ang / (2 * math.pi)) % 1.0)
            n = (hhash(x // 2, y // 2, 309) % 100) / 100.0
            if sv < 0.08: sw[y, x] = NAVY[0]
            elif sv < 0.44: sw[y, x] = NAVY[2] if n > 0.4 else NAVY[1]
            elif sv < 0.52: sw[y, x] = GOLD[0]
            elif sv < 0.78: sw[y, x] = GOLD[2] if n > 0.4 else GOLD[3]
            else: sw[y, x] = CREAM[3] if n > 0.35 else CREAM[2]
    ab.reg("shell_spiral", 128, 0, 128, 128, np.array(Image.fromarray(sw, "RGB").resize((128, 128), Image.NEAREST)))

    ab.reg("gold", 256, 0, 64, 64, ab.make_pix(64, 64, GOLD, seed=41, border=(GOLD[0], GOLD[4]), pattern="metal"))
    ab.reg("cream", 320, 0, 64, 64, ab.make_pix(64, 64, CREAM, seed=43, border=(CREAM[0], CREAM[4]), pattern="rib"))
    ab.reg("navy", 384, 0, 64, 64, ab.make_pix(64, 64, NAVY, seed=47, border=(NAVY[0], NAVY[4]), pattern="brick"))
    ab.reg("mint", 448, 0, 64, 64, ab.make_pix(64, 64, MINT, seed=51, border=(MINT[0], MINT[4]), pattern="organic"))
    db = ab.make_pix(64, 64, CREAM, seed=53, border=(GOLD[1], CREAM[4]), pattern="brick")
    db[20:44, 20:44] = NAVY[1]; db[24:40, 24:40] = NAVY[3]
    ab.reg("dorsal_block", 256, 64, 64, 64, db)
    fn = ab.make_pix(64, 64, NAVY, seed=57, border=(GOLD[2], CREAM[3]), pattern="brick")
    fn[14:50, 14:50] = GOLD[3]; fn[20:44, 20:44] = NAVY[2]; fn[26:38, 26:38] = CREAM[3]
    ab.reg("side_fin", 320, 64, 64, 64, fn)
    ga, ge = ab.make_gem_tile(EMERALD, emit_scale=0.75)
    ab.reg("emerald_gem", 384, 64, 32, 32, ga, ge)
    ea, ee = ab.make_eye_tile("#5CCEB3", "#129EB0", "#38E5F0", "#7AF9FF")
    ab.reg("eye_front", 416, 64, 32, 32, ea, ee)
    ab.save("nautilus")


def make_abyss_angler_v2():
    ab = AtlasBuilder(os.path.join(PETS_ROOT, "abyss_angler", "textures"))
    NAVY    = [hx("#080A1F"), hx("#10173A"), hx("#1B285E"), hx("#283E85"), hx("#3B59B5")]
    CYAN    = [hx("#0D7B91"), hx("#1BB8CC"), hx("#42F0FF"), hx("#99FAFF"), hx("#E0FFFF")]
    PURPLE  = [hx("#330D4F"), hx("#5B1B87"), hx("#8C30C7"), hx("#B84FF5"), hx("#DC8CFF")]
    TEAL    = [hx("#0A5C5C"), hx("#16918B"), hx("#2ED1C6"), hx("#66F2E4")]
    YELLOW  = [hx("#995506"), hx("#D48712"), hx("#FFC424"), hx("#FFE875")]
    FANG    = [hx("#7D6042"), hx("#BA9870"), hx("#E8CCA2"), hx("#FFF2D6")]
    THROAT  = [hx("#29061A"), hx("#590C36"), hx("#96185A"), hx("#D92982")]

    bp = np.zeros((64, 64, 3), dtype=np.uint8)
    be = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            n = (hhash(x // 2, y // 2, 401) % 100) / 100.0
            val = 0.42 + (n - 0.5) * 0.35
            if (x % 4 == 0) or (y % 4 == 0): val -= 0.18
            bp[y, x] = NAVY[int(np.clip(round(val * 4), 0, 4))]
    for dcx, dcy, rad in [(14, 32, 7), (50, 32, 7), (32, 50, 5), (32, 16, 4)]:
        for y in range(64):
            for x in range(64):
                d = abs(x - dcx) + abs(y - dcy)
                if rad - 2 <= d <= rad or d <= 2:
                    bp[y, x] = CYAN[2]; be[y, x] = CYAN[2]
                    if d <= 1: bp[y, x] = CYAN[3]; be[y, x] = CYAN[3]
    for ang_deg in range(0, 360, 18):
        ar = math.radians(ang_deg)
        px, py = int(round(31.5 + math.cos(ar) * 24)), int(round(31.5 + math.sin(ar) * 24))
        if 2 <= px < 62 and 2 <= py < 62:
            bp[py - 1:py + 1, px - 1:px + 1] = CYAN[2]; be[py - 1:py + 1, px - 1:px + 1] = CYAN[2]
    ab.reg("body_bio", 0, 0, 256, 256,
           np.array(Image.fromarray(bp, "RGB").resize((256, 256), Image.NEAREST)),
           np.array(Image.fromarray(be, "RGB").resize((256, 256), Image.NEAREST)))

    ab.reg("navy", 256, 0, 64, 64, ab.make_pix(64, 64, NAVY, seed=61, border=(NAVY[0], NAVY[4]), pattern="scale"))
    ab.reg("purple", 320, 0, 64, 64, ab.make_pix(64, 64, PURPLE, seed=63, border=(PURPLE[0], PURPLE[4]), pattern="rib"))
    pf = ab.make_pix(64, 64, PURPLE, seed=65, border=(PURPLE[0], PURPLE[4]), pattern="brick")
    pf[12:52, 12:52] = PURPLE[0]; pf[18:46, 18:46] = PURPLE[3]; pf[26:38, 26:38] = PURPLE[1]
    ab.reg("purple_foot", 384, 0, 64, 64, pf)
    ab.reg("teal_fin", 448, 0, 64, 64, ab.make_pix(64, 64, TEAL, seed=67, border=(TEAL[0], TEAL[3]), pattern="rib"))
    ab.reg("yellow_stalk", 256, 64, 64, 64, ab.make_pix(64, 64, YELLOW, seed=71, border=(YELLOW[0], YELLOW[3]), pattern="rib"))
    lt = ab.make_pix(64, 64, CYAN[1:], seed=73, border=(CYAN[1], CYAN[4]), pattern="crystal", grain=0.5)
    ab.reg("lantern_glow", 320, 64, 64, 64, lt, lt)
    ab.reg("fang", 384, 64, 64, 64, ab.make_pix(64, 64, FANG, seed=75, border=(FANG[0], FANG[3]), pattern="organic", grain=0.55))
    th = ab.make_pix(64, 64, THROAT, seed=77, pattern="organic")
    ab.reg("throat", 448, 64, 64, 64, th, (th.astype(np.float32) * 0.45).astype(np.uint8))
    ea, ee = ab.make_eye_tile("#1A275C", "#B81474", "#FF38B8", "#FFB8EA", furious=True)
    ab.reg("eye_magenta", 256, 128, 32, 32, ea, ee)
    ab.save("abyss_angler")


def make_celestial_manta_v2():
    ab = AtlasBuilder(os.path.join(PETS_ROOT, "celestial_manta", "textures"))
    NAVY  = [hx("#090E29"), hx("#111B4A"), hx("#1A2D78"), hx("#2545A8"), hx("#3667D9")]
    CYAN  = [hx("#0C709C"), hx("#1AB0DB"), hx("#4AE8FF"), hx("#A3FAFF"), hx("#E3FFFF")]
    GOLD  = [hx("#8A4E0D"), hx("#C47B18"), hx("#F5B331"), hx("#FFDA66"), hx("#FFF2A8")]
    CREAM = [hx("#8F6F47"), hx("#C29D6E"), hx("#EBD0A4"), hx("#FFE9C2"), hx("#FFF7E0")]

    mp = np.zeros((64, 64, 3), dtype=np.uint8)
    me = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            dx = abs(x - 31.5) / 31.5
            n = (hhash(x, y, 501) % 100) / 100.0
            grid_d = -0.14 if (x % 4 == 0 or y % 4 == 0) else 0.0
            if dx > 0.70:
                t = (dx - 0.70) / 0.30
                c = CYAN[int(np.clip(round((0.35 + t * 0.55 + (n - 0.5) * 0.25 + grid_d) * 4), 0, 4))]
                mp[y, x] = c; me[y, x] = (c.astype(np.float32) * 0.45).astype(np.uint8)
            else:
                val = 0.25 + dx * 0.58 + (n - 0.5) * 0.28 + grid_d
                mp[y, x] = NAVY[int(np.clip(round(val * 4), 0, 4))]
    for y in range(64):
        for x in range(64):
            d = abs(x - 31.5) + abs(y - 31.5)
            if 10.5 <= d <= 12.5: mp[y, x] = GOLD[2]
            if (abs(x - 31.5) <= 1.5 and abs(y - 31.5) <= 8) or (abs(y - 31.5) <= 1.5 and abs(x - 31.5) <= 8) or d <= 4.5:
                mp[y, x] = GOLD[3]; me[y, x] = GOLD[1]
    for sx in (-1, 1):
        wx = int(31.5 + sx * 18)
        for dy in range(-7, 8):
            xc = wx + sx * (7 - abs(dy))
            if 1 <= xc < 63: mp[31 + dy, xc - 1:xc + 2] = GOLD[3]
        nodes = [(int(31.5 + sx * 8), 22), (int(31.5 + sx * 13), 30), (int(31.5 + sx * 9), 41), (int(31.5 + sx * 19), 32)]
        for (x0, y0), (x1, y1) in zip(nodes, nodes[1:]):
            for s in np.linspace(0, 1, 14):
                lx, ly = int(round(x0 + (x1 - x0) * s)), int(round(y0 + (y1 - y0) * s))
                mp[ly, lx] = CYAN[2]; me[ly, lx] = CYAN[2]
        for nx, ny in nodes:
            mp[ny - 1:ny + 2, nx - 1:nx + 2] = CYAN[3]; me[ny - 1:ny + 2, nx - 1:nx + 2] = CYAN[3]
    ab.reg("wing_top", 0, 0, 256, 256,
           np.array(Image.fromarray(mp, "RGB").resize((256, 256), Image.NEAREST)),
           np.array(Image.fromarray(me, "RGB").resize((256, 256), Image.NEAREST)))

    ab.reg("navy", 256, 0, 64, 64, ab.make_pix(64, 64, NAVY, seed=11, border=(NAVY[0], NAVY[4]), pattern="scale"))
    cy = ab.make_pix(64, 64, CYAN, seed=13, border=(CYAN[0], CYAN[4]), pattern="crystal")
    ab.reg("cyan_tip", 320, 0, 64, 64, cy, (cy.astype(np.float32) * 0.55).astype(np.uint8))
    ab.reg("gold", 384, 0, 64, 64, ab.make_pix(64, 64, GOLD, seed=15, border=(GOLD[0], GOLD[4]), pattern="metal"))
    ab.reg("cream", 448, 0, 64, 64, ab.make_pix(64, 64, CREAM, seed=17, border=(CREAM[0], CREAM[4]), pattern="rib"))
    ea, ee = ab.make_eye_tile("#1A2D78", "#129EB0", "#38E5F0", "#7AF9FF")
    ab.reg("eye_front", 256, 64, 32, 32, ea, ee)
    ab.save("celestial_manta")


def make_lunar_jelly_v2():
    ab = AtlasBuilder(os.path.join(PETS_ROOT, "lunar_jelly", "textures"))
    PURP   = [hx("#240D42"), hx("#3F1870"), hx("#662AA8"), hx("#8F45D9"), hx("#BC7AFF")]
    LAV    = [hx("#5A2C85"), hx("#8549BA"), hx("#B875ED"), hx("#DDA8FF"), hx("#F2D4FF")]
    GOLD   = [hx("#8A4E0D"), hx("#C47D1A"), hx("#F5B836"), hx("#FFE070"), hx("#FFF5B8")]
    CYAN   = [hx("#0E7D9C"), hx("#1EB5D6"), hx("#4CEBFF"), hx("#A6FAFF"), hx("#E3FFFF")]

    jp = np.zeros((64, 64, 3), dtype=np.uint8)
    je = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            dx, dy = (x - 31.5) / 31.5, (y - 31.5) / 31.5
            r = math.sqrt(dx * dx + dy * dy)
            n = (hhash(x, y, 601) % 100) / 100.0
            val = 0.25 + r * 0.45 + (n - 0.5) * 0.28
            if abs(r - 0.55) < 0.04 or abs(r - 0.82) < 0.04: val -= 0.25
            jp[y, x] = PURP[int(np.clip(round(val * 4), 0, 4))]
    jp[26:38, 30:34] = GOLD[3]; jp[30:34, 26:38] = GOLD[3]
    je[26:38, 30:34] = GOLD[1]; je[30:34, 26:38] = GOLD[1]
    # Note: polar_dome maps +Y (Back) to top of image (y=14), -Y (Front) to bottom (y=50)!
    for mcx, mcy in [(13, 32), (51, 32), (32, 14)]:
        for y in range(64):
            for x in range(64):
                d1 = math.sqrt((x - mcx) ** 2 + (y - mcy) ** 2)
                d2 = math.sqrt((x - (mcx + 2.2)) ** 2 + (y - (mcy - 1.5)) ** 2)
                if d1 <= 5.5 and d2 >= 3.8: jp[y, x] = CYAN[2]; je[y, x] = CYAN[2]
        for ox, oy in [(-6, -4), (6, 4)]:
            si, sj = mcx + ox, mcy + oy
            if 2 <= si < 62 and 2 <= sj < 62:
                jp[sj - 1:sj + 2, si] = GOLD[3]; jp[sj, si - 1:si + 2] = GOLD[3]; je[sj, si] = GOLD[2]
    ab.reg("bell_top", 0, 0, 256, 256,
           np.array(Image.fromarray(jp, "RGB").resize((256, 256), Image.NEAREST)),
           np.array(Image.fromarray(je, "RGB").resize((256, 256), Image.NEAREST)))

    ab.reg("purple", 256, 0, 64, 64, ab.make_pix(64, 64, PURP, seed=21, border=(PURP[0], PURP[4]), pattern="brick"))
    ab.reg("lavender", 320, 0, 64, 64, ab.make_pix(64, 64, LAV, seed=23, border=(LAV[0], LAV[4]), pattern="rib"))
    gd = ab.make_pix(64, 64, GOLD, seed=25, border=(GOLD[0], GOLD[4]), pattern="metal")
    ab.reg("gold", 384, 0, 64, 64, gd, (gd.astype(np.float32) * 0.28).astype(np.uint8))
    co = ab.make_pix(64, 64, CYAN[1:], seed=27, pattern="crystal", grain=0.5)
    ab.reg("core_glow", 448, 0, 64, 64, co, co)
    rb = ab.make_pix(64, 64, CYAN[:4], seed=29, border=(CYAN[0], CYAN[3]), pattern="scale")
    rb[52:64, :] = GOLD[3]; rb[16:40, 20:44] = CYAN[3]; rb[22:34, 26:38] = CYAN[1]
    ab.reg("ribbon_fin", 256, 64, 64, 64, rb, (rb.astype(np.float32) * 0.45).astype(np.uint8))
    ea, ee = ab.make_eye_tile("#8C4FC2", "#129EB0", "#38E5F0", "#7AF9FF")
    ab.reg("eye_front", 320, 64, 32, 32, ea, ee)
    ab.save("lunar_jelly")


def make_royal_seahorse_v2():
    ab = AtlasBuilder(os.path.join(PETS_ROOT, "royal_seahorse", "textures"))
    TEAL    = [hx("#084247"), hx("#116F75"), hx("#1EA8A8"), hx("#3ED4CC"), hx("#7AF2E8")]
    GOLD    = [hx("#8A4E0D"), hx("#C47C18"), hx("#F5B633"), hx("#FFDE6B"), hx("#FFF4B0")]
    CREAM   = [hx("#8F714B"), hx("#C2A174"), hx("#EBD2A7"), hx("#FFEBC7"), hx("#FFF9E3")]
    CORAL   = [hx("#992B2B"), hx("#D44944"), hx("#F7756B"), hx("#FFA396")]
    RUBY    = [hx("#700A26"), hx("#B31743"), hx("#E3295B"), hx("#FF5985"), hx("#FF9EB8")]
    CYAN    = [hx("#127B9C"), hx("#2BC2E0"), hx("#68ECFF"), hx("#B8FAFF")]
    EMERALD = [hx("#085936"), hx("#11945A"), hx("#26D482"), hx("#63FAAD"), hx("#BAFFD9")]

    ts = ab.make_pix(64, 64, TEAL, seed=31, border=(GOLD[1], GOLD[3]), pattern="scale")
    ts[10:16, :] = GOLD[3]; ts[48:54, :] = GOLD[3]
    for k in range(8, 56, 16):
        ts[22:42, k:k + 8] = GOLD[3]; ts[26:38, k + 2:k + 6] = TEAL[1]
    ab.reg("teal_aztec", 0, 0, 64, 64, ts)

    sp = ab.make_pix(64, 64, TEAL, seed=33, pattern="scale")
    for t in np.linspace(0, 3.2 * math.pi, 140):
        rr = 3.0 + t * 2.5
        si, sj = int(round(31.5 + math.cos(t) * rr)), int(round(31.5 + math.sin(t) * rr))
        if 2 <= si < 62 and 2 <= sj < 62:
            sp[sj - 2:sj + 3, si - 2:si + 3] = GOLD[2]; sp[sj - 1:sj + 2, si - 1:si + 2] = GOLD[4]
    ab.reg("tail_spiral", 64, 0, 64, 64, sp)

    ab.reg("cream_belly", 128, 0, 64, 64, ab.make_pix(64, 64, CREAM, seed=35, border=(CREAM[0], CREAM[4]), pattern="rib"))
    sn = ab.make_pix(64, 64, CORAL, seed=37, border=(CORAL[0], CORAL[3]), pattern="organic")
    sn[24:40, 14:24] = hx("#4A1419"); sn[24:40, 40:50] = hx("#4A1419")
    ab.reg("snout_front", 192, 0, 64, 64, sn)
    ab.reg("coral", 256, 0, 64, 64, ab.make_pix(64, 64, CORAL, seed=39, border=(CORAL[0], CORAL[3]), pattern="organic"))
    ab.reg("gold", 320, 0, 64, 64, ab.make_pix(64, 64, GOLD, seed=41, border=(GOLD[0], GOLD[4]), pattern="metal"))
    ab.reg("cheek_white", 384, 0, 64, 64, ab.make_pix(64, 64, CREAM[2:], seed=43, border=(GOLD[2], CREAM[4]), pattern="rib"))
    ra, re = ab.make_gem_tile(RUBY, emit_scale=0.35)
    ab.reg("ruby_spine", 448, 0, 32, 32, ra, re)
    ca, ce = ab.make_gem_tile(CYAN, emit_scale=0.65)
    ab.reg("cyan_fin", 480, 0, 32, 32, ca, ce)
    ga, ge = ab.make_gem_tile(EMERALD, emit_scale=0.75)
    ab.reg("emerald_gem", 448, 32, 32, 32, ga, ge)
    ea, ee = ab.make_eye_tile("#F7756B", "#1459D9", "#3B9BFF", "#8CD9FF")
    ab.reg("eye_front", 480, 32, 32, 32, ea, ee)
    ab.save("royal_seahorse")


def make_kraken_king_v2():
    ab = AtlasBuilder(os.path.join(PETS_ROOT, "kraken_king", "textures"))
    MAG   = [hx("#33063D"), hx("#5E0D70"), hx("#8F19A6"), hx("#BF29D6"), hx("#E35CF7")]
    PURP  = [hx("#1D0733"), hx("#3A1161"), hx("#5E2296"), hx("#8238C7")]
    GOLD  = [hx("#8A4E0D"), hx("#C47B18"), hx("#F5B531"), hx("#FFDD66"), hx("#FFF3B0")]
    CYAN  = [hx("#0C7D8C"), hx("#1AC4CC"), hx("#4CF5F0"), hx("#A8FFFA")]
    GRN   = [hx("#0D6E2E"), hx("#1AC453"), hx("#4CFF7F"), hx("#B5FFCA")]
    SLATE = [hx("#20234A"), hx("#3D447D"), hx("#6874B8"), hx("#99A7E6")]
    HORN  = [hx("#6E5844"), hx("#A3886E"), hx("#D6BE9E"), hx("#F5E6CC")]

    kp = np.zeros((64, 64, 3), dtype=np.uint8)
    ke = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            n = (hhash(x // 2, y // 2, 701) % 100) / 100.0
            val = 0.45 + (n - 0.5) * 0.36
            if (x % 4 == 0) or (y % 4 == 0): val -= 0.14
            kp[y, x] = MAG[int(np.clip(round(val * 4), 0, 4))]
            ang = math.atan2(y - 31.5, x - 31.5)
            if abs((ang % (math.pi / 4)) - math.pi / 8) < 0.07: kp[y, x] = MAG[0]
    for dcx, dcy, rad in [(32, 48, 8), (32, 16, 7), (14, 32, 6), (50, 32, 6)]:
        for y in range(64):
            for x in range(64):
                d = abs(x - dcx) + abs(y - dcy)
                if rad - 1.5 <= d <= rad: kp[y, x] = CYAN[2]; ke[y, x] = CYAN[1]
                elif rad - 3.5 <= d < rad - 1.5: kp[y, x] = PURP[0]
                elif d <= 2.5: kp[y, x] = GRN[2]; ke[y, x] = GRN[2]
    ab.reg("dome_top", 0, 0, 256, 256,
           np.array(Image.fromarray(kp, "RGB").resize((256, 256), Image.NEAREST)),
           np.array(Image.fromarray(ke, "RGB").resize((256, 256), Image.NEAREST)))

    ab.reg("magenta", 256, 0, 64, 64, ab.make_pix(64, 64, MAG, seed=11, border=(MAG[0], MAG[4]), pattern="rib"))
    ab.reg("purple_dk", 320, 0, 64, 64, ab.make_pix(64, 64, PURP, seed=13, border=(PURP[0], PURP[3]), pattern="brick"))
    ab.reg("gold", 384, 0, 64, 64, ab.make_pix(64, 64, GOLD, seed=15, border=(GOLD[0], GOLD[4]), pattern="metal"))
    gs = ab.make_pix(64, 64, GOLD, seed=17, border=(GOLD[0], GOLD[4]), pattern="metal")
    gs[12:52, 12:52] = GOLD[0]; gs[18:46, 18:46] = GOLD[3]; gs[26:38, 26:38] = GOLD[1]
    ab.reg("gold_spiral", 448, 0, 64, 64, gs)
    br = ab.make_pix(64, 64, SLATE, seed=19, border=(SLATE[0], SLATE[3]), pattern="brick")
    br[16:48, 12:52] = SLATE[0]; br[22:42, 18:46] = SLATE[2]; br[28:36, 24:40] = SLATE[0]
    ab.reg("brow_slate", 256, 64, 64, 64, br)
    ab.reg("horn", 320, 64, 64, 64, ab.make_pix(64, 64, HORN, seed=21, border=(HORN[0], HORN[3]), pattern="rib"))
    su = ab.make_pix(64, 64, CYAN, seed=23, border=(CYAN[0], CYAN[3]), pattern="crystal")
    ab.reg("sucker_cyan", 384, 64, 64, 64, su, (su.astype(np.float32) * 0.65).astype(np.uint8))
    ga, ge = ab.make_gem_tile(CYAN, emit_scale=0.75)
    ab.reg("cyan_gem", 448, 64, 32, 32, ga, ge)
    ea, ee = ab.make_eye_tile("#3E1466", "#169E41", "#45F574", "#B8FFCB", furious=True)
    ab.reg("eye_green", 480, 64, 32, 32, ea, ee)
    ab.save("kraken_king")


def make_coral_axolotl_v2():
    ab = AtlasBuilder(os.path.join(PETS_ROOT, "coral_axolotl", "textures"))
    CREAM = [hx("#9E8063"), hx("#CFAF8F"), hx("#F2DEC4"), hx("#FFF2DE"), hx("#FFFBF0")]
    SKY   = [hx("#206E8A"), hx("#369EB8"), hx("#68D4EB"), hx("#A6F0FF"), hx("#D9FAFF")]
    GOLD  = [hx("#8F5510"), hx("#CC8721"), hx("#F7BE45"), hx("#FFE285")]
    CORAL = [hx("#99243A"), hx("#D64256"), hx("#FF7582"), hx("#FFA8AE"), hx("#FFD1D4")]
    CRYS  = [hx("#0A6161"), hx("#159E93"), hx("#35E0C9"), hx("#7DFCE6"), hx("#C7FFF5")]

    ap = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            dx = abs(x - 31.5) / 31.5
            n = (hhash(x, y, 801) % 100) / 100.0
            if dx > 0.76: ap[y, x] = GOLD[2] if dx < 0.88 else GOLD[0]
            else:
                v = 0.45 + (n - 0.5) * 0.34 - (0.16 if (x % 4 == 0 or y % 4 == 0) else 0.0)
                ap[y, x] = SKY[int(np.clip(round(v * 4), 0, 4))]
    for dcy in (16, 32, 48):
        for y in range(64):
            for x in range(64):
                d = abs(x - 31.5) + abs(y - dcy)
                if d == 10: ap[y, x] = SKY[0]
                elif 6 <= d <= 9: ap[y, x] = CREAM[3]
                elif 3 <= d < 6: ap[y, x] = SKY[2]
                elif d < 3: ap[y, x] = CREAM[4]
    ab.reg("back_mosaic", 0, 0, 256, 256, np.array(Image.fromarray(ap, "RGB").resize((256, 256), Image.NEAREST)))

    ab.reg("cream", 256, 0, 64, 64, ab.make_pix(64, 64, CREAM, seed=31, border=(CREAM[0], CREAM[4]), pattern="organic", grain=0.65))
    ab.reg("sky", 320, 0, 64, 64, ab.make_pix(64, 64, SKY, seed=33, border=(SKY[0], SKY[4]), pattern="scale"))
    ab.reg("gold", 384, 0, 64, 64, ab.make_pix(64, 64, GOLD, seed=35, border=(GOLD[0], GOLD[3]), pattern="metal"))
    ab.reg("coral_gill", 448, 0, 64, 64, ab.make_pix(64, 64, CORAL, seed=37, border=(CORAL[0], CORAL[4]), pattern="coral"))
    ab.reg("peach_spine", 256, 64, 64, 64, ab.make_pix(64, 64, [hx("#A85B3E"), hx("#DE8E68"), hx("#FFBFA0"), hx("#FFE0CE")], seed=39, pattern="rib"))
    ca, ce = ab.make_gem_tile(CRYS, emit_scale=0.55)
    ab.reg("crystal_tail", 320, 64, 32, 32, ca, ce)
    ga, ge = ab.make_gem_tile(SKY, emit_scale=0.70)
    ab.reg("cyan_gem", 352, 64, 32, 32, ga, ge)
    ea, ee = ab.make_eye_tile("#F2DEC4", "#0E69A8", "#24B8EB", "#7DF2FF")
    ab.reg("eye_front", 384, 64, 32, 32, ea, ee)
    ab.save("coral_axolotl")


def make_spectral_serpent_v2():
    ab = AtlasBuilder(os.path.join(PETS_ROOT, "spectral_serpent", "textures"))
    TEAL  = [hx("#06242C"), hx("#0D4754"), hx("#167682"), hx("#26ABAE"), hx("#4AD9D2")]
    GLOW  = [hx("#1CB5AD"), hx("#4CF5E0"), hx("#99FFF0"), hx("#DBFFFA")]
    BONE  = [hx("#6E5F4E"), hx("#9E8D77"), hx("#D4C4AC"), hx("#F2E7D3"), hx("#FFF9EB")]
    VIO   = [hx("#3D1569"), hx("#6827AD"), hx("#9B4CE8"), hx("#C482FF"), hx("#E3BDFF")]
    GOLD  = [hx("#824A0A"), hx("#BF7717"), hx("#F0B032"), hx("#FFDA6B")]

    # Crisp Transverse Glowing Spectral Ribs over Dark Armored Teal Scales!
    sr = ab.make_pix(64, 64, TEAL, seed=41, border=(TEAL[0], TEAL[3]), pattern="scale")
    se = np.zeros((64, 64, 3), dtype=np.uint8)
    for ry in range(8, 58, 16):
        sr[ry:ry + 6, 8:56] = GLOW[1]; se[ry:ry + 6, 8:56] = (GLOW[1].astype(np.float32) * 0.55).astype(np.uint8)
        sr[ry + 1:ry + 5, 14:50] = GLOW[2]; se[ry + 1:ry + 5, 14:50] = (GLOW[2].astype(np.float32) * 0.65).astype(np.uint8)
    ab.reg("serpent_rib", 0, 0, 64, 64, sr, se)

    sp = ab.make_pix(64, 64, TEAL, seed=43, pattern="scale")
    spe = np.zeros((64, 64, 3), dtype=np.uint8)
    sp[6:58, 28:36] = GLOW[2]; spe[6:58, 28:36] = (GLOW[2].astype(np.float32) * 0.7).astype(np.uint8)
    for ry in (16, 30, 44):
        sp[ry:ry + 6, 12:52] = GLOW[1]; spe[ry:ry + 6, 12:52] = (GLOW[1].astype(np.float32) * 0.6).astype(np.uint8)
    ab.reg("serpent_back", 64, 0, 64, 64, sp, spe)

    an = ab.make_pix(64, 64, TEAL[:3], seed=45, border=(GOLD[1], GOLD[3]), pattern="brick")
    an[0:8, :] = GOLD[2]; an[56:64, :] = GOLD[1]
    an[14:48, 29:35] = GOLD[2]; an[12:20, 26:38] = GOLD[3]; an[22:27, 20:44] = GOLD[2]
    an[42:50, 16:48] = GOLD[2]; an[36:46, 16:22] = GOLD[3]; an[36:46, 42:48] = GOLD[3]
    ab.reg("cuff_anchor", 128, 0, 64, 64, an)

    wh = ab.make_pix(64, 64, TEAL[:3], seed=47, border=(GOLD[1], GOLD[3]), pattern="brick")
    wh[0:8, :] = GOLD[2]; wh[56:64, :] = GOLD[1]
    for y in range(64):
        for x in range(64):
            dx, dy = x - 31.5, y - 31.5
            r = math.sqrt(dx * dx + dy * dy)
            if 11 <= r <= 15 or r <= 4: wh[y, x] = GOLD[2]
            if r <= 20 and (abs(dx) <= 2 or abs(dy) <= 2 or abs(abs(dx) - abs(dy)) <= 2): wh[y, x] = GOLD[3]
    ab.reg("cuff_wheel", 192, 0, 64, 64, wh)

    mb = ab.make_pix(64, 64, TEAL[:2], seed=49, border=(GOLD[1], GOLD[3]), pattern="metal")
    mb[8:16, :] = GOLD[2]; mb[48:56, :] = GOLD[2]
    for mx in range(8, 56, 16):
        mb[20:44, mx:mx + 10] = GOLD[2]; mb[26:38, mx + 3:mx + 7] = TEAL[0]
    ab.reg("gold_meander", 256, 0, 64, 64, mb)

    ab.reg("bone", 320, 0, 64, 64, ab.make_pix(64, 64, BONE, seed=51, border=(BONE[0], BONE[4]), pattern="brick", grain=0.65))
    bs = ab.make_pix(64, 64, BONE, seed=53, border=(BONE[0], BONE[4]), pattern="brick", grain=0.6)
    bs[16:48, 16:48] = BONE[0]; bs[22:42, 22:42] = BONE[3]; bs[28:36, 28:36] = BONE[1]
    ab.reg("bone_spiral", 384, 0, 64, 64, bs)
    va, ve = ab.make_gem_tile(VIO, emit_scale=0.45)
    ab.reg("violet_crystal", 448, 0, 32, 32, va, ve)
    fa = ab.make_pix(32, 32, GLOW, seed=55, pattern="crystal", grain=0.4)
    ab.reg("cyan_fang", 480, 0, 32, 32, fa, fa)
    ea, ee = ab.make_eye_tile("#082E38", "#129EB0", "#42F0FF", "#CCFFFF", furious=True)
    ab.reg("eye_cyan", 448, 32, 32, 32, ea, ee)
    ab.save("spectral_serpent")


if __name__ == "__main__":
    make_coral_crab_v2()
    make_temple_turtle_v2()
    make_nautilus_v2()
    make_abyss_angler_v2()
    make_celestial_manta_v2()
    make_lunar_jelly_v2()
    make_royal_seahorse_v2()
    make_kraken_king_v2()
    make_coral_axolotl_v2()
    make_spectral_serpent_v2()
    print("ALL_10_ATLASES_V2_OK")
