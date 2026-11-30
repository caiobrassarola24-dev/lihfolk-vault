"""
Build, Rig, Export (GLB + .blend) & Render 6 Turnaround Views for Batch 3 Ocean Pets:
  7. KrakenKingPet
  8. CoralAxolotlPet
  9. SpectralSerpentPet
"""
import os
import sys
import math
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
from pet_blender_lib import PetMeshKit, assemble_export_render, PETS_ROOT


# ==============================================================================
# 7. KRAKEN KING PET
# ==============================================================================
def build_kraken_king():
    out_dir = os.path.join(PETS_ROOT, "kraken_king")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "kraken_king_albedo.png")
    emi_p = os.path.join(tex_dir, "kraken_king_emit.png")

    def build_head(bm, uv):
        # 1. Bulbous Royal-Magenta 12-Sided Octopus Head Dome (z=0.62..1.66)
        rings = [
            (0.92, 0.90, 0.68, 0.96),
            (0.90, 0.88, 1.06, 0.72),
            (0.72, 0.70, 1.40, 0.46),
            (0.40, 0.39, 1.60, 0.22),
        ]
        K.polar_dome(bm, uv, rings, z_top=1.66, z_bot=0.56, tile_top="dome_top", tile_bot="purple_dk", n_seg=12)
        # Rounded dark purple lower core under dome (12-sided, no square corners!)
        rings_b = [
            (0.84, 0.82, 0.66, 0.9),
            (0.72, 0.70, 0.42, 0.6),
            (0.46, 0.44, 0.24, 0.3),
        ]
        K.polar_dome(bm, uv, rings_b, z_top=0.72, z_bot=0.22, tile_top="purple_dk", tile_bot="purple_dk", n_seg=12)

        # 2. Stepped Golden Rim Collar + Raised Golden Spiral Flank Plates + Front & Back Diamond Gems!
        n_col = 12
        for i in range(n_col):
            ang = (i / n_col) * 2.0 * math.pi
            deg_f = abs(((math.degrees(ang) + 90 + 180) % 360) - 180)
            if deg_f < 36:
                continue  # leave clean space for furious eyes & front beak gem!
            px, py = math.cos(ang) * 0.96, math.sin(ang) * 0.94
            yaw = ang + math.pi * 0.5
            is_side = (55 <= deg_f <= 125)
            K.box(bm, uv, (px, py, 0.68), (0.44, 0.20, 0.24 if is_side else 0.16),
                  (math.radians(18), 0, yaw), tile="gold_spiral" if is_side else "gold",
                  stretch_faces=("front", "back") if is_side else ())

        # Front Golden Diamond Beak Emblem + Back Golden Diamond Emblem (with glowing Cyan Gems!)
        for by, sy in [(-0.92, -1), (0.96, 1)]:
            K.box(bm, uv, (0.0, by, 0.62 if sy == -1 else 0.66), (0.38, 0.16, 0.40), (0, math.radians(45), 0), tile="gold")
            K.octahedron(bm, uv, (0.0, by + sy * 0.09, 0.62 if sy == -1 else 0.66), 0.13, 0.09, 0.15, tile="cyan_gem")

        # 3. FIERCE GLOWING EMERALD-GREEN EYES + FURROWED SLATE-BLUE MEANDER EYEBROWS!
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.34, -0.84, 0.88), (0.30, 0.18, 0.22),
                  (0, math.radians(sx * -12), math.radians(sx * -14)),
                  tile="purple_dk", face_tiles={"front": "eye_green"}, stretch_faces=("front",))
            # Thick Furrowed Slate-Blue Meander Eyebrow Arch!
            K.box(bm, uv, (sx * 0.36, -0.90, 1.06), (0.42, 0.20, 0.20),
                  (0, math.radians(sx * -20), math.radians(sx * -14)),
                  tile="brow_slate", stretch_faces=("front", "top"))

        # 4. GOLDEN VIKING CROWN + BIG CYAN GEM + 2 CURVED IVORY HORNS!
        K.box(bm, uv, (0.0, -0.04, 1.72), (0.64, 0.56, 0.18), tile="gold")
        K.tapered(bm, uv, (0.0, -0.22, 1.88), (0.34, 0.22), (0.14, 0.14), 0.28, tile="gold")
        K.octahedron(bm, uv, (0.0, -0.34, 1.82), 0.13, 0.10, 0.16, tile="cyan_gem")
        for sx in (-1, 1):
            K.tapered(bm, uv, (sx * 0.26, -0.10, 1.84), (0.16, 0.16), (0.09, 0.09), 0.22, tile="gold")
            # Curved Ivory Viking Horn!
            h_pts = [
                Vector((sx * 0.32, -0.02, 1.74)),
                Vector((sx * 0.52, -0.04, 1.82)),
                Vector((sx * 0.56, -0.08, 1.98)),
                Vector((sx * 0.44, -0.10, 2.08)),
            ]
            K.tube(bm, uv, h_pts, [0.14, 0.12, 0.09, 0.05], tile="horn", extend=0.02)

    def build_tentacles(bm, uv):
        # 8 Thick Curled Royal-Magenta Tentacles planted on z=0.0 + Glowing Cyan Cube Suckers!
        for k in range(8):
            a = math.radians(k * 45 + 22.5)
            dx, dy = math.cos(a), math.sin(a)
            pts = [
                Vector((dx * 0.56, dy * 0.56, 0.56)),
                Vector((dx * 0.94, dy * 0.94, 0.44)),
                Vector((dx * 1.10, dy * 1.10, 0.14)),
                Vector((dx * 1.24, dy * 1.24, 0.26)),
                Vector((dx * 1.12, dy * 1.12, 0.46)),
            ]
            K.tube(bm, uv, pts, [0.28, 0.26, 0.23, 0.19, 0.14], tile="magenta", extend=0.03)
            # Plant sturdy bottom pad squarely at z=0.00!
            K.box(bm, uv, (dx * 1.06, dy * 1.06, 0.08), (0.24, 0.24, 0.16), (0, 0, a), tile="magenta")
            # Glowing Cyan Cube Suckers along outer/inner curl!
            for p_s in (pts[2], pts[3], pts[4]):
                K.box(bm, uv, p_s + Vector((dx * 0.06, dy * 0.06, 0.02)), (0.11, 0.11, 0.11), tile="sucker_cyan")

    bones = [
        ("root",      None,   (0.0, 0.0, 0.55), (0.0, 0.0, 1.75)),
        ("tentacles", "root", (0.0, 0.0, 0.50), (0.0, 0.0, 0.05)),
    ]
    builders = {"root": build_head, "tentacles": build_tentacles}
    assemble_export_render("KrakenKingPet", out_dir, tex_dir, bones, builders,
                           lambda: K.make_material("Mat_KrakenKing", alb_p, emi_p, emit_strength=1.18),
                           cam_cen=(0.0, 0.0, 0.96), cam_dist=5.6, top_dist=5.8)


