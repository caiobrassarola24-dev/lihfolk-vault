# AnubisWarlord (World 2 Desert Mini-Boss — Stage 15 of +1 Orbit)
# Ultra-optimized Stud-Voxel Box-Rig (~125 boxes / ~1,500 tris / 15 bones / 4 combat clips: Idle, Walk, Slash, Slam).
# Heroic intimidating boss proportions (NOT chibi): obsidian jackal head + tall ringed Anubis ears + gold/lapis Nemes
# headdress + Uraeus cobra + Usekh collar + glowing turquoise Ankh chest core + stepped sandstone/gold pauldrons +
# royal lapis/gold shendyt kilt + tattered crimson desert cape + giant curved runic Khopesh!
import math

S, C_, TAU = math.sin, math.cos, math.tau
EASE = lambda u: u * u * (3 - 2 * u)

NAME = 'AnubisWarlord'
STUDS = 4.0  # crisp chunky boss stud grid (~12 studs tall in-game!)

PALETTE = dict(
    O2='3f4354',  # obsidian highlight (jackal fur, gauntlets)
    O1='272a36',  # main obsidian skin & inner armor
    O3='191b24',  # deep obsidian shadow
    O4='0d0e14',  # dark eye socket / mouth cleft / sole base
    G2='ffe066',  # sunlit royal Egyptian gold
    G1='e3a629',  # burnished gold trim, Nemes, Khopesh edge
    G3='9e6b14',  # bronze-gold shadow
    S2='edd29e',  # sunlit carved sandstone armor plates
    S1='c9a366',  # warm desert sandstone cuirass & pauldrons
    S3='8f6c3c',  # weathered sandstone shadow
    L1='295ec7',  # royal lapis lazuli stripes & war-kilt
    L2='173880',  # deep lapis shadow
    R1='a32b31',  # royal desert crimson cape
    R2='6b181d',  # crimson cape shadow
    BR='4d2a18',  # leather grip wrap
    TQ='24fff0',  # flat glowing turquoise eyes, Ankh core, scarab & Khopesh runes!
)
GLOW = {'TQ'}
NOSTUD = ('O4', 'TQ')

# 15-bone articulated boss combat skeleton (Z up, front -Y, left +X)
BONES = [
    ('root',    (0.00,  0.00, 0.00), (0.00,  0.00, 0.25), None),
    ('hips',    (0.00,  0.00, 1.00), (0.00,  0.00, 1.24), 'root'),
    ('body',    (0.00,  0.00, 1.24), (0.00,  0.00, 1.92), 'hips'),
    ('head',    (0.00, -0.02, 1.94), (0.00, -0.18, 2.48), 'body'),
    ('ear.L',   (0.20,  0.02, 2.44), (0.26, -0.02, 3.04), 'head'),
    ('ear.R',   (-0.20, 0.02, 2.44), (-0.26, -0.02, 3.04), 'head'),
    ('cape1',   (0.00,  0.34, 1.84), (0.00,  0.44, 1.15), 'body'),
    ('cape2',   (0.00,  0.44, 1.15), (0.00,  0.54, 0.34), 'cape1'),
    ('arm.L',   (0.68,  0.00, 1.74), (0.86, -0.06, 1.18), 'body'),
    ('fore.L',  (0.86, -0.06, 1.18), (0.90, -0.28, 0.86), 'arm.L'),
    ('arm.R',   (-0.68, 0.00, 1.74), (-0.88, 0.02, 1.20), 'body'),
    ('fore.R',  (-0.88, 0.02, 1.20), (-0.96, -0.28, 1.10), 'arm.R'),
    ('weapon',  (-0.96, -0.34, 1.10), (-1.24, -0.84, 0.16), 'fore.R'),
    ('leg.L',   (0.35,  0.00, 1.00), (0.37, -0.04, 0.00), 'hips'),
    ('leg.R',   (-0.35, 0.00, 1.00), (-0.39, -0.08, 0.00), 'hips'),
]

