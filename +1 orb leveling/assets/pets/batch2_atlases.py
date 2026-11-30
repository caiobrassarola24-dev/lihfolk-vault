"""Generate bespoke 1:1 Pixel-Art Atlases for Batch 2: CelestialMantaPet, LunarJellyPet, RoyalSeahorsePet."""
import os
import sys
import math
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from pet_common import AtlasBuilder, PETS_ROOT, hx, hhash


def make_celestial_manta_atlas():
    out_dir = os.path.join(PETS_ROOT, "celestial_manta")
    ab = AtlasBuilder(os.path.join(out_dir, "textures"))

    NAVY  = [hx("#0B102E"), hx("#121D4F"), hx("#1A2D78"), hx("#2545A8"), hx("#3667D9")]
    CYAN  = [hx("#0E78A6"), hx("#1CB3DE"), hx("#4AE8FF"), hx("#A3FAFF"), hx("#E3FFFF")]
    GOLD  = [hx("#995A10"), hx("#CC821D"), hx("#F5B331"), hx("#FFDA66"), hx("#FFF2A8")]
    CREAM = [hx("#9E7D54"), hx("#C9A577"), hx("#EBD0A4"), hx("#FFE9C2"), hx("#FFF7E0")]

    # 1. HERO TOP WING CONSTELLATION MAP (64x64 -> 256x256): Navy center -> Cyan Wingtips + Gold Star & Cyan Constellations!
    mp = np.zeros((64, 64, 3), dtype=np.uint8)
    me = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            dx = abs(x - 31.5) / 31.5
            dy = abs(y - 31.5) / 31.5
            n = (hhash(x, y, 501) % 100) / 100.0
            if dx > 0.72:
                # Electric aqua-cyan wingtip gradient!
                t = (dx - 0.72) / 0.28
                c = CYAN[int(np.clip(round((0.35 + t * 0.55 + (n - 0.5) * 0.2) * 4), 0, 4))]
                mp[y, x] = c
                me[y, x] = (c.astype(np.float32) * 0.45).astype(np.uint8)
            else:
                val = 0.25 + dx * 0.58 + (n - 0.5) * 0.22
                mp[y, x] = NAVY[int(np.clip(round(val * 4), 0, 4))]

    # Center Golden Diamond Frame + 4-Point Compass Star!
    for y in range(64):
        for x in range(64):
            d = abs(x - 31.5) + abs(y - 31.5)
            if 10.5 <= d <= 12.5:
                mp[y, x] = GOLD[2]
            if (abs(x - 31.5) <= 1.5 and abs(y - 31.5) <= 8) or (abs(y - 31.5) <= 1.5 and abs(x - 31.5) <= 8) or d <= 4.5:
                mp[y, x] = GOLD[3]; me[y, x] = GOLD[1]

    # Golden Wingtip Chevrons & Wing Stars (Left & Right!)
    for sx in (-1, 1):
        wx = int(31.5 + sx * 18)
        for dy in range(-7, 8):
            x_ch = wx + sx * (7 - abs(dy))
            if 1 <= x_ch < 63:
                mp[31 + dy, x_ch - 1:x_ch + 2] = GOLD[3]
        # Glowing Cyan Constellation Lines & Star Nodes!
        nodes = [(int(31.5 + sx * 8), 22), (int(31.5 + sx * 13), 30), (int(31.5 + sx * 9), 41), (int(31.5 + sx * 19), 32)]
        for (x0, y0), (x1, y1) in zip(nodes, nodes[1:]):
            for s in np.linspace(0, 1, 14):
                lx, ly = int(round(x0 + (x1 - x0) * s)), int(round(y0 + (y1 - y0) * s))
                mp[ly, lx] = CYAN[2]; me[ly, lx] = CYAN[2]
        for (nx, ny) in nodes:
            mp[ny - 1:ny + 2, nx - 1:nx + 2] = CYAN[3]; me[ny - 1:ny + 2, nx - 1:nx + 2] = CYAN[3]

    mp256 = np.array(Image.fromarray(mp, "RGB").resize((256, 256), Image.NEAREST))
    me256 = np.array(Image.fromarray(me, "RGB").resize((256, 256), Image.NEAREST))
    ab.reg("wing_top", 0, 0, 256, 256, mp256, me256)

    ab.reg("navy", 256, 0, 64, 64, ab.make_pix(64, 64, NAVY, seed=11, border=(NAVY[0], NAVY[4])))
    cy = ab.make_pix(64, 64, CYAN, seed=13, border=(CYAN[0], CYAN[4]))
    ab.reg("cyan_tip", 320, 0, 64, 64, cy, (cy.astype(np.float32) * 0.55).astype(np.uint8))
    ab.reg("gold", 384, 0, 64, 64, ab.make_pix(64, 64, GOLD, seed=15, border=(GOLD[0], GOLD[4])))
    ab.reg("cream", 448, 0, 64, 64, ab.make_pix(64, 64, CREAM, seed=17, border=(CREAM[0], CREAM[4])))
    ea, ee = ab.make_eye_tile("#1A2D78", "#129EB0", "#38E5F0", "#7AF9FF")
    ab.reg("eye_front", 256, 64, 32, 32, ea, ee)
    return ab.save("celestial_manta")


