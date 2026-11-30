"""
1:1 Procedural Hybrid-Voxel Magma Dragon World Boss in Blender 5.2 — Iteration 3
Major sculptural & fidelity overhaul from Iter 2 six-view critique:
  1. Rebuilt Chest & Ribcage: eliminated flat square front chest box -> sculpted V-tapered armored chest
     narrowing sharply to a keel between forelegs, wrapped by 3 pairs of smooth C-curved bone ribs +
     angled bone collarbones + lower rib-fangs framing a dark-bezeled blazing octahedral Magma Heart!
  2. Rebuilt Cathedral Bat-Canopy Wings: sharp peaked wrist apex (NO flat horizontal roof!), sweeping
     wide outward-and-downward in a majestic arch, lifted trailing edges cleanly ABOVE the hips & tail
     with sharp pointed finger tips & rich dark-crimson velvety leather + delicate internal lava veins!
  3. Dense Chiseled Brick Armor on Forearms, Thighs, Shins, Torso & Neck: layered small beveled basalt
     & crimson volcanic armor bricks replacing smooth tubes -> 5x richer authentic brick-voxel detail!
  4. Compact Massive 4-Talon Bear/Dragon Paws with steeper curved dark-obsidian claws & clean glowing
     ankle slits (no bright orange ankle blocks!) + cleanly placed R6 scale dummy (zero claw clipping!).
  5. Sleeker ferocious dragon skull, pure matte-obsidian jagged antlers (no candy-striped orange bands!),
     dark crimson-basalt armored neck throat chevrons, and gracefully tapered curled tail with
     multi-sharded fiery red-orange Crystal Mace collared in radiating bone thorns!
  6. Seamless dark museum studio cyclorama matching the concept sheet backdrop!
"""
import os
import sys
import math
import bmesh
import bpy
from mathutils import Vector, Matrix, Euler

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\magma_dragon_boss"
TEX_DIR = os.path.join(OUT_DIR, "textures")
REN_DIR = os.path.join(OUT_DIR, "renders")
ANIM_DIR = os.path.join(OUT_DIR, "anim_60fps")
os.makedirs(REN_DIR, exist_ok=True)
os.makedirs(ANIM_DIR, exist_ok=True)


def srgb(hex_str):
    h = hex_str.lstrip("#")
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    def to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (to_lin(r), to_lin(g), to_lin(b), 1.0)


MAT_NAMES = [
    "basalt",        # 0: Textured chiseled dark volcanic charcoal-basalt stone + sparse ember cracks
    "basalt_dark",   # 1: Deep smoked obsidian stone (antlers, skull, heavy armor)
    "crimson_plate", # 2: Textured volcanic blood-crimson armor plates (pauldrons, gauntlets, back scales)
    "bone",          # 3: Weathered warm tan-bone (ribs, dorsal spines, lower jaw, wrist claws, shoulder blade)
    "bone_ivory",    # 4: Pale ivory-cream (giant saber-fangs & teeth)
    "bronze",        # 5: Warm forged bronze-copper (wing buckles, paw knuckles, spine vertebra frames)
    "claw_dark",     # 6: Dark smoked obsidian-slate talons
    "magma_glow",    # 7: Rich saturated molten fiery ORANGE magma (seams, inner joints, runes)
    "magma_hot",     # 8: Bright golden-amber blazing core (Heart crystal center, tail mace tip, glowing eyes!)
    "magma_deep",    # 9: Deep fiery lava-crimson socket (recessed chest heart cavity & outer crystal facets)
    "wing_membrane", # 10: Velvety crimson tattered wing leather + delicate molten orange lava cracks!
    "scale_dummy",   # 11: Matte light-grey R6 Roblox scale dummy (preview only)
    "belly_amber",   # 12: Warm glowing burnt-copper/amber under-tail scutes (rich warm glow, NOT neon!)
]
M = {nm: idx for idx, nm in enumerate(MAT_NAMES)}


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def load_img(fname, colorspace="sRGB"):
    path = os.path.join(TEX_DIR, fname)
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    try:
        img.pack()
    except Exception:
        pass
    return img


def make_materials():
    mats = []
    specs = {
        "basalt":        dict(col="#423438", rough=0.66, metal=0.10, tex=("basalt_albedo.png", "basalt_emissive.png", 1.15)),
        "basalt_dark":   dict(col="#34292E", rough=0.62, metal=0.14),
        "crimson_plate": dict(col="#882622", rough=0.58, metal=0.12, tex=("crimson_armor_albedo.png", "crimson_armor_emissive.png", 1.15)),
        "bone":          dict(col="#C99A70", rough=0.64, metal=0.04),
        "bone_ivory":    dict(col="#EBD6B4", rough=0.44, metal=0.02),
        "bronze":        dict(col="#BE7E4B", rough=0.48, metal=0.34),
        "claw_dark":     dict(col="#403539", rough=0.44, metal=0.18),
        "magma_glow":    dict(col="#E84E04", rough=0.28, metal=0.00, emit=("#F25204", 1.45)),
        "magma_hot":     dict(col="#FFB018", rough=0.20, metal=0.00, emit=("#FF960C", 2.25)),
        "magma_deep":    dict(col="#961806", rough=0.36, metal=0.00, emit=("#BD2204", 1.05)),
        "wing_membrane": dict(col="#7C2020", rough=0.72, metal=0.04, tex=("wing_albedo.png", "wing_emissive.png", 1.55)),
        "scale_dummy":   dict(col="#DCDCE0", rough=0.76, metal=0.00),
        "belly_amber":   dict(col="#B54614", rough=0.50, metal=0.08, emit=("#D64B08", 0.55)),
    }

    for nm in MAT_NAMES:
        sp = specs[nm]
        mat = bpy.data.materials.new(name=f"Mat_{nm}")
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = srgb(sp["col"])
        bsdf.inputs["Roughness"].default_value = sp["rough"]
        bsdf.inputs["Metallic"].default_value = sp["metal"]
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.26

        if "tex" in sp:
            alb_fn, emi_fn, emi_str = sp["tex"]
            t_alb = nt.nodes.new("ShaderNodeTexImage")
            t_alb.image = load_img(alb_fn, "sRGB")
            nt.links.new(t_alb.outputs["Color"], bsdf.inputs["Base Color"])

            t_emi = nt.nodes.new("ShaderNodeTexImage")
            t_emi.image = load_img(emi_fn, "sRGB")
            if "Emission Color" in bsdf.inputs:
                nt.links.new(t_emi.outputs["Color"], bsdf.inputs["Emission Color"])
                bsdf.inputs["Emission Strength"].default_value = emi_str

        if "emit" in sp:
            ec, estr = sp["emit"]
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = srgb(ec)
                bsdf.inputs["Emission Strength"].default_value = estr

        mats.append(mat)
    return mats


# ------------------------------------------------------------------
# Crisp Faceted Hybrid-Voxel Geometry Builders
# ------------------------------------------------------------------
def _apply_box_uv(bm, faces, scale=0.45):
    uv_layer = bm.loops.layers.uv.verify()
    for f in faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x * scale, co.y * scale
            elif ax >= ay and ax >= az:
                u, v = co.y * scale, co.z * scale
            else:
                u, v = co.x * scale, co.z * scale
            loop[uv_layer].uv = (u, v)


def add_chiseled_block(bm, center, size, rot_euler=(0, 0, 0), mat_idx=0, chamfer=0.14):
    sx, sy, sz = size
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    for v in verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    edges = list({e for v in verts for e in v.link_edges})
    ch_off = min(sx, sy, sz) * chamfer
    if ch_off > 0.004:
        bev = bmesh.ops.bevel(bm, geom=edges, offset=ch_off, segments=1, affect="EDGES", clamp_overlap=True)
        verts = [v for v in (set(verts) | set(bev["verts"])) if v.is_valid]
    faces = list({f for v in verts for f in v.link_faces if f.is_valid})

    rot_m = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    mat_xf = Matrix.Translation(Vector(center)) @ rot_m
    for v in verts:
        v.co = mat_xf @ v.co
    for f in faces:
        f.material_index = mat_idx
        f.smooth = False
    _apply_box_uv(bm, faces)
    return faces


def _frame_from_dir(tang, up_hint=Vector((0, 0, 1))):
    t = tang.normalized()
    u = up_hint.normalized()
    if abs(t.dot(u)) > 0.96:
        u = Vector((1, 0, 0))
    right = t.cross(u).normalized()
    up = right.cross(t).normalized()
    return right, up, t


def add_brick_ring_limb(bm, p0, p1, r0, r1, n_rings=3, n_sides=6, mat_cycle=(0, 2), core_mat=1):
    """Wrap a limb segment p0 -> p1 in dense stacked rings of chiseled beveled armor bricks!
    Replaces plain smooth cylinders with authentic stepped volcanic brick armor!
    """
    v0, v1 = Vector(p0), Vector(p1)
    dv = v1 - v0
    seg_len = dv.length
    if seg_len < 1e-4:
        return
    right, up, fwd = _frame_from_dir(dv, Vector((0, 1, 0)))
    # Inner dark core (tightly recessed so armor bricks sit solidly with crisp crevices!)
    add_prism(bm, v0, v1, (r0 * 0.78, r0 * 0.78), (r1 * 0.78, r1 * 0.78), core_mat, sides=n_sides, up_hint=up)

    ring_h = seg_len / float(n_rings)
    for ir in range(n_rings):
        t = (ir + 0.5) / float(n_rings)
        rc = v0.lerp(v1, t)
        rad = r0 + (r1 - r0) * t
        rot_off = (math.pi / n_sides) if (ir % 2 == 1) else 0.0
        for k in range(n_sides):
            ang = k * math.tau / n_sides + rot_off
            rad_dir = right * math.cos(ang) + up * math.sin(ang)
            tang_dir = (-right * math.sin(ang) + up * math.cos(ang))
            pos = rc + rad_dir * (rad * 0.83)
            rot_m = Matrix((tang_dir, fwd, rad_dir)).transposed().to_4x4()
            bw = (math.tau * rad / n_sides) * 0.92
            mat_i = mat_cycle[(ir + k) % len(mat_cycle)]
            add_chiseled_block(bm, pos, (bw, ring_h * 0.94, rad * 0.34), rot_m.to_euler("XYZ"), mat_i, chamfer=0.14)


