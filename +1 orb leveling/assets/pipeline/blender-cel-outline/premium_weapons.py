"""premium_weapons.py: Boss Shop premium weapons (Pyroclast Blade, Astral Scythe) in the house style
(voxel blocks, flat cartoon colours, black inverted-hull outline), traced from the owner's concept sheets (front view)
into a voxel grid (pyro_trace.json / astral_trace.json, made by trace.py from the sheets).
Each grid cell is a column through the weapon: thin at the silhouette rim, chunky in the core (stepped like the
concept), gold trims and glowing lava / astral energy stand a little proud. ONE welded surface mesh (front/back faces
greedy-merged per colour, only exposed side faces), so the outline hull has no seams and the tri count stays low.
Tip at +Z, handle at the bottom, flat faces toward +-Y (same as weapons_world1).
Usage inside Blender:
    import sys, importlib
    sys.path.append(r"<blender-cel-outline folder>")
    import blockpet as bp, premium_weapons as pw; importlib.reload(bp); importlib.reload(pw)
    result = pw.build_all()
"""
import json
import os

import bmesh
import bpy

import blockpet as bp

VAULT = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\weapons\premium"
OUTLINE = 0.045

SPECS = {
    "PyroclastBlade": {
        "json": "pyro_trace.json", "height": 3.6, "origin": None, "location": (44, 0, 0),
        "gold": {"#e3a344", "#a8662a", "#ffd27a"}, "glow": {"#f07a1e", "#ffc531", "#fff09a"},
    },
    "AstralScythe": {
        "json": "astral_trace.json", "height": 3.5, "origin": "shaft", "location": (49, 0, 0),
        "gold": {"#f2c35e", "#b87a2e", "#fff0b8"}, "glow": {"#9a6cf0", "#4a6ef0", "#cdb4ff", "#ffffff"},
    },
}

DEPTH = {1: 0.10, 2: 0.15, 3: 0.20, 4: 0.24}
DEPTH_CORE = 0.27


def _grid(name):
    s = SPECS[name]
    d = json.load(open(os.path.join(VAULT, s["json"])))
    g, dist, pal = d["grid"], d["dist"], d["palette"]
    gh, gw = len(g), len(g[0])
    c = s["height"] / gh
    k = s["height"] / 3.6
    proud = set(d.get("proud", [])) | s["gold"] | s["glow"]
    if s["origin"] == "shaft":  # handle column = mean column of the bottom 15% rows
        cols = [i for j in range(int(gh * 0.85), gh) for i in range(gw) if g[j][i] >= 0]
        origin = sum(cols) / max(1, len(cols))
    else:
        origin = (gw - 1) / 2
    half = [[0.0] * gw for _ in range(gh)]
    for j in range(gh):
        for i in range(gw):
            if g[j][i] < 0:
                continue
            col = pal[g[j][i]]
            t = DEPTH.get(dist[j][i], DEPTH_CORE)
            if col in proud:
                t += 0.045
            half[j][i] = round(t * k / 2, 4)
    return g, pal, half, gh, gw, c, origin