def make_lunar_jelly_atlas():
    out_dir = os.path.join(PETS_ROOT, "lunar_jelly")
    ab = AtlasBuilder(os.path.join(out_dir, "textures"))

    PURP   = [hx("#2B114D"), hx("#451B78"), hx("#662AA8"), hx("#8F45D9"), hx("#BC7AFF")]
    LAV    = [hx("#63338F"), hx("#8C4FC2"), hx("#B875ED"), hx("#DDA8FF"), hx("#F2D4FF")]
    GOLD   = [hx("#995B12"), hx("#CC851F"), hx("#F5B836"), hx("#FFE070"), hx("#FFF5B8")]
    CYAN   = [hx("#0E7D9C"), hx("#1EB5D6"), hx("#4CEBFF"), hx("#A6FAFF"), hx("#E3FFFF")]

    # 1. Arcane Purple Bell Polar Dome (64x64 -> 256x256): Golden Cross on Top + Glowing Cyan Moons & Stars on Sides/Back!
    jp = np.zeros((64, 64, 3), dtype=np.uint8)
    je = np.zeros((64, 64, 3), dtype=np.uint8)
    for y in range(64):
        for x in range(64):
            dx, dy = (x - 31.5) / 31.5, (y - 31.5) / 31.5
            r = math.sqrt(dx * dx + dy * dy)
            n = (hhash(x, y, 601) % 100) / 100.0
            val = 0.25 + r * 0.45 + (n - 0.5) * 0.25
            jp[y, x] = PURP[int(np.clip(round(val * 4), 0, 4))]

    # Top Golden Cross Star
    jp[26:38, 30:34] = GOLD[3]; jp[30:34, 26:38] = GOLD[3]
    je[26:38, 30:34] = GOLD[1]; je[30:34, 26:38] = GOLD[1]

    # Glowing Cyan Crescent Moons on Left, Right, and Back Slopes!
    for (mcx, mcy) in [(13, 32), (51, 32), (32, 50)]:
        for y in range(64):
            for x in range(64):
                d1 = math.sqrt((x - mcx) ** 2 + (y - mcy) ** 2)
                d2 = math.sqrt((x - (mcx + 2.2)) ** 2 + (y - (mcy - 1.5)) ** 2)
                if d1 <= 5.5 and d2 >= 3.8:
                    jp[y, x] = CYAN[2]; je[y, x] = CYAN[2]
        # Little twinkling plus-stars beside each moon
        for (ox, oy) in [(-6, -4), (6, 4)]:
            sx_i, sy_i = mcx + ox, mcy + oy
            if 2 <= sx_i < 62 and 2 <= sy_i < 62:
                jp[sy_i - 1:sy_i + 2, sx_i] = GOLD[3]; jp[sy_i, sx_i - 1:sx_i + 2] = GOLD[3]
                je[sy_i, sx_i] = GOLD[2]

    jp256 = np.array(Image.fromarray(jp, "RGB").resize((256, 256), Image.NEAREST))
    je256 = np.array(Image.fromarray(je, "RGB").resize((256, 256), Image.NEAREST))
    ab.reg("bell_top", 0, 0, 256, 256, jp256, je256)

    ab.reg("purple", 256, 0, 64, 64, ab.make_pix(64, 64, PURP, seed=21, border=(PURP[0], PURP[4])))
    ab.reg("lavender", 320, 0, 64, 64, ab.make_pix(64, 64, LAV, seed=23, border=(LAV[0], LAV[4])))
    gd = ab.make_pix(64, 64, GOLD, seed=25, border=(GOLD[0], GOLD[4]))
    ab.reg("gold", 384, 0, 64, 64, gd, (gd.astype(np.float32) * 0.30).astype(np.uint8))

    # Glowing Cyan Core & Ribbon Fin with Golden Tip & Swirl!
    co = ab.make_pix(64, 64, CYAN[1:], seed=27, grain=0.4)
    ab.reg("core_glow", 448, 0, 64, 64, co, co)
    rb = ab.make_pix(64, 64, CYAN[:4], seed=29, border=(CYAN[0], CYAN[3]))
    rb[52:64, :] = GOLD[3]
    rb[16:40, 20:44] = CYAN[3]; rb[22:34, 26:38] = CYAN[1]
    ab.reg("ribbon_fin", 256, 64, 64, 64, rb, (rb.astype(np.float32) * 0.45).astype(np.uint8))
    ea, ee = ab.make_eye_tile("#8C4FC2", "#129EB0", "#38E5F0", "#7AF9FF")
    ab.reg("eye_front", 320, 64, 32, 32, ea, ee)
    return ab.save("lunar_jelly")