def add_prism(bm, p0, p1, r0_xy, r1_xy, mat_idx=0, sides=6, up_hint=Vector((0, 0, 1)), cap=True):
    v0, v1 = Vector(p0), Vector(p1)
    dv = v1 - v0
    if dv.length < 1e-5:
        return []
    right, up, _ = _frame_from_dir(dv, up_hint)
    rings = []
    for pos, (rx, rz) in ((v0, r0_xy), (v1, r1_xy)):
        ring = []
        for k in range(sides):
            ang = (k + 0.5) * math.tau / sides
            pt = pos + right * (math.cos(ang) * rx) + up * (math.sin(ang) * rz)
            ring.append(bm.verts.new(pt))
        rings.append(ring)
    faces = []
    for k in range(sides):
        kn = (k + 1) % sides
        try:
            f = bm.faces.new([rings[0][k], rings[0][kn], rings[1][kn], rings[1][k]])
            f.material_index = mat_idx
            f.smooth = False
            faces.append(f)
        except ValueError:
            pass
    if cap:
        for r_verts, rev in ((rings[0], True), (rings[1], False)):
            try:
                f = bm.faces.new(list(reversed(r_verts)) if rev else r_verts)
                f.material_index = mat_idx
                f.smooth = False
                faces.append(f)
            except ValueError:
                pass
    _apply_box_uv(bm, faces)
    return faces


def add_curved_spike(bm, pts, radii, mat_idx=3, sides=4, up_hint=Vector((0, 0, 1))):
    vpts = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(vpts):
        if i == 0:
            tang = vpts[1] - vpts[0]
        elif i == len(vpts) - 1:
            tang = vpts[-1] - vpts[-2]
        else:
            tang = vpts[i + 1] - vpts[i - 1]
        if tang.length < 1e-5:
            tang = Vector((0, 0, 1))
        right, up, _ = _frame_from_dir(tang, up_hint)
        r = radii[i]
        rx, rz = r if isinstance(r, tuple) else (r, r)
        if i == len(vpts) - 1 and max(rx, rz) < 0.015:
            rings.append([bm.verts.new(p)])
        else:
            ring = []
            for k in range(sides):
                ang = (k + 0.5) * math.tau / sides
                ring.append(bm.verts.new(p + right * (math.cos(ang) * rx) + up * (math.sin(ang) * rz)))
            rings.append(ring)

    faces = []
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        if len(r1) == 1:
            tip_v = r1[0]
            for k in range(len(r0)):
                kn = (k + 1) % len(r0)
                try:
                    f = bm.faces.new([r0[k], r0[kn], tip_v])
                    f.material_index = mat_idx
                    f.smooth = False
                    faces.append(f)
                except ValueError:
                    pass
        else:
            for k in range(sides):
                kn = (k + 1) % sides
                try:
                    f = bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
                    f.material_index = mat_idx
                    f.smooth = False
                    faces.append(f)
                except ValueError:
                    pass
    if len(rings[0]) >= 3:
        try:
            f = bm.faces.new(list(reversed(rings[0])))
            f.material_index = mat_idx
            f.smooth = False
            faces.append(f)
        except ValueError:
            pass
    _apply_box_uv(bm, faces)
    return faces


def add_rune_buckle(bm, pos, tang, up_hint, size_xyz, frame_mat=M["bronze"], glow_mat=M["magma_glow"]):
    right, up, fwd = _frame_from_dir(Vector(tang), Vector(up_hint))
    rot_m = Matrix((right, fwd, up)).transposed().to_4x4()
    rot_e = rot_m.to_euler("XYZ")
    sx, sy, sz = size_xyz
    add_chiseled_block(bm, pos, (sx, sy, sz), rot_e, frame_mat, chamfer=0.12)
    for s_up in (-1, 1):
        g_pos = Vector(pos) + up * (s_up * sz * 0.44)
        add_chiseled_block(bm, g_pos, (sx * 0.40, sy * 0.46, sz * 0.16), rot_e, glow_mat, chamfer=0.05)
    for s_r in (-1, 1):
        g_pos = Vector(pos) + right * (s_r * sx * 0.44)
        add_chiseled_block(bm, g_pos, (sx * 0.16, sy * 0.42, sz * 0.38), rot_e, glow_mat, chamfer=0.05)


def add_crystal_gem(bm, center, rx, ry, rz, rot_euler=(0, 0, 0), mat_idx=M["magma_hot"]):
    verts_local = [
        Vector((0, -ry, 0)),
        Vector((0,  ry, 0)),
        Vector((-rx, 0, 0)),
        Vector(( rx, 0, 0)),
        Vector((0, 0,  rz)),
        Vector((0, 0, -rz)),
    ]
    xf = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    vs = [bm.verts.new(xf @ v) for v in verts_local]
    tris = [
        (0, 4, 2), (0, 3, 4), (0, 2, 5), (0, 5, 3),
        (1, 2, 4), (1, 4, 3), (1, 5, 2), (1, 3, 5),
    ]
    faces = []
    for a, b, c in tris:
        try:
            f = bm.faces.new([vs[a], vs[b], vs[c]])
            f.material_index = mat_idx
            f.smooth = False
            faces.append(f)
        except ValueError:
            pass
    return faces


def finalize_mesh(name, bm, mats):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for mat in mats:
        obj.data.materials.append(mat)
    return obj


