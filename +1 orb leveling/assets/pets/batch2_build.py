"""
Build, Rig, Export (GLB + .blend) & Render 6 Turnaround Views for Batch 2 Ocean Pets:
  4. CelestialMantaPet
  5. LunarJellyPet
  6. RoyalSeahorsePet
"""
import os
import sys
import math
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(__file__))
from pet_blender_lib import PetMeshKit, assemble_export_render, PETS_ROOT


# ==============================================================================
# 4. CELESTIAL MANTA PET
# ==============================================================================
def build_celestial_manta():
    out_dir = os.path.join(PETS_ROOT, "celestial_manta")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=36.0)
    alb_p = os.path.join(tex_dir, "celestial_manta_albedo.png")
    emi_p = os.path.join(tex_dir, "celestial_manta_emit.png")

    def build_body(bm, uv):
        # 1. Sleek Diamond Manta Torso + Wingspan Base (mapped top-down into wing_top constellation map!)
        # Build true faceted diamond manta body mesh directly in bmesh for razor-sharp gliding silhouette!
        u0, v0, u1, v1 = K.uv_reg["wing_top"]

        def muv(x, y):
            nx = max(0.0, min(1.0, (x / 1.60) * 0.5 + 0.5))
            ny = max(0.0, min(1.0, (y / 1.00) * 0.5 + 0.5))
            return (u0 + (u1 - u0) * nx, v0 + (v1 - v0) * ny)

        # Upper back ridge & wingtips (z=0.30..0.72) + lower ribbed cream belly (z=0.06..0.30)
        # Perimeter vertices around wide diamond manta (10 points around rim)
        rim_pts = [
            ( 0.00, -0.82, 0.34),  # 0 front nose
            ( 0.52, -0.74, 0.36),  # 1 front-left brow
            ( 1.08, -0.44, 0.34),  # 2 mid-left leading edge
            ( 1.56, -0.06, 0.30),  # 3 left wingtip!
            ( 1.04,  0.34, 0.30),  # 4 left trailing wing
            ( 0.44,  0.74, 0.30),  # 5 left rear lobe
            ( 0.00,  0.86, 0.32),  # 6 tail base
            (-0.44,  0.74, 0.30),  # 7 right rear lobe
            (-1.04,  0.34, 0.30),  # 8 right trailing wing
            (-1.56, -0.06, 0.30),  # 9 right wingtip!
            (-1.08, -0.44, 0.34),  # 10 mid-right leading edge
            (-0.52, -0.74, 0.36),  # 11 front-right brow
        ]
        # Inner upper crown ring for plump sculpted back arch
        top_ring = [
            ( 0.00, -0.58, 0.64),
            ( 0.38, -0.48, 0.62),
            ( 0.66, -0.14, 0.56),
            ( 0.44,  0.34, 0.54),
            ( 0.00,  0.56, 0.54),
            (-0.44,  0.34, 0.54),
            (-0.66, -0.14, 0.56),
            (-0.38, -0.48, 0.62),
        ]
        bot_ring = [
            ( 0.00, -0.60, 0.10),
            ( 0.40, -0.48, 0.08),
            ( 0.58, -0.08, 0.06),
            ( 0.36,  0.38, 0.10),
            ( 0.00,  0.58, 0.14),
            (-0.36,  0.38, 0.10),
            (-0.58, -0.08, 0.06),
            (-0.40, -0.48, 0.08),
        ]
        # Build top/bottom faceted diamond shell via polar_dome (upper blue/cyan constellation, lower cream!)
        rings_u = [
            (1.56, 0.86, 0.30, 0.98),
            (1.06, 0.66, 0.44, 0.68),
            (0.58, 0.46, 0.62, 0.38),
            (0.24, 0.22, 0.72, 0.16),
        ]
        K.polar_dome(bm, uv, rings_u, z_top=0.75, z_bot=0.22, tile_top="wing_top", tile_bot="cream", n_seg=12)
        # Plump cream ribbed underbelly resting nicely above z=0.04
        K.tapered(bm, uv, (0.0, -0.04, 0.18), (0.86, 0.92), (1.36, 1.30), 0.24, tile="cream")
        K.tapered(bm, uv, (0.0, -0.04, 0.04), (0.54, 0.62), (0.86, 0.92), 0.08, tile="cream")

        # 2. Raised 3D Golden 4-Point Compass Star Crest right in Center of Back!
        K.box(bm, uv, (0.0, -0.02, 0.76), (0.42, 0.12, 0.09), tile="gold")
        K.box(bm, uv, (0.0, -0.02, 0.76), (0.12, 0.42, 0.09), tile="gold")
        K.octahedron(bm, uv, (0.0, -0.02, 0.78), 0.14, 0.14, 0.08, tile="gold")

        # 3. Cute Front Face: 2 Big Cyan Pixel Eyes + Curved Golden Horned Brow Crest + 2 Cephalic Cream Horns!
        for sx in (-1, 1):
            # Big cute cyan pixel eye on front-lower face!
            K.box(bm, uv, (sx * 0.30, -0.78, 0.32), (0.26, 0.22, 0.26), (0, 0, math.radians(sx * -14)),
                  tile="navy", face_tiles={"front": "eye_front"}, stretch_faces=("front",))
            # Sweeping Golden Horned Brow Crest arching gracefully above each eye!
            brow_pts = [
                Vector((sx * 0.06, -0.78, 0.50)),
                Vector((sx * 0.28, -0.76, 0.54)),
                Vector((sx * 0.52, -0.66, 0.64)),
                Vector((sx * 0.60, -0.48, 0.70)),
            ]
            K.tube(bm, uv, brow_pts, [0.11, 0.12, 0.11, 0.07], tile="gold", extend=0.02)
            # Curved Cream-Navy Cephalic Front Horn curling forward-inward beside eye!
            ch_pts = [
                Vector((sx * 0.56, -0.58, 0.24)),
                Vector((sx * 0.58, -0.82, 0.18)),
                Vector((sx * 0.46, -0.96, 0.14)),
            ]
            K.tube(bm, uv, ch_pts, [0.13, 0.11, 0.08], tile="cream", extend=0.02)

    def build_tail(bm, uv):
        # Long Striped Midnight-Blue & Gold Tail ending in Glowing Cyan V-Forked Fin!
        pts = [
            Vector((0.0, 0.76, 0.30)),
            Vector((0.0, 1.12, 0.30)),
            Vector((0.0, 1.48, 0.34)),
            Vector((0.0, 1.80, 0.40)),
        ]
        for i in range(len(pts) - 1):
            K.seg(bm, uv, pts[i], pts[i + 1], 0.16 - i * 0.025, 0.14 - i * 0.02,
                  0.13 - i * 0.025, 0.12 - i * 0.02, tile="navy")
            # Golden ring stripe on tail!
            mid = pts[i].lerp(pts[i + 1], 0.5)
            K.box(bm, uv, mid, (0.17 - i * 0.02, 0.07, 0.15 - i * 0.02), tile="gold")
        # Glowing Cyan V-Forked Tail Fin!
        for sx in (-1, 1):
            K.seg(bm, uv, (0.0, 1.76, 0.40), (sx * 0.24, 2.02, 0.48), 0.11, 0.08, 0.09, 0.06, tile="cyan_tip")

    bones = [
        ("root", None,   (0.0, 0.0, 0.30), (0.0, -0.60, 0.30)),
        ("tail", "root", (0.0, 0.76, 0.30), (0.0, 1.98, 0.46)),
    ]
    builders = {"root": build_body, "tail": build_tail}
    assemble_export_render("CelestialMantaPet", out_dir, tex_dir, bones, builders,
                           lambda: K.make_material("Mat_CelestialManta", alb_p, emi_p, emit_strength=1.18),
                           cam_cen=(0.0, 0.20, 0.45), cam_dist=6.0, top_dist=6.6)


