"""
ULTRA-DETAILED Hybrid Micro-Voxel Magma Dragon World Boss — V3 Iteration 3 (10/10 Video-Style Masterpiece!)
Fuses:
  1. EXACT Hybrid Micro-Voxel Style from the reference video (Rock Bear, Godzilla, Crocodile, Moose, Kitsune):
       - 100% mirror-symmetric pure flat-shaded stepped orthogonal micro-voxels (`VoxelVolume`, VOX=0.132)
         for skull, jaw, S-neck, torso, limbs, 4-toe stepped paws & curled tail (ZERO 2D textures,
         ZERO pixel confetti, ZERO zebra stripes!).
       - OBSESSIVE sculpted solid-color layered armor & organic hero details:
         overlapping beveled crimson/basalt shoulder pauldrons, flank & thigh armor scales,
         5-pair segmented curved bone ribcage framing an 11-facet blazing octahedral Magma Heart,
         sleek segmented beveled basalt wing beams with forged-bronze glowing rune buckles,
         organic jagged branching molten-orange 3D lava veins on BOTH faces of all 3 crimson bays,
         chiseled bright-charcoal obsidian stag-antlers, gleaming curved ivory saber fangs,
         uninterrupted bronze-rune dorsal spine + twin curved bone spine rows, and an unobstructed
         11-shard blazing crystal tail mace crowned by 2 rings of razor bone thorns!
  2. EXACT calibrated 10-unit 6-view photogrammetric blueprint of the user's Magma Dragon Boss reference!
"""
import os
import sys
import math
import numpy as np
import bmesh
import bpy
from mathutils import Vector, Matrix, Euler

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\magma_dragon_boss"
REN_DIR = os.path.join(OUT_DIR, "renders_v3")
ANIM_DIR = os.path.join(OUT_DIR, "anim_v3")
os.makedirs(REN_DIR, exist_ok=True)
os.makedirs(ANIM_DIR, exist_ok=True)

# Ultra-crisp micro-voxel resolution (~76 voxels tall!)
VOX = 0.132


def srgb(hex_str):
    h = hex_str.lstrip("#")
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    def to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (to_lin(r), to_lin(g), to_lin(b), 1.0)


# Pure solid-color Video-Style Matte & Luminous Palette (ZERO muddy 2D textures!)
PAL_SPECS = [
    # (name, hex, rough, metal, emit_hex, emit_str)
    ("charcoal",      "#3B3238", 0.60, 0.08, None,      0.0),  # 1: Main volcanic basalt charcoal armor
    ("charcoal_hi",   "#564A52", 0.56, 0.10, None,      0.0),  # 2: Chiseled lighter basalt bevel plates & antlers
    ("charcoal_dark", "#241D22", 0.66, 0.08, None,      0.0),  # 3: Deep obsidian crevices, sockets, underside
    ("crimson",       "#9B2A26", 0.54, 0.08, None,      0.0),  # 4: Vivid volcanic blood-crimson armor & wings
    ("crimson_dark",  "#68191B", 0.60, 0.06, None,      0.0),  # 5: Deep shaded crimson scale underside & wing rim
    ("crimson_hi",    "#BE3B2C", 0.52, 0.08, None,      0.0),  # 6: Sunlit crimson pauldron / gauntlet edge plates
    ("bone",          "#D8AB80", 0.54, 0.02, None,      0.0),  # 7: Warm weathered bone (ribs, spines, jaw, claws)
    ("bone_sh",       "#AA7D58", 0.58, 0.02, None,      0.0),  # 8: Shaded bone bevel / knuckle bands / keel
    ("ivory",         "#F6E9CE", 0.40, 0.00, None,      0.0),  # 9: Crisp bright ivory saber-fangs & teeth
    ("bronze",        "#D28C52", 0.42, 0.28, None,      0.0),  # 10: Forged bronze buckles, knuckles, vertebrae
    ("bronze_dark",   "#965C32", 0.48, 0.24, None,      0.0),  # 11: Shaded bronze trim & elbow/knee guards
    ("claw_dark",     "#443840", 0.38, 0.16, None,      0.0),  # 12: Crisp dark obsidian curved talons
    ("magma_deep",    "#C62808", 0.34, 0.00, "#DC3008", 1.15), # 13: Deep lava-red glowing recess & outer crystal
    ("magma_glow",    "#FF680C", 0.26, 0.00, "#FF6408", 1.72), # 14: Blazing molten-orange fissures, veins, runes
    ("magma_hot",     "#FFD432", 0.18, 0.00, "#FFB818", 2.40), # 15: White-hot golden-amber crystal core & eyes
    ("belly_amber",   "#D95A18", 0.46, 0.05, "#E8580C", 0.68), # 16: Warm glowing ember under-tail belly plates
    ("scale_dummy",   "#E4E4E8", 0.70, 0.00, None,      0.0),  # 17: Clean white R6 Roblox scale dummy
]
M = {sp[0]: idx + 1 for idx, sp in enumerate(PAL_SPECS)}  # 1-based IDs (0 = empty voxel!)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_materials():
    mats = []
    for name, col_h, rough, metal, emi_h, emi_s in PAL_SPECS:
        mat = bpy.data.materials.new(name=f"Mat_{name}")
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = srgb(col_h)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.26
        if emi_h is not None and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = srgb(emi_h)
            bsdf.inputs["Emission Strength"].default_value = emi_s
        mats.append(mat)
    return mats


def smin(a, b, k=0.35):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1.0 - h) + a * h - k * h * (1.0 - h)


# ------------------------------------------------------------------
# FAST VECTORIZED MIRROR-SYMMETRIC MICRO-VOXEL ENGINE
# ------------------------------------------------------------------
class VoxelVolume:
    """High-resolution axis-aligned orthogonal micro-voxel grid with exact X=0 mirror alignment!"""
    def __init__(self, name, bbox_min, bbox_max, vox=VOX, sym_grid_x=False):
        self.name = name
        self.vox = vox
        lo = np.array(bbox_min, dtype=np.float32)
        hi = np.array(bbox_max, dtype=np.float32)
        if sym_grid_x:
            # Guarantee 100.000% exact mirror symmetry around X=0 (even number of X voxels!)
            half_n = int(math.ceil(max(abs(lo[0]), abs(hi[0])) / vox)) + 1
            lo[0] = -half_n * vox
            nx = half_n * 2
        else:
            nx = int(math.ceil((hi[0] - lo[0]) / vox)) + 2
        ny = int(math.ceil((hi[1] - lo[1]) / vox)) + 2
        nz = int(math.ceil((hi[2] - lo[2]) / vox)) + 2
        self.origin = lo
        self.dims = (nx, ny, nz)
        self.grid = np.zeros(self.dims, dtype=np.uint8)
        cx = self.origin[0] + (np.arange(nx, dtype=np.float32) + 0.5) * vox
        cy = self.origin[1] + (np.arange(ny, dtype=np.float32) + 0.5) * vox
        cz = self.origin[2] + (np.arange(nz, dtype=np.float32) + 0.5) * vox
        self.X, self.Y, self.Z = np.meshgrid(cx, cy, cz, indexing="ij")
        self.AX = np.abs(self.X)

    def put(self, mask, mat_id):
        self.grid[mask] = mat_id

    def sd_ellipsoid(self, c, r, sym_x=False, power=2.4):
        xx = self.AX if sym_x else self.X
        dx = np.abs(xx - c[0]) / max(r[0], 1e-4)
        dy = np.abs(self.Y - c[1]) / max(r[1], 1e-4)
        dz = np.abs(self.Z - c[2]) / max(r[2], 1e-4)
        return (dx ** power + dy ** power + dz ** power) ** (1.0 / power) - 1.0

    def sd_capsule(self, a, b, ra, rb, sym_x=False, scale_xz=None):
        xx = self.AX if sym_x else self.X
        a = np.array(a, dtype=np.float32)
        b = np.array(b, dtype=np.float32)
        ab = b - a
        ab2 = float(np.dot(ab, ab)) + 1e-8
        t = np.clip(((xx - a[0]) * ab[0] + (self.Y - a[1]) * ab[1] + (self.Z - a[2]) * ab[2]) / ab2, 0.0, 1.0)
        dx = xx - (a[0] + ab[0] * t)
        dy = self.Y - (a[1] + ab[1] * t)
        dz = self.Z - (a[2] + ab[2] * t)
        if scale_xz is not None:
            dx = dx / scale_xz[0]
            dz = dz / scale_xz[1]
        dist = np.sqrt(dx * dx + dy * dy + dz * dz)
        rad = ra + (rb - ra) * t
        return dist - rad, t

    def sd_chain(self, pts, rads, sym_x=False, scale_xz=None):
        d = np.full(self.dims, 1e9, dtype=np.float32)
        t_all = np.zeros(self.dims, dtype=np.float32)
        n_seg = len(pts) - 1
        for i in range(n_seg):
            di, ti = self.sd_capsule(pts[i], pts[i + 1], rads[i], rads[i + 1], sym_x=sym_x, scale_xz=scale_xz)
            better = di < d
            d = np.where(better, di, d)
            t_all = np.where(better, (i + ti) / float(n_seg), t_all)
        return d, t_all

    def box_mask(self, x0, x1, y0, y1, z0, z1, sym_x=False):
        xx = self.AX if sym_x else self.X
        return (xx >= x0) & (xx <= x1) & (self.Y >= y0) & (self.Y <= y1) & (self.Z >= z0) & (self.Z <= z1)

    def paint_clean_basalt(self, mask, crimson_mask=None, row_axis="diag", row_step=3.6):
        """CLEAN cohesive multi-tone stepped basalt & crimson armor (ZERO noise, ZERO zebra stripes!)."""
        coord = self.Z if row_axis == "z" else (self.Y if row_axis == "y" else (self.Z - self.Y * 0.52))
        phase = np.mod(coord / (self.vox * row_step), 1.0)

        self.grid[mask] = M["charcoal"]
        # Subtle recessed armor-plate seam & crisp chiseled upper bevel
        self.grid[mask & (phase < 0.18)] = M["charcoal_dark"]
        self.grid[mask & (phase > 0.80)] = M["charcoal_hi"]

        if crimson_mask is not None:
            cm = mask & crimson_mask
            self.grid[cm] = M["crimson"]
            self.grid[cm & (phase < 0.20)] = M["crimson_dark"]
            self.grid[cm & (phase > 0.80)] = M["crimson_hi"]

    def to_mesh_object(self, mats):
        g = self.grid
        nx, ny, nz = g.shape
        s = self.vox
        ox, oy, oz = self.origin

        bm = bmesh.new()
        vert_cache = {}
        def get_v(ix, iy, iz):
            key = (ix, iy, iz)
            v = vert_cache.get(key)
            if v is None:
                v = bm.verts.new((ox + ix * s, oy + iy * s, oz + iz * s))
                vert_cache[key] = v
            return v

        dirs = [
            ( 1, 0, 0, [(1,0,0),(1,1,0),(1,1,1),(1,0,1)]),
            (-1, 0, 0, [(0,1,0),(0,0,0),(0,0,1),(0,1,1)]),
            ( 0, 1, 0, [(1,1,0),(0,1,0),(0,1,1),(1,1,1)]),
            ( 0,-1, 0, [(0,0,0),(1,0,0),(1,0,1),(0,0,1)]),
            ( 0, 0, 1, [(0,0,1),(1,0,1),(1,1,1),(0,1,1)]),
            ( 0, 0,-1, [(0,1,0),(1,1,0),(1,0,0),(0,0,0)]),
        ]
        padded = np.pad(g, 1, mode="constant", constant_values=0)
        solid = g > 0

        for dx, dy, dz, corners in dirs:
            nbr = padded[1 + dx : 1 + dx + nx, 1 + dy : 1 + dy + ny, 1 + dz : 1 + dz + nz]
            exposed = solid & (nbr == 0)
            coords = np.argwhere(exposed)
            if len(coords) == 0:
                continue
            mat_ids = g[exposed] - 1
            for (ix, iy, iz), mi in zip(coords.tolist(), mat_ids.tolist()):
                vs = [get_v(ix + cx, iy + cy, iz + cz) for (cx, cy, cz) in corners]
                try:
                    f = bm.faces.new(vs)
                    f.material_index = mi
                    f.smooth = False
                except ValueError:
                    pass

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(self.name)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        for mat in mats:
            obj.data.materials.append(mat)
        return obj