# ------------------------------------------------------------------
# 1. SCULPTED V-TAPERED VOLCANIC CHEST, CURVED RIBCAGE & MAGMA HEART
# ------------------------------------------------------------------
def build_chest_and_torso(mats):
    bm = bmesh.new()

    # Tapered sculptural torso profile (deep broad muscular chest narrowing cleanly to athletic hips!)
    rings = [
        (-2.25, 2.55, 0.92, 0.96),  # Front sculpted chest prow
        (-1.68, 2.62, 1.28, 1.24),  # Deepest chest barrel
        (-1.02, 2.58, 1.22, 1.15),  # Mid chest
        (-0.35, 2.52, 1.04, 0.98),  # Athletic dragon waist
        ( 0.30, 2.52, 0.98, 0.94),  # Rear waist
        ( 0.95, 2.54, 1.10, 1.00),  # Muscular hips (slightly higher!)
        ( 1.55, 2.40, 0.94, 0.88),  # Tail transition
    ]

    # Tight dark obsidian inner structural hull
    for i in range(len(rings) - 1):
        y0, z0, rx0, rz0 = rings[i]
        y1, z1, rx1, rz1 = rings[i + 1]
        add_prism(bm, (0, y0, z0), (0, y1, z1), (rx0 * 0.82, rz0 * 0.82), (rx1 * 0.82, rz1 * 0.82), M["basalt_dark"], sides=10)

    # Dense chiseled overlapping basalt & crimson scale-brick shell (12 bricks per ring, staggered!)
    for i in range(len(rings) - 1):
        y0, z0, rx0, rz0 = rings[i]
        y1, z1, rx1, rz1 = rings[i + 1]
        ym, zm = (y0 + y1) * 0.5, (z0 + z1) * 0.5
        rxm, rzm = (rx0 + rx1) * 0.5, (rz0 + rz1) * 0.5
        seg_l = abs(y1 - y0) * 1.04
        n_b = 12

        for k in range(n_b):
            ang = (k + (0.5 if i % 2 else 0.0)) * math.tau / n_b
            cx = math.sin(ang) * rxm * 0.90
            cz = zm + math.cos(ang) * rzm * 0.90
            if k in (1, 11) and i <= 2:
                mat_i = M["crimson_plate"]
            elif k in (2, 3, 9, 10):
                mat_i = M["basalt"] if (i + k) % 2 == 0 else M["crimson_plate"]
            else:
                mat_i = M["basalt_dark"]
            bw = rxm * 0.54
            bh = rzm * 0.30
            add_chiseled_block(bm, (cx, ym, cz), (bw, seg_l, bh), (0.08, -ang, 0.0), mat_i, chamfer=0.14)

        # Continuous Dorsal Spine Ridge: square bronze vertebra + glowing rune + flanking curved bone spines!
        top_z = zm + rzm * 1.02
        add_rune_buckle(bm, (0, ym, top_z), (0, 1, 0), (0, 0, 1), (0.42, 0.44, 0.32))
        if i >= 1:
            for sx in (-1, 1):
                sp_pts = [
                    (sx * 0.28, ym - 0.10, top_z + 0.02),
                    (sx * 0.34, ym + 0.22, top_z + 0.40),
                    (sx * 0.24, ym + 0.64, top_z + 0.60),
                ]
                add_curved_spike(bm, sp_pts, [0.15, 0.095, 0.01], M["bone"], sides=4)

    # --- SCULPTED V-SHAPED ARMORED CHEST PROW (NO FLAT RED BOX! TAPERS TO FIERCE KEEL!) ---
    # Layered dark-basalt chevron chest wall tapering down from z=3.2 down to sharp keel z=1.15!
    chest_tiers = [
        # (z, y, width, height, mat)
        (3.15, -2.28, 1.56, 0.38, M["basalt_dark"]),
        (2.82, -2.38, 1.44, 0.38, M["basalt"]),
        (2.48, -2.42, 1.32, 0.40, M["basalt_dark"]),
        (2.12, -2.34, 1.08, 0.40, M["basalt"]),
        (1.78, -2.18, 0.80, 0.38, M["basalt_dark"]),
        (1.48, -1.96, 0.52, 0.34, M["basalt"]),
    ]
    for zc, yc, wc, hc, mc in chest_tiers:
        # Angled V-prow left & right half-plates so chest reads rounded/sculpted in BOTH Front and Side views!
        for sx in (-1, 1):
            add_chiseled_block(bm, (sx * wc * 0.28, yc + wc * 0.08, zc), (wc * 0.62, 0.42, hc), (math.radians(-14), 0, sx * math.radians(-24)), mc, chamfer=0.14)

    # --- BLAZING FACETED DIAMOND MAGMA HEART CORE NESTLED IN DARK VOLCANIC SOCKET! ---
    # Deep glowing molten-red diamond recess
    add_crystal_gem(bm, (0.0, -2.52, 2.54), 0.48, 0.28, 0.64, (math.radians(-14), 0, 0), M["magma_deep"])
    # Fiery saturated molten-orange faceted frame
    add_crystal_gem(bm, (0.0, -2.60, 2.54), 0.35, 0.26, 0.48, (math.radians(-14), 0, 0), M["magma_glow"])
    # Blazing golden-amber central hero diamond gem!
    add_crystal_gem(bm, (0.0, -2.70, 2.54), 0.24, 0.24, 0.34, (math.radians(-14), 0, 0), M["magma_hot"])
    # 4 Dark obsidian volcanic socket prongs hugging the heart diamond cleanly (just like ref_front.png!)
    for sx, sz_s in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
        add_chiseled_block(bm, (sx * 0.36, -2.54, 2.54 + sz_s * 0.42), (0.26, 0.24, 0.20), (math.radians(-14), sx * sz_s * math.radians(38), 0), M["basalt_dark"], chamfer=0.10)

    # --- PROUD UNBROKEN CONTINUOUSLY CURVED C-ARC BONE RIBCAGE (HUGGING CLEANLY OVER CHEST ARMOR!) ---
    for sx in (-1, 1):
        # Bold angled bone collarbone arch proud over upper chest!
        cb_pts = [
            (sx * 0.24, -2.64, 3.24),
            (sx * 0.80, -2.38, 3.40),
            (sx * 1.28, -1.82, 3.56),
        ]
        add_curved_spike(bm, cb_pts, [(0.15, 0.17), (0.19, 0.21), (0.14, 0.16)], M["bone"], sides=4)

        # 3 Bold PROUD Unbroken Curved Bone Rib Arcs sweeping smoothly in front of dark volcanic armor around heart!
        rib_specs = [
            # (p0_heart_tip, p1_front_bow, p2_side_wrap, p3_back_root, th)
            ((sx * 0.40, -2.74, 2.86), (sx * 1.04, -2.48, 2.98), (sx * 1.48, -1.96, 3.10), (sx * 1.32, -1.32, 3.00), 0.150),
            ((sx * 0.42, -2.78, 2.44), (sx * 1.08, -2.46, 2.54), (sx * 1.52, -1.88, 2.68), (sx * 1.34, -1.24, 2.60), 0.158),
            ((sx * 0.34, -2.62, 1.98), (sx * 0.94, -2.32, 2.10), (sx * 1.36, -1.78, 2.26), (sx * 1.18, -1.16, 2.20), 0.145),
        ]
        for p0, p1, p2, p3, th in rib_specs:
            add_curved_spike(bm, [p0, p1, p2, p3], [(th * 0.58, th * 0.82), (th, th * 1.08), (th * 1.02, th * 1.10), (th * 0.58, th * 0.76)], M["bone"], sides=4)

        # 2 Lower Sculpted Underbelly Bone Rib-Spikes sweeping cleanly down into the V-keel!
        for k_sub, (y_s, z_s, x_s) in enumerate(((-2.06, 1.82, 0.82), (-1.58, 1.72, 0.74))):
            sp_pts = [
                (sx * x_s, y_s, z_s + 0.18),
                (sx * (x_s * 0.68), y_s + 0.16, z_s - 0.22),
                (sx * (x_s * 0.32), y_s + 0.34, z_s - 0.64),
            ]
            add_curved_spike(bm, sp_pts, [0.13, 0.09, 0.012], M["bone"], sides=4)

        # Sharp pointed bone keel tip at bottom of V-chest!
        if sx == 1:
            add_curved_spike(bm, [(0, -2.22, 1.78), (0, -2.02, 1.36), (0, -1.78, 1.04)], [0.22, 0.15, 0.015], M["bone"], sides=4)

        # ICONIC GIANT CURVED REAR SHOULDER BONE-BLADE hooking cleanly down-back behind each shoulder!
        sh_blade = [
            (sx * 1.10, -0.92, 3.50),
            (sx * 1.50, -0.46, 3.08),
            (sx * 1.56, -0.32, 2.34),
            (sx * 1.34, -0.42, 1.66),
        ]
        add_curved_spike(bm, sh_blade, [(0.16, 0.22), (0.18, 0.26), (0.14, 0.20), (0.015, 0.015)], M["bone"], sides=4)

        # Bold Bone Shoulder Crest Spikes crowning top of shoulders
        add_curved_spike(bm, [(sx * 1.08, -1.52, 3.44), (sx * 1.34, -1.32, 3.88), (sx * 1.44, -1.04, 4.24)], [0.19, 0.12, 0.01], M["bone"], sides=4)
        add_curved_spike(bm, [(sx * 0.88, -1.16, 3.56), (sx * 1.12, -0.88, 4.00), (sx * 1.22, -0.58, 4.28)], [0.17, 0.105, 0.01], M["bone"], sides=4)

        # 3-Tier Shingled Deep-Crimson Shoulder Pauldrons!
        for tier in range(3):
            tz = 3.28 - tier * 0.34
            ty = -1.48 + tier * 0.12
            tx = sx * (1.38 + tier * 0.11)
            add_chiseled_block(bm, (tx, ty, tz), (0.48, 1.12 - tier * 0.08, 0.35), (0.08, sx * 0.44, sx * -0.18), M["crimson_plate"], chamfer=0.14)
        add_chiseled_block(bm, (sx * 1.24, -1.44, 3.58), (0.44, 0.46, 0.34), (0.0, sx * 0.35, 0.0), M["bronze"], chamfer=0.12)

    return finalize_mesh("Dragon_Torso", bm, mats)


# ------------------------------------------------------------------
# 2. GRACEFUL TALL S-CURVED ARMORED NECK
# ------------------------------------------------------------------
def build_neck(mats):
    bm = bmesh.new()
    neck_pts = [
        (0.0, -2.02, 3.26, 0.86, 0.84),
        (0.0, -1.78, 3.86, 0.76, 0.74),
        (0.0, -1.90, 4.46, 0.66, 0.64),
        (0.0, -2.32, 4.96, 0.56, 0.54),
        (0.0, -2.82, 5.18, 0.50, 0.48),
    ]
    for i in range(len(neck_pts) - 1):
        p0, p1 = neck_pts[i], neck_pts[i + 1]
        add_prism(bm, p0[:3], p1[:3], (p0[3] * 0.80, p0[4] * 0.80), (p1[3] * 0.80, p1[4] * 0.80), M["basalt_dark"], sides=8)

    for i in range(len(neck_pts) - 1):
        p0, p1 = Vector(neck_pts[i][:3]), Vector(neck_pts[i + 1][:3])
        r0, r1 = neck_pts[i][3], neck_pts[i + 1][3]
        for sub in (0.20, 0.55, 0.88):
            pm = p0.lerp(p1, sub)
            rm = r0 + (r1 - r0) * sub
            tang = (p1 - p0).normalized()
            pitch = math.atan2(tang.y, tang.z)

            # Sculpted dark-basalt + crimson angled V-throat armor chevrons (zero flat tan stair steps!)
            for sx in (-1, 1):
                tp = pm + Vector((sx * rm * 0.30, -rm * 0.80, 0))
                add_chiseled_block(bm, tp, (rm * 0.64, 0.30, 0.26), (pitch - 0.32, 0, sx * math.radians(-22)), M["basalt"] if sub < 0.7 else M["crimson_plate"], chamfer=0.12)
            # Subtle warm bronze ridge crest at center front throat
            add_chiseled_block(bm, pm + Vector((0, -rm * 0.90, -0.05)), (rm * 0.42, 0.18, 0.14), (pitch - 0.32, 0, 0), M["bronze"], chamfer=0.08)

            for sx in (-1, 1):
                side_p = pm + Vector((sx * rm * 0.82, 0.08, 0))
                mat_s = M["crimson_plate"] if sub > 0.5 else M["basalt"]
                add_chiseled_block(bm, side_p, (0.36, rm * 1.06, 0.28), (pitch - 0.18, sx * 0.22, sx * -0.26), mat_s, chamfer=0.14)
                if sub > 0.5:
                    add_chiseled_block(bm, side_p + Vector((sx * 0.04, 0.14, -0.09)), (0.12, 0.22, 0.06), (pitch - 0.18, 0, 0), M["magma_glow"], chamfer=0.03)

                if sub in (0.20, 0.88):
                    sp0 = pm + Vector((sx * rm * 0.54, rm * 0.60, 0.04))
                    sp1 = sp0 + Vector((sx * 0.16, 0.54, -0.04))
                    add_curved_spike(bm, [sp0, sp0.lerp(sp1, 0.55) + Vector((0, 0, 0.06)), sp1], [0.15, 0.09, 0.01], M["crimson_plate"], sides=4)

            if sub in (0.20, 0.88):
                back_p = pm + Vector((0, rm * 0.86, 0))
                add_rune_buckle(bm, back_p, tang, (0, 1, 0), (0.32, 0.30, 0.26))
                add_curved_spike(bm, [back_p, back_p + Vector((0, 0.38, 0.18)), back_p + Vector((0, 0.66, 0.22))], [0.13, 0.08, 0.01], M["bone"], sides=4)

    return finalize_mesh("Dragon_Neck", bm, mats)


