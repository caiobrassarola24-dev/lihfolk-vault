"""
V2 High-Detail Sculpted 3D Builder for ALL 10 Ocean Mythic Pets (+1 Orbit)!
Uses V2 PetMeshKit (full-tile pixel-bevel UVs, 45-deg chamfered cbox/tapered/seg blocks,
ribbed coiled drums, individual sculpted toes, curved jaws, pagoda tiers & stepped voxel rims)
to eliminate EVERY plain flat square across all 10 pets!
"""
import os
import sys
import math
import bpy
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(__file__))
from pet_blender_lib import PetMeshKit, assemble_export_render, PETS_ROOT


# ==============================================================================
# 1. CORAL CRAB PET (V2 — Chamfered Rim, Claws, Legs & Corals)
# ==============================================================================
def build_coral_crab_v2():
    out_dir = os.path.join(PETS_ROOT, "coral_crab")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=42.0)
    alb_p = os.path.join(tex_dir, "coral_crab_albedo.png")
    emi_p = os.path.join(tex_dir, "coral_crab_emit.png")

    def add_tri_gem(bm, uv, center, normal_dir, scale=1.08):
        z_ax = Vector(normal_dir).normalized()
        up_w = Vector((0.0, 0.0, 1.0))
        y_ax = (up_w - z_ax * up_w.dot(z_ax)).normalized()
        x_ax = y_ax.cross(z_ax).normalized()
        rot_m = Matrix(((x_ax.x, y_ax.x, z_ax.x, 0), (x_ax.y, y_ax.y, z_ax.y, 0), (x_ax.z, y_ax.z, z_ax.z, 0), (0, 0, 0, 1)))
        xf = Matrix.Translation(Vector(center)) @ rot_m
        r_out = 0.23 * scale
        pb, pt = [], []
        for k in range(3):
            a = math.radians(90 + k * 120)
            pb.append(bm.verts.new(xf @ Vector((math.cos(a) * r_out, math.sin(a) * r_out, -0.09 * scale))))
            pt.append(bm.verts.new(xf @ Vector((math.cos(a) * r_out * 0.88, math.sin(a) * r_out * 0.88, 0.055 * scale))))
        for k in range(3):
            k2 = (k + 1) % 3
            K.set_uv(bm.faces.new([pb[k], pb[k2], pt[k2], pt[k]]), uv, "rim_orange")
        K.set_uv(bm.faces.new(pt), uv, "rim_orange")
        K.set_uv(bm.faces.new([pb[2], pb[1], pb[0]]), uv, "rim_orange")
        r_gem = 0.155 * scale
        gb = [bm.verts.new(xf @ Vector((math.cos(math.radians(90 + k * 120)) * r_gem, math.sin(math.radians(90 + k * 120)) * r_gem, 0.045 * scale))) for k in range(3)]
        gt = bm.verts.new(xf @ Vector((0, 0, 0.155 * scale)))
        u0, v0, u1, v1 = K.uv_reg["gem_emerald"]
        cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        quvs = [[(u0, cv), (cu, cv), (cu, v1)], [(cu, cv), (u1, cv), (cu, v1)], [(u0, v0), (cu, v0), (cu, cv)]]
        for k in range(3):
            fg = bm.faces.new([gb[k], gb[(k + 1) % 3], gt])
            for loop, uvc in zip(fg.loops, quvs[k]): loop[uv].uv = uvc
        K.set_uv(bm.faces.new([gb[2], gb[1], gb[0]]), uv, "gem_emerald")

    def build_body(bm, uv):
        K.tapered(bm, uv, (0, 0.02, 0.58), (1.30, 1.12), (1.58, 1.34), 0.56, tile="body_indigo", chamfer=0.05)
        K.tapered(bm, uv, (0, 0.02, 0.28), (1.02, 0.88), (1.30, 1.12), 0.10, tile="body_indigo", chamfer=0.03)
        K.tapered(bm, uv, (0, -0.64, 0.52), (0.66, 0.34), (0.74, 0.38), 0.44, tile="body_indigo", chamfer=0.04)
        # Plump Chamfered 5-Pointed Golden Starfish
        c = Vector((0.0, -0.82, 0.48))
        K.cbox(bm, uv, c + Vector((0, 0.02, 0)), (0.18, 0.14, 0.18), (0, math.radians(45), 0), tile="starfish_gold", chamfer=0.025)
        for k in range(5):
            a = math.radians(90 + k * 72)
            K.seg(bm, uv, c + Vector((math.cos(a) * 0.02, 0.03, math.sin(a) * 0.02)),
                  c + Vector((math.cos(a) * 0.21, -0.02, math.sin(a) * 0.21)), 0.13, 0.11, 0.045, 0.055, tile="starfish_gold", extend=0.01, chamfer=0.015)
        K.cbox(bm, uv, (0, 0.62, 0.56), (0.68, 0.18, 0.22), tile="rim_orange", chamfer=0.03)
        K.cbox(bm, uv, (0, 0.58, 0.38), (0.52, 0.18, 0.16), tile="claw_red", chamfer=0.03)

    def build_shell(bm, uv):
        K.polar_dome(bm, uv, [(1.02, 0.86, 0.78, 0.96), (0.92, 0.78, 1.12, 0.72), (0.70, 0.59, 1.40, 0.48), (0.36, 0.31, 1.54, 0.24)],
                     z_top=1.58, z_bot=0.70, tile_top="shell_top", tile_bot="body_indigo", n_seg=12)
        for i in range(16):
            ang = (i / 16) * 2.0 * math.pi
            df = abs(((math.degrees(ang) + 90 + 180) % 360) - 180)
            alt = 0.045 if i % 2 == 0 else -0.015
            if df < 18: rx, ry, pz, pw, pd, ph, pit = 0.88, 0.72, 0.79, 0.34, 0.14, 0.13, 10
            elif df < 38: rx, ry, pz, pw, pd, ph, pit = 0.94, 0.76, 0.79, 0.32, 0.18, 0.14, 16
            else: rx, ry, pz, pw, pd, ph, pit = 1.03 + alt, 0.87 + alt * 0.85, 0.77 + (0.018 if i % 2 == 0 else -0.015), 0.38 if i % 2 == 0 else 0.34, 0.25 if i % 2 == 0 else 0.22, 0.14, 24
            K.cbox(bm, uv, (math.cos(ang) * rx, math.sin(ang) * ry, pz), (pw, pd, ph), (math.radians(pit), 0, ang + math.pi * 0.5), tile="rim_orange", chamfer=0.025)
        for sx in (-1, 1):
            add_tri_gem(bm, uv, (sx * 0.95, -0.04, 1.04), (sx * 0.88, -0.06, 0.47))
        cyan_v = [(0, 0.34, 1.44), (0, 0.34, 1.58), (0, 0.34, 1.72), (0, 0.32, 1.86), (0, 0.30, 2.00), (0, 0.28, 2.14), (0, 0.26, 2.26),
                  (-0.13, 0.32, 1.82), (-0.24, 0.30, 1.94), (-0.30, 0.28, 2.06), (0.13, 0.34, 1.86), (0.24, 0.34, 1.98), (0.30, 0.34, 2.10), (0, 0.20, 1.92), (0, 0.12, 2.04)]
        K.voxels(bm, uv, cyan_v, 0.132, tile="coral_cyan", chamfer=0.018)
        for sx in (-1, 1):
            pv = [(sx * 0.48, 0.24, 1.38), (sx * 0.56, 0.24, 1.50), (sx * 0.64, 0.22, 1.62), (sx * 0.74, 0.20, 1.72),
                  (sx * 0.80, 0.18, 1.84), (sx * 0.82, 0.16, 1.96), (sx * 0.58, 0.12, 1.72), (sx * 0.54, 0.04, 1.84), (sx * 0.70, 0.32, 1.68), (sx * 0.74, 0.36, 1.80)]
            K.voxels(bm, uv, pv, 0.118, tile="coral_pink", chamfer=0.016)

    def make_eye(sx):
        def fn(bm, uv):
            ex = sx * 0.35
            K.cbox(bm, uv, (ex, -0.78, 0.72), (0.18, 0.22, 0.34), tile="claw_red", chamfer=0.02)
            K.cbox(bm, uv, (ex, -0.78, 0.65), (0.22, 0.24, 0.08), tile="body_indigo", chamfer=0.015)
            K.cbox(bm, uv, (ex, -0.84, 1.03), (0.29, 0.27, 0.35), tile="claw_red", face_tiles={"front": "eye_front", "top": "rim_orange"}, chamfer=0.028)
            K.cbox(bm, uv, (ex, -0.83, 1.22), (0.23, 0.21, 0.05), tile="rim_orange", chamfer=0.012)
        return fn

    def make_claw(sx):
        def fn(bm, uv):
            K.seg(bm, uv, (sx * 0.50, -0.44, 0.44), (sx * 0.80, -0.74, 0.40), 0.23, 0.23, 0.26, 0.26, tile="claw_red", extend=0.04, chamfer=0.025)
            K.cbox(bm, uv, (sx * 0.68, -0.60, 0.42), (0.28, 0.28, 0.23), (0, 0, math.radians(sx * -36)), tile="body_indigo", chamfer=0.025)
            yaw_p = math.radians(sx * -28)
            K.tapered(bm, uv, (sx * 0.86, -0.96, 0.42), (0.44, 0.46), (0.40, 0.44), 0.40,
                      (math.radians(24), math.radians(sx * -18), yaw_p), tile="claw_red", face_tiles={"top": "claw_rune"}, chamfer=0.045)
            K.tapered(bm, uv, (sx * 0.84, -1.04, 0.24), (0.36, 0.34), (0.42, 0.40), 0.16,
                      (math.radians(10), math.radians(sx * -10), yaw_p), tile="claw_red", chamfer=0.03)
            K.tube(bm, uv, [Vector((sx * 0.72, -1.06, 0.47)), Vector((sx * 0.50, -1.16, 0.45)), Vector((sx * 0.38, -1.08, 0.37))], [0.19, 0.16, 0.09], tile="pincer_gold", chamfer=0.025)
            K.tube(bm, uv, [Vector((sx * 0.78, -1.06, 0.21)), Vector((sx * 0.56, -1.18, 0.16)), Vector((sx * 0.38, -1.10, 0.23))], [0.23, 0.19, 0.11], tile="pincer_gold", chamfer=0.028)
        return fn

    def make_leg(sx, is_front):
        def fn(bm, uv):
            pts = [Vector((sx * 0.52, -0.12, 0.48)), Vector((sx * 1.00, -0.20, 0.56)), Vector((sx * 1.12, -0.28, 0.30)), Vector((sx * 1.06, -0.32, 0.00))] if is_front else [Vector((sx * 0.48, 0.34, 0.48)), Vector((sx * 0.94, 0.50, 0.56)), Vector((sx * 1.06, 0.60, 0.30)), Vector((sx * 1.00, 0.64, 0.00))]
            pm = pts[0].lerp(pts[1], 0.38)
            K.seg(bm, uv, pts[0], pm, 0.24, 0.24, 0.26, 0.26, tile="body_indigo", chamfer=0.025)
            K.seg(bm, uv, pm, pts[1], 0.26, 0.26, 0.28, 0.28, tile="leg_teal", chamfer=0.03)
            K.seg(bm, uv, pts[1], pts[2], 0.27, 0.27, 0.24, 0.24, tile="leg_teal", chamfer=0.03)
            K.cbox(bm, uv, pts[1], (0.29, 0.29, 0.29), tile="leg_teal", chamfer=0.035)
            K.seg(bm, uv, pts[2], Vector((pts[3].x, pts[3].y, 0.05)), 0.23, 0.23, 0.15, 0.17, tile="leg_red", chamfer=0.025)
            K.tapered(bm, uv, (pts[3].x, pts[3].y, 0.035), (0.15, 0.17), (0.17, 0.19), 0.07, tile="leg_red", chamfer=0.015)
        return fn

    bones = [("root", None, (0, 0, 0.35), (0, 0, 0.82)), ("shell", "root", (0, 0, 0.78), (0, 0, 1.65)),
             ("eyeL", "root", (0.35, -0.78, 0.66), (0.35, -0.84, 1.22)), ("eyeR", "root", (-0.35, -0.78, 0.66), (-0.35, -0.84, 1.22)),
             ("clawL", "root", (0.52, -0.44, 0.44), (0.86, -1.04, 0.38)), ("clawR", "root", (-0.52, -0.44, 0.44), (-0.86, -1.04, 0.38)),
             ("legFL", "root", (0.52, -0.12, 0.48), (1.06, -0.32, 0.0)), ("legFR", "root", (-0.52, -0.12, 0.48), (-1.06, -0.32, 0.0)),
             ("legBL", "root", (0.48, 0.34, 0.48), (1.00, 0.64, 0.0)), ("legBR", "root", (-0.48, 0.34, 0.48), (-1.00, 0.64, 0.0))]
    builders = {"root": build_body, "shell": build_shell, "eyeL": make_eye(1), "eyeR": make_eye(-1),
                "clawL": make_claw(1), "clawR": make_claw(-1), "legFL": make_leg(1, True), "legFR": make_leg(-1, True),
                "legBL": make_leg(1, False), "legBR": make_leg(-1, False)}
    assemble_export_render("CoralCrabPet", out_dir, tex_dir, bones, builders, lambda: K.make_material("Mat_CoralCrab", alb_p, emi_p), cam_cen=(0, -0.05, 1.05), cam_dist=5.5, top_dist=5.8)