# Heroic boss proportions: NO chibi head scaling!
HEAD = dict(scale=1.0, pivot=(0, -0.02, 1.94), bones=('head', 'ear.L', 'ear.R'))


def build(K):
    span, sym = K.span, K.sym

    # ============================================================
    # 1. HEAVY ARMORED LEGS, SANDSTONE GREAVES, JACKAL KNEE-COPS & WAR-SANDALS
    # ============================================================
    for sx, s in K.sides():
        b = f'leg.{s}'
        cx = 0.36 * sx
        # Heavy obsidian thigh + gold thigh strap
        span(-0.18, 0.18, cx - 0.16, cx + 0.16, 0.56, 1.02, 'O1', b)
        span(-0.20, 0.19, cx - 0.17, cx + 0.17, 0.72, 0.80, 'G1', b)
        # Sculpted golden knee-cop + glowing turquoise gem!
        span(-0.25, 0.18, cx - 0.18, cx + 0.18, 0.44, 0.62, 'G1', b)
        span(-0.27, -0.22, cx - 0.07, cx + 0.07, 0.48, 0.58, 'TQ', b)
        # Sandstone greave + lapis shin band + gold ankle cuff
        span(-0.19, 0.19, cx - 0.16, cx + 0.16, 0.16, 0.46, 'S1', b)
        span(-0.21, 0.20, cx - 0.17, cx + 0.17, 0.28, 0.36, 'L1', b)
        span(-0.21, 0.21, cx - 0.18, cx + 0.18, 0.14, 0.22, 'G1', b)
        # Heavy armored war-sandal: obsidian base + sandstone upper + gold sole rim & toe cap!
        span(-0.34, 0.22, cx - 0.20, cx + 0.20, 0.00, 0.06, 'G1', b)
        span(-0.32, 0.20, cx - 0.19, cx + 0.19, 0.06, 0.15, 'O3', b)
        span(-0.35, -0.18, cx - 0.16, cx + 0.16, 0.06, 0.16, 'G2', b)
        span(-0.24, 0.16, cx - 0.16, cx + 0.16, 0.14, 0.19, 'S2', b)

    # ============================================================
    # 2. HIPS, ROYAL WAR-BELT, PLEATED LAPIS-GOLD SHENDYT KILT & TASSETS
    # ============================================================
    span(-0.24, 0.24, -0.44, 0.44, 0.96, 1.18, 'O1', 'hips')
    # Armored sandstone & gold hip tassets (side plates)
    sym (-0.26, 0.26, 0.42, 0.52, 0.80, 1.06, 'S1', 'hips')
    sym (-0.27, 0.27, 0.43, 0.53, 0.76, 0.84, 'G1', 'hips')
    # Royal Gold & Lapis Belt + Glowing Turquoise Scarab Buckle
    span(-0.28, 0.28, -0.48, 0.48, 1.08, 1.22, 'G1', 'hips')
    span(-0.29, 0.29, -0.49, 0.49, 1.13, 1.17, 'L1', 'hips')
    span(-0.33, -0.26, -0.12, 0.12, 1.06, 1.24, 'G2', 'hips')
    span(-0.35, -0.31, -0.06, 0.06, 1.10, 1.20, 'TQ', 'hips')
    # Pleated Egyptian Royal War-Kilt (Shendyt) — stepped V-taper front apron
    span(-0.31, -0.24, -0.22, 0.22, 0.56, 1.08, 'L1', 'hips')
    span(-0.31, -0.24, -0.16, 0.16, 0.42, 0.58, 'L1', 'hips')
    span(-0.31, -0.24, -0.09, 0.09, 0.30, 0.44, 'G1', 'hips')
    # Gold side borders + royal center gold strip with lapis inlay blocks
    sym (-0.32, -0.25, 0.18, 0.24, 0.54, 1.08, 'G1', 'hips')
    span(-0.325, -0.25, -0.07, 0.07, 0.34, 1.06, 'G2', 'hips')
    for z_in in (0.50, 0.68, 0.86):
        span(-0.335, -0.30, -0.045, 0.045, z_in, z_in + 0.09, 'L2', 'hips')
    # Rear kilt panel
    span(0.22, 0.29, -0.26, 0.26, 0.62, 1.08, 'L2', 'hips')
    span(0.23, 0.30, -0.26, 0.26, 0.56, 0.64, 'G1', 'hips')

    # ============================================================
    # 3. HEROIC V-TAPER TORSO, SANDSTONE CUIRASS, USEKH COLLAR & GLOWING ANKH CORE!
    # ============================================================
    # Tapered obsidian waist + stepped sandstone ab lames
    span(-0.24, 0.24, -0.38, 0.38, 1.18, 1.44, 'O1', 'body')
    span(-0.27, 0.24, -0.32, 0.32, 1.24, 1.32, 'S3', 'body')
    span(-0.28, 0.24, -0.34, 0.34, 1.34, 1.42, 'S1', 'body')
    # Broad muscular upper chest & sandstone cuirass
    span(-0.32, 0.30, -0.58, 0.58, 1.42, 1.90, 'O1', 'body')
    span(-0.36, 0.32, -0.54, 0.54, 1.46, 1.78, 'S1', 'body')
    sym (-0.39, -0.28, 0.12, 0.48, 1.52, 1.76, 'S2', 'body')   # sculpted pec plates
    sym (-0.40, -0.28, 0.12, 0.48, 1.46, 1.53, 'G1', 'body')   # gold pec lower trim
    # Broad Royal Gold & Lapis Usekh Collar across upper chest & back!
    span(-0.38, 0.35, -0.56, 0.56, 1.76, 1.92, 'G1', 'body')
    span(-0.395, 0.36, -0.52, 0.52, 1.81, 1.87, 'L1', 'body')
    span(-0.39, 0.35, -0.46, 0.46, 1.88, 1.94, 'G2', 'body')
    # Back armor spine ridge
    span(0.28, 0.36, -0.26, 0.26, 1.44, 1.84, 'S3', 'body')
    span(0.32, 0.39, -0.10, 0.10, 1.48, 1.82, 'G1', 'body')
    # Glowing Turquoise ANKH Chest Emblem embedded on chest center!
    span(-0.41, -0.34, -0.14, 0.14, 1.46, 1.78, 'G3', 'body')  # bronze frame
    span(-0.43, -0.38, -0.075, 0.075, 1.66, 1.76, 'TQ', 'body') # Ankh top loop
    span(-0.435, -0.39, -0.03, 0.03, 1.69, 1.73, 'O4', 'body')  # loop hole
    span(-0.43, -0.38, -0.11, 0.11, 1.60, 1.66, 'TQ', 'body')   # Ankh crossbar
    span(-0.43, -0.38, -0.035, 0.035, 1.48, 1.62, 'TQ', 'body') # Ankh vertical stem

    # ============================================================
    # 4. LAYERED SANDSTONE & GOLD PAULDRONS WITH WING-FIN CRESTS!
    #    (Mounted cleanly on 'body' so overhead Slam poses NEVER clip the Nemes!)
    # ============================================================
    for sx, s in K.sides():
        # 3 stepped sweeping shoulder tiers (sandstone + gold edge)
        span(-0.34, 0.34, 0.46 * sx, 0.94 * sx, 1.78, 1.98, 'S2', 'body')
        span(-0.36, 0.36, 0.52 * sx, 1.00 * sx, 1.64, 1.80, 'S1', 'body')
        span(-0.34, 0.34, 0.56 * sx, 0.96 * sx, 1.52, 1.66, 'S3', 'body')
        # Gold trim lips on each tier
        span(-0.37, 0.37, 0.48 * sx, 0.98 * sx, 1.76, 1.82, 'G1', 'body')
        span(-0.37, 0.37, 0.54 * sx, 1.02 * sx, 1.62, 1.68, 'G1', 'body')
        # Upward-sweeping golden wing-fin crest on top of pauldron!
        K.limb((0.68 * sx, 0.02, 1.94), (1.02 * sx, 0.06, 2.26), 0.13, 0.18, 'G1', 'body', extend=0.02)
        K.limb((0.92 * sx, 0.05, 2.16), (1.12 * sx, 0.08, 2.34), 0.08, 0.12, 'G2', 'body', extend=0.02)
        # Glowing turquoise shoulder rune gem
        span(-0.39, -0.34, 0.68 * sx, 0.80 * sx, 1.70, 1.82, 'TQ', 'body')

    # ============================================================
    # 5. ARTICULATED MUSCULAR ARMS, GOLD-LAPIS BRACERS & WAR-GAUNTLETS
    # ============================================================
    # Left arm (free clenched war-fist ready to smash)
    K.limb((0.70, 0.00, 1.64), (0.86, -0.06, 1.18), 0.24, 0.24, 'O1', 'arm.L', extend=0.04)
    K.limb((0.77, -0.02, 1.44), (0.81, -0.04, 1.32), 0.28, 0.28, 'G1', 'arm.L', extend=0.01) # bicep armlet
    span(-0.20, 0.10, 0.70, 1.02, 1.10, 1.28, 'S1', 'arm.L') # elbow cop
    K.limb((0.86, -0.06, 1.18), (0.90, -0.28, 0.90), 0.26, 0.26, 'S2', 'fore.L', extend=0.04) # bracer
    K.limb((0.88, -0.15, 1.06), (0.89, -0.22, 0.98), 0.29, 0.29, 'L1', 'fore.L', extend=0.01) # lapis band
    K.limb((0.89, -0.24, 0.94), (0.90, -0.30, 0.86), 0.30, 0.30, 'G1', 'fore.L', extend=0.01) # gold cuff
    # Heavy clenched left war-fist + golden knuckle studs
    span(-0.46, -0.16, 0.74, 1.06, 0.66, 0.90, 'O2', 'fore.L')
    span(-0.49, -0.42, 0.78, 1.02, 0.72, 0.80, 'G2', 'fore.L')

    # Right arm (angled forward-outward gripping the giant Khopesh!)
    K.limb((-0.70, 0.00, 1.64), (-0.88, 0.02, 1.20), 0.24, 0.24, 'O1', 'arm.R', extend=0.04)
    K.limb((-0.78, 0.01, 1.44), (-0.82, 0.01, 1.32), 0.28, 0.28, 'G1', 'arm.R', extend=0.01)
    span(-0.14, 0.16, -1.02, -0.70, 1.12, 1.30, 'S1', 'arm.R')
    K.limb((-0.88, 0.02, 1.20), (-0.96, -0.28, 1.10), 0.26, 0.26, 'S2', 'fore.R', extend=0.04)
    K.limb((-0.92, -0.10, 1.16), (-0.94, -0.18, 1.13), 0.29, 0.29, 'L1', 'fore.R', extend=0.01)
    K.limb((-0.95, -0.24, 1.12), (-0.96, -0.30, 1.10), 0.30, 0.30, 'G1', 'fore.R', extend=0.01)
    # Right war-fist wrapped around the Khopesh grip!
    span(-0.48, -0.20, -1.12, -0.80, 0.96, 1.22, 'O2', 'fore.R')
    span(-0.51, -0.45, -1.08, -0.84, 1.04, 1.12, 'G2', 'fore.R')

    # ============================================================
    # 6. TATTERED ROYAL CRIMSON & GOLD DESERT CAPE (2 articulated bones!)
    # ============================================================
    # Upper lapis shoulder mantle + crimson upper cape
    span(0.28, 0.44, -0.56, 0.56, 1.56, 1.88, 'L1', 'cape1')
    span(0.32, 0.46, -0.58, 0.58, 1.50, 1.58, 'G1', 'cape1')
    span(0.34, 0.48, -0.60, 0.60, 1.04, 1.54, 'R1', 'cape1')
    sym (0.36, 0.50, 0.22, 0.38, 1.06, 1.52, 'R2', 'cape1') # vertical cloth fold shadows
    # Lower flowing cape + gold border + stepped battle-tattered hem!
    span(0.40, 0.54, -0.66, 0.66, 0.44, 1.08, 'R1', 'cape2')
    sym (0.42, 0.56, 0.26, 0.44, 0.46, 1.06, 'R2', 'cape2')
    span(0.41, 0.55, -0.66, 0.66, 0.36, 0.46, 'G1', 'cape2') # royal gold hem stripe
    # Stepped tattered crimson tips below gold hem
    span(0.42, 0.54, -0.58, -0.36, 0.22, 0.38, 'R2', 'cape2')
    span(0.42, 0.54, -0.22, 0.22, 0.18, 0.38, 'R1', 'cape2')
    span(0.42, 0.54, 0.36, 0.58, 0.24, 0.38, 'R2', 'cape2')

    # ============================================================
    # 7. SCULPTED OBSIDIAN JACKAL HEAD, TOWERING ANUBIS EARS & ROYAL NEMES HEADDRESS!
    # ============================================================
    # Strong obsidian neck
    span(-0.18, 0.18, -0.20, 0.20, 1.86, 2.04, 'O3', 'head')
    # Sculpted obsidian jackal skull
    span(-0.30, 0.26, -0.28, 0.28, 2.02, 2.48, 'O1', 'head')
    span(-0.28, 0.22, -0.22, 0.22, 2.46, 2.54, 'O2', 'head')
    # Elongated aggressive jackal snout + lower jaw + black nose + BARED GOLDEN FANGS!
    span(-0.62, -0.26, -0.16, 0.16, 2.12, 2.34, 'O1', 'head') # upper snout
    span(-0.58, -0.28, -0.12, 0.12, 2.32, 2.38, 'O2', 'head') # snout bridge highlight
    span(-0.66, -0.56, -0.09, 0.09, 2.22, 2.34, 'O4', 'head') # black jackal nose tip
    span(-0.56, -0.26, -0.14, 0.14, 2.02, 2.12, 'O3', 'head') # lower jaw
    span(-0.58, -0.30, -0.16, 0.16, 2.10, 2.15, 'O4', 'head') # dark snarling mouth line
    sym (-0.54, -0.46, 0.08, 0.14, 2.07, 2.16, 'G2', 'head')  # bared golden canine fangs!
    # Fierce recessed obsidian eye sockets + ONE FLAT TURQUOISE GLOW SLIT + gold Egyptian kohl trim!
    for sx in (1, -1):
        span(-0.34, -0.26, 0.10 * sx, 0.28 * sx, 2.24, 2.38, 'O4', 'head')   # dark socket
        span(-0.36, -0.31, 0.12 * sx, 0.21 * sx, 2.27, 2.33, 'TQ', 'head')   # inner glowing slit
        span(-0.36, -0.31, 0.19 * sx, 0.27 * sx, 2.30, 2.36, 'TQ', 'head')   # angled high outer predator corner
        span(-0.35, -0.28, 0.11 * sx, 0.29 * sx, 2.20, 2.25, 'G1', 'head')   # gold eye-kohl trim
        span(-0.35, -0.26, 0.10 * sx, 0.30 * sx, 2.37, 2.43, 'O2', 'head')   # angry brow ridge

    # ROYAL GOLD & LAPIS STRIPED NEMES HEADDRESS (crown + wide side wings + front lappets + back tail!)
    span(-0.34, 0.32, -0.34, 0.34, 2.44, 2.54, 'G1', 'head')   # golden brow headband
    span(-0.35, 0.33, -0.32, 0.32, 2.49, 2.53, 'L1', 'head')   # lapis stripe
    # Golden Uraeus Cobra Crest on forehead center + turquoise gem!
    span(-0.40, -0.31, -0.06, 0.06, 2.44, 2.66, 'G2', 'head')
    span(-0.43, -0.37, -0.075, 0.075, 2.54, 2.64, 'G1', 'head')
    span(-0.445, -0.40, -0.04, 0.04, 2.56, 2.63, 'TQ', 'head')
    # Wide striped Nemes side wings + front-draping lappets over Usekh collar
    for sx in (1, -1):
        # Striped side wings behind cheeks
        for idx, (z0, z1, x0, x1) in enumerate([
            (2.34, 2.46, 0.26, 0.46),
            (2.22, 2.34, 0.28, 0.52),
            (2.10, 2.22, 0.28, 0.50),
            (1.98, 2.10, 0.26, 0.44),
        ]):
            span(-0.18, 0.28, x0 * sx, x1 * sx, z0, z1, 'L1' if idx % 2 == 0 else 'G1', 'head')
        # Front-draping Nemes lappets resting cleanly atop collar
        for idx, (z0, z1, y0, y1) in enumerate([
            (2.14, 2.26, -0.34, -0.14),
            (2.02, 2.14, -0.38, -0.18),
            (1.90, 2.02, -0.40, -0.22),
        ]):
            span(y0, y1, 0.22 * sx, 0.38 * sx, z0, z1, 'G1' if idx % 2 == 0 else 'L1', 'head')
    # Back striped Nemes tail
    for idx, (z0, z1, hw) in enumerate([
        (2.32, 2.46, 0.30),
        (2.18, 2.32, 0.26),
        (2.04, 2.18, 0.22),
        (1.90, 2.04, 0.16),
    ]):
        span(0.24, 0.38, -hw, hw, z0, z1, 'G1' if idx % 2 == 0 else 'L1', 'head')

    # TOWERING POINTED ANUBIS JACKAL EARS WITH ROYAL GOLD RINGS!
    for sx, s in K.sides():
        eb = f'ear.{s}'
        # Tapered tall obsidian ears + golden royal ear-cuff rings + black inner face
        K.limb((0.19 * sx, 0.02, 2.44), (0.24 * sx, 0.00, 2.74), 0.18, 0.16, 'O1', eb, extend=0.02)
        K.limb((0.24 * sx, 0.00, 2.74), (0.27 * sx, -0.02, 3.06), 0.12, 0.11, 'O1', eb, extend=0.02)
        K.limb((0.27 * sx, -0.02, 3.06), (0.28 * sx, -0.03, 3.16), 0.07, 0.07, 'O2', eb, extend=0.01)
        # Royal golden ear-cuff rings
        K.limb((0.22 * sx, 0.01, 2.66), (0.23 * sx, 0.00, 2.74), 0.19, 0.17, 'G1', eb, extend=0.01)
        K.limb((0.25 * sx, -0.01, 2.86), (0.26 * sx, -0.02, 2.93), 0.14, 0.13, 'G2', eb, extend=0.01)
        # Recessed black inner ear channel
        K.limb((0.20 * sx, -0.07, 2.50), (0.25 * sx, -0.07, 2.94), 0.08, 0.04, 'O4', eb, extend=0.01)

    # ============================================================
    # 8. GIANT CURVED RUNIC KHOPESH (held cleanly in Right Fist!)
    # ============================================================
    # Straight leather-wrapped grip passing cleanly through right fist (-0.96, -0.34, 1.10)
    K.limb((-0.94, -0.22, 1.38), (-0.98, -0.44, 0.88), 0.10, 0.10, 'BR', 'weapon', extend=0.02)
    # Golden pommel orb above/behind fist
    span(-0.28, -0.14, -1.02, -0.86, 1.34, 1.48, 'G1', 'weapon')
    span(-0.26, -0.16, -1.00, -0.88, 1.46, 1.52, 'G2', 'weapon')
    # Winged Egyptian golden crossguard + glowing turquoise gem
    K.limb((-0.98, -0.44, 0.90), (-1.00, -0.48, 0.82), 0.44, 0.14, 'G1', 'weapon', extend=0.02)
    K.limb((-1.22, -0.46, 0.86), (-0.76, -0.46, 0.86), 0.12, 0.14, 'G2', 'weapon', extend=0.02)
    span(-0.56, -0.38, -1.06, -0.92, 0.80, 0.92, 'TQ', 'weapon')

    # Iconic Khopesh Sickle-Curve Blade: straight lower forte -> bold sweeping crescent hook!
    k_pts = [
        (-1.00, -0.48, 0.82, 0.17),
        (-1.08, -0.58, 0.60, 0.21),
        (-1.28, -0.74, 0.40, 0.28),
        (-1.42, -0.88, 0.20, 0.31),
        (-1.34, -0.92, 0.02, 0.26),
        (-1.16, -0.84, -0.10, 0.15),
    ]
    for i in range(len(k_pts) - 1):
        p0 = k_pts[i][:3]
        p1 = k_pts[i + 1][:3]
        w = (k_pts[i][3] + k_pts[i + 1][3]) * 0.5
        K.limb(p0, p1, w, 0.085, 'O1', 'weapon', extend=0.03)
        ep0 = (p0[0] - 0.10, p0[1] - 0.08, p0[2])
        ep1 = (p1[0] - 0.10, p1[1] - 0.08, p1[2])
        K.limb(ep0, ep1, w * 0.48, 0.065, 'G2' if i >= 2 else 'G1', 'weapon', extend=0.03)
        if 1 <= i <= 3:
            rp0 = (p0[0] - 0.02, p0[1] - 0.02, p0[2])
            rp1 = (p1[0] - 0.02, p1[1] - 0.02, p1[2])
            K.limb(rp0, rp1, w * 0.26, 0.11, 'TQ', 'weapon', extend=0.01)