# ------------------------------------------------------------------
# CLEAN SCULPTED SOLID-COLOR HERO MESH HELPERS
# ------------------------------------------------------------------
def _frame_from_dir(tang, up_hint=Vector((0, 0, 1))):
    t = tang.normalized()
    u = up_hint.normalized()
    if abs(t.dot(u)) > 0.96:
        u = Vector((1, 0, 0))
    right = t.cross(u).normalized()
    up = right.cross(t).normalized()
    return right, up, t


def add_sculpt_block(bm, center, size, rot_euler=(0, 0, 0), mat_idx=0, chamfer=0.14):
    sx, sy, sz = size
    ret = bmesh.ops.create_cube(bm, size=1.0)
    verts = ret["verts"]
    for v in verts:
        v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
    edges = list({e for v in verts for e in v.link_edges})
    ch_off = min(sx, sy, sz) * chamfer
    if ch_off > 0.004:
        bev = bmesh.ops.bevel(bm, geom=edges, offset=ch_off, segments=1, affect="EDGES", clamp_overlap=True)
        verts = [v for v in (set(verts) | set(bev["verts"])) if v.is_valid]
    faces = list({f for v in verts for f in v.link_faces if f.is_valid})
    xf = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    for v in verts:
        v.co = xf @ v.co
    for f in faces:
        f.material_index = mat_idx
        f.smooth = False
    return faces


def add_oriented_beam(bm, p0, p1, w0, h0, w1=None, h1=None, up_hint=(0, 0, 1), mat_idx=0, segs=3, recess_mat=None):
    p0, p1 = Vector(p0), Vector(p1)
    if w1 is None:
        w1 = w0
    if h1 is None:
        h1 = h0
    tang = p1 - p0
    L = tang.length
    if L < 1e-4:
        return
    right, up, fwd = _frame_from_dir(tang, Vector(up_hint))
    rot_e = Matrix((right, fwd, up)).transposed().to_4x4().to_euler("XYZ")

    for k in range(segs):
        t0 = k / float(segs)
        t1 = (k + 1) / float(segs)
        tm = 0.5 * (t0 + t1)
        seg_len = L / float(segs) * 0.94
        w = w0 + (w1 - w0) * tm
        h = h0 + (h1 - h0) * tm
        ctr = p0.lerp(p1, tm)
        add_sculpt_block(bm, ctr, (w, seg_len, h), rot_e, mat_idx, chamfer=0.16)
        if recess_mat is not None and k < segs - 1:
            j_ctr = p0.lerp(p1, t1)
            add_sculpt_block(bm, j_ctr, (w * 0.84, L / float(segs) * 0.14, h * 0.84), rot_e, recess_mat, chamfer=0.05)


def add_curved_horn(bm, pts, radii, mat_idx, sides=6, up_hint=Vector((0, 0, 1)), smooth=False):
    vpts = [Vector(p) for p in pts]
    rings = []
    for i, p in enumerate(vpts):
        tang = (vpts[1] - vpts[0]) if i == 0 else ((vpts[-1] - vpts[-2]) if i == len(vpts) - 1 else (vpts[i + 1] - vpts[i - 1]))
        if tang.length < 1e-5:
            tang = Vector((0, 0, 1))
        right, up, _ = _frame_from_dir(tang, up_hint)
        r = radii[i]
        rx, rz = r if isinstance(r, tuple) else (r, r)
        if i == len(vpts) - 1 and max(rx, rz) < 0.018:
            rings.append([bm.verts.new(p)])
        else:
            ring = [bm.verts.new(p + right * (math.cos((k + 0.5) * math.tau / sides) * rx) + up * (math.sin((k + 0.5) * math.tau / sides) * rz)) for k in range(sides)]
            rings.append(ring)
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        if len(r1) == 1:
            for k in range(len(r0)):
                try:
                    f = bm.faces.new([r0[k], r0[(k + 1) % len(r0)], r1[0]])
                    f.material_index = mat_idx; f.smooth = smooth
                except ValueError:
                    pass
        else:
            for k in range(sides):
                kn = (k + 1) % sides
                try:
                    f = bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
                    f.material_index = mat_idx; f.smooth = smooth
                except ValueError:
                    pass
    if len(rings[0]) >= 3:
        try:
            f = bm.faces.new(list(reversed(rings[0])))
            f.material_index = mat_idx; f.smooth = smooth
        except ValueError:
            pass


def add_gem(bm, center, rx, ry, rz, rot_euler=(0, 0, 0), mat_idx=0):
    vl = [Vector((0,-ry,0)), Vector((0,ry,0)), Vector((-rx,0,0)), Vector((rx,0,0)), Vector((0,0,rz)), Vector((0,0,-rz))]
    xf = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    vs = [bm.verts.new(xf @ v) for v in vl]
    for a, b, c in ((0,4,2),(0,3,4),(0,2,5),(0,5,3),(1,2,4),(1,4,3),(1,5,2),(1,3,5)):
        try:
            f = bm.faces.new([vs[a], vs[b], vs[c]])
            f.material_index = mat_idx; f.smooth = False
        except ValueError:
            pass


def add_bronze_buckle(bm, pos, tang, up_hint, size_xyz):
    right, up, fwd = _frame_from_dir(Vector(tang), Vector(up_hint))
    rot_e = Matrix((right, fwd, up)).transposed().to_4x4().to_euler("XYZ")
    sx, sy, sz = size_xyz
    add_sculpt_block(bm, pos, (sx, sy, sz), rot_e, M["bronze"] - 1, chamfer=0.14)
    for su in (-1, 1):
        add_sculpt_block(bm, Vector(pos) + up * (su * sz * 0.47), (sx * 0.56, sy * 0.56, sz * 0.10), rot_e, M["bronze_dark"] - 1, chamfer=0.04)
        add_sculpt_block(bm, Vector(pos) + up * (su * sz * 0.51), (sx * 0.36, sy * 0.38, sz * 0.08), rot_e, M["magma_glow"] - 1, chamfer=0.02)
        add_sculpt_block(bm, Vector(pos) + up * (su * sz * 0.54), (sx * 0.18, sy * 0.20, sz * 0.05), rot_e, M["magma_hot"] - 1, chamfer=0.01)
    for sr in (-1, 1):
        add_sculpt_block(bm, Vector(pos) + right * (sr * sx * 0.47), (sx * 0.10, sy * 0.54, sz * 0.52), rot_e, M["bronze_dark"] - 1, chamfer=0.04)
        add_sculpt_block(bm, Vector(pos) + right * (sr * sx * 0.51), (sx * 0.08, sy * 0.36, sz * 0.34), rot_e, M["magma_glow"] - 1, chamfer=0.02)
        add_sculpt_block(bm, Vector(pos) + right * (sr * sx * 0.54), (sx * 0.05, sy * 0.18, sz * 0.18), rot_e, M["magma_hot"] - 1, chamfer=0.01)


