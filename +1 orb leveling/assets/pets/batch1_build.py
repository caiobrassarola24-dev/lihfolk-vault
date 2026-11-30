"""
Build, Rig, Export (GLB + .blend) & Render 6 Turnaround Views for Batch 1 Ocean Pets:
  1. TempleTurtlePet
  2. NautilusPet
  3. AbyssAnglerPet
Run in headless Blender 5.2!
"""
import os
import sys
import math
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
from pet_blender_lib import PetMeshKit, assemble_export_render, PETS_ROOT


# ==============================================================================
# 1. TEMPLE TURTLE PET
# ==============================================================================
def build_temple_turtle():
    out_dir = os.path.join(PETS_ROOT, "temple_turtle")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "temple_turtle_albedo.png")
    emi_p = os.path.join(tex_dir, "temple_turtle_emit.png")

    def build_body(bm, uv):
        # Cream plastron underbelly + dark emerald rim band
        K.tapered(bm, uv, (0.0, 0.0, 0.30), (1.36, 1.32), (1.74, 1.66), 0.28, tile="cream")
        K.tapered(bm, uv, (0.0, 0.0, 0.48), (1.74, 1.66), (1.88, 1.80), 0.16, tile="em_dark")

    def build_shell(bm, uv):
        # 1. Faceted Emerald Dome Carapace with Radiant Sun-Star & Cyan Wave Swirls
        rings = [
            (1.06, 1.02, 0.56, 0.96),
            (0.96, 0.92, 0.92, 0.72),
            (0.72, 0.69, 1.24, 0.46),
            (0.38, 0.36, 1.38, 0.22),
        ]
        K.polar_dome(bm, uv, rings, z_top=1.42, z_bot=0.48, tile_top="shell_top", tile_bot="em_dark", n_seg=12)

        # 2. Stepped Golden Rim Belt around entire perimeter (arches UP over head in Front!)
        n_rim = 14
        for i in range(n_rim):
            ang = (i / n_rim) * 2.0 * math.pi
            deg_f = abs(((math.degrees(ang) + 90 + 180) % 360) - 180)
            is_front_arch = (deg_f < 28)
            rx, ry = 1.09, 1.05
            px, py = math.cos(ang) * rx, math.sin(ang) * ry
            pz = 0.72 if is_front_arch else 0.56
            yaw = ang + math.pi * 0.5
            K.box(bm, uv, (px, py, pz), (0.50, 0.20, 0.18), (math.radians(14), 0, yaw), tile="gold")
        # Raised Golden Square Buckles on Left, Right, and Back!
        for bx, by, bz, rz in [
            (-1.14, 0.0, 0.56, 90), (1.14, 0.0, 0.56, -90), (0.0, 1.10, 0.56, 180),
        ]:
            K.box(bm, uv, (bx, by, bz), (0.34, 0.16, 0.30), (0, 0, math.radians(rz)),
                  tile="gold", face_tiles={"front": "gold_buckle", "back": "gold_buckle"}, stretch_faces=("front", "back"))

        # 3. Ruined Golden Ocean Temple Arch on Top-Rear of Shell!
        ty = 0.26
        # Mossy stone foundation steps
        K.box(bm, uv, (0.0, ty, 1.38), (0.94, 0.62, 0.14), tile="moss_gold")
        K.box(bm, uv, (0.0, ty, 1.47), (0.76, 0.48, 0.10), tile="gold")
        # 2 Main Arch Columns + Stepped Arch Roof + Glowing Cyan Pediment Gem!
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.24, ty, 1.72), (0.14, 0.16, 0.44), tile="gold")
            K.box(bm, uv, (sx * 0.24, ty, 1.52), (0.18, 0.20, 0.08), tile="moss_gold")
            # Smaller flanking broken side pillar ruins
            h_fl = 0.24 if sx == -1 else 0.18
            K.box(bm, uv, (sx * 0.48, ty + 0.04, 1.44 + h_fl * 0.5), (0.12, 0.12, h_fl), tile="gold")
            K.box(bm, uv, (sx * 0.48, ty + 0.04, 1.45 + h_fl), (0.16, 0.16, 0.06), tile="moss_gold")
        # Stepped Golden Arch Pediment
        K.box(bm, uv, (0.0, ty, 1.96), (0.68, 0.22, 0.12), tile="gold")
        K.box(bm, uv, (0.0, ty, 2.06), (0.46, 0.20, 0.10), tile="gold")
        K.box(bm, uv, (0.0, ty, 2.15), (0.24, 0.18, 0.08), tile="gold")
        # Glowing Cyan Diamond Gem inside pediment & tiny crystal finial on peak!
        K.octahedron(bm, uv, (0.0, ty - 0.11, 2.04), 0.09, 0.07, 0.11, tile="cyan_gem")
        K.octahedron(bm, uv, (0.0, ty + 0.11, 2.04), 0.09, 0.07, 0.11, tile="cyan_gem")
        K.octahedron(bm, uv, (0.0, ty, 2.24), 0.08, 0.08, 0.09, tile="cyan_gem")

        # 4. 3 Cute Pink Coral Tubes on Right-Rear Shell Slope (+X, +Y — matching ALL 6 views!)
        for cx, cy, cz, rx, ry, h in [
            (0.62, 0.40, 1.18, -18, 34, 0.24),
            (0.76, 0.28, 1.06, -10, 46, 0.22),
            (0.76, 0.50, 1.02, -28, 44, 0.22),
        ]:
            K.tapered(bm, uv, (cx, cy, cz), (0.18, 0.18), (0.22, 0.22), h,
                      (math.radians(rx), math.radians(ry), 0), tile="pink_coral")
            K.box(bm, uv, (cx + 0.04, cy + 0.02, cz + h * 0.42), (0.10, 0.10, 0.06),
                  (math.radians(rx), math.radians(ry), 0), tile="em_dark")

    def build_head(bm, uv):
        # Neck + Cute Beveled Mint-Green Head + Cream Chin + Yellow Beak + Big Glossy Cyan Eyes!
        K.box(bm, uv, (0.0, -0.84, 0.48), (0.48, 0.36, 0.36), tile="mint")
        K.box(bm, uv, (0.0, -1.10, 0.48), (0.64, 0.50, 0.48), tile="mint")
        K.box(bm, uv, (0.0, -1.10, 0.24), (0.56, 0.46, 0.12), tile="cream")
        # 2 Big Cute Glossy Cyan Pixel Eyes on front-corners
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.24, -1.27, 0.50), (0.22, 0.20, 0.26), tile="mint",
                  face_tiles={"front": "eye_front", "left" if sx == -1 else "right": "eye_front"},
                  stretch_faces=("front", "left", "right"))
        # Cute 3D Golden-Yellow Turtle Beak
        K.tapered(bm, uv, (0.0, -1.36, 0.37), (0.20, 0.14), (0.12, 0.10), 0.16, (math.radians(65), 0, 0), tile="gold")

    def make_flipper(sx, is_front):
        def fn(bm, uv):
            if is_front:
                yaw = math.radians(sx * -42)
                # Shoulder connector into body
                K.seg(bm, uv, (sx * 0.62, -0.56, 0.26), (sx * 0.94, -0.78, 0.18), 0.34, 0.24, 0.44, 0.22, tile="mint")
                # Broad Flat Mint Flipper Paddle with Golden Spiral Rune on Top!
                K.tapered(bm, uv, (sx * 1.06, -0.88, 0.16), (0.54, 0.72), (0.50, 0.68), 0.18,
                          (math.radians(10), math.radians(sx * -10), yaw),
                          tile="mint", face_tiles={"top": "flipper_rune"}, stretch_faces=("top",))
                # Chunky Cream-Beige Blocky Toe Edge planted cleanly on z=0.0!
                K.box(bm, uv, (sx * 1.24, -1.04, 0.08), (0.54, 0.24, 0.16), (0, 0, yaw), tile="cream")
                K.box(bm, uv, (sx * 1.06, -0.96, 0.06), (0.48, 0.46, 0.12), (0, 0, yaw), tile="cream")
            else:
                yaw = math.radians(sx * 48)
                K.seg(bm, uv, (sx * 0.60, 0.56, 0.26), (sx * 0.96, 0.80, 0.14), 0.28, 0.22, 0.36, 0.20, tile="mint")
                K.box(bm, uv, (sx * 1.04, 0.86, 0.08), (0.36, 0.24, 0.16), (0, 0, yaw), tile="cream")
        return fn

    bones = [
        ("root",     None,   (0.0, 0.0, 0.25), (0.0, 0.0, 0.55)),
        ("shell",    "root", (0.0, 0.0, 0.55), (0.0, 0.0, 1.50)),
        ("head",     "root", (0.0, -0.75, 0.48), (0.0, -1.35, 0.48)),
        ("flipFL",   "root", ( 0.62, -0.56, 0.26), ( 1.24, -1.04, 0.08)),
        ("flipFR",   "root", (-0.62, -0.56, 0.26), (-1.24, -1.04, 0.08)),
        ("flipBL",   "root", ( 0.60,  0.56, 0.26), ( 1.04,  0.86, 0.08)),
        ("flipBR",   "root", (-0.60,  0.56, 0.26), (-1.04,  0.86, 0.08)),
    ]
    builders = {
        "root": build_body, "shell": build_shell, "head": build_head,
        "flipFL": make_flipper(1, True), "flipFR": make_flipper(-1, True),
        "flipBL": make_flipper(1, False), "flipBR": make_flipper(-1, False),
    }
    assemble_export_render("TempleTurtlePet", out_dir, tex_dir, bones, builders,
                           lambda: K.make_material("Mat_TempleTurtle", alb_p, emi_p),
                           cam_cen=(0.0, -0.05, 0.95), cam_dist=5.8, top_dist=6.2)