# ==============================================================================
# 5. LUNAR JELLY PET
# ==============================================================================
def build_lunar_jelly():
    out_dir = os.path.join(PETS_ROOT, "lunar_jelly")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "lunar_jelly_albedo.png")
    emi_p = os.path.join(tex_dir, "lunar_jelly_emit.png")

    def build_bell(bm, uv):
        # 1. Stepped Pagoda-Bell Purple Dome (z=0.76..1.86) mapped with polar bell_top!
        rings = [
            (0.94, 0.90, 0.78, 0.96),
            (0.84, 0.80, 1.18, 0.70),
            (0.60, 0.58, 1.54, 0.44),
            (0.34, 0.32, 1.78, 0.22),
        ]
        K.polar_dome(bm, uv, rings, z_top=1.84, z_bot=0.72, tile_top="bell_top", tile_bot="core_glow", n_seg=8)
        # Top golden finial block on crown!
        K.box(bm, uv, (0.0, 0.0, 1.88), (0.20, 0.20, 0.14), tile="gold")
        # 8 Raised Golden Corner Clasp Pillars around bell skirt rim!
        for k in range(8):
            a = math.radians(k * 45 + 22.5)
            K.box(bm, uv, (math.cos(a) * 0.94, math.sin(a) * 0.90, 0.86), (0.16, 0.16, 0.22), (0, 0, a), tile="gold")
        # Raised 3D Golden Crescent Moon right on Front Bell Face!
        moon_pts = [
            Vector(( 0.08, -0.84, 1.54)),
            Vector((-0.08, -0.88, 1.46)),
            Vector((-0.12, -0.90, 1.32)),
            Vector((-0.06, -0.88, 1.18)),
            Vector(( 0.10, -0.84, 1.14)),
        ]
        K.tube(bm, uv, moon_pts, [0.09, 0.12, 0.13, 0.12, 0.09], tile="gold", extend=0.02)

        # 2. Luminous Lavender-Cyan Under-Core + Cute Big Cyan Pixel Eyes peeking beneath rim!
        K.tapered(bm, uv, (0.0, 0.0, 0.62), (0.86, 0.82), (1.16, 1.12), 0.34, tile="lavender")
        K.box(bm, uv, (0.0, 0.0, 0.44), (0.56, 0.56, 0.22), tile="core_glow")
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.28, -0.60, 0.60), (0.24, 0.18, 0.26), tile="lavender",
                  face_tiles={"front": "eye_front"}, stretch_faces=("front",))

    def make_ribbon(sx):
        def fn(bm, uv):
            # Flowing S-Curved Sea-Cyan Side Ribbon Fin with Golden Tip!
            pts = [
                Vector((sx * 0.66, 0.02, 0.60)),
                Vector((sx * 0.98, 0.06, 0.52)),
                Vector((sx * 1.24, 0.12, 0.60)),
                Vector((sx * 1.48, 0.16, 0.46)),
            ]
            for i in range(len(pts) - 1):
                t = "gold" if i == 2 else "ribbon_fin"
                K.seg(bm, uv, pts[i], pts[i + 1], 0.12, 0.28 - i * 0.04, 0.10, 0.24 - i * 0.04, tile=t)
        return fn

    def build_tentacles(bm, uv):
        # 6 Curled Chunky Lavender Tentacles looping cleanly down to z=0.0!
        for k in range(6):
            a = math.radians(k * 60 + 30)
            dx, dy = math.cos(a), math.sin(a)
            pts = [
                Vector((dx * 0.34, dy * 0.34, 0.52)),
                Vector((dx * 0.48, dy * 0.48, 0.26)),
                Vector((dx * 0.62, dy * 0.62, 0.06)),
                Vector((dx * 0.78, dy * 0.78, 0.16)),
                Vector((dx * 0.72, dy * 0.72, 0.30)),
            ]
            K.tube(bm, uv, pts, [0.18, 0.17, 0.16, 0.14, 0.11], tile="lavender", extend=0.025)

    bones = [
        ("root",      None,   (0.0, 0.0, 0.70), (0.0, 0.0, 1.85)),
        ("ribbonL",   "root", ( 0.66, 0.02, 0.60), ( 1.48, 0.16, 0.46)),
        ("ribbonR",   "root", (-0.66, 0.02, 0.60), (-1.48, 0.16, 0.46)),
        ("tentacles", "root", (0.0, 0.0, 0.52), (0.0, 0.0, 0.04)),
    ]
    builders = {
        "root": build_bell, "ribbonL": make_ribbon(1), "ribbonR": make_ribbon(-1), "tentacles": build_tentacles,
    }
    assemble_export_render("LunarJellyPet", out_dir, tex_dir, bones, builders,
                           lambda: K.make_material("Mat_LunarJelly", alb_p, emi_p, emit_strength=1.20),
                           cam_cen=(0.0, 0.0, 0.96), cam_dist=5.4, top_dist=5.6)


