"""
1:1 Procedural Hybrid-Voxel Pink & White Flower Fish in Blender 5.2 — Iteration 3
Surgical micro-polish from Iter 2 side-by-side critique:
  1. Tail fin rebuilt with 3D stepped mid-rib relief, rounder/plumper lobes, creamy-white mid-upper edge
     stepping into chunky rounded Hot Pink upper & lower tip caps (exact match to REF 0.50s & 0.75s!).
  2. Pectoral fins stretched straight horizontal at 0.00s (both wings clearly visible!), lifted/swept
     back at 0.25s, wide fwd-out at 0.50s, and steeply dipped at 0.75s!
  3. Slightly longer chunky torso (y=0..24) so all 4 pink/white body stripes breathe cleanly like REF 0.50s!
  4. Taller fuller striped dorsal fin with bold high Hot Pink central triangle, crisp white leading steps,
     vertical white undercut notch, and lush rounded rear Hot Pink hump!
  5. Eye moved slightly forward toward mouth with sleek thinner dark winged eyeliner & super-crisp white glint!
  6. Barbels sweep gently outward-down-back along the white lower cheek before crisp vertical Hot Pink drop!
  7. Matte-velvet daffodil forehead flower + brightened warm +X cheek lighting calibrated 1:1 to REF!
"""
import os
import sys
import math
import bmesh
import bpy
from mathutils import Vector

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\pink_fish"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.join(OUT_DIR, "renders"), exist_ok=True)
os.makedirs(os.path.join(OUT_DIR, "anim_60fps"), exist_ok=True)

VOX = 0.10


def srgb(hex_str):
    h = hex_str.lstrip("#")
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    def to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (to_lin(r), to_lin(g), to_lin(b), 1.0)


PALETTE = {
    "white":       srgb("#EBDCD7"),  # Luminous warm blush-cream white (matches REF #D5C5C1 / #E1D1CE!)
    "white_hi":    srgb("#F5E7E2"),  # Bright sunlit warm creamy white
    "white_sh":    srgb("#D8C7C2"),  # Soft blush-cream shaded underside
    "pink":        srgb("#DE4B7B"),  # Signature Raspberry Hot Pink (matches REF #CA4C74 / #D35780!)
    "pink_hi":     srgb("#EA5B8A"),  # Bright sunlit raspberry pink
    "pink_dark":   srgb("#AE2F57"),  # Shaded deep pink belly/underside
    "mouth_inner": srgb("#781A3B"),  # Deep hollow berry interior of kissing mouth
    "flower_gold": srgb("#EEB628"),  # Warm matte daffodil yellow-gold flower
    "flower_core": srgb("#D79DF0"),  # Delicate pastel lilac-pink center
    "eye_pink":    srgb("#DF4577"),  # Vivid hot-pink kawaii eye border
    "eye_black":   srgb("#1E171B"),  # Glossy deep dark-plum charcoal pupil
    "eye_lash":    srgb("#281B1D"),  # Dark espresso sleek upper eyelash
    "eye_glint":   srgb("#FFFFFF"),  # Pure crisp white square eye glint
}


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_materials():
    mats = {}
    for name, rgba in PALETTE.items():
        m = bpy.data.materials.new(name=f"Mat_{name}")
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = rgba
        if name == "eye_glint":
            bsdf.inputs["Roughness"].default_value = 0.12
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = (1.0, 1.0, 1.0, 1.0)
                bsdf.inputs["Emission Strength"].default_value = 0.22
        elif name == "eye_black":
            bsdf.inputs["Roughness"].default_value = 0.16
        elif name in ("flower_gold", "flower_core"):
            bsdf.inputs["Roughness"].default_value = 0.54
        else:
            bsdf.inputs["Roughness"].default_value = 0.64
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.16 if name.startswith("flower") else 0.20
        mats[name] = m
    return mats


class VoxelChunk:
    def __init__(self, name, vox_size=VOX):
        self.name = name
        self.vox_size = vox_size
        self.cells = {}

    def set(self, ix, iy, iz, col):
        self.cells[(int(ix), int(iy), int(iz))] = col

    def unset(self, ix, iy, iz):
        self.cells.pop((int(ix), int(iy), int(iz)), None)

    def has(self, ix, iy, iz):
        return (int(ix), int(iy), int(iz)) in self.cells

    def to_mesh_object(self, mats, pivot_vox=(0.0, 0.0, 0.0)):
        mesh = bpy.data.meshes.new(self.name)
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)

        used_cols = sorted(set(self.cells.values()))
        col_to_idx = {}
        for idx, ck in enumerate(used_cols):
            obj.data.materials.append(mats[ck])
            col_to_idx[ck] = idx

        bm = bmesh.new()
        s = self.vox_size
        px, py, pz = pivot_vox
        cells = self.cells

        DIRS = [
            ((1, 0, 0),  [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]),
            ((-1, 0, 0), [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)]),
            ((0, 1, 0),  [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)]),
            ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
            ((0, 0, 1),  [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]),
            ((0, 0, -1), [(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)]),
        ]

        vert_cache = {}
        def get_v(gx, gy, gz):
            key = (gx, gy, gz)
            v = vert_cache.get(key)
            if v is None:
                v = bm.verts.new(((gx - px) * s, (gy - py) * s, (gz - pz) * s))
                vert_cache[key] = v
            return v

        for (ix, iy, iz), ck in cells.items():
            mat_i = col_to_idx[ck]
            for (dx, dy, dz), corners in DIRS:
                if (ix + dx, iy + dy, iz + dz) not in cells:
                    vs = [get_v(ix + cx, iy + cy, iz + cz) for (cx, cy, cz) in corners]
                    try:
                        f = bm.faces.new(vs)
                        f.material_index = mat_i
                        f.smooth = False
                    except ValueError:
                        pass

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        obj.location = (px * s, py * s, pz * s)
        return obj