def make_royal_seahorse_atlas():
    out_dir = os.path.join(PETS_ROOT, "royal_seahorse")
    ab = AtlasBuilder(os.path.join(out_dir, "textures"))

    TEAL    = [hx("#0B4F54"), hx("#13787D"), hx("#1EA8A8"), hx("#3ED4CC"), hx("#7AF2E8")]
    GOLD    = [hx("#995B10"), hx("#CC831D"), hx("#F5B633"), hx("#FFDE6B"), hx("#FFF4B0")]
    CREAM   = [hx("#9E8059"), hx("#C9AA7D"), hx("#EBD2A7"), hx("#FFEBC7"), hx("#FFF9E3")]
    CORAL   = [hx("#A63333"), hx("#D9504A"), hx("#F7756B"), hx("#FFA396")]
    RUBY    = [hx("#780D2B"), hx("#B31743"), hx("#E3295B"), hx("#FF5985"), hx("#FF9EB8")]
    CYAN    = [hx("#1684A6"), hx("#2BC2E0"), hx("#68ECFF"), hx("#B8FAFF")]
    EMERALD = [hx("#085936"), hx("#11945A"), hx("#26D482"), hx("#63FAAD"), hx("#BAFFD9")]

    # 1. Teal + Gold Aztec Geometric Skin (64x64)
    ts = ab.make_pix(64, 64, TEAL, seed=31, border=(GOLD[1], GOLD[3]))
    # Crisp Golden Geometric Lattice Bands
    ts[12:18, :] = GOLD[3]; ts[46:52, :] = GOLD[3]
    for k in range(8, 56, 16):
        ts[24:40, k:k + 6] = GOLD[3]; ts[28:36, k + 2:k + 4] = TEAL[1]
    ab.reg("teal_aztec", 0, 0, 64, 64, ts)

    # 2. Curled Tail Spiral Side (64x64): Golden Spiral on Teal!
    sp = ab.make_pix(64, 64, TEAL, seed=33)
    for t in np.linspace(0, 3.2 * math.pi, 140):
        rr = 3.0 + t * 2.5
        sx_i = int(round(31.5 + math.cos(t) * rr))
        sy_i = int(round(31.5 + math.sin(t) * rr))
        if 2 <= sx_i < 62 and 2 <= sy_i < 62:
            sp[sy_i - 2:sy_i + 3, sx_i - 2:sx_i + 3] = GOLD[3]
            sp[sy_i - 1:sy_i + 2, sx_i - 1:sx_i + 2] = GOLD[4]
    ab.reg("tail_spiral", 64, 0, 64, 64, sp)

    # 3. Ribbed Cream Belly, Coral Snout with Nostrils, Gold, Ruby Crystal, Cyan Crystal Fin, Emerald Gem, Eye
    cb = ab.make_pix(64, 64, CREAM, seed=35, border=(CREAM[0], CREAM[4]))
    for ry in range(10, 60, 12):
        cb[ry:ry + 3, :] = CREAM[0]
    ab.reg("cream_belly", 128, 0, 64, 64, cb)

    sn = ab.make_pix(64, 64, CORAL, seed=37, border=(CORAL[0], CORAL[3]))
    sn[24:40, 14:24] = hx("#4A1419"); sn[24:40, 40:50] = hx("#4A1419")
    ab.reg("snout_front", 192, 0, 64, 64, sn)
    ab.reg("coral", 256, 0, 64, 64, ab.make_pix(64, 64, CORAL, seed=39, border=(CORAL[0], CORAL[3])))
    ab.reg("gold", 320, 0, 64, 64, ab.make_pix(64, 64, GOLD, seed=41, border=(GOLD[0], GOLD[4])))
    ab.reg("cheek_white", 384, 0, 64, 64, ab.make_pix(64, 64, CREAM[2:], seed=43, border=(GOLD[2], CREAM[4])))

    ra, re = ab.make_gem_tile(RUBY, emit_scale=0.35)
    ab.reg("ruby_spine", 448, 0, 32, 32, ra, re)
    ca, ce = ab.make_gem_tile(CYAN, emit_scale=0.65)
    ab.reg("cyan_fin", 480, 0, 32, 32, ca, ce)
    ga, ge = ab.make_gem_tile(EMERALD, emit_scale=0.75)
    ab.reg("emerald_gem", 448, 32, 32, 32, ga, ge)
    ea, ee = ab.make_eye_tile("#F7756B", "#1459D9", "#3B9BFF", "#8CD9FF")
    ab.reg("eye_front", 480, 32, 32, 32, ea, ee)
    return ab.save("royal_seahorse")


if __name__ == "__main__":
    print("MANTA:", make_celestial_manta_atlas()[0])
    print("JELLY:", make_lunar_jelly_atlas()[0])
    print("SEAHORSE:", make_royal_seahorse_atlas()[0])
    print("BATCH2_ATLASES_OK")