# ==============================================================================
# 2. TEMPLE TURTLE PET (V2 — Chamfered Head, Individual Toes, Stepped Temple Bricks)
# ==============================================================================
def build_temple_turtle_v2():
    out_dir = os.path.join(PETS_ROOT, "temple_turtle")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "temple_turtle_albedo.png")
    emi_p = os.path.join(tex_dir, "temple_turtle_emit.png")

    def build_body(bm, uv):
        K.polar_dome(bm, uv, [(0.92, 0.90, 0.46, 0.9), (0.78, 0.76, 0.24, 0.6)], z_top=0.52, z_bot=0.18, tile_top="em_dark", tile_bot="cream", n_seg=12)
        K.tapered(bm, uv, (0, 0, 0.25), (1.26, 1.22), (1.62, 1.56), 0.22, tile="cream", chamfer=0.04)

    def build_shell(bm, uv):
        K.polar_dome(bm, uv, [(1.06, 1.02, 0.54, 0.96), (0.96, 0.92, 0.90, 0.72), (0.72, 0.69, 1.22, 0.46), (0.38, 0.36, 1.36, 0.22)],
                     z_top=1.40, z_bot=0.46, tile_top="shell_top", tile_bot="em_dark", n_seg=12)
        for i in range(14):
            ang = (i / 14) * 2.0 * math.pi
            df = abs(((math.degrees(ang) + 90 + 180) % 360) - 180)
            px, py = math.cos(ang) * 1.09, math.sin(ang) * 1.05
            pz = 0.72 if df < 28 else 0.54
            K.cbox(bm, uv, (px, py, pz), (0.48, 0.20, 0.18), (math.radians(14), 0, ang + math.pi * 0.5), tile="gold", chamfer=0.025)
        for bx, by, bz, rz in [(-1.14, 0, 0.54, 90), (1.14, 0, 0.54, -90), (0, 1.10, 0.54, 180)]:
            K.cbox(bm, uv, (bx, by, bz), (0.34, 0.16, 0.30), (0, 0, math.radians(rz)), tile="gold", face_tiles={"front": "gold_buckle", "back": "gold_buckle"}, chamfer=0.028)
        ty = 0.46
        K.cbox(bm, uv, (0, ty, 1.30), (0.88, 0.52, 0.16), tile="moss_gold", chamfer=0.025)
        K.cbox(bm, uv, (0, ty, 1.40), (0.72, 0.40, 0.10), tile="gold", chamfer=0.02)
        for sx in (-1, 1):
            K.cbox(bm, uv, (sx * 0.22, ty, 1.66), (0.14, 0.15, 0.44), tile="gold", chamfer=0.02)
            K.cbox(bm, uv, (sx * 0.22, ty, 1.47), (0.19, 0.20, 0.08), tile="moss_gold", chamfer=0.015)
            K.cbox(bm, uv, (sx * 0.22, ty, 1.88), (0.19, 0.20, 0.07), tile="gold", chamfer=0.015)
            h_fl = 0.24 if sx == -1 else 0.18
            K.cbox(bm, uv, (sx * 0.45, ty + 0.02, 1.38 + h_fl * 0.5), (0.12, 0.12, h_fl), tile="gold", chamfer=0.018)
            K.cbox(bm, uv, (sx * 0.45, ty + 0.02, 1.39 + h_fl), (0.16, 0.16, 0.06), tile="moss_gold", chamfer=0.014)
        K.cbox(bm, uv, (0, ty, 1.92), (0.64, 0.22, 0.12), tile="gold", chamfer=0.022)
        K.cbox(bm, uv, (0, ty, 2.02), (0.44, 0.20, 0.10), tile="gold", chamfer=0.02)
        K.cbox(bm, uv, (0, ty, 2.11), (0.24, 0.18, 0.08), tile="gold", chamfer=0.016)
        K.octahedron(bm, uv, (0, ty - 0.11, 1.99), 0.09, 0.07, 0.11, tile="cyan_gem")
        K.octahedron(bm, uv, (0, ty + 0.11, 1.99), 0.09, 0.07, 0.11, tile="cyan_gem")
        K.octahedron(bm, uv, (0, ty, 2.20), 0.08, 0.08, 0.09, tile="cyan_gem")
        for cx, cy, cz, rx, ry, h in [(0.64, 0.34, 1.24, -14, 34, 0.28), (0.82, 0.22, 1.12, -8, 46, 0.26), (0.80, 0.46, 1.06, -24, 44, 0.26)]:
            K.tapered(bm, uv, (cx, cy, cz), (0.21, 0.21), (0.25, 0.25), h, (math.radians(rx), math.radians(ry), 0), tile="pink_coral", chamfer=0.025)
            K.cbox(bm, uv, (cx + 0.05, cy + 0.02, cz + h * 0.42), (0.10, 0.10, 0.06), (math.radians(rx), math.radians(ry), 0), tile="em_dark", chamfer=0.01)

    def build_head(bm, uv):
        K.cbox(bm, uv, (0, -0.84, 0.46), (0.48, 0.36, 0.36), tile="mint", chamfer=0.04)
        K.cbox(bm, uv, (0, -1.10, 0.46), (0.64, 0.50, 0.48), tile="mint", chamfer=0.055)
        K.cbox(bm, uv, (0, -1.10, 0.22), (0.54, 0.44, 0.12), tile="cream", chamfer=0.025)
        for sx in (-1, 1):
            K.cbox(bm, uv, (sx * 0.24, -1.26, 0.48), (0.22, 0.20, 0.26), tile="mint",
                   face_tiles={"front": "eye_front", "left" if sx == -1 else "right": "eye_front"}, chamfer=0.02)
        K.tapered(bm, uv, (0, -1.36, 0.35), (0.20, 0.14), (0.11, 0.09), 0.16, (math.radians(65), 0, 0), tile="gold", chamfer=0.02)

    def make_flipper(sx, is_front):
        def fn(bm, uv):
            if is_front:
                yaw = math.radians(sx * -44)
                K.seg(bm, uv, (sx * 0.60, -0.54, 0.26), (sx * 0.90, -0.76, 0.16), 0.38, 0.26, 0.46, 0.22, tile="mint", chamfer=0.03)
                K.tapered(bm, uv, (sx * 1.00, -0.86, 0.16), (0.54, 0.64), (0.46, 0.56), 0.15,
                          (math.radians(8), math.radians(sx * -10), yaw), tile="mint", face_tiles={"top": "flipper_rune"}, chamfer=0.03)
                # 3 Distinct Sculpted Rounded-Block Cream Toes curving around front-outer flipper edge!
                for t_idx, (ox, oy) in enumerate([(0.04, -0.26), (0.22, -0.14), (0.30, 0.06)]):
                    K.cbox(bm, uv, (sx * (0.98 + ox), -0.86 + oy, 0.075), (0.22, 0.22, 0.15), (0, 0, yaw), tile="cream", chamfer=0.03)
            else:
                yaw = math.radians(sx * 48)
                K.seg(bm, uv, (sx * 0.58, 0.56, 0.24), (sx * 0.92, 0.78, 0.14), 0.30, 0.24, 0.36, 0.20, tile="mint", chamfer=0.03)
                for ox, oy in [(0.04, 0.10), (0.16, -0.02)]:
                    K.cbox(bm, uv, (sx * (0.92 + ox), 0.80 + oy, 0.07), (0.18, 0.18, 0.14), (0, 0, yaw), tile="cream", chamfer=0.025)
        return fn

    bones = [("root", None, (0, 0, 0.25), (0, 0, 0.55)), ("shell", "root", (0, 0, 0.55), (0, 0, 1.50)),
             ("head", "root", (0, -0.75, 0.46), (0, -1.35, 0.46)), ("flipFL", "root", (0.60, -0.54, 0.26), (1.16, -0.96, 0.06)),
             ("flipFR", "root", (-0.60, -0.54, 0.26), (-1.16, -0.96, 0.06)), ("flipBL", "root", (0.58, 0.56, 0.24), (1.00, 0.84, 0.07)),
             ("flipBR", "root", (-0.58, 0.56, 0.24), (-1.00, 0.84, 0.07))]
    builders = {"root": build_body, "shell": build_shell, "head": build_head, "flipFL": make_flipper(1, True), "flipFR": make_flipper(-1, True), "flipBL": make_flipper(1, False), "flipBR": make_flipper(-1, False)}
    assemble_export_render("TempleTurtlePet", out_dir, tex_dir, bones, builders, lambda: K.make_material("Mat_TempleTurtle", alb_p, emi_p), cam_cen=(0, -0.05, 0.95), cam_dist=5.8, top_dist=6.2)