# ============================================================
# COMBAT BOSS ANIMATIONS (Idle, Walk, Slash, Slam!)
# ============================================================
def idle(f):
    ph = TAU * f / 60
    return {
        'root_loc': (0, 0, 0.02 * S(ph)),
        'hips':     (2 * S(ph), 0, 2 * C_(ph)),
        'body':     (3 * S(ph), 0, -3 * C_(ph)),
        'head':     (-4 * S(ph + 0.5), 0, 6 * S(ph * 0.5)),
        'ear.L':    (4 * S(ph), 0, 3 * C_(ph)),
        'ear.R':    (4 * S(ph), 0, -3 * C_(ph)),
        'arm.L':    (6 * S(ph), 0, -5),
        'fore.L':   (-16 + 5 * S(ph), 0, 0),
        'arm.R':    (-8 + 5 * S(ph), 0, 8),
        'fore.R':   (-22 - 4 * S(ph), 0, 0),
        'weapon':   (8 * S(ph), 0, 0),
        'cape1':    (6 + 5 * S(ph - 0.6), 0, 0),
        'cape2':    (8 + 8 * S(ph - 1.2), 0, 0),
    }


def walk(f):
    ph = TAU * f / 24
    s = S(ph)
    return {
        'root_loc': (0, 0, abs(s) * 0.06),
        'hips':     (4, 5 * s, 4 * s),
        'body':     (6, -6 * s, -6 * s),
        'head':     (-5, 0, 4 * s),
        'ear.L':    (-6 * abs(s), 0, 4 * s),
        'ear.R':    (-6 * abs(s), 0, -4 * s),
        'leg.L':    (28 * s, 0, 0),
        'leg.R':    (-28 * s, 0, 0),
        'arm.L':    (-24 * s, 0, -6),
        'fore.L':   (-22 + 8 * s, 0, 0),
        'arm.R':    (18 * s - 8, 0, 10),
        'fore.R':   (-26 - 6 * s, 0, 0),
        'weapon':   (10 * s, 0, 0),
        'cape1':    (16 + 8 * abs(s), 0, -4 * s),
        'cape2':    (18 + 12 * S(ph - 0.9), 0, -6 * s),
    }