def finish_bm(name, bm, mats):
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
# 1. CLEAN SYMMETRIC MICRO-VOXEL TORSO + OVERLAPPING SCULPTED FLANK SCALES + 5-PAIR BONE RIBCAGE
# ------------------------------------------------------------------
def build_torso(mats):
    v = VoxelVolume("Dragon_Torso_Vox", (-2.6, -5.6, 1.3), (2.6, 0.8, 6.2), VOX, sym_grid_x=True)

    # Sleeker tapering V-keel so ALL 5 pairs of bone ribs sit proud and crisp!
    d_chest = v.sd_ellipsoid((0.0, -3.72, 4.08), (1.56, 1.50, 1.46), power=2.4)
    d_keel  = v.sd_ellipsoid((0.0, -3.86, 2.74), (0.86, 0.92, 0.94), power=2.1)
    d_waist = v.sd_ellipsoid((0.0, -1.75, 4.10), (1.24, 1.68, 1.06), power=2.4)
    d_hips  = v.sd_ellipsoid((0.0, -0.35, 3.92), (1.32, 1.15, 1.06), power=2.5)
    d_shldr = v.sd_ellipsoid((1.50, -3.12, 4.55), (0.86, 1.05, 0.88), sym_x=True, power=2.5)

    d_front = smin(d_chest, d_keel, 0.36)
    d_rear  = smin(d_waist, d_hips, 0.35)
    d = smin(smin(d_front, d_rear, 0.36), d_shldr, 0.25)
    body_m = d <= 0.0

    # Clean cohesive volcanic basalt torso + crimson shoulder armor ONLY (NO zebra flank stripes — real 3D flank plates layered below!)
    crimson_m = (v.AX > 1.08) & (v.Y > -4.25) & (v.Y < -2.10) & (v.Z > 3.55) & (v.Z < 5.35)
    v.paint_clean_basalt(body_m, crimson_mask=crimson_m, row_axis="diag", row_step=3.8)

    # Clean 3-Tier Shingled Crimson Shoulder Pauldron Step Plates
    for tier in range(3):
        tz = 4.98 - tier * 0.44
        ty = -3.12 + tier * 0.14
        tx = 1.66 + tier * 0.14
        pm = v.box_mask(tx - 0.34, tx + 0.34, ty - 0.76 + tier * 0.06, ty + 0.76 - tier * 0.06, tz - 0.16, tz + 0.16, sym_x=True)
        v.put(pm, M["crimson"] if tier != 1 else M["crimson_hi"])
        v.put(pm & (v.Z < tz - 0.07), M["crimson_dark"])

    # Forged Bronze Shoulder Crown Pads
    v.put(v.box_mask(1.18, 1.82, -3.52, -2.72, 5.12, 5.46, sym_x=True), M["bronze"])
    v.put(v.box_mask(1.36, 1.64, -3.28, -2.98, 5.42, 5.56, sym_x=True), M["magma_glow"])

    # Clean fiery diamond recess framing the Magma Heart (sharp crisp V-taper, zero blunt orange bar below!)
    dx_h = v.AX / 0.78
    dz_h = np.abs(v.Z - 3.96) / 0.96
    cav = (dx_h + dz_h < 1.0) & (v.Y < -4.45) & (v.Y > -5.55)
    v.put(cav & (v.Y < -4.90), 0)
    v.put(cav & (v.Y >= -4.90) & (v.Y < -4.55), M["magma_deep"])
    v.put((dx_h + dz_h < 0.70) & (v.Y >= -4.90) & (v.Y < -4.55), M["magma_glow"])

    # Delicate tiny glowing ember slits ONLY between the lower V-keel bone ribs!
    on_skin = body_m & (d > -VOX * 1.15)
    v.put(on_skin & (v.Y < -4.55) & (v.Z > 2.98) & (v.Z < 3.16) & (v.AX < 0.22), M["magma_deep"])
    v.put(on_skin & (v.Y < -4.40) & (v.Z > 2.48) & (v.Z < 2.66) & (v.AX < 0.16), M["magma_deep"])

    obj_vox = v.to_mesh_object(mats)

    # --- HYBRID SCULPTED HERO DETAILS ON TORSO ---
    bm = bmesh.new()

    # 11-Facet Blazing Octahedral Magma Heart Crystal nestled inside carved voxel chest cavity!
    add_gem(bm, (0.0, -4.96, 3.96), 0.58, 0.30, 0.78, (math.radians(-12), 0, 0), M["magma_deep"] - 1)
    add_gem(bm, (0.0, -5.09, 3.96), 0.42, 0.28, 0.58, (math.radians(-12), 0, 0), M["magma_glow"] - 1)
    add_gem(bm, (0.0, -5.22, 3.96), 0.26, 0.26, 0.40, (math.radians(-12), 0, 0), M["magma_hot"] - 1)
    for dx, dz in ((-0.28, 0.24), (0.28, 0.24), (-0.28, -0.24), (0.28, -0.24)):
        add_gem(bm, (dx, -5.04, 3.96 + dz), 0.15, 0.18, 0.22, (math.radians(-12), dx * 0.5, 0), M["magma_glow"] - 1)

    # Central Dorsal Forged-Bronze Rune Vertebra Chain along the back!
    back_verts = [
        (0.0, -2.90, 5.38),
        (0.0, -2.28, 5.32),
        (0.0, -1.64, 5.20),
        (0.0, -1.00, 5.10),
        (0.0, -0.36, 5.02),
        (0.0,  0.22, 4.86),
    ]
    for idx_v, pv in enumerate(back_verts):
        tang = Vector((0, 1, -0.10 if idx_v >= 4 else -0.04))
        add_bronze_buckle(bm, pv, tang, (0, 0, 1), (0.64, 0.44, 0.36))

    for sx in (-1, 1):
        # 3 Hero Smile-Curved SEGMENTED Bone Ribs with knuckle collars & dark obsidian shoulder clasps!
        rib_specs = [
            (4.50, 5.22, -5.24, -3.44, 1.66, 0.156),  # Rib 1 (Top Collar)
            (3.96, 4.66, -5.32, -3.26, 1.76, 0.166),  # Rib 2 (Hero Mid)
            (3.38, 4.04, -5.12, -3.12, 1.60, 0.152),  # Rib 3 (Lower Chest)
        ]
        for zi, zo, yi, yo, xm, th in rib_specs:
            rpts, rrads = [], []
            for st in range(7):
                t = st / 6.0
                ang = t * math.pi * 0.62
                px = sx * (0.44 + (xm - 0.44) * math.sin(ang * 1.15))
                py = yi + (yo - yi) * (1.0 - math.cos(ang))
                pz = zi + (zo - zi) * (t ** 1.15)
                rpts.append((px, py, pz))
                if st == 0:
                    rrads.append((th * 0.24, th * 0.36))
                elif st == 6:
                    rrads.append((th * 0.46, th * 0.64))
                else:
                    b = 0.88 + 0.20 * math.sin(t * math.pi)
                    rrads.append((th * b * 0.86, th * b * 1.06))
            add_curved_horn(bm, rpts, rrads, M["bone"] - 1, sides=5)
            for kn_i in (2, 4):
                p_kn = Vector(rpts[kn_i])
                tg_kn = (Vector(rpts[kn_i + 1]) - Vector(rpts[kn_i - 1])).normalized()
                rr_kn, ru_kn, rf_kn = _frame_from_dir(tg_kn, Vector((0, 0, 1)))
                re_kn = Matrix((rr_kn, rf_kn, ru_kn)).transposed().to_4x4().to_euler("XYZ")
                add_sculpt_block(bm, p_kn, (th * 2.15, 0.11, th * 2.25), re_kn, M["bone_sh"] - 1, chamfer=0.14)
            p_end = Vector(rpts[-1])
            tg_end = (Vector(rpts[-1]) - Vector(rpts[-2])).normalized()
            rr_e, ru_e, rf_e = _frame_from_dir(tg_end, Vector((0, 0, 1)))
            re_e = Matrix((rr_e, rf_e, ru_e)).transposed().to_4x4().to_euler("XYZ")
            add_sculpt_block(bm, p_end, (th * 2.35, 0.24, th * 2.45), re_e, M["charcoal_dark"] - 1, chamfer=0.14)

        # 2 Proud Sculpted Lower V-Chevron Keel Ribs (100% proud & visible framing the tapered V-chest!)
        for zi, zo, yi, yo, xm, th in (
            (2.86, 3.44, -5.06, -3.38, 1.38, 0.140),
            (2.36, 2.92, -4.84, -3.22, 1.08, 0.126),
        ):
            rpts_k = [
                (sx * 0.16, yi, zi),
                (sx * (xm * 0.56), yi + (yo - yi) * 0.26, zi + (zo - zi) * 0.36),
                (sx * (xm * 0.90), yi + (yo - yi) * 0.66, zi + (zo - zi) * 0.72),
                (sx * xm, yo, zo),
            ]
            add_curved_horn(bm, rpts_k, [(th * 0.45, th * 0.55), (th, th * 1.12), (th * 0.92, th * 1.05), (th * 0.45, th * 0.55)], M["bone"] - 1, sides=5)
            p_m = Vector(rpts_k[1]).lerp(Vector(rpts_k[2]), 0.5)
            tg_m = (Vector(rpts_k[2]) - Vector(rpts_k[1])).normalized()
            rr_m, ru_m, rf_m = _frame_from_dir(tg_m, Vector((0, 0, 1)))
            re_m = Matrix((rr_m, rf_m, ru_m)).transposed().to_4x4().to_euler("XYZ")
            add_sculpt_block(bm, p_m, (th * 2.1, 0.10, th * 2.1), re_m, M["bone_sh"] - 1, chamfer=0.14)

        # Crisp Sculpted V-Keel Bone Sternum Crest Point at Z=1.7!
        if sx == 1:
            add_curved_horn(bm, [(0, -4.52, 2.46), (0, -4.16, 1.98), (0, -3.80, 1.62)], [0.24, 0.16, 0.015], M["bone_sh"] - 1, sides=4)

        # OVERLAPPING 3D SCULPTED FLANK ARMOR SCALES (diagonal shingled plates + subtle deep ember recess behind!)
        flank_rows = [
            (-2.60, 4.10, 1.44, 1.02, M["crimson"] - 1),
            (-2.02, 3.92, 1.36, 0.98, M["charcoal_hi"] - 1),
            (-1.44, 3.82, 1.30, 0.94, M["crimson"] - 1),
            (-0.84, 3.78, 1.32, 0.96, M["charcoal_hi"] - 1),
            (-2.22, 3.40, 1.24, 0.88, M["crimson_dark"] - 1),
            (-1.60, 3.28, 1.18, 0.84, M["charcoal"] - 1),
            (-0.98, 3.26, 1.22, 0.86, M["crimson_dark"] - 1),
        ]
        for fl_y, fl_z, fl_x, sc_s, fmat in flank_rows:
            add_sculpt_block(bm, (sx * fl_x, fl_y, fl_z), (0.28 * sc_s, 0.72 * sc_s, 0.48 * sc_s),
                             (math.radians(-22), sx * math.radians(14), sx * math.radians(-12)), fmat, chamfer=0.15)
        # Tiny fiery molten glow tucked subtly under lower flank armor lip (like reference SIDE view!)
        for gy, gz, gx in ((-1.85, 3.12, 1.10), (-1.18, 3.06, 1.12)):
            add_sculpt_block(bm, (sx * gx, gy, gz), (0.14, 0.28, 0.12), (math.radians(-18), 0, 0), M["magma_glow"] - 1, chamfer=0.04)

        # ICONIC GIANT CURVED REAR SHOULDER BONE BLADE (grid_left_side & grid_back!)
        add_curved_horn(bm, [
            (sx * 1.34, -2.28, 5.22),
            (sx * 1.90, -1.62, 4.58),
            (sx * 1.98, -1.48, 3.82),
            (sx * 1.68, -1.68, 3.08),
        ], [(0.18, 0.26), (0.22, 0.32), (0.16, 0.24), (0.015, 0.015)], M["bone"] - 1, sides=4)

        # 2 Sharp Bone Shoulder Crest Spikes crowning each shoulder!
        add_curved_horn(bm, [(sx * 1.44, -3.18, 5.24), (sx * 1.72, -2.86, 5.74), (sx * 1.88, -2.50, 6.18)], [0.22, 0.13, 0.015], M["bone"] - 1, sides=4)
        add_curved_horn(bm, [(sx * 1.18, -2.65, 5.32), (sx * 1.42, -2.26, 5.82), (sx * 1.56, -1.86, 6.20)], [0.20, 0.12, 0.015], M["bone"] - 1, sides=4)

        # Symmetrical Curved Dorsal Bone Spines flanking every back bronze vertebra!
        for pv in back_verts:
            add_curved_horn(bm, [
                (sx * 0.36, pv[1] - 0.05, pv[2] - 0.06),
                (sx * 0.44, pv[1] + 0.34, pv[2] + 0.42),
                (sx * 0.30, pv[1] + 0.80, pv[2] + 0.66),
            ], [0.17, 0.105, 0.015], M["bone"] - 1, sides=4)

    obj_det = finish_bm("Dragon_Torso_Detail", bm, mats)
    return [obj_vox, obj_det]