# ==============================================================================
# 3. NAUTILUS PET (V2 — Ribbed 14-Sided Aztec Drum + Chamfered Spiral Whorls!)
# ==============================================================================
def build_nautilus_v2():
    out_dir = os.path.join(PETS_ROOT, "nautilus")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "nautilus_albedo.png")
    emi_p = os.path.join(tex_dir, "nautilus_emit.png")

    def build_shell(bm, uv):
        # Rich Ribbed 14-Sided Rounded Drum — ALL Aztec Tapestry & Hammered Gold Bands (ZERO plain beige!)
        K.round_x_drum(bm, uv, center=(0, 0.08, 0.88), half_w=0.72, r_y=0.90, r_z=0.86, n_seg=14,
                       tile_rim="shell_tapestry", tile_side="shell_spiral", taper_side=0.80,
                       band_tiles=["shell_tapestry", "gold", "shell_tapestry", "navy"], ribbed=True)
        K.tapered(bm, uv, (0, -0.78, 0.76), (1.28, 0.36), (1.16, 0.30), 0.22, (math.radians(-22), 0, 0), tile="gold", chamfer=0.03)
        K.tapered(bm, uv, (0, -0.82, 0.64), (1.20, 0.28), (1.24, 0.32), 0.12, (math.radians(-14), 0, 0), tile="cream", chamfer=0.025)
        for dy, dz, sz, tilt in [(-0.34, 1.72, 0.24, 18), (0.06, 1.82, 0.28, 0), (0.44, 1.72, 0.24, -18)]:
            K.cbox(bm, uv, (0, dy, dz), (sz, sz, sz * 1.05), (math.radians(tilt), 0, 0), tile="dorsal_block", chamfer=0.03)
        for sx in (-1, 1):
            for k in range(12):
                t = k / 11.0
                a = math.radians(k * 38)
                rr = 0.56 - t * 0.32
                K.cbox(bm, uv, (sx * (0.72 + t * 0.10), 0.08 + math.cos(a) * rr, 0.88 + math.sin(a) * rr),
                       (0.13, 0.21, 0.21), (a, 0, 0), tile="cream" if k % 2 == 0 else "gold", chamfer=0.022)
            K.cbox(bm, uv, (sx * 0.82, 0.08, 0.88), (0.12, 0.34, 0.34), tile="gold", chamfer=0.025)
            K.cbox(bm, uv, (sx * 0.89, 0.08, 0.88), (0.13, 0.22, 0.22), tile="emerald_gem", chamfer=0.025)

    def build_head(bm, uv):
        K.cbox(bm, uv, (0, -0.68, 0.44), (0.70, 0.50, 0.42), tile="mint", chamfer=0.045)
        for sx in (-1, 1):
            K.cbox(bm, uv, (sx * 0.20, -0.92, 0.46), (0.22, 0.14, 0.24), tile="mint", face_tiles={"front": "eye_front"}, chamfer=0.018)
        for tx in (-0.24, -0.08, 0.08, 0.24):
            K.tube(bm, uv, [Vector((tx, -0.82, 0.32)), Vector((tx, -0.88, 0.16)), Vector((tx, -0.84, 0.02))], [0.12, 0.11, 0.09], tile="mint", chamfer=0.02)

    def make_fin(sx):
        def fn(bm, uv):
            K.tapered(bm, uv, (sx * 0.84, -0.58, 0.24), (0.50, 0.42), (0.34, 0.32), 0.11,
                      (math.radians(12), math.radians(sx * -26), math.radians(sx * -22)), tile="gold", face_tiles={"top": "side_fin", "bottom": "side_fin"}, chamfer=0.025)
        return fn

    bones = [("root", None, (0, 0, 0.45), (0, 0, 1.35)), ("head", "root", (0, -0.50, 0.44), (0, -0.95, 0.44)),
             ("finL", "root", (0.65, -0.56, 0.30), (1.12, -0.60, 0.20)), ("finR", "root", (-0.65, -0.56, 0.30), (-1.12, -0.60, 0.20))]
    assemble_export_render("NautilusPet", out_dir, tex_dir, bones, {"root": build_shell, "head": build_head, "finL": make_fin(1), "finR": make_fin(-1)},
                           lambda: K.make_material("Mat_Nautilus", alb_p, emi_p), cam_cen=(0, 0, 0.92), cam_dist=5.4, top_dist=5.6)


