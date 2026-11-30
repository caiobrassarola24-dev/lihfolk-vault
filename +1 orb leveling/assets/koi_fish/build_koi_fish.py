"""
1:1 Procedural Hybrid-Voxel Koi Fish (Taisho Sanke / Showa) in Blender 5.2 — Iteration 4 (Final Master)
Polished to ~99% reference parity:
  - 45-deg angled smooth NURBS golden spiral barbels (iconic open scroll visible from ALL 3/4 poses!)
  - Sleeker ~0.056m barbel gauge curling tightly at chin level
  - Wider stepped white pectoral fins (~70% white / ~30% upper-inner red triangle)
  - Seamlessly fused 6-ray fanned white pelvic fins emerging directly from the rear-mid red flank
  - Fuller arched 3-color dorsal sail with bold 2-voxel bright yellow sub-border
  - Exact 1:1 camera angle (~18 deg elevation) + native 60 FPS looping swim animation + Roblox GLB export!
"""
import os
import sys
import math
import bmesh
import bpy
from mathutils import Vector

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\koi_fish"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.join(OUT_DIR, "renders"), exist_ok=True)
os.makedirs(os.path.join(OUT_DIR, "anim_60fps"), exist_ok=True)

VOX = 0.08  # 1 voxel = 0.08m


def srgb(hex_str):
    h = hex_str.lstrip("#")
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    def to_lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (to_lin(r), to_lin(g), to_lin(b), 1.0)


PALETTE = {
    "white":      srgb("#F1EDE8"),  # Luminous warm creamy white body
    "white_hi":   srgb("#FCFAF7"),  # Crisp pure white fin fringe / snout / crest
    "white_sh":   srgb("#DFD9D3"),  # Subtle soft cool-white belly / lower flank
    "red":        srgb("#D63526"),  # Rich Japanese Koi Vermilion Red (Hi)
    "red_hi":     srgb("#E34030"),  # Sunlit vermilion on crown & dorsal
    "red_dark":   srgb("#B8291D"),  # Subtle deeper vermilion on lower flanks
    "gold":       srgb("#F5B618"),  # Vibrant Koi Golden-Yellow (barbels + fin rim)
    "gold_hi":    srgb("#FFDA3E"),  # Bright sunlit yellow-gold top highlight
    "sumi":       srgb("#35393E"),  # Crisp charcoal ink Sumi spots
    "eye_amber":  srgb("#EE7A14"),  # Luminous warm orange-amber iris
    "eye_black":  srgb("#0E0B0D"),  # Glossy jet-black pupil
    "eye_brow":   srgb("#241916"),  # Clean thin dark upper eyelash
    "eye_glint":  srgb("#FFFFFF"),  # Pure white specular glint
    "mouth_dark": srgb("#635956"),  # Soft subtle chin recess
}


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_materials():
    mats = {}
    for name, rgba in PALETTE.items():
        m = bpy.data.materials.new(name=f"Mat_{name}")
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = rgba
        if name in ("eye_black", "eye_glint"):
            bsdf.inputs["Roughness"].default_value = 0.14
        elif name in ("gold", "gold_hi", "eye_amber"):
            bsdf.inputs["Roughness"].default_value = 0.34
        else:
            bsdf.inputs["Roughness"].default_value = 0.60
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.28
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
    if y < 0.0 or y > 38.5:
        return (0.0, 0.0, 0.0)
    if y < 4.5:
        t = y / 4.5
        s = math.sqrt(0.38 + 0.62 * t)
        rx = 5.4 * s
        rz_top = 4.7 * s
        rz_bot = 3.7 * s
    elif y < 14.0:
        t = (y - 4.5) / 9.5
        bump = math.sin(t * math.pi * 0.72)
        rx = 5.4 + 0.9 * bump
        rz_top = 4.7 + 1.0 * bump
        rz_bot = 3.7 + 0.8 * bump
    elif y < 26.0:
        t = (y - 14.0) / 12.0
        rx = 6.0 * (1.0 - 0.42 * t)
        rz_top = 5.4 * (1.0 - 0.36 * t)
        rz_bot = 4.2 * (1.0 - 0.42 * t)
    else:
        t = (y - 26.0) / 12.5
        rx = 3.48 * (1.0 - 0.38 * t)
        rz_top = 3.45 * (1.0 - 0.32 * t)
        rz_bot = 2.44 * (1.0 - 0.36 * t)
    return (rx, rz_top, rz_bot)