# ------------------------------------------------------------------
# 2. CLEAN SYMMETRIC MICRO-VOXEL S-NECK + BRONZE VERTEBRAE + CRIMSON MANE SPIKES
# ------------------------------------------------------------------
def build_neck(mats):
    v = VoxelVolume("Dragon_Neck_Vox", (-1.5, -5.2, 4.6), (1.5, -2.1, 7.8), VOX, sym_grid_x=True)
    neck_pts = [(0, -4.18, 4.92), (0, -3.65, 5.65), (0, -3.45, 6.38), (0, -3.72, 6.98), (0, -4.25, 7.28)]
    neck_rads = [1.02, 0.88, 0.78, 0.68, 0.60]
    d, _ = v.sd_chain(neck_pts, neck_rads)
    nm = d <= 0.0

    # Clean diagonal crimson armor scales on sides of S-neck (no flat horizontal zebra bars!)
    diag_n = np.mod((v.Z - v.Y * 0.55) / (VOX * 4.2), 1.0)
    crim = (v.AX > 0.34) & (diag_n > 0.38)
    v.paint_clean_basalt(nm, crimson_mask=crim, row_axis="diag", row_step=3.6)

    # Stepped overlapping bronze & bone chevron throat plates down the front of the S-neck!
    front_y = np.interp(v.Z, [4.9, 5.65, 6.38, 7.28], [-4.18, -3.65, -3.45, -4.25])
    throat = nm & (v.Y < front_y - 0.32) & (v.AX < 0.56)
    band = np.floor(v.Z / (VOX * 2.7)).astype(int)
    v.put(throat & ((band % 2) == 0), M["bronze"])
    v.put(throat & ((band % 2) == 1), M["charcoal_dark"])
    v.put(throat & (v.Y < front_y - 0.50) & ((band % 2) == 0), M["bone"])

    obj_vox = v.to_mesh_object(mats)

    bm = bmesh.new()
    for i in range(len(neck_pts) - 1):
        p0, p1 = Vector(neck_pts[i]), Vector(neck_pts[i + 1])
        rm = (neck_rads[i] + neck_rads[i + 1]) * 0.5
        tang = (p1 - p0).normalized()
        pm_c = p0.lerp(p1, 0.5)
        add_bronze_buckle(bm, pm_c + Vector((0, rm * 0.90, 0)), tang, (0, 1, 0.2), (0.48, 0.36, 0.30))

        for sub in (0.28, 0.78):
            pm = p0.lerp(p1, sub)
            bp = pm + Vector((0, rm * 0.90, 0))
            add_curved_horn(bm, [bp, bp + Vector((0, 0.44, 0.16)), bp + Vector((0, 0.80, 0.18))], [0.16, 0.095, 0.012], M["crimson"] - 1, sides=4)
            for sx in (-1, 1):
                sp0 = pm + Vector((sx * rm * 0.66, rm * 0.52, 0))
                sp1 = sp0 + Vector((sx * 0.22, 0.60, -0.06))
                add_curved_horn(bm, [sp0, sp0.lerp(sp1, 0.5) + Vector((0, 0, 0.05)), sp1], [0.17, 0.10, 0.012], M["crimson_dark"] - 1, sides=4)

    obj_det = finish_bm("Dragon_Neck_Detail", bm, mats)
    return [obj_vox, obj_det]


# ------------------------------------------------------------------
# 3. 100% MIRROR-SYMMETRIC MICRO-VOXEL DRAGON SKULL + FIERCE BOTH EYES + CHISELED ANTLERS
# ------------------------------------------------------------------
def build_head_and_jaw(mats):
    vh = VoxelVolume("Dragon_Head_Vox", (-1.1, -6.5, 6.7), (1.1, -3.8, 8.1), VOX * 0.80, sym_grid_x=True)
    skull_pts = [(0, -4.15, 7.36), (0, -4.80, 7.38), (0, -5.58, 7.22), (0, -6.24, 7.10)]
    skull_rads = [0.72, 0.68, 0.48, 0.36]
    d, _ = vh.sd_chain(skull_pts, skull_rads, scale_xz=(1.05, 0.70))
    hm = d <= 0.0
    vh.paint_clean_basalt(hm, crimson_mask=(vh.Z > 7.42) & (vh.Y > -5.65), row_axis="y", row_step=3.4)

    # Crisp symmetric nostrils at snout tip (-6.28)
    vh.put(vh.box_mask(0.11, 0.27, -6.40, -6.08, 7.10, 7.25, sym_x=True), M["charcoal_dark"])
    # Clean 1-voxel glowing magma seam along nose bridge crest!
    vh.put(hm & (vh.AX < 0.08) & (vh.Z > 7.34) & (vh.Y < -4.75) & (vh.Y > -5.85), M["magma_glow"])

    # Stepped Crimson Angry V-Brow Ridges overhanging dark recessed eye sockets + SYMMETRIC blazing dragon eyes!
    vh.put(vh.box_mask(0.30, 0.74, -5.28, -4.44, 7.48, 7.72, sym_x=True), M["crimson"])
    vh.put(vh.box_mask(0.42, 0.80, -5.08, -4.44, 7.62, 7.82, sym_x=True), M["crimson_hi"])
    # Deep obsidian eye socket recess
    vh.put(vh.box_mask(0.34, 0.72, -5.22, -4.64, 7.25, 7.48, sym_x=True), M["charcoal_dark"])
    # Fierce 100%-symmetric slanted glowing orange-gold pixel-voxel eyes (clearly visible from FRONT, SIDE & 3/4!)
    vh.put(vh.box_mask(0.38, 0.75, -5.22, -4.84, 7.30, 7.45, sym_x=True), M["magma_glow"])
    vh.put(vh.box_mask(0.44, 0.77, -5.16, -4.94, 7.32, 7.43, sym_x=True), M["magma_hot"])

    obj_head_vox = vh.to_mesh_object(mats)

    bm_h = bmesh.new()
    add_curved_horn(bm_h, [(0, -4.45, 7.74), (0, -4.08, 8.30), (0, -3.72, 8.78)], [0.20, 0.11, 0.012], M["charcoal_hi"] - 1, sides=4)

    for sx in (-1, 1):
        # 3 Compact Crisp Bone Cheek Frills
        for p0, p1, r0 in (
            ((sx * 0.56, -4.35, 7.30), (sx * 1.24, -3.88, 7.38), 0.13),
            ((sx * 0.58, -4.28, 7.04), (sx * 1.22, -3.82, 6.98), 0.12),
            ((sx * 0.52, -4.25, 6.78), (sx * 1.02, -3.80, 6.64), 0.10),
        ):
            add_curved_horn(bm_h, [p0, Vector(p0).lerp(Vector(p1), 0.55), p1], [r0, r0 * 0.50, 0.01], M["bone"] - 1, sides=4)

        # ICONIC CURVED IVORY SABER FANGS + SHARP UPPER TEETH!
        add_curved_horn(bm_h, [
            (sx * 0.34, -5.96, 6.90),
            (sx * 0.36, -6.02, 6.46),
            (sx * 0.32, -5.92, 5.98),
            (sx * 0.26, -5.76, 5.62),
        ], [0.105, 0.084, 0.050, 0.008], M["ivory"] - 1, sides=6)
        add_curved_horn(bm_h, [
            (sx * 0.46, -5.48, 6.92),
            (sx * 0.49, -5.48, 6.52),
            (sx * 0.46, -5.44, 6.14),
            (sx * 0.42, -5.38, 5.84),
        ], [0.098, 0.080, 0.046, 0.008], M["ivory"] - 1, sides=6)

        for ty in (-5.22, -5.00, -4.78, -4.56):
            add_curved_horn(bm_h, [(sx * 0.41, ty, 6.92), (sx * 0.42, ty, 6.70)], [0.048, 0.008], M["ivory"] - 1, sides=4)
        for ix in (0.08, 0.19):
            add_curved_horn(bm_h, [(sx * ix, -6.12, 6.88), (sx * ix, -6.13, 6.68)], [0.038, 0.008], M["ivory"] - 1, sides=4)

        # TOWERING CHISELED SEGMENTED OBSIDIAN STAG-ANTLERS!
        ant_main = [
            (sx * 0.40, -4.45, 7.80),
            (sx * 1.02, -3.95, 8.34),
            (sx * 1.62, -3.60, 8.58),
            (sx * 1.48, -2.92, 9.48),
            (sx * 0.62, -2.14, 10.28),
        ]
        for k in range(len(ant_main) - 2):
            r_a = 0.46 - k * 0.07
            r_b = 0.40 - k * 0.07
            add_oriented_beam(bm_h, ant_main[k], ant_main[k + 1], r_a, r_a * 0.92, r_b, r_b * 0.92,
                              up_hint=(0, 0, 1), mat_idx=M["charcoal_hi"] - 1, segs=2, recess_mat=M["charcoal_dark"] - 1)
        add_curved_horn(bm_h, [ant_main[-2], ant_main[-1]], [0.18, 0.015], M["charcoal_hi"] - 1, sides=4)

        for kpt in (ant_main[1], ant_main[2], ant_main[3]):
            add_sculpt_block(bm_h, Vector(kpt) + Vector((0, -0.06, -0.04)), (0.14, 0.14, 0.07), (0, 0, 0), M["magma_glow"] - 1, chamfer=0.02)

        add_oriented_beam(bm_h, ant_main[2], (sx * 2.02, -3.50, 8.84), 0.28, 0.26, 0.20, 0.20, mat_idx=M["charcoal_hi"] - 1, segs=1)
        add_curved_horn(bm_h, [(sx * 2.02, -3.50, 8.84), (sx * 1.92, -3.36, 9.44)], [0.15, 0.015], M["charcoal_hi"] - 1, sides=4)

        add_oriented_beam(bm_h, (sx * 0.80, -4.02, 8.26), (sx * 0.72, -3.60, 8.96), 0.26, 0.24, 0.18, 0.18, mat_idx=M["charcoal_hi"] - 1, segs=1)
        add_curved_horn(bm_h, [(sx * 0.72, -3.60, 8.96), (sx * 0.22, -3.26, 9.52)], [0.14, 0.015], M["charcoal_hi"] - 1, sides=4)

        add_oriented_beam(bm_h, (sx * 0.68, -4.18, 8.02), (sx * 1.12, -3.18, 8.20), 0.30, 0.26, 0.22, 0.20, mat_idx=M["charcoal_hi"] - 1, segs=2, recess_mat=M["charcoal_dark"] - 1)
        add_curved_horn(bm_h, [(sx * 1.12, -3.18, 8.20), (sx * 1.20, -2.44, 8.48), (sx * 0.98, -1.92, 8.98)], [0.16, 0.105, 0.015], M["charcoal_hi"] - 1, sides=4)

    obj_head_det = finish_bm("Dragon_Head_Detail", bm_h, mats)

    # --- SYMMETRIC MICRO-VOXEL BONE-PLATED LOWER JAW + SCULPTED LOWER TEETH ---
    vj = VoxelVolume("Dragon_Jaw_Vox", (-0.6, -6.2, 6.2), (0.6, -4.0, 6.9), VOX * 0.80, sym_grid_x=True)
    jaw_pts = [(0, -4.22, 6.68), (0, -5.08, 6.56), (0, -5.88, 6.48)]
    dj, _ = vj.sd_chain(jaw_pts, [0.40, 0.34, 0.24], scale_xz=(1.0, 0.55))
    jm = dj <= 0.0
    vj.put(jm, M["bone"])
    vj.put(jm & (vj.Z < 6.46), M["bone_sh"])
    vj.put(jm & (vj.Z > 6.60) & (vj.AX < 0.22), M["magma_deep"])
    obj_jaw_vox = vj.to_mesh_object(mats)

    bm_j = bmesh.new()
    for sx in (-1, 1):
        for ty in (-5.68, -5.44, -5.20, -4.96, -4.72):
            add_curved_horn(bm_j, [(sx * 0.22, ty, 6.68), (sx * 0.23, ty, 6.86)], [0.038, 0.006], M["ivory"] - 1, sides=4)
        add_curved_horn(bm_j, [(sx * 0.26, -4.55, 6.45), (sx * 0.32, -4.18, 6.26)], [0.11, 0.012], M["bone"] - 1, sides=4)
    obj_jaw_det = finish_bm("Dragon_Jaw_Detail", bm_j, mats)

    return [obj_head_vox, obj_head_det], [obj_jaw_vox, obj_jaw_det]