# ------------------------------------------------------------------
# 3. FIERCE DRAGON SKULL, SLEEK SABER FANGS & PURE OBSIDIAN ANTLERS
# ------------------------------------------------------------------
def build_head_and_jaw(mats):
    bm_head = bmesh.new()
    bm_jaw = bmesh.new()

    # Sleeker longer fierce draconic skull & armored snout (raised slightly onto taller neck!)
    add_chiseled_block(bm_head, (0.0, -3.06, 5.36), (1.02, 1.04, 0.62), (math.radians(-8), 0, 0), M["basalt_dark"], chamfer=0.16)
    add_chiseled_block(bm_head, (0.0, -3.72, 5.18), (0.72, 0.96, 0.42), (math.radians(-12), 0, 0), M["basalt"], chamfer=0.16)
    add_chiseled_block(bm_head, (0.0, -4.28, 5.06), (0.48, 0.48, 0.34), (math.radians(-8), 0, 0), M["basalt_dark"], chamfer=0.16)

    # Fine molten orange nasal crest & crimson skull crown
    add_chiseled_block(bm_head, (0.0, -3.56, 5.42), (0.09, 0.94, 0.09), (math.radians(-12), 0, 0), M["magma_glow"], chamfer=0.04)
    add_chiseled_block(bm_head, (0.0, -3.10, 5.66), (0.24, 0.56, 0.20), (math.radians(-18), 0, 0), M["crimson_plate"], chamfer=0.12)
    add_curved_spike(bm_head, [(0, -2.94, 5.66), (0, -2.66, 6.06), (0, -2.40, 6.36)], [0.15, 0.09, 0.01], M["basalt_dark"], sides=4)

    for sx in (-1, 1):
        # Fierce crimson angry V-brow ridges & narrow glowing orange eyes!
        add_chiseled_block(bm_head, (sx * 0.38, -3.38, 5.48), (0.36, 0.68, 0.15), (math.radians(-16), sx * math.radians(-26), sx * math.radians(18)), M["crimson_plate"], chamfer=0.12)
        add_chiseled_block(bm_head, (sx * 0.38, -3.50, 5.30), (0.14, 0.26, 0.10), (math.radians(-10), sx * math.radians(-14), sx * math.radians(20)), M["magma_hot"], chamfer=0.05)

        add_chiseled_block(bm_head, (sx * 0.16, -4.44, 5.14), (0.11, 0.15, 0.11), (0, 0, 0), M["basalt_dark"], chamfer=0.05)

        # 3 Pairs of sharp swept-back bone cheek frills!
        frills = [
            ((sx * 0.46, -2.96, 5.28), (sx * 1.12, -2.54, 5.38), 0.125),
            ((sx * 0.48, -2.90, 5.04), (sx * 1.14, -2.46, 4.98), 0.125),
            ((sx * 0.42, -2.88, 4.80), (sx * 0.92, -2.44, 4.64), 0.105),
        ]
        for p0, p1, r0 in frills:
            add_curved_spike(bm_head, [p0, Vector(p0).lerp(Vector(p1), 0.55), p1], [r0, r0 * 0.50, 0.01], M["bone"], sides=4)

        # --- SLEEK RAZOR-SHARP CURVED IVORY SABER-FANGS (less thick tusks, more deadly saber blades!) ---
        sf1 = [
            (sx * 0.22, -4.22, 4.90),
            (sx * 0.24, -4.28, 4.52),
            (sx * 0.20, -4.22, 4.10),
            (sx * 0.16, -4.12, 3.80),
        ]
        add_curved_spike(bm_head, sf1, [0.092, 0.072, 0.042, 0.006], M["bone_ivory"], sides=5)

        sf2 = [
            (sx * 0.34, -3.96, 4.94),
            (sx * 0.39, -3.98, 4.60),
            (sx * 0.36, -3.92, 4.26),
            (sx * 0.32, -3.84, 4.00),
        ]
        add_curved_spike(bm_head, sf2, [0.078, 0.060, 0.036, 0.006], M["bone_ivory"], sides=5)

        for ty in (-3.76, -3.58, -3.40, -3.22):
            add_curved_spike(bm_head, [(sx * 0.32, ty, 4.92), (sx * 0.33, ty, 4.74)], [0.044, 0.006], M["bone_ivory"], sides=4)
        for ix in (0.06, 0.14):
            add_curved_spike(bm_head, [(sx * ix, -4.34, 4.88), (sx * ix, -4.35, 4.72)], [0.034, 0.006], M["bone_ivory"], sides=4)

        # --- MASSIVE PURE DARK-OBSIDIAN JAGGED BRANCHING ANTLER HORNS (NO CANDY-STRIPE ORANGE BANDS!) ---
        main_antler = [
            (sx * 0.32, -2.96, 5.62),
            (sx * 0.78, -2.52, 6.14),
            (sx * 1.44, -2.08, 6.36),
            (sx * 1.26, -1.52, 7.04),
            (sx * 0.70, -0.96, 7.62),
        ]
        for k in range(len(main_antler) - 1):
            r_a = 0.24 - k * 0.042
            r_b = 0.24 - (k + 1) * 0.042
            if k == len(main_antler) - 2:
                add_curved_spike(bm_head, [main_antler[k], main_antler[k + 1]], [r_a, 0.015], M["basalt"], sides=5)
            else:
                add_prism(bm_head, main_antler[k], main_antler[k + 1], (r_a, r_a * 0.92), (r_b, r_b * 0.92), M["basalt"], sides=5)

        # Towering Inner Crown Prong
        fork_in = [
            (sx * 0.74, -2.52, 6.12),
            (sx * 0.62, -2.26, 6.68),
            (sx * 0.32, -2.02, 7.04),
        ]
        add_curved_spike(bm_head, fork_in, [0.155, 0.10, 0.012], M["basalt"], sides=4)

        # Jagged Outer Antler Prong
        fork_out = [
            (sx * 1.40, -2.08, 6.34),
            (sx * 1.84, -1.96, 6.60),
            (sx * 1.70, -1.76, 7.12),
        ]
        add_curved_spike(bm_head, fork_out, [0.155, 0.10, 0.012], M["basalt"], sides=4)

        # Swept-back lower antler branch (ref_left_side.png!)
        fork_back = [
            (sx * 0.48, -2.70, 5.78),
            (sx * 0.94, -2.02, 5.96),
            (sx * 1.06, -1.36, 6.32),
            (sx * 0.88, -0.74, 6.68),
        ]
        add_curved_spike(bm_head, fork_back, [0.16, 0.12, 0.082, 0.012], M["basalt"], sides=4)

    # --- RIGGED BONE-PLATED LOWER JAW ---
    add_chiseled_block(bm_jaw, (0.0, -3.56, 4.66), (0.52, 1.16, 0.21), (math.radians(-8), 0, 0), M["bone"], chamfer=0.14)
    add_chiseled_block(bm_jaw, (0.0, -4.14, 4.62), (0.36, 0.32, 0.19), (math.radians(-6), 0, 0), M["bone"], chamfer=0.14)
    add_chiseled_block(bm_jaw, (0.0, -3.46, 4.76), (0.34, 0.86, 0.11), (math.radians(-8), 0, 0), M["magma_deep"], chamfer=0.04)
    for sx in (-1, 1):
        for ty in (-4.06, -3.86, -3.66, -3.46):
            add_curved_spike(bm_jaw, [(sx * 0.20, ty, 4.74), (sx * 0.21, ty, 4.90)], [0.036, 0.006], M["bone_ivory"], sides=4)
        add_curved_spike(bm_jaw, [(sx * 0.22, -3.26, 4.56), (sx * 0.26, -3.00, 4.42)], [0.09, 0.01], M["bone"], sides=4)

    return finalize_mesh("Dragon_Head", bm_head, mats), finalize_mesh("Dragon_Jaw", bm_jaw, mats)