def body_radii(y):
    """Boxy chunky chibi silhouette (y = 0..24) so all 4 stripes breathe cleanly like REF 0.50s!"""
    if y < 0.0 or y > 24.5:
        return (0.0, 0.0, 0.0)
    if y < 2.5:
        t = y / 2.5
        rx = 5.1 + 0.85 * (t ** 0.75)
        rz_top = 4.6 + 1.45 * (t ** 0.75)
        rz_bot = 4.2 + 0.70 * (t ** 0.75)
    elif y < 12.5:
        t = (y - 2.5) / 10.0
        bump = math.sin(t * math.pi * 0.85)
        rx = 5.95 + 0.35 * bump
        rz_top = 6.05 + 0.35 * bump
        rz_bot = 4.90 + 0.25 * bump
    elif y < 18.5:
        t = (y - 12.5) / 6.0
        rx = 6.05 * (1.0 - 0.50 * (t ** 1.15))
        rz_top = 6.15 * (1.0 - 0.42 * (t ** 1.10))
        rz_bot = 4.95 * (1.0 - 0.46 * (t ** 1.10))
    else:
        t = (y - 18.5) / 6.0
        rx = 3.05 * (1.0 - 0.22 * t)
        rz_top = 3.55 * (1.0 - 0.14 * t)
        rz_bot = 2.70 * (1.0 - 0.16 * t)
    return (rx, rz_top, rz_bot)


def stripe_color(ix, iy, iz, rx, rz_top, rz_bot):
    """Exact REF alternating Creamy White & Raspberry Hot Pink stepped stripes (y=0..24)!"""
    cz = iz + 0.5
    col = "white_sh" if cz <= -rz_bot + 1.0 else ("white_hi" if cz >= rz_top - 1.4 else "white")

    # 1. STRIPE 1 (Hot Pink): top y=6..8, steps cleanly down behind cheek y=7..9 to pectoral fin & belly!
    if cz >= 3.2 and 6 <= iy <= 8:
        col = "pink_hi"
    elif -3.2 <= cz < 3.2 and 7 <= iy <= 9:
        col = "pink"
    elif cz < -3.2 and 7 <= iy <= 9:
        col = "pink_dark"

    # 2. WHITE BAND 1: y=9..11 (top) / y=10..11 (side) -> crisp 2-voxel creamy white band!

    # 3. STRIPE 2 (Hot Pink stepped saddle): top y=12..14, drops down upper-mid flank y=13..15 (cz >= -0.6)
    # leaving a creamy white L-step right underneath it!
    if cz >= 2.8 and 12 <= iy <= 14:
        col = "pink_hi"
    elif -0.6 <= cz < 2.8 and 13 <= iy <= 15:
        col = "pink"

    # 4. WHITE BAND 2: upper rear y=15..18 stays creamy white!
    # Lower rear belly turns Hot Pink (y=15..19, cz <= -0.8) flowing smoothly into ventral fin!
    if 15 <= iy <= 19 and cz <= -0.8:
        col = "pink" if cz >= -2.4 else "pink_dark"

    # 5. PEDUNCLE BANDING (y=19..24): bold Hot Pink waist ring with crisp small white cheek step at y=19..20!
    if 19 <= iy <= 24:
        if iy in (19, 20) and -1.2 <= cz <= 1.6:
            col = "white"
        else:
            col = "pink_hi" if cz >= 1.8 else ("pink_dark" if cz <= -1.8 else "pink")

    return col


def fill_body_segment(chunk, y_start, y_end, add_head_details=False, inner_trim_y=None):
    trim_set = set(inner_trim_y) if inner_trim_y else set()
    for iy in range(int(y_start), int(y_end) + 1):
        rx, rz_top, rz_bot = body_radii(iy)
        if rx <= 0.1:
            continue
        shrink = 0.85 if iy in trim_set else 0.0
        eff_rx = max(1.0, rx - shrink)
        eff_rzt = max(1.0, rz_top - shrink)
        eff_rzb = max(1.0, rz_bot - shrink)

        for ix in range(-8, 8):
            cx = ix + 0.5
            for iz in range(-7, 8):
                cz = iz + 0.5
                rz = eff_rzt if cz >= 0 else eff_rzb
                nx = abs(cx) / eff_rx
                nz = abs(cz) / rz
                d = (nx ** 4.2 + nz ** 4.2) ** (1.0 / 4.2)
                if d <= 1.0:
                    col = stripe_color(ix, iy, iz, rx, rz_top, rz_bot)
                    chunk.set(ix, iy, iz, col)

    if add_head_details:
        # Clean white stepped collar directly around kissing mouth
        for ix in range(-3, 3):
            for iz in range(-3, 1):
                if abs(ix + 0.5) > 2.2 and (iz == -3 or iz == 0):
                    continue
                chunk.set(ix, -1, iz, "white")

        # Chunky flat-faced protruding Hot Pink octagonal kissing lips (y=-2..-1) with deep hollow center!
        for iy_m in (-2, -1):
            for ix in (-2, -1, 0, 1):
                for iz in (-3, -2, -1, 0):
                    is_corner = (ix in (-2, 1)) and (iz in (-3, 0))
                    is_hole = (ix in (-1, 0)) and (iz in (-2, -1))
                    if is_corner:
                        continue
                    if is_hole:
                        chunk.unset(ix, iy_m, iz)
                    else:
                        col_m = "pink_hi" if (iy_m == -2 and iz >= -1) else "pink"
                        chunk.set(ix, iy_m, iz, col_m)
        for ix in (-1, 0):
            for iz in (-2, -1):
                chunk.set(ix, 0, iz, "mouth_inner")
                chunk.unset(ix, -1, iz)
                chunk.unset(ix, -2, iz)

        # Clean flat white cheek walls (ix=-6 and ix=5) at eye zone!
        for sx_ix in (-6, 5):
            for iy in range(1, 6):
                for iz in range(-2, 3):
                    chunk.set(sx_ix, iy, iz, "white")