# ==============================================================================
# 6. ROYAL SEAHORSE PET
# ==============================================================================
def build_royal_seahorse():
    out_dir = os.path.join(PETS_ROOT, "royal_seahorse")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "royal_seahorse_albedo.png")
    emi_p = os.path.join(tex_dir, "royal_seahorse_emit.png")

    def build_body(bm, uv):
        # 1. Upright S-Curved Teal & Gold Aztec Seahorse Torso + Curled Spiral Tail resting on z=0.0!
        # Lower curled tail drum (mapped with tail_spiral on left/right sides!)
        K.box(bm, uv, (0.0, 0.06, 0.46), (0.72, 0.88, 0.88), tile="teal_aztec",
              face_tiles={"left": "tail_spiral", "right": "tail_spiral"}, stretch_faces=("left", "right"))
        # Rounded bottom tail curve resting cleanly on z=0.0!
        K.tapered(bm, uv, (0.0, 0.04, 0.08), (0.54, 0.62), (0.70, 0.84), 0.16, tile="gold")
        # Swollen upper chest torso
        K.tapered(bm, uv, (0.0, -0.06, 1.04), (0.72, 0.84), (0.64, 0.72), 0.48, tile="teal_aztec")
        # Curved neck arching forward into head
        K.seg(bm, uv, (0.0, -0.04, 1.24), (0.0, -0.14, 1.56), 0.56, 0.56, 0.54, 0.54, tile="teal_aztec")
        # Warm Ribbed Cream Belly running down front chest & lower tail!
        K.tapered(bm, uv, (0.0, -0.36, 0.82), (0.48, 0.24), (0.56, 0.26), 0.72, (math.radians(-10), 0, 0),
                  tile="cream_belly", stretch_faces=("front",))
        K.tapered(bm, uv, (0.0, -0.32, 0.28), (0.42, 0.22), (0.48, 0.24), 0.42, (math.radians(22), 0, 0),
                  tile="cream_belly", stretch_faces=("front",))

        # 2. Golden Diamond Chest Amulet + Glowing 3D Emerald Gem!
        K.box(bm, uv, (0.0, -0.46, 1.08), (0.42, 0.16, 0.42), (0, math.radians(45), 0), tile="gold")
        K.octahedron(bm, uv, (0.0, -0.54, 1.08), 0.14, 0.10, 0.17, tile="emerald_gem")
        # Side gold collar wings wrapping chest
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.34, -0.26, 1.08), (0.16, 0.36, 0.20), (0, 0, math.radians(sx * -20)), tile="gold")

        # 3. 6 Chunky Crimson-Ruby Faceted Crystal Dorsal Spines along Back Ridge!
        for sy, sz, sz_s in [
            (0.22, 1.88, 0.20), (0.34, 1.62, 0.22), (0.36, 1.32, 0.20),
            (0.42, 0.98, 0.22), (0.48, 0.64, 0.20), (0.44, 0.32, 0.18),
        ]:
            K.octahedron(bm, uv, (0.0, sy + 0.08, sz), sz_s * 0.75, sz_s * 1.15, sz_s * 1.10, tile="ruby_spine")

    def build_head(bm, uv):
        # Chunky Sculpted Seahorse Head + Cute Coral Snout + Big Glossy Eyes + Fluffy Cheek Tufts + Golden Crown!
        K.tapered(bm, uv, (0.0, -0.18, 1.72), (0.64, 0.68), (0.68, 0.72), 0.56, tile="teal_aztec")
        # Cute Coral-Pink Snout with Nostrils!
        K.box(bm, uv, (0.0, -0.62, 1.60), (0.34, 0.32, 0.26), tile="coral",
              face_tiles={"front": "snout_front"}, stretch_faces=("front",))
        # Big Glossy Blue-Cyan Eyes + White/Gold Cheek Fin Tufts!
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.28, -0.46, 1.76), (0.24, 0.24, 0.28), tile="coral",
                  face_tiles={"front": "eye_front", "left" if sx == -1 else "right": "eye_front"},
                  stretch_faces=("front", "left", "right"))
            # Fluffy white/gold cheek tufts
            for idx, (dz, dy, l) in enumerate([(0.06, -0.02, 0.24), (-0.06, 0.02, 0.20)]):
                K.tapered(bm, uv, (sx * (0.38 + l * 0.35), -0.32 + dy, 1.62 + dz), (l, 0.14), (l * 0.7, 0.10), 0.12,
                          (0, math.radians(sx * (-14 + idx * 24)), math.radians(sx * 18)), tile="cheek_white")
        # Royal 3-Tower Golden Crown studded with 3 Glowing Emerald Gems!
        K.box(bm, uv, (0.0, -0.18, 2.02), (0.58, 0.54, 0.14), tile="gold")
        for ox, oy, h in [(0.0, -0.22, 0.24), (-0.22, -0.16, 0.18), (0.22, -0.16, 0.18)]:
            K.box(bm, uv, (ox, oy, 2.08 + h * 0.5), (0.18, 0.16, h), tile="gold")
            K.octahedron(bm, uv, (ox, oy - 0.09, 2.10 + h * 0.45), 0.06, 0.05, 0.07, tile="emerald_gem")

    def make_back_fin(sx):
        def fn(bm, uv):
            # Translucent Aqua-Cyan Faceted Crystal Fan Back Fin (3 rays per wing!)
            for dz, dy, tilt in [(0.18, 0.16, -24), (0.0, 0.22, 0), (-0.18, 0.16, 24)]:
                K.tapered(bm, uv, (sx * 0.34, 0.48 + dy, 0.86 + dz), (0.10, 0.34), (0.06, 0.22), 0.16,
                          (math.radians(tilt), 0, math.radians(sx * 32)), tile="cyan_fin")
        return fn

    bones = [
        ("root", None,   (0.0, 0.0, 0.45), (0.0, 0.0, 1.40)),
        ("head", "root", (0.0, -0.14, 1.48), (0.0, -0.18, 2.15)),
        ("finL", "root", ( 0.24, 0.36, 0.86), ( 0.54, 0.72, 0.86)),
        ("finR", "root", (-0.24, 0.36, 0.86), (-0.54, 0.72, 0.86)),
    ]
    builders = {"root": build_body, "head": build_head, "finL": make_back_fin(1), "finR": make_back_fin(-1)}
    assemble_export_render("RoyalSeahorsePet", out_dir, tex_dir, bones, builders,
                           lambda: K.make_material("Mat_RoyalSeahorse", alb_p, emi_p, emit_strength=1.15),
                           cam_cen=(0.0, -0.04, 1.14), cam_dist=5.4, top_dist=5.4)


if __name__ == "__main__":
    build_celestial_manta()
    build_lunar_jelly()
    build_royal_seahorse()
    print("BATCH2_BLENDER_OK")