# ------------------------------------------------------------------
# 4. CATHEDRAL BAT-CANOPY WINGS (SHARP PEAKED APEX, HIGH CLEAN TAIL GAP!)
# ------------------------------------------------------------------
def build_wing(side, mats):
    """Cathedral-Arch Dragon Wings matched across ALL 4 Views (Front, Side, Back, Top):
      - Sharp highest pointed wrist apex (z=6.80, NO flat horizontal shelf!)
      - Wide dramatic arch sweeping smoothly OUT to x=±6.1m and gracefully DOWN!
      - Trailing tattered bays lifted cleanly ABOVE the hips & tail (z = 2.8..3.4 in side view!)
      - Sharp pointed bat-wing finger tips jutting cleanly below scalloped velvety crimson leather!
    """
    bm = bmesh.new()
    s = side

    p_shldr = Vector((s * 0.90, -0.62, 3.52))
    p_elbow = Vector((s * 2.04,  0.22, 4.48))
    # SHARP HIGHEST POINTED WRIST APEX (matches ref_front.png cathedral peak & ref_left_side.png!)
    p_wrist = Vector((s * 2.86, -0.30, 6.85))

    # Sweeping wide high cathedral-arch leading edge (clears tail & hips cleanly in Side View & opens WIDE in Front/Back!)
    arch_pts = [
        p_wrist,
        Vector((s * 4.20, 0.52, 6.62)),
        Vector((s * 5.30, 1.62, 5.82)),
        Vector((s * 6.08, 2.82, 4.70)),
        Vector((s * 6.42, 3.82, 3.45)),
        Vector((s * 6.28, 4.55, 2.28)),  # High sweeping sharp outer wingtip (cleanly clears tail in side view!)
    ]

    # 3 Radiating Finger Struts lifted cleanly so wing clears hips & tail gracefully in Side View!
    f1_pts = [
        Vector((s * 4.14, 0.56, 6.52)),
        Vector((s * 4.95, 1.92, 5.15)),
        Vector((s * 5.32, 3.12, 3.98)),
        Vector((s * 5.20, 3.90, 2.88)),
    ]
    f2_pts = [
        p_wrist + Vector((s * 0.14, 0.18, -0.24)),
        Vector((s * 3.90, 1.48, 5.08)),
        Vector((s * 4.26, 2.68, 3.98)),
        Vector((s * 4.14, 3.45, 2.96)),
    ]
    f3_pts = [
        p_wrist + Vector((-s * 0.02, 0.24, -0.52)),
        Vector((s * 2.94, 1.32, 4.86)),
        Vector((s * 3.16, 2.28, 3.92)),
        Vector((s * 3.04, 2.85, 3.18)),
    ]
    p_hip_att = Vector((s * 1.15, 0.95, 3.40))

    # --- THICK ARMORED WING ARM ---
    arm_pts = [
        p_shldr,
        p_shldr.lerp(p_elbow, 0.5) + Vector((0, 0.12, -0.06)),
        p_elbow,
        p_elbow.lerp(p_wrist, 0.5) + Vector((s * 0.18, 0.08, 0.04)),
        p_wrist,
    ]
    arm_rad = [(0.34, 0.30), (0.30, 0.26), (0.32, 0.28), (0.28, 0.25), (0.30, 0.26)]
    for i in range(len(arm_pts) - 1):
        add_prism(bm, arm_pts[i], arm_pts[i + 1], arm_rad[i], arm_rad[i + 1], M["basalt"], sides=6)
    for idx_b in (1, 2, 3):
        t_dir = arm_pts[idx_b + 1] - arm_pts[idx_b - 1]
        add_rune_buckle(bm, arm_pts[idx_b], t_dir, (0, -1, 1), (0.44, 0.38, 0.44))

    # Curved bone Elbow Spur
    eb_sp = [
        p_elbow + Vector((-s * 0.10, -0.08, 0.18)),
        p_elbow + Vector((-s * 0.22, -0.52, 0.90)),
        p_elbow + Vector((-s * 0.36, -1.08, 1.44)),
    ]
    add_curved_spike(bm, eb_sp, [0.22, 0.135, 0.01], M["bone"], sides=4)

    # Double Pointed Bone-Tan Wrist Thumb-Claws crowning cathedral wing apex (pointing UP-FWD!)
    wc1 = [p_wrist, p_wrist + Vector((s * 0.10, -0.45, 0.42)), p_wrist + Vector((s * 0.16, -0.88, 0.68))]
    wc2 = [p_wrist + Vector((0, 0.04, -0.34)), p_wrist + Vector((s * 0.06, -0.42, -0.18)), p_wrist + Vector((s * 0.08, -0.80, -0.14))]
    add_curved_spike(bm, wc1, [0.24, 0.14, 0.01], M["bone"], sides=4)
    add_curved_spike(bm, wc2, [0.18, 0.10, 0.01], M["bone"], sides=4)

    # --- GRAND ARCHED LEADING EDGE + SQUARE BRONZE GLOWING BUCKLES ---
    arch_rads = [(0.26, 0.24), (0.24, 0.22), (0.22, 0.20), (0.19, 0.18), (0.15, 0.14), (0.02, 0.02)]
    for i in range(len(arch_pts) - 1):
        if i == len(arch_pts) - 2:
            add_curved_spike(bm, [arch_pts[i], arch_pts[i + 1]], [0.15, 0.01], M["crimson_plate"], sides=5)
        else:
            add_prism(bm, arch_pts[i], arch_pts[i + 1], arch_rads[i], arch_rads[i + 1], M["basalt"], sides=6)
        if i < len(arch_pts) - 2:
            t_dir = arch_pts[i + 1] - arch_pts[i]
            sc = 1.0 - i * 0.10
            add_rune_buckle(bm, arch_pts[i + 1], t_dir, (0, 0, 1), (0.42 * sc, 0.38 * sc, 0.42 * sc))

    # --- 3 RADIATING FINGER STRUTS + SQUARE BRONZE GLOWING BUCKLES ---
    for f_pts in (f1_pts, f2_pts, f3_pts):
        frads = [(0.19, 0.17), (0.16, 0.15), (0.13, 0.12), (0.015, 0.015)]
        for i in range(len(f_pts) - 1):
            if i == len(f_pts) - 2:
                add_curved_spike(bm, [f_pts[i], f_pts[i + 1]], [0.13, 0.01], M["crimson_plate"], sides=4)
            else:
                add_prism(bm, f_pts[i], f_pts[i + 1], frads[i], frads[i + 1], M["basalt"], sides=5)
            if i in (0, 1):
                t_dir = f_pts[i + 1] - f_pts[i]
                sc = 0.88 - i * 0.14
                add_rune_buckle(bm, f_pts[i + 1], t_dir, (s, -0.4, 0.5), (0.35 * sc, 0.30 * sc, 0.35 * sc))

    # --- VELVETY CRIMSON TATTERED WING MEMBRANES (DEEP SCALLOPED ARCHES + POINTED BAT TIPS!) ---
    uv_layer = bm.loops.layers.uv.verify()

    def build_tattered_bay(chain_a, chain_b, n_u=8, n_v=7, tatter_seed=1, scallop_h=1.05):
        def sample_chain(ch, t):
            ft = t * (len(ch) - 1)
            i0 = min(int(ft), len(ch) - 2)
            a = ft - i0
            return ch[i0].lerp(ch[i0 + 1], a)

        grid_f, grid_b = [], []
        thick = 0.028
        mid_a = sample_chain(chain_a, 0.5)
        mid_b = sample_chain(chain_b, 0.5)
        bnorm = (mid_b - mid_a).cross(mid_a - chain_a[0])
        bnorm = bnorm.normalized() if bnorm.length > 1e-5 else Vector((0, 1, 0))

        for iv in range(n_v + 1):
            v_frac = iv / float(n_v)
            pa = sample_chain(chain_a, v_frac)
            pb = sample_chain(chain_b, v_frac)
            row_f, row_b = [], []
            for iu in range(n_u + 1):
                u_frac = iu / float(n_u)
                p = pa.lerp(pb, u_frac)
                if v_frac > 0.50:
                    w_edge = (v_frac - 0.50) / 0.50
                    scallop = math.sin(u_frac * math.pi) * scallop_h * (w_edge ** 1.35)
                    rip = (
                        0.28 * math.sin(u_frac * math.pi * 5.0 + tatter_seed * 2.1)
                        + 0.14 * math.cos(u_frac * math.pi * 9.0 + tatter_seed * 1.3)
                    ) * (w_edge ** 2.0) * math.sin(u_frac * math.pi)
                    p = p + Vector((0, 0, scallop + rip))
                billow = math.sin(u_frac * math.pi) * math.sin(v_frac * math.pi) * 0.08
                pc = p + bnorm * billow
                row_f.append(bm.verts.new(pc + bnorm * thick))
                row_b.append(bm.verts.new(pc - bnorm * thick))
            grid_f.append(row_f)
            grid_b.append(row_b)

        for iv in range(n_v):
            for iu in range(n_u):
                if iv == n_v - 1 and iu == 3 and (tatter_seed in (1, 2)):
                    continue
                u0, u1 = iu / float(n_u), (iu + 1) / float(n_u)
                v0, v1 = iv / float(n_v), (iv + 1) / float(n_v)
                uvs = [(u0, 1.0 - v0), (u1, 1.0 - v0), (u1, 1.0 - v1), (u0, 1.0 - v1)]

                try:
                    ff = bm.faces.new([grid_f[iv][iu], grid_f[iv][iu + 1], grid_f[iv + 1][iu + 1], grid_f[iv + 1][iu]])
                    ff.material_index = M["wing_membrane"]
                    ff.smooth = False
                    for lp, uv in zip(ff.loops, uvs):
                        lp[uv_layer].uv = uv
                except ValueError:
                    pass
                try:
                    fb = bm.faces.new([grid_b[iv][iu], grid_b[iv + 1][iu], grid_b[iv + 1][iu + 1], grid_b[iv][iu + 1]])
                    fb.material_index = M["wing_membrane"]
                    fb.smooth = False
                    for lp, uv in zip(fb.loops, [uvs[0], uvs[3], uvs[2], uvs[1]]):
                        lp[uv_layer].uv = uv
                except ValueError:
                    pass

        for iu in range(n_u):
            if iu == 3 and tatter_seed in (1, 2):
                continue
            try:
                fe = bm.faces.new([grid_f[n_v][iu], grid_f[n_v][iu + 1], grid_b[n_v][iu + 1], grid_b[n_v][iu]])
                fe.material_index = M["wing_membrane"]
                fe.smooth = False
            except ValueError:
                pass

    build_tattered_bay(arch_pts[1:], f1_pts, n_u=7, n_v=7, tatter_seed=1, scallop_h=1.15)
    build_tattered_bay(f1_pts, f2_pts, n_u=7, n_v=7, tatter_seed=2, scallop_h=1.05)
    build_tattered_bay(f2_pts, f3_pts, n_u=7, n_v=7, tatter_seed=3, scallop_h=0.95)
    inner_chain = [p_wrist + Vector((-s * 0.08, 0.22, -0.50)), p_elbow, p_hip_att]
    build_tattered_bay(f3_pts, inner_chain, n_u=6, n_v=6, tatter_seed=4, scallop_h=0.80)

    return finalize_mesh("Dragon_Wing_R" if side > 0 else "Dragon_Wing_L", bm, mats)