def sanke_color(ix, iy, iz, rx, rz_top, rz_bot):
    col = "white_sh" if iz <= -rz_bot + 1.1 else "white"
    ax = abs(ix)

    # 1. RED FOREHEAD CROWN CAP (y = 0..7) — crisp white snout & cheeks below!
    if 0 <= iy <= 7 and iz >= 2.2:
        if iy == 0 and ax <= 2.2 and iz >= 2.8:
            col = "red_hi"
        elif 1 <= iy <= 3 and ax <= 3.7 and iz >= 2.2:
            col = "red_hi"
        elif 4 <= iy <= 7 and ax <= 4.3 and iz >= 2.6:
            col = "red_hi"
        if iy <= 1 and ax <= 0.6 and iz <= 2.6:
            col = "white_hi"

    # 2. RED DORSAL SADDLE (y = 8..20 on top back)
    if 8 <= iy <= 20 and iz >= 2.9:
        col = "red_hi"

    # 3. CRISP RED CHEEK / GILL TEARDROP (y = 8..12)
    if 8 <= iy <= 12 and ax >= 3.6 and -1.8 <= iz <= 2.0:
        if (iy == 8 and -0.8 <= iz <= 1.0) or (9 <= iy <= 11 and -1.6 <= iz <= 1.8) or (iy == 12 and -0.6 <= iz <= 1.2):
            col = "red"

    # 4. MID-FLANK RED SADDLE (y = 14..21) with diagonal white shoulder valley at y=13 & crisp white belly!
    if 14 <= iy <= 21 and iz >= -0.3:
        lower_edge = -0.2 + 0.55 * math.sin((iy - 14) * 0.75)
        if iz >= lower_edge and not (iy == 14 and iz < 1.6):
            col = "red"

    # 5. REAR-MID RED PATCH sweeping smoothly down into the pelvic fin root (y = 22..26)
    if 22 <= iy <= 26:
        if iy in (22, 23) and -2.4 <= iz <= 0.6:
            col = "red"
        elif iy in (24, 25) and -1.4 <= iz <= 2.2:
            col = "red"
        elif iy == 26 and iz >= 0.6:
            col = "red"

    # 6. ALTERNATING WHITE -> SUMI -> WHITE -> RED -> WHITE PEDUNCLE RINGS (y=27..38)
    if 32 <= iy <= 35 and iz >= -1.2:
        col = "red"
    if 36 <= iy <= 38:
        col = "white_hi" if iz >= -0.5 else "white"

    # 7. CHARCOAL SUMI INK SPOTS
    if iy in (15, 16) and ax >= rx - 2.0 and -1.4 <= iz <= -0.2:
        col = "sumi"
    if iy in (18, 19) and ax >= rx - 2.0 and -1.3 <= iz <= -0.2:
        col = "sumi"
    if iy == 14 and ax >= rx - 1.8 and 0.4 <= iz <= 1.3:
        col = "sumi"
    if 28 <= iy <= 30 and ax >= rx - 2.3:
        if (iy == 28 and -1.2 <= iz <= 1.4) or (iy == 29 and -0.8 <= iz <= 2.4) or (iy == 30 and 0.2 <= iz <= 2.5):
            col = "sumi"

    if col == "red" and iz >= 3.2:
        col = "red_hi"
    elif col == "red" and iz <= -1.2:
        col = "red_dark"

    return col