# ==============================================================================
# 4. ABYSS ANGLER PET (V2 — Curved Sculpted Jaw, Stepped Dorsal Rays & Sculpted Toes!)
# ==============================================================================
def build_abyss_angler_v2():
    out_dir = os.path.join(PETS_ROOT, "abyss_angler")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "abyss_angler_albedo.png")
    emi_p = os.path.join(tex_dir, "abyss_angler_emit.png")

    def build_body(bm, uv):
        K.polar_dome(bm, uv, [(0.94, 0.98, 0.86, 0.96), (0.86, 0.90, 1.22, 0.70), (0.62, 0.66, 1.48, 0.44), (0.32, 0.34, 1.60, 0.20)],
                     z_top=1.64, z_bot=0.80, tile_top="body_bio", tile_bot="navy", n_seg=12)
        K.polar_dome(bm, uv, [(0.94, 0.98, 0.88, 0.96), (0.82, 0.86, 0.56, 0.72), (0.58, 0.62, 0.32, 0.44)],
                     z_top=0.92, z_bot=0.24, tile_top="navy", tile_bot="navy", n_seg=12)
        # Curved Recessed Jaw Cavity & Curved Chamfered Lips (NO flat square mouth block!)
        K.cbox(bm, uv, (0, -0.78, 0.72), (0.94, 0.32, 0.54), tile="throat", chamfer=0.04)
        for sx in (-1, 0, 1):
            ang_z = math.radians(sx * -26)
            lx, ly = sx * 0.36, -0.94 + abs(sx) * 0.08
            K.cbox(bm, uv, (lx, ly, 0.42), (0.42, 0.22, 0.14), (0, 0, ang_z), tile="navy", chamfer=0.025)
            K.cbox(bm, uv, (lx, ly, 1.02), (0.42, 0.22, 0.14), (0, 0, ang_z), tile="navy", chamfer=0.025)
        for fx, fy, h in [(-0.42, -0.88, 0.34), (-0.22, -0.98, 0.42), (0, -1.00, 0.38), (0.22, -0.98, 0.42), (0.42, -0.88, 0.34)]:
            K.crystal_spike(bm, uv, (fx, fy, 0.44), (fx * 0.94, fy - 0.06, 0.44 + h), 0.135, tile="fang")
        for fx, fy, h in [(-0.36, -0.91, 0.30), (-0.12, -0.99, 0.34), (0.12, -0.99, 0.34), (0.36, -0.91, 0.30)]:
            K.crystal_spike(bm, uv, (fx, fy, 1.00), (fx * 0.96, fy - 0.05, 1.00 - h), 0.125, tile="fang")
        for sx in (-1, 1):
            K.cbox(bm, uv, (sx * 0.36, -0.88, 1.15), (0.28, 0.16, 0.18), (0, math.radians(sx * -16), math.radians(sx * -12)),
                   tile="navy", face_tiles={"front": "eye_magenta"}, chamfer=0.02)
            K.cbox(bm, uv, (sx * 0.36, -0.92, 1.26), (0.36, 0.20, 0.12), (0, math.radians(sx * -22), math.radians(sx * -12)), tile="navy", chamfer=0.025)
        # Stepped 2-Tier Jagged Purple Dorsal Fin Rays!
        for dy, dz, h, tilt in [(-0.08, 1.56, 0.50, -22), (0.22, 1.54, 0.56, -34), (0.50, 1.44, 0.52, -46), (0.74, 1.24, 0.46, -58), (0.90, 0.98, 0.38, -72)]:
            K.tapered(bm, uv, (0, dy + 0.08, dz + 0.15), (0.24, 0.28), (0.12, 0.14), h, (math.radians(tilt), 0, 0), tile="purple", chamfer=0.025)
        for sx in (-1, 1):
            for dy, dz, tilt in [(0.14, 1.42, -28), (0.46, 1.32, -42), (0.70, 1.12, -56)]:
                K.tapered(bm, uv, (sx * 0.42, dy, dz + 0.10), (0.18, 0.22), (0.09, 0.11), 0.36, (math.radians(tilt), math.radians(sx * 26), 0), tile="purple", chamfer=0.02)
            for fy, yaw_d in [(-0.44, -22), (0.46, 24)]:
                K.tapered(bm, uv, (sx * 0.62, fy, 0.18), (0.38, 0.40), (0.32, 0.36), 0.36, (0, 0, math.radians(sx * yaw_d)),
                          tile="purple", face_tiles={"front": "purple_foot", "back": "purple_foot"}, chamfer=0.04)

    def build_lantern(bm, uv):
        K.tube(bm, uv, [Vector((0, -0.18, 1.54)), Vector((0, -0.34, 1.98)), Vector((0, -0.70, 2.24)), Vector((0, -1.08, 2.16)), Vector((0, -1.16, 1.88))],
               [0.16, 0.14, 0.13, 0.12, 0.11], tile="yellow_stalk", extend=0.03, chamfer=0.02)
        lc = Vector((0, -1.18, 1.70))
        K.cbox(bm, uv, lc, (0.36, 0.36, 0.36), tile="lantern_glow", chamfer=0.035)
        for ox, oy, oz in [(0.16, 0, 0), (-0.16, 0, 0), (0, 0.16, 0), (0, -0.16, 0), (0, 0, 0.16), (0, 0, -0.16)]:
            K.cbox(bm, uv, lc + Vector((ox, oy, oz)), (0.22, 0.22, 0.22), tile="lantern_glow", chamfer=0.025)

    def make_side_fin(sx):
        def fn(bm, uv):
            for idx, (dz, dy, l) in enumerate([(0.12, 0.02, 0.36), (0, 0.04, 0.40), (-0.12, 0.02, 0.32)]):
                K.cbox(bm, uv, (sx * (0.88 + l * 0.35), -0.08 + dy, 0.72 + dz), (l, 0.12, 0.13), (0, math.radians(sx * (12 - idx * 14)), math.radians(sx * -20)), tile="teal_fin", chamfer=0.02)
        return fn

    def build_tail(bm, uv):
        K.tapered(bm, uv, (0, 1.04, 0.72), (0.22, 0.24), (0.16, 0.20), 0.22, (math.radians(90), 0, 0), tile="navy", chamfer=0.025)
        for dz, tilt in [(0.16, -24), (0, 0), (-0.16, 24)]:
            K.cbox(bm, uv, (0, 1.24, 0.72 + dz), (0.14, 0.36, 0.15), (math.radians(tilt), 0, 0), tile="teal_fin", chamfer=0.022)

    bones = [("root", None, (0, 0, 0.45), (0, 0, 1.45)), ("lantern", "root", (0, -0.18, 1.54), (0, -1.18, 1.70)),
             ("finL", "root", (0.86, -0.08, 0.72), (1.22, -0.06, 0.72)), ("finR", "root", (-0.86, -0.08, 0.72), (-1.22, -0.06, 0.72)),
             ("tail", "root", (0, 0.94, 0.72), (0, 1.40, 0.72))]
    assemble_export_render("AbyssAnglerPet", out_dir, tex_dir, bones, {"root": build_body, "lantern": build_lantern, "finL": make_side_fin(1), "finR": make_side_fin(-1), "tail": build_tail},
                           lambda: K.make_material("Mat_AbyssAngler", alb_p, emi_p, emit_strength=1.22), cam_cen=(0, -0.08, 1.08), cam_dist=5.8, top_dist=6.0)