def slash(f):
    """Telegraphed Khopesh Cleave: windup (0..10) -> explosive slash (10..18) -> settle (18..30)."""
    if f < 10:
        u = EASE(f / 10)
        return {
            'body':   (-12 * u, 0, -28 * u),
            'head':   (6 * u, 0, 18 * u),
            'arm.R':  (-78 * u, 0, 26 * u),
            'fore.R': (-35 * u, 0, 0),
            'weapon': (-22 * u, 0, 0),
            'arm.L':  (24 * u, 0, -18 * u),
            'cape1':  (14 * u, 0, 12 * u),
            'cape2':  (22 * u, 0, 18 * u),
        }
    elif f < 18:
        u = EASE((f - 10) / 8)
        return {
            'body':   (-12 + 30 * u, 0, -28 + 64 * u),
            'head':   (6 - 10 * u, 0, 18 - 32 * u),
            'arm.R':  (-78 + 126 * u, 0, 26 - 40 * u),
            'fore.R': (-35 + 22 * u, 0, 0),
            'weapon': (-22 + 64 * u, 0, 0),
            'arm.L':  (24 - 46 * u, 0, -18 + 6 * u),
            'cape1':  (8 + 8 * u, 0, 8 - 16 * u),
            'cape2':  (10 + 10 * u, 0, 10 - 20 * u),
        }
    else:
        u = EASE((f - 18) / 12)
        k = 1 - u
        return {
            'body':   (18 * k, 0, 36 * k),
            'head':   (-4 * k, 0, -14 * k),
            'arm.R':  (48 * k, 0, -14 * k),
            'fore.R': (-13 * k, 0, 0),
            'weapon': (42 * k, 0, 0),
            'arm.L':  (-22 * k, 0, -12 * k),
            'cape1':  (16 * k, 0, -8 * k),
            'cape2':  (20 * k, 0, -10 * k),
        }


