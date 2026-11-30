"""
1:1 Surgical Polish Pass (R2) for Batch 1 & Batch 2 Pets:
  - TempleTurtlePet: temple shifted rear to reveal center golden sun-star, plump curved flippers, taller visible pink corals
  - NautilusPet: TRUE 12-sided rounded coiled horizontal drum + bold 3-turn golden spiral sides (ZERO square cube!)
  - AbyssAnglerPet: TRUE 12-sided rounded spherical fish body (ZERO square belly corners!) + taller purple dorsal crest
  - CelestialMantaPet: TRUE sharp swept diamond manta wings (ZERO oval!) + flush eyes
  - LunarJellyPet: cyan moon + golden cross cleanly on BACK, clear Front behind 3D golden moon, bigger cute eyes
  - RoyalSeahorsePet: TRUE 10-sided rounded coiled tail + curved S-body/neck + lush larger cyan crystal fan fins!
"""
import os
import sys
import math
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

sys.path.insert(0, os.path.dirname(__file__))
from pet_blender_lib import PetMeshKit, assemble_export_render, PETS_ROOT


# ------------------------------------------------------------------------------
# HELPER: True Rounded Horizontal Drum (along X axis) for Nautilus & Seahorse Tail!
# ------------------------------------------------------------------------------
def add_round_x_drum(K, bm, uv, center, half_w, r_y, r_z, n_seg=12,
                     tile_rim="shell_tapestry", tile_side="shell_spiral",
                     taper_side=0.84, band_tiles=None):
    cx, cy, cz = center
    # Build outer ring + tapered left/right beveled rims + side caps -> plump rounded coil!
    r_l_out, r_r_out, r_l_in, r_r_in = [], [], [], []
    for i in range(n_seg):
        a = (i / n_seg) * 2.0 * math.pi
        dy, dz = math.cos(a) * r_y, math.sin(a) * r_z
        r_l_out.append(bm.verts.new(Vector((cx - half_w * 0.72, cy + dy, cz + dz))))
        r_r_out.append(bm.verts.new(Vector((cx + half_w * 0.72, cy + dy, cz + dz))))
        r_l_in.append(bm.verts.new(Vector((cx - half_w, cy + dy * taper_side, cz + dz * taper_side))))
        r_r_in.append(bm.verts.new(Vector((cx + half_w, cy + dy * taper_side, cz + dz * taper_side))))

    vc_l = bm.verts.new(Vector((cx - half_w * 1.04, cy, cz)))
    vc_r = bm.verts.new(Vector((cx + half_w * 1.04, cy, cz)))

    u0s, v0s, u1s, v1s = K.uv_reg[tile_side]
    cus, cvs = 0.5 * (u0s + u1s), 0.5 * (v0s + v1s)
    rus, rvs = 0.48 * (u1s - u0s), 0.48 * (v1s - v0s)

    for i in range(n_seg):
        j = (i + 1) % n_seg
        t_seg = band_tiles[i % len(band_tiles)] if band_tiles else tile_rim
        # Main outer circumference band
        f_mid = bm.faces.new([r_l_out[i], r_r_out[i], r_r_out[j], r_l_out[j]])
        K.set_uv(f_mid, uv, t_seg, half_w * 1.5, 0.5, stretch=True)
        # Beveled shoulders
        f_bl = bm.faces.new([r_l_in[i], r_l_out[i], r_l_out[j], r_l_in[j]])
        K.set_uv(f_bl, uv, t_seg, 0.3, 0.4, stretch=True)
        f_br = bm.faces.new([r_r_out[i], r_r_in[i], r_r_in[j], r_r_out[j]])
        K.set_uv(f_br, uv, t_seg, 0.3, 0.4, stretch=True)
        # Circular side faces mapped cleanly into tile_side!
        ai = (i / n_seg) * 2.0 * math.pi
        aj = (j / n_seg) * 2.0 * math.pi
        fl = bm.faces.new([r_l_in[j], r_l_in[i], vc_l])
        for loop, uvc in zip(fl.loops, [
            (cus + math.cos(aj) * rus, cvs + math.sin(aj) * rvs),
            (cus + math.cos(ai) * rus, cvs + math.sin(ai) * rvs),
            (cus, cvs),
        ]):
            loop[uv].uv = uvc
        fr = bm.faces.new([r_r_in[i], r_r_in[j], vc_r])
        for loop, uvc in zip(fr.loops, [
            (cus - math.cos(ai) * rus, cvs + math.sin(ai) * rvs),
            (cus - math.cos(aj) * rus, cvs + math.sin(aj) * rvs),
            (cus, cvs),
        ]):
            loop[uv].uv = uvc