def add_dorsal_fin(chunk):
    """Fuller, slightly taller striped stepped dorsal sail matching REF 0.00s..0.75s:
    - Crisp 1.5-vox creamy-white stepped front slope climbing to flat 2-vox white peak (y=7..8, z=11)
    - BOLD tall Hot Pink inner triangle (y=6..8) rising cleanly out of Stripe 1!
    - Crisp 1-voxel vertical creamy-white stripe + iconic undercut notch behind peak (y=9, z=9)
    - Lush rounded Hot Pink rear hump (y=10..14, z=9..10) flowing directly into Stripe 2!
    """
    profile = [
        (4,  7),
        (5,  8),
        (6,  9),
        (7, 10),
        (8, 11),
        (9, 11),   # Chunky 2-voxel creamy white peak!
        (10, 9),   # Iconic undercut notch right behind peak!
        (11, 10),  # Lush rounded rear Hot Pink hump!
        (12, 10),
        (13, 9),
        (14, 8),
        (15, 7),
    ]
    for iy, z_max in profile:
        _, rz_top, _ = body_radii(iy)
        z_base = int(rz_top) - 1
        for iz in range(z_base, z_max + 1):
            xs = (-2, -1, 0, 1) if iz <= z_base + 1 else (-1, 0)
            # Crisp 1-2 voxel white leading steps, tall bold pink central triangle, white notch stripe, bold pink rear hump!
            if iy <= 5:
                col = "white_hi"
            elif iy == 6:
                col = "white_hi" if iz >= z_max - 1 else "pink_hi"
            elif iy == 7:
                col = "white_hi" if iz >= z_max - 1 else "pink_hi"
            elif iy == 8:
                col = "white_hi" if iz >= z_max - 1 else "pink_hi"
            elif iy == 9:
                col = "white_hi" if iz >= z_max - 2 else ("pink_hi" if iz <= z_base + 2 else "white_hi")
            elif iy == 10:
                col = "white_hi"
            else:
                col = "pink_hi" if iz >= z_max - 2 else "pink"
            for ix in xs:
                chunk.set(ix, iy, iz, col)


def build_kawaii_eye(name, side, mats):
    """BIG, SUPER-CRISP 6x6 Pixel-Art Kawaii Eye with SLEEK Thin Winged Eyelash & Bright White Glint!"""
    es = VOX * 0.55
    ch = VoxelChunk(name, es)

    # iy = 0..5 (front -> back), iz = 0..4 (eye body), thin lash bar on row 5!
    grid = {
        4: {0: "eye_pink", 1: "eye_black", 2: "eye_black", 3: "eye_black", 4: "eye_glint", 5: "eye_pink"},
        3: {0: "eye_pink", 1: "eye_black", 2: "eye_black", 3: "eye_black", 4: "eye_black", 5: "eye_pink"},
        2: {0: "eye_pink", 1: "eye_black", 2: "eye_black", 3: "eye_black", 4: "eye_black", 5: "eye_pink"},
        1: {0: "eye_pink", 1: "eye_pink",  2: "eye_black", 3: "eye_black", 4: "eye_pink",  5: "eye_pink"},
        0: {1: "eye_pink", 2: "eye_pink",  3: "eye_pink",  4: "eye_pink"},
    }
    for iz, row in grid.items():
        for iy, c in row.items():
            ch.set(0, iy, iz, c)
            ch.set(-side * 1, iy, iz, c)

    # Sleek thin upper dark eyeliner + cute rear wing flick & tiny front lash tick (built on row 5, slightly thinner!)
    for iy in range(0, 6):
        ch.set(0, iy, 5, "eye_lash")
        ch.set(-side * 1, iy, 5, "eye_lash")
    ch.set(0, 6, 4, "eye_lash")
    ch.set(-side * 1, 6, 4, "eye_lash")
    ch.set(0, 1, 6, "eye_lash")

    obj = ch.to_mesh_object(mats, pivot_vox=(0.5, 3.0, 2.8))
    # Slightly flatten the top lash vertices (z > 2.2 * es) so eyeliner reads sleek & delicate, NOT thick!
    for v in obj.data.vertices:
        if v.co.z > (5.2 - 2.8) * es:
            v.co.z = (5.0 - 2.8) * es + (v.co.z - (5.0 - 2.8) * es) * 0.55

    # Closer to mouth & gently angled forward toward 3/4 viewer!
    obj.location = (side * 5.96 * VOX, 2.35 * VOX, 0.35 * VOX)
    obj.rotation_euler = (0.0, 0.0, side * math.radians(-9.0))
    return obj