# ==============================================================================
# 5. CELESTIAL MANTA PET (V2 — Stepped Voxel Cyan Wing Rims + 3D Gold Bosses!)
# ==============================================================================
def build_celestial_manta_v2():
    out_dir = os.path.join(PETS_ROOT, "celestial_manta")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=36.0)
    alb_p = os.path.join(tex_dir, "celestial_manta_albedo.png")
    emi_p = os.path.join(tex_dir, "celestial_manta_emit.png")

    def build_body(bm, uv):
        u0, v0, u1, v1 = K.uv_reg["wing_top"]
        def muv(x, y):
            return (u0 + (u1 - u0) * max(0.0, min(1.0, (x / 1.66) * 0.5 + 0.5)), v0 + (v1 - v0) * max(0.0, min(1.0, (y / 0.98) * 0.5 + 0.5)))
        rim_pts = [(0, -0.86, 0.34), (0.52, -0.76, 0.36), (1.08, -0.38, 0.34), (1.64, -0.02, 0.30), (1.04, 0.34, 0.28), (0.44, 0.76, 0.30),
                   (0, 0.90, 0.32), (-0.44, 0.76, 0.30), (-1.04, 0.34, 0.28), (-1.64, -0.02, 0.30), (-1.08, -0.38, 0.34), (-0.52, -0.76, 0.36)]
        vs_r = [bm.verts.new(Vector(p)) for p in rim_pts]
        vs_m = [bm.verts.new(Vector((x * 0.56, y * 0.58, 0.58))) for x, y, _ in rim_pts]
        vs_b = [bm.verts.new(Vector((x * 0.42, y * 0.54, 0.08))) for x, y, _ in rim_pts]
        vt, vb = bm.verts.new(Vector((0, -0.04, 0.72))), bm.verts.new(Vector((0, -0.04, 0.02)))
        for i in range(len(rim_pts)):
            j = (i + 1) % len(rim_pts)
            for f in (bm.faces.new([vs_r[i], vs_r[j], vs_m[j], vs_m[i]]), bm.faces.new([vs_m[i], vs_m[j], vt])):
                for lp in f.loops: lp[uv].uv = muv(lp.vert.co.x, lp.vert.co.y)
            K.set_uv(bm.faces.new([vs_r[j], vs_r[i], vs_b[i], vs_b[j]]), uv, "cream")
            K.set_uv(bm.faces.new([vs_b[j], vs_b[i], vb]), uv, "cream")

        # Stepped 3D Voxel Wingtip Trim Blocks along outer cyan edges (eliminates flat paper edge!)
        for sx in (-1, 1):
            for ox, oy, oz, t in [(1.14, -0.32, 0.33, "navy"), (1.38, -0.18, 0.31, "cyan_tip"), (1.60, -0.02, 0.30, "cyan_tip"), (1.36, 0.16, 0.29, "cyan_tip"), (1.06, 0.32, 0.29, "navy")]:
                K.cbox(bm, uv, (sx * ox, oy, oz), (0.24, 0.22, 0.11), tile=t, chamfer=0.02)
            # Raised 3D Golden Star Boss on each wing!
            K.octahedron(bm, uv, (sx * 0.94, 0.0, 0.46), 0.13, 0.13, 0.07, tile="gold")

        # Raised 3D Golden 4-Point Compass Star Crest in Center of Back!
        K.cbox(bm, uv, (0, -0.04, 0.74), (0.44, 0.13, 0.09), tile="gold", chamfer=0.02)
        K.cbox(bm, uv, (0, -0.04, 0.74), (0.13, 0.44, 0.09), tile="gold", chamfer=0.02)
        K.octahedron(bm, uv, (0, -0.04, 0.77), 0.16, 0.16, 0.09, tile="gold")

        K.cbox(bm, uv, (0, -0.78, 0.24), (0.64, 0.24, 0.22), tile="cream", chamfer=0.035)
        for sx in (-1, 1):
            K.cbox(bm, uv, (sx * 0.28, -0.82, 0.36), (0.26, 0.22, 0.26), (0, 0, math.radians(sx * -14)), tile="navy", face_tiles={"front": "eye_front"}, chamfer=0.022)
            K.tube(bm, uv, [Vector((sx * 0.06, -0.80, 0.52)), Vector((sx * 0.28, -0.78, 0.56)), Vector((sx * 0.52, -0.66, 0.66)), Vector((sx * 0.60, -0.46, 0.72))], [0.11, 0.12, 0.11, 0.07], tile="gold", chamfer=0.02)
            K.tube(bm, uv, [Vector((sx * 0.54, -0.62, 0.24)), Vector((sx * 0.56, -0.86, 0.18)), Vector((sx * 0.44, -0.98, 0.14))], [0.13, 0.11, 0.08], tile="cream", chamfer=0.02)

    def build_tail(bm, uv):
        pts = [Vector((0, 0.80, 0.30)), Vector((0, 1.18, 0.30)), Vector((0, 1.54, 0.34)), Vector((0, 1.86, 0.40))]
        for i in range(len(pts) - 1):
            K.seg(bm, uv, pts[i], pts[i + 1], 0.16 - i * 0.025, 0.14 - i * 0.02, 0.13 - i * 0.025, 0.12 - i * 0.02, tile="navy", chamfer=0.02)
            K.cbox(bm, uv, pts[i].lerp(pts[i + 1], 0.5), (0.18 - i * 0.02, 0.08, 0.16 - i * 0.02), tile="gold", chamfer=0.015)
        for sx in (-1, 1):
            K.seg(bm, uv, (0, 1.82, 0.40), (sx * 0.24, 2.08, 0.48), 0.11, 0.08, 0.09, 0.06, tile="cyan_tip", chamfer=0.015)

    bones = [("root", None, (0, 0, 0.30), (0, -0.60, 0.30)), ("tail", "root", (0, 0.80, 0.30), (0, 2.04, 0.46))]
    assemble_export_render("CelestialMantaPet", out_dir, tex_dir, bones, {"root": build_body, "tail": build_tail},
                           lambda: K.make_material("Mat_CelestialManta", alb_p, emi_p, emit_strength=1.18), cam_cen=(0, 0.18, 0.44), cam_dist=6.0, top_dist=6.6)


# ==============================================================================
# 6. LUNAR JELLY PET (V2 — Stepped Pagoda Bell Eaves, Ruffled Glow Frill & Ribbed Tentacles!)
# ==============================================================================
def build_lunar_jelly_v2():
    out_dir = os.path.join(PETS_ROOT, "lunar_jelly")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "lunar_jelly_albedo.png")
    emi_p = os.path.join(tex_dir, "lunar_jelly_emit.png")

    def build_bell(bm, uv):
        K.polar_dome(bm, uv, [(0.94, 0.90, 0.78, 0.96), (0.84, 0.80, 1.18, 0.70), (0.60, 0.58, 1.54, 0.44), (0.34, 0.32, 1.78, 0.22)],
                     z_top=1.84, z_bot=0.72, tile_top="bell_top", tile_bot="core_glow", n_seg=8)
        K.cbox(bm, uv, (0, 0, 1.88), (0.22, 0.22, 0.14), tile="gold", chamfer=0.025)
        # Stepped Pagoda Golden Corner Clasp Pillars + Overhanging Stepped Lavender Skirt Tiles!
        for k in range(8):
            a = math.radians(k * 45 + 22.5)
            K.cbox(bm, uv, (math.cos(a) * 0.95, math.sin(a) * 0.91, 0.86), (0.16, 0.16, 0.24), (0, 0, a), tile="gold", chamfer=0.022)
            a2 = math.radians(k * 45)
            K.cbox(bm, uv, (math.cos(a2) * 0.92, math.sin(a2) * 0.88, 0.78), (0.44, 0.16, 0.12), (math.radians(14), 0, a2 + math.pi * 0.5), tile="lavender", chamfer=0.02)
        K.tube(bm, uv, [Vector((0.08, -0.84, 1.54)), Vector((-0.08, -0.88, 1.46)), Vector((-0.12, -0.90, 1.32)), Vector((-0.06, -0.88, 1.18)), Vector((0.10, -0.84, 1.14))],
               [0.09, 0.12, 0.13, 0.12, 0.09], tile="gold", chamfer=0.02)
        K.tapered(bm, uv, (0, 0, 0.62), (0.86, 0.82), (1.16, 1.12), 0.34, tile="lavender", chamfer=0.04)
        K.cbox(bm, uv, (0, 0, 0.44), (0.56, 0.56, 0.22), tile="core_glow", chamfer=0.03)
        for sx in (-1, 1):
            K.cbox(bm, uv, (sx * 0.30, -0.68, 0.62), (0.28, 0.20, 0.28), tile="lavender", face_tiles={"front": "eye_front"}, chamfer=0.022)

    def make_ribbon(sx):
        def fn(bm, uv):
            pts = [Vector((sx * 0.66, 0.02, 0.60)), Vector((sx * 0.98, 0.06, 0.52)), Vector((sx * 1.24, 0.12, 0.60)), Vector((sx * 1.48, 0.16, 0.46))]
            for i in range(len(pts) - 1):
                K.seg(bm, uv, pts[i], pts[i + 1], 0.12, 0.28 - i * 0.04, 0.10, 0.24 - i * 0.04, tile="gold" if i == 2 else "ribbon_fin", chamfer=0.02)
        return fn

    def build_tentacles(bm, uv):
        for k in range(6):
            a = math.radians(k * 60 + 30)
            dx, dy = math.cos(a), math.sin(a)
            pts = [Vector((dx * 0.34, dy * 0.34, 0.52)), Vector((dx * 0.48, dy * 0.48, 0.26)), Vector((dx * 0.62, dy * 0.62, 0.06)), Vector((dx * 0.78, dy * 0.78, 0.16)), Vector((dx * 0.72, dy * 0.72, 0.30))]
            K.tube(bm, uv, pts, [0.18, 0.17, 0.16, 0.14, 0.11], tile="lavender", chamfer=0.025, band_ring_tile="purple")

    bones = [("root", None, (0, 0, 0.70), (0, 0, 1.85)), ("ribbonL", "root", (0.66, 0.02, 0.60), (1.48, 0.16, 0.46)),
             ("ribbonR", "root", (-0.66, 0.02, 0.60), (-1.48, 0.16, 0.46)), ("tentacles", "root", (0, 0, 0.52), (0, 0, 0.04))]
    assemble_export_render("LunarJellyPet", out_dir, tex_dir, bones, {"root": build_bell, "ribbonL": make_ribbon(1), "ribbonR": make_ribbon(-1), "tentacles": build_tentacles},
                           lambda: K.make_material("Mat_LunarJelly", alb_p, emi_p, emit_strength=1.20), cam_cen=(0, 0, 0.96), cam_dist=5.4, top_dist=5.6)


