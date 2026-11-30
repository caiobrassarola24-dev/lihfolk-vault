"""weapons_world3.py: World 3 (ocean) weapons in the same pixel-voxel style as the World 2 weapons (Props_World2).

Style read off the World 2 weapons in pets_world1 (1).blend (2026-11-30):
  * pixel art on a 0.075-stud grid in the X/Z plane (weapon stands up: handle at z=0, tip at +Z, origin bottom centre)
  * each pixel is a box, rows merged into runs, one material per colour  "<Weapon>_<hex>"  (Principled, roughness 1)
  * depth (half thickness along Y) per material: ink ring 0.075, blade 0.08, metal 0.11, wood/wrap 0.12, gems 0.15
  * 3 tones per material (light rim top/left, base, dark rim bottom/right) + a 1-pixel dark ring #2b1a10 around the
    whole sprite at the thinnest depth
  * black inverted-hull outline: "<Weapon>_Outline" child, merged copy, flipped normals, Displace -0.06 on normals,
    black material with backface culling
Reference: the owner's concept sheets (Driftwood Harpoon ... Black Tide Singularity), 2026-11-30.
Usage in Blender:  import sys; sys.path.append(r"<this folder>"); import weapons_world3 as w3; w3.build_all()
"""
import math

import bmesh
import bpy
import numpy as np

VOX = 0.075
INK = "2b1a10"

# group -> (light, base, dark, half depth). Flat groups: light == base == dark.
G = {
    "wood": ("b07c48", "8a5a32", "5d3a20", 0.12),
    "woodD": ("8a5a32", "6b4426", "4a2c16", 0.12),
    "teal": ("5fe0cf", "1fa79a", "0f6b66", 0.12),
    "bone": ("fff4dc", "e8d6b0", "b89c70", 0.08),
    "shell": ("ffe0c8", "f2b48c", "c47a58", 0.11),
    "coral": ("ff7a8a", "e2384e", "9c1f33", 0.11),
    "coralO": ("ffa86a", "f0703a", "b04a1e", 0.11),
    "stone": ("bcc6d2", "8e98a6", "5e6672", 0.12),
    "rust": ("e08a48", "b05a2a", "6e3418", 0.11),
    "iron": ("6e6a76", "4a4650", "2e2a34", 0.11),
    "moss": ("a8dc5c", "7fb83a", "4e7a20", 0.13),
    "barn": ("fff0cc", "e6d3a8", "a8906a", 0.14),
    "cloth": ("e05a6a", "b8283c", "7a1424", 0.12),
    "gold": ("fff2a0", "ffcc33", "d98a1a", 0.11),
    "bronze": ("e0a050", "b8741a", "7a4510", 0.11),
    "navy": ("4a64b8", "2a3a7a", "18204a", 0.11),
    "purple": ("9a6ad8", "6a3aa8", "3e1f6a", 0.11),
    "crystal": ("9cf5e6", "2fd8c0", "168a80", 0.12),
    "crystalV": ("d6b8ff", "a070f0", "6a3ab8", 0.12),
    "cream": ("fff3e0", "f4dcb8", "c8a880", 0.11),
    "void": ("4a2470", "2a1240", "140820", 0.13),
    "rope": ("f0d890", "d4b060", "9a7a38", 0.13),
    "white": ("ffffff", "ffffff", "ffffff", 0.13),
    "glow": ("3fdcf0", "3fdcf0", "3fdcf0", 0.15),
    "glowV": ("c48af0", "c48af0", "c48af0", 0.15),
    "gem": ("3fdcf0", "1a8fb8", "1a8fb8", 0.15),
    "stripe": ("e8904a", "d9773a", "a8522a", 0.115),
    "inkIn": (INK, INK, INK, 0.115),
}


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.g = np.full((h, w), "", dtype=object)          # group per pixel (row 0 = bottom)
        ys, xs = np.mgrid[0:h, 0:w]
        self.X, self.Y = xs + 0.5, ys + 0.5                  # pixel centres

    def paint(self, mask, group, under=False):
        if under:
            mask = mask & (self.g == "")
        self.g[mask] = group

    # ---- masks (pixel units, y up) ----
    def rect(self, x0, y0, x1, y1):
        return (self.X >= x0) & (self.X <= x1) & (self.Y >= y0) & (self.Y <= y1)

    def disk(self, cx, cy, r, sy=1.0):
        return ((self.X - cx) ** 2 + ((self.Y - cy) / sy) ** 2) <= r * r

    def ring(self, cx, cy, r0, r1, a0=None, a1=None):
        d = np.hypot(self.X - cx, self.Y - cy)
        m = (d >= r0) & (d <= r1)
        if a0 is not None:
            ang = np.degrees(np.arctan2(self.Y - cy, self.X - cx)) % 360
            a0, a1 = a0 % 360, a1 % 360
            m &= ((ang >= a0) & (ang <= a1)) if a0 <= a1 else ((ang >= a0) | (ang <= a1))
        return m

    def ellipse_band(self, cx, cy, a, b, w, rot=0.0):
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        u = (self.X - cx) * c + (self.Y - cy) * s
        v = -(self.X - cx) * s + (self.Y - cy) * c
        r = np.sqrt((u / a) ** 2 + (v / b) ** 2)
        return np.abs(r - 1) * min(a, b) <= w / 2

    def line(self, x0, y0, x1, y1, w):
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy or 1e-9
        t = np.clip(((self.X - x0) * dx + (self.Y - y0) * dy) / L2, 0, 1)
        return np.hypot(self.X - (x0 + t * dx), self.Y - (y0 + t * dy)) <= w / 2

    def poly(self, pts):
        x, y = self.X, self.Y
        inside = np.zeros_like(x, dtype=bool)
        n = len(pts)
        for i in range(n):
            xa, ya = pts[i]
            xb, yb = pts[(i + 1) % n]
            cond = ((ya > y) != (yb > y))
            xint = (xb - xa) * (y - ya) / ((yb - ya) if yb != ya else 1e-9) + xa
            inside ^= cond & (x < xint)
        return inside

    def path(self, pts, w):
        m = np.zeros_like(self.X, dtype=bool)
        for i in range(len(pts) - 1):
            m |= self.line(*pts[i], *pts[i + 1], w)
        return m

    def diamond(self, cx, cy, r):
        return (np.abs(self.X - cx) + np.abs(self.Y - cy)) <= r

    # ---- shading + ink ring -> list of (x, y, hex, depth) ----
    def pixels(self):
        g, h, w = self.g, self.h, self.w
        filled = g != ""
        pad = np.pad(g, 1, constant_values="")
        out = []
        for y in range(h):
            for x in range(w):
                k = g[y, x]
                if k == "":
                    # ink ring: empty pixel touching the sprite (4-neighbourhood)
                    if (pad[y + 2, x + 1] != "" or pad[y, x + 1] != "" or pad[y + 1, x] != "" or pad[y + 1, x + 2] != ""):
                        out.append((x, y, INK, 0.075))
                    continue
                light, base, dark, depth = G[k]
                up, down = pad[y + 2, x + 1], pad[y, x + 1]
                left, right = pad[y + 1, x], pad[y + 1, x + 2]
                if down != k or right != k:
                    col = dark
                elif up != k or left != k:
                    col = light
                else:
                    col = base
                out.append((x, y, col, depth))
        return out