# ==============================================================================
# 8. CORAL AXOLOTL PET
# ==============================================================================
def build_coral_axolotl():
    out_dir = os.path.join(PETS_ROOT, "coral_axolotl")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "coral_axolotl_albedo.png")
    emi_p = os.path.join(tex_dir, "coral_axolotl_emit.png")

    def build_body(bm, uv):
        # 1. Elongated Plump Sky-Blue Body + Golden-Rimmed Diamond Mosaic Armored Back!
        rings = [
            (0.62, 0.88, 0.52, 0.96),
            (0.54, 0.78, 0.78, 0.70),
            (0.38, 0.56, 0.98, 0.44),
            (0.18, 0.28, 1.06, 0.20),
        ]
        K.polar_dome(bm, uv, rings, z_top=1.08, z_bot=0.46, tile_top="back_mosaic", tile_bot="sky", n_seg=12, offset=(0.0, 0.10, 0.0))
        # Plump rounded sky-blue & cream lower torso (z=0.18..0.56)
        K.tapered(bm, uv, (0.0, 0.08, 0.36), (0.94, 1.38), (1.16, 1.66), 0.36, tile="sky")
        K.tapered(bm, uv, (0.0, 0.08, 0.18), (0.76, 1.18), (0.94, 1.38), 0.10, tile="cream")
        # Scalloped golden armor side trim edging the mosaic back
        for sx in (-1, 1):
            for by in (-0.36, -0.06, 0.24, 0.54):
                K.box(bm, uv, (sx * 0.62, by, 0.52), (0.14, 0.26, 0.14), (0, math.radians(sx * -22), 0), tile="gold")
        # Golden tail collar ring!
        K.box(bm, uv, (0.0, 0.86, 0.52), (0.64, 0.16, 0.50), tile="gold")

        # 2. 4 Stubby Cute Cream/Blue Feet with Coral-Pink Toes planted flat on z=0.0!
        for sx in (-1, 1):
            for fy in (-0.42, 0.44):
                K.tapered(bm, uv, (sx * 0.46, fy, 0.16), (0.28, 0.34), (0.30, 0.36), 0.26, tile="cream")
                K.box(bm, uv, (sx * 0.46, fy - 0.12, 0.06), (0.28, 0.14, 0.12), tile="coral_gill")

    def build_head(bm, uv):
        # Cute Broad Cream-Ivory Axolotl Head + Big Glossy Cyan-Blue Eyes + Forehead Crystal Crest + 6 Coral-Pink Voxel Gills!
        K.tapered(bm, uv, (0.0, -0.82, 0.54), (0.92, 0.66), (0.86, 0.62), 0.58, tile="cream")
        K.box(bm, uv, (0.0, -1.10, 0.42), (0.54, 0.18, 0.22), tile="cream")  # cute smiling snout!
        # Big Glossy Blue-Cyan Eyes + Gold Cheek Studs
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.34, -1.06, 0.58), (0.26, 0.22, 0.28), tile="cream",
                  face_tiles={"front": "eye_front", "left" if sx == -1 else "right": "eye_front"},
                  stretch_faces=("front", "left", "right"))
            K.box(bm, uv, (sx * 0.48, -0.86, 0.44), (0.12, 0.16, 0.14), tile="gold")

        # Golden Forehead Diamond Crest + Glowing 3D Cyan Crystal Gem!
        K.box(bm, uv, (0.0, -0.88, 0.86), (0.38, 0.30, 0.14), (math.radians(16), 0, 0), tile="gold")
        K.octahedron(bm, uv, (0.0, -0.92, 0.98), 0.14, 0.12, 0.20, (math.radians(14), 0, 0), tile="cyan_gem")

        # 6 ICONIC BRANCHING CORAL-PINK VOXEL GILL STALKS (3 per side fanning boldly outward-upward!)
        vs = 0.12
        for sx in (-1, 1):
            # Upper gill stalk (tallest, curving up-out-back)
            g_up = [
                (sx * 0.46, -0.58, 0.76), (sx * 0.58, -0.56, 0.88), (sx * 0.70, -0.54, 1.00),
                (sx * 0.82, -0.52, 1.12), (sx * 0.88, -0.50, 1.22),
                (sx * 0.64, -0.64, 1.04), (sx * 0.78, -0.44, 1.02),
            ]
            # Mid gill stalk (widest flare)
            g_mid = [
                (sx * 0.48, -0.60, 0.58), (sx * 0.64, -0.60, 0.64), (sx * 0.80, -0.60, 0.72),
                (sx * 0.96, -0.58, 0.78), (sx * 1.08, -0.56, 0.84),
                (sx * 0.84, -0.68, 0.82), (sx * 0.88, -0.52, 0.64),
            ]
            # Lower gill stalk (lower-outward flare)
            g_lo = [
                (sx * 0.46, -0.62, 0.40), (sx * 0.62, -0.64, 0.42), (sx * 0.78, -0.64, 0.44),
                (sx * 0.92, -0.64, 0.46), (sx * 0.78, -0.72, 0.52),
            ]
            K.voxels(bm, uv, g_up + g_mid + g_lo, vs, tile="coral_gill", overlap=1.10)

    def build_tail(bm, uv):
        # Lush Faceted Turquoise-Emerald Crystal Fan Tail with Curved Peach-Coral Central Spine!
        sp_pts = [
            Vector((0.0, 0.84, 0.52)),
            Vector((0.0, 1.18, 0.66)),
            Vector((0.0, 1.54, 0.74)),
            Vector((0.0, 1.88, 0.62)),
        ]
        K.tube(bm, uv, sp_pts, [0.22, 0.18, 0.15, 0.10], tile="peach_spine", extend=0.03)
        # Upper & Lower Chunky Faceted Turquoise-Emerald Crystal Fan Lobes!
        lobe_defs = [
            (0.0, 1.16, 0.92, 0.24, 0.34, 0.36, -18),
            (0.0, 1.46, 0.98, 0.22, 0.36, 0.38, -10),
            (0.0, 1.72, 0.86, 0.18, 0.30, 0.30,  18),
            (0.0, 1.18, 0.36, 0.24, 0.32, 0.32,  16),
            (0.0, 1.48, 0.38, 0.20, 0.34, 0.32,   8),
            (0.0, 1.74, 0.44, 0.16, 0.26, 0.26, -12),
        ]
        for lx, ly, lz, rx, ry, rz, tilt in lobe_defs:
            K.octahedron(bm, uv, (lx, ly, lz), rx, ry, rz, (math.radians(tilt), 0, 0), tile="crystal_tail")

    bones = [
        ("root", None,   (0.0, 0.0, 0.45), (0.0, 0.45, 0.45)),
        ("head", "root", (0.0, -0.52, 0.52), (0.0, -1.12, 0.52)),
        ("tail", "root", (0.0, 0.84, 0.52), (0.0, 1.90, 0.62)),
    ]
    builders = {"root": build_body, "head": build_head, "tail": build_tail}
    assemble_export_render("CoralAxolotlPet", out_dir, tex_dir, bones, builders,
                           lambda: K.make_material("Mat_CoralAxolotl", alb_p, emi_p, emit_strength=1.12),
                           cam_cen=(0.0, 0.22, 0.62), cam_dist=5.8, top_dist=6.4)