# ------------------------------------------------------------------
# 4. COLOSSAL 3-BAY SCULPTED SEGMENTED ARMOR WINGS + ORGANIC JAGGED MOLTEN-ORANGE VEINS!
# ------------------------------------------------------------------
def build_wing(side, mats):
    s = side
    p_shldr = Vector((s * 0.95, -2.10, 5.25))
    p_elbow = Vector((s * 2.25, -0.78, 6.62))
    p_wrist = Vector((s * 2.90, -1.25, 9.36))

    # Wingtips lifted slightly above tail silhouette (Z=3.12!) so the curled tail & blazing crystal mace are 100% UNOBSTRUCTED in SIDE view!
    arch_pts = [
        p_wrist,
        Vector((s * 4.55,  0.18, 9.48)),
        Vector((s * 5.95,  1.58, 8.62)),
        Vector((s * 6.88,  2.92, 7.15)),
        Vector((s * 7.28,  3.88, 5.22)),
        Vector((s * 7.05,  4.38, 3.12)),
    ]
    f1_pts = [
        p_wrist + Vector((s * 0.12, 0.14, -0.20)),
        Vector((s * 3.76,  0.02, 8.12)),
        Vector((s * 4.18,  0.95, 6.50)),
        Vector((s * 4.35,  1.52, 5.24)),
        Vector((s * 4.28,  1.68, 4.48)),
    ]
    f2_pts = [
        Vector((s * 3.76,  0.02, 8.12)),
        Vector((s * 4.92,  1.24, 7.68)),
        Vector((s * 5.58,  2.35, 6.64)),
        Vector((s * 5.88,  3.12, 5.32)),
        Vector((s * 5.75,  3.52, 4.36)),
    ]
    p_hip_att = Vector((s * 1.25, -0.75, 5.35))

    bm = bmesh.new()

    # Sleek Segmented Beveled Basalt Wing Arm & Arch
    arm_pts = [
        p_shldr,
        p_shldr.lerp(p_elbow, 0.5) + Vector((0, 0.12, -0.06)),
        p_elbow,
        p_elbow.lerp(p_wrist, 0.5) + Vector((s * 0.16, 0.10, 0.05)),
        p_wrist,
    ]
    arm_w = [0.64, 0.58, 0.60, 0.54, 0.58]
    for i in range(len(arm_pts) - 1):
        add_oriented_beam(bm, arm_pts[i], arm_pts[i + 1], arm_w[i], arm_w[i] * 0.92, arm_w[i + 1], arm_w[i + 1] * 0.92,
                          up_hint=(0, -1, 1), mat_idx=M["charcoal"] - 1, segs=3, recess_mat=M["charcoal_dark"] - 1)

    arch_w = [0.54, 0.50, 0.44, 0.38, 0.30, 0.14]
    for i in range(len(arch_pts) - 2):
        add_oriented_beam(bm, arch_pts[i], arch_pts[i + 1], arch_w[i], arch_w[i] * 1.05, arch_w[i + 1], arch_w[i + 1] * 1.05,
                          up_hint=(0, 0, 1), mat_idx=M["charcoal"] - 1, segs=3, recess_mat=M["charcoal_dark"] - 1)
        add_oriented_beam(bm, arch_pts[i] + Vector((0, 0, 0.16)), arch_pts[i + 1] + Vector((0, 0, 0.14)),
                          arch_w[i] * 0.52, 0.14, arch_w[i + 1] * 0.52, 0.12,
                          up_hint=(0, 0, 1), mat_idx=M["charcoal_hi"] - 1, segs=3)
    add_curved_horn(bm, [arch_pts[-2], arch_pts[-1]], [0.18, 0.015], M["crimson"] - 1, sides=5)

    for f_pts, f_w in ((f1_pts, [0.38, 0.34, 0.28, 0.22]), (f2_pts, [0.34, 0.30, 0.26, 0.20])):
        for i in range(len(f_pts) - 2):
            add_oriented_beam(bm, f_pts[i], f_pts[i + 1], f_w[i], f_w[i] * 0.92, f_w[i + 1], f_w[i + 1] * 0.92,
                              up_hint=(s, -0.4, 0.5), mat_idx=M["charcoal"] - 1, segs=3, recess_mat=M["charcoal_dark"] - 1)
        add_curved_horn(bm, [f_pts[-2], f_pts[-1]], [0.16, 0.015], M["crimson"] - 1, sides=4)

    # Forged-Bronze Glowing Rune Buckles cleanly wrapping EVERY wing joint!
    for idx_b in (1, 2, 3):
        add_bronze_buckle(bm, arm_pts[idx_b], arm_pts[idx_b + 1] - arm_pts[idx_b - 1], (0, -1, 1), (0.64, 0.44, 0.64))
    for idx_b in (1, 2, 3, 4):
        sc = 1.06 - idx_b * 0.11
        add_bronze_buckle(bm, arch_pts[idx_b], arch_pts[idx_b + 1] - arch_pts[idx_b - 1], (0, 0, 1), (0.58 * sc, 0.42 * sc, 0.60 * sc))
    for f_pts, b_idxs in ((f1_pts, (1, 2, 3)), (f2_pts, (1, 2, 3))):
        for bi in b_idxs:
            sc = 0.94 - bi * 0.12
            add_bronze_buckle(bm, f_pts[bi], f_pts[bi + 1] - f_pts[bi - 1], (s, -0.4, 0.5), (0.44 * sc, 0.34 * sc, 0.44 * sc))

    # Dramatic Curved Bone Elbow Spur & Double Bone Wrist Claws!
    add_curved_horn(bm, [
        p_elbow + Vector((-s * 0.12, -0.12, 0.22)),
        p_elbow + Vector((-s * 0.26, -0.68, 0.92)),
        p_elbow + Vector((-s * 0.38, -1.32, 1.48)),
    ], [0.28, 0.16, 0.015], M["bone"] - 1, sides=4)
    add_curved_horn(bm, [p_wrist, p_wrist + Vector((-s * 0.18, -0.58, 0.24)), p_wrist + Vector((-s * 0.38, -1.16, 0.28))], [0.28, 0.16, 0.015], M["bone"] - 1, sides=4)
    add_curved_horn(bm, [p_wrist + Vector((0, 0.05, -0.44)), p_wrist + Vector((-s * 0.10, -0.48, -0.34)), p_wrist + Vector((-s * 0.22, -0.94, -0.34))], [0.22, 0.12, 0.015], M["bone"] - 1, sides=4)

    # --- 3 BROAD FACETED CRIMSON TATTERED BAYS + ORGANIC JAGGED CROSS-BAY LAVA CRACKS (NO STRAIGHT NEON RAILS!) ---
    def build_clean_crimson_bay(chain_a, chain_b, n_u=10, n_v=9, tatter_seed=1, scallop_h=1.25):
        def sample_ch(ch, t):
            ft = t * (len(ch) - 1)
            i0 = min(int(ft), len(ch) - 2)
            return ch[i0].lerp(ch[i0 + 1], ft - i0)

        grid_c, grid_f, grid_b = [], [], []
        thick = 0.036
        mid_a, mid_b = sample_ch(chain_a, 0.5), sample_ch(chain_b, 0.5)
        bnorm = (mid_b - mid_a).cross(mid_a - chain_a[0])
        bnorm = bnorm.normalized() if bnorm.length > 1e-5 else Vector((0, 1, 0))

        for iv in range(n_v + 1):
            vf = iv / float(n_v)
            pa, pb = sample_ch(chain_a, vf), sample_ch(chain_b, vf)
            rc, rf, rb = [], [], []
            for iu in range(n_u + 1):
                uf = iu / float(n_u)
                p = pa.lerp(pb, uf)
                if vf > 0.48:
                    we = (vf - 0.48) / 0.52
                    scallop = math.sin(uf * math.pi) * scallop_h * (we ** 1.35)
                    rip = (0.36 * math.sin(uf * math.pi * 5.0 + tatter_seed * 2.3) + 0.18 * math.cos(uf * math.pi * 9.0 + tatter_seed)) * (we ** 2.0) * math.sin(uf * math.pi)
                    p = p + Vector((0, 0, scallop + rip))
                billow = math.sin(uf * math.pi) * math.sin(vf * math.pi) * 0.12
                pc = p + bnorm * billow
                rc.append(pc)
                rf.append(bm.verts.new(pc + bnorm * thick))
                rb.append(bm.verts.new(pc - bnorm * thick))
            grid_c.append(rc); grid_f.append(rf); grid_b.append(rb)

        for iv in range(n_v):
            for iu in range(n_u):
                if iv == n_v - 1 and iu == n_u // 2 and tatter_seed in (1, 2):
                    continue
                is_edge = (iu == 0 or iu == n_u - 1 or iv == 0)
                is_glow_zone = (iv >= n_v - 3 and iu >= 2 and iu <= n_u - 3)
                mi = (M["crimson_dark"] - 1) if is_edge else ((M["crimson_hi"] - 1) if is_glow_zone else (M["crimson"] - 1))
                try:
                    ff = bm.faces.new([grid_f[iv][iu], grid_f[iv][iu + 1], grid_f[iv + 1][iu + 1], grid_f[iv + 1][iu]])
                    ff.material_index = mi; ff.smooth = False
                except ValueError:
                    pass
                try:
                    fb = bm.faces.new([grid_b[iv][iu], grid_b[iv + 1][iu], grid_b[iv + 1][iu + 1], grid_b[iv][iu + 1]])
                    fb.material_index = mi; fb.smooth = False
                except ValueError:
                    pass

        for iu in range(n_u):
            if iu == n_u // 2 and tatter_seed in (1, 2):
                continue
            try:
                fe = bm.faces.new([grid_f[n_v][iu], grid_f[n_v][iu + 1], grid_b[n_v][iu + 1], grid_b[n_v][iu]])
                fe.material_index = M["crimson_dark"] - 1; fe.smooth = False
            except ValueError:
                pass

        # ORGANIC JAGGED CROSS-BAY VOLCANIC LAVA CRACKS (deep molten-orange rivers + sparse bright amber fork hotspots!)
        if n_u >= 7:
            def sample_grid(u_f, v_f):
                u_c = max(0.0, min(float(n_u), u_f * n_u))
                v_c = max(0.0, min(float(n_v), v_f * n_v))
                iu0 = min(int(u_c), n_u - 1); iv0 = min(int(v_c), n_v - 1)
                fu = u_c - iu0; fv = v_c - iv0
                p00 = grid_c[iv0][iu0]; p10 = grid_c[iv0][iu0 + 1]
                p01 = grid_c[iv0 + 1][iu0]; p11 = grid_c[iv0 + 1][iu0 + 1]
                return p00.lerp(p10, fu).lerp(p01.lerp(p11, fu), fv)

            # Distinct jagged volcanic crack network per bay (crosses diagonally ACROSS the bay, NOT parallel rails!)
            if tatter_seed == 1:
                crack_nets = [
                    [(0.08, 0.68), (0.28, 0.58), (0.48, 0.66), (0.68, 0.55), (0.90, 0.62)],
                    [(0.22, 0.38), (0.44, 0.45), (0.66, 0.38), (0.84, 0.44)],
                    [(0.48, 0.66), (0.44, 0.45)],
                    [(0.68, 0.55), (0.66, 0.78)],
                ]
                hot_forks = [(0.48, 0.66), (0.68, 0.55), (0.44, 0.45)]
            elif tatter_seed == 2:
                crack_nets = [
                    [(0.06, 0.62), (0.26, 0.72), (0.48, 0.58), (0.72, 0.68), (0.94, 0.60)],
                    [(0.22, 0.38), (0.44, 0.46), (0.66, 0.36), (0.84, 0.46)],
                    [(0.48, 0.58), (0.44, 0.46)],
                    [(0.72, 0.68), (0.68, 0.84)],
                ]
                hot_forks = [(0.48, 0.58), (0.26, 0.72), (0.66, 0.36)]
            else:
                crack_nets = [
                    [(0.08, 0.60), (0.32, 0.70), (0.58, 0.56), (0.88, 0.66)],
                    [(0.24, 0.38), (0.50, 0.45), (0.78, 0.38)],
                    [(0.58, 0.56), (0.50, 0.45)],
                ]
                hot_forks = [(0.58, 0.56), (0.32, 0.70)]

            for net in crack_nets:
                base_pts = [sample_grid(u_f, v_f) for (u_f, v_f) in net]
                for face_sgn in (-1.0, 1.0):
                    pts_off = [pt + bnorm * (face_sgn * (thick + 0.015)) for pt in base_pts]
                    n_p = len(pts_off)
                    rads_v = [0.022 if (i == 0 or i == n_p - 1) else 0.032 for i in range(n_p)]
                    add_curved_horn(bm, pts_off, rads_v, M["magma_glow"] - 1, sides=4, up_hint=bnorm)
            # Crisp short golden-hot ember sparks ONLY at main vein forks (authentic volcanic magma crack pop!)
            for (uh, vh) in hot_forks:
                ph = sample_grid(uh, vh)
                for face_sgn in (-1.0, 1.0):
                    add_gem(bm, ph + bnorm * (face_sgn * (thick + 0.024)), 0.055, 0.055, 0.055, (0, 0, 0), M["magma_hot"] - 1)

    build_clean_crimson_bay(arch_pts[1:], f2_pts, n_u=10, n_v=9, tatter_seed=1, scallop_h=1.28)
    build_clean_crimson_bay(f2_pts, f1_pts[1:], n_u=9, n_v=9, tatter_seed=2, scallop_h=1.12)
    build_clean_crimson_bay(f1_pts, [p_wrist + Vector((-s * 0.05, 0.18, -0.40)), p_elbow, p_hip_att], n_u=9, n_v=8, tatter_seed=3, scallop_h=0.88)
    build_clean_crimson_bay([p_wrist, arch_pts[1]], [p_wrist, f1_pts[1]], n_u=4, n_v=4, tatter_seed=4, scallop_h=0.0)

    obj_det = finish_bm(f"Dragon_Wing_{'R' if s > 0 else 'L'}", bm, mats)
    return [obj_det]