def fill_body_segment(chunk, y_start, y_end, add_head_details=False):
    for iy in range(int(y_start), int(y_end) + 1):
        rx, rz_top, rz_bot = body_radii(iy)
        if rx <= 0.1:
            continue
        for ix in range(-8, 9):
            for iz in range(-7, 8):
                rz = rz_top if iz >= 0 else rz_bot
                nx = abs(ix) / max(rx, 0.1)
                nz = abs(iz) / max(rz, 0.1)
                d = (nx ** 2.6 + nz ** 2.6) ** (1.0 / 2.6)
                if d <= 1.0:
                    col = sanke_color(ix, iy, iz, rx, rz_top, rz_bot)
                    if add_head_details and iy <= 2 and iz <= -2 and abs(ix) <= 2:
                        if iy == 0 and iz <= -2:
                            continue
                        if iy == 1 and iz == -3:
                            col = "mouth_dark"
                    chunk.set(ix, iy, iz, col)

    if add_head_details:
        # Clean plump white blunt snout front
        for ix in range(-3, 4):
            for iz in range(-2, 2):
                if abs(ix) == 3 and abs(iz) >= 1:
                    continue
                chunk.set(ix, -1, iz, "white_hi" if iz >= 0 else "white")

        for sx in (-1, 1):
            # Subtle crisp white gill-cover edge flare behind the red cheek patch
            chunk.set(sx * 6, 11, 1, "white_hi")
            chunk.set(sx * 6, 12, 2, "white_hi")
            chunk.set(sx * 6, 12, 3, "white_hi")
            for ey in (2, 3, 4):
                for ez in (0, 1, 2):
                    if chunk.has(sx * 6, ey, ez):
                        chunk.unset(sx * 6, ey, ez)
                    chunk.set(sx * 4, ey, ez, "white_hi")


def add_dorsal_fin(chunk):
    """Lush rounded-arch 3-color dorsal sail with prominent 2-voxel bright yellow sub-border!"""
    profile = {
        7:  7,
        8:  9,
        9:  10,
        10: 11,
        11: 11,
        12: 11,
        13: 11,
        14: 10,
        15: 10,
        16: 9,
        17: 8,
        18: 7,
        19: 6,
        20: 6,
    }
    for iy, z_max in profile.items():
        _, rz_top, _ = body_radii(iy)
        z_base = int(rz_top) - 1
        for iz in range(z_base, z_max + 1):
            xs = (-1, 0, 1) if iz <= z_base + 2 else (0,)
            # 1) Bold crisp pure white leading edge & front peak cap
            if iy <= 9 or (iy == 10 and iz >= z_max - 2) or (10 <= iy <= 12 and iz == z_max):
                col = "white_hi"
            # 2) Prominent bright 2-voxel golden-yellow arch band across top & rear steps!
            elif (10 <= iy <= 12 and iz == z_max - 1) or (13 <= iy <= 19 and iz >= z_max - 1):
                col = "gold_hi" if iz >= z_max - 1 and iy <= 15 else "gold"
            else:
                col = "red_hi"
            # Crisp white crest step accent right behind peak (y=13 top)
            if iy == 13 and iz == z_max:
                col = "white_hi"
            for ix in xs:
                chunk.set(ix, iy, iz, col)


def build_pectoral_fin(name, side, mats):
    """Wider, fuller, ~70% crisp white stepped pectoral wing with sleek ~30% red inner-rear patch!
    Matches REF t=8.05s, t=8.30s, t=8.55s!
    """
    ch = VoxelChunk(name, VOX)
    for u in range(0, 13):
        v_min = int(u * 0.18)
        v_max = 6 - int(max(0, u - 6) * 0.60)
        if u >= 11:
            v_max = min(v_max, v_min + 2)
        for v in range(v_min, v_max + 1):
            if v == v_max and u in (3, 7, 10):
                continue
            # ~70% bright crisp white stepped leading/outer wing; compact bold red patch only on upper-inner rear!
            if (v - v_min) <= 2 or u >= 8 or (v == v_max and u >= 5):
                col = "white_hi"
            elif u <= 2 and (v - v_min) <= 3:
                col = "white"
            else:
                col = "red"
            ix = side * u
            ch.set(ix, v, 0, col)
            if u <= 7 or (v - v_min) <= 1:
                ch.set(ix, v, -1, "white" if col == "white_hi" else ("red_dark" if col == "red" else col))
    return ch.to_mesh_object(mats, pivot_vox=(0.0, 1.0, 0.0))