def build_forehead_flower(mats):
    """Lush 8-petal Soft-Matte Golden Forehead Flower with Delicate Pastel Lilac Center!
    Bottom-center teardrop petal proudly reaches down toward snout, sitting FLUSH on forehead!
    """
    mesh = bpy.data.meshes.new("PinkFish_Flower")
    obj = bpy.data.objects.new("PinkFish_Flower", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mats["flower_gold"])  # 0
    obj.data.materials.append(mats["flower_core"])  # 1

    bm = bmesh.new()

    petals = [
        (   0.0, 0.44, 0.132, 0.072, 0.020),  # Hero slightly longer teardrop bottom-center petal!
        ( -46.0, 0.32, 0.128, 0.068, 0.010),
        (  46.0, 0.32, 0.128, 0.068, 0.010),
        ( -94.0, 0.32, 0.132, 0.068, 0.005),
        (  94.0, 0.32, 0.132, 0.068, 0.005),
        (-144.0, 0.31, 0.136, 0.066, 0.000),
        ( 144.0, 0.31, 0.136, 0.066, 0.000),
        ( 180.0, 0.29, 0.136, 0.064, 0.000),
    ]

    for ang_deg, plen, pw, pth, z_off in petals:
        ang = math.radians(ang_deg)
        ux, uy = math.sin(ang), -math.cos(ang)
        vx, vy = math.cos(ang), math.sin(ang)

        def pt(u, v, z):
            return Vector((u * ux + v * vx, u * uy + v * vy, z + z_off))

        c0   = bm.verts.new(pt(0.02, 0.0, pth * 0.70))
        c0b  = bm.verts.new(pt(0.02, 0.0, -0.02))
        s1l  = bm.verts.new(pt(plen * 0.32, -pw * 0.88, pth * 0.30))
        s1r  = bm.verts.new(pt(plen * 0.32,  pw * 0.88, pth * 0.30))
        s2l  = bm.verts.new(pt(plen * 0.68, -pw * 0.92, pth * 0.25))
        s2r  = bm.verts.new(pt(plen * 0.68,  pw * 0.92, pth * 0.25))
        r1t  = bm.verts.new(pt(plen * 0.42, 0.0, pth * 1.05))
        r2t  = bm.verts.new(pt(plen * 0.72, 0.0, pth * 0.85))
        midb = bm.verts.new(pt(plen * 0.50, 0.0, -0.03))
        tip  = bm.verts.new(pt(plen, 0.0, pth * 0.18))

        faces_v = [
            (c0, s1l, r1t), (c0, r1t, s1r),
            (r1t, s1l, s2l, r2t), (r1t, r2t, s2r, s1r),
            (r2t, s2l, tip), (r2t, tip, s2r),
            (c0b, midb, s1l), (c0b, s1r, midb),
            (midb, s2l, s1l), (midb, s1r, s2r),
            (midb, tip, s2l), (midb, s2r, tip),
        ]
        for fvs in faces_v:
            try:
                f = bm.faces.new(fvs)
                f.material_index = 0
                f.smooth = True
            except ValueError:
                pass

    ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.064)
    for v in ret["verts"]:
        v.co.x *= 0.85
        v.co.y *= 1.15
        v.co.z = v.co.z * 0.45 + 0.068
    for f in bm.faces:
        if all(v in ret["verts"] for v in f.verts):
            f.material_index = 1
            f.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj.location = (0.0, 0.68 * VOX, 4.48 * VOX)
    obj.rotation_euler = (math.radians(52.0), 0.0, 0.0)
    return obj


def build_two_tone_barbel(name, side, mats):
    """Chunkier two-tone barbels sweeping gently OUT-DOWN-BACK along the white lower cheek,
    then dropping crisply straight down in vivid Hot Pink! Exact match to REF 0.00s..0.75s!
    """
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mats["white_hi"])  # 0 (upper creamy white arch)
    obj.data.materials.append(mats["pink_hi"])   # 1 (lower hot pink vertical tip)

    pts = [
        (0.00,  0.04,  0.00, 0.056, 0.044),  # Root beside mouth
        (0.09, -0.02, -0.05, 0.054, 0.042),  # Sweeps smoothly out
        (0.18,  0.03, -0.15, 0.052, 0.040),  # Sweeps gently BACK along white lower cheek!
        (0.25,  0.09, -0.27, 0.050, 0.039),  # Hugs right across lower cheek corner
        (0.28,  0.13, -0.35, 0.048, 0.038),  # Sharp clean white -> pink transition at chin edge!
        (0.29,  0.14, -0.46, 0.046, 0.036),  # Vertical chunky hot-pink drop
        (0.28,  0.13, -0.56, 0.042, 0.034),  # Crisp chunky pink tip!
    ]
    pink_start_seg = 4

    bm = bmesh.new()
    rings = []
    world_pts = [Vector((side * x, y, z)) for (x, y, z, _, _) in pts]

    for i, (x, y, z, hw, ht) in enumerate(pts):
        p = world_pts[i]
        if i == 0:
            tang = (world_pts[1] - world_pts[0]).normalized()
        elif i == len(pts) - 1:
            tang = (world_pts[-1] - world_pts[-2]).normalized()
        else:
            tang = (world_pts[i + 1] - world_pts[i - 1]).normalized()
        ref = Vector((0.0, 1.0, 0.0))
        if abs(tang.dot(ref)) > 0.9:
            ref = Vector((1.0, 0.0, 0.0))
        n1 = tang.cross(ref).normalized()
        n2 = tang.cross(n1).normalized()

        ring = []
        for k in range(6):
            a = k * math.pi / 3.0
            offset = n1 * (math.cos(a) * hw) + n2 * (math.sin(a) * ht)
            ring.append(bm.verts.new(p + offset))
        rings.append(ring)

    for i in range(len(rings) - 1):
        mat_i = 1 if i >= pink_start_seg else 0
        r0, r1 = rings[i], rings[i + 1]
        for k in range(6):
            kn = (k + 1) % 6
            f = bm.faces.new([r0[k], r0[kn], r1[kn], r1[k]])
            f.material_index = mat_i
            f.smooth = True

    f0 = bm.faces.new(list(reversed(rings[0])))
    f0.material_index = 0
    f1 = bm.faces.new(rings[-1])
    f1.material_index = 1

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj.location = (side * 2.15 * VOX, -0.75 * VOX, -1.60 * VOX)
    return obj