# ------------------------------------------------------------------
# 5. ULTRA-DETAILED MICRO-VOXEL FORE & HIND LEGS + 4-TOE ARMORED PAWS + TALONS
# ------------------------------------------------------------------
def add_sculpted_paw_claws(bm, paw_center, scale=1.0, yaw_deg=0.0):
    pc = Vector(paw_center)
    rot_z = Matrix.Rotation(math.radians(yaw_deg), 4, "Z")
    def xf(pt):
        return pc + (rot_z @ Vector(pt)) * scale

    toe_specs = [(-0.70, -0.20, 17.0, 0.88), (-0.24, -0.36, 5.0, 1.06), (0.24, -0.36, -5.0, 1.06), (0.70, -0.20, -17.0, 0.88)]
    for tx, ty, sp_deg, lsc in toe_specs:
        t_ang = math.radians(yaw_deg + sp_deg)
        dir_f = Vector((-math.sin(t_ang), -math.cos(t_ang), 0.0))
        kp = xf((tx, ty, 0.62))

        add_sculpt_block(bm, kp + dir_f * (-0.06 * scale) + Vector((0, 0, -0.14 * scale)),
                         (0.42 * scale, 0.62 * scale, 0.68 * scale), (0, 0, t_ang), M["charcoal"] - 1, chamfer=0.12)
        add_sculpt_block(bm, kp + Vector((0, 0, 0.34 * scale)), (0.44 * scale, 0.56 * scale, 0.24 * scale), (math.radians(-14), 0, t_ang), M["bronze"] - 1, chamfer=0.14)
        add_sculpt_block(bm, kp + Vector((0, 0, 0.45 * scale)), (0.14 * scale, 0.14 * scale, 0.06 * scale), (math.radians(-14), 0, t_ang), M["magma_glow"] - 1, chamfer=0.02)

        c0 = kp + dir_f * (0.22 * scale) + Vector((0, 0, 0.18 * scale))
        c1 = kp + dir_f * (0.68 * scale * lsc) + Vector((0, 0, 0.05 * scale))
        c2 = kp + dir_f * (0.98 * scale * lsc) + Vector((0, 0, -0.28 * scale))
        c3 = kp + dir_f * (1.08 * scale * lsc) + Vector((0, 0, -0.60 * scale))
        add_curved_horn(bm, [c0, c1, c2, c3],
                        [(0.22 * scale, 0.34 * scale), (0.19 * scale, 0.28 * scale), (0.12 * scale, 0.18 * scale), (0.018, 0.018)],
                        M["claw_dark"] - 1, sides=6)


def build_foreleg(side, mats):
    s = side
    p_shldr = Vector((s * 1.88, -2.95, 4.45))
    p_elbow = Vector((s * 2.15, -2.55, 3.00))
    p_wrist = Vector((s * 2.58, -4.18, 1.38))
    p_paw   = Vector((s * 2.75, -4.65, 0.00))

    x_lo, x_hi = (0.9, 4.3) if s > 0 else (-4.3, -0.9)
    vl = VoxelVolume(f"Dragon_ForelegVox_{'R' if s > 0 else 'L'}", (x_lo, -6.2, 0.0), (x_hi, -1.4, 5.1), VOX)

    d_up, _ = vl.sd_chain([tuple(p_shldr), tuple(p_elbow)], [0.80, 0.72])
    d_lo, _ = vl.sd_chain([tuple(p_elbow), tuple(p_wrist)], [0.76, 0.88])
    d_paw   = vl.sd_ellipsoid((p_paw.x, p_paw.y + 0.08, 0.56), (0.98, 0.80, 0.56), power=3.0)
    d = smin(smin(d_up, d_lo, 0.22), d_paw, 0.18)
    lm = (d <= 0.0) & (vl.Z >= 0.0)

    # Clean crimson front forearm gauntlet over dark basalt upper arm!
    crimson_m = (d_lo <= 0.10) & (vl.Y < p_elbow.y - 0.38) & (vl.Z > 1.15) & (vl.Z < 3.02)
    vl.paint_clean_basalt(lm, crimson_mask=crimson_m, row_axis="z", row_step=3.6)

    # Tapered organic stepped molten fissure down center of crimson forearm gauntlet (NO horizontal top "T" bar!)
    fiss_x = p_elbow.x + (p_wrist.x - p_elbow.x) * np.clip((p_elbow.z - vl.Z) / (p_elbow.z - p_wrist.z), 0, 1)
    fiss_jog = np.sin(vl.Z * 4.5) * VOX * 0.55  # Subtle natural volcanic jog!
    on_skin = lm & (d > -VOX * 1.25)
    on_front = on_skin & (vl.Z > 1.40) & (vl.Z < 2.75) & (vl.Y < p_elbow.y - 0.68)
    vl.put(on_front & (np.abs(vl.X - (fiss_x + fiss_jog)) < VOX * 0.78), M["magma_glow"])
    vl.put(on_front & (vl.Z < 2.25) & (np.abs(vl.X - (fiss_x + fiss_jog)) < VOX * 0.34), M["magma_hot"])

    # Slim localized wrist ember crevice tucked neatly under bronze wrist cuff!
    slim_wrist = on_skin & (np.abs(vl.Z - 1.08) < VOX * 0.62) & (vl.Y < p_wrist.y + 0.05)
    vl.put(slim_wrist, M["magma_deep"])
    vl.put(slim_wrist & (np.abs(vl.X - p_wrist.x) < 0.48), M["magma_glow"])

    # Stepped Forged Bronze Wrist Cuff Collar!
    vl.put(lm & (vl.Z >= 1.16) & (vl.Z <= 1.42), M["bronze"])
    obj_vox = vl.to_mesh_object(mats)

    bm = bmesh.new()
    # Layered 3D Sculpted Crimson & Basalt Forearm Gauntlet Armor Plates!
    for tier_z, tier_y, sc_g, gmat in (
        (2.50, -3.02, 0.98, M["crimson"] - 1),
        (1.94, -3.58, 1.06, M["crimson_hi"] - 1),
    ):
        for side_g in (-1, 1):
            fx = p_elbow.x + (p_wrist.x - p_elbow.x) * (3.0 - tier_z) / 1.62 + side_g * 0.54
            add_sculpt_block(bm, (fx, tier_y, tier_z), (0.30 * sc_g, 0.58 * sc_g, 0.46 * sc_g),
                             (math.radians(-30), side_g * math.radians(16), 0), gmat, chamfer=0.15)
    # Sculpted Upper-Arm Basalt Armor Plates
    add_sculpt_block(bm, p_shldr.lerp(p_elbow, 0.52) + Vector((s * 0.42, -0.10, 0.05)), (0.34, 0.72, 0.78),
                     (math.radians(-12), s * math.radians(12), 0), M["charcoal_hi"] - 1, chamfer=0.15)

    # Bold Forged Bronze Elbow Guard + Curved Bone Elbow Spur!
    add_sculpt_block(bm, p_elbow + Vector((s * 0.20, 0.32, 0.14)), (1.00, 0.76, 0.64), (math.radians(-22), s * math.radians(14), 0), M["bronze"] - 1, chamfer=0.14)
    add_sculpt_block(bm, p_elbow + Vector((s * 0.06, -0.34, 0.18)), (0.88, 0.40, 0.46), (math.radians(24), s * math.radians(-10), 0), M["bronze_dark"] - 1, chamfer=0.14)
    add_curved_horn(bm, [p_elbow + Vector((s * 0.16, 0.34, 0.16)), p_elbow + Vector((s * 0.32, 0.90, 0.62)), p_elbow + Vector((s * 0.38, 1.30, 1.06))], [0.28, 0.16, 0.015], M["bone"] - 1, sides=4)
    add_sculpted_paw_claws(bm, p_paw, scale=1.08, yaw_deg=s * -8.0)

    obj_det = finish_bm(f"Dragon_ForelegDet_{'R' if s > 0 else 'L'}", bm, mats)
    return [obj_vox, obj_det]