# ==============================================================================
# 7. ROYAL SEAHORSE PET (V2 — Ribbed Coiled Tail, Segmented S-Armor & Chamfered Head!)
# ==============================================================================
def build_royal_seahorse_v2():
    out_dir = os.path.join(PETS_ROOT, "royal_seahorse")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "royal_seahorse_albedo.png")
    emi_p = os.path.join(tex_dir, "royal_seahorse_emit.png")

    def build_body(bm, uv):
        K.round_x_drum(bm, uv, center=(0, 0.04, 0.48), half_w=0.38, r_y=0.48, r_z=0.48, n_seg=12,
                       tile_rim="teal_aztec", tile_side="tail_spiral", taper_side=0.78,
                       band_tiles=["teal_aztec", "gold", "teal_aztec", "cream_belly"], ribbed=True)
        # Sculpted Overlapping S-Body Armor Rings + Individual Cream Belly Ribs!
        K.tube(bm, uv, [Vector((0, 0.06, 0.72)), Vector((0, -0.06, 1.04)), Vector((0, -0.04, 1.32)), Vector((0, 0.02, 1.54))],
               [0.66, 0.64, 0.56, 0.50], [0.74, 0.68, 0.58, 0.52], tile="teal_aztec", chamfer=0.04, band_ring_tile="gold")
        for bz, by, bw in [(1.14, -0.34, 0.46), (0.94, -0.40, 0.50), (0.74, -0.42, 0.50), (0.52, -0.40, 0.46), (0.30, -0.32, 0.40), (0.14, -0.18, 0.34)]:
            K.cbox(bm, uv, (0, by, bz), (bw, 0.20, 0.16), tile="cream_belly", chamfer=0.028)
        K.cbox(bm, uv, (0, -0.46, 1.06), (0.42, 0.16, 0.42), (0, math.radians(45), 0), tile="gold", chamfer=0.025)
        K.octahedron(bm, uv, (0, -0.54, 1.06), 0.14, 0.10, 0.17, tile="emerald_gem")
        for sx in (-1, 1):
            K.cbox(bm, uv, (sx * 0.32, -0.24, 1.06), (0.16, 0.34, 0.18), (0, 0, math.radians(sx * -22)), tile="gold", chamfer=0.022)
        for sy, sz, s in [(0.28, 1.88, 0.20), (0.38, 1.60, 0.22), (0.36, 1.28, 0.20), (0.42, 0.94, 0.22), (0.50, 0.58, 0.20), (0.42, 0.26, 0.18)]:
            K.octahedron(bm, uv, (0, sy + 0.06, sz), s * 0.78, s * 1.15, s * 1.10, tile="ruby_spine")

    def build_head(bm, uv):
        K.tapered(bm, uv, (0, -0.14, 1.72), (0.64, 0.68), (0.56, 0.62), 0.56, tile="teal_aztec", chamfer=0.055)
        K.cbox(bm, uv, (0, -0.60, 1.60), (0.34, 0.34, 0.26), tile="coral", face_tiles={"front": "snout_front"}, chamfer=0.035)
        for sx in (-1, 1):
            K.cbox(bm, uv, (sx * 0.24, -0.42, 1.74), (0.24, 0.24, 0.26), tile="coral",
                   face_tiles={"front": "eye_front", "left" if sx == -1 else "right": "eye_front"}, chamfer=0.022)
            for idx, (dz, dy, l) in enumerate([(0.08, -0.02, 0.26), (0.0, 0.0, 0.28), (-0.08, 0.02, 0.22)]):
                K.tapered(bm, uv, (sx * (0.36 + l * 0.35), -0.28 + dy, 1.60 + dz), (l, 0.13), (l * 0.7, 0.09), 0.10,
                          (0, math.radians(sx * (-18 + idx * 18)), math.radians(sx * 18)), tile="cheek_white", chamfer=0.018)
        K.cbox(bm, uv, (0, -0.14, 2.02), (0.56, 0.52, 0.14), tile="gold", chamfer=0.025)
        for ox, oy, h in [(0, -0.18, 0.24), (-0.21, -0.12, 0.18), (0.21, -0.12, 0.18)]:
            K.cbox(bm, uv, (ox, oy, 2.08 + h * 0.5), (0.18, 0.16, h), tile="gold", chamfer=0.022)
            K.octahedron(bm, uv, (ox, oy - 0.09, 2.10 + h * 0.45), 0.06, 0.05, 0.07, tile="emerald_gem")

    def make_back_fin(sx):
        def fn(bm, uv):
            for dz, dy, tilt in [(0.26, 0.24, -28), (0.08, 0.30, -8), (-0.08, 0.30, 8), (-0.26, 0.24, 28)]:
                K.tapered(bm, uv, (sx * 0.32, 0.50 + dy, 0.88 + dz), (0.11, 0.46), (0.06, 0.30), 0.18,
                          (math.radians(tilt), 0, math.radians(sx * 28)), tile="cyan_fin", chamfer=0.02)
        return fn

    bones = [("root", None, (0, 0, 0.45), (0, 0, 1.40)), ("head", "root", (0, -0.10, 1.48), (0, -0.14, 2.15)),
             ("finL", "root", (0.24, 0.38, 0.88), (0.54, 0.84, 0.88)), ("finR", "root", (-0.24, 0.38, 0.88), (-0.54, 0.84, 0.88))]
    assemble_export_render("RoyalSeahorsePet", out_dir, tex_dir, bones, {"root": build_body, "head": build_head, "finL": make_back_fin(1), "finR": make_back_fin(-1)},
                           lambda: K.make_material("Mat_RoyalSeahorse", alb_p, emi_p, emit_strength=1.15), cam_cen=(0, -0.02, 1.12), cam_dist=5.4, top_dist=5.4)