# ==============================================================================
# 1. TEMPLE TURTLE PET (R2)
# ==============================================================================
def polish_temple_turtle():
    out_dir = os.path.join(PETS_ROOT, "temple_turtle")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "temple_turtle_albedo.png")
    emi_p = os.path.join(tex_dir, "temple_turtle_emit.png")

    def build_body(bm, uv):
        K.polar_dome(bm, uv, [(0.92, 0.90, 0.46, 0.9), (0.78, 0.76, 0.24, 0.6)], z_top=0.52, z_bot=0.18,
                     tile_top="em_dark", tile_bot="cream", n_seg=12)
        K.tapered(bm, uv, (0.0, 0.0, 0.26), (1.28, 1.24), (1.64, 1.58), 0.22, tile="cream")

    def build_shell(bm, uv):
        rings = [
            (1.06, 1.02, 0.54, 0.96),
            (0.96, 0.92, 0.90, 0.72),
            (0.72, 0.69, 1.22, 0.46),
            (0.38, 0.36, 1.36, 0.22),
        ]
        K.polar_dome(bm, uv, rings, z_top=1.40, z_bot=0.46, tile_top="shell_top", tile_bot="em_dark", n_seg=12)

        for i in range(14):
            ang = (i / 14) * 2.0 * math.pi
            deg_f = abs(((math.degrees(ang) + 90 + 180) % 360) - 180)
            is_front_arch = (deg_f < 28)
            px, py = math.cos(ang) * 1.09, math.sin(ang) * 1.05
            pz = 0.72 if is_front_arch else 0.54
            K.box(bm, uv, (px, py, pz), (0.50, 0.20, 0.18), (math.radians(14), 0, ang + math.pi * 0.5), tile="gold")
        for bx, by, bz, rz in [(-1.14, 0.0, 0.54, 90), (1.14, 0.0, 0.54, -90), (0.0, 1.10, 0.54, 180)]:
            K.box(bm, uv, (bx, by, bz), (0.34, 0.16, 0.30), (0, 0, math.radians(rz)),
                  tile="gold", face_tiles={"front": "gold_buckle", "back": "gold_buckle"}, stretch_faces=("front", "back"))

        # Temple Arch shifted cleanly to REAR-TOP (y=+0.48) so center golden sun-star shines 100% CLEAR!
        ty = 0.46
        K.box(bm, uv, (0.0, ty, 1.30), (0.88, 0.52, 0.16), tile="moss_gold")
        K.box(bm, uv, (0.0, ty, 1.40), (0.72, 0.40, 0.10), tile="gold")
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.22, ty, 1.66), (0.14, 0.15, 0.44), tile="gold")
            K.box(bm, uv, (sx * 0.22, ty, 1.46), (0.18, 0.19, 0.08), tile="moss_gold")
            h_fl = 0.24 if sx == -1 else 0.18
            K.box(bm, uv, (sx * 0.45, ty + 0.02, 1.38 + h_fl * 0.5), (0.12, 0.12, h_fl), tile="gold")
            K.box(bm, uv, (sx * 0.45, ty + 0.02, 1.39 + h_fl), (0.16, 0.16, 0.06), tile="moss_gold")
        K.box(bm, uv, (0.0, ty, 1.90), (0.64, 0.22, 0.12), tile="gold")
        K.box(bm, uv, (0.0, ty, 2.00), (0.44, 0.20, 0.10), tile="gold")
        K.box(bm, uv, (0.0, ty, 2.09), (0.24, 0.18, 0.08), tile="gold")
        K.octahedron(bm, uv, (0.0, ty - 0.11, 1.98), 0.09, 0.07, 0.11, tile="cyan_gem")
        K.octahedron(bm, uv, (0.0, ty + 0.11, 1.98), 0.09, 0.07, 0.11, tile="cyan_gem")
        K.octahedron(bm, uv, (0.0, ty, 2.18), 0.08, 0.08, 0.09, tile="cyan_gem")

        # 3 Plump Prominent Pink Coral Tubes on Right-Rear Shell Slope (clearly visible in Front, Side, Back & Top!)
        for cx, cy, cz, rx, ry, h in [
            (0.64, 0.34, 1.24, -14, 34, 0.28),
            (0.82, 0.22, 1.12, -8,  46, 0.26),
            (0.80, 0.46, 1.06, -24, 44, 0.26),
        ]:
            K.tapered(bm, uv, (cx, cy, cz), (0.21, 0.21), (0.25, 0.25), h,
                      (math.radians(rx), math.radians(ry), 0), tile="pink_coral")
            K.box(bm, uv, (cx + 0.05, cy + 0.02, cz + h * 0.42), (0.11, 0.11, 0.06),
                  (math.radians(rx), math.radians(ry), 0), tile="em_dark")

    def build_head(bm, uv):
        K.box(bm, uv, (0.0, -0.84, 0.46), (0.48, 0.36, 0.36), tile="mint")
        K.box(bm, uv, (0.0, -1.10, 0.46), (0.64, 0.50, 0.48), tile="mint")
        K.box(bm, uv, (0.0, -1.10, 0.22), (0.56, 0.46, 0.12), tile="cream")
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.24, -1.27, 0.48), (0.22, 0.20, 0.26), tile="mint",
                  face_tiles={"front": "eye_front", "left" if sx == -1 else "right": "eye_front"},
                  stretch_faces=("front", "left", "right"))
        K.tapered(bm, uv, (0.0, -1.36, 0.35), (0.20, 0.14), (0.12, 0.10), 0.16, (math.radians(65), 0, 0), tile="gold")

    def make_flipper(sx, is_front):
        def fn(bm, uv):
            if is_front:
                yaw = math.radians(sx * -44)
                K.seg(bm, uv, (sx * 0.60, -0.54, 0.26), (sx * 0.90, -0.76, 0.16), 0.38, 0.26, 0.48, 0.24, tile="mint")
                # Plump rounded flipper paddle with cream edge integrated smoothly underneath!
                K.tapered(bm, uv, (sx * 1.00, -0.86, 0.17), (0.56, 0.68), (0.48, 0.60), 0.16,
                          (math.radians(8), math.radians(sx * -10), yaw),
                          tile="mint", face_tiles={"top": "flipper_rune"}, stretch_faces=("top",))
                K.tapered(bm, uv, (sx * 1.06, -0.92, 0.06), (0.58, 0.68), (0.54, 0.64), 0.12,
                          (0, 0, yaw), tile="cream")
            else:
                yaw = math.radians(sx * 48)
                K.seg(bm, uv, (sx * 0.58, 0.56, 0.24), (sx * 0.92, 0.78, 0.14), 0.30, 0.24, 0.36, 0.20, tile="mint")
                K.tapered(bm, uv, (sx * 0.98, 0.84, 0.07), (0.36, 0.30), (0.32, 0.26), 0.14, (0, 0, yaw), tile="cream")
        return fn

    bones = [
        ("root", None, (0, 0, 0.25), (0, 0, 0.55)),
        ("shell", "root", (0, 0, 0.55), (0, 0, 1.50)),
        ("head", "root", (0, -0.75, 0.46), (0, -1.35, 0.46)),
        ("flipFL", "root", (0.60, -0.54, 0.26), (1.16, -0.96, 0.06)),
        ("flipFR", "root", (-0.60, -0.54, 0.26), (-1.16, -0.96, 0.06)),
        ("flipBL", "root", (0.58, 0.56, 0.24), (1.00, 0.84, 0.07)),
        ("flipBR", "root", (-0.58, 0.56, 0.24), (-1.00, 0.84, 0.07)),
    ]
    builders = {
        "root": build_body, "shell": build_shell, "head": build_head,
        "flipFL": make_flipper(1, True), "flipFR": make_flipper(-1, True),
        "flipBL": make_flipper(1, False), "flipBR": make_flipper(-1, False),
    }
    assemble_export_render("TempleTurtlePet", out_dir, tex_dir, bones, builders,
                           lambda: K.make_material("Mat_TempleTurtle", alb_p, emi_p),
                           cam_cen=(0.0, -0.05, 0.95), cam_dist=5.8, top_dist=6.2, suffix="r2")