# ==============================================================================
# 2. NAUTILUS PET
# ==============================================================================
def build_nautilus():
    out_dir = os.path.join(PETS_ROOT, "nautilus")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "nautilus_albedo.png")
    emi_p = os.path.join(tex_dir, "nautilus_emit.png")

    def build_shell(bm, uv):
        # 1. Plump Coiled Shell Arch (10 chunky curved overlapping ribs around spiral axis!)
        # Center of coil at (0, 0.06, 0.88), sweeping from front hood (-Y) up over crown to back & bottom!
        n_ribs = 12
        for i in range(n_ribs):
            t = i / (n_ribs - 1)
            # Angle from -155 deg (front hood) -> 90 deg (top) -> 0 deg (back) -> -95 deg (bottom)
            ang = math.radians(-160 + t * 265)
            rad = 0.62 - t * 0.10
            py = 0.06 + math.cos(ang) * rad * 1.05
            pz = 0.88 + math.sin(ang) * rad * 1.02
            w_rib = 1.40 - t * 0.26
            d_rib = 0.44
            h_rib = 0.46
            # Face tile alternates tapestry & gold band for rich Aztec shell detail!
            is_hero = (i in (1, 2, 5, 6, 9))
            t_face = "shell_tapestry" if is_hero else ("gold" if i % 2 == 0 else "navy")
            K.box(bm, uv, (0.0, py, pz), (w_rib, d_rib, h_rib),
                  (ang - math.pi * 0.5, 0, 0), tile=t_face,
                  stretch_faces=("top", "front", "back") if is_hero else ())
        # Solid inner shell core so zero daylight leaks between coil ribs
        K.box(bm, uv, (0.0, 0.06, 0.86), (1.28, 1.38, 1.34), tile="navy")
        # Front overhanging Golden-Cream Hood Visor above the mint face!
        K.box(bm, uv, (0.0, -0.76, 0.78), (1.32, 0.34, 0.22), (math.radians(-18), 0, 0), tile="gold")
        K.box(bm, uv, (0.0, -0.78, 0.64), (1.24, 0.28, 0.14), (math.radians(-12), 0, 0), tile="cream")
        # Bottom rounded cream base resting neatly on z=0.04
        K.tapered(bm, uv, (0.0, 0.08, 0.14), (0.96, 1.08), (1.24, 1.36), 0.26, tile="cream")

        # 2. 3 Stepped Cream-Gold Dorsal Crest Blocks along Top Spine!
        for dy, dz, sz in [(-0.34, 1.72, 0.24), (0.04, 1.82, 0.28), (0.42, 1.72, 0.24)]:
            K.box(bm, uv, (0.0, dy, dz), (sz, sz, sz * 1.05), tile="dorsal_block",
                  stretch_faces=("front", "back", "left", "right", "top"))

        # 3. Protruding 3D Stepped Spiral Side Whorls + Glowing EMERALD SQUARE GEMS on Both Sides!
        for sx in (-1, 1):
            # Outer spiral disc plate mapped with spiral texture
            K.box(bm, uv, (sx * 0.72, 0.08, 0.84), (0.18, 1.12, 1.12), tile="gold",
                  face_tiles={"left": "shell_spiral", "right": "shell_spiral"}, stretch_faces=("left", "right"))
            # 3D stepped spiral blocks ringing the eye
            for k in range(8):
                a = math.radians(k * 45)
                rr = 0.44 - k * 0.03
                K.box(bm, uv, (sx * 0.80, 0.08 + math.cos(a) * rr, 0.84 + math.sin(a) * rr),
                      (0.14, 0.20, 0.20), tile="cream" if k % 2 == 0 else "gold")
            # Golden bezel + Protruding Glowing Emerald Square Gem in spiral center!
            K.box(bm, uv, (sx * 0.86, 0.08, 0.84), (0.12, 0.34, 0.34), tile="gold")
            K.box(bm, uv, (sx * 0.92, 0.08, 0.84), (0.12, 0.22, 0.22), tile="emerald_gem",
                  stretch_faces=("left", "right", "front", "back", "top", "bottom"))

    def build_head(bm, uv):
        # Cute Mint-Seafoam Cephalopod Head tucked under front hood!
        K.box(bm, uv, (0.0, -0.68, 0.44), (0.72, 0.52, 0.44), tile="mint")
        # 2 Big Glossy Cyan Pixel Eyes side-by-side on Front!
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.20, -0.92, 0.46), (0.22, 0.14, 0.24), tile="mint",
                  face_tiles={"front": "eye_front"}, stretch_faces=("front",))
        # 4 Thick Cute Vertical-Curved Mint Tentacles hanging down to z=0.0!
        for tx in (-0.24, -0.08, 0.08, 0.24):
            K.seg(bm, uv, (tx, -0.82, 0.32), (tx, -0.88, 0.16), 0.12, 0.14, 0.11, 0.12, tile="mint")
            K.seg(bm, uv, (tx, -0.88, 0.16), (tx, -0.84, 0.02), 0.11, 0.12, 0.09, 0.10, tile="mint")

    def make_fin(sx):
        def fn(bm, uv):
            K.tapered(bm, uv, (sx * 0.86, -0.58, 0.26), (0.48, 0.42), (0.34, 0.32), 0.11,
                      (math.radians(12), math.radians(sx * -26), math.radians(sx * -22)),
                      tile="gold", face_tiles={"top": "side_fin", "bottom": "side_fin"}, stretch_faces=("top", "bottom"))
        return fn

    bones = [
        ("root", None,   (0.0, 0.0, 0.45), (0.0, 0.0, 1.35)),
        ("head", "root", (0.0, -0.50, 0.44), (0.0, -0.95, 0.44)),
        ("finL", "root", ( 0.65, -0.56, 0.30), ( 1.12, -0.60, 0.20)),
        ("finR", "root", (-0.65, -0.56, 0.30), (-1.12, -0.60, 0.20)),
    ]
    builders = {"root": build_shell, "head": build_head, "finL": make_fin(1), "finR": make_fin(-1)}
    assemble_export_render("NautilusPet", out_dir, tex_dir, bones, builders,
                           lambda: K.make_material("Mat_Nautilus", alb_p, emi_p),
                           cam_cen=(0.0, 0.0, 0.92), cam_dist=5.4, top_dist=5.6)