# ==============================================================================
# 8. KRAKEN KING PET (V2 — Chamfered Collar, Ribbed Tentacles & Crown Filigree!)
# ==============================================================================
def build_kraken_king_v2():
    out_dir = os.path.join(PETS_ROOT, "kraken_king")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "kraken_king_albedo.png")
    emi_p = os.path.join(tex_dir, "kraken_king_emit.png")

    def build_head(bm, uv):
        K.polar_dome(bm, uv, [(0.92, 0.90, 0.68, 0.96), (0.90, 0.88, 1.06, 0.72), (0.72, 0.70, 1.40, 0.46), (0.40, 0.39, 1.60, 0.22)],
                     z_top=1.66, z_bot=0.56, tile_top="dome_top", tile_bot="purple_dk", n_seg=12)
        K.polar_dome(bm, uv, [(0.84, 0.82, 0.66, 0.9), (0.72, 0.70, 0.42, 0.6), (0.46, 0.44, 0.24, 0.3)],
                     z_top=0.72, z_bot=0.22, tile_top="purple_dk", tile_bot="purple_dk", n_seg=12)
        for i in range(12):
            ang = (i / 12) * 2.0 * math.pi
            df = abs(((math.degrees(ang) + 90 + 180) % 360) - 180)
            if df < 36: continue
            is_side = (55 <= df <= 125)
            K.cbox(bm, uv, (math.cos(ang) * 0.96, math.sin(ang) * 0.94, 0.68), (0.44, 0.20, 0.24 if is_side else 0.16),
                   (math.radians(18), 0, ang + math.pi * 0.5), tile="gold_spiral" if is_side else "gold", chamfer=0.028)
        for by, sy in [(-0.92, -1), (0.96, 1)]:
            K.cbox(bm, uv, (0, by, 0.62 if sy == -1 else 0.66), (0.38, 0.16, 0.40), (0, math.radians(45), 0), tile="gold", chamfer=0.025)
            K.octahedron(bm, uv, (0, by + sy * 0.09, 0.62 if sy == -1 else 0.66), 0.13, 0.09, 0.15, tile="cyan_gem")
        for sx in (-1, 1):
            K.cbox(bm, uv, (sx * 0.34, -0.84, 0.88), (0.30, 0.18, 0.22), (0, math.radians(sx * -12), math.radians(sx * -14)), tile="purple_dk", face_tiles={"front": "eye_green"}, chamfer=0.022)
            K.cbox(bm, uv, (sx * 0.36, -0.90, 1.06), (0.42, 0.20, 0.20), (0, math.radians(sx * -20), math.radians(sx * -14)), tile="brow_slate", chamfer=0.028)
        K.cbox(bm, uv, (0, -0.04, 1.72), (0.64, 0.56, 0.18), tile="gold", chamfer=0.028)
        K.tapered(bm, uv, (0, -0.22, 1.88), (0.34, 0.22), (0.14, 0.14), 0.28, tile="gold", chamfer=0.025)
        K.octahedron(bm, uv, (0, -0.34, 1.82), 0.13, 0.10, 0.16, tile="cyan_gem")
        for sx in (-1, 1):
            K.tapered(bm, uv, (sx * 0.26, -0.10, 1.84), (0.16, 0.16), (0.09, 0.09), 0.22, tile="gold", chamfer=0.02)
            K.tube(bm, uv, [Vector((sx * 0.32, -0.02, 1.74)), Vector((sx * 0.52, -0.04, 1.82)), Vector((sx * 0.56, -0.08, 1.98)), Vector((sx * 0.44, -0.10, 2.08))], [0.14, 0.12, 0.09, 0.05], tile="horn", chamfer=0.02)

    def build_tentacles(bm, uv):
        for k in range(8):
            a = math.radians(k * 45 + 22.5)
            dx, dy = math.cos(a), math.sin(a)
            pts = [Vector((dx * 0.56, dy * 0.56, 0.56)), Vector((dx * 0.94, dy * 0.94, 0.44)), Vector((dx * 1.10, dy * 1.10, 0.14)), Vector((dx * 1.24, dy * 1.24, 0.26)), Vector((dx * 1.12, dy * 1.12, 0.46))]
            K.tube(bm, uv, pts, [0.28, 0.26, 0.23, 0.19, 0.14], tile="magenta", extend=0.03, chamfer=0.032, band_ring_tile="purple_dk")
            K.cbox(bm, uv, (dx * 1.06, dy * 1.06, 0.08), (0.24, 0.24, 0.16), (0, 0, a), tile="magenta", chamfer=0.028)
            for ps in (pts[2], pts[3], pts[4]):
                K.cbox(bm, uv, ps + Vector((dx * 0.06, dy * 0.06, 0.02)), (0.11, 0.11, 0.11), tile="sucker_cyan", chamfer=0.018)

    bones = [("root", None, (0, 0, 0.55), (0, 0, 1.75)), ("tentacles", "root", (0, 0, 0.50), (0, 0, 0.05))]
    assemble_export_render("KrakenKingPet", out_dir, tex_dir, bones, {"root": build_head, "tentacles": build_tentacles},
                           lambda: K.make_material("Mat_KrakenKing", alb_p, emi_p, emit_strength=1.18), cam_cen=(0, 0, 0.96), cam_dist=5.6, top_dist=5.8)


# ==============================================================================
# 9. CORAL AXOLOTL PET (V2 — Sculpted Rounded Head, Scalloped Armor, Individual Toes!)
# ==============================================================================
def build_coral_axolotl_v2():
    out_dir = os.path.join(PETS_ROOT, "coral_axolotl")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=40.0)
    alb_p = os.path.join(tex_dir, "coral_axolotl_albedo.png")
    emi_p = os.path.join(tex_dir, "coral_axolotl_emit.png")

    def build_body(bm, uv):
        K.polar_dome(bm, uv, [(0.62, 0.88, 0.52, 0.96), (0.54, 0.78, 0.78, 0.70), (0.38, 0.56, 0.98, 0.44), (0.18, 0.28, 1.06, 0.20)],
                     z_top=1.08, z_bot=0.46, tile_top="back_mosaic", tile_bot="sky", n_seg=12, offset=(0, 0.10, 0))
        K.tapered(bm, uv, (0, 0.08, 0.36), (0.94, 1.38), (1.16, 1.66), 0.36, tile="sky", chamfer=0.05)
        K.tapered(bm, uv, (0, 0.08, 0.18), (0.76, 1.18), (0.94, 1.38), 0.10, tile="cream", chamfer=0.03)
        # Overlapping 3D Scalloped Golden Flank Armor Plates!
        for sx in (-1, 1):
            for idx, by in enumerate((-0.40, -0.14, 0.12, 0.38, 0.62)):
                K.cbox(bm, uv, (sx * (0.62 + (0.02 if idx % 2 == 0 else -0.01)), by, 0.52), (0.16, 0.24, 0.15), (0, math.radians(sx * -24), 0), tile="gold", chamfer=0.024)
        K.cbox(bm, uv, (0, 0.86, 0.52), (0.64, 0.16, 0.50), tile="gold", chamfer=0.03)
        # 4 Stubby Feet with 3 Distinct Rounded Coral Toes each!
        for sx in (-1, 1):
            for fy in (-0.42, 0.44):
                K.tapered(bm, uv, (sx * 0.46, fy, 0.16), (0.28, 0.32), (0.30, 0.34), 0.26, tile="cream", chamfer=0.035)
                for tx in (-0.09, 0.0, 0.09):
                    K.cbox(bm, uv, (sx * 0.46 + tx, fy - 0.16, 0.055), (0.08, 0.11, 0.11), tile="coral_gill", chamfer=0.018)

    def build_head(bm, uv):
        # Soft Chamfered Adorable Axolotl Head + Rounded Cheeks + Smiling Snout Ridge!
        K.tapered(bm, uv, (0, -0.82, 0.54), (0.94, 0.66), (0.84, 0.60), 0.58, tile="cream", chamfer=0.075)
        K.cbox(bm, uv, (0, -1.10, 0.42), (0.50, 0.18, 0.18), tile="cream", chamfer=0.035)
        K.cbox(bm, uv, (0, -1.12, 0.50), (0.38, 0.12, 0.10), tile="cream", chamfer=0.022)
        for sx in (-1, 1):
            K.cbox(bm, uv, (sx * 0.34, -1.06, 0.58), (0.26, 0.22, 0.28), tile="cream",
                   face_tiles={"front": "eye_front", "left" if sx == -1 else "right": "eye_front"}, chamfer=0.025)
            K.cbox(bm, uv, (sx * 0.48, -0.86, 0.44), (0.14, 0.18, 0.15), tile="gold", chamfer=0.022)
        K.cbox(bm, uv, (0, -0.88, 0.86), (0.38, 0.30, 0.14), (math.radians(16), 0, 0), tile="gold", chamfer=0.025)
        K.octahedron(bm, uv, (0, -0.92, 0.98), 0.14, 0.12, 0.20, (math.radians(14), 0, 0), tile="cyan_gem")
        for sx in (-1, 1):
            g_all = [(sx * 0.46, -0.58, 0.76), (sx * 0.58, -0.56, 0.88), (sx * 0.70, -0.54, 1.00), (sx * 0.82, -0.52, 1.12), (sx * 0.88, -0.50, 1.22), (sx * 0.64, -0.64, 1.04), (sx * 0.78, -0.44, 1.02),
                     (sx * 0.48, -0.60, 0.58), (sx * 0.64, -0.60, 0.64), (sx * 0.80, -0.60, 0.72), (sx * 0.96, -0.58, 0.78), (sx * 1.08, -0.56, 0.84), (sx * 0.84, -0.68, 0.82), (sx * 0.88, -0.52, 0.64),
                     (sx * 0.46, -0.62, 0.40), (sx * 0.62, -0.64, 0.42), (sx * 0.78, -0.64, 0.44), (sx * 0.92, -0.64, 0.46), (sx * 0.78, -0.72, 0.52)]
            K.voxels(bm, uv, g_all, 0.12, tile="coral_gill", overlap=1.10, chamfer=0.018)

    def build_tail(bm, uv):
        K.tube(bm, uv, [Vector((0, 0.84, 0.52)), Vector((0, 1.18, 0.66)), Vector((0, 1.54, 0.74)), Vector((0, 1.88, 0.62))], [0.22, 0.18, 0.15, 0.10], tile="peach_spine", chamfer=0.025)
        for lx, ly, lz, rx, ry, rz, tilt in [(0, 1.16, 0.92, 0.24, 0.34, 0.36, -18), (0, 1.46, 0.98, 0.22, 0.36, 0.38, -10), (0, 1.72, 0.86, 0.18, 0.30, 0.30, 18),
                                             (0, 1.18, 0.36, 0.24, 0.32, 0.32, 16), (0, 1.48, 0.38, 0.20, 0.34, 0.32, 8), (0, 1.74, 0.44, 0.16, 0.26, 0.26, -12),
                                             (0.10, 1.38, 0.72, 0.16, 0.28, 0.26, 0), (-0.10, 1.38, 0.72, 0.16, 0.28, 0.26, 0)]:
            K.octahedron(bm, uv, (lx, ly, lz), rx, ry, rz, (math.radians(tilt), 0, 0), tile="crystal_tail")

    bones = [("root", None, (0, 0, 0.45), (0, 0.45, 0.45)), ("head", "root", (0, -0.52, 0.52), (0, -1.12, 0.52)), ("tail", "root", (0, 0.84, 0.52), (0, 1.90, 0.62))]
    assemble_export_render("CoralAxolotlPet", out_dir, tex_dir, bones, {"root": build_body, "head": build_head, "tail": build_tail},
                           lambda: K.make_material("Mat_CoralAxolotl", alb_p, emi_p, emit_strength=1.12), cam_cen=(0, 0.22, 0.62), cam_dist=5.8, top_dist=6.4)