def _srgb(hx):
    c = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [(v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]


def _mat(name, hx):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*_srgb(hx), 1)
        b.inputs["Roughness"].default_value = 1.0
        m.diffuse_color = (*_srgb(hx), 1)
    return m


def build_mesh(name, canvas, location, collection):
    """One closed relief surface (2026-11-30 fix: the first version was a soup of boxes; coplanar side faces of
    neighbouring boxes z-fought in Roblox and their inner faces let the outline hull show through as black lines).
    Per pixel: a front and a back quad at +-depth; between two pixels only the step where one is thicker; around
    the sprite a full side wall. Vertices are shared, so the mesh is closed and has no hidden or doubled faces."""
    px = canvas.pixels()
    depth, color = {}, {}
    for x, y, col, d in px:
        depth[(x, y)], color[(x, y)] = d, col
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = {}
    half_w = canvas.w * VOX / 2

    def V(ix, d, iy):
        k = (ix, round(d, 4), iy)
        v = verts.get(k)
        if v is None:
            v = verts[k] = bm.verts.new((ix * VOX - half_w, d, iy * VOX))
        return v

    mats, mi = [], {}

    def face(vs, col):
        if col not in mi:
            mi[col] = len(mats)
            mats.append(_mat(f"{name}_{col}", col))
        f = bm.faces.new(vs)
        f.material_index = mi[col]

    for (x, y), d in depth.items():
        col = color[(x, y)]
        # front (+Y) and back (-Y)
        face([V(x, d, y), V(x, d, y + 1), V(x + 1, d, y + 1), V(x + 1, d, y)], col)
        face([V(x, -d, y), V(x + 1, -d, y), V(x + 1, -d, y + 1), V(x, -d, y + 1)], col)
        # sides: wall from the neighbour's depth (0 when empty) up to ours, front and back
        for dx, dy, edge in ((1, 0, ((x + 1, y), (x + 1, y + 1))), (-1, 0, ((x, y + 1), (x, y))),
                             (0, 1, ((x + 1, y + 1), (x, y + 1))), (0, -1, ((x, y), (x + 1, y)))):
            nd = depth.get((x + dx, y + dy), 0.0)
            if nd >= d:
                continue
            (ax, ay), (bx, by) = edge
            if nd == 0.0:
                face([V(ax, -d, ay), V(ax, d, ay), V(bx, d, by), V(bx, -d, by)], col)
            else:
                face([V(ax, nd, ay), V(ax, d, ay), V(bx, d, by), V(bx, nd, by)], col)
                face([V(ax, -d, ay), V(ax, -nd, ay), V(bx, -nd, by), V(bx, -d, by)], col)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    boxes = len(bm.faces)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    old = bpy.data.objects.get(name)
    if old:
        for c in list(old.children):
            bpy.data.objects.remove(c, do_unlink=True)
        bpy.data.objects.remove(old, do_unlink=True)
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    ob.location = location
    # inverted hull outline: a flat slab of the whole silhouette at ONE depth (a hull made from the relief bulged
    # at the depth steps and poked through the front as black lines in Roblox)
    ome = bpy.data.meshes.new(name + "_Outline")
    bm = bmesh.new()
    sv = {}
    SLAB = 0.09

    def SV(ix, d, iy):
        k = (ix, d, iy)
        v = sv.get(k)
        if v is None:
            v = sv[k] = bm.verts.new((ix * VOX - half_w, d, iy * VOX))
        return v

    for (x, y) in depth:
        bm.faces.new([SV(x, SLAB, y), SV(x, SLAB, y + 1), SV(x + 1, SLAB, y + 1), SV(x + 1, SLAB, y)])
        bm.faces.new([SV(x, -SLAB, y), SV(x + 1, -SLAB, y), SV(x + 1, -SLAB, y + 1), SV(x, -SLAB, y + 1)])
        for dx, dy, ((ax, ay), (bx, by)) in ((1, 0, ((x + 1, y), (x + 1, y + 1))), (-1, 0, ((x, y + 1), (x, y))),
                                             (0, 1, ((x + 1, y + 1), (x, y + 1))), (0, -1, ((x, y), (x + 1, y)))):
            if (x + dx, y + dy) not in depth:
                bm.faces.new([SV(ax, -SLAB, ay), SV(ax, SLAB, ay), SV(bx, SLAB, by), SV(bx, -SLAB, by)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(ome)
    bm.free()
    om = bpy.data.materials.get(name + "_OutlineMat") or bpy.data.materials.new(name + "_OutlineMat")
    om.use_nodes = True
    om.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0, 0, 0, 1)
    om.use_backface_culling = True
    try:
        om.blend_method = "HASHED"
    except Exception:
        pass
    ome.materials.append(om)
    ol = bpy.data.objects.new(name + "_Outline", ome)
    collection.objects.link(ol)
    ol.parent = ob
    dm = ol.modifiers.new("Outline", "DISPLACE")
    dm.strength = -0.06
    dm.mid_level = 0
    dm.direction = "NORMAL"
    return ob, boxes


def export_fbx(name, out_dir):
    """Export without baking: the main mesh gets UVs pointing at the centre of its colour's texel in a small palette
    PNG (nearest-friendly, no bleeding between tiny faces); the outline gets a 4x4 black texture.
    Same FBX settings as bake_export_fbx (global_scale 0.01, embedded textures)."""
    import os
    scene, vl = bpy.context.scene, bpy.context.view_layer
    tex_dir = os.path.join(out_dir, "textures")
    os.makedirs(tex_dir, exist_ok=True)
    src, srco = bpy.data.objects[name], bpy.data.objects[name + "_Outline"]
    dg = bpy.context.evaluated_depsgraph_get()
    made, imgs, mats_tmp = [], [], []
    try:
        # palette image
        cols = [m.name.rsplit("_", 1)[1] for m in src.data.materials]
        n = len(cols)
        side = 4
        while side * side < n:
            side *= 2
        cell = 8
        size = side * cell
        img = bpy.data.images.new(name + "_Palette", size, size, alpha=False)
        imgs.append(img)
        px = np.ones((size, size, 4), dtype=np.float32)
        for i, hx in enumerate(cols):
            r, g, b = [int(hx[k:k + 2], 16) / 255 for k in (0, 2, 4)]
            cx, cy = i % side, i // side
            px[cy * cell:(cy + 1) * cell, cx * cell:(cx + 1) * cell, :3] = (r, g, b)
        img.pixels.foreach_set(px.ravel())
        img.filepath_raw = os.path.join(tex_dir, name + ".png")
        img.file_format = "PNG"
        img.save()
        black = bpy.data.images.new(name + "_OutlineTex", 4, 4, alpha=False)
        imgs.append(black)
        black.pixels.foreach_set([0, 0, 0, 1] * 16)
        black.filepath_raw = os.path.join(tex_dir, name + "_Outline.png")
        black.file_format = "PNG"
        black.save()

        def tex_mat(mname, image):
            m = bpy.data.materials.new(mname)
            mats_tmp.append(m)
            m.use_nodes = True
            t = m.node_tree.nodes.new("ShaderNodeTexImage")
            t.image = image
            t.interpolation = "Closest"
            m.node_tree.links.new(t.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
            return m

        out = []
        for o, image, nm in ((src, img, name), (srco, black, name + "_Outline")):
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
            uv = me.uv_layers.new(name="UVMap")
            for poly in me.polygons:
                if image is img:
                    i = poly.material_index
                    u, v = ((i % side) + 0.5) / side, ((i // side) + 0.5) / side
                else:
                    u = v = 0.5
                for li in poly.loop_indices:
                    uv.data[li].uv = (u, v)
            me.materials.clear()
            me.materials.append(tex_mat(nm + "_Tex", image))
            for poly in me.polygons:
                poly.material_index = 0
            o.name = nm + "__orig"
            c = bpy.data.objects.new(nm, me)
            scene.collection.objects.link(c)
            c.matrix_world = o.matrix_world.copy()
            made.append((o, c, nm))
            out.append(c)
        bpy.ops.object.select_all(action="DESELECT")
        for c in out:
            c.select_set(True)
        vl.objects.active = out[0]
        bpy.ops.export_scene.fbx(filepath=os.path.join(out_dir, name + ".fbx"), use_selection=True, object_types={"MESH"},
                                 use_mesh_modifiers=False, mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False,
                                 global_scale=0.01, path_mode="COPY", embed_textures=True)
        return {"name": name, "faces": len(out[0].data.polygons), "outlineFaces": len(out[1].data.polygons), "palette": n}
    finally:
        for o, c, nm in made:
            me = c.data
            bpy.data.objects.remove(c)
            bpy.data.meshes.remove(me)
            o.name = nm
        for m in mats_tmp:
            bpy.data.materials.remove(m)
        for i in imgs:
            bpy.data.images.remove(i)


def export_all(out_dir):
    return [export_fbx(n, out_dir) for n in ORDER]


# --------------------------------------------------------------------------------------------- the weapons
def driftwood_harpoon():
    c = Canvas(22, 46)
    cx = 11
    c.paint(c.rect(cx - 1.5, 0, cx + 1.5, 34), "wood")
    # twisted driftwood branch around the shaft
    c.paint(c.path([(cx - 2, 4), (cx + 2, 9), (cx - 2, 14), (cx + 2, 19), (cx - 2, 24), (cx + 2, 29), (cx, 33)], 1.6), "woodD")
    c.paint(c.path([(cx - 1, 21), (cx - 5, 26), (cx - 6, 29)], 1.6), "woodD")
    c.paint(c.path([(cx - 5, 26), (cx - 7, 25)], 1.2), "woodD")
    for y0 in (2, 13, 17, 31):
        c.paint(c.rect(cx - 2.6, y0, cx + 2.6, y0 + 1.9), "teal")
    # bone arrowhead with barbs
    c.paint(c.poly([(cx, 46), (cx - 5.5, 36), (cx - 3, 37.5), (cx - 2, 34), (cx + 2, 34), (cx + 3, 37.5), (cx + 5.5, 36)]), "bone")
    c.paint(c.rect(cx - 0.5, 36, cx + 0.5, 43), "white")
    # shell charm on a teal cord
    c.paint(c.path([(cx + 1.5, 31), (cx + 4, 28), (cx + 5, 25)], 1.1), "teal")
    c.paint(c.disk(cx + 5.5, 23, 2.4), "shell")
    c.paint(c.line(cx + 5.5, 21.2, cx + 5.5, 24.8, 0.6), "stripe")
    return c


def coral_fang():
    c = Canvas(24, 46)
    cx = 12
    c.paint(c.rect(cx - 3, 0, cx + 3, 3.5), "coral")
    c.paint(c.disk(cx - 1.5, 1.8, 0.8) | c.disk(cx + 1.6, 2.4, 0.7), "inkIn")
    c.paint(c.rect(cx - 2, 3.5, cx + 2, 12), "teal")
    for y in (5, 7.5, 10):
        c.paint(c.rect(cx - 2.4, y, cx + 2.4, y + 0.8), "teal")
    c.paint(c.rect(cx - 5.5, 12, cx + 5.5, 15.5), "coral")
    c.paint(c.disk(cx + 4.5, 15.5, 2.6), "shell")
    c.paint(c.line(cx + 4.5, 13.4, cx + 4.5, 17.6, 0.6) | c.line(cx + 3, 14, cx + 3.6, 17, 0.5), "stripe")
    # coral blade: tapered, tip up
    c.paint(c.poly([(cx - 3.5, 15.5), (cx + 3.5, 15.5), (cx + 3, 30), (cx + 1, 40), (cx - 1, 46), (cx - 3, 36)]), "coral")
    for x, y in ((cx, 20), (cx + 1, 26), (cx - 1, 31), (cx + 0.5, 36), (cx - 1.5, 23)):
        c.paint(c.disk(x, y, 0.75), "inkIn")
    # coral branches (right edge) and bone teeth (left edge)
    for y, l in ((21, 5), (29, 4.5), (36, 3.5)):
        c.paint(c.path([(cx + 2.5, y), (cx + 2.5 + l, y + l * 0.8)], 1.4), "coral")
        c.paint(c.path([(cx + 2.5 + l * 0.55, y + l * 0.45), (cx + 2.5 + l * 0.9, y + l * 0.2)], 1.2), "coral")
    for y in range(18, 40, 4):
        t = (y - 18) / 22
        x0 = cx - 3.4 + t * 1.6
        c.paint(c.poly([(x0, y), (x0, y + 2.6), (x0 - 2.8, y + 0.6)]), "bone")
    return c


def barnacle_crusher():
    c = Canvas(28, 44)
    cx = 14
    c.paint(c.rect(cx - 3.5, 0, cx + 3.5, 3.5), "stone")
    c.paint(c.rect(cx - 2.8, 3.5, cx + 2.8, 5.5), "rust")
    c.paint(c.rect(cx - 2, 5.5, cx + 2, 22), "iron")
    for y in range(8, 20, 2):
        c.paint(c.rect(cx - 2.4, y, cx + 2.4, y + 1.2), "teal")
    c.paint(c.rect(cx - 3.2, 21, cx + 3.2, 25), "rust")
    c.paint(c.disk(cx - 1.8, 23, 0.6) | c.disk(cx + 1.8, 23, 0.6), "iron")
    # stone head with chipped corners
    c.paint(c.poly([(2, 27), (4, 25), (24, 25), (26, 27.5), (26, 41), (23.5, 43.5), (4, 43.5), (2, 41)]), "stone")
    c.paint(c.line(6, 37, 9, 33, 0.7) | c.line(18, 41, 21, 38, 0.7) | c.line(20, 29, 22.5, 31, 0.7), "inkIn")
    c.paint(c.rect(cx - 3, 25, cx + 3, 43.5), "rust")
    for y in (27, 34, 41):
        c.paint(c.disk(cx - 1.6, y, 0.8) | c.disk(cx + 1.6, y, 0.8), "iron")
    for x, y in ((5.5, 39.5), (8.5, 37), (5, 35), (20.5, 30), (23, 33), (19.5, 34.5)):
        c.paint(c.disk(x, y, 1.6), "barn")
        c.paint(c.disk(x, y, 0.55), "inkIn")
    for x, y, r in ((4.5, 29.5, 1.6), (22.5, 40.5, 1.5), (9, 42, 1.2), (18.5, 27, 1.2)):
        c.paint(c.disk(x, y, r) & (c.g == "stone"), "moss")
    return c


def cursed_pirate_hook():
    c = Canvas(24, 46)
    cx = 13
    c.paint(c.rect(cx - 3.5, 0, cx + 3.5, 4), "iron")
    c.paint(c.disk(cx - 2, 2, 0.6) | c.disk(cx + 2, 2, 0.6), "rust")
    c.paint(c.rect(cx - 2.6, 4, cx + 2.6, 15), "cloth")
    for y in (6.5, 10, 13):
        c.paint(c.line(cx - 2.6, y, cx + 2.6, y + 1.2, 0.7), "inkIn")
    c.paint(c.poly([(cx + 2.6, 8), (cx + 5, 6.5), (cx + 4, 9.5), (cx + 2.6, 10.5)]), "cloth")
    c.paint(c.rect(cx - 3.8, 15, cx + 3.8, 23), "rust")
    c.paint(c.disk(cx - 3, 16.2, 0.6) | c.disk(cx + 3, 16.2, 0.6) | c.disk(cx - 3, 21.8, 0.6) | c.disk(cx + 3, 21.8, 0.6), "iron")
    c.paint(c.diamond(cx, 19, 2.3), "inkIn")
    c.paint(c.diamond(cx, 19, 1.6), "glow")
    c.paint(c.rect(cx - 2.2, 23, cx + 2.2, 31), "rust")
    # the hook: thick arc over the top, thinning to a point that hangs down on the left
    c.paint(c.ring(cx - 4.5, 31, 2.4, 6.8, 0, 180), "rust")
    c.paint(c.poly([(cx - 11.3, 31), (cx - 6.9, 31), (cx - 9, 24), (cx - 10.5, 26.5)]), "rust")
    c.paint(c.ring(cx - 4.5, 31, 5.4, 6.8, 20, 160) & (c.g == "rust"), "iron")
    return c


def nautilus_chakram():
    c = Canvas(34, 34)
    cx = cy = 17
    # teal blades growing out of the ring, curving clockwise to a point
    def P(r, a):
        return (cx + math.cos(math.radians(a)) * r, cy + math.sin(math.radians(a)) * r)
    for a in (30, 120, 210, 300):
        pts = [P(10, a + 4), P(13.6, a - 4), P(15.8, a - 20), P(16.6, a - 42), P(13.2, a - 30), P(11, a - 26), P(10, a - 30)]
        c.paint(c.poly(pts), "crystal")
    c.paint(c.ring(cx, cy, 7.5, 11), "bronze")
    c.paint(c.ring(cx, cy, 8.6, 9.4), "woodD")
    for a in (90, 180, 270, 0):
        r = math.radians(a)
        c.paint(c.diamond(cx + math.cos(r) * 9.3, cy + math.sin(r) * 9.3, 1.8), "gold")
    # nautilus shell at the upper right with orange stripes
    sx, sy = cx + 8, cy + 8
    c.paint(c.disk(sx, sy, 6.8), "cream")
    spiral = []
    for i in range(60):
        t = i / 59
        a = math.radians(90 + t * 660)
        r = 6.2 - t * 5.4
        spiral.append((sx + math.cos(a) * r, sy + math.sin(a) * r))
    c.paint(c.path(spiral, 1.1), "stripe")
    for a in (20, 110, 200, 290):
        r = math.radians(a)
        c.paint(c.line(sx + math.cos(r) * 4.4, sy + math.sin(r) * 4.4, sx + math.cos(r) * 6.6, sy + math.sin(r) * 6.6, 0.8), "stripe")
    return c


def urchin_mace():
    c = Canvas(30, 46)
    cx, hy = 15, 34
    c.paint(c.rect(cx - 3, 0, cx + 3, 3.5), "bronze")
    c.paint(c.disk(cx, 1.8, 1.4), "shell")
    c.paint(c.rect(cx - 2, 3.5, cx + 2, 21), "teal")
    for y in range(5, 20, 2):
        c.paint(c.rect(cx - 2.4, y, cx + 2.4, y + 0.8), "teal")
    c.paint(c.rect(cx - 3.5, 21, cx + 3.5, 25), "bronze")
    c.paint(c.diamond(cx, 23, 1.2), "gold")
    for i in range(12):
        a = math.radians(i * 30 + 8)
        tip = (cx + math.cos(a) * 13.5, hy + math.sin(a) * 12)
        b1 = (cx + math.cos(a - 0.28) * 7, hy + math.sin(a - 0.28) * 7)
        b2 = (cx + math.cos(a + 0.28) * 7, hy + math.sin(a + 0.28) * 7)
        c.paint(c.poly([tip, b1, b2]), "crystal")
    c.paint(c.disk(cx, hy, 8), "purple")
    for x, y in ((cx - 3, hy + 3), (cx + 3, hy - 1), (cx - 1, hy - 4), (cx + 4, hy + 4), (cx - 5, hy - 1), (cx + 1, hy + 1)):
        c.paint(c.disk(x, y, 0.8), "glow")
    return c


def tidebreaker_anchor():
    c = Canvas(34, 40)
    cx = 17
    # arms (bottom arc) with flukes
    c.paint(c.ring(cx, 16, 9, 12.5, 195, 345), "stone")
    for s in (-1, 1):
        x = cx + s * 11
        c.paint(c.poly([(x - s * 2.5, 12), (x + s * 3.5, 11), (x + s * 2.5, 19.5)]), "stone")
        c.paint(c.diamond(x + s * 0.5, 12.5, 1.4), "bronze")
    c.paint(c.rect(cx - 2.5, 5, cx + 2.5, 33), "stone")
    c.paint(c.diamond(cx, 5.5, 3.2), "bronze")
    c.paint(c.diamond(cx, 5.5, 1.3), "gold")
    for y0 in (12, 19):
        c.paint(c.rect(cx - 3.2, y0, cx + 3.2, y0 + 2.4), "teal")
        c.paint(c.diamond(cx, y0 + 1.2, 1), "gold")
    # stock (crossbar) with bronze caps, ring on top
    c.paint(c.rect(cx - 8, 26, cx + 8, 29), "stone")
    c.paint(c.rect(cx - 10, 25.5, cx - 7.5, 29.5) | c.rect(cx + 7.5, 25.5, cx + 10, 29.5), "bronze")
    c.paint(c.rect(cx - 3.2, 25.5, cx + 3.2, 29.5), "teal")
    c.paint(c.diamond(cx, 27.5, 1), "gold")
    c.paint(c.ring(cx, 35, 2, 4.2), "bronze")
    # rope wrapped round the shank
    c.paint(c.path([(cx + 2.5, 31), (cx - 3, 23), (cx + 3, 16), (cx - 3, 9), (cx - 6, 7)], 1.3), "rope")
    c.paint(c.path([(cx - 6, 7), (cx - 9, 9), (cx - 8, 12)], 1.3), "rope", under=True)
    return c


def manta_ray_blade():
    c = Canvas(40, 32)
    cx = 20
    # wings: navy top, teal blade edge underneath, curving down to the tips
    for s in (-1, 1):
        # one big swept wing: navy at the root, the lower half a teal blade that curls down to a point
        top = [(cx + s * 3, 21), (cx + s * 8, 25), (cx + s * 13, 25.5), (cx + s * 17, 23), (cx + s * 19.3, 17.5), (cx + s * 19.6, 9), (cx + s * 19, 3)]
        bot = [(cx + s * 17, 7), (cx + s * 15.5, 11.5), (cx + s * 12, 14.5), (cx + s * 7, 15.5), (cx + s * 3, 14)]
        c.paint(c.poly(top + bot), "crystal")
        inner = [(cx + s * 3, 21), (cx + s * 8, 25), (cx + s * 13, 25.5), (cx + s * 16.5, 22.8), (cx + s * 17.8, 18.5),
                 (cx + s * 14, 18.6), (cx + s * 9, 19), (cx + s * 3, 17.5)]
        c.paint(c.poly(inner), "navy")
        c.paint(c.ring(cx + s * 11, 21.5, 1.2, 2.2, 0, 300) & (c.g == "navy"), "glow")
        c.paint(c.path([(cx + s * 16.5, 22.5), (cx + s * 17.8, 18.5)], 1.2), "gold")
    # body / head with horns and eyes
    c.paint(c.poly([(cx, 26), (cx - 4, 21), (cx - 3, 15), (cx, 12), (cx + 3, 15), (cx + 4, 21)]), "navy")
    c.paint(c.path([(cx - 3, 23), (cx - 5, 27), (cx - 4, 29)], 1.4) | c.path([(cx + 3, 23), (cx + 5, 27), (cx + 4, 29)], 1.4), "navy")
    c.paint(c.rect(cx - 2.8, 19.5, cx - 1.2, 20.6) | c.rect(cx + 1.2, 19.5, cx + 2.8, 20.6), "white")
    c.paint(c.diamond(cx, 16.5, 1.8), "gold")
    c.paint(c.rect(cx - 2, 10, cx + 2, 12.5), "gold")
    c.paint(c.rect(cx - 1.6, 2, cx + 1.6, 10), "teal")
    for y in (4, 6.5, 8.5):
        c.paint(c.rect(cx - 2, y, cx + 2, y + 0.8), "teal")
    c.paint(c.diamond(cx, 1.6, 2), "gold")
    return c


def jellyfish_core():
    c = Canvas(30, 38)
    cx = 15
    for i, x in enumerate((6, 10.5, 15, 19.5, 24)):
        y1 = 19
        y0 = 7 if i % 2 == 0 else 9
        sway = 1 if i % 2 else -1
        c.paint(c.path([(x, y1), (x + sway, (y0 + y1) / 2), (x, y0 + 2)], 2.2), "teal")
        c.paint(c.rect(x - 1.4, 13, x + 1.4, 14), "gold")
        c.paint(c.poly([(x, y0 - 3.5), (x - 1.8, y0 + 0.5), (x, y0 + 2.5), (x + 1.8, y0 + 0.5)]), "crystal")
    c.paint(c.disk(cx, 21, 11.5, sy=1.05) & (c.Y >= 20), "purple")
    c.paint(c.disk(cx, 21, 8, sy=1.0) & (c.Y >= 21), "crystalV")
    c.paint(c.ring(cx - 4, 25, 1.4, 2.4, 0, 270) | c.ring(cx + 4, 25, 1.4, 2.4, 270, 180), "glow")
    c.paint(c.rect(3, 18.5, 27, 21), "gold")
    for x in (7, 15, 23):
        c.paint(c.diamond(x, 19.7, 1.2), "gem")
    c.paint(c.poly([(cx, 37.5), (cx - 2.6, 33), (cx, 30.5), (cx + 2.6, 33)]), "crystal")
    c.paint(c.rect(cx - 2.6, 31, cx + 2.6, 32), "gold")
    return c


def sea_serpent_whip():
    c = Canvas(34, 42)
    hx = 8
    c.paint(c.rect(hx - 2.5, 0, hx + 2.5, 3.5), "bronze")
    c.paint(c.disk(hx, 1.8, 1.3), "shell")
    c.paint(c.rect(hx - 1.8, 3.5, hx + 1.8, 13), "woodD")
    c.paint(c.rect(hx - 2.6, 12, hx + 2.6, 15), "bronze")
    # spiral body: from the handle, out to the right and coiling round inward, head at the end
    pts = []
    for i in range(46):
        t = i / 45
        a = math.radians(200 - t * 560)
        r = 13.5 - t * 7.5
        pts.append((19 + math.cos(a) * r, 25 + math.sin(a) * r))
    pts = [(hx, 15), (hx + 1, 17)] + pts
    n = len(pts)
    for i in range(n - 1):
        w = 4.2 - 1.8 * (i / n)
        c.paint(c.line(*pts[i], *pts[i + 1], w), "teal")
    for i in range(4, n - 2, 4):
        c.paint(c.diamond(*pts[i], 0.9), "gem")
    for i in range(6, n - 3, 4):
        x, y = pts[i]
        nx, ny = pts[i + 1][0] - x, pts[i + 1][1] - y
        L = math.hypot(nx, ny) or 1
        ox, oy = ny / L, -nx / L
        c.paint(c.poly([(x + ox * 1.8, y + oy * 1.8), (x + ox * 3.8 + nx * 0.6, y + oy * 3.8 + ny * 0.6), (x + nx * 1.4, y + ny * 1.4)]), "gold", under=True)
    hxp, hyp = pts[-1]
    k = 1.4
    c.paint(c.poly([(hxp - 3 * k, hyp - 2 * k), (hxp + 4 * k, hyp - 1 * k), (hxp + 5 * k, hyp + 2 * k), (hxp - 1 * k, hyp + 3.5 * k), (hxp - 3 * k, hyp + 2 * k)]), "navy")
    c.paint(c.poly([(hxp - 1 * k, hyp + 3.3 * k), (hxp + 1 * k, hyp + 6 * k), (hxp + 2 * k, hyp + 3 * k)]), "gold")
    c.paint(c.disk(hxp + 1.5 * k, hyp + 1 * k, 0.9), "glow")
    c.paint(c.poly([(hxp + 2 * k, hyp - 1.2 * k), (hxp + 4.5 * k, hyp - 1 * k), (hxp + 3 * k, hyp - 3.2 * k)]), "white")
    return c


def abyssal_trident():
    c = Canvas(28, 48)
    cx = 14
    c.paint(c.diamond(cx, 2.4, 2.6), "gold")
    c.paint(c.diamond(cx, 2.4, 1.2), "gem")
    c.paint(c.rect(cx - 1.4, 4, cx + 1.4, 30), "navy")
    for y in (9, 15, 21):
        c.paint(c.rect(cx - 0.5, y, cx + 0.5, y + 1.5), "glowV")
    for y0 in (5, 26):
        c.paint(c.rect(cx - 2.4, y0, cx + 2.4, y0 + 2.2), "gold")
    # purple coral at the head
    for s in (-1, 1):
        c.paint(c.path([(cx + s * 2, 29), (cx + s * 7, 32), (cx + s * 9, 36)], 1.3), "purple")
        c.paint(c.path([(cx + s * 6, 31.5), (cx + s * 8, 30)], 1.2), "purple")
    # head plate + prongs (teal to violet crystal)
    c.paint(c.diamond(cx, 32.5, 4.2), "navy")
    c.paint(c.diamond(cx, 32.5, 1.8), "glowV")
    c.paint(c.rect(cx - 7, 34, cx + 7, 36), "gold")
    c.paint(c.poly([(cx, 48), (cx - 2, 41), (cx - 1.4, 36), (cx + 1.4, 36), (cx + 2, 41)]), "crystal")
    for s in (-1, 1):
        x = cx + s * 6
        c.paint(c.poly([(x + s * 1.2, 46), (x - s * 1.6, 40), (x - s * 0.8, 36), (x + s * 1.4, 36), (x + s * 2, 41)]), "crystalV")
        c.paint(c.poly([(x + s * 1.4, 38.5), (x + s * 3.6, 37), (x + s * 2, 40.5)]), "crystalV")
    return c


def leviathan_fang():
    c = Canvas(32, 48)
    cx = 13
    c.paint(c.diamond(cx, 2.3, 2.6), "gold")
    c.paint(c.diamond(cx, 2.3, 1.2), "gem")
    c.paint(c.rect(cx - 1.8, 4, cx + 1.8, 13), "teal")
    for y in (6, 8.5, 11):
        c.paint(c.rect(cx - 2.2, y, cx + 2.2, y + 0.8), "teal")
    # bone guard with claws, coral + crystals behind
    for s in (-1, 1):
        c.paint(c.path([(cx + s * 3, 15.5), (cx + s * 7.5, 18), (cx + s * 9.5, 21.5)], 1.4), "coralO")
        c.paint(c.path([(cx + s * 7.5, 18), (cx + s * 9.5, 17)], 1.2), "coralO")
        c.paint(c.poly([(cx + s * 3, 16), (cx + s * 6, 20.5), (cx + s * 4.8, 15.5)]), "crystal")
    c.paint(c.rect(cx - 7, 13, cx + 7, 16.5), "bone")
    for x in (cx - 6, cx - 3, cx + 3, cx + 6):
        c.paint(c.poly([(x - 1, 13.2), (x + 1, 13.2), (x, 10)]), "bone")
    c.paint(c.diamond(cx, 14.8, 1.6), "gem")
    # the fang: wide at the guard, curving right to the tip
    # a wide fang: the back (left) edge bows out, the front edge curves in, meeting at a tip bent to the right
    back, front = [], []
    for i in range(15):
        t = i / 14
        y = 16.5 + t * 30.5
        bend = 15 * t ** 2.4
        wdt = 10 * (1 - t) ** 0.9 + 0.4
        bulge = 2.2 * math.sin(t * math.pi) * (1 - t)
        back.append((cx - 5 + bend - bulge, y))
        front.append((cx - 5 + bend + wdt, y - t * 3))
    c.paint(c.poly(back + front[::-1]), "bone")
    for i in range(2, 11, 2):
        x, y = back[i]
        c.paint(c.poly([(x + 0.5, y - 1.4), (x + 0.5, y + 2), (x - 3, y + 2.2)]), "bone")
    c.paint(c.path([(cx - 1, 19), (cx + 1.5, 23), (cx, 26), (cx + 2.5, 29.5), (cx + 5.5, 33), (cx + 8, 37)], 1.1), "teal")
    c.paint(c.ring(cx + 2.5, 24, 1, 2, 90, 360) & (c.g == "bone"), "teal")
    return c


def black_tide_singularity():
    c = Canvas(36, 36)
    cx = cy = 18
    c.paint(c.ellipse_band(cx, cy, 15.5, 6, 2.6, rot=28), "navy")
    c.paint(c.ellipse_band(cx, cy, 15.5, 6, 2.6, rot=-32), "navy")
    c.paint(c.disk(cx, cy, 7.2), "void")
    c.paint(c.disk(cx - 2.2, cy + 2.4, 1.4), "glowV")
    c.paint(c.ring(cx, cy, 6.6, 7.6), "purple")
    # front ring crosses over the core
    c.paint(c.ellipse_band(cx, cy, 15.5, 6, 2.6, rot=28) & (c.Y < cy - 1.5) & ~c.disk(cx, cy, 6.6), "navy")
    c.paint(c.ellipse_band(cx, cy, 13.8, 8.5, 2.2, rot=90), "navy")
    for rot in (28, -32):
        c.paint(c.ellipse_band(cx, cy, 15.5, 6, 0.8, rot=rot) & (c.g == "navy"), "glow")
    for x, y in ((cx + 13.5, cy + 7), (cx - 13.5, cy - 7), (cx - 13, cy + 8), (cx + 13, cy - 8), (cx, cy + 14), (cx, cy - 14)):
        c.paint(c.diamond(x, y, 2.3), "gold")
        c.paint(c.diamond(x, y, 1), "gem")
    return c


WEAPONS = {
    "DriftwoodHarpoon": driftwood_harpoon, "CoralFang": coral_fang, "BarnacleCrusher": barnacle_crusher,
    "CursedPirateHook": cursed_pirate_hook, "NautilusChakram": nautilus_chakram, "UrchinMace": urchin_mace,
    "TidebreakerAnchor": tidebreaker_anchor, "MantaRayBlade": manta_ray_blade, "JellyfishCore": jellyfish_core,
    "SeaSerpentWhip": sea_serpent_whip, "AbyssalTrident": abyssal_trident, "LeviathanFang": leviathan_fang,
    "BlackTideSingularity": black_tide_singularity,
}
ORDER = list(WEAPONS)


def collection():
    col = bpy.data.collections.get("Props_World3")
    if not col:
        col = bpy.data.collections.new("Props_World3")
        bpy.context.scene.collection.children.link(col)
    return col


def build(name, index=None):
    col = collection()
    i = ORDER.index(name) if index is None else index
    ob, n = build_mesh(name, WEAPONS[name](), (i * 3.2, 16, 0), col)
    return {"name": name, "boxes": n, "dims": [round(v, 2) for v in ob.dimensions]}


def build_all():
    return [build(n) for n in ORDER]