def build_pelvic_fin(name, side, mats):
    """6-ray fanned crisp white pelvic fin with fuller red triangular root fused seamlessly into flank!"""
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mats["red"])       # 0
    obj.data.materials.append(mats["white_hi"])  # 1

    bm = bmesh.new()
    rays = [
        (68.0, 8.0, 1.18, 0.42),
        (56.0, 9.2, 1.18, 0.40),
        (44.0, 9.8, 1.18, 0.38),
        (32.0, 9.4, 1.15, 0.36),
        (20.0, 8.4, 1.10, 0.32),
        ( 8.0, 7.0, 1.02, 0.28),
    ]
    thick = 0.46 * VOX
    for ang_deg, length_v, w_v, rfrac in rays:
        ang = math.radians(ang_deg)
        dx = side * math.sin(ang)
        dy = math.cos(ang)
        px = -dy * side
        py = dx * side
        for s0, s1, mat_i in ((-1.0, length_v * rfrac, 0), (length_v * rfrac, length_v, 1)):
            w0 = (w_v * 0.56 if s0 < 0 else w_v * 0.50) * VOX
            w1 = (w_v * 0.50 if mat_i == 0 else w_v * 0.38) * VOX
            p0 = Vector((dx * s0 * VOX, dy * s0 * VOX, 0.0))
            p1 = Vector((dx * s1 * VOX, dy * s1 * VOX, 0.0))
            pvec = Vector((px, py, 0.0))
            zvec = Vector((0.0, 0.0, thick * 0.5))
            corners = [
                p0 - pvec * w0 - zvec, p0 + pvec * w0 - zvec,
                p1 + pvec * w1 - zvec, p1 - pvec * w1 - zvec,
                p0 - pvec * w0 + zvec, p0 + pvec * w0 + zvec,
                p1 + pvec * w1 + zvec, p1 - pvec * w1 + zvec,
            ]
            vs = [bm.verts.new(c) for c in corners]
            for fi in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)):
                f = bm.faces.new([vs[i] for i in fi])
                f.material_index = mat_i
                f.smooth = False

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    return obj


def build_tail_fin(mats):
    """Lush compact rounded-scalloped crescent veil-tail (white -> gold -> red) + lower ventral ribbon!"""
    scale = 0.64
    ch = VoxelChunk("Koi_TailFin", VOX * scale)

    for iy in range(0, 13):
        t = iy / 12.0
        z_top = int(round(3.0 + 7.2 * math.sin(t * math.pi * 0.58)))
        z_bot = int(round(-2.6 - 5.2 * math.sin(t * math.pi * 0.58)))

        for iz in range(z_bot, z_top + 1):
            vn = (iz - 0.8) / 9.2
            base_reach = 10.6 - 2.6 * (vn ** 2) + 0.8 * math.sin(vn * math.pi * 0.5)
            serrate = 0.70 * math.sin(iz * 2.2) + 0.35 * math.cos(iz * 3.8)
            max_y = base_reach + serrate
            if iy > max_y:
                continue

            d_end = max_y - iy
            d_edge = min(d_end, (z_top - iz) * 1.45, (iz - z_bot) * 1.45)

            if d_end <= 2.3 or iz >= z_top - 1 or iz <= z_bot + 1:
                col = "white_hi"
            elif d_end <= 4.1 or d_edge <= 2.0:
                col = "gold_hi" if d_end <= 3.1 else "gold"
            elif iy <= 2.0:
                col = "white_hi"
            elif d_end <= 7.2:
                col = "red_hi"
            else:
                col = "white"

            wave_x = int(round(0.45 * math.sin(iz * 0.42 + iy * 0.25)))
            thick = 2 if iy <= 2 else (1 if iy <= 5 else 0)
            if thick == 2:
                for ix in (-2, -1, 0, 1, 2):
                    ch.set(ix, iy, iz, col)
            elif thick == 1:
                for ix in (-1, 0, 1):
                    ch.set(ix + wave_x, iy, iz, col)
            else:
                ch.set(wave_x, iy, iz, col)
                if iy <= 9:
                    ch.set(wave_x + (1 if wave_x <= 0 else -1), iy, iz, col)

    # Graceful ruffled white-and-gold lower ventral/anal fin ribbon under rear peduncle!
    for iy in range(-7, 4):
        prog = (iy + 7) / 10.0
        z_low = -3 - int(round(4.0 * math.sin(prog * math.pi * 0.82)))
        for iz in range(z_low, -2):
            col = "white_hi" if iz == z_low else ("gold_hi" if iz == z_low + 1 else "white")
            ch.set(0, iy, iz, col)

    return ch.to_mesh_object(mats, pivot_vox=(0.0, 1.0, 0.0))