def _surface(name):
    """quads (4 corners, colour) of the visible surface"""
    g, pal, half, gh, gw, c, origin = _grid(name)
    X = lambda i: (i - origin - 0.5) * c          # left edge of column i
    Z = lambda j: (gh - j) * c                    # top edge of row j (row 0 at the top)
    quads = []
    # front / back: greedy rectangles of the same colour + same depth
    used = [[False] * gw for _ in range(gh)]
    for j in range(gh):
        for i in range(gw):
            if g[j][i] < 0 or used[j][i]:
                continue
            key = (g[j][i], half[j][i])
            e = i
            while e + 1 < gw and not used[j][e + 1] and g[j][e + 1] >= 0 and (g[j][e + 1], half[j][e + 1]) == key:
                e += 1
            b = j
            while b + 1 < gh and all(not used[b + 1][x] and g[b + 1][x] >= 0 and (g[b + 1][x], half[b + 1][x]) == key
                                     for x in range(i, e + 1)):
                b += 1
            for y in range(j, b + 1):
                for x in range(i, e + 1):
                    used[y][x] = True
            x0, x1, z1, z0, h = X(i), X(e + 1), Z(j), Z(b + 1), key[1]
            col = pal[key[0]]
            quads.append(([(x0, h, z0), (x1, h, z0), (x1, h, z1), (x0, h, z1)], col, (0, 1, 0)))
            quads.append(([(x0, -h, z0), (x0, -h, z1), (x1, -h, z1), (x1, -h, z0)], col, (0, -1, 0)))
    # sides: where a column is thicker than its neighbour (or the neighbour is empty); runs along the same edge
    # line with the same colour and depth range are merged into one strip
    def hh(j, i):
        return half[j][i] if 0 <= j < gh and 0 <= i < gw and g[j][i] >= 0 else 0.0
    runs = {}
    for j in range(gh):
        for i in range(gw):
            if g[j][i] < 0:
                continue
            h, col = half[j][i], pal[g[j][i]]
            for dj, di in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                n = hh(j + dj, i + di)
                if n >= h:
                    continue
                for y0, y1 in ((n, h), (-h, -n)) if n > 0 else ((-h, h),):
                    if di:   # vertical edge line at x = column boundary, runs along j
                        key = ("x", di, i + (1 if di == 1 else 0), y0, y1, col)
                        runs.setdefault(key, []).append(j)
                    else:    # horizontal edge line at z = row boundary, runs along i
                        key = ("z", dj, j + (1 if dj == 1 else 0), y0, y1, col)
                        runs.setdefault(key, []).append(i)
    for key, idx in runs.items():
        axis, sgn, line, y0, y1, col = key
        idx.sort()
        start = prev = idx[0]
        for v in idx[1:] + [None]:
            if v is not None and v == prev + 1:
                prev = v
                continue
            if axis == "x":
                x = X(line)
                za, zb = Z(prev + 1), Z(start)
                quads.append(([(x, y0, za), (x, y0, zb), (x, y1, zb), (x, y1, za)], col, (sgn, 0, 0)))
            else:
                z = Z(line)
                xa, xb = X(start), X(prev + 1)
                quads.append(([(xa, y0, z), (xb, y0, z), (xb, y1, z), (xa, y1, z)], col, (0, 0, -sgn)))
            if v is not None:
                start = prev = v
    return quads


def build(name):
    s = SPECS[name]
    bp.remove_pet(name)
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    coll = bpy.data.collections.get("Props_Premium") or bpy.data.collections.new("Props_Premium")
    if coll.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(coll)
    quads = _surface(name)
    colors = list(dict.fromkeys(q[1] for q in quads))
    bm = bmesh.new()
    for corners, col, normal in quads:
        a, b2, c2 = corners[0], corners[1], corners[2]
        u = (b2[0] - a[0], b2[1] - a[1], b2[2] - a[2])
        v = (c2[0] - a[0], c2[1] - a[1], c2[2] - a[2])
        cr = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        if cr[0] * normal[0] + cr[1] * normal[1] + cr[2] * normal[2] < 0:
            corners = corners[::-1]
        f = bm.faces.new([bm.verts.new(v3) for v3 in corners])
        f.material_index = colors.index(col)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    body = bpy.data.objects.new(name, me)
    body["blockpet"] = name
    for col in colors:
        me.materials.append(bp._material(name, col))
    coll.objects.link(body)
    hme = me.copy()
    hme.name = name + "_Outline"
    hme.materials.clear()
    hb = bmesh.new()
    hb.from_mesh(hme)
    bmesh.ops.reverse_faces(hb, faces=hb.faces)
    hb.to_mesh(hme)
    hb.free()
    hull = bpy.data.objects.new(name + "_Outline", hme)
    hull["blockpet"] = name
    coll.objects.link(hull)
    mat = bpy.data.materials.get(name + "_OutlineMat") or bpy.data.materials.new(name + "_OutlineMat")
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.0
    mat.use_backface_culling = True
    hme.materials.append(mat)
    d = hull.modifiers.new("Fatten", 'DISPLACE')
    d.direction, d.mid_level, d.strength = 'NORMAL', 0.0, -OUTLINE
    hull.parent = body
    hull.visible_shadow = False
    body.location = s["location"]
    bpy.context.view_layer.update()
    xs, ys, zs = ([v.co[a] for v in me.vertices] for a in (0, 1, 2))
    return {"name": name, "tris": len(me.polygons) * 4, "faces": len(me.polygons), "materials": len(colors),
            "size": [round(max(a) - min(a), 2) for a in (xs, ys, zs)]}


def build_all():
    return {n: build(n) for n in SPECS}