def build_pectoral_fin(name, side, mats):
    """Chunky wide horizontal 3-band airplane-wing paddle fin (Pink root -> Creamy White mid -> Hot Pink tip!)."""
    ch = VoxelChunk(name, VOX)
    for u in range(0, 10):
        v_min = 0 if u <= 6 else (1 if u <= 8 else 2)
        v_max = 5 if u <= 4 else (4 if u <= 7 else (4 if u == 8 else 3))
        if u == 0:
            v_min, v_max = 1, 5
        for v in range(v_min, v_max + 1):
            if u <= 2 or (u == 3 and v >= 4):
                col = "pink_hi" if v <= 2 else "pink"
            elif u <= 6 or (u == 7 and v <= 1):
                col = "white_hi" if v <= 2 else "white"
            else:
                col = "pink_hi" if v <= 2 else "pink"

            ix = side * u if side > 0 else -(u + 1)
            ch.set(ix, v, 0, col)
            if u <= 8:
                sub = "pink_dark" if col.startswith("pink") else "white_sh"
                ch.set(ix, v, -1, sub)

    return ch.to_mesh_object(mats, pivot_vox=(0.0, 2.0, 0.0))


def build_ventral_fin(name, side, mats):
    """Lush chunky hot-pink ventral/pelvic fin sweeping diagonally down-and-back beneath rear torso!"""
    ch = VoxelChunk(name, VOX * 0.90)
    for iy in range(0, 7):
        z_min = -1 - min(5, iy + 2)
        if iy >= 5:
            z_min = -5 + (iy - 4)
        for iz in range(z_min, 1):
            col = "pink_hi" if iz == z_min else ("pink" if iy <= 4 else "pink_dark")
            ix = 0 if side > 0 else -1
            ch.set(ix, iy, iz, col)
            if iz >= z_min + 1 and iy <= 4:
                ch.set(ix + side, iy, iz, "pink_dark")
    return ch.to_mesh_object(mats, pivot_vox=(0.0, 0.5, 0.0))


def build_tail_fin(mats):
    """SCULPTURAL 3D STEPPED BILOBED TAIL FIN — Exact Match to REF t=0.50s & t=0.75s!
    Key upgrades over Iter 2:
      - Rounder, plumper upper & lower lobes (NO harsh knife-edge straight line on top!)
      - Creamy White mid-upper leading edge stepping into a CHUNKY ROUNDED HOT-PINK UPPER PEAK CAP!
      - Clean Hot Pink outer lower-rear corner cap!
      - Rich 3D stepped mid-rib relief (4 voxels thick at root, 3-4 stepped voxels along lobe centers, 2 at edges!)
    """
    ch = VoxelChunk("PinkFish_TailFin", VOX)

    for iy in range(0, 10):
        t = iy / 9.0
        # Plump softly arched upper & lower lobe silhouette (rounded peak around iy=6..8, curving down gently at iy=9!)
        z_top = int(round(3.0 + 6.8 * math.sin(t * math.pi * 0.66)))
        z_bot = int(round(-2.6 - 5.0 * math.sin(t * math.pi * 0.66)))
        if iy >= 8:
            z_top = min(z_top, 9 - (iy - 8))
            z_bot = max(z_bot, -7 + (iy - 8))

        for iz in range(z_bot, z_top + 1):
            cz = iz + 0.5
            dist_c = abs(cz - 0.5)
            # Soft curvy scalloped bilobed trailing edge with gentle notch at cz=0.5!
            lobe_reach = 6.7 + 0.68 * min(dist_c, 4.6) - 0.24 * max(0.0, dist_c - 5.2) ** 1.45
            if iy > lobe_reach:
                continue

            # Exact REF color pattern:
            # 1. Hot Pink base collar (iy = 0..2, slightly curved back at center!)
            if iy <= 2 or (iy == 3 and abs(cz) <= 2.2):
                col = "pink_hi" if cz >= 1.2 else ("pink_dark" if cz <= -2.0 else "pink")
            # 2. Chunky rounded HOT PINK upper lobe tip cap (leaves creamy-white leading step at iy=3..5!)
            elif cz >= 5.2 and iy >= 5:
                col = "pink_hi"
            # 3. Bold HOT PINK lower lobe outer trailing tip cap!
            elif cz <= -3.5 and iy >= 5:
                col = "pink"
            # 4. Wide plush warm CREAMY WHITE central fan & mid-upper step!
            else:
                col = "white_hi" if cz >= 1.5 else ("white_sh" if cz <= -3.0 else "white")

            # Rich sculptural 3D stepped thickness (matches REF's layered voxel tail depth!)
            if iy <= 2:
                xs = (-2, -1, 0, 1)
            elif iy <= 6 and (1.5 <= abs(cz - 0.5) <= 4.8):
                # Subtle stepped 3D rib volume in the middle of each lobe!
                xs = (-2, -1, 0, 1) if iy <= 4 else (-1, 0, 1)
            else:
                xs = (-1, 0)
            for ix in xs:
                ch.set(ix, iy, iz, col)

    return ch.to_mesh_object(mats, pivot_vox=(0.0, 0.5, 0.0))