# ==============================================================================
# 2. NAUTILUS PET (R2 — TRUE ROUNDED COILED DRUM SHELL + BOLD 3-TURN SPIRAL!)
# ==============================================================================
def polish_nautilus():
    out_dir = os.path.join(PETS_ROOT, "nautilus")
    tex_dir = os.path.join(out_dir, "textures")
    alb_p = os.path.join(tex_dir, "nautilus_albedo.png")
    emi_p = os.path.join(tex_dir, "nautilus_emit.png")

    K = PetMeshKit(tex_dir, px_per_unit=40.0)

    def build_shell(bm, uv):
        # 1. TRUE 12-SIDED ROUNDED HORIZONTAL NAUTILUS DRUM (ZERO square box corners!)
        add_round_x_drum(
            K, bm, uv, center=(0.0, 0.08, 0.88), half_w=0.72, r_y=0.90, r_z=0.86, n_seg=12,
            tile_rim="shell_tapestry", tile_side="shell_spiral", taper_side=0.82,
            band_tiles=["shell_tapestry", "gold", "shell_tapestry", "gold", "shell_tapestry", "cream"]
        )
        # Curved front overhanging hood visor shading the mint face!
        K.tapered(bm, uv, (0.0, -0.78, 0.76), (1.28, 0.36), (1.16, 0.30), 0.22, (math.radians(-22), 0, 0), tile="gold")
        K.tapered(bm, uv, (0.0, -0.82, 0.64), (1.20, 0.28), (1.24, 0.32), 0.12, (math.radians(-14), 0, 0), tile="cream")

        # 2. 3 Stepped Cream-Gold Dorsal Crest Blocks along curved top spine!
        for dy, dz, sz, tilt in [(-0.34, 1.72, 0.24, 18), (0.06, 1.82, 0.28, 0), (0.44, 1.72, 0.24, -18)]:
            K.box(bm, uv, (0.0, dy, dz), (sz, sz, sz * 1.05), (math.radians(tilt), 0, 0), tile="dorsal_block",
                  stretch_faces=("front", "back", "left", "right", "top"))

        # 3. 3D Sculpted Stepped Spiral Ring + Glowing EMERALD SQUARE GEMS on Both Sides!
        for sx in (-1, 1):
            for k in range(10):
                t = k / 9.0
                a = math.radians(k * 42)
                rr = 0.54 - t * 0.30
                K.box(bm, uv, (sx * (0.72 + t * 0.09), 0.08 + math.cos(a) * rr, 0.88 + math.sin(a) * rr),
                      (0.12, 0.20, 0.20), (a, 0, 0), tile="cream" if k % 2 == 0 else "gold")
            K.box(bm, uv, (sx * 0.82, 0.08, 0.88), (0.12, 0.34, 0.34), tile="gold")
            K.box(bm, uv, (sx * 0.88, 0.08, 0.88), (0.12, 0.22, 0.22), tile="emerald_gem",
                  stretch_faces=("left", "right", "front", "back", "top", "bottom"))

    def build_head(bm, uv):
        K.box(bm, uv, (0.0, -0.68, 0.44), (0.70, 0.50, 0.42), tile="mint")
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.20, -0.92, 0.46), (0.22, 0.14, 0.24), tile="mint",
                  face_tiles={"front": "eye_front"}, stretch_faces=("front",))
        for tx in (-0.24, -0.08, 0.08, 0.24):
            K.seg(bm, uv, (tx, -0.82, 0.32), (tx, -0.88, 0.16), 0.12, 0.14, 0.11, 0.12, tile="mint")
            K.seg(bm, uv, (tx, -0.88, 0.16), (tx, -0.84, 0.02), 0.11, 0.12, 0.09, 0.10, tile="mint")

    def make_fin(sx):
        def fn(bm, uv):
            K.tapered(bm, uv, (sx * 0.84, -0.58, 0.24), (0.50, 0.42), (0.34, 0.32), 0.11,
                      (math.radians(12), math.radians(sx * -26), math.radians(sx * -22)),
                      tile="gold", face_tiles={"top": "side_fin", "bottom": "side_fin"}, stretch_faces=("top", "bottom"))
        return fn

    bones = [
        ("root", None, (0, 0, 0.45), (0, 0, 1.35)),
        ("head", "root", (0, -0.50, 0.44), (0, -0.95, 0.44)),
        ("finL", "root", (0.65, -0.56, 0.30), (1.12, -0.60, 0.20)),
        ("finR", "root", (-0.65, -0.56, 0.30), (-1.12, -0.60, 0.20)),
    ]
    builders = {"root": build_shell, "head": build_head, "finL": make_fin(1), "finR": make_fin(-1)}
    assemble_export_render("NautilusPet", out_dir, tex_dir, bones, builders,
                           lambda: K.make_material("Mat_Nautilus", alb_p, emi_p),
                           cam_cen=(0.0, 0.0, 0.92), cam_dist=5.4, top_dist=5.6, suffix="r2")