def slam(f):
    """Boss Ground Slam: raise Khopesh high overhead (0..12) -> slam down (12..19) -> shockwave hold & recover (19..32)."""
    if f < 12:
        u = EASE(f / 12)
        return {
            'root_loc': (0, 0, 0.20 * u),
            'body':     (-14 * u, 0, 0),
            'head':     (-10 * u, 0, 0),
            'arm.R':    (-105 * u, 0, 18 * u),
            'fore.R':   (-26 * u, 0, 0),
            'weapon':   (-18 * u, 0, 0),
            'arm.L':    (-82 * u, 0, -18 * u),
            'fore.L':   (-28 * u, 0, 0),
            'cape1':    (10 * u, 0, 0),
            'cape2':    (14 * u, 0, 0),
        }
    elif f < 19:
        u = EASE((f - 12) / 7)
        return {
            'root_loc': (0, 0, 0.20 * (1 - u) - 0.12 * u),
            'body':     (-14 + 38 * u, 0, 0),
            'head':     (-10 + 20 * u, 0, 0),
            'arm.R':    (-105 + 158 * u, 0, 18 * (1 - u)),
            'fore.R':   (-26 + 16 * u, 0, 0),
            'weapon':   (-18 + 56 * u, 0, 0),
            'arm.L':    (-82 + 108 * u, 0, -18 * (1 - u)),
            'fore.L':   (-28 + 10 * u, 0, 0),
            'cape1':    (10 + 10 * u, 0, 0),
            'cape2':    (14 + 12 * u, 0, 0),
        }
    else:
        u = EASE((f - 19) / 13)
        k = 1 - u
        return {
            'root_loc': (0, 0, -0.12 * k),
            'body':     (24 * k, 0, 0),
            'head':     (10 * k, 0, 0),
            'arm.R':    (53 * k, 0, 0),
            'fore.R':   (-10 * k, 0, 0),
            'weapon':   (38 * k, 0, 0),
            'arm.L':    (26 * k, 0, 0),
            'fore.L':   (-18 * k, 0, 0),
            'cape1':    (20 * k, 0, 0),
            'cape2':    (26 * k, 0, 0),
        }


CLIPS = dict(
    Idle=(60, idle),
    Walk=(24, walk),
    Slash=(30, slash),
    Slam=(32, slam),
)

PREVIEW = dict(
    target=(0, -0.05, 1.55),
    ortho=4.25,
    pitch=16,
    shots=[('Slash', 16), ('Slam', 11)],
    loop='Walk',
    player=0,
)