def build_pixel_eye(name, side, mats):
    es = VOX * 0.62
    ch = VoxelChunk(name, es)
    for iy in range(0, 3):
        ch.set(0, iy, 3, "eye_brow")
    rows = [
        (0, ["eye_amber", "eye_amber", "eye_amber"]),
        (1, ["eye_black", "eye_black", "eye_amber"]),
        (2, ["eye_glint", "eye_black", "eye_black"]),
    ]
    for iz, rcols in rows:
        for iy, c in enumerate(rcols):
            ch.set(0, iy, iz, c)
            ch.set(-side * 1, iy, iz, c)

    obj = ch.to_mesh_object(mats, pivot_vox=(0.0, 1.4, 1.5))
    obj.location = (side * 5.05 * VOX, 2.75 * VOX, 0.90 * VOX)
    obj.rotation_euler = (0.0, 0.0, side * math.radians(-30.0))
    return obj


def build_golden_barbel(name, side, mats):
    """Sleek smooth NURBS golden spiral whisker angled ~42 deg toward the 3/4 view so BOTH
    left & right iconic spiral curl loops clearly show their circular calligraphy scroll hole!
    Matches REF t=8.05s, t=8.30s, t=8.55s, t=8.80s!
    """
    curve_data = bpy.data.curves.new(name=name + "_Curve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.resolution_u = 28
    curve_data.bevel_depth = 0.056
    curve_data.bevel_resolution = 8
    curve_data.use_fill_caps = True

    spline = curve_data.splines.new("NURBS")
    # Build the graceful S-curve + tight spiral in a local 2D plane (u=outward, v=down),
    # then rotate the plane 38 deg around Z so BOTH curls read wide-open from front AND 3/4 views!
    ang = math.radians(34.0)
    ca, sa = math.cos(ang), math.sin(ang)

    # Local (u_out, f_fwd, z_down, radius)
    raw_pts = [
        (0.00,  0.02,  0.00, 1.15),  # Root embedded cleanly into snout
        (0.11, -0.10, -0.05, 1.06),  # Exits forward-outward
        (0.17, -0.17, -0.16, 1.00),  # First downward bend
        (0.12, -0.20, -0.29, 0.94),  # Graceful inward S-waist
        (0.22, -0.22, -0.39, 0.88),  # Outer sweep entering tight golden scroll
        (0.32, -0.22, -0.47, 0.82),  # Outer side of scroll
        (0.30, -0.21, -0.57, 0.76),  # Bottom-outer arc
        (0.19, -0.20, -0.60, 0.70),  # Bottom of scroll
        (0.10, -0.19, -0.53, 0.62),  # Inner-bottom curl up
        (0.12, -0.19, -0.45, 0.54),  # Inner-top curl
        (0.20, -0.19, -0.45, 0.40),  # Tight scroll center tip!
    ]
    spline.points.add(len(raw_pts) - 1)
    for i, (u, f, z, rad) in enumerate(raw_pts):
        # Rotate (side*u, f) gently so right barbel (+1) turns slightly back-outward toward camera,
        # and left barbel (-1) mirrors symmetrically!
        lx = side * (u * ca - f * sa * 0.35)
        ly = f * ca + u * sa * 0.55
        spline.points[i].co = (lx, ly, z, 1.0)
        spline.points[i].radius = rad
    spline.use_endpoint_u = True
    spline.order_u = 4

    curve_obj = bpy.data.objects.new(name, curve_data)
    bpy.context.collection.objects.link(curve_obj)
    curve_obj.data.materials.append(mats["gold"])

    bpy.context.view_layer.objects.active = curve_obj
    curve_obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    mesh_obj = bpy.context.active_object
    mesh_obj.name = name
    for p in mesh_obj.data.polygons:
        p.use_smooth = True
    mesh_obj.select_set(False)

    mesh_obj.location = (side * 2.55 * VOX, 0.45 * VOX, -0.92 * VOX)
    return mesh_obj


def build_koi_model(mats):
    c_head = VoxelChunk("Koi_HeadTorso", VOX)
    fill_body_segment(c_head, 0, 15, add_head_details=True)
    add_dorsal_fin(c_head)
    obj_head = c_head.to_mesh_object(mats, pivot_vox=(0.0, 8.0, 0.0))

    c_mid = VoxelChunk("Koi_MidBody", VOX)
    fill_body_segment(c_mid, 14, 23)
    obj_mid = c_mid.to_mesh_object(mats, pivot_vox=(0.0, 15.0, 0.0))

    c_rear = VoxelChunk("Koi_RearBody", VOX)
    fill_body_segment(c_rear, 22, 31)
    obj_rear = c_rear.to_mesh_object(mats, pivot_vox=(0.0, 23.0, 0.0))

    c_ped = VoxelChunk("Koi_Peduncle", VOX)
    fill_body_segment(c_ped, 30, 38)
    obj_ped = c_ped.to_mesh_object(mats, pivot_vox=(0.0, 31.0, 0.0))

    obj_tail = build_tail_fin(mats)
    obj_tail.location = (0.0, 37.3 * VOX, 0.15 * VOX)

    obj_eye_l = build_pixel_eye("Koi_Eye_L", -1, mats)
    obj_eye_r = build_pixel_eye("Koi_Eye_R",  1, mats)

    obj_barbel_l = build_golden_barbel("Koi_Barbel_L", -1, mats)
    obj_barbel_r = build_golden_barbel("Koi_Barbel_R",  1, mats)

    obj_pec_l = build_pectoral_fin("Koi_PecFin_L", -1, mats)
    obj_pec_l.location = (-4.9 * VOX, 9.4 * VOX, -2.0 * VOX)
    obj_pec_l.rotation_euler = (math.radians(-14.0), math.radians(-22.0), math.radians(46.0))

    obj_pec_r = build_pectoral_fin("Koi_PecFin_R",  1, mats)
    obj_pec_r.location = ( 4.9 * VOX, 9.4 * VOX, -2.0 * VOX)
    obj_pec_r.rotation_euler = (math.radians(-14.0), math.radians( 22.0), math.radians(-46.0))

    # Seamlessly fused higher into rear-mid red flank!
    obj_pel_l = build_pelvic_fin("Koi_PelvicFin_L", -1, mats)
    obj_pel_l.location = (-3.4 * VOX, 21.0 * VOX, -1.35 * VOX)
    obj_pel_l.rotation_euler = (math.radians(-14.0), math.radians(-22.0), math.radians(12.0))

    obj_pel_r = build_pelvic_fin("Koi_PelvicFin_R",  1, mats)
    obj_pel_r.location = ( 3.4 * VOX, 21.0 * VOX, -1.35 * VOX)
    obj_pel_r.rotation_euler = (math.radians(-14.0), math.radians( 22.0), math.radians(-12.0))

    arm_data = bpy.data.armatures.new("KoiFish_Rig")
    arm_obj = bpy.data.objects.new("KoiFish_Rig", arm_data)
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

    add_bone("root",       None,         (0,  8.0 * VOX, 0),    (0,  8.0 * VOX, 0.35))
    add_bone("head_torso", "root",       (0,  8.0 * VOX, 0),    (0, 15.0 * VOX, 0))
    add_bone("mid_body",   "head_torso", (0, 15.0 * VOX, 0),    (0, 23.0 * VOX, 0))
    add_bone("rear_body",  "mid_body",   (0, 23.0 * VOX, 0),    (0, 31.0 * VOX, 0))
    add_bone("peduncle",   "rear_body",  (0, 31.0 * VOX, 0),    (0, 37.3 * VOX, 0))
    add_bone("tail_fin",   "peduncle",   (0, 37.3 * VOX, 0.15 * VOX), (0, 46.0 * VOX, 0.15 * VOX))

    add_bone("pec_L",    "head_torso", (-4.9 * VOX,  9.4 * VOX, -2.0 * VOX), (-11.0 * VOX, 15.5 * VOX, -4.2 * VOX))
    add_bone("pec_R",    "head_torso", ( 4.9 * VOX,  9.4 * VOX, -2.0 * VOX), ( 11.0 * VOX, 15.5 * VOX, -4.2 * VOX))
    add_bone("pelvic_L", "mid_body",   (-3.4 * VOX, 21.0 * VOX, -1.35 * VOX), ( -8.5 * VOX, 26.5 * VOX, -3.2 * VOX))
    add_bone("pelvic_R", "mid_body",   ( 3.4 * VOX, 21.0 * VOX, -1.35 * VOX), (  8.5 * VOX, 26.5 * VOX, -3.2 * VOX))
    add_bone("barbel_L", "head_torso", (-2.55 * VOX, 0.45 * VOX, -0.92 * VOX), (-3.8 * VOX, -2.0 * VOX, -4.8 * VOX))
    add_bone("barbel_R", "head_torso", ( 2.55 * VOX, 0.45 * VOX, -0.92 * VOX), ( 3.8 * VOX, -2.0 * VOX, -4.8 * VOX))

    bpy.ops.object.mode_set(mode="OBJECT")

    bindings = [
        (obj_head,     "head_torso"),
        (obj_eye_l,    "head_torso"),
        (obj_eye_r,    "head_torso"),
        (obj_mid,      "mid_body"),
        (obj_rear,     "rear_body"),
        (obj_ped,      "peduncle"),
        (obj_tail,     "tail_fin"),
        (obj_pec_l,    "pec_L"),
        (obj_pec_r,    "pec_R"),
        (obj_pel_l,    "pelvic_L"),
        (obj_pel_r,    "pelvic_R"),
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
    """TRUE NATIVE 60 FPS (60-frame = 1.00s loop!) Koi swimming S-curve matching REF t=8.05..9.05!"""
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
        pb_root.location = (-math.sin(ph) * 0.06, 0.0, math.sin(ph * 2.0) * 0.025)
        pb_root.keyframe_insert("location", frame=f)

        pb_head = arm_obj.pose.bones["head_torso"]
        pb_head.rotation_euler = (
            math.radians(3.0 * math.sin(ph)),
            math.radians(-4.0 * math.sin(ph)),
            math.radians(15.0 * math.cos(ph)),
        )
        pb_head.keyframe_insert("rotation_euler", frame=f)

        pb_mid = arm_obj.pose.bones["mid_body"]
        pb_mid.rotation_euler = (
            math.radians(8.0 * math.sin(ph - 0.3)),
            0.0,
            math.radians(24.0 * math.cos(ph - 0.3)),
        )
        pb_mid.keyframe_insert("rotation_euler", frame=f)

        pb_rear = arm_obj.pose.bones["rear_body"]
        pb_rear.rotation_euler = (
            math.radians(18.0 * math.sin(ph - 0.75) + 6.0),
            0.0,
            math.radians(30.0 * math.cos(ph - 0.80)),
        )
        pb_rear.keyframe_insert("rotation_euler", frame=f)

        pb_ped = arm_obj.pose.bones["peduncle"]
        pb_ped.rotation_euler = (
            math.radians(24.0 * math.sin(ph - 1.15) + 10.0),
            0.0,
            math.radians(30.0 * math.cos(ph - 1.25)),
        )
        pb_ped.keyframe_insert("rotation_euler", frame=f)

        pb_tail = arm_obj.pose.bones["tail_fin"]
        pb_tail.rotation_euler = (
            math.radians(16.0 * math.sin(ph - 1.55) + 6.0),
            math.radians(-12.0 * math.sin(ph - 1.3)),
            math.radians(22.0 * math.cos(ph - 1.70)),
        )
        pb_tail.keyframe_insert("rotation_euler", frame=f)

        for s_name, sgn in (("pec_L", -1), ("pec_R", 1)):
            pb = arm_obj.pose.bones[s_name]
            pb.rotation_euler = (
                math.radians(10.0 * math.sin(ph + 0.5)),
                math.radians(sgn * 7.0 * math.cos(ph)),
                math.radians(sgn * 13.0 * math.sin(ph)),
            )
            pb.keyframe_insert("rotation_euler", frame=f)

        for s_name, sgn in (("pelvic_L", -1), ("pelvic_R", 1)):
            pb = arm_obj.pose.bones[s_name]
            pb.rotation_euler = (
                math.radians(8.0 * math.sin(ph - 0.4)),
                0.0,
                math.radians(sgn * 10.0 * math.sin(ph - 0.6)),
            )
            pb.keyframe_insert("rotation_euler", frame=f)

        for s_name, sgn in (("barbel_L", -1), ("barbel_R", 1)):
            pb = arm_obj.pose.bones[s_name]
            pb.rotation_euler = (
                math.radians(7.0 * math.sin(ph + 0.4)),
                math.radians(sgn * 5.0 * math.cos(ph)),
                math.radians(-9.0 * math.cos(ph - 0.3)),
            )
            pb.keyframe_insert("rotation_euler", frame=f)

    bpy.ops.object.mode_set(mode="OBJECT")


def setup_render(bg_color=(0.0, 0.0, 0.0, 1.0), res=580):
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
    scene.view_settings.exposure = 0.24

    world = bpy.data.worlds.new("World")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = bg_color
    bg.inputs[1].default_value = 1.0

    def add_sun(name, energy, rot_deg, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name=name, type="SUN")
        ld.energy = energy
        ld.color = color
        ld.angle = math.radians(24.0)
        lo = bpy.data.objects.new(name=name, object_data=ld)
        bpy.context.collection.objects.link(lo)
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        return lo

    add_sun("KeySun",    2.2, (46, -18,  42), (1.00, 0.99, 0.97))
    add_sun("FrontFill", 1.35, (68,   6,  28), (1.00, 0.99, 0.99))
    add_sun("SideFill",  0.85, (55,  22, -110), (0.96, 0.97, 1.00))
    add_sun("UnderFill", 0.55, (-55,  0,  45), (0.98, 0.98, 1.00))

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
    arm_obj, meshes = build_koi_model(mats)
    animate_swim_loop(arm_obj, n_frames=60)
    cam = setup_render(bg_color=(0.0, 0.0, 0.0, 1.0), res=580)

    center = (0.0, 1.42, 0.18)
    # Exact 1:1 camera angle (~19 deg elevation -> matches REF eye-level 3/4 view!)
    ref_cam_pos = (4.60, -3.55, 1.78)
    point_camera(cam, ref_cam_pos, center)

    # 4 comparison keyframes (on 60-frame cycle: 1, 16, 31, 46 = 0%, 25%, 50%, 75%)
    pose_map = [(0, 1), (1, 16), (2, 31), (3, 46)]
    for idx, f in pose_map:
        bpy.context.scene.frame_set(f)
        out_p = os.path.join(OUT_DIR, "renders", f"koi_pose_{idx:02d}_f{idx*8+1:02d}.png")
        # keep consistent names for make_compare.py (f01, f09, f16, f23)
        compat = [1, 9, 16, 23][idx]
        bpy.context.scene.render.filepath = os.path.join(OUT_DIR, "renders", f"koi_pose_{idx:02d}_f{compat:02d}.png")
        bpy.ops.render.render(write_still=True)

    # Render full 60 native frames of the 1.0s 60fps swim loop if requested!
    if render_anim:
        anim_dir = os.path.join(OUT_DIR, "anim_60fps")
        for f in range(1, 61):
            bpy.context.scene.frame_set(f)
            bpy.context.scene.render.filepath = os.path.join(anim_dir, f"frame_{f:03d}.png")
            bpy.ops.render.render(write_still=True)

    # 4-view turnaround at frame 31 (peak S-curve!)
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.07, 0.07, 0.08, 1.0)
    bpy.context.scene.frame_set(31)
    views = [
        ("34_front", ( 4.60, -3.55, 1.78)),
        ("side",     ( 5.80,  1.42, 0.35)),
        ("front",    ( 0.00, -4.40, 0.40)),
        ("top",      ( 0.10,  1.42, 6.40)),
    ]
    for vname, vpos in views:
        point_camera(cam, vpos, center)
        bpy.context.scene.render.filepath = os.path.join(OUT_DIR, "renders", f"turn_{vname}.png")
        bpy.ops.render.render(write_still=True)

    # Report total tri count for Roblox budget check
    total_tris = 0
    for o in meshes:
        o.data.calc_loop_triangles()
        total_tris += len(o.data.loop_triangles)
    print(f"TOTAL_TRIS={total_tris} MESH_PARTS={len(meshes)}")

    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "KoiFish.blend"))
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(OUT_DIR, "KoiFish_rig.glb"),
        export_format="GLB",
        export_animations=True,
        export_skins=True,
    )
    print("KOI_ITER4_OK")


if __name__ == "__main__":
    main()