# ==============================================================================
# 3. ABYSS ANGLER PET
# ==============================================================================
def build_abyss_angler():
    out_dir = os.path.join(PETS_ROOT, "abyss_angler")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "abyss_angler_albedo.png")
    emi_p = os.path.join(tex_dir, "abyss_angler_emit.png")

    def build_body(bm, uv):
        # 1. Plump Round Bioluminescent Deep-Navy Fish Body (upper + lower faceted domes!)
        rings_u = [
            (0.92, 0.96, 0.86, 0.96),
            (0.84, 0.88, 1.22, 0.70),
            (0.60, 0.64, 1.48, 0.44),
            (0.30, 0.32, 1.60, 0.20),
        ]
        K.polar_dome(bm, uv, rings_u, z_top=1.64, z_bot=0.78, tile_top="body_bio", tile_bot="navy", n_seg=12)
        # Lower rounded belly hemisphere (z=0.28..0.88)
        K.tapered(bm, uv, (0.0, 0.04, 0.58), (1.36, 1.44), (1.80, 1.88), 0.56, tile="navy")
        K.tapered(bm, uv, (0.0, 0.04, 0.28), (0.96, 1.04), (1.36, 1.44), 0.14, tile="navy")

        # 2. HUGE WIDE GAPING MOUTH + 9 BIG CURVED CREAM FANGS + MAGENTA THROAT!
        K.box(bm, uv, (0.0, -0.84, 0.72), (1.02, 0.34, 0.58), tile="throat")
        # Thick navy jaw lips framing the wide mouth
        K.box(bm, uv, (0.0, -0.94, 0.42), (1.08, 0.24, 0.14), tile="navy")
        K.box(bm, uv, (0.0, -0.94, 1.02), (1.08, 0.24, 0.14), tile="navy")
        # 5 HUGE LOWER FANGS jutting boldly upward!
        for fx, fy, h in [(-0.42, -0.94, 0.34), (-0.22, -1.00, 0.40), (0.0, -1.02, 0.36), (0.22, -1.00, 0.40), (0.42, -0.94, 0.34)]:
            K.crystal_spike(bm, uv, (fx, fy, 0.44), (fx * 0.94, fy - 0.06, 0.44 + h), 0.125, tile="fang")
        # 4 SHARP UPPER FANGS pointing boldly down!
        for fx, fy, h in [(-0.36, -0.96, 0.30), (-0.12, -1.01, 0.34), (0.12, -1.01, 0.34), (0.36, -0.96, 0.30)]:
            K.crystal_spike(bm, uv, (fx, fy, 1.00), (fx * 0.96, fy - 0.05, 1.00 - h), 0.115, tile="fang")

        # 3. FIERCE GLOWING MAGENTA EYES + FURROWED ANGRY BROWS!
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.36, -0.88, 1.15), (0.28, 0.16, 0.18),
                  (0, math.radians(sx * -16), math.radians(sx * -12)),
                  tile="navy", face_tiles={"front": "eye_magenta"}, stretch_faces=("front",))
            # Chunky angry navy brow arch above eye
            K.box(bm, uv, (sx * 0.36, -0.92, 1.26), (0.34, 0.18, 0.11),
                  (0, math.radians(sx * -22), math.radians(sx * -12)), tile="navy")

        # 4. JAGGED VIVID-PURPLE DORSAL CREST SPINES (center row + flanking side fins!)
        for dy, dz, h, tilt in [
            (-0.08, 1.56, 0.42, -24),
            ( 0.22, 1.54, 0.46, -34),
            ( 0.50, 1.44, 0.44, -46),
            ( 0.74, 1.24, 0.40, -58),
            ( 0.90, 0.98, 0.34, -72),
        ]:
            K.tapered(bm, uv, (0.0, dy + 0.08, dz + 0.12), (0.22, 0.26), (0.12, 0.14), h,
                      (math.radians(tilt), 0, 0), tile="purple")
        # Smaller flanking purple back ridge spines
        for sx in (-1, 1):
            for dy, dz, tilt in [(0.14, 1.42, -28), (0.46, 1.32, -42), (0.70, 1.12, -56)]:
                K.tapered(bm, uv, (sx * 0.42, dy, dz + 0.08), (0.16, 0.20), (0.08, 0.10), 0.30,
                          (math.radians(tilt), math.radians(sx * 26), 0), tile="purple")

        # 5. 4 CHUNKY PURPLE STUMPY FEET planted flat on z=0.0!
        for sx in (-1, 1):
            for fy, yaw_d in [(-0.46, -18), (0.48, 22)]:
                K.tapered(bm, uv, (sx * 0.62, fy, 0.18), (0.36, 0.40), (0.32, 0.36), 0.36,
                          (0, 0, math.radians(sx * yaw_d)), tile="purple",
                          face_tiles={"front": "purple_foot", "back": "purple_foot"}, stretch_faces=("front", "back"))

    def build_lantern(bm, uv):
        # Tall Curved Golden-Yellow Antenna Stalk + Glowing 3D Voxel Cyan Lantern Orb!
        pts = [
            Vector((0.0, -0.18, 1.54)),
            Vector((0.0, -0.34, 1.98)),
            Vector((0.0, -0.70, 2.24)),
            Vector((0.0, -1.08, 2.16)),
            Vector((0.0, -1.16, 1.88)),
        ]
        K.tube(bm, uv, pts, [0.16, 0.14, 0.13, 0.12, 0.11], tile="yellow_stalk", extend=0.03)
        # Glowing 3D Pixel Cube-Cluster Lantern Bulb!
        lc = Vector((0.0, -1.18, 1.70))
        K.box(bm, uv, lc, (0.36, 0.36, 0.36), tile="lantern_glow")
        for ox, oy, oz in [(0.16, 0, 0), (-0.16, 0, 0), (0, 0.16, 0), (0, -0.16, 0), (0, 0, 0.16), (0, 0, -0.16)]:
            K.box(bm, uv, lc + Vector((ox, oy, oz)), (0.22, 0.22, 0.22), tile="lantern_glow")

    def make_side_fin(sx):
        def fn(bm, uv):
            # Stepped 3-lobe Bright Sea-Teal Fan Pectoral Fin!
            for idx, (dz, dy, l) in enumerate([(0.12, 0.02, 0.34), (0.0, 0.04, 0.38), (-0.12, 0.02, 0.30)]):
                K.box(bm, uv, (sx * (0.88 + l * 0.35), -0.08 + dy, 0.72 + dz), (l, 0.12, 0.13),
                      (0, math.radians(sx * (12 - idx * 14)), math.radians(sx * -20)), tile="teal_fin")
        return fn

    def build_tail(bm, uv):
        K.tapered(bm, uv, (0.0, 1.04, 0.72), (0.22, 0.24), (0.16, 0.20), 0.22, (math.radians(90), 0, 0), tile="navy")
        # Forked stepped sea-teal caudal tail fin!
        for dz, tilt in [(0.16, -24), (0.0, 0), (-0.16, 24)]:
            K.box(bm, uv, (0.0, 1.24, 0.72 + dz), (0.14, 0.34, 0.15), (math.radians(tilt), 0, 0), tile="teal_fin")

    bones = [
        ("root",    None,   (0.0, 0.0, 0.45), (0.0, 0.0, 1.45)),
        ("lantern", "root", (0.0, -0.18, 1.54), (0.0, -1.18, 1.70)),
        ("finL",    "root", ( 0.86, -0.08, 0.72), ( 1.22, -0.06, 0.72)),
        ("finR",    "root", (-0.86, -0.08, 0.72), (-1.22, -0.06, 0.72)),
        ("tail",    "root", (0.0, 0.94, 0.72), (0.0, 1.40, 0.72)),
    ]
    builders = {
        "root": build_body, "lantern": build_lantern,
        "finL": make_side_fin(1), "finR": make_side_fin(-1), "tail": build_tail,
    }
    assemble_export_render("AbyssAnglerPet", out_dir, tex_dir, bones, builders,
                           lambda: K.make_material("Mat_AbyssAngler", alb_p, emi_p, emit_strength=1.22),
                           cam_cen=(0.0, -0.08, 1.08), cam_dist=5.8, top_dist=6.0)


if __name__ == "__main__":
    build_temple_turtle()
    build_nautilus()
    build_abyss_angler()
    print("BATCH1_BLENDER_OK")