# ------------------------------------------------------------------
# 5. DENSE BRICK-ARMORED FORELEG & HINDLEG + COMPACT MASSIVE 4-TALON PAWS
# ------------------------------------------------------------------
def add_giant_paw(bm, paw_center, side, scale=1.0, yaw_deg=0.0):
    """Compact Massive Boss Paw with steep curved bear/dragon talons & stepped bronze knuckles (NO neon ankle block!)"""
    pc = Vector(paw_center)
    rot_z = Matrix.Rotation(math.radians(yaw_deg), 4, "Z")

    def xform(local_pt):
        return pc + (rot_z @ Vector(local_pt)) * scale

    # Solid dark obsidian stepped paw base sitting cleanly on Z = 0.0!
    add_chiseled_block(bm, xform((0.0, 0.14, 0.44)), (1.28 * scale, 1.06 * scale, 0.78 * scale), (0, 0, math.radians(yaw_deg)), M["basalt_dark"], chamfer=0.14)
    # Subtle thin glowing molten crevice tucked deep at wrist/ankle transition!
    add_chiseled_block(bm, xform((0.0, -0.02, 0.86)), (0.58 * scale, 0.52 * scale, 0.10 * scale), (0, 0, math.radians(yaw_deg)), M["magma_glow"], chamfer=0.03)

    # Compact tighter 4-claw fan (more bear/dragon claw mass, less flat splayed toes!)
    toe_specs = [
        (-0.48, -0.20,  16.0, 0.90),
        (-0.16, -0.32,   5.0, 1.06),
        ( 0.16, -0.32,  -5.0, 1.06),
        ( 0.48, -0.20, -16.0, 0.90),
    ]
    for tx, ty, sp_deg, lsc in toe_specs:
        t_ang = math.radians(yaw_deg + sp_deg)
        dir_f = Vector((-math.sin(t_ang), -math.cos(t_ang), 0.0))
        knuckle_p = xform((tx, ty, 0.52))

        add_chiseled_block(bm, knuckle_p, (0.34 * scale, 0.52 * scale, 0.62 * scale), (0, 0, t_ang), M["basalt"], chamfer=0.14)
        add_chiseled_block(bm, knuckle_p + Vector((0, 0, 0.30 * scale)), (0.32 * scale, 0.44 * scale, 0.22 * scale), (math.radians(-14), 0, t_ang), M["bronze"], chamfer=0.12)
        add_chiseled_block(bm, knuckle_p + Vector((0, 0, 0.39 * scale)), (0.11 * scale, 0.11 * scale, 0.05 * scale), (math.radians(-14), 0, t_ang), M["magma_glow"], chamfer=0.02)

        # STEEP MASSIVE CURVED DARK-OBSIDIAN TALON arching up-fwd and plunging sharply into Z = 0.0!
        c0 = knuckle_p + dir_f * (0.18 * scale) + Vector((0, 0, 0.14 * scale))
        c1 = knuckle_p + dir_f * (0.54 * scale * lsc) + Vector((0, 0, 0.04 * scale))
        c2 = knuckle_p + dir_f * (0.78 * scale * lsc) + Vector((0, 0, -0.22 * scale))
        c3 = knuckle_p + dir_f * (0.86 * scale * lsc) + Vector((0, 0, -0.50 * scale))
        add_curved_spike(bm, [c0, c1, c2, c3], [(0.17 * scale, 0.26 * scale), (0.15 * scale, 0.22 * scale), (0.095 * scale, 0.14 * scale), (0.015, 0.015)], M["claw_dark"], sides=5)


def build_foreleg(side, mats):
    bm = bmesh.new()
    s = side

    p_shldr = Vector((s * 1.44, -1.38, 2.86))
    p_elbow = Vector((s * 1.54, -1.04, 1.94))
    p_wrist = Vector((s * 1.84, -1.98, 0.96))
    p_paw   = Vector((s * 1.92, -2.26, 0.00))

    # DENSE CHISELED VOLCANIC BRICK ARMOR wrapping upper arm & forearm!
    add_brick_ring_limb(bm, p_shldr, p_elbow, 0.56, 0.50, n_rings=3, n_sides=6, mat_cycle=(M["basalt"], M["basalt_dark"]), core_mat=M["basalt_dark"])
    add_brick_ring_limb(bm, p_elbow, p_wrist, 0.52, 0.58, n_rings=4, n_sides=6, mat_cycle=(M["crimson_plate"], M["basalt"]), core_mat=M["basalt_dark"])

    # Chunky bronze elbow guard + rear elbow bone spike + glowing molten elbow pit!
    add_chiseled_block(bm, p_elbow + Vector((s * 0.14, 0.24, 0.08)), (0.64, 0.54, 0.48), (math.radians(-22), s * math.radians(14), 0), M["bronze"], chamfer=0.14)
    add_curved_spike(bm, [p_elbow + Vector((s * 0.12, 0.26, 0.12)), p_elbow + Vector((s * 0.24, 0.68, 0.48)), p_elbow + Vector((s * 0.28, 0.98, 0.82))], [0.21, 0.125, 0.01], M["bone"], sides=4)
    add_chiseled_block(bm, p_elbow + Vector((-s * 0.14, -0.24, -0.08)), (0.28, 0.24, 0.24), (0, 0, 0), M["magma_glow"], chamfer=0.06)

    # Bold layered crimson front gauntlet crest + RAZOR vertical glowing magma crack down front forearm!
    for t_seg, sc in ((0.30, 0.95), (0.70, 1.08)):
        pm = p_elbow.lerp(p_wrist, t_seg)
        add_chiseled_block(bm, pm + Vector((s * 0.06, -0.26, 0)), (0.64 * sc, 0.34 * sc, 0.46 * sc), (math.radians(38), s * math.radians(-8), 0), M["crimson_plate"], chamfer=0.14)
    add_prism(bm, p_elbow + Vector((s * 0.08, -0.40, -0.14)), p_wrist + Vector((s * 0.06, -0.46, 0.06)), (0.048, 0.048), (0.056, 0.056), M["magma_hot"], sides=4)

    # Dark basalt & bronze wrist cuff
    add_chiseled_block(bm, p_wrist + Vector((0, 0.02, 0.12)), (1.00, 0.90, 0.38), (math.radians(14), 0, 0), M["basalt_dark"], chamfer=0.12)
    add_chiseled_block(bm, p_wrist + Vector((0, -0.26, 0.14)), (0.86, 0.34, 0.26), (math.radians(16), 0, 0), M["bronze"], chamfer=0.12)

    add_giant_paw(bm, p_paw, side, scale=1.08, yaw_deg=s * -8.0)
    return finalize_mesh("Dragon_Foreleg_R" if side > 0 else "Dragon_Foreleg_L", bm, mats)


def build_hindleg(side, mats):
    bm = bmesh.new()
    s = side

    p_hip  = Vector((s * 1.18, 1.15, 2.52))
    p_knee = Vector((s * 1.38, 0.65, 1.62))
    p_hock = Vector((s * 1.50, 1.50, 0.98))
    p_paw  = Vector((s * 1.52, 1.18, 0.00))

    # DENSE CHISELED VOLCANIC BRICK ARMOR on muscular thigh, shin & ankle (dark core -> zero back-hip orange patches!)
    add_brick_ring_limb(bm, p_hip, p_knee, 0.68, 0.54, n_rings=4, n_sides=6, mat_cycle=(M["basalt"], M["crimson_plate"]), core_mat=M["basalt_dark"])
    add_brick_ring_limb(bm, p_knee, p_hock, 0.46, 0.40, n_rings=3, n_sides=6, mat_cycle=(M["basalt_dark"], M["basalt"]), core_mat=M["basalt_dark"])
    add_brick_ring_limb(bm, p_hock, p_paw + Vector((0, 0, 0.55)), 0.44, 0.50, n_rings=3, n_sides=6, mat_cycle=(M["crimson_plate"], M["basalt"]), core_mat=M["basalt_dark"])

    # Glowing fiery orange inner knee core (iconic magma glint inside bent hind knee!)
    add_chiseled_block(bm, p_knee + Vector((0, 0.14, -0.08)), (0.40, 0.36, 0.36), (0, 0, 0), M["magma_glow"], chamfer=0.08)
    add_chiseled_block(bm, p_knee + Vector((s * 0.08, -0.32, 0.08)), (0.56, 0.36, 0.50), (math.radians(18), 0, 0), M["bronze"], chamfer=0.12)
    add_chiseled_block(bm, p_hock + Vector((s * 0.08, 0.24, 0.10)), (0.52, 0.42, 0.42), (math.radians(-26), 0, 0), M["bronze"], chamfer=0.12)

    add_giant_paw(bm, p_paw, side, scale=0.94, yaw_deg=s * -5.0)
    return finalize_mesh("Dragon_Hindleg_R" if side > 0 else "Dragon_Hindleg_L", bm, mats)