# ==============================================================================
# 3. ABYSS ANGLER PET (R2 — SEAMLESS 12-SIDED ROUND SPHERE BODY!)
# ==============================================================================
def polish_abyss_angler():
    out_dir = os.path.join(PETS_ROOT, "abyss_angler")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "abyss_angler_albedo.png")
    emi_p = os.path.join(tex_dir, "abyss_angler_emit.png")

    def build_body(bm, uv):
        # 1. TRUE SEAMLESS 12-SIDED ROUND FACETED SPHERE BODY (ZERO square belly corners!)
        rings_u = [
            (0.94, 0.98, 0.86, 0.96),
            (0.86, 0.90, 1.22, 0.70),
            (0.62, 0.66, 1.48, 0.44),
            (0.32, 0.34, 1.60, 0.20),
        ]
        K.polar_dome(bm, uv, rings_u, z_top=1.64, z_bot=0.80, tile_top="body_bio", tile_bot="navy", n_seg=12)
        # Matching 12-sided rounded lower hemisphere (z=0.22..0.88)!
        rings_l = [
            (0.94, 0.98, 0.88, 0.96),
            (0.82, 0.86, 0.56, 0.72),
            (0.58, 0.62, 0.32, 0.44),
        ]
        K.polar_dome(bm, uv, rings_l, z_top=0.92, z_bot=0.24, tile_top="navy", tile_bot="navy", n_seg=12)

        # 2. HUGE CURVED GAPING MOUTH + 9 BIG CHUNKY CREAM FANGS + MAGENTA THROAT!
        K.box(bm, uv, (0.0, -0.82, 0.72), (0.98, 0.34, 0.56), tile="throat")
        K.box(bm, uv, (0.0, -0.92, 0.42), (1.02, 0.22, 0.14), tile="navy")
        K.box(bm, uv, (0.0, -0.92, 1.02), (1.02, 0.22, 0.14), tile="navy")
        for fx, fy, h in [(-0.42, -0.90, 0.34), (-0.22, -0.98, 0.42), (0.0, -1.00, 0.38), (0.22, -0.98, 0.42), (0.42, -0.90, 0.34)]:
            K.crystal_spike(bm, uv, (fx, fy, 0.44), (fx * 0.94, fy - 0.06, 0.44 + h), 0.135, tile="fang")
        for fx, fy, h in [(-0.36, -0.93, 0.30), (-0.12, -0.99, 0.34), (0.12, -0.99, 0.34), (0.36, -0.93, 0.30)]:
            K.crystal_spike(bm, uv, (fx, fy, 1.00), (fx * 0.96, fy - 0.05, 1.00 - h), 0.125, tile="fang")

        # 3. FIERCE GLOWING MAGENTA EYES + ANGRY BROWS!
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.36, -0.88, 1.15), (0.28, 0.16, 0.18),
                  (0, math.radians(sx * -16), math.radians(sx * -12)),
                  tile="navy", face_tiles={"front": "eye_magenta"}, stretch_faces=("front",))
            K.box(bm, uv, (sx * 0.36, -0.92, 1.26), (0.34, 0.18, 0.11),
                  (0, math.radians(sx * -22), math.radians(sx * -12)), tile="navy")

        # 4. TALLER BOLD JAGGED PURPLE DORSAL CREST SPINES!
        for dy, dz, h, tilt in [
            (-0.08, 1.56, 0.50, -22),
            ( 0.22, 1.54, 0.56, -34),
            ( 0.50, 1.44, 0.52, -46),
            ( 0.74, 1.24, 0.46, -58),
            ( 0.90, 0.98, 0.38, -72),
        ]:
            K.tapered(bm, uv, (0.0, dy + 0.08, dz + 0.15), (0.24, 0.28), (0.12, 0.14), h,
                      (math.radians(tilt), 0, 0), tile="purple")
        for sx in (-1, 1):
            for dy, dz, tilt in [(0.14, 1.42, -28), (0.46, 1.32, -42), (0.70, 1.12, -56)]:
                K.tapered(bm, uv, (sx * 0.42, dy, dz + 0.10), (0.18, 0.22), (0.09, 0.11), 0.36,
                          (math.radians(tilt), math.radians(sx * 26), 0), tile="purple")

        # 5. 4 CHUNKY PURPLE STUMPY FEET planted flat on z=0.0!
        for sx in (-1, 1):
            for fy, yaw_d in [(-0.44, -22), (0.46, 24)]:
                K.tapered(bm, uv, (sx * 0.62, fy, 0.18), (0.38, 0.40), (0.32, 0.36), 0.36,
                          (0, 0, math.radians(sx * yaw_d)), tile="purple",
                          face_tiles={"front": "purple_foot", "back": "purple_foot"}, stretch_faces=("front", "back"))

    def build_lantern(bm, uv):
        pts = [
            Vector((0.0, -0.18, 1.54)),
            Vector((0.0, -0.34, 1.98)),
            Vector((0.0, -0.70, 2.24)),
            Vector((0.0, -1.08, 2.16)),
            Vector((0.0, -1.16, 1.88)),
        ]
        K.tube(bm, uv, pts, [0.16, 0.14, 0.13, 0.12, 0.11], tile="yellow_stalk", extend=0.03)
        lc = Vector((0.0, -1.18, 1.70))
        K.box(bm, uv, lc, (0.36, 0.36, 0.36), tile="lantern_glow")
        for ox, oy, oz in [(0.16, 0, 0), (-0.16, 0, 0), (0, 0.16, 0), (0, -0.16, 0), (0, 0, 0.16), (0, 0, -0.16)]:
            K.box(bm, uv, lc + Vector((ox, oy, oz)), (0.22, 0.22, 0.22), tile="lantern_glow")

    def make_side_fin(sx):
        def fn(bm, uv):
            for idx, (dz, dy, l) in enumerate([(0.12, 0.02, 0.36), (0.0, 0.04, 0.40), (-0.12, 0.02, 0.32)]):
                K.box(bm, uv, (sx * (0.88 + l * 0.35), -0.08 + dy, 0.72 + dz), (l, 0.12, 0.13),
                      (0, math.radians(sx * (12 - idx * 14)), math.radians(sx * -20)), tile="teal_fin")
        return fn

    def build_tail(bm, uv):
        K.tapered(bm, uv, (0.0, 1.04, 0.72), (0.22, 0.24), (0.16, 0.20), 0.22, (math.radians(90), 0, 0), tile="navy")
        for dz, tilt in [(0.16, -24), (0.0, 0), (-0.16, 24)]:
            K.box(bm, uv, (0.0, 1.24, 0.72 + dz), (0.14, 0.36, 0.15), (math.radians(tilt), 0, 0), tile="teal_fin")

    bones = [
        ("root", None, (0, 0, 0.45), (0, 0, 1.45)),
        ("lantern", "root", (0, -0.18, 1.54), (0, -1.18, 1.70)),
        ("finL", "root", (0.86, -0.08, 0.72), (1.22, -0.06, 0.72)),
        ("finR", "root", (-0.86, -0.08, 0.72), (-1.22, -0.06, 0.72)),
        ("tail", "root", (0, 0.94, 0.72), (0, 1.40, 0.72)),
    ]
    builders = {
        "root": build_body, "lantern": build_lantern,
        "finL": make_side_fin(1), "finR": make_side_fin(-1), "tail": build_tail,
    }
    assemble_export_render("AbyssAnglerPet", out_dir, tex_dir, bones, builders,
                           lambda: K.make_material("Mat_AbyssAngler", alb_p, emi_p, emit_strength=1.22),
                           cam_cen=(0.0, -0.08, 1.08), cam_dist=5.8, top_dist=6.0, suffix="r2")


