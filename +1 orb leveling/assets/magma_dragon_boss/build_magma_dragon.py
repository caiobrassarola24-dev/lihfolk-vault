"""
1:1 Grid-Mapped Procedural Magma Dragon World Boss in Blender 5.2 — V2 Blueprint Rebuild
Built STRICTLY from photogrammetric measurements on the calibrated 10.0-unit 6-view grid:
  - Total Height Z = 0.00 .. 10.00u | Front Width = 11.33u | Side Length = 12.38u
  - Fitted, Flush, Cohesive Armored Shell Rings (ZERO exploded/jumbled gravel bricks!)
  - ShaderNodeAmbientOcclusion crevice shading + warm beveled stone/bone/bronze shaders!
  - EXACT 3-Bay Cathedral Wings mapped 1:1 to Front, Side, Back & Top grids (Arm + Arch + 2 Hero Fingers)
  - Graceful Upward-Sweeping C-Curve Bone Ribcage around Compact Octahedral Magma Heart (Z=3.95)
  - Massive Broad 2.8u-Wide 4-Talon Front Paws (X=±2.8, Y=-6.2..-3.3) & Digitigrade Hind Legs
  - Sleek Fierce Armored Dragon Skull (W=1.4u), Curved Ivory Saber-Fangs & Towering Jagged Obsidian Antlers (Z=10.0)
  - Curled Segmented Armor Tail (Y=+0.1..+6.15) with Bronze Spine Runes & Fiery Crystal Thorn Mace!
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
    "basalt",        # 0: Chiseled dark volcanic charcoal-basalt stone + sparse ember cracks + AO
    "basalt_dark",   # 1: Deep smoked obsidian basalt (antlers, skull, deep plates) + AO
    "crimson_plate", # 2: Deep weathered volcanic crimson armor plates + subtle lava veins + AO
    "bone",          # 3: Weathered warm tan-bone (curved ribs, spines, jaw, wrist claws, shoulder blade) + AO
    "bone_ivory",    # 4: Pale ivory-cream (curved saber-fangs & teeth) + AO
    "bronze",        # 5: Forged warm antique bronze-copper (wing buckles, paw knuckles, vertebrae) + AO
    "claw_dark",     # 6: Dark smoked gunmetal-obsidian curved talons + AO
    "magma_glow",    # 7: Saturated molten fiery ORANGE magma (seams, inner joints, runes)
    "magma_hot",     # 8: Blazing golden-amber core (Heart crystal center, tail mace tip, glowing eyes)
    "magma_deep",    # 9: Deep fiery lava-crimson socket (recessed chest cavity & crystal rim)
    "wing_membrane", # 10: Velvety dark-crimson dragon wing leather + delicate molten orange veins
    "scale_dummy",   # 11: Matte light-grey R6 Roblox scale dummy (preview only)
    "belly_amber",   # 12: Warm glowing burnt-copper/amber under-tail belly plates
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
    """Materials upgraded with real EEVEE Ambient Occlusion crevice darkening for AAA sculpted depth!"""
    mats = []
    specs = {
        "basalt":        dict(col="#44353A", rough=0.64, metal=0.12, ao=0.62, tex=("basalt_albedo.png", "basalt_emissive.png", 1.15)),
        "basalt_dark":   dict(col="#33282D", rough=0.60, metal=0.16, ao=0.60),
        "crimson_plate": dict(col="#8E2823", rough=0.56, metal=0.14, ao=0.58, tex=("crimson_armor_albedo.png", "crimson_armor_emissive.png", 1.15)),
        "bone":          dict(col="#CAA078", rough=0.60, metal=0.04, ao=0.55),
        "bone_ivory":    dict(col="#EFE0C2", rough=0.42, metal=0.02, ao=0.45),
        "bronze":        dict(col="#C98852", rough=0.44, metal=0.38, ao=0.55),
        "claw_dark":     dict(col="#43383D", rough=0.42, metal=0.22, ao=0.55),
        "magma_glow":    dict(col="#F05404", rough=0.26, metal=0.00, ao=0.00, emit=("#F55806", 1.55)),
        "magma_hot":     dict(col="#FFB618", rough=0.18, metal=0.00, ao=0.00, emit=("#FFA00E", 2.35)),
        "magma_deep":    dict(col="#A01A06", rough=0.34, metal=0.00, ao=0.00, emit=("#C42406", 1.15)),
        "wing_membrane": dict(col="#802222", rough=0.70, metal=0.04, ao=0.42, tex=("wing_albedo.png", "wing_emissive.png", 1.50)),
        "scale_dummy":   dict(col="#DFDFE4", rough=0.74, metal=0.00, ao=0.35),
        "belly_amber":   dict(col="#C04E14", rough=0.48, metal=0.08, ao=0.35, emit=("#DC4E08", 0.65)),
    }

    for nm in MAT_NAMES:
        sp = specs[nm]
        mat = bpy.data.materials.new(name=f"Mat_{nm}")
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = sp["rough"]
        bsdf.inputs["Metallic"].default_value = sp["metal"]
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.28

        # Base color source (either texture or solid linear sRGB)
        if "tex" in sp:
            alb_fn, emi_fn, emi_str = sp["tex"]
            t_alb = nt.nodes.new("ShaderNodeTexImage")
            t_alb.image = load_img(alb_fn, "sRGB")
            base_out = t_alb.outputs["Color"]

            t_emi = nt.nodes.new("ShaderNodeTexImage")
            t_emi.image = load_img(emi_fn, "sRGB")
            if "Emission Color" in bsdf.inputs:
                nt.links.new(t_emi.outputs["Color"], bsdf.inputs["Emission Color"])
                bsdf.inputs["Emission Strength"].default_value = emi_str
        else:
            rgb_n = nt.nodes.new("ShaderNodeRGB")
            rgb_n.outputs["Color"].default_value = srgb(sp["col"])
            base_out = rgb_n.outputs["Color"]

        # Real crevice Ambient Occlusion multiplied gently into Base Color -> sculpted AAA plate definition!
        if sp["ao"] > 0.01:
            ao_n = nt.nodes.new("ShaderNodeAmbientOcclusion")
            ao_n.samples = 8
            ao_n.inputs["Distance"].default_value = 0.75
            nt.links.new(base_out, ao_n.inputs["Color"])

            mix_n = nt.nodes.new("ShaderNodeMix")
            mix_n.data_type = "RGBA"
            mix_n.blend_type = "MULTIPLY"
            mix_n.inputs["Factor"].default_value = sp["ao"]
            nt.links.new(base_out, mix_n.inputs[6])   # A
            nt.links.new(ao_n.outputs["AO"], mix_n.inputs[7])  # B
            nt.links.new(mix_n.outputs[2], bsdf.inputs["Base Color"])
        else:
            nt.links.new(base_out, bsdf.inputs["Base Color"])

        if "emit" in sp:
            ec, estr = sp["emit"]
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = srgb(ec)
                bsdf.inputs["Emission Strength"].default_value = estr

        mats.append(mat)
    return mats


# ------------------------------------------------------------------
# Fitted Architectural Armored-Voxel Primitives (ZERO Loose Gravel!)
# ------------------------------------------------------------------
def _apply_box_uv(bm, faces, scale=0.30):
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


def _frame_from_dir(tang, up_hint=Vector((0, 0, 1))):
    t = tang.normalized()
    u = up_hint.normalized()
    if abs(t.dot(u)) > 0.96:
        u = Vector((1, 0, 0))
    right = t.cross(u).normalized()
    up = right.cross(t).normalized()
    return right, up, t


def add_block(bm, center, size, rot_euler=(0, 0, 0), mat_idx=0, chamfer=0.14):
    sx, sy, sz = size
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    for v in verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    edges = list({e for v in verts for e in v.link_edges})
    ch_off = min(sx, sy, sz) * chamfer
    if ch_off > 0.005:
        bev = bmesh.ops.bevel(bm, geom=edges, offset=ch_off, segments=1, affect="EDGES", clamp_overlap=True)
        verts = [v for v in (set(verts) | set(bev["verts"])) if v.is_valid]
    faces = list({f for v in verts for f in v.link_faces if f.is_valid})

    mat_xf = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    for v in verts:
        v.co = mat_xf @ v.co
    for f in faces:
        f.material_index = mat_idx
        f.smooth = False
    _apply_box_uv(bm, faces)
    return faces


def add_prism(bm, p0, p1, r0_xy, r1_xy, mat_idx=0, sides=8, up_hint=Vector((0, 0, 1)), cap=True):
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
            ring.append(bm.verts.new(pos + right * (math.cos(ang) * rx) + up * (math.sin(ang) * rz)))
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


def add_fitted_armor_tube(bm, spine_pts, radii_xy, n_sides=8, sub_per_seg=2, mat_fn=None, groove_mat=M["basalt_dark"], up_hint=Vector((0, 0, 1))):
    """THE SECRET TO CLEAN AAA ARMORED DRAGON ANATOMY (ZERO JUMBLED GRAVEL!):
    Builds a smooth continuous tapered silhouette along `spine_pts` carved into flush, fitted
    beveled plate-armor rings separated by crisp narrow recessed seams! Every single ring follows
    the exact surface curvature cleanly!
    """
    vpts = [Vector(p) for p in spine_pts]
    # Subdivide spine smoothly
    samples = []
    for i in range(len(vpts) - 1):
        for s in range(sub_per_seg):
            t = s / float(sub_per_seg)
            p = vpts[i].lerp(vpts[i + 1], t)
            rx = radii_xy[i][0] + (radii_xy[i + 1][0] - radii_xy[i][0]) * t
            rz = radii_xy[i][1] + (radii_xy[i + 1][1] - radii_xy[i][1]) * t
            samples.append((p, rx, rz, i + t))
    samples.append((vpts[-1], radii_xy[-1][0], radii_xy[-1][1], float(len(vpts) - 1)))

    # Tight inner recessed core (shows clean shadow/magma grooves strictly inside seams!)
    for i in range(len(samples) - 1):
        p0, rx0, rz0, _ = samples[i]
        p1, rx1, rz1, _ = samples[i + 1]
        add_prism(bm, p0, p1, (rx0 * 0.88, rz0 * 0.88), (rx1 * 0.88, rz1 * 0.88), groove_mat, sides=n_sides, up_hint=up_hint, cap=(i == 0 or i == len(samples) - 2))

    # Flush beveled armor band segments wrapping cleanly along the surface!
    for i in range(len(samples) - 1):
        p0, rx0, rz0, idx_f = samples[i]
        p1, rx1, rz1, _ = samples[i + 1]
        dv = p1 - p0
        if dv.length < 1e-4:
            continue
        right, up, fwd = _frame_from_dir(dv, up_hint)
        # Slightly inset start & end along tangent for crisp beveled armor ring seam!
        pa = p0 + dv * 0.05
        pb = p1 - dv * 0.05
        pm = p0.lerp(p1, 0.5)
        rxa, rza = rx0 * 0.94 + rx1 * 0.06, rz0 * 0.94 + rz1 * 0.06
        rxb, rzb = rx0 * 0.06 + rx1 * 0.94, rz0 * 0.06 + rz1 * 0.94
        rxm, rzm = (rx0 + rx1) * 0.5, (rz0 + rz1) * 0.5

        # Build 1 flush faceted plate per angular facet (no overlapping mess, crisp chiseled bevels!)
        for k in range(n_sides):
            a0 = (k + 0.04) * math.tau / n_sides
            a1 = (k + 0.96) * math.tau / n_sides
            am = 0.5 * (a0 + a1)
            mat_i = mat_fn(i, k, am, idx_f) if mat_fn else M["basalt"]

            # Outer & inner radial vertices for a crisp flush beveled armor plate tile!
            def ring_v(pos, rx, rz, ang, scl):
                return pos + right * (math.cos(ang) * rx * scl) + up * (math.sin(ang) * rz * scl)

            # Inner seam base (flush against core) -> raised outer plateau (chiseled chamfer!)
            out_scale = 1.03 if ((i + k) % 2 == 0) else 0.995
            v_in = [
                bm.verts.new(ring_v(p0, rx0, rz0, a0, 0.90)),
                bm.verts.new(ring_v(p0, rx0, rz0, a1, 0.90)),
                bm.verts.new(ring_v(p1, rx1, rz1, a1, 0.90)),
                bm.verts.new(ring_v(p1, rx1, rz1, a0, 0.90)),
            ]
            # Chiseled outer plateau slightly inset in angle & length so every plate has a real 45-deg bevel!
            ba0 = (k + 0.12) * math.tau / n_sides
            ba1 = (k + 0.88) * math.tau / n_sides
            v_out = [
                bm.verts.new(ring_v(pa, rxa, rza, ba0, out_scale)),
                bm.verts.new(ring_v(pa, rxa, rza, ba1, out_scale)),
                bm.verts.new(ring_v(pb, rxb, rzb, ba1, out_scale)),
                bm.verts.new(ring_v(pb, rxb, rzb, ba0, out_scale)),
            ]
            # Top plateau + 4 chiseled chamfer side faces!
            quads = [
                (v_out[0], v_out[1], v_out[2], v_out[3]),
                (v_in[0],  v_in[1],  v_out[1], v_out[0]),
                (v_in[1],  v_in[2],  v_out[2], v_out[1]),
                (v_in[2],  v_in[3],  v_out[3], v_out[2]),
                (v_in[3],  v_in[0],  v_out[0], v_out[3]),
            ]
            pfaces = []
            for q in quads:
                try:
                    f = bm.faces.new(q)
                    f.material_index = mat_i
                    f.smooth = False
                    pfaces.append(f)
                except ValueError:
                    pass
            _apply_box_uv(bm, pfaces)


def add_curved_spike(bm, pts, radii, mat_idx=3, sides=4, up_hint=Vector((0, 0, 1))):
    vpts = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(vpts):
        tang = (vpts[1] - vpts[0]) if i == 0 else ((vpts[-1] - vpts[-2]) if i == len(vpts) - 1 else (vpts[i + 1] - vpts[i - 1]))
        if tang.length < 1e-5:
            tang = Vector((0, 0, 1))
        right, up, _ = _frame_from_dir(tang, up_hint)
        r = radii[i]
        rx, rz = r if isinstance(r, tuple) else (r, r)
        if i == len(vpts) - 1 and max(rx, rz) < 0.02:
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
    """Chunky solid forged bronze square buckle collar with crisp inset glowing orange square rune gem!"""
    right, up, fwd = _frame_from_dir(Vector(tang), Vector(up_hint))
    rot_e = Matrix((right, fwd, up)).transposed().to_4x4().to_euler("XYZ")
    sx, sy, sz = size_xyz
    # Bold solid bronze collar block
    add_block(bm, pos, (sx * 1.12, sy * 1.08, sz * 1.12), rot_e, frame_mat, chamfer=0.14)
    # Clean crisp small square glowing rune inset centered inside each face (NO bowtie overhang!)
    for s_up in (-1, 1):
        add_block(bm, Vector(pos) + up * (s_up * sz * 0.54), (sx * 0.36, sy * 0.38, sz * 0.08), rot_e, glow_mat, chamfer=0.02)
    for s_r in (-1, 1):
        add_block(bm, Vector(pos) + right * (s_r * sx * 0.54), (sx * 0.08, sy * 0.38, sz * 0.36), rot_e, glow_mat, chamfer=0.02)


def add_crystal_gem(bm, center, rx, ry, rz, rot_euler=(0, 0, 0), mat_idx=M["magma_hot"]):
    verts_local = [
        Vector((0, -ry, 0)), Vector((0,  ry, 0)),
        Vector((-rx, 0, 0)), Vector(( rx, 0, 0)),
        Vector((0, 0,  rz)), Vector((0, 0, -rz)),
    ]
    xf = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    vs = [bm.verts.new(xf @ v) for v in verts_local]
    faces = []
    for a, b, c in ((0,4,2),(0,3,4),(0,2,5),(0,5,3),(1,2,4),(1,4,3),(1,5,2),(1,3,5)):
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
# 1. TORSO, FITTED ARMOR SHELL, SMILE-CURVED BONE RIBCAGE & MAGMA HEART
#    Mapped directly from grid_front (X=±1.5, Z=1.7..5.3) & grid_left_side (Y=-4.9..+0.2, Z=2.9..5.3)!
# ------------------------------------------------------------------
def build_chest_and_torso(mats):
    bm = bmesh.new()

    # Exact grid_left_side spine from Chest Prow (Y=-5.05) -> Barrel -> Hips (Y=+0.25)
    spine = [
        (0.0, -5.05, 3.92),  # Bold forward chest prow (fills LEFT SIDE magenta chest bulge!)
        (0.0, -3.95, 4.10),  # Broad deep chest
        (0.0, -2.65, 4.18),  # Mid chest / shoulder zone
        (0.0, -1.45, 4.08),  # Athletic waist
        (0.0, -0.45, 3.98),  # Muscular hips
        (0.0,  0.25, 3.72),  # Tail root transition
    ]
    rads = [
        (1.16, 1.38),
        (1.56, 1.52),
        (1.50, 1.34),
        (1.24, 1.08),
        (1.36, 1.15),
        (1.10, 0.96),
    ]

    def torso_mat(i, k, am, idx_f):
        s_top = math.sin(am)
        if s_top > 0.25 and idx_f < 2.4:
            return M["crimson_plate"] if (i + k) % 2 == 0 else M["basalt"]
        elif abs(s_top) < 0.45:
            return M["basalt"] if (i + k) % 2 == 0 else M["crimson_plate"]
        return M["basalt_dark"]

    add_fitted_armor_tube(bm, spine, rads, n_sides=10, sub_per_seg=2, mat_fn=torso_mat, groove_mat=M["basalt_dark"])

    # Sculpted V-Keel Armored Lower Chest Extension (reaches cleanly down to Z = 1.72 in grid_front!)
    keel_pts = [
        (0.0, -4.85, 3.15),
        (0.0, -4.35, 2.42),
        (0.0, -3.72, 1.78),
    ]
    add_fitted_armor_tube(bm, keel_pts, [(0.94, 0.50), (0.60, 0.38), (0.20, 0.22)], n_sides=6, sub_per_seg=2,
                          mat_fn=lambda i, k, a, f: M["basalt"] if k % 2 == 0 else M["crimson_plate"], groove_mat=M["basalt_dark"])

    # Continuous Dorsal Spine Ridge: Square Glowing Bronze Vertebrae + Flanking Curved Bone Spines!
    for i in range(1, len(spine) - 1):
        p0, p1 = Vector(spine[i]), Vector(spine[i + 1])
        rzm = (rads[i][1] + rads[i + 1][1]) * 0.5
        tang = (p1 - p0).normalized()
        for sub in (0.25, 0.75):
            ps = p0.lerp(p1, sub)
            top_p = ps + Vector((0, 0, rzm * 0.98))
            add_rune_buckle(bm, top_p, tang, (0, 0, 1), (0.52, 0.48, 0.36))
            for sx in (-1, 1):
                sp0 = top_p + Vector((sx * 0.34, -0.06, -0.02))
                sp1 = sp0 + Vector((sx * 0.42, 0.32, 0.44))
                sp2 = sp0 + Vector((sx * 0.30, 0.80, 0.68))
                add_curved_spike(bm, [sp0, sp1, sp2], [0.18, 0.11, 0.015], M["bone"], sides=4)

    # --- MULTI-SHARD VOLCANIC FURNACE MAGMA HEART CORE (EXACT GRID X=0, Y=-5.28, Z=3.95!) ---
    # Deep glowing molten-crimson sculpted furnace recess
    add_crystal_gem(bm, (0.0, -5.08, 3.95), 0.78, 0.34, 0.98, (math.radians(-14), 0, 0), M["magma_deep"])
    # Fiery molten-orange angular mid crystal cluster (central + 4 sharp radiant shards!)
    add_crystal_gem(bm, (0.0, -5.20, 3.95), 0.52, 0.30, 0.70, (math.radians(-14), 0, 0), M["magma_glow"])
    for dx, dz in ((-0.30, 0.24), (0.30, 0.24), (-0.30, -0.24), (0.30, -0.24)):
        add_crystal_gem(bm, (dx, -5.18, 3.95 + dz), 0.20, 0.22, 0.28, (math.radians(-14), dx * 0.6, 0), M["magma_glow"])
    # Blazing golden-amber central octahedral Hero Gem!
    add_crystal_gem(bm, (0.0, -5.34, 3.95), 0.30, 0.28, 0.44, (math.radians(-14), 0, 0), M["magma_hot"])
    # 6 Dark obsidian volcanic crust prongs biting inward around the heart furnace!
    for sx, sz_s in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
        add_block(bm, (sx * 0.48, -5.14, 3.95 + sz_s * 0.56), (0.34, 0.28, 0.22), (math.radians(-14), sx * sz_s * math.radians(38), 0), M["basalt_dark"], chamfer=0.10)
    add_block(bm, (0.0, -5.12, 4.74), (0.34, 0.26, 0.24), (math.radians(-14), 0, 0), M["basalt_dark"], chamfer=0.10)
    add_block(bm, (0.0, -5.06, 3.12), (0.32, 0.26, 0.24), (math.radians(-14), 0, 0), M["basalt_dark"], chamfer=0.10)

    # --- SLEEK 6-POINT CURVED ORGANIC BONE RIBCAGE HUGGING TIGHTLY FLUSH AROUND CHEST BARREL! ---
    for sx in (-1, 1):
        rib_specs = [
            # (z_inner, z_outer, y_inner, y_outer, x_max, th) -> sleeker curved ribs sweeping gently down-inward to heart!
            (4.46, 5.20, -5.22, -3.40, 1.54, 0.145),  # Top Collar Rib
            (3.92, 4.62, -5.30, -3.25, 1.64, 0.152),  # Hero Mid Rib
            (3.34, 4.02, -5.12, -3.12, 1.48, 0.140),  # Lower Rib
        ]
        for zi, zo, yi, yo, xm, th in rib_specs:
            rpts = []
            rrads = []
            for st in range(6):
                t = st / 5.0
                ang = t * math.pi * 0.62
                px = sx * (0.42 + (xm - 0.42) * math.sin(ang * 1.15))
                py = yi + (yo - yi) * (1.0 - math.cos(ang))
                # Smile-dip near inner heart tips so ribs curve gracefully UPWARD as they wrap to shoulders!
                pz = zi + (zo - zi) * (t ** 1.18)
                rpts.append((px, py, pz))
                if st == 0:
                    rrads.append((th * 0.24, th * 0.36))
                elif st == 5:
                    rrads.append((th * 0.42, th * 0.60))
                else:
                    bulge = 0.85 + 0.22 * math.sin(t * math.pi)
                    rrads.append((th * bulge * 0.85, th * bulge * 1.05))
            add_curved_spike(bm, rpts, rrads, M["bone"], sides=5)
            # Forged dark-basalt shoulder clasp locking each rib cleanly into the chest armor!
            add_block(bm, rpts[4], (0.24, 0.30, 0.28), (0, sx * 0.25, 0), M["basalt_dark"], chamfer=0.10)

        # Lower Sculpted Keel Ribs framing bottom V-prow cleanly down to Z = 1.85!
        for zi, zo, yi, yo, xm in ((2.78, 3.40, -4.74, -3.30, 1.16), (2.22, 2.86, -4.32, -3.12, 0.86)):
            rpts = [
                (sx * 0.22, yi, zi),
                (sx * (xm * 0.62), (yi + yo) * 0.55, (zi + zo) * 0.48),
                (sx * xm, yo, zo),
            ]
            add_curved_spike(bm, rpts, [(0.08, 0.11), (0.14, 0.17), (0.09, 0.12)], M["bone"], sides=4)

        # ICONIC GIANT CURVED REAR SHOULDER BONE-BLADE (exact grid_left_side Y=-2.1..-1.5, Z=3.2..5.1 & grid_back X=±1.8!)
        sh_blade = [
            (sx * 1.28, -2.25, 5.15),
            (sx * 1.82, -1.62, 4.55),
            (sx * 1.90, -1.48, 3.80),
            (sx * 1.62, -1.68, 3.10),
        ]
        add_curved_spike(bm, sh_blade, [(0.18, 0.26), (0.22, 0.32), (0.16, 0.24), (0.02, 0.02)], M["bone"], sides=4)

        # 3-Tier Shingled Deep-Crimson Shoulder Pauldrons (exact grid_front X=±1.7..±2.6, Z=3.6..5.2!)
        for tier in range(3):
            tz = 4.92 - tier * 0.44
            ty = -3.10 + tier * 0.14
            tx = sx * (1.72 + tier * 0.14)
            add_block(bm, (tx, ty, tz), (0.62, 1.48 - tier * 0.12, 0.42), (0.08, sx * 0.44, sx * -0.18), M["crimson_plate"], chamfer=0.14)
        # Crown bronze shoulder block + 2 sharp upward bone shoulder crest spikes (Z=5.2..5.9!)
        add_block(bm, (sx * 1.56, -3.05, 5.25), (0.56, 0.58, 0.42), (0.0, sx * 0.36, 0.0), M["bronze"], chamfer=0.12)
        add_curved_spike(bm, [(sx * 1.44, -3.15, 5.20), (sx * 1.72, -2.85, 5.68), (sx * 1.86, -2.50, 6.08)], [0.22, 0.13, 0.015], M["bone"], sides=4)
        add_curved_spike(bm, [(sx * 1.18, -2.65, 5.28), (sx * 1.42, -2.28, 5.76), (sx * 1.54, -1.88, 6.12)], [0.20, 0.12, 0.015], M["bone"], sides=4)

    return finalize_mesh("Dragon_Torso", bm, mats)


# ------------------------------------------------------------------
# 2. MUSCULAR S-CURVED ARMORED NECK (MAPPED TO grid_left_side Z=5.0..7.3, Y=-4.3..-3.3!)
# ------------------------------------------------------------------
def build_neck(mats):
    bm = bmesh.new()

    neck_spine = [
        (0.0, -4.15, 4.95),
        (0.0, -3.65, 5.65),
        (0.0, -3.45, 6.35),
        (0.0, -3.72, 6.95),
        (0.0, -4.25, 7.25),
    ]
    neck_rads = [
        (0.98, 0.94),
        (0.86, 0.84),
        (0.76, 0.74),
        (0.66, 0.64),
        (0.58, 0.56),
    ]

    def neck_mat(i, k, am, idx_f):
        c_front = -math.sin(am)  # front throat is -Y? Wait: tangent is mostly +Z, up_hint=(0,1,0) -> up=+Y, right=+X!
        # Since up_hint=(0,1,0), sin(am)>0 is BACK (+Y), sin(am)<0 is FRONT throat (-Y)!
        if math.sin(am) < -0.55:
            return M["bronze"] if i % 2 == 0 else M["basalt"]
        elif abs(math.cos(am)) > 0.55:
            return M["crimson_plate"] if (i + k) % 2 == 0 else M["basalt"]
        return M["basalt_dark"]

    add_fitted_armor_tube(bm, neck_spine, neck_rads, n_sides=8, sub_per_seg=2, mat_fn=neck_mat, groove_mat=M["magma_deep"], up_hint=Vector((0, 1, 0)))

    # Stacked overlapping crimson neck mane spikes + back dorsal bronze vertebrae (grid_left_side & grid_back!)
    for i in range(len(neck_spine) - 1):
        p0, p1 = Vector(neck_spine[i]), Vector(neck_spine[i + 1])
        r0, r1 = neck_rads[i][0], neck_rads[i + 1][0]
        tang = (p1 - p0).normalized()
        for sub in (0.30, 0.80):
            pm = p0.lerp(p1, sub)
            rm = r0 + (r1 - r0) * sub
            back_p = pm + Vector((0, rm * 0.94, 0))
            add_rune_buckle(bm, back_p, tang, (0, 1, 0), (0.38, 0.34, 0.30))
            add_curved_spike(bm, [back_p, back_p + Vector((0, 0.44, 0.16)), back_p + Vector((0, 0.78, 0.18))], [0.16, 0.095, 0.012], M["crimson_plate"], sides=4)
            # Swept-back crimson side mane feathers/scales (matches grid_left_side.png!)
            for sx in (-1, 1):
                sp0 = pm + Vector((sx * rm * 0.68, rm * 0.55, 0))
                sp1 = sp0 + Vector((sx * 0.18, 0.58, -0.06))
                add_curved_spike(bm, [sp0, sp0.lerp(sp1, 0.5) + Vector((0, 0, 0.05)), sp1], [0.18, 0.11, 0.012], M["crimson_plate"], sides=4)

    return finalize_mesh("Dragon_Neck", bm, mats)


# ------------------------------------------------------------------
# 3. FIERCE SLEEK SKULL, SABER FANGS & TOWERING STAG ANTLERS (Z = 6.2 .. 10.0!)
#    Mapped directly from grid_front (X=±1.75, Z=5.7..10.0) & grid_left_side (Y=-6.1..-2.1, Z=5.6..9.6)!
# ------------------------------------------------------------------
def build_head_and_jaw(mats):
    bm_head = bmesh.new()
    bm_jaw = bmesh.new()

    # Tapered sleek draconic skull (extended snout Y=-6.25 fills LEFT SIDE magenta snout!)
    skull_spine = [
        (0.0, -4.15, 7.34),
        (0.0, -4.82, 7.36),
        (0.0, -5.58, 7.20),
        (0.0, -6.24, 7.08),
    ]
    skull_rads = [
        (0.72, 0.48),
        (0.68, 0.46),
        (0.48, 0.34),
        (0.36, 0.28),
    ]
    add_fitted_armor_tube(bm_head, skull_spine, skull_rads, n_sides=8, sub_per_seg=2,
                          mat_fn=lambda i, k, a, f: M["basalt"] if (i + k) % 2 == 0 else M["basalt_dark"],
                          groove_mat=M["basalt_dark"])

    # Subtle recessed glowing magma nasal seam tucked FLUSH inside top snout (NO sticking-up orange bar!)
    add_block(bm_head, (0.0, -5.22, 7.42), (0.06, 1.15, 0.06), (math.radians(-10), 0, 0), M["magma_glow"], chamfer=0.02)
    add_block(bm_head, (0.0, -4.68, 7.72), (0.28, 0.72, 0.24), (math.radians(-16), 0, 0), M["crimson_plate"], chamfer=0.12)
    add_curved_spike(bm_head, [(0, -4.45, 7.76), (0, -4.08, 8.28), (0, -3.74, 8.75)], [0.20, 0.11, 0.012], M["basalt_dark"], sides=4)

    for sx in (-1, 1):
        # Heavy stepped fierce angry crimson V-brow ridges overhanging RAZOR-SLANTED glowing dragon eyes!
        add_block(bm_head, (sx * 0.50, -4.82, 7.66), (0.48, 0.88, 0.20), (math.radians(-18), sx * math.radians(-30), sx * math.radians(20)), M["crimson_plate"], chamfer=0.12)
        add_block(bm_head, (sx * 0.62, -4.52, 7.72), (0.34, 0.52, 0.16), (math.radians(-14), sx * math.radians(-26), sx * math.radians(16)), M["basalt_dark"], chamfer=0.10)
        # Razor-slanted menacing glowing molten-orange eye slit!
        add_block(bm_head, (sx * 0.48, -4.96, 7.42), (0.12, 0.30, 0.085), (math.radians(-12), sx * math.radians(-28), sx * math.radians(22)), M["magma_hot"], chamfer=0.03)

        # Snout nostrils at tip (-6.28)
        add_block(bm_head, (sx * 0.19, -6.26, 7.16), (0.13, 0.16, 0.13), (0, 0, 0), M["basalt_dark"], chamfer=0.04)

        # 3 COMPACT SHARP BONE CHEEK FRILLS
        frills = [
            ((sx * 0.56, -4.35, 7.28), (sx * 1.24, -3.88, 7.36), 0.13),
            ((sx * 0.58, -4.28, 7.02), (sx * 1.22, -3.82, 6.96), 0.12),
            ((sx * 0.52, -4.25, 6.76), (sx * 1.02, -3.80, 6.62), 0.10),
        ]
        for p0, p1, r0 in frills:
            add_curved_spike(bm_head, [p0, Vector(p0).lerp(Vector(p1), 0.55), p1], [r0, r0 * 0.50, 0.01], M["bone"], sides=4)

        # --- ICONIC CURVED IVORY SABER FANGS ---
        sf_front = [
            (sx * 0.34, -5.98, 6.88),
            (sx * 0.36, -6.04, 6.46),
            (sx * 0.32, -5.94, 6.00),
            (sx * 0.26, -5.78, 5.64),
        ]
        add_curved_spike(bm_head, sf_front, [0.105, 0.084, 0.050, 0.008], M["bone_ivory"], sides=5)

        sf_mid = [
            (sx * 0.46, -5.50, 6.90),
            (sx * 0.49, -5.50, 6.52),
            (sx * 0.46, -5.46, 6.14),
            (sx * 0.42, -5.40, 5.86),
        ]
        add_curved_spike(bm_head, sf_mid, [0.098, 0.080, 0.048, 0.008], M["bone_ivory"], sides=5)

        for ty in (-5.24, -5.02, -4.80, -4.58):
            add_curved_spike(bm_head, [(sx * 0.41, ty, 6.90), (sx * 0.42, ty, 6.70)], [0.048, 0.008], M["bone_ivory"], sides=4)
        for ix in (0.08, 0.19):
            add_curved_spike(bm_head, [(sx * ix, -6.14, 6.86), (sx * ix, -6.15, 6.68)], [0.038, 0.008], M["bone_ivory"], sides=4)

        # --- MASSIVE CHUNKY BEVELED OBSIDIAN STAG-ANTLERS (TOWERING TO Z=10.22!) ---
        ant_main = [
            (sx * 0.40, -4.45, 7.80),
            (sx * 0.96, -3.95, 8.32),
            (sx * 1.48, -3.62, 8.54),
            (sx * 1.36, -2.96, 9.42),
            (sx * 0.56, -2.18, 10.22),
        ]
        for k in range(len(ant_main) - 1):
            ra = 0.32 - k * 0.052
            rb = 0.32 - (k + 1) * 0.052
            if k == len(ant_main) - 2:
                add_curved_spike(bm_head, [ant_main[k], ant_main[k + 1]], [ra, 0.015], M["basalt"], sides=5)
            else:
                add_prism(bm_head, ant_main[k], ant_main[k + 1], (ra, ra * 0.92), (rb, rb * 0.92), M["basalt"], sides=5)

        add_curved_spike(bm_head, [(sx * 1.44, -3.62, 8.46), (sx * 1.88, -3.52, 8.72), (sx * 1.78, -3.38, 9.26)], [0.21, 0.14, 0.015], M["basalt"], sides=4)
        add_curved_spike(bm_head, [(sx * 0.74, -4.05, 8.22), (sx * 0.66, -3.62, 8.92), (sx * 0.20, -3.28, 9.42)], [0.20, 0.13, 0.015], M["basalt"], sides=4)
        add_curved_spike(bm_head, [(sx * 0.64, -4.20, 7.98), (sx * 1.04, -3.22, 8.15), (sx * 1.12, -2.48, 8.42), (sx * 0.92, -1.96, 8.90)], [0.22, 0.16, 0.11, 0.015], M["basalt"], sides=4)

    # --- RIGGED BONE-PLATED LOWER JAW (exact grid_left_side Y=-5.8..-4.1, Z=6.3..6.85!) ---
    add_block(bm_jaw, (0.0, -5.05, 6.56), (0.58, 1.56, 0.26), (math.radians(-10), 0, 0), M["bone"], chamfer=0.14)
    add_block(bm_jaw, (0.0, -5.78, 6.46), (0.40, 0.36, 0.24), (math.radians(-6), 0, 0), M["bone"], chamfer=0.14)
    add_block(bm_jaw, (0.0, -4.95, 6.68), (0.36, 1.24, 0.14), (math.radians(-10), 0, 0), M["magma_deep"], chamfer=0.04)
    for sx in (-1, 1):
        for ty in (-5.68, -5.44, -5.20, -4.96, -4.72):
            add_curved_spike(bm_jaw, [(sx * 0.22, ty, 6.68), (sx * 0.23, ty, 6.86)], [0.038, 0.006], M["bone_ivory"], sides=4)
        add_curved_spike(bm_jaw, [(sx * 0.26, -4.55, 6.45), (sx * 0.32, -4.18, 6.26)], [0.11, 0.012], M["bone"], sides=4)

    return finalize_mesh("Dragon_Head", bm_head, mats), finalize_mesh("Dragon_Jaw", bm_jaw, mats)


# ------------------------------------------------------------------
# 4. EXACT 3-BAY CATHEDRAL BAT-CANOPY WINGS (PHOTOGRAMMETRY-LOCKED TO ALL 4 GRIDS!)
#    Mapped directly to:
#      - grid_front: X=±0.9..±5.65, Z=2.2..9.5 (3 HUGE OPEN CRIMSON BAYS!)
#      - grid_left_side: Y=-2.2..+6.2, Z=3.8..9.8 (HIGH CLEAN DOME ABOVE TAIL!)
#      - grid_back: symmetrical cathedral spread flanking glowing spine!
#      - grid_top: crisp ~35-deg swept-back bat wings!
# ------------------------------------------------------------------
def build_wing(side, mats):
    bm = bmesh.new()
    s = side

    # FINAL SWEET-SPOT 3D WING JOINTS (PERFECT CATHEDRAL ARCH IN FRONT/BACK + FULL HIGH SWEEP IN SIDE & HERO 3/4!)
    p_shldr = Vector((s * 0.95, -2.10, 5.25))
    p_elbow = Vector((s * 2.15, -0.75, 6.58))
    p_wrist = Vector((s * 2.78, -1.25, 9.30))

    # Wide Grand Cathedral Arch (X=±7.05 fills FRONT 100%, Y=+5.20 & Z=9.48 fills LEFT SIDE dome!)
    arch_pts = [
        p_wrist,
        Vector((s * 4.42,  0.42, 9.42)),   # High dome buckle (matches LEFT SIDE Z=9.5!)
        Vector((s * 5.75,  2.05, 8.52)),   # Wide upper-outer curve
        Vector((s * 6.65,  3.52, 7.05)),   # Broad outer canopy
        Vector((s * 7.05,  4.62, 5.05)),   # Lower-outer curve
        Vector((s * 6.82,  5.20, 2.38)),   # Sharp sweeping outer wingtip!
    ]

    # EXACTLY 2 HERO INTERNAL FINGERS (cleanly clearing curled tail in SIDE view!)
    f1_pts = [
        p_wrist + Vector((s * 0.12, 0.16, -0.22)),
        Vector((s * 3.62,  0.15, 8.10)),
        Vector((s * 4.02,  1.15, 6.48)),
        Vector((s * 4.18,  1.78, 5.20)),
        Vector((s * 4.12,  1.95, 4.42)),
    ]
    f2_pts = [
        Vector((s * 3.62,  0.15, 8.10)),
        Vector((s * 4.75,  1.52, 7.65)),
        Vector((s * 5.38,  2.75, 6.65)),
        Vector((s * 5.65,  3.62, 5.25)),
        Vector((s * 5.52,  4.08, 4.22)),
    ]
    p_hip_att = Vector((s * 1.25, -0.75, 5.35))

    # --- ARMORED MUSCULAR WING ARM (Shoulder -> Elbow -> Wrist) ---
    arm_pts = [
        p_shldr,
        p_shldr.lerp(p_elbow, 0.5) + Vector((0, 0.15, -0.10)),
        p_elbow,
        p_elbow.lerp(p_wrist, 0.5) + Vector((s * 0.16, 0.14, 0.05)),
        p_wrist,
    ]
    arm_rads = [(0.40, 0.36), (0.36, 0.32), (0.38, 0.34), (0.34, 0.30), (0.36, 0.32)]
    add_fitted_armor_tube(bm, arm_pts, arm_rads, n_sides=6, sub_per_seg=2,
                          mat_fn=lambda i, k, a, f: M["basalt"] if i % 2 == 0 else M["basalt_dark"],
                          groove_mat=M["basalt_dark"])
    # 3 Bold Square Glowing Bronze Buckles along the muscular wing arm!
    for idx_b in (1, 2, 3):
        t_dir = arm_pts[idx_b + 1] - arm_pts[idx_b - 1]
        add_rune_buckle(bm, arm_pts[idx_b], t_dir, (0, -1, 1), (0.54, 0.46, 0.54))

    # Dramatic Curved Bone Elbow Spur (exact grid_left_side Y=-1.6, Z=7.9!)
    add_curved_spike(bm, [
        p_elbow + Vector((-s * 0.12, -0.12, 0.22)),
        p_elbow + Vector((-s * 0.26, -0.68, 0.92)),
        p_elbow + Vector((-s * 0.38, -1.32, 1.48)),
    ], [0.28, 0.16, 0.015], M["bone"], sides=4)

    # Double Pointed Bone-Tan Wrist Thumb-Claws crowning cathedral peak (exact grid_front & grid_left_side!)
    add_curved_spike(bm, [
        p_wrist,
        p_wrist + Vector((-s * 0.18, -0.58, 0.24)),
        p_wrist + Vector((-s * 0.38, -1.12, 0.28)),
    ], [0.28, 0.16, 0.015], M["bone"], sides=4)
    add_curved_spike(bm, [
        p_wrist + Vector((0, 0.05, -0.44)),
        p_wrist + Vector((-s * 0.10, -0.48, -0.34)),
        p_wrist + Vector((-s * 0.22, -0.92, -0.34)),
    ], [0.22, 0.12, 0.015], M["bone"], sides=4)

    # --- GRAND ARCHED LEADING EDGE + 4 SQUARE BRONZE GLOWING BUCKLES ---
    arch_rads = [(0.32, 0.28), (0.30, 0.26), (0.27, 0.24), (0.24, 0.21), (0.19, 0.17), (0.04, 0.04)]
    add_fitted_armor_tube(bm, arch_pts[:-1], arch_rads[:-1], n_sides=6, sub_per_seg=2,
                          mat_fn=lambda i, k, a, f: M["basalt"] if i % 2 == 0 else M["basalt_dark"],
                          groove_mat=M["basalt_dark"])
    add_curved_spike(bm, [arch_pts[-2], arch_pts[-1]], [0.19, 0.015], M["crimson_plate"], sides=5)
    for idx_b in (1, 2, 3, 4):
        t_dir = arch_pts[idx_b + 1] - arch_pts[idx_b - 1]
        sc = 1.05 - idx_b * 0.10
        add_rune_buckle(bm, arch_pts[idx_b], t_dir, (0, 0, 1), (0.52 * sc, 0.44 * sc, 0.52 * sc))

    # --- 2 HERO RADIATING FINGER STRUTS + SQUARE BRONZE GLOWING BUCKLES ---
    for f_pts, b_idxs in ((f1_pts, (1, 2, 3)), (f2_pts, (2, 3))):
        frads = [(0.24, 0.22), (0.22, 0.20), (0.19, 0.17), (0.16, 0.14), (0.03, 0.03)]
        add_fitted_armor_tube(bm, f_pts[:-1], frads[:-1], n_sides=5, sub_per_seg=1,
                              mat_fn=lambda i, k, a, f: M["basalt"], groove_mat=M["basalt_dark"])
        add_curved_spike(bm, [f_pts[-2], f_pts[-1]], [0.16, 0.015], M["crimson_plate"], sides=4)
        for bi in b_idxs:
            t_dir = f_pts[bi + 1] - f_pts[bi - 1]
            sc = 0.96 - bi * 0.12
            add_rune_buckle(bm, f_pts[bi], t_dir, (s, -0.4, 0.5), (0.44 * sc, 0.36 * sc, 0.44 * sc))

    # --- EXACT 3 BROAD VELVETY CRIMSON TATTERED MEMBRANE BAYS! ---
    uv_layer = bm.loops.layers.uv.verify()

    def build_tattered_bay(chain_a, chain_b, n_u=9, n_v=8, tatter_seed=1, scallop_h=1.25):
        def sample_chain(ch, t):
            ft = t * (len(ch) - 1)
            i0 = min(int(ft), len(ch) - 2)
            a = ft - i0
            return ch[i0].lerp(ch[i0 + 1], a)

        grid_f, grid_b = [], []
        thick = 0.036
        mid_a, mid_b = sample_chain(chain_a, 0.5), sample_chain(chain_b, 0.5)
        bnorm = (mid_b - mid_a).cross(mid_a - chain_a[0])
        bnorm = bnorm.normalized() if bnorm.length > 1e-5 else Vector((0, 1, 0))

        for iv in range(n_v + 1):
            v_frac = iv / float(n_v)
            pa, pb = sample_chain(chain_a, v_frac), sample_chain(chain_b, v_frac)
            row_f, row_b = [], []
            for iu in range(n_u + 1):
                u_frac = iu / float(n_u)
                p = pa.lerp(pb, u_frac)
                if v_frac > 0.48:
                    w_edge = (v_frac - 0.48) / 0.52
                    scallop = math.sin(u_frac * math.pi) * scallop_h * (w_edge ** 1.35)
                    rip = (
                        0.32 * math.sin(u_frac * math.pi * 5.0 + tatter_seed * 2.3)
                        + 0.18 * math.cos(u_frac * math.pi * 9.0 + tatter_seed * 1.1)
                    ) * (w_edge ** 2.0) * math.sin(u_frac * math.pi)
                    p = p + Vector((0, 0, scallop + rip))
                billow = math.sin(u_frac * math.pi) * math.sin(v_frac * math.pi) * 0.10
                pc = p + bnorm * billow
                row_f.append(bm.verts.new(pc + bnorm * thick))
                row_b.append(bm.verts.new(pc - bnorm * thick))
            grid_f.append(row_f)
            grid_b.append(row_b)

        for iv in range(n_v):
            for iu in range(n_u):
                if iv == n_v - 1 and iu == 4 and (tatter_seed in (1, 2)):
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
            if iu == 4 and tatter_seed in (1, 2):
                continue
            try:
                fe = bm.faces.new([grid_f[n_v][iu], grid_f[n_v][iu + 1], grid_b[n_v][iu + 1], grid_b[n_v][iu]])
                fe.material_index = M["wing_membrane"]
                fe.smooth = False
            except ValueError:
                pass

    # Bay 1 (Outer Grand Sweeping Bay): Leading Arch -> Finger 2
    build_tattered_bay(arch_pts[1:], f2_pts, n_u=9, n_v=8, tatter_seed=1, scallop_h=1.45)
    # Bay 2 (Middle Hero Bay): Finger 2 -> Finger 1
    build_tattered_bay(f2_pts, f1_pts[1:], n_u=8, n_v=8, tatter_seed=2, scallop_h=1.20)
    # Bay 3 (Inner Bay): Finger 1 -> Wing Arm / Shoulder
    inner_edge = [p_wrist + Vector((-s * 0.05, 0.20, -0.40)), p_elbow, p_hip_att]
    build_tattered_bay(f1_pts, inner_edge, n_u=8, n_v=7, tatter_seed=3, scallop_h=0.95)
    # Small upper-front triangular wing web between Wrist -> Arch[1] -> Finger 2 root!
    build_tattered_bay([p_wrist, arch_pts[1]], [p_wrist, f1_pts[1]], n_u=4, n_v=4, tatter_seed=4, scallop_h=0.0)

    return finalize_mesh("Dragon_Wing_R" if side > 0 else "Dragon_Wing_L", bm, mats)


# ------------------------------------------------------------------
# 5. SLEEK FITTED ARMORED LEGS & MASSIVE 2.8u-WIDE 4-TALON BOSS PAWS!
#    Mapped directly to grid_front (paw X=±2.8, W=2.8u) & grid_left_side (front paw Y=-6.2..-3.3, rear paw Y=-0.5..+1.8)!
# ------------------------------------------------------------------
def add_giant_paw(bm, paw_center, side, scale=1.0, yaw_deg=0.0):
    pc = Vector(paw_center)
    rot_z = Matrix.Rotation(math.radians(yaw_deg), 4, "Z")

    def xform(local_pt):
        return pc + (rot_z @ Vector(local_pt)) * scale

    # Tapered stepped armored paw heel hugging the ankle cleanly (eliminates boxy square shoebox!)
    add_block(bm, xform((0.0, 0.08, 0.50)), (1.36 * scale, 1.06 * scale, 0.84 * scale), (0, 0, math.radians(yaw_deg)), M["basalt_dark"], chamfer=0.18)
    add_block(bm, xform((0.0, 0.42, 0.34)), (0.96 * scale, 0.56 * scale, 0.58 * scale), (0, 0, math.radians(yaw_deg)), M["basalt"], chamfer=0.16)
    # Subtle recessed glowing molten ankle crevice tucked cleanly under cuff (NO oversized bright band!)
    add_block(bm, xform((0.0, -0.02, 1.00)), (0.68 * scale, 0.56 * scale, 0.08 * scale), (0, 0, math.radians(yaw_deg)), M["magma_glow"], chamfer=0.02)

    # 4 Massive Compact Arched Toes spanning ~2.6u total width (exact grid_front!)
    toe_specs = [
        (-0.68, -0.22,  16.0, 0.88),
        (-0.23, -0.36,   5.0, 1.05),
        ( 0.23, -0.36,  -5.0, 1.05),
        ( 0.68, -0.22, -16.0, 0.88),
    ]
    for tx, ty, sp_deg, lsc in toe_specs:
        t_ang = math.radians(yaw_deg + sp_deg)
        dir_f = Vector((-math.sin(t_ang), -math.cos(t_ang), 0.0))
        knuckle_p = xform((tx, ty, 0.64))

        # Fitted stepped basalt toe block + forged bronze knuckle armor + tiny glowing rune square!
        add_block(bm, knuckle_p, (0.46 * scale, 0.68 * scale, 0.78 * scale), (0, 0, t_ang), M["basalt"], chamfer=0.14)
        add_block(bm, knuckle_p + Vector((0, 0, 0.38 * scale)), (0.44 * scale, 0.56 * scale, 0.28 * scale), (math.radians(-14), 0, t_ang), M["bronze"], chamfer=0.12)
        add_block(bm, knuckle_p + Vector((0, 0, 0.49 * scale)), (0.14 * scale, 0.14 * scale, 0.06 * scale), (math.radians(-14), 0, t_ang), M["magma_glow"], chamfer=0.02)

        # GIGANTIC STEEP-CURVED DARK-OBSIDIAN TALON plunging firmly into Z = 0.0!
        c0 = knuckle_p + dir_f * (0.24 * scale) + Vector((0, 0, 0.18 * scale))
        c1 = knuckle_p + dir_f * (0.68 * scale * lsc) + Vector((0, 0, 0.05 * scale))
        c2 = knuckle_p + dir_f * (0.98 * scale * lsc) + Vector((0, 0, -0.28 * scale))
        c3 = knuckle_p + dir_f * (1.08 * scale * lsc) + Vector((0, 0, -0.62 * scale))
        add_curved_spike(bm, [c0, c1, c2, c3],
                         [(0.22 * scale, 0.34 * scale), (0.19 * scale, 0.28 * scale), (0.12 * scale, 0.18 * scale), (0.018, 0.018)],
                         M["claw_dark"], sides=5)


def build_foreleg(side, mats):
    """Fitted Armored Muscular Foreleg mapped to grid_front (X=±2.0..±2.8) & grid_left_side (Y=-2.8..-4.7)!"""
    bm = bmesh.new()
    s = side

    p_shldr = Vector((s * 1.88, -2.95, 4.45))
    p_elbow = Vector((s * 2.15, -2.55, 3.00))
    p_wrist = Vector((s * 2.58, -4.18, 1.38))
    p_paw   = Vector((s * 2.75, -4.65, 0.00))

    # FITTED FLUSH ARMORED UPPER ARM & CHUNKY STEPPED FOREARM GAUNTLET (NO smooth red pipe!)
    add_fitted_armor_tube(bm, [p_shldr, p_elbow], [(0.78, 0.82), (0.70, 0.74)], n_sides=8, sub_per_seg=3,
                          mat_fn=lambda i, k, a, f: M["basalt"] if (i + k) % 2 == 0 else M["basalt_dark"],
                          groove_mat=M["basalt_dark"], up_hint=Vector((0, 1, 0)))

    add_fitted_armor_tube(bm, [p_elbow, p_wrist], [(0.74, 0.78), (0.88, 0.88)], n_sides=8, sub_per_seg=3,
                          mat_fn=lambda i, k, a, f: M["basalt_dark"] if abs(math.cos(a)) > 0.55 else (M["crimson_plate"] if i % 2 == 1 else M["basalt"]),
                          groove_mat=M["magma_deep"], up_hint=Vector((0, 1, 0)))

    # Layered Stepped Crimson Front Gauntlet Chevrons wrapping cleanly down the front of the forearm!
    for t_g, sc_g in ((0.26, 0.94), (0.62, 1.08), (0.90, 1.16)):
        pg = p_elbow.lerp(p_wrist, t_g)
        add_block(bm, pg + Vector((s * 0.04, -0.44, 0.02)), (1.06 * sc_g, 0.46 * sc_g, 0.44 * sc_g), (math.radians(38), s * math.radians(-8), 0), M["crimson_plate"], chamfer=0.14)

    # Bold Forged Bronze Elbow Guard Bracer + Rear Curved Bone Elbow Spike + Molten Inner Elbow Glint!
    add_block(bm, p_elbow + Vector((s * 0.22, 0.30, 0.14)), (1.04, 0.82, 0.68), (math.radians(-22), s * math.radians(14), 0), M["bronze"], chamfer=0.14)
    add_block(bm, p_elbow + Vector((s * 0.06, -0.32, 0.18)), (0.94, 0.48, 0.52), (math.radians(24), s * math.radians(-10), 0), M["bronze"], chamfer=0.14)
    add_curved_spike(bm, [p_elbow + Vector((s * 0.16, 0.34, 0.16)), p_elbow + Vector((s * 0.32, 0.90, 0.62)), p_elbow + Vector((s * 0.38, 1.30, 1.06))], [0.28, 0.16, 0.015], M["bone"], sides=4)
    add_block(bm, p_elbow + Vector((-s * 0.18, -0.32, -0.10)), (0.34, 0.28, 0.28), (0, 0, 0), M["magma_glow"], chamfer=0.06)

    # Recessed glowing molten-orange magma fissure tucked cleanly INSIDE the crimson forearm gauntlet (ends before wrist!)
    add_prism(bm, p_elbow + Vector((s * 0.06, -0.60, -0.22)), p_elbow.lerp(p_wrist, 0.82) + Vector((s * 0.05, -0.64, 0.02)), (0.044, 0.044), (0.052, 0.052), M["magma_glow"], sides=4)

    # Heavy Bronze & Basalt Wrist Cuff Collar
    add_block(bm, p_wrist + Vector((0, 0.04, 0.14)), (1.36, 1.18, 0.44), (math.radians(14), 0, 0), M["basalt_dark"], chamfer=0.12)
    add_block(bm, p_wrist + Vector((0, -0.34, 0.16)), (1.16, 0.42, 0.34), (math.radians(16), 0, 0), M["bronze"], chamfer=0.12)

    add_giant_paw(bm, p_paw, side, scale=1.08, yaw_deg=s * -8.0)
    return finalize_mesh("Dragon_Foreleg_R" if side > 0 else "Dragon_Foreleg_L", bm, mats)


def build_hindleg(side, mats):
    """Fitted Muscular Digitigrade Hindleg mapped to grid_left_side (hip Y=-0.5, knee -0.3, hock +0.9, paw +0.6)!"""
    bm = bmesh.new()
    s = side

    p_hip  = Vector((s * 1.55, -0.45, 3.85))
    p_knee = Vector((s * 1.80, -0.35, 2.55))
    p_hock = Vector((s * 1.98,  0.88, 1.85))
    p_paw  = Vector((s * 2.02,  0.55, 0.00))

    # Fitted chiseled armored thigh, shin & ankle (ZERO back-hip orange blobs!)
    add_fitted_armor_tube(bm, [p_hip, p_knee], [(0.86, 0.94), (0.68, 0.72)], n_sides=8, sub_per_seg=3,
                          mat_fn=lambda i, k, a, f: M["crimson_plate"] if (i + k) % 2 == 0 else M["basalt"],
                          groove_mat=M["basalt_dark"], up_hint=Vector((0, 1, 0)))

    add_fitted_armor_tube(bm, [p_knee, p_hock], [(0.60, 0.62), (0.50, 0.52)], n_sides=8, sub_per_seg=3,
                          mat_fn=lambda i, k, a, f: M["basalt_dark"] if k % 2 == 0 else M["basalt"],
                          groove_mat=M["basalt_dark"], up_hint=Vector((0, 1, 0)))

    add_fitted_armor_tube(bm, [p_hock, p_paw + Vector((0, 0, 0.75))], [(0.54, 0.56), (0.66, 0.66)], n_sides=8, sub_per_seg=3,
                          mat_fn=lambda i, k, a, f: M["crimson_plate"] if i % 2 == 0 else M["basalt"],
                          groove_mat=M["basalt_dark"], up_hint=Vector((0, 1, 0)))

    # Iconic Glowing Fiery Orange Inner Knee Bend Glint (exact grid_left_side Y=-0.25, Z=2.35!)
    add_block(bm, p_knee + Vector((0, 0.16, -0.14)), (0.48, 0.42, 0.42), (0, 0, 0), M["magma_glow"], chamfer=0.08)
    # Bronze Knee & Hock Armor Guards
    add_block(bm, p_knee + Vector((s * 0.10, -0.44, 0.10)), (0.72, 0.44, 0.66), (math.radians(18), 0, 0), M["bronze"], chamfer=0.12)
    add_block(bm, p_hock + Vector((s * 0.10,  0.34, 0.12)), (0.66, 0.52, 0.56), (math.radians(-26), 0, 0), M["bronze"], chamfer=0.12)

    add_giant_paw(bm, p_paw, side, scale=0.92, yaw_deg=s * -5.0)
    return finalize_mesh("Dragon_Hindleg_R" if side > 0 else "Dragon_Hindleg_L", bm, mats)


# ------------------------------------------------------------------
# 6. CURLED ARMORED TAIL + MULTI-SHARDED FIERY CRYSTAL THORN MACE
#    Mapped directly to grid_left_side (Y=+0.2..+6.15, Z=1.8..3.9 -> curl up!) & grid_back & grid_top!
# ------------------------------------------------------------------
def build_tail_segments(mats):
    pts = [
        (0.15, 3.68, 1.10, 1.02),  # 0: Hips root (dropped 0.40u lower to match LEFT SIDE & BACK overlay 1:1!)
        (0.95, 2.88, 0.96, 0.90),  # 1
        (1.82, 2.22, 0.84, 0.78),  # 2
        (2.70, 1.72, 0.74, 0.68),  # 3
        (3.60, 1.48, 0.65, 0.60),  # 4: Low sweeping belly (exact grid_left_side Z=0.9..2.0!)
        (4.42, 1.48, 0.60, 0.56),  # 5: Turning upward!
        (5.06, 1.66, 0.58, 0.54),  # 6: Mace base collar
        (5.58, 1.88, 0.54, 0.52),  # 7: Crystal mace center (tip reaches Y=+6.45, Z=1.1..2.8!)
    ]

    seg_ranges = [
        ("Dragon_Tail_1", 0, 2, False),
        ("Dragon_Tail_2", 2, 5, False),
        ("Dragon_Tail_3", 5, 7, True),
    ]
    objs = []
    for nm, i_start, i_end, has_mace in seg_ranges:
        bm = bmesh.new()
        seg_spine = [(0.0, pts[i][0], pts[i][1]) for i in range(i_start, i_end + 1)]
        seg_rads  = [(pts[i][2], pts[i][3]) for i in range(i_start, i_end + 1)]

        def tail_mat(i, k, am, idx_f):
            # Bottom belly facet = warm glowing amber scutes; sides = alternating basalt & crimson!
            if math.sin(am) < -0.62:
                return M["belly_amber"]
            elif abs(math.cos(am)) > 0.45:
                return M["crimson_plate"] if (i + k) % 2 == 0 else M["basalt"]
            return M["basalt_dark"]

        add_fitted_armor_tube(bm, seg_spine, seg_rads, n_sides=8, sub_per_seg=2, mat_fn=tail_mat, groove_mat=M["basalt_dark"])

        # Continuous Dorsal Bronze Rune Vertebrae + Flanking Curved Bone Spines!
        for i in range(i_start, i_end):
            y0, z0, rx0, rz0 = pts[i]
            y1, z1, rx1, rz1 = pts[i + 1]
            p0, p1 = Vector((0, y0, z0)), Vector((0, y1, z1))
            pm = p0.lerp(p1, 0.5)
            tang = (p1 - p0).normalized()
            rxm, rzm = (rx0 + rx1) * 0.5, (rz0 + rz1) * 0.5
            seg_l = (p1 - p0).length

            top_p = pm + Vector((0, 0, rzm * 0.98))
            add_rune_buckle(bm, top_p, tang, (0, 0, 1), (rxm * 0.72, seg_l * 0.62, 0.34))

            for sx in (-1, 1):
                sp0 = pm + Vector((sx * rxm * 0.64, -0.06, rzm * 0.56))
                sp1 = sp0 + Vector((sx * 0.38, 0.42, 0.46))
                sp2 = sp0 + Vector((sx * 0.54, 0.86, 0.68))
                sc_r = rxm / 0.85
                add_curved_spike(bm, [sp0, sp1, sp2], [0.18 * sc_r, 0.11 * sc_r, 0.015], M["bone"], sides=4)

        if has_mace:
            p_base = Vector((0, pts[6][0], pts[6][1]))
            p_tip  = Vector((0, pts[7][0], pts[7][1]))
            m_dir  = (p_tip - p_base).normalized()
            m_pitch = math.atan2(m_dir.z, m_dir.y)

            add_block(bm, p_base.lerp(p_tip, 0.30), (1.12, 0.90, 1.06), (m_pitch, 0, 0), M["basalt_dark"], chamfer=0.14)

            # 2 Dramatic Rings of BOLD Curved Pale-Bone Thorns bristling around the fiery crystal mace!
            for ring_t, r_dist, sp_len in ((0.05, 0.58, 1.18), (0.58, 0.66, 1.00)):
                rc = p_base.lerp(p_tip, ring_t)
                for k_ang in (0, 60, 120, 180, 240, 300):
                    a = math.radians(k_ang)
                    out_v = Vector((math.sin(a), 0.0, math.cos(a)))
                    sp0 = rc + out_v * (r_dist * 0.55)
                    sp1 = rc + out_v * (r_dist * 1.15) + m_dir * (sp_len * 0.35)
                    sp2 = rc + out_v * (r_dist * 1.52) + m_dir * (sp_len * 0.98)
                    add_curved_spike(bm, [sp0, sp1, sp2], [0.21, 0.125, 0.015], M["bone"], sides=4)

            # SCULPTED 9-SHARD FIERY VOLCANIC CRYSTAL TAIL MACE (matches REF BACK & LEFT SIDE!)
            mace_c = p_tip + m_dir * 0.42
            add_crystal_gem(bm, mace_c, 0.64, 1.18, 0.68, (m_pitch, 0, 0), M["magma_deep"])
            add_crystal_gem(bm, mace_c + m_dir * 0.30, 0.44, 1.14, 0.46, (m_pitch, 0, 0), M["magma_glow"])
            add_crystal_gem(bm, mace_c + m_dir * 0.52, 0.24, 0.84, 0.26, (m_pitch, 0, 0), M["magma_hot"])
            for dx, dz, tilt_x, tilt_z, mat_c in (
                ( 0.00,  0.44,  0.42,  0.00, M["magma_hot"]),
                ( 0.00, -0.44, -0.42,  0.00, M["magma_glow"]),
                ( 0.42,  0.00,  0.00, -0.42, M["magma_glow"]),
                (-0.42,  0.00,  0.00,  0.42, M["magma_glow"]),
                ( 0.30,  0.30,  0.28, -0.28, M["magma_deep"]),
                (-0.30,  0.30,  0.28,  0.28, M["magma_deep"]),
            ):
                add_crystal_gem(bm, mace_c + Vector((dx, 0.0, dz)), 0.24, 0.70, 0.26, (m_pitch + tilt_x, 0, tilt_z), mat_c)

        objs.append(finalize_mesh(nm, bm, mats))
    return objs


def build_r6_scale_dummy(mats):
    """Exact R6 Roblox scale dummy (~1.25u tall -> ~5 studs compared to 40-stud boss, matching ref_hero_34.png!)."""
    bm = bmesh.new()
    s = 1.22
    cx, cy = 0.85, -6.15
    add_block(bm, (cx - 0.11 * s, cy, 0.20 * s), (0.18 * s, 0.18 * s, 0.40 * s), (0, 0, 0), M["scale_dummy"], chamfer=0.04)
    add_block(bm, (cx + 0.11 * s, cy, 0.20 * s), (0.18 * s, 0.18 * s, 0.40 * s), (0, 0, 0), M["scale_dummy"], chamfer=0.04)
    add_block(bm, (cx,            cy, 0.60 * s), (0.40 * s, 0.20 * s, 0.40 * s), (0, 0, 0), M["scale_dummy"], chamfer=0.04)
    add_block(bm, (cx - 0.29 * s, cy, 0.60 * s), (0.16 * s, 0.18 * s, 0.40 * s), (0, 0, 0), M["scale_dummy"], chamfer=0.04)
    add_block(bm, (cx + 0.29 * s, cy, 0.60 * s), (0.16 * s, 0.18 * s, 0.40 * s), (0, 0, 0), M["scale_dummy"], chamfer=0.04)
    add_block(bm, (cx,            cy, 0.91 * s), (0.22 * s, 0.22 * s, 0.22 * s), (0, 0, 0), M["scale_dummy"], chamfer=0.10)
    return finalize_mesh("Preview_R6_ScaleDummy", bm, mats)


# ------------------------------------------------------------------
# 7. RIGGING & INTIMIDATING BOSS IDLE ANIMATION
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

    add_bone("root",      None,     (0,  0.00, 0.00), (0,  0.00, 1.50))
    add_bone("torso",     "root",   (0, -1.80, 4.05), (0, -4.15, 4.05))
    add_bone("neck",      "torso",  (0, -4.15, 4.95), (0, -4.25, 7.25))
    add_bone("head",      "neck",   (0, -4.25, 7.25), (0, -6.10, 7.04))
    add_bone("jaw",       "head",   (0, -4.40, 6.60), (0, -5.85, 6.46))

    add_bone("wing_L",    "torso",  (-0.90, -2.15, 5.25), (-4.80, 2.20, 8.20))
    add_bone("wing_R",    "torso",  ( 0.90, -2.15, 5.25), ( 4.80, 2.20, 8.20))

    add_bone("foreleg_L", "torso",  (-1.88, -2.95, 4.45), (-2.75, -4.65, 0.10))
    add_bone("foreleg_R", "torso",  ( 1.88, -2.95, 4.45), ( 2.75, -4.65, 0.10))
    add_bone("hindleg_L", "torso",  (-1.55, -0.45, 3.85), (-2.02,  0.55, 0.10))
    add_bone("hindleg_R", "torso",  ( 1.55, -0.45, 3.85), ( 2.02,  0.55, 0.10))

    add_bone("tail_1",    "torso",  (0, 0.15, 3.88), (0, 1.80, 2.65))
    add_bone("tail_2",    "tail_1", (0, 1.80, 2.65), (0, 4.32, 1.88))
    add_bone("tail_3",    "tail_2", (0, 4.32, 1.88), (0, 6.20, 2.05))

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

        heave = math.sin(ph) * 0.16
        pb_torso = arm_obj.pose.bones["torso"]
        pb_torso.location = (0, 0, heave)
        pb_torso.rotation_euler = (math.radians(math.sin(ph) * 2.2), 0, 0)
        pb_torso.keyframe_insert("location", frame=f)
        pb_torso.keyframe_insert("rotation_euler", frame=f)

        for lname in ("foreleg_L", "foreleg_R", "hindleg_L", "hindleg_R"):
            pbl = arm_obj.pose.bones[lname]
            pbl.location = (0, 0, -heave * 0.90)
            pbl.rotation_euler = (math.radians(-math.sin(ph) * 1.8), 0, 0)
            pbl.keyframe_insert("location", frame=f)
            pbl.keyframe_insert("rotation_euler", frame=f)

        pb_neck = arm_obj.pose.bones["neck"]
        pb_neck.rotation_euler = (math.radians(-math.sin(ph - 0.25) * 4.8), 0, math.radians(math.sin(ph) * 3.2))
        pb_neck.keyframe_insert("rotation_euler", frame=f)

        pb_head = arm_obj.pose.bones["head"]
        pb_head.rotation_euler = (math.radians(math.sin(ph - 0.45) * 5.2), 0, math.radians(-math.cos(ph) * 4.2))
        pb_head.keyframe_insert("rotation_euler", frame=f)

        pb_jaw = arm_obj.pose.bones["jaw"]
        pb_jaw.rotation_euler = (math.radians(2.0 + max(0.0, math.sin(ph - 0.35)) * 14.0), 0, 0)
        pb_jaw.keyframe_insert("rotation_euler", frame=f)

        for wname, sgn in (("wing_L", -1), ("wing_R", 1)):
            pb = arm_obj.pose.bones[wname]
            pb.rotation_euler = (
                math.radians(math.sin(ph - 0.4) * 5.0),
                math.radians(sgn * math.sin(ph - 0.2) * 8.5),
                math.radians(sgn * math.cos(ph) * 4.0),
            )
            pb.keyframe_insert("rotation_euler", frame=f)

        for tname, lag, amp_z, amp_x in (("tail_1", 0.3, 6.5, 3.0), ("tail_2", 0.8, 11.0, 4.5), ("tail_3", 1.3, 15.0, 6.0)):
            pb = arm_obj.pose.bones[tname]
            pb.rotation_euler = (
                math.radians(math.sin(ph - lag) * amp_x),
                0,
                math.radians(math.cos(ph - lag) * amp_z),
            )
            pb.keyframe_insert("rotation_euler", frame=f)

    bpy.ops.object.mode_set(mode="OBJECT")


# ------------------------------------------------------------------
# 8. MUSEUM STUDIO LIGHTING & EXACT 6-VIEW CAMERA RIG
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
    scene.view_settings.exposure = 0.12

    world = bpy.data.worlds.new("World")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = srgb("#1D1D21")
    bg.inputs[1].default_value = 0.78

    bpy.ops.mesh.primitive_plane_add(size=100.0, location=(0, 0, -0.02))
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

    add_sun("KeySun",    2.35, (42, -18,  34), (1.00, 0.95, 0.90))
    add_sun("FrontFill", 1.45, (68,   6, -15), (0.98, 0.94, 0.92))
    add_sun("BackRim",   1.35, (48,  12, 165), (1.00, 0.85, 0.72))
    add_sun("SideFill",  0.95, (52,  25, -95), (0.94, 0.94, 1.00))

    for lname, loc, en in (
        ("HeartBounce", (0.0, -5.80, 3.95), 75.0),
        ("MaceBounce",  (0.0,  6.70, 2.25), 55.0),
    ):
        ld = bpy.data.lights.new(name=lname, type="POINT")
        ld.energy = en
        ld.color = (1.0, 0.42, 0.04)
        ld.shadow_soft_size = 0.85
        lo = bpy.data.objects.new(name=lname, object_data=ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 58.0
    cam_obj = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj, floor


def point_camera(cam_obj, pos, target, lens=58.0, up_axis="Y", roll_deg=0.0):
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

    # Exact calibrated 6-view cameras (longer 70mm telephoto matches ref ortho-like perspective!)
    bpy.context.scene.frame_set(0)
    views = [
        ("view_front",      (  0.0, -28.0,  5.00), (0.0,  0.0,  5.00), 68.0, False, True,  0.0),
        ("view_left_side",  ( 28.5,   0.0,  5.00), (0.0,  0.0,  5.00), 68.0, False, True,  0.0),
        ("view_back",       (  0.0,  28.5,  5.00), (0.0,  0.0,  5.00), 68.0, False, True,  0.0),
        ("view_right_side", (-28.5,   0.0,  5.00), (0.0,  0.0,  5.00), 68.0, False, True,  0.0),
        ("view_top",        (  0.0,   0.0, 31.50), (0.0,  0.0,  3.50), 66.0, False, False, 180.0),
        ("view_hero_34",    ( 19.2, -20.2,  5.80), (0.2,  0.2,  4.65), 54.0, True,  True,  0.0),
    ]
    for vname, cpos, ctgt, lens, show_d, show_f, roll in views:
        dummy_obj.hide_render = not show_d
        floor.hide_render = not show_f
        point_camera(cam, cpos, ctgt, lens=lens, roll_deg=roll)
        bpy.context.scene.render.filepath = os.path.join(REN_DIR, f"{vname}.png")
        bpy.ops.render.render(write_still=True)

    if render_idle:
        dummy_obj.hide_render = False
        floor.hide_render = False
        bpy.context.scene.frame_set(0)
        bpy.context.scene.render.resolution_x = 1024
        bpy.context.scene.render.resolution_y = 1024
        point_camera(cam, (19.6, -20.8, 5.80), (0.2, 0.25, 4.70), lens=52.0)
        bpy.context.scene.render.filepath = os.path.join(OUT_DIR, "MagmaDragon_Hero_HD.png")
        bpy.ops.render.render(write_still=True)

        bpy.context.scene.render.resolution_x = 560
        bpy.context.scene.render.resolution_y = 560
        for f in range(1, 61):
            bpy.context.scene.frame_set(f)
            bpy.context.scene.render.filepath = os.path.join(ANIM_DIR, f"idle_{f:03d}.png")
            bpy.ops.render.render(write_still=True)

    dummy_obj.hide_render = False
    floor.hide_render = False
    point_camera(cam, (16.5, -17.5, 5.30), (0.0, -0.3, 4.50), lens=56.0)
    bpy.context.scene.frame_set(0)

    mesh_objs = [o for o, _ in parts]
    total_tris = sum(sum(max(1, len(p.vertices) - 2) for p in o.data.polygons) for o in mesh_objs)
    print(f"MagmaDragonBoss V2 (Grid-Mapped) complete! Pieces={len(mesh_objs)}, Total Tris={total_tris}")

    blend_path = os.path.join(OUT_DIR, "MagmaDragonBoss.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)


if __name__ == "__main__":
    main()