# ==============================================================================
# 10. SPECTRAL SERPENT PET (V2 — Chamfered Armored Coils, Sculpted Skull & Voxel Tail!)
# ==============================================================================
def build_spectral_serpent_v2():
    out_dir = os.path.join(PETS_ROOT, "spectral_serpent")
    tex_dir = os.path.join(out_dir, "textures")
    K = PetMeshKit(tex_dir, px_per_unit=38.0)
    alb_p = os.path.join(tex_dir, "spectral_serpent_albedo.png")
    emi_p = os.path.join(tex_dir, "spectral_serpent_emit.png")

    def build_coil(bm, uv):
        for sx in (-1, 1):
            pts = [Vector((sx * 0.08, 0.70, 1.14)), Vector((sx * 0.46, 0.64, 1.06)), Vector((sx * 0.78, 0.34, 0.86)),
                   Vector((sx * 0.84, -0.06, 0.56)), Vector((sx * 0.68, -0.46, 0.28)), Vector((sx * 0.34, -0.62, 0.22))]
            ws = [0.54, 0.50, 0.48, 0.46, 0.50, 0.40]
            for i in range(len(pts) - 1):
                t = "gold_meander" if i == 1 else (("cuff_anchor" if sx == -1 else "cuff_wheel") if i == 3 else "serpent_rib")
                K.seg(bm, uv, pts[i], pts[i + 1], ws[i], ws[i], ws[i + 1], ws[i + 1], tile=t, extend=0.05, chamfer=0.045)
        K.cbox(bm, uv, (0, 0.72, 1.14), (0.56, 0.48, 0.54), tile="serpent_back", chamfer=0.045)
        K.tube(bm, uv, [Vector((0, 0.62, 1.24)), Vector((0, 0.22, 1.38)), Vector((0, -0.26, 1.36)), Vector((0, -0.58, 1.28))],
               [0.48, 0.44, 0.40, 0.36], tile="serpent_rib", extend=0.04, chamfer=0.04)
        # Sculpted Voxel-Clustered Violet Spectral Crystal Tail!
        K.tube(bm, uv, [Vector((-0.34, -0.62, 0.22)), Vector((0, -0.64, 0.20)), Vector((0.34, -0.62, 0.22))], [0.36, 0.34, 0.36], tile="violet_crystal", chamfer=0.035)
        K.voxels(bm, uv, [(0, -0.46, 0.26), (-0.14, -0.40, 0.28), (0.14, -0.40, 0.28), (0, -0.26, 0.34), (0, -0.10, 0.42)], 0.19, tile="violet_crystal", chamfer=0.025)
        for dy, dz, h, tilt in [(-0.34, 1.48, 0.32, -16), (-0.04, 1.54, 0.40, -10), (0.26, 1.50, 0.42, -4), (0.56, 1.38, 0.36, 14), (0.78, 1.18, 0.30, 34)]:
            K.octahedron(bm, uv, (0, dy, dz + h * 0.38), 0.14, 0.18, h * 0.62, (math.radians(tilt), 0, 0), tile="violet_crystal")

    def build_head(bm, uv):
        # Deeply Sculpted Chamfered Ivory Dragon Skull!
        K.tapered(bm, uv, (0, -0.78, 1.28), (0.58, 0.56), (0.64, 0.54), 0.42, (math.radians(14), 0, 0), tile="bone", face_tiles={"top": "bone_spiral"}, chamfer=0.045)
        K.tapered(bm, uv, (0, -1.10, 1.16), (0.30, 0.34), (0.48, 0.42), 0.30, (math.radians(24), 0, 0), tile="bone", chamfer=0.038)
        K.cbox(bm, uv, (0, -1.04, 1.30), (0.22, 0.34, 0.12), (math.radians(20), 0, 0), tile="bone", chamfer=0.022)
        for sx in (-1, 1):
            K.cbox(bm, uv, (sx * 0.24, -0.98, 1.24), (0.22, 0.22, 0.18), (math.radians(12), math.radians(sx * -16), math.radians(sx * -22)),
                   tile="bone", face_tiles={"front": "eye_cyan", "left" if sx == -1 else "right": "eye_cyan"}, chamfer=0.02)
            K.seg(bm, uv, (sx * 0.28, -0.72, 1.32), (sx * 0.54, -0.46, 1.54), 0.18, 0.16, 0.08, 0.08, tile="bone", chamfer=0.02)
            K.seg(bm, uv, (sx * 0.30, -0.78, 1.16), (sx * 0.50, -0.58, 1.28), 0.14, 0.14, 0.07, 0.07, tile="bone", chamfer=0.018)
            K.cbox(bm, uv, (sx * 0.12, -1.18, 0.94), (0.09, 0.09, 0.18), tile="cyan_fang", chamfer=0.015)

    bones = [("root", None, (0, 0, 0.35), (0, 0, 1.35)), ("head", "root", (0, -0.56, 1.28), (0, -1.20, 1.16))]
    assemble_export_render("SpectralSerpentPet", out_dir, tex_dir, bones, {"root": build_coil, "head": build_head},
                           lambda: K.make_material("Mat_SpectralSerpent", alb_p, emi_p, emit_strength=1.22), cam_cen=(0, -0.05, 0.92), cam_dist=5.4, top_dist=5.6)


if __name__ == "__main__":
    build_coral_crab_v2()
    build_temple_turtle_v2()
    build_nautilus_v2()
    build_abyss_angler_v2()
    build_celestial_manta_v2()
    build_lunar_jelly_v2()
    build_royal_seahorse_v2()
    build_kraken_king_v2()
    build_coral_axolotl_v2()
    build_spectral_serpent_v2()
    print("ALL_10_PETS_V2_BLENDER_OK")