# ==============================================================================
# 4. CELESTIAL MANTA PET (R2 — SHARP SWEPT DIAMOND MANTA WINGS!)
# ==============================================================================
def polish_celestial_manta():
    out_dir = os.path.join(PETS_ROOT, "celestial_manta")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=36.0)
    alb_p = os.path.join(tex_dir, "celestial_manta_albedo.png")
    emi_p = os.path.join(tex_dir, "celestial_manta_emit.png")

    def build_body(bm, uv):
        # True Sharp Swept Diamond Manta Wing Mesh (pointed left/right wingtips + swept trailing edge!)
        u0, v0, u1, v1 = K.uv_reg["wing_top"]
        def muv(x, y):
            nx = max(0.0, min(1.0, (x / 1.66) * 0.5 + 0.5))
            ny = max(0.0, min(1.0, (y / 0.98) * 0.5 + 0.5))
            return (u0 + (u1 - u0) * nx, v0 + (v1 - v0) * ny)

        rim_pts = [
            ( 0.00, -0.86, 0.34),  # 0 nose
            ( 0.52, -0.76, 0.36),  # 1 front-left brow
            ( 1.08, -0.38, 0.34),  # 2 mid-left leading edge
            ( 1.64, -0.02, 0.30),  # 3 sharp left wingtip!
            ( 1.04,  0.34, 0.28),  # 4 left trailing edge
            ( 0.44,  0.76, 0.30),  # 5 left rear lobe
            ( 0.00,  0.90, 0.32),  # 6 tail base
            (-0.44,  0.76, 0.30),  # 7 right rear lobe
            (-1.04,  0.34, 0.28),  # 8 right trailing edge
            (-1.64, -0.02, 0.30),  # 9 sharp right wingtip!
            (-1.08, -0.38, 0.34),  # 10 mid-right leading edge
            (-0.52, -0.76, 0.36),  # 11 front-right brow
        ]
        # 2 inner upper contour rings + apex
        vs_r = [bm.verts.new(Vector(p)) for p in rim_pts]
        vs_m = [bm.verts.new(Vector((x * 0.56, y * 0.58, 0.58))) for x, y, _ in rim_pts]
        vs_b = [bm.verts.new(Vector((x * 0.42, y * 0.54, 0.08))) for x, y, _ in rim_pts]
        v_top = bm.verts.new(Vector((0.0, -0.04, 0.72)))
        v_bot = bm.verts.new(Vector((0.0, -0.04, 0.02)))
        n = len(rim_pts)
        for i in range(n):
            j = (i + 1) % n
            f1 = bm.faces.new([vs_r[i], vs_r[j], vs_m[j], vs_m[i]])
            for loop in f1.loops: loop[uv].uv = muv(loop.vert.co.x, loop.vert.co.y)
            f2 = bm.faces.new([vs_m[i], vs_m[j], v_top])
            for loop in f2.loops: loop[uv].uv = muv(loop.vert.co.x, loop.vert.co.y)
            fb1 = bm.faces.new([vs_r[j], vs_r[i], vs_b[i], vs_b[j]])
            K.set_uv(fb1, uv, "cream", 0.5, 0.5)
            fb2 = bm.faces.new([vs_b[j], vs_b[i], v_bot])
            K.set_uv(fb2, uv, "cream", 0.5, 0.5)

        # Raised 3D Golden 4-Point Compass Star Crest right on Center Back!
        K.box(bm, uv, (0.0, -0.04, 0.74), (0.44, 0.13, 0.09), tile="gold")
        K.box(bm, uv, (0.0, -0.04, 0.74), (0.13, 0.44, 0.09), tile="gold")
        K.octahedron(bm, uv, (0.0, -0.04, 0.76), 0.15, 0.15, 0.08, tile="gold")

        # Cute Front Face: 2 Big Flush Cyan Eyes + Golden Horned Brow Crest + Curved Cephalic Horns!
        K.box(bm, uv, (0.0, -0.78, 0.24), (0.64, 0.24, 0.22), tile="cream")
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.28, -0.82, 0.36), (0.26, 0.22, 0.26), (0, 0, math.radians(sx * -14)),
                  tile="navy", face_tiles={"front": "eye_front"}, stretch_faces=("front",))
            brow_pts = [
                Vector((sx * 0.06, -0.80, 0.52)),
                Vector((sx * 0.28, -0.78, 0.56)),
                Vector((sx * 0.52, -0.66, 0.66)),
                Vector((sx * 0.60, -0.46, 0.72)),
            ]
            K.tube(bm, uv, brow_pts, [0.11, 0.12, 0.11, 0.07], tile="gold", extend=0.02)
            ch_pts = [
                Vector((sx * 0.54, -0.62, 0.24)),
                Vector((sx * 0.56, -0.86, 0.18)),
                Vector((sx * 0.44, -0.98, 0.14)),
            ]
            K.tube(bm, uv, ch_pts, [0.13, 0.11, 0.08], tile="cream", extend=0.02)

    def build_tail(bm, uv):
        pts = [Vector((0, 0.80, 0.30)), Vector((0, 1.18, 0.30)), Vector((0, 1.54, 0.34)), Vector((0, 1.86, 0.40))]
        for i in range(len(pts) - 1):
            K.seg(bm, uv, pts[i], pts[i + 1], 0.16 - i * 0.025, 0.14 - i * 0.02,
                  0.13 - i * 0.025, 0.12 - i * 0.02, tile="navy")
            mid = pts[i].lerp(pts[i + 1], 0.5)
            K.box(bm, uv, mid, (0.17 - i * 0.02, 0.07, 0.15 - i * 0.02), tile="gold")
        for sx in (-1, 1):
            K.seg(bm, uv, (0.0, 1.82, 0.40), (sx * 0.24, 2.08, 0.48), 0.11, 0.08, 0.09, 0.06, tile="cyan_tip")

    bones = [("root", None, (0, 0, 0.30), (0, -0.60, 0.30)), ("tail", "root", (0, 0.80, 0.30), (0, 2.04, 0.46))]
    assemble_export_render("CelestialMantaPet", out_dir, tex_dir, bones, {"root": build_body, "tail": build_tail},
                           lambda: K.make_material("Mat_CelestialManta", alb_p, emi_p, emit_strength=1.18),
                           cam_cen=(0.0, 0.18, 0.44), cam_dist=6.0, top_dist=6.6, suffix="r2")


