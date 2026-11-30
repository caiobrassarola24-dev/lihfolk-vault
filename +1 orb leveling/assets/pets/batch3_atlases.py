"""Generate bespoke 1:1 Pixel-Art Atlases for Batch 3: KrakenKingPet, CoralAxolotlPet, SpectralSerpentPet."""
import os
import sys
import math
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from pet_common import AtlasBuilder, PETS_ROOT, hx, hhash


def make_kraken_king_atlas():
    out_dir = os.path.join(PETS_ROOT, "kraken_king")
    ab = AtlasBuilder(os.path.join(out_dir, "textures"))

    MAG   = [hx("#3D084A"), hx("#630F75"), hx("#8F19A6"), hx("#BF29D6"), hx("#E35CF7")]
    PURP  = [hx("#240A3D"), hx("#3E1466"), hx("#5E2296"), hx("#8238C7")]
    GOLD  = [hx("#995B10"), hx("#CC821C"), hx("#F5B531"), hx("#FFDD66"), hx("#FFF3B0")]
    CYAN  = [hx("#0C7D8C"), hx("#1AC4CC"), hx("#4CF5F0"), hx("#A8FFFA")]
    GRN   = [hx("#0D6E2E"), hx("#1AC453"), hx("#4CFF7F"), hx("#B5FFCA")]
    SLATE = [hx("#282B54"), hx("#434A85"), hx("#6874B8"), hx("#99A7E6")]
    HORN  = [hx("#78624D"), hx("#A88E74"), hx("#D6BE9E"), hx("#F5E6CC")]

    # 1. Royal Magenta Bulbous Dome (64x64 -> 256x256): Glowing Cyan/Green Tribal Diamonds on Front, Back & Sides!
    kp = np.zeros((64, 64, 3), dtype=np.uint8)
    ke = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            n = (hhash(x // 2, y // 2, 701) % 100) / 100.0
            kp[y, x] = MAG[int(np.clip(round((0.46 + (n - 0.5) * 0.34) * 4), 0, 4))]
            # Subtle vertical ribbed crown grooves
            ang = math.atan2(y - 31.5, x - 31.5)
            if abs((ang % (math.pi / 4)) - math.pi / 8) < 0.06:
                kp[y, x] = MAG[0]

    for (dcx, dcy, rad) in [(32, 48, 8), (32, 16, 7), (14, 32, 6), (50, 32, 6)]:
        for y in range(64):
            for x in range(64):
                d = abs(x - dcx) + abs(y - dcy)
                if rad - 1.5 <= d <= rad:
                    kp[y, x] = CYAN[2]; ke[y, x] = CYAN[1]
                elif rad - 3.5 <= d < rad - 1.5:
                    kp[y, x] = PURP[0]
                elif d <= 2.5:
                    kp[y, x] = GRN[2]; ke[y, x] = GRN[2]

    kp256 = np.array(Image.fromarray(kp, "RGB").resize((256, 256), Image.NEAREST))
    ke256 = np.array(Image.fromarray(ke, "RGB").resize((256, 256), Image.NEAREST))
    ab.reg("dome_top", 0, 0, 256, 256, kp256, ke256)

    ab.reg("magenta", 256, 0, 64, 64, ab.make_pix(64, 64, MAG, seed=11, border=(MAG[0], MAG[4])))
    ab.reg("purple_dk", 320, 0, 64, 64, ab.make_pix(64, 64, PURP, seed=13, border=(PURP[0], PURP[3])))
    ab.reg("gold", 384, 0, 64, 64, ab.make_pix(64, 64, GOLD, seed=15, border=(GOLD[0], GOLD[4])))
    gs = ab.make_pix(64, 64, GOLD, seed=17, border=(GOLD[0], GOLD[4]))
    gs[12:52, 12:52] = GOLD[0]; gs[18:46, 18:46] = GOLD[3]; gs[26:38, 26:38] = GOLD[1]
    ab.reg("gold_spiral", 448, 0, 64, 64, gs)

    # Slate-blue engraved meander eyebrows!
    br = ab.make_pix(64, 64, SLATE, seed=19, border=(SLATE[0], SLATE[3]))
    br[16:48, 12:52] = SLATE[0]; br[22:42, 18:46] = SLATE[2]; br[28:36, 24:40] = SLATE[0]
    ab.reg("brow_slate", 256, 64, 64, 64, br)
    ab.reg("horn", 320, 64, 64, 64, ab.make_pix(64, 64, HORN, seed=21, border=(HORN[0], HORN[3])))
    su = ab.make_pix(64, 64, CYAN, seed=23, border=(CYAN[0], CYAN[3]))
    ab.reg("sucker_cyan", 384, 64, 64, 64, su, (su.astype(np.float32) * 0.65).astype(np.uint8))

    ga, ge = ab.make_gem_tile(CYAN, emit_scale=0.75)
    ab.reg("cyan_gem", 448, 64, 32, 32, ga, ge)
    ea, ee = ab.make_eye_tile("#3E1466", "#169E41", "#45F574", "#B8FFCB", furious=True)
    ab.reg("eye_green", 480, 64, 32, 32, ea, ee)
    return ab.save("kraken_king")


def make_coral_axolotl_atlas():
    out_dir = os.path.join(PETS_ROOT, "coral_axolotl")
    ab = AtlasBuilder(os.path.join(out_dir, "textures"))

    CREAM = [hx("#AD9074"), hx("#D6BA9C"), hx("#F2DEC4"), hx("#FFF2DE"), hx("#FFFBF0")]
    SKY   = [hx("#277C99"), hx("#3FA8C4"), hx("#68D4EB"), hx("#A6F0FF"), hx("#D9FAFF")]
    GOLD  = [hx("#9E6116"), hx("#D18D26"), hx("#F7BE45"), hx("#FFE285")]
    CORAL = [hx("#A82D43"), hx("#DB4B5E"), hx("#FF7582"), hx("#FFA8AE"), hx("#FFD1D4")]
    CRYS  = [hx("#0D6E6E"), hx("#17A69B"), hx("#35E0C9"), hx("#7DFCE6"), hx("#C7FFF5")]

    # 1. Armored Axolotl Back Diamond Mosaic (64x64 -> 256x256): Cream + Sky-Blue Nested Diamonds + Gold Rim!
    ap = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            dx = abs(x - 31.5) / 31.5
            n = (hhash(x, y, 801) % 100) / 100.0
            if dx > 0.78:
                ap[y, x] = GOLD[2] if dx < 0.90 else GOLD[1]
            else:
                ap[y, x] = SKY[int(np.clip(round((0.45 + (n - 0.5) * 0.30) * 4), 0, 4))]
    for dcy in (16, 32, 48):
        for y in range(64):
            for x in range(64):
                d = abs(x - 31.5) + abs(y - dcy)
                if 6 <= d <= 9:
                    ap[y, x] = CREAM[3]
                elif 3 <= d < 6:
                    ap[y, x] = SKY[2]
                elif d < 3:
                    ap[y, x] = CREAM[4]
    ap256 = np.array(Image.fromarray(ap, "RGB").resize((256, 256), Image.NEAREST))
    ab.reg("back_mosaic", 0, 0, 256, 256, ap256)

    ab.reg("cream", 256, 0, 64, 64, ab.make_pix(64, 64, CREAM, seed=31, border=(CREAM[0], CREAM[4]), grain=0.5))
    ab.reg("sky", 320, 0, 64, 64, ab.make_pix(64, 64, SKY, seed=33, border=(SKY[0], SKY[4])))
    ab.reg("gold", 384, 0, 64, 64, ab.make_pix(64, 64, GOLD, seed=35, border=(GOLD[0], GOLD[3])))
    ab.reg("coral_gill", 448, 0, 64, 64, ab.make_pix(64, 64, CORAL, seed=37, border=(CORAL[0], CORAL[4])))
    ab.reg("peach_spine", 256, 64, 64, 64, ab.make_pix(64, 64, [hx("#BA6D4E"), hx("#E39671"), hx("#FFBFA0"), hx("#FFE0CE")], seed=39))

    ca, ce = ab.make_gem_tile(CRYS, emit_scale=0.55)
    ab.reg("crystal_tail", 320, 64, 32, 32, ca, ce)
    ga, ge = ab.make_gem_tile(SKY, emit_scale=0.70)
    ab.reg("cyan_gem", 352, 64, 32, 32, ga, ge)
    ea, ee = ab.make_eye_tile("#F2DEC4", "#0E69A8", "#24B8EB", "#7DF2FF")
    ab.reg("eye_front", 384, 64, 32, 32, ea, ee)
    return ab.save("coral_axolotl")


def make_spectral_serpent_atlas():
    out_dir = os.path.join(PETS_ROOT, "spectral_serpent")
    ab = AtlasBuilder(os.path.join(out_dir, "textures"))

    TEAL  = [hx("#082E38"), hx("#0F4F5C"), hx("#177A85"), hx("#26ABAE"), hx("#4AD9D2")]
    GLOW  = [hx("#1CB5AD"), hx("#4CF5E0"), hx("#99FFF0"), hx("#DBFFFA")]
    BONE  = [hx("#786958"), hx("#A89882"), hx("#D6C7B0"), hx("#F2E7D3"), hx("#FFF9EB")]
    VIO   = [hx("#471A78"), hx("#6F2DB5"), hx("#9B4CE8"), hx("#C482FF"), hx("#E3BDFF")]
    GOLD  = [hx("#8F550F"), hx("#C47C1B"), hx("#F0B032"), hx("#FFDA6B")]

    # 1. Undead Spectral Ribbed Serpent Scale (64x64): Dark Teal + Glowing Cyan Rib Stripes!
    sr = ab.make_pix(64, 64, TEAL, seed=41, border=(TEAL[0], TEAL[3]))
    se = np.zeros((64, 64, 3), dtype=np.uint8)
    for rx in range(6, 60, 14):
        sr[12:52, rx:rx + 6] = GLOW[1]; se[12:52, rx:rx + 6] = GLOW[1]
        sr[18:46, rx + 1:rx + 5] = GLOW[2]; se[18:46, rx + 1:rx + 5] = GLOW[2]
    ab.reg("serpent_rib", 0, 0, 64, 64, sr, se)

    # 2. Back Glowing Spectral Trident Spine (64x64)
    sp = ab.make_pix(64, 64, TEAL, seed=43)
    spe = np.zeros((64, 64, 3), dtype=np.uint8)
    sp[6:58, 28:36] = GLOW[2]; spe[6:58, 28:36] = GLOW[2]
    for ry in (16, 30, 44):
        sp[ry:ry + 6, 12:52] = GLOW[1]; spe[ry:ry + 6, 12:52] = GLOW[1]
    ab.reg("serpent_back", 64, 0, 64, 64, sp, spe)

    # 3. Left Cuff: GOLDEN ANCHOR on Dark Teal/Bronze!
    an = ab.make_pix(64, 64, TEAL[:3], seed=45, border=(GOLD[1], GOLD[3]))
    an[0:8, :] = GOLD[2]; an[56:64, :] = GOLD[1]
    # Crisp Golden Anchor Icon!
    an[14:48, 29:35] = GOLD[2]
    an[12:20, 26:38] = GOLD[3]
    an[22:27, 20:44] = GOLD[2]
    an[42:50, 16:48] = GOLD[2]; an[36:46, 16:22] = GOLD[3]; an[36:46, 42:48] = GOLD[3]
    ab.reg("cuff_anchor", 128, 0, 64, 64, an)

    # 4. Right Cuff: GOLDEN SHIP WHEEL on Dark Teal/Bronze!
    wh = ab.make_pix(64, 64, TEAL[:3], seed=47, border=(GOLD[1], GOLD[3]))
    wh[0:8, :] = GOLD[2]; wh[56:64, :] = GOLD[1]
    for y in range(64):
        for x in range(64):
            dx, dy = x - 31.5, y - 31.5
            r = math.sqrt(dx * dx + dy * dy)
            if 11 <= r <= 15 or r <= 4:
                wh[y, x] = GOLD[2]
            if r <= 20 and (abs(dx) <= 2 or abs(dy) <= 2 or abs(abs(dx) - abs(dy)) <= 2):
                wh[y, x] = GOLD[3]
    ab.reg("cuff_wheel", 192, 0, 64, 64, wh)

    # 5. Gold Meander Band, Bone Skull, Forehead Spiral Bone, Violet Crystal, Glowing Cyan Fang, Furious Cyan Eye!
    mb = ab.make_pix(64, 64, TEAL[:2], seed=49, border=(GOLD[1], GOLD[3]))
    mb[8:16, :] = GOLD[2]; mb[48:56, :] = GOLD[2]
    for mx in range(8, 56, 16):
        mb[20:44, mx:mx + 10] = GOLD[2]; mb[26:38, mx + 3:mx + 7] = TEAL[0]
    ab.reg("gold_meander", 256, 0, 64, 64, mb)

    ab.reg("bone", 320, 0, 64, 64, ab.make_pix(64, 64, BONE, seed=51, border=(BONE[0], BONE[4]), grain=0.55))
    bs = ab.make_pix(64, 64, BONE, seed=53, border=(BONE[0], BONE[4]), grain=0.5)
    bs[16:48, 16:48] = BONE[0]; bs[22:42, 22:42] = BONE[3]; bs[28:36, 28:36] = BONE[1]
    ab.reg("bone_spiral", 384, 0, 64, 64, bs)

    va, ve = ab.make_gem_tile(VIO, emit_scale=0.45)
    ab.reg("violet_crystal", 448, 0, 32, 32, va, ve)
    fa = ab.make_pix(32, 32, GLOW, seed=55, grain=0.35)
    ab.reg("cyan_fang", 480, 0, 32, 32, fa, fa)
    ea, ee = ab.make_eye_tile("#082E38", "#129EB0", "#42F0FF", "#CCFFFF", furious=True)
    ab.reg("eye_cyan", 448, 32, 32, 32, ea, ee)
    return ab.save("spectral_serpent")


if __name__ == "__main__":
    print("KRAKEN:", make_kraken_king_atlas()[0])
    print("AXOLOTL:", make_coral_axolotl_atlas()[0])
    print("SERPENT:", make_spectral_serpent_atlas()[0])
    print("BATCH3_ATLASES_OK")