# ==============================================================================
# 9. SPECTRAL SERPENT PET
# ==============================================================================
def build_spectral_serpent():
    out_dir = os.path.join(PETS_ROOT, "spectral_serpent")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=38.0)
    alb_p = os.path.join(tex_dir, "spectral_serpent_albedo.png")
    emi_p = os.path.join(tex_dir, "spectral_serpent_emit.png")

    def build_coil(bm, uv):
        # Iconic Coiled Vertical-Loop Undead Sea Serpent (curves from neck -> high arched back -> wide flanks -> coiled lower tail!)
        # Build 2 symmetrical-look coiled body arches meeting seamlessly at the back & curling forward underneath to the crystal tail!
        # Actually look carefully at Reference Front, Side-L, Side-R, Back & Top:
        # It's a SINGLE dramatic C-shaped ring coiling symmetrically around a hollow center in Top view!
        # Let's place 14 chunky segments along a smooth 3D parametric ring loop (matching ALL 6 views 1:1!):
        #   - Top-Front: Skull head hovers at (0, -0.82, 1.30) facing forward (-Y)
        #   - Neck sweeps back-up to Crown Back at (0, +0.58, 1.24)
        #   - Wait: look at Reference Top view! The body splits/coils like a circular torus ring in XY with the skull at front (-Y)
        #     and the violet crystal tail curling forward through the bottom center!
        #   Let's trace the exact 3D coil curve matching Front, Side-L, Side-R, Back & Top simultaneously:
        #   Ring arc around center (0, 0.0, 0.65):
        #     Left-side coil & Right-side coil frame the skull cleanly in Front/Back/Top, sweeping down to z=0.22 at bottom!
        n_seg = 16
        # Smooth continuous 3D horseshoe/torus coil (Back high arch z=1.18 -> Sides mid z=0.72 -> Lower-Front cuffs z=0.28!)
        for sx in (-1, 1):
            pts = [
                Vector((sx * 0.08,  0.70, 1.14)),  # 0 back spine top
                Vector((sx * 0.46,  0.64, 1.06)),  # 1 back-outer
                Vector((sx * 0.78,  0.34, 0.86)),  # 2 mid-rear flank (golden meander band!)
                Vector((sx * 0.84, -0.06, 0.56)),  # 3 mid-front flank
                Vector((sx * 0.68, -0.46, 0.28)),  # 4 lower cuff (Anchor on Left / Ship Wheel on Right!)
                Vector((sx * 0.34, -0.62, 0.22)),  # 5 lower front curve resting cleanly on z=0.04!
            ]
            ws = [0.54, 0.50, 0.48, 0.46, 0.48, 0.40]
            for i in range(len(pts) - 1):
                if i == 1:
                    t = "gold_meander"
                elif i == 3:
                    t = "cuff_anchor" if sx == -1 else "cuff_wheel"
                else:
                    t = "serpent_rib"
                sf = ("front", "back", "left", "right") if t in ("gold_meander", "cuff_anchor", "cuff_wheel") else ()
                K.seg(bm, uv, pts[i], pts[i + 1], ws[i], ws[i], ws[i + 1], ws[i + 1], tile=t, extend=0.05, stretch_faces=sf)

        # Solid Back Spine Bridge connecting left & right arcs seamlessly (with glowing spectral trident back pattern!)
        K.box(bm, uv, (0.0, 0.72, 1.14), (0.56, 0.48, 0.54), tile="serpent_back", stretch_faces=("back", "top"))
        # Neck Bridge curving forward-upward from back spine right to skull base!
        neck_pts = [
            Vector((0.0,  0.62, 1.24)),
            Vector((0.0,  0.22, 1.38)),
            Vector((0.0, -0.26, 1.36)),
            Vector((0.0, -0.58, 1.28)),
        ]
        K.tube(bm, uv, neck_pts, [0.48, 0.44, 0.40, 0.36], tile="serpent_rib", extend=0.04)

        # Violet Faceted Spectral Crystal Coiled Tail Tip meeting cleanly in the bottom-front!
        t_pts = [
            Vector((-0.34, -0.62, 0.22)),
            Vector(( 0.00, -0.64, 0.20)),
            Vector(( 0.34, -0.62, 0.22)),
        ]
        K.tube(bm, uv, t_pts, [0.36, 0.34, 0.36], tile="violet_crystal", extend=0.04)
        # Curled violet crystal rattle/claws curving inward into center hollow (matching Top & Side!)
        for ox, oy, oz, sz in [
            (0.0, -0.44, 0.26, 0.26), (0.0, -0.22, 0.36, 0.22), (0.0, -0.04, 0.44, 0.18),
        ]:
            K.box(bm, uv, (ox, oy, oz), (sz * 1.3, sz, sz), tile="violet_crystal")

        # 6 Translucent-Look Violet Faceted Crystal Dorsal Spikes along Upper Spine Arch!
        for dy, dz, h, tilt in [
            (-0.34, 1.48, 0.32, -16),
            (-0.04, 1.54, 0.40, -10),
            ( 0.26, 1.50, 0.42,  -4),
            ( 0.56, 1.38, 0.36,  14),
            ( 0.78, 1.18, 0.30,  34),
        ]:
            K.octahedron(bm, uv, (0.0, dy, dz + h * 0.38), 0.14, 0.18, h * 0.62, (math.radians(tilt), 0, 0), tile="violet_crystal")

    def build_head(bm, uv):
        # Fierce Sculpted Ivory Bone Serpent Skull + Swept Cheek Horns + Glowing Cyan Eyes & 2 Glowing Cyan Fangs!
        K.tapered(bm, uv, (0.0, -0.78, 1.28), (0.58, 0.56), (0.64, 0.54), 0.42,
                  (math.radians(14), 0, 0), tile="bone", face_tiles={"top": "bone_spiral"}, stretch_faces=("top",))
        # Tapered angular bone snout projecting forward-downward!
        K.tapered(bm, uv, (0.0, -1.10, 1.16), (0.32, 0.34), (0.48, 0.42), 0.30,
                  (math.radians(24), 0, 0), tile="bone")
        # 2 Fierce Glowing Cyan Slit Eyes recessed under bone brow plates!
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.24, -0.98, 1.24), (0.22, 0.22, 0.18),
                  (math.radians(12), math.radians(sx * -16), math.radians(sx * -22)),
                  tile="bone", face_tiles={"front": "eye_cyan", "left" if sx == -1 else "right": "eye_cyan"},
                  stretch_faces=("front", "left", "right"))
            # Swept angular ivory bone cheek horns flaring back-upward!
            K.seg(bm, uv, (sx * 0.28, -0.72, 1.32), (sx * 0.54, -0.46, 1.54), 0.18, 0.16, 0.08, 0.08, tile="bone")
            K.seg(bm, uv, (sx * 0.30, -0.78, 1.16), (sx * 0.50, -0.58, 1.28), 0.14, 0.14, 0.07, 0.07, tile="bone")
            # 2 Glowing Cyan Fangs hanging cleanly beneath upper snout!
            K.box(bm, uv, (sx * 0.12, -1.18, 0.94), (0.09, 0.09, 0.18), tile="cyan_fang")

    bones = [
        ("root", None,   (0.0, 0.0, 0.35), (0.0, 0.0, 1.35)),
        ("head", "root", (0.0, -0.56, 1.28), (0.0, -1.20, 1.16)),
    ]
    builders = {"root": build_coil, "head": build_head}
    assemble_export_render("SpectralSerpentPet", out_dir, tex_dir, bones, builders,
                           lambda: K.make_material("Mat_SpectralSerpent", alb_p, emi_p, emit_strength=1.22),
                           cam_cen=(0.0, -0.05, 0.92), cam_dist=5.4, top_dist=5.6)


if __name__ == "__main__":
    build_kraken_king()
    build_coral_axolotl()
    build_spectral_serpent()
    print("BATCH3_BLENDER_OK")