def build_pink_fish_model(mats):
    c_head = VoxelChunk("PinkFish_HeadTorso", VOX)
    fill_body_segment(c_head, 0, 12, add_head_details=True)
    add_dorsal_fin(c_head)
    obj_head = c_head.to_mesh_object(mats, pivot_vox=(0.0, 6.0, 0.0))

    c_mid = VoxelChunk("PinkFish_MidBody", VOX)
    fill_body_segment(c_mid, 11, 18, inner_trim_y=[11])
    obj_mid = c_mid.to_mesh_object(mats, pivot_vox=(0.0, 12.0, 0.0))

    c_ped = VoxelChunk("PinkFish_Peduncle", VOX)
    fill_body_segment(c_ped, 17, 24, inner_trim_y=[17])
    obj_ped = c_ped.to_mesh_object(mats, pivot_vox=(0.0, 18.0, 0.0))

    obj_tail = build_tail_fin(mats)
    obj_tail.location = (0.0, 23.6 * VOX, 0.35 * VOX)

    obj_eye_l = build_kawaii_eye("PinkFish_Eye_L", -1, mats)
    obj_eye_r = build_kawaii_eye("PinkFish_Eye_R",  1, mats)

    obj_flower = build_forehead_flower(mats)

    obj_barbel_l = build_two_tone_barbel("PinkFish_Barbel_L", -1, mats)
    obj_barbel_r = build_two_tone_barbel("PinkFish_Barbel_R",  1, mats)

    # Pectorals positioned cleanly horizontal straight out to sides (rot_z = ±4 deg!)
    obj_pec_l = build_pectoral_fin("PinkFish_PecFin_L", -1, mats)
    obj_pec_l.location = (-5.5 * VOX, 7.2 * VOX, -2.8 * VOX)
    obj_pec_l.rotation_euler = (math.radians(-2.0), math.radians(-4.0), math.radians(4.0))

    obj_pec_r = build_pectoral_fin("PinkFish_PecFin_R",  1, mats)
    obj_pec_r.location = ( 5.5 * VOX, 7.2 * VOX, -2.8 * VOX)
    obj_pec_r.rotation_euler = (math.radians(-2.0), math.radians( 4.0), math.radians(-4.0))

    obj_ven_l = build_ventral_fin("PinkFish_Ventral_L", -1, mats)
    obj_ven_l.location = (-1.5 * VOX, 12.5 * VOX, -4.1 * VOX)
    obj_ven_l.rotation_euler = (math.radians(-14.0), math.radians(-16.0), math.radians(10.0))

    obj_ven_r = build_ventral_fin("PinkFish_Ventral_R",  1, mats)
    obj_ven_r.location = ( 1.5 * VOX, 12.5 * VOX, -4.1 * VOX)
    obj_ven_r.rotation_euler = (math.radians(-14.0), math.radians( 16.0), math.radians(-10.0))

    arm_data = bpy.data.armatures.new("PinkFish_Rig")
    arm_obj = bpy.data.objects.new("PinkFish_Rig", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    def add_bone(bname, parent_name, head_xyz, tail_xyz):
        b = arm_data.edit_bones.new(bname)
        b.head = Vector(head_xyz)
        b.tail = Vector(tail_xyz)
        if parent_name:
            b.parent = arm_data.edit_bones[parent_name]
        return b

    add_bone("root",       None,         (0,  6.0 * VOX, 0),    (0,  6.0 * VOX, 0.40))
    add_bone("head_torso", "root",       (0,  6.0 * VOX, 0),    (0, 12.0 * VOX, 0))
    add_bone("mid_body",   "head_torso", (0, 12.0 * VOX, 0),    (0, 18.0 * VOX, 0))
    add_bone("peduncle",   "mid_body",   (0, 18.0 * VOX, 0),    (0, 23.6 * VOX, 0))
    add_bone("tail_fin",   "peduncle",   (0, 23.6 * VOX, 0.35 * VOX), (0, 33.0 * VOX, 0.35 * VOX))

    add_bone("pec_L",     "head_torso", (-5.5 * VOX, 7.2 * VOX, -2.8 * VOX), (-13.5 * VOX, 8.0 * VOX, -3.2 * VOX))
    add_bone("pec_R",     "head_torso", ( 5.5 * VOX, 7.2 * VOX, -2.8 * VOX), ( 13.5 * VOX, 8.0 * VOX, -3.2 * VOX))
    add_bone("ventral_L", "mid_body",   (-1.5 * VOX, 12.5 * VOX, -4.1 * VOX), (-2.6 * VOX, 17.0 * VOX, -8.0 * VOX))
    add_bone("ventral_R", "mid_body",   ( 1.5 * VOX, 12.5 * VOX, -4.1 * VOX), ( 2.6 * VOX, 17.0 * VOX, -8.0 * VOX))
    add_bone("barbel_L",  "head_torso", (-2.15 * VOX, -0.75 * VOX, -1.60 * VOX), (-4.6 * VOX, 0.4 * VOX, -7.2 * VOX))
    add_bone("barbel_R",  "head_torso", ( 2.15 * VOX, -0.75 * VOX, -1.60 * VOX), ( 4.6 * VOX, 0.4 * VOX, -7.2 * VOX))

    bpy.ops.object.mode_set(mode="OBJECT")

    bindings = [
        (obj_head,     "head_torso"),
        (obj_eye_l,    "head_torso"),
        (obj_eye_r,    "head_torso"),
        (obj_flower,   "head_torso"),
        (obj_mid,      "mid_body"),
        (obj_ped,      "peduncle"),
        (obj_tail,     "tail_fin"),
        (obj_pec_l,    "pec_L"),
        (obj_pec_r,    "pec_R"),
        (obj_ven_l,    "ventral_L"),
        (obj_ven_r,    "ventral_R"),
        (obj_barbel_l, "barbel_L"),
        (obj_barbel_r, "barbel_R"),
    ]
    for obj, bname in bindings:
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        vg = obj.vertex_groups.new(name=bname)
        vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
        obj.parent = arm_obj
        mod = obj.modifiers.new(name="Armature", type="ARMATURE")
        mod.object = arm_obj

    return arm_obj, [o for o, _ in bindings]


def animate_swim_loop(arm_obj, n_frames=60):
    """TRUE NATIVE 60 FPS (1.00s loop) — Calibrated 1:1 to REF t=0.00s, 0.25s, 0.50s, 0.75s:
      - f=01 (0.00s): Head front-3/4, BOTH pectorals stretched wide horizontal, tail tucked cleanly behind body!
      - f=16 (0.25s): Tail lifts vertically behind torso, far fin up, near fin sweeps back along flank!
      - f=31 (0.50s): Full stretched side profile — all stripes + plump striped tail open wide right & up!
      - f=46 (0.75s): Tail sweeps right-lower, near pectoral dips steeply downward!
    """
    scene = bpy.context.scene
    scene.render.fps = 60
    scene.frame_start = 1
    scene.frame_end = n_frames

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    TAU = 2.0 * math.pi
    for f in range(1, n_frames + 2):
        scene.frame_set(f)
        ph = TAU * ((f - 1) / float(n_frames))

        pb_root = arm_obj.pose.bones["root"]
        pb_root.location = (
            -math.cos(ph) * 0.07,
            -math.sin(ph) * 0.03,
            math.sin(ph) * 0.025,
        )
        pb_root.keyframe_insert("location", frame=f)

        # Head yaw: +Z rotates snout TOWARD camera (+X)!
        # ph=0 (0.00s): +16 deg -> front-3/4 showing BOTH wide horizontal wings & kissing mouth straight-on!
        # ph=pi (0.50s): -14 deg -> stretched side-3/4 beauty pose showing full eye, all 4 stripes & full tail!
        pb_head = arm_obj.pose.bones["head_torso"]
        pb_head.rotation_euler = (
            math.radians(-3.0 * math.sin(ph)),
            math.radians( 4.0 * math.cos(ph)),
            math.radians(15.0 * math.cos(ph) + 1.0),
        )
        pb_head.keyframe_insert("rotation_euler", frame=f)

        # Mid-body S-curve wave:
        # At ph=0 (0.00s): bends +14 deg (tucks rear cleanly BEHIND torso!)
        # At ph=pi (0.50s): bends -10 deg (opens entire striped torso & tail wide right across frame!)
        pb_mid = arm_obj.pose.bones["mid_body"]
        pb_mid.rotation_euler = (
            math.radians( 4.0 * math.sin(ph - 0.35) + 1.5),
            0.0,
            math.radians(12.0 * math.cos(ph - 0.45)),
        )
        pb_mid.keyframe_insert("rotation_euler", frame=f)

        # Peduncle: tucks cleanly behind body at 0.00s, rises cleanly at 0.25s, sweeps wide right at 0.50s!
        pb_ped = arm_obj.pose.bones["peduncle"]
        pb_ped.rotation_euler = (
            math.radians( 7.0 * math.sin(ph - 0.70) + 2.0),
            0.0,
            math.radians(14.0 * math.cos(ph - 0.85)),
        )
        pb_ped.keyframe_insert("rotation_euler", frame=f)

        # Tail fin whip: peeks softly at 0.00s, vertical lift at 0.25s, full broadside wide right at 0.50s & 0.75s!
        pb_tail = arm_obj.pose.bones["tail_fin"]
        pb_tail.rotation_euler = (
            math.radians( 7.0 * math.sin(ph - 1.05) + 2.0),
            math.radians(-6.0 * math.sin(ph - 0.60)),
            math.radians(14.0 * math.cos(ph - 1.25)),
        )
        pb_tail.keyframe_insert("rotation_euler", frame=f)

        # Pectoral paddle flapping & rowing — EXACT match to REF 0.00s, 0.25s, 0.50s, 0.75s!
        for s_name, sgn in (("pec_L", -1), ("pec_R", 1)):
            pb = arm_obj.pose.bones[s_name]
            if sgn == 1:  # Viewer-side (right) fin
                # 0.00s: flat straight horizontal wing out right!
                # 0.25s: swept back neatly along flank!
                # 0.50s: reached smoothly out-down-right showing full Pink->White->Pink!
                # 0.75s: dipped smoothly down-outward (diagonal dive like REF 0.75s!)
                flap_y  = 14.0 - 14.0 * math.cos(ph) - 16.0 * math.sin(ph)
                row_z   = 22.0 * math.sin(ph) + 4.0 * math.cos(ph)
                pitch_x = -6.0 * math.cos(ph)
            else:         # Far-side (left) fin
                # 0.00s: flat straight horizontal wing out left!
                # 0.25s: lifted gently up-out!
                # 0.50s: tucked neatly forward-back behind mouth!
                # 0.75s: dipped downward-front!
                flap_y  = -4.0 - 18.0 * math.sin(ph) + 6.0 * math.cos(ph)
                row_z   = -14.0 * math.sin(ph) + 4.0 * math.cos(ph)
                pitch_x = 8.0 * math.cos(ph)
            pb.rotation_euler = (
                math.radians(pitch_x),
                math.radians(flap_y),
                math.radians(row_z),
            )
            pb.keyframe_insert("rotation_euler", frame=f)

        for s_name, sgn in (("ventral_L", -1), ("ventral_R", 1)):
            pb = arm_obj.pose.bones[s_name]
            pb.rotation_euler = (
                math.radians(7.0 * math.sin(ph - 0.5)),
                0.0,
                math.radians(sgn * 8.0 * math.cos(ph - 0.5)),
            )
            pb.keyframe_insert("rotation_euler", frame=f)

        for s_name, sgn in (("barbel_L", -1), ("barbel_R", 1)):
            pb = arm_obj.pose.bones[s_name]
            pb.rotation_euler = (
                math.radians(5.0 * math.sin(ph + 0.3)),
                math.radians(sgn * 4.0 * math.cos(ph)),
                math.radians(7.0 * math.cos(ph - 0.2)),
            )
            pb.keyframe_insert("rotation_euler", frame=f)

    bpy.ops.object.mode_set(mode="OBJECT")


def setup_render(bg_color=(0.0, 0.0, 0.0, 1.0), res=540):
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
    bg.inputs[0].default_value = bg_color
    bg.inputs[1].default_value = 1.0

    def add_sun(name, energy, rot_deg, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name=name, type="SUN")
        ld.energy = energy
        ld.color = color
        ld.angle = math.radians(26.0)
        lo = bpy.data.objects.new(name=name, object_data=ld)
        bpy.context.collection.objects.link(lo)
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        return lo

    # Bright warm luminous studio rig illuminating the +X/-Y viewer cheek & stripes identically to REF!
    add_sun("KeySun",    2.25, (42, -18,  46), (1.00, 0.97, 0.95))
    add_sun("FrontFill", 1.50, (66,  10,  34), (1.00, 0.98, 0.97))
    add_sun("SideFill",  0.85, (52,  22, -110), (0.97, 0.96, 1.00))
    add_sun("UnderFill", 0.55, (-55,  0,  45), (0.98, 0.96, 0.99))

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 58.0
    cam_obj = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj


def point_camera(cam_obj, pos, target):
    cam_obj.location = Vector(pos)
    direction = Vector(target) - Vector(pos)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def main():
    render_anim = ("anim" in sys.argv)
    reset_scene()
    mats = make_materials()
    arm_obj, meshes = build_pink_fish_model(mats)
    animate_swim_loop(arm_obj, n_frames=60)
    cam = setup_render(bg_color=(0.0, 0.0, 0.0, 1.0), res=540)

    center = (0.0, 1.15, 0.25)
    ref_cam_pos = (4.95, -4.45, 1.38)
    point_camera(cam, ref_cam_pos, center)

    pose_map = [(0, 1), (1, 16), (2, 31), (3, 46)]
    for idx, f in pose_map:
        bpy.context.scene.frame_set(f)
        bpy.context.scene.render.filepath = os.path.join(OUT_DIR, "renders", f"pf_pose_{idx:02d}_f{f:02d}.png")
        bpy.ops.render.render(write_still=True)

    if render_anim:
        anim_dir = os.path.join(OUT_DIR, "anim_60fps")
        for f in range(1, 61):
            bpy.context.scene.frame_set(f)
            bpy.context.scene.render.filepath = os.path.join(anim_dir, f"frame_{f:03d}.png")
            bpy.ops.render.render(write_still=True)

    bpy.context.scene.frame_set(31)
    bpy.context.scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.04, 0.04, 0.06, 1.0)
    turn_center = (0.0, 1.15, 0.12)
    views = [
        ("turn_34",    (4.95, -4.45, 1.25)),
        ("turn_side",  (5.50,  1.15, 0.25)),
        ("turn_front", (0.15, -5.00, 0.55)),
        ("turn_top",   (3.10, -1.80, 4.60)),
    ]
    for vname, vpos in views:
        point_camera(cam, vpos, turn_center)
        bpy.context.scene.render.filepath = os.path.join(OUT_DIR, "renders", f"{vname}.png")
        bpy.ops.render.render(write_still=True)

    bpy.context.scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.0, 0.0, 0.0, 1.0)
    point_camera(cam, ref_cam_pos, center)
    bpy.context.scene.frame_set(1)

    total_tris = sum(len(o.data.polygons) * 2 for o in meshes)
    print(f"PinkFish Iter 4 (Final Master) complete! Meshes={len(meshes)}, Est Tris={total_tris}")

    blend_path = os.path.join(OUT_DIR, "PinkFish.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    glb_path = os.path.join(OUT_DIR, "PinkFish_rig.glb")
    bpy.ops.object.select_all(action="DESELECT")
    arm_obj.select_set(True)
    for o in meshes:
        o.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        use_selection=True,
        export_apply=False,
        export_animations=True,
        export_skins=True,
    )
    print(f"Exported Roblox GLB: {glb_path}")


if __name__ == "__main__":
    main()