# ------------------------------------------------------------------
# 6. GRACEFULLY CURLED ARMORED TAIL + FIERY MULTI-SHARDED CRYSTAL MACE
# ------------------------------------------------------------------
def build_tail_segments(mats):
    pts = [
        (1.45, 2.38, 0.86, 0.80),  # 0
        (2.14, 1.98, 0.76, 0.70),  # 1
        (2.86, 1.64, 0.66, 0.62),  # 2
        (3.58, 1.40, 0.58, 0.54),  # 3
        (4.30, 1.32, 0.50, 0.48),  # 4
        (4.98, 1.42, 0.45, 0.43),  # 5
        (5.58, 1.68, 0.42, 0.40),  # 6
        (6.08, 2.04, 0.40, 0.38),  # 7
    ]

    seg_ranges = [
        ("Dragon_Tail_1", 0, 2, False),
        ("Dragon_Tail_2", 2, 5, False),
        ("Dragon_Tail_3", 5, 7, True),
    ]
    objs = []
    for nm, i_start, i_end, has_mace in seg_ranges:
        bm = bmesh.new()
        for i in range(i_start, i_end):
            y0, z0, rx0, rz0 = pts[i]
            y1, z1, rx1, rz1 = pts[i + 1]
            p0, p1 = Vector((0, y0, z0)), Vector((0, y1, z1))
            pm = p0.lerp(p1, 0.5)
            tang = (p1 - p0).normalized()
            rxm, rzm = (rx0 + rx1) * 0.5, (rz0 + rz1) * 0.5
            seg_l = (p1 - p0).length * 0.96
            pitch = math.atan2(tang.z, tang.y)

            add_prism(bm, p0, p1, (rx0 * 0.84, rz0 * 0.84), (rx1 * 0.84, rz1 * 0.84), M["basalt_dark"], sides=6)

            # Double-tier stacked volcanic basalt & crimson side bricks!
            for sx in (-1, 1):
                mat_u = M["crimson_plate"] if (i % 2 == 1) else M["basalt"]
                mat_l = M["basalt_dark"] if (i % 2 == 1) else M["crimson_plate"]
                add_chiseled_block(bm, pm + Vector((sx * rxm * 0.74, 0,  rzm * 0.28)), (rxm * 0.58, seg_l, rzm * 0.62), (pitch, sx * 0.14, 0), mat_u, chamfer=0.14)
                add_chiseled_block(bm, pm + Vector((sx * rxm * 0.70, 0, -rzm * 0.28)), (rxm * 0.56, seg_l, rzm * 0.56), (pitch, sx * -0.14, 0), mat_l, chamfer=0.14)

            # Warm burnt-amber glowing segmented belly plates under tail (refined, NOT blinding neon orange!)
            add_chiseled_block(bm, pm + Vector((0, 0, -rzm * 0.88)), (rxm * 0.98, seg_l * 0.74, rzm * 0.34), (pitch, 0, 0), M["belly_amber"], chamfer=0.10)

            # Central dorsal square glowing bronze vertebra block
            top_p = pm + Vector((0, 0, rzm * 0.96))
            add_rune_buckle(bm, top_p, tang, (0, 0, 1), (rxm * 0.74, seg_l * 0.64, 0.28))

            # Flanking curved backward-swept bone dorsal & lateral spines
            for sx in (-1, 1):
                sp0 = pm + Vector((sx * rxm * 0.60, -0.04, rzm * 0.52))
                sp1 = sp0 + Vector((sx * 0.30, 0.34, 0.36))
                sp2 = sp0 + Vector((sx * 0.44, 0.70, 0.54))
                add_curved_spike(bm, [sp0, sp1, sp2], [0.14 * (rxm / 0.68), 0.09 * (rxm / 0.68), 0.01], M["bone"], sides=4)

        if has_mace:
            p_base = Vector((0, pts[6][0], pts[6][1]))
            p_tip  = Vector((0, pts[7][0], pts[7][1]))
            m_dir  = (p_tip - p_base).normalized()
            m_pitch = math.atan2(m_dir.z, m_dir.y)

            add_chiseled_block(bm, p_base.lerp(p_tip, 0.32), (0.94, 0.76, 0.88), (m_pitch, 0, 0), M["basalt_dark"], chamfer=0.14)

            # 2 Rings of BOLD curved bone thorns bristling radially around the crystal mace!
            for ring_t, r_dist, sp_len in ((0.10, 0.48, 0.98), (0.60, 0.54, 0.84)):
                rc = p_base.lerp(p_tip, ring_t)
                for k_ang in (0, 60, 120, 180, 240, 300):
                    a = math.radians(k_ang)
                    out_v = Vector((math.sin(a), 0.0, math.cos(a)))
                    sp0 = rc + out_v * (r_dist * 0.58)
                    sp1 = rc + out_v * (r_dist * 1.14) + m_dir * (sp_len * 0.35)
                    sp2 = rc + out_v * (r_dist * 1.50) + m_dir * (sp_len * 0.96)
                    add_curved_spike(bm, [sp0, sp1, sp2], [0.165, 0.10, 0.01], M["bone"], sides=4)

            # SCULPTED POINTED FIERY MAGMA CRYSTAL CLUB (sleek multi-shard spearhead matching REF Back & Side!)
            mace_c = p_tip + m_dir * 0.40
            add_crystal_gem(bm, mace_c, 0.44, 0.94, 0.46, (m_pitch, 0, 0), M["magma_deep"])
            add_crystal_gem(bm, mace_c + m_dir * 0.26, 0.30, 0.92, 0.32, (m_pitch, 0, 0), M["magma_glow"])
            add_crystal_gem(bm, mace_c + m_dir * 0.44, 0.16, 0.66, 0.18, (m_pitch, 0, 0), M["magma_hot"])
            for dx, dz, mat_c in ((0, 0.28, M["magma_glow"]), (0, -0.28, M["magma_deep"]), (0.26, 0, M["magma_deep"]), (-0.26, 0, M["magma_deep"])):
                add_crystal_gem(bm, mace_c + Vector((dx, 0.0, dz)), 0.18, 0.52, 0.20, (m_pitch, 0, 0), mat_c)

        objs.append(finalize_mesh(nm, bm, mats))
    return objs


def build_r6_scale_dummy(mats):
    """5-stud (1.0m) white R6 Roblox scale dummy standing CLEANLY beside front paw (ZERO claw clipping!)."""
    bm = bmesh.new()
    # In Hero 3/4 (camera at +X, -Y), standing at (+0.78, -3.55) puts it cleanly in front-left of front-right paw just like REF!
    cx, cy = 0.72, -3.55
    add_chiseled_block(bm, (cx - 0.11, cy, 0.20), (0.18, 0.18, 0.40), (0, 0, 0), M["scale_dummy"], chamfer=0.04)
    add_chiseled_block(bm, (cx + 0.11, cy, 0.20), (0.18, 0.18, 0.40), (0, 0, 0), M["scale_dummy"], chamfer=0.04)
    add_chiseled_block(bm, (cx,        cy, 0.60), (0.40, 0.20, 0.40), (0, 0, 0), M["scale_dummy"], chamfer=0.04)
    add_chiseled_block(bm, (cx - 0.29, cy, 0.60), (0.16, 0.18, 0.40), (0, 0, 0), M["scale_dummy"], chamfer=0.04)
    add_chiseled_block(bm, (cx + 0.29, cy, 0.60), (0.16, 0.18, 0.40), (0, 0, 0), M["scale_dummy"], chamfer=0.04)
    add_chiseled_block(bm, (cx,        cy, 0.91), (0.22, 0.22, 0.22), (0, 0, 0), M["scale_dummy"], chamfer=0.10)
    return finalize_mesh("Preview_R6_ScaleDummy", bm, mats)