# ==============================================================================
# 5. LUNAR JELLY PET (R2 — CYAN MOON ON BACK, CLEAN FRONT + BIGGER EYES!)
# ==============================================================================
def polish_lunar_jelly():
    out_dir = os.path.join(PETS_ROOT, "lunar_jelly")
    tex_dir = os.path.join(out_dir, "textures")
    alb_p = os.path.join(tex_dir, "lunar_jelly_albedo.png")
    emi_p = os.path.join(tex_dir, "lunar_jelly_emit.png")

    K = PetMeshKit(tex_dir, px_per_unit=40.0)

    def build_bell(bm, uv):
        rings = [
            (0.94, 0.90, 0.78, 0.96),
            (0.84, 0.80, 1.18, 0.70),
            (0.60, 0.58, 1.54, 0.44),
            (0.34, 0.32, 1.78, 0.22),
        ]
        K.polar_dome(bm, uv, rings, z_top=1.84, z_bot=0.72, tile_top="bell_top", tile_bot="core_glow", n_seg=8)
        K.box(bm, uv, (0.0, 0.0, 1.88), (0.20, 0.20, 0.14), tile="gold")
        for k in range(8):
            a = math.radians(k * 45 + 22.5)
            K.box(bm, uv, (math.cos(a) * 0.94, math.sin(a) * 0.90, 0.86), (0.16, 0.16, 0.22), (0, 0, a), tile="gold")
        moon_pts = [
            Vector(( 0.08, -0.84, 1.54)),
            Vector((-0.08, -0.88, 1.46)),
            Vector((-0.12, -0.90, 1.32)),
            Vector((-0.06, -0.88, 1.18)),
            Vector(( 0.10, -0.84, 1.14)),
        ]
        K.tube(bm, uv, moon_pts, [0.09, 0.12, 0.13, 0.12, 0.09], tile="gold", extend=0.02)

        K.tapered(bm, uv, (0.0, 0.0, 0.62), (0.86, 0.82), (1.16, 1.12), 0.34, tile="lavender")
        K.box(bm, uv, (0.0, 0.0, 0.44), (0.56, 0.56, 0.22), tile="core_glow")
        # Bigger adorable cyan pixel eyes peeking boldly forward under bell rim!
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.30, -0.68, 0.62), (0.28, 0.20, 0.28), tile="lavender",
                  face_tiles={"front": "eye_front"}, stretch_faces=("front",))

    def make_ribbon(sx):
        def fn(bm, uv):
            pts = [
                Vector((sx * 0.66, 0.02, 0.60)), Vector((sx * 0.98, 0.06, 0.52)),
                Vector((sx * 1.24, 0.12, 0.60)), Vector((sx * 1.48, 0.16, 0.46)),
            ]
            for i in range(len(pts) - 1):
                K.seg(bm, uv, pts[i], pts[i + 1], 0.12, 0.28 - i * 0.04, 0.10, 0.24 - i * 0.04,
                      tile="gold" if i == 2 else "ribbon_fin")
        return fn

    def build_tentacles(bm, uv):
        for k in range(6):
            a = math.radians(k * 60 + 30)
            dx, dy = math.cos(a), math.sin(a)
            pts = [
                Vector((dx * 0.34, dy * 0.34, 0.52)), Vector((dx * 0.48, dy * 0.48, 0.26)),
                Vector((dx * 0.62, dy * 0.62, 0.06)), Vector((dx * 0.78, dy * 0.78, 0.16)),
                Vector((dx * 0.72, dy * 0.72, 0.30)),
            ]
            K.tube(bm, uv, pts, [0.18, 0.17, 0.16, 0.14, 0.11], tile="lavender", extend=0.025)

    bones = [
        ("root", None, (0, 0, 0.70), (0, 0, 1.85)),
        ("ribbonL", "root", (0.66, 0.02, 0.60), (1.48, 0.16, 0.46)),
        ("ribbonR", "root", (-0.66, 0.02, 0.60), (-1.48, 0.16, 0.46)),
        ("tentacles", "root", (0, 0, 0.52), (0, 0, 0.04)),
    ]
    builders = {"root": build_bell, "ribbonL": make_ribbon(1), "ribbonR": make_ribbon(-1), "tentacles": build_tentacles}
    assemble_export_render("LunarJellyPet", out_dir, tex_dir, bones, builders,
                           lambda: K.make_material("Mat_LunarJelly", alb_p, emi_p, emit_strength=1.20),
                           cam_cen=(0.0, 0.0, 0.96), cam_dist=5.4, top_dist=5.6, suffix="r2")