def build_hindleg(side, mats):
    s = side
    p_hip  = Vector((s * 1.55, -0.45, 3.85))
    p_knee = Vector((s * 1.80, -0.35, 2.55))
    p_hock = Vector((s * 1.98,  0.88, 1.85))
    p_paw  = Vector((s * 2.02,  0.55, 0.00))

    x_lo, x_hi = (0.6, 3.5) if s > 0 else (-3.5, -0.6)
    vl = VoxelVolume(f"Dragon_HindlegVox_{'R' if s > 0 else 'L'}", (x_lo, -1.6, 0.0), (x_hi, 2.2, 4.6), VOX)

    # Athletic sculpted digitigrade hind leg (slightly leaner calf so silhouette pops like ref SIDE view!)
    d_th, _ = vl.sd_chain([tuple(p_hip), tuple(p_knee)], [0.88, 0.68])
    d_sh, _ = vl.sd_chain([tuple(p_knee), tuple(p_hock), (p_paw.x, p_paw.y, 0.65)], [0.56, 0.48, 0.62])
    d_pw    = vl.sd_ellipsoid((p_paw.x, p_paw.y + 0.06, 0.50), (0.86, 0.72, 0.50), power=3.0)
    d = smin(smin(d_th, d_sh, 0.20), d_pw, 0.16)
    lm = (d <= 0.0) & (vl.Z >= 0.0)

    # Cohesive clean dark volcanic basalt hind leg + subtle crimson lower-shin greave (NO horizontal zebra stripes!)
    crimson_m = (vl.Z > 1.05) & (vl.Z < 1.85) & (vl.Y < p_hock.y - 0.10)
    vl.paint_clean_basalt(lm, crimson_mask=crimson_m, row_axis="diag", row_step=3.8)

    # Iconic glowing molten inner knee pit & slim ankle ember seam!
    on_skin = lm & (d > -VOX * 1.25)
    inner_knee = on_skin & (np.abs(vl.Z - 2.38) < VOX * 1.00) & (vl.Y > p_knee.y + 0.06) & (vl.Y < p_knee.y + 0.50)
    vl.put(inner_knee, M["magma_glow"])
    vl.put(inner_knee & (np.abs(vl.Z - 2.38) < VOX * 0.44), M["magma_hot"])
    slim_ankle = on_skin & (np.abs(vl.Z - 0.96) < VOX * 0.60) & (vl.Y < p_paw.y + 0.08)
    vl.put(slim_ankle, M["magma_deep"])
    vl.put(slim_ankle & (np.abs(vl.X - p_paw.x) < 0.40), M["magma_glow"])

    vl.put(lm & (vl.Z >= 1.02) & (vl.Z <= 1.28), M["bronze"])
    obj_vox = vl.to_mesh_object(mats)

    bm = bmesh.new()
    # Layered 3D Sculpted Crimson & Basalt Outer Thigh Armor Plates (replaces zebra stripes with real 3D layered scales!)
    add_sculpt_block(bm, p_hip + Vector((s * 0.52, -0.05, -0.25)), (0.34, 0.96, 0.76), (math.radians(-16), s * math.radians(14), 0), M["crimson"] - 1, chamfer=0.15)
    add_sculpt_block(bm, p_hip.lerp(p_knee, 0.65) + Vector((s * 0.52, 0.08, 0.0)), (0.32, 0.84, 0.66), (math.radians(-22), s * math.radians(12), 0), M["charcoal_hi"] - 1, chamfer=0.15)
    add_sculpt_block(bm, p_knee + Vector((s * 0.10, -0.44, 0.10)), (0.72, 0.44, 0.66), (math.radians(18), 0, 0), M["bronze"] - 1, chamfer=0.14)
    add_sculpt_block(bm, p_hock + Vector((s * 0.10,  0.34, 0.12)), (0.66, 0.52, 0.56), (math.radians(-26), 0, 0), M["bronze"] - 1, chamfer=0.14)
    add_sculpted_paw_claws(bm, p_paw, scale=0.92, yaw_deg=s * -5.0)

    obj_det = finish_bm(f"Dragon_HindlegDet_{'R' if s > 0 else 'L'}", bm, mats)
    return [obj_vox, obj_det]


# ------------------------------------------------------------------
# 6. ARTICULATED SYMMETRIC MICRO-VOXEL CURLED TAIL + SCULPTED RINGS + 11-SHARD BLAZING CRYSTAL MACE
# ------------------------------------------------------------------
def build_tail_segments(mats):
    pts = [
        (0.15, 3.68, 1.12),  # 0
        (0.95, 2.88, 0.98),  # 1
        (1.82, 2.22, 0.85),  # 2
        (2.70, 1.72, 0.74),  # 3
        (3.60, 1.48, 0.65),  # 4
        (4.42, 1.48, 0.60),  # 5
        (5.08, 1.68, 0.58),  # 6
        (5.64, 1.94, 0.54),  # 7
    ]
    seg_defs = [
        ("Tail1", 0, 2, False),
        ("Tail2", 2, 5, False),
        ("Tail3", 5, 7, True),
    ]
    out_groups = []
    for tag, i0, i1, has_mace in seg_defs:
        s_pts = [(0.0, pts[i][0], pts[i][1]) for i in range(i0, i1 + 1)]
        s_rads = [pts[i][2] for i in range(i0, i1 + 1)]
        ymin = pts[i0][0] - 0.6
        ymax = pts[i1][0] + 0.8
        zmin = min(pts[i][1] - pts[i][2] for i in range(i0, i1 + 1)) - 0.4
        zmax = max(pts[i][1] + pts[i][2] for i in range(i0, i1 + 1)) + 0.6
        vt = VoxelVolume(f"Dragon_{tag}_Vox", (-1.5, ymin, zmin), (1.5, ymax, zmax), VOX, sym_grid_x=True)

        d, _ = vt.sd_chain(s_pts, s_rads)
        tm = d <= 0.0
        # Clean cohesive basalt armored tail core (crimson armor plates sculpted cleanly in 3D below!)
        vt.paint_clean_basalt(tm, crimson_mask=None, row_axis="y", row_step=4.2)

        # Stepped warm glowing amber belly scutes along the bottom of the tail!
        zc_arr = np.interp(vt.Y, [p[1] for p in s_pts], [p[2] for p in s_pts])
        rc_arr = np.interp(vt.Y, [p[1] for p in s_pts], s_rads)
        belly = tm & (vt.Z < zc_arr - rc_arr * 0.56) & (vt.AX < rc_arr * 0.68)
        vt.put(belly & (np.floor(vt.Y / (VOX * 3.0)) % 2 == 0), M["belly_amber"])
        vt.put(belly & (np.floor(vt.Y / (VOX * 3.0)) % 2 == 1), M["charcoal_dark"])
        obj_vox = vt.to_mesh_object(mats)

        bm = bmesh.new()
        for i in range(i0, i1):
            p0 = Vector((0, pts[i][0], pts[i][1]))
            p1 = Vector((0, pts[i + 1][0], pts[i + 1][1]))
            pm = p0.lerp(p1, 0.5)
            rm = (pts[i][2] + pts[i + 1][2]) * 0.5
            tang = (p1 - p0).normalized()
            seg_l = (p1 - p0).length

            # Crisp Forged Bronze Rune Vertebra Block aligned cleanly along the tail's outward dorsal normal (gleams in BACK & TOP!)
            right_t, up_t, fwd_t = _frame_from_dir(tang, Vector((0, 0, 1)))
            add_bronze_buckle(bm, pm + up_t * (rm * 1.06), tang, up_t, (rm * 0.76, seg_l * 0.58, 0.38))

            # Layered 3D Sculpted Crimson Side Armor Scales + Sweeping Curved Bone Dorsal Spines!
            rot_t = Matrix((right_t, fwd_t, up_t)).transposed().to_4x4().to_euler("XYZ")
            for sx in (-1, 1):
                # Sculpted angled crimson flank scale on each tail segment!
                add_sculpt_block(bm, pm + Vector((sx * rm * 0.86, 0.0, rm * 0.05)), (0.24, seg_l * 0.68, rm * 0.78),
                                 rot_t, M["crimson"] - 1 if (i % 2 == 0) else M["crimson_dark"] - 1, chamfer=0.14)
                sp0 = pm + Vector((sx * rm * 0.64, -0.06, rm * 0.54))
                sp1 = sp0 + Vector((sx * 0.36, 0.42, 0.46))
                sp2 = sp0 + Vector((sx * 0.50, 0.86, 0.68))
                sc_r = rm / 0.85
                add_curved_horn(bm, [sp0, sp1, sp2], [0.18 * sc_r, 0.11 * sc_r, 0.015], M["bone"] - 1, sides=4)

        if has_mace:
            pb = Vector((0, pts[6][0], pts[6][1]))
            pt = Vector((0, pts[7][0], pts[7][1]))
            md = (pt - pb).normalized()
            mp = math.atan2(md.z, md.y)

            for rt, rd, sl in ((0.02, 0.56, 1.24), (0.58, 0.64, 1.05)):
                rc = pb.lerp(pt, rt)
                for ka in (0, 60, 120, 180, 240, 300):
                    a = math.radians(ka)
                    ov = Vector((math.sin(a), 0.0, math.cos(a)))
                    add_curved_horn(bm, [rc + ov * (rd * 0.55), rc + ov * (rd * 1.15) + md * (sl * 0.35), rc + ov * (rd * 1.54) + md * (sl * 1.00)],
                                    [0.21, 0.125, 0.015], M["bone"] - 1, sides=4)

            mc = pt + md * 0.46
            add_gem(bm, mc, 0.66, 1.26, 0.70, (mp, 0, 0), M["magma_deep"] - 1)
            add_gem(bm, mc + md * 0.30, 0.46, 1.20, 0.48, (mp, 0, 0), M["magma_glow"] - 1)
            add_gem(bm, mc + md * 0.56, 0.25, 0.90, 0.27, (mp, 0, 0), M["magma_hot"] - 1)
            for dx, dz, tx, tz, mi in (
                (0, 0.46, 0.44, 0, M["magma_hot"] - 1), (0, -0.46, -0.44, 0, M["magma_glow"] - 1),
                (0.44, 0, 0, -0.44, M["magma_glow"] - 1), (-0.44, 0, 0, 0.44, M["magma_glow"] - 1),
                (0.32, 0.32, 0.28, -0.28, M["magma_deep"] - 1), (-0.32, 0.32, 0.28, 0.28, M["magma_deep"] - 1),
                (0.32, -0.32, -0.28, -0.28, M["magma_deep"] - 1), (-0.32, -0.32, -0.28, 0.28, M["magma_deep"] - 1),
            ):
                add_gem(bm, mc + Vector((dx, 0, dz)), 0.24, 0.72, 0.26, (mp + tx, 0, tz), mi)

        obj_det = finish_bm(f"Dragon_{tag}_Detail", bm, mats)
        out_groups.append([obj_vox, obj_det])
    return out_groups


def build_r6_scale_dummy(mats):
    bm = bmesh.new()
    s = 1.22
    cx, cy = 0.85, -6.15
    mi = M["scale_dummy"] - 1
    add_sculpt_block(bm, (cx - 0.11 * s, cy, 0.20 * s), (0.18 * s, 0.18 * s, 0.40 * s), (0, 0, 0), mi, chamfer=0.04)
    add_sculpt_block(bm, (cx + 0.11 * s, cy, 0.20 * s), (0.18 * s, 0.18 * s, 0.40 * s), (0, 0, 0), mi, chamfer=0.04)
    add_sculpt_block(bm, (cx,            cy, 0.60 * s), (0.40 * s, 0.20 * s, 0.40 * s), (0, 0, 0), mi, chamfer=0.04)
    add_sculpt_block(bm, (cx - 0.29 * s, cy, 0.60 * s), (0.16 * s, 0.18 * s, 0.40 * s), (0, 0, 0), mi, chamfer=0.04)
    add_sculpt_block(bm, (cx + 0.29 * s, cy, 0.60 * s), (0.16 * s, 0.18 * s, 0.40 * s), (0, 0, 0), mi, chamfer=0.04)
    add_sculpt_block(bm, (cx,            cy, 0.91 * s), (0.22 * s, 0.22 * s, 0.22 * s), (0, 0, 0), mi, chamfer=0.10)
    return finish_bm("Preview_R6_ScaleDummy", bm, mats)


