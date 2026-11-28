"""voxel_optimize.py: trims voxel pets made of overlapping blocks (owner pets 2026-11-16).
remove_hidden_faces deletes faces fully inside another block of the same mesh; optimize_object also
merges doubles and dissolves coplanar same-material faces. Works on the mesh data in place: run on copies."""

import bpy, bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector

def _components(bm):
    comp = {}
    cid = 0
    for v in bm.verts:
        if v.index in comp: continue
        stack = [v]
        while stack:
            x = stack.pop()
            if x.index in comp: continue
            comp[x.index] = cid
            for e in x.link_edges: stack.append(e.other_vert(x))
        cid += 1
    return comp

def remove_hidden_faces(bm, push=0.002, shrink=0.12):
    """delete faces that sit fully inside another closed block of the same mesh (overlapping voxel blocks)"""
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    comp = _components(bm)
    faces_by = {}
    for f in bm.faces: faces_by.setdefault(comp[f.verts[0].index], []).append(f)
    trees, boxes = {}, {}
    for c, fs in faces_by.items():
        vs = sorted({v.index for f in fs for v in f.verts})
        idx = {vi: i for i, vi in enumerate(vs)}
        co = [bm.verts[vi].co.copy() for vi in vs]
        trees[c] = BVHTree.FromPolygons(co, [[idx[v.index] for v in f.verts] for f in fs])
        boxes[c] = (Vector([min(p[i] for p in co) for i in range(3)]), Vector([max(p[i] for p in co) for i in range(3)]))
    d = Vector((0.5771, 0.5774, 0.5776)).normalized()
    def inside(c, p):
        mn, mx = boxes[c]
        if any(p[i] < mn[i] - 1e-6 or p[i] > mx[i] + 1e-6 for i in range(3)): return False
        n, q = 0, p.copy()
        for _ in range(64):
            hit = trees[c].ray_cast(q, d)
            if hit[0] is None: break
            n += 1; q = hit[0] + d * 1e-5
        return n % 2 == 1
    def covered(c, p):
        return any(c2 != c and inside(c2, p) for c2 in trees)
    dead = []
    for f in bm.faces:
        c = comp[f.verts[0].index]
        cen = f.calc_center_median()
        pts = [cen] + [v.co.lerp(cen, shrink) for v in f.verts]
        if all(covered(c, p + f.normal * push) for p in pts):
            dead.append(f)
    bmesh.ops.delete(bm, geom=dead, context='FACES_ONLY')
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    return len(dead)

def optimize_object(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    before = sum(len(f.verts) - 2 for f in bm.faces)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
    removed = remove_hidden_faces(bm)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.0175, use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges, delimit={'MATERIAL'})
    after = sum(len(f.verts) - 2 for f in bm.faces)
    bm.to_mesh(o.data); o.data.update(); bm.free()
    return before, after, removed