# ==============================================================================
# 6. ROYAL SEAHORSE PET (R2 — TRUE ROUNDED COILED TAIL DRUM & CURVED S-BODY!)
# ==============================================================================
def polish_royal_seahorse():
    out_dir = os.path.join(PETS_ROOT, "royal_seahorse")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "royal_seahorse_albedo.png")
    emi_p = os.path.join(tex_dir, "royal_seahorse_emit.png")

    def build_body(bm, uv):
        # 1. TRUE 10-SIDED ROUNDED COILED TAIL DRUM (resting cleanly on z=0.0 — ZERO square box!)
        add_round_x_drum(
            K, bm, uv, center=(0.0, 0.04, 0.48), half_w=0.38, r_y=0.48, r_z=0.48, n_seg=10,
            tile_rim="teal_aztec", tile_side="tail_spiral", taper_side=0.80,
            band_tiles=["teal_aztec", "gold", "teal_aztec", "cream_belly", "cream_belly"]
        )
        # Curved S-Torso arching smoothly forward into chest then curving up to neck!
        K.seg(bm, uv, (0.0, 0.06, 0.72), (0.0, -0.06, 1.12), 0.66, 0.74, 0.62, 0.68, tile="teal_aztec")
        K.seg(bm, uv, (0.0, -0.06, 1.12), (0.0, 0.02, 1.50), 0.56, 0.60, 0.52, 0.54, tile="teal_aztec")
        # Curved Ribbed Cream Belly hugging front chest & curving down under the rounded tail!
        K.seg(bm, uv, (0.0, -0.34, 1.12), (0.0, -0.44, 0.62), 0.46, 0.24, 0.50, 0.26, tile="cream_belly")
        K.seg(bm, uv, (0.0, -0.44, 0.62), (0.0, -0.24, 0.14), 0.48, 0.24, 0.36, 0.20, tile="cream_belly")

        # 2. Golden Diamond Chest Amulet + Glowing Emerald Gem!
        K.box(bm, uv, (0.0, -0.44, 1.06), (0.42, 0.16, 0.42), (0, math.radians(45), 0), tile="gold")
        K.octahedron(bm, uv, (0.0, -0.52, 1.06), 0.14, 0.10, 0.17, tile="emerald_gem")
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.32, -0.24, 1.06), (0.16, 0.34, 0.18), (0, 0, math.radians(sx * -22)), tile="gold")

        # 3. 6 Chunky Crimson-Ruby Faceted Crystal Dorsal Spines following the curved S-back!
        for sy, sz, s in [
            (0.28, 1.88, 0.20), (0.38, 1.60, 0.22), (0.36, 1.28, 0.20),
            (0.42, 0.94, 0.22), (0.50, 0.58, 0.20), (0.42, 0.26, 0.18),
        ]:
            K.octahedron(bm, uv, (0.0, sy + 0.06, sz), s * 0.78, s * 1.15, s * 1.10, tile="ruby_spine")

    def build_head(bm, uv):
        # Rounded Beveled Seahorse Head (tapered nicely into coral snout!)
        K.tapered(bm, uv, (0.0, -0.14, 1.72), (0.64, 0.68), (0.56, 0.62), 0.56, tile="teal_aztec")
        K.box(bm, uv, (0.0, -0.60, 1.60), (0.34, 0.34, 0.26), tile="coral",
              face_tiles={"front": "snout_front"}, stretch_faces=("front",))
        for sx in (-1, 1):
            K.box(bm, uv, (sx * 0.24, -0.42, 1.74), (0.24, 0.24, 0.26), tile="coral",
                  face_tiles={"front": "eye_front", "left" if sx == -1 else "right": "eye_front"},
                  stretch_faces=("front", "left", "right"))
            for idx, (dz, dy, l) in enumerate([(0.06, -0.02, 0.26), (-0.06, 0.02, 0.22)]):
                K.tapered(bm, uv, (sx * (0.36 + l * 0.35), -0.28 + dy, 1.60 + dz), (l, 0.14), (l * 0.7, 0.10), 0.12,
                          (0, math.radians(sx * (-14 + idx * 24)), math.radians(sx * 18)), tile="cheek_white")
        # Royal 3-Tower Golden Crown with Emerald Gems!
        K.box(bm, uv, (0.0, -0.14, 2.02), (0.56, 0.52, 0.14), tile="gold")
        for ox, oy, h in [(0.0, -0.18, 0.24), (-0.21, -0.12, 0.18), (0.21, -0.12, 0.18)]:
            K.box(bm, uv, (ox, oy, 2.08 + h * 0.5), (0.18, 0.16, h), tile="gold")
            K.octahedron(bm, uv, (ox, oy - 0.09, 2.10 + h * 0.45), 0.06, 0.05, 0.07, tile="emerald_gem")

    def make_back_fin(sx):
        def fn(bm, uv):
            # Lush larger Translucent Aqua-Cyan Faceted Crystal Fan Back Fin!
            for dz, dy, tilt in [(0.24, 0.24, -26), (0.0, 0.30, 0), (-0.24, 0.24, 26)]:
                K.tapered(bm, uv, (sx * 0.32, 0.50 + dy, 0.88 + dz), (0.11, 0.46), (0.06, 0.30), 0.20,
                          (math.radians(tilt), 0, math.radians(sx * 28)), tile="cyan_fin")
        return fn

    bones = [
        ("root", None, (0, 0, 0.45), (0, 0, 1.40)),
        ("head", "root", (0, -0.10, 1.48), (0, -0.14, 2.15)),
        ("finL", "root", (0.24, 0.38, 0.88), (0.54, 0.84, 0.88)),
        ("finR", "root", (-0.24, 0.38, 0.88), (-0.54, 0.84, 0.88)),
    ]
    builders = {"root": build_body, "head": build_head, "finL": make_back_fin(1), "finR": make_back_fin(-1)}
    assemble_export_render("RoyalSeahorsePet", out_dir, tex_dir, bones, builders,
                           lambda: K.make_material("Mat_RoyalSeahorse", alb_p, emi_p, emit_strength=1.15),
                           cam_cen=(0.0, -0.02, 1.12), cam_dist=5.4, top_dist=5.4, suffix="r2")


if __name__ == "__main__":
    polish_temple_turtle()
    polish_nautilus()
    polish_abyss_angler()
    polish_celestial_manta()
    polish_lunar_jelly()
    polish_royal_seahorse()
    # Re-export SpectralSerpentPet with refined transverse rib scales
    from batch3_build import build_spectral_serpent
    build_spectral_serpent()
    print("POLISH_ALL_OK")