# ------------------------------------------------------------------
# 7. RIGGING & BREATHING IDLE ANIMATION
# ------------------------------------------------------------------
def rig_dragon(bone_groups):
    arm_data = bpy.data.armatures.new("MagmaDragonBoss_V3_Rig")
    arm_obj = bpy.data.objects.new("MagmaDragonBoss_V3_Rig", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    def add_bone(bname, parent_name, h, t):
        b = arm_data.edit_bones.new(bname)
        b.head = Vector(h); b.tail = Vector(t)
        if parent_name:
            b.parent = arm_data.edit_bones[parent_name]

    add_bone("root",      None,     (0,  0.00, 0.00), (0,  0.00, 1.50))
    add_bone("torso",     "root",   (0, -1.80, 4.05), (0, -4.15, 4.05))
    add_bone("neck",      "torso",  (0, -4.18, 4.92), (0, -4.25, 7.28))
    add_bone("head",      "neck",   (0, -4.25, 7.28), (0, -6.22, 7.10))
    add_bone("jaw",       "head",   (0, -4.35, 6.62), (0, -5.88, 6.48))
    add_bone("wing_L",    "torso",  (-0.95, -2.10, 5.25), (-5.20, 2.50, 8.20))
    add_bone("wing_R",    "torso",  ( 0.95, -2.10, 5.25), ( 5.20, 2.50, 8.20))
    add_bone("foreleg_L", "torso",  (-1.88, -2.95, 4.45), (-2.75, -4.65, 0.10))
    add_bone("foreleg_R", "torso",  ( 1.88, -2.95, 4.45), ( 2.75, -4.65, 0.10))
    add_bone("hindleg_L", "torso",  (-1.55, -0.45, 3.85), (-2.02,  0.55, 0.10))
    add_bone("hindleg_R", "torso",  ( 1.55, -0.45, 3.85), ( 2.02,  0.55, 0.10))
    add_bone("tail_1",    "torso",  (0, 0.15, 3.68), (0, 1.82, 2.22))
    add_bone("tail_2",    "tail_1", (0, 1.82, 2.22), (0, 4.42, 1.48))
    add_bone("tail_3",    "tail_2", (0, 4.42, 1.48), (0, 6.20, 2.05))

    bpy.ops.object.mode_set(mode="OBJECT")

    all_meshes = []
    for objs, bname in bone_groups:
        for obj in objs:
            bpy.ops.object.select_all(action="DESELECT")
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            vg = obj.vertex_groups.new(name=bname)
            vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
            obj.parent = arm_obj
            mod = obj.modifiers.new(name="Armature", type="ARMATURE")
            mod.object = arm_obj
            all_meshes.append(obj)
    return arm_obj, all_meshes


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
        pb.location = (0, 0, 0); pb.rotation_euler = (0, 0, 0)
        pb.keyframe_insert("location", frame=0); pb.keyframe_insert("rotation_euler", frame=0)

    TAU = 2.0 * math.pi
    for f in range(1, n_frames + 2):
        scene.frame_set(f)
        ph = TAU * ((f - 1) / float(n_frames))
        heave = math.sin(ph) * 0.16

        pb_torso = arm_obj.pose.bones["torso"]
        pb_torso.location = (0, 0, heave)
        pb_torso.rotation_euler = (math.radians(math.sin(ph) * 2.2), 0, 0)
        pb_torso.keyframe_insert("location", frame=f); pb_torso.keyframe_insert("rotation_euler", frame=f)

        for lname in ("foreleg_L", "foreleg_R", "hindleg_L", "hindleg_R"):
            pbl = arm_obj.pose.bones[lname]
            pbl.location = (0, 0, -heave * 0.94)
            pbl.rotation_euler = (math.radians(-math.sin(ph) * 1.8), 0, 0)
            pbl.keyframe_insert("location", frame=f); pbl.keyframe_insert("rotation_euler", frame=f)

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
            pb.rotation_euler = (math.radians(math.sin(ph - 0.4) * 5.0), math.radians(sgn * math.sin(ph - 0.2) * 8.5), math.radians(sgn * math.cos(ph) * 4.0))
            pb.keyframe_insert("rotation_euler", frame=f)

        for tname, lag, amp_z, amp_x in (("tail_1", 0.3, 6.5, 3.0), ("tail_2", 0.8, 11.0, 4.5), ("tail_3", 1.3, 15.0, 6.0)):
            pb = arm_obj.pose.bones[tname]
            pb.rotation_euler = (math.radians(math.sin(ph - lag) * amp_x), 0, math.radians(math.cos(ph - lag) * amp_z))
            pb.keyframe_insert("rotation_euler", frame=f)

    bpy.ops.object.mode_set(mode="OBJECT")


# ------------------------------------------------------------------
# 8. CRISP VIDEO-STYLE 4-SUN STUDIO LIGHTING & RENDERER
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
    scene.view_settings.exposure = 0.22

    world = bpy.data.worlds.new("World")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = srgb("#131317")
    bg.inputs[1].default_value = 0.72

    def add_sun(name, energy, rot_deg, color):
        ld = bpy.data.lights.new(name=name, type="SUN")
        ld.energy = energy; ld.color = color; ld.angle = math.radians(22.0)
        lo = bpy.data.objects.new(name=name, object_data=ld)
        bpy.context.collection.objects.link(lo)
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        return lo

    add_sun("KeySun",    2.35, (44, -18,  38), (1.00, 0.97, 0.93))
    add_sun("FrontFill", 1.45, (66,   8, -18), (0.98, 0.96, 0.96))
    add_sun("BackRim",   1.35, (48,  14, 162), (1.00, 0.90, 0.80))
    add_sun("SideFill",  0.90, (52,  24, -95), (0.94, 0.96, 1.00))

    for lname, loc, en in (("HeartBounce", (0.0, -5.85, 3.96), 75.0), ("MaceBounce", (0.0, 6.80, 2.20), 60.0)):
        ld = bpy.data.lights.new(name=lname, type="POINT")
        ld.energy = en; ld.color = (1.0, 0.44, 0.06); ld.shadow_soft_size = 0.85
        lo = bpy.data.objects.new(name=lname, object_data=ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 60.0
    cam_obj = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj


def point_camera(cam_obj, pos, target, lens=60.0, roll_deg=0.0):
    cam_obj.data.lens = lens
    cam_obj.location = Vector(pos)
    q = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y")
    if abs(roll_deg) > 1e-3:
        q = q @ Euler((0, 0, math.radians(roll_deg)), "XYZ").to_quaternion()
    cam_obj.rotation_euler = q.to_euler()


def main():
    render_idle = ("idle" in sys.argv)
    reset_scene()
    mats = make_materials()

    g_torso = build_torso(mats)
    g_neck  = build_neck(mats)
    g_head, g_jaw = build_head_and_jaw(mats)
    g_wl = build_wing(-1, mats)
    g_wr = build_wing( 1, mats)
    g_fl = build_foreleg(-1, mats)
    g_fr = build_foreleg( 1, mats)
    g_hl = build_hindleg(-1, mats)
    g_hr = build_hindleg( 1, mats)
    g_tails = build_tail_segments(mats)

    bone_groups = [
        (g_torso,    "torso"),
        (g_neck,     "neck"),
        (g_head,     "head"),
        (g_jaw,      "jaw"),
        (g_wl,       "wing_L"),
        (g_wr,       "wing_R"),
        (g_fl,       "foreleg_L"),
        (g_fr,       "foreleg_R"),
        (g_hl,       "hindleg_L"),
        (g_hr,       "hindleg_R"),
        (g_tails[0], "tail_1"),
        (g_tails[1], "tail_2"),
        (g_tails[2], "tail_3"),
    ]
    arm_obj, all_meshes = rig_dragon(bone_groups)
    animate_boss_idle(arm_obj, n_frames=60)

    dummy_obj = build_r6_scale_dummy(mats)
    cam = setup_studio(res=680)

    bpy.context.scene.frame_set(0)
    views = [
        ("view_front",      (  0.0, -28.5,  5.05), (0.0,  0.0,  5.05), 68.0, False, 0.0),
        ("view_left_side",  ( 28.5,   0.0,  5.05), (0.0,  0.0,  5.05), 68.0, False, 0.0),
        ("view_back",       (  0.0,  28.5,  5.05), (0.0,  0.0,  5.05), 68.0, False, 0.0),
        ("view_right_side", (-28.5,   0.0,  5.05), (0.0,  0.0,  5.05), 68.0, False, 0.0),
        ("view_top",        (  0.0,   0.0, 32.00), (0.0,  0.0,  3.50), 66.0, False, 180.0),
        ("view_hero_34",    ( 19.6, -20.8,  5.80), (0.2,  0.15, 4.70), 53.0, True,  0.0),
    ]
    for vname, cpos, ctgt, lens, show_d, roll in views:
        dummy_obj.hide_render = not show_d
        point_camera(cam, cpos, ctgt, lens=lens, roll_deg=roll)
        bpy.context.scene.render.filepath = os.path.join(REN_DIR, f"{vname}.png")
        bpy.ops.render.render(write_still=True)

    dummy_obj.hide_render = True
    point_camera(cam, (7.5, -13.5, 6.20), (0.0, -4.5, 5.55), lens=65.0)
    bpy.context.scene.render.filepath = os.path.join(REN_DIR, "closeup_head_chest.png")
    bpy.ops.render.render(write_still=True)

    if render_idle:
        dummy_obj.hide_render = False
        bpy.context.scene.frame_set(0)
        bpy.context.scene.render.resolution_x = 1024
        bpy.context.scene.render.resolution_y = 1024
        point_camera(cam, (20.4, -21.6, 5.85), (0.2, 0.15, 4.75), lens=50.0)
        bpy.context.scene.render.filepath = os.path.join(OUT_DIR, "MagmaDragon_V3_Hero_HD.png")
        bpy.ops.render.render(write_still=True)

        bpy.context.scene.render.resolution_x = 560
        bpy.context.scene.render.resolution_y = 560
        for f in range(1, 61):
            bpy.context.scene.frame_set(f)
            bpy.context.scene.render.filepath = os.path.join(ANIM_DIR, f"idle_{f:03d}.png")
            bpy.ops.render.render(write_still=True)

    dummy_obj.hide_render = False
    point_camera(cam, (19.6, -20.8, 5.80), (0.2, 0.15, 4.70), lens=53.0)
    bpy.context.scene.frame_set(0)

    total_tris = sum(sum(max(1, len(p.vertices) - 2) for p in o.data.polygons) for o in all_meshes)
    print(f"MagmaDragonBoss V3 Iter3 complete! Meshes={len(all_meshes)}, Total Tris={total_tris}")
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "MagmaDragonBoss_V3.blend"))


if __name__ == "__main__":
    main()