# ------------------------------------------------------------------
# 7. RIGGING & BOSS IDLE ANIMATION
# ------------------------------------------------------------------
def rig_dragon(parts):
    arm_data = bpy.data.armatures.new("MagmaDragonBoss_Rig")
    arm_obj = bpy.data.objects.new("MagmaDragonBoss_Rig", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    def add_bone(bname, parent_name, h, t):
        b = arm_data.edit_bones.new(bname)
        b.head = Vector(h)
        b.tail = Vector(t)
        if parent_name:
            b.parent = arm_data.edit_bones[parent_name]
        return b

    add_bone("root",      None,     (0,  0.00, 0.00), (0,  0.00, 1.20))
    add_bone("torso",     "root",   (0, -0.30, 2.52), (0, -2.00, 2.68))
    add_bone("neck",      "torso",  (0, -2.02, 3.26), (0, -2.82, 5.18))
    add_bone("head",      "neck",   (0, -2.82, 5.18), (0, -4.34, 5.06))
    add_bone("jaw",       "head",   (0, -2.98, 4.70), (0, -4.20, 4.60))

    add_bone("wing_L",    "torso",  (-0.90, -0.62, 3.48), (-4.60, 1.80, 5.70))
    add_bone("wing_R",    "torso",  ( 0.90, -0.62, 3.48), ( 4.60, 1.80, 5.70))

    add_bone("foreleg_L", "torso",  (-1.44, -1.38, 2.86), (-1.92, -2.26, 0.10))
    add_bone("foreleg_R", "torso",  ( 1.44, -1.38, 2.86), ( 1.92, -2.26, 0.10))
    add_bone("hindleg_L", "torso",  (-1.18,  1.15, 2.52), (-1.52,  1.18, 0.10))
    add_bone("hindleg_R", "torso",  ( 1.18,  1.15, 2.52), ( 1.52,  1.18, 0.10))

    add_bone("tail_1",    "torso",  (0, 1.45, 2.38), (0, 2.86, 1.64))
    add_bone("tail_2",    "tail_1", (0, 2.86, 1.64), (0, 4.98, 1.42))
    add_bone("tail_3",    "tail_2", (0, 4.98, 1.42), (0, 6.45, 2.25))

    bpy.ops.object.mode_set(mode="OBJECT")

    for obj, bname in parts:
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        vg = obj.vertex_groups.new(name=bname)
        vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
        obj.parent = arm_obj
        mod = obj.modifiers.new(name="Armature", type="ARMATURE")
        mod.object = arm_obj

    return arm_obj


def animate_boss_idle(arm_obj, n_frames=60):
    """Intimidating 2.00s looping Boss Idle Animation (30fps = 60 crisp GIF frames):
    Deep heavy volcanic breathing (paws rock-solid on ground!), menacing head/neck snarl sway,
    jaw open/close growl, majestic wing breathing flex, and heavy molten crystal tail sway!
    """
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = n_frames

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    scene.frame_set(0)
    for pb in arm_obj.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_euler = (0, 0, 0)
        pb.keyframe_insert("location", frame=0)
        pb.keyframe_insert("rotation_euler", frame=0)

    TAU = 2.0 * math.pi
    for f in range(1, n_frames + 2):
        scene.frame_set(f)
        ph = TAU * ((f - 1) / float(n_frames))

        heave = math.sin(ph) * 0.12
        pb_torso = arm_obj.pose.bones["torso"]
        pb_torso.location = (0, 0, heave)
        pb_torso.rotation_euler = (math.radians(math.sin(ph) * 2.5), 0, 0)
        pb_torso.keyframe_insert("location", frame=f)
        pb_torso.keyframe_insert("rotation_euler", frame=f)

        # Counter-compensate legs so giant claws stay firmly planted on the arena floor!
        for lname in ("foreleg_L", "foreleg_R", "hindleg_L", "hindleg_R"):
            pbl = arm_obj.pose.bones[lname]
            pbl.location = (0, 0, -heave * 0.90)
            pbl.rotation_euler = (math.radians(-math.sin(ph) * 2.0), 0, 0)
            pbl.keyframe_insert("location", frame=f)
            pbl.keyframe_insert("rotation_euler", frame=f)

        pb_neck = arm_obj.pose.bones["neck"]
        pb_neck.rotation_euler = (math.radians(-math.sin(ph - 0.25) * 5.2), 0, math.radians(math.sin(ph) * 3.8))
        pb_neck.keyframe_insert("rotation_euler", frame=f)

        pb_head = arm_obj.pose.bones["head"]
        pb_head.rotation_euler = (math.radians(math.sin(ph - 0.45) * 5.8), 0, math.radians(-math.cos(ph) * 4.8))
        pb_head.keyframe_insert("rotation_euler", frame=f)

        pb_jaw = arm_obj.pose.bones["jaw"]
        pb_jaw.rotation_euler = (math.radians(2.0 + max(0.0, math.sin(ph - 0.35)) * 15.0), 0, 0)
        pb_jaw.keyframe_insert("rotation_euler", frame=f)

        for wname, sgn in (("wing_L", -1), ("wing_R", 1)):
            pb = arm_obj.pose.bones[wname]
            pb.rotation_euler = (
                math.radians(math.sin(ph - 0.4) * 5.5),
                math.radians(sgn * math.sin(ph - 0.2) * 9.5),
                math.radians(sgn * math.cos(ph) * 4.5),
            )
            pb.keyframe_insert("rotation_euler", frame=f)

        for tname, lag, amp_z, amp_x in (("tail_1", 0.3, 7.0, 3.5), ("tail_2", 0.8, 12.0, 5.0), ("tail_3", 1.3, 16.0, 6.5)):
            pb = arm_obj.pose.bones[tname]
            pb.rotation_euler = (
                math.radians(math.sin(ph - lag) * amp_x),
                0,
                math.radians(math.cos(ph - lag) * amp_z),
            )
            pb.keyframe_insert("rotation_euler", frame=f)

    bpy.ops.object.mode_set(mode="OBJECT")


# ------------------------------------------------------------------
# 8. SEAMLESS DARK MUSEUM STUDIO LIGHTING & 6-VIEW RENDERER
# ------------------------------------------------------------------
def setup_studio(res=680):
    scene = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except Exception:
            pass
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False

    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.08

    world = bpy.data.worlds.new("World")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = srgb("#1D1D21")
    bg.inputs[1].default_value = 0.80

    # Seamless dark charcoal studio floor (matches backdrop seamlessly -> NO harsh grey horizon stripe!)
    bpy.ops.mesh.primitive_plane_add(size=80.0, location=(0, 0, -0.02))
    floor = bpy.context.active_object
    floor.name = "Preview_StudioFloor"
    fmat = bpy.data.materials.new("Mat_StudioFloor")
    fbsdf = fmat.node_tree.nodes.get("Principled BSDF")
    fbsdf.inputs["Base Color"].default_value = srgb("#111114")
    fbsdf.inputs["Roughness"].default_value = 0.96
    if "Specular IOR Level" in fbsdf.inputs:
        fbsdf.inputs["Specular IOR Level"].default_value = 0.04
    floor.data.materials.append(fmat)

    def add_sun(name, energy, rot_deg, color):
        ld = bpy.data.lights.new(name=name, type="SUN")
        ld.energy = energy
        ld.color = color
        ld.angle = math.radians(24.0)
        lo = bpy.data.objects.new(name=name, object_data=ld)
        bpy.context.collection.objects.link(lo)
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        return lo

    add_sun("KeySun",    2.25, (44, -18,  34), (1.00, 0.95, 0.90))
    add_sun("FrontFill", 1.35, (68,   6, -15), (0.98, 0.94, 0.92))
    add_sun("BackRim",   1.30, (48,  12, 165), (1.00, 0.84, 0.70))
    add_sun("SideFill",  0.90, (52,  25, -95), (0.94, 0.94, 1.00))

    for lname, loc, en in (
        ("HeartBounce", (0.0, -3.10, 2.54), 50.0),
        ("MaceBounce",  (0.0,  6.70, 2.25), 35.0),
    ):
        ld = bpy.data.lights.new(name=lname, type="POINT")
        ld.energy = en
        ld.color = (1.0, 0.42, 0.04)
        ld.shadow_soft_size = 0.65
        lo = bpy.data.objects.new(name=lname, object_data=ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 52.0
    cam_obj = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj, floor


def point_camera(cam_obj, pos, target, lens=52.0, up_axis="Y", roll_deg=0.0):
    cam_obj.data.lens = lens
    cam_obj.location = Vector(pos)
    direction = Vector(target) - Vector(pos)
    q = direction.to_track_quat("-Z", up_axis)
    if abs(roll_deg) > 1e-3:
        q = q @ Euler((0, 0, math.radians(roll_deg)), "XYZ").to_quaternion()
    cam_obj.rotation_euler = q.to_euler()


def main():
    render_idle = ("idle" in sys.argv)
    reset_scene()
    mats = make_materials()

    obj_torso = build_chest_and_torso(mats)
    obj_neck = build_neck(mats)
    obj_head, obj_jaw = build_head_and_jaw(mats)
    obj_wing_l = build_wing(-1, mats)
    obj_wing_r = build_wing( 1, mats)
    obj_fl_l = build_foreleg(-1, mats)
    obj_fl_r = build_foreleg( 1, mats)
    obj_hl_l = build_hindleg(-1, mats)
    obj_hl_r = build_hindleg( 1, mats)
    tail_objs = build_tail_segments(mats)

    parts = [
        (obj_torso,    "torso"),
        (obj_neck,     "neck"),
        (obj_head,     "head"),
        (obj_jaw,      "jaw"),
        (obj_wing_l,   "wing_L"),
        (obj_wing_r,   "wing_R"),
        (obj_fl_l,     "foreleg_L"),
        (obj_fl_r,     "foreleg_R"),
        (obj_hl_l,     "hindleg_L"),
        (obj_hl_r,     "hindleg_R"),
        (tail_objs[0], "tail_1"),
        (tail_objs[1], "tail_2"),
        (tail_objs[2], "tail_3"),
    ]
    arm_obj = rig_dragon(parts)
    animate_boss_idle(arm_obj, n_frames=60)

    dummy_obj = build_r6_scale_dummy(mats)
    cam, floor = setup_studio(res=680)

    bpy.context.scene.frame_set(0)
    views = [
        ("view_front",      (  0.0, -17.6,  3.85), (0.0,  0.4,  3.60), 52.0, False, True,  0.0),
        ("view_left_side",  ( 17.8,   1.05, 3.85), (0.0,  1.05, 3.55), 54.0, False, True,  0.0),
        ("view_back",       (  0.0,  18.5,  3.85), (0.0,  0.4,  3.60), 52.0, False, True,  0.0),
        ("view_right_side", (-17.8,   1.05, 3.85), (0.0,  1.05, 3.55), 54.0, False, True,  0.0),
        ("view_top",        (  0.0,   1.10, 20.2), (0.0,  1.10, 2.50), 50.0, False, False, 180.0),
        ("view_hero_34",    ( 12.2, -11.6,  3.90), (0.0,  0.65, 3.20), 50.0, True,  True,  0.0),
    ]
    for vname, cpos, ctgt, lens, show_d, show_f, roll in views:
        dummy_obj.hide_render = not show_d
        floor.hide_render = not show_f
        point_camera(cam, cpos, ctgt, lens=lens, roll_deg=roll)
        bpy.context.scene.render.filepath = os.path.join(REN_DIR, f"{vname}.png")
        bpy.ops.render.render(write_still=True)

    # Render clean Hero 3/4 Idle Loop GIF frames when requested (`-- idle`) + 1024x1024 HD Hero Beauty shot!
    if render_idle:
        dummy_obj.hide_render = False
        floor.hide_render = False
        # High-res 1024x1024 Hero Beauty shot on neutral frame 0 (framing full wingspan + R6 scale dummy!)
        bpy.context.scene.frame_set(0)
        bpy.context.scene.render.resolution_x = 1024
        bpy.context.scene.render.resolution_y = 1024
        point_camera(cam, (13.4, -12.6, 4.10), (0.2, 0.75, 3.25), lens=48.0)
        bpy.context.scene.render.filepath = os.path.join(OUT_DIR, "MagmaDragon_Hero_HD.png")
        bpy.ops.render.render(write_still=True)

        # 60 smooth frames (2.0s @ 30fps) of Heavy Breathing + Wing Flex + Jaw Snarl + Tail Sway Idle loop!
        bpy.context.scene.render.resolution_x = 560
        bpy.context.scene.render.resolution_y = 560
        for f in range(1, 61):
            bpy.context.scene.frame_set(f)
            bpy.context.scene.render.filepath = os.path.join(ANIM_DIR, f"idle_{f:03d}.png")
            bpy.ops.render.render(write_still=True)

    dummy_obj.hide_render = False
    floor.hide_render = False
    point_camera(cam, (12.2, -11.6, 3.90), (0.0, 0.65, 3.20), lens=50.0)
    bpy.context.scene.frame_set(0)

    mesh_objs = [o for o, _ in parts]
    total_tris = sum(sum(max(1, len(p.vertices) - 2) for p in o.data.polygons) for o in mesh_objs)
    print(f"MagmaDragonBoss Iter 3 complete! Pieces={len(mesh_objs)}, Total Tris={total_tris}")

    blend_path = os.path.join(OUT_DIR, "MagmaDragonBoss.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)


if __name__ == "__main__":
    main()
