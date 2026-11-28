"""petvox.py: voxel (brick pipeline) remakes of the in-game egg pets, built from their real Roblox meshes.

Owner 2026-11-12: "use the models we already have in the eggs to make their voxel version", same look as the voxel
eggs (assets/eggs/voxel/eggs_voxel.py: lihfolk-stud-voxel brick pipeline, Roblox square stud texture, brick_rig GLB).

Data:
  voxsrc/pet_parts.csv   one line per MeshPart (pet, part, meshId, MeshSize, Size, CFrame rel. to the model pivot,
                         colour, material, textured) - read from Studio (ReplicatedStorage.OrbitTraining.PetModels)
  voxsrc/meshes.pkl      {MeshSize key: [(cache id, verts, faces), ...]} from rbxmesh.index_cache (Studio's cache)
Grid: Roblox axes (x right, y up, z back, front = -z = LookVector), 1 brick = VOX studs, origin at the model pivot.
Usage in Blender (MCP):  import petvox as pv; pv.build('Phoenix')  -> out_<Pet>/<Pet>_rig.glb + render/<Pet>_tex.png
"""
import math
import os
import pickle
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.normpath(os.path.join(HERE, '..', '..'))
VS = os.path.join(ASSETS, 'pets', 'voxsrc')
OUTD = os.path.join(ASSETS, 'pets', 'voxel')
PACK = os.path.join(ASSETS, 'pipeline', 'lihfolk-stud-voxel', 'scripts')
if PACK not in sys.path:
    sys.path.insert(0, PACK)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import brick_rig  # noqa: E402
import rbxmesh  # noqa: E402

VOX = 0.125                     # studs per brick: ~25-50 bricks across a pet
SAT = 1.3                       # saturation boost


def hx(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def load_parts():
    pets = {}
    for line in open(os.path.join(VS, 'pet_parts.csv'), encoding='utf8'):
        c = line.strip().split(',')
        if len(c) < 13:
            continue
        cf = [float(x) for x in c[9].split()]
        pets.setdefault(c[0], []).append(dict(
            name=c[1], mesh=c[2], msize=np.array([float(x) for x in c[3:6]]), size=np.array([float(x) for x in c[6:9]]),
            pos=np.array(cf[:3]), rot=np.array(cf[3:]).reshape(3, 3), color=c[10], material=c[11], tex=c[12] == 'T'))
    return pets


_MESHES = None


def meshes():
    global _MESHES
    if _MESHES is None:
        _MESHES = pickle.load(open(os.path.join(VS, 'meshes.pkl'), 'rb'))
    return _MESHES


def part_tris(parts):
    """world triangles (studs, model space) per part. Mirrored twins share a MeshSize: hand them different cached
    meshes in order, and if the cache has only one, mirror it in X for the part on the other side."""
    M = meshes()
    used = {}
    out = []
    for p in parts:
        k = rbxmesh.key(p['msize'])
        cands = M.get(k, [])
        if not cands:
            out.append(None)
            continue
        i = used.get(k, 0)
        used[k] = i + 1
        _, V, F = cands[min(i, len(cands) - 1)]
        V = np.asarray(V, np.float64)
        V = V - (V.max(0) + V.min(0)) / 2
        V = V * (p['size'] / np.maximum(p['msize'], 1e-6))
        if i >= len(cands) and i > 0:   # second twin, only one cached mesh: mirror it
            V[:, 0] *= -1
        W = V @ p['rot'].T + p['pos']
        out.append((W, np.asarray(F)))
    return out


def _sample(W, F, step):
    """points covering every triangle with spacing <= step (barycentric grid per triangle)."""
    A, B, C = W[F[:, 0]], W[F[:, 1]], W[F[:, 2]]
    L = np.maximum(np.maximum(np.linalg.norm(B - A, axis=1), np.linalg.norm(C - B, axis=1)), np.linalg.norm(A - C, axis=1))
    n = np.clip(np.ceil(L / step).astype(int), 1, 200)
    pts = [A, B, C]
    for nn in np.unique(n):
        sel = n == nn
        if nn <= 1:
            continue
        ii, jj = np.meshgrid(np.arange(nn + 1), np.arange(nn + 1), indexing='ij')
        m = ii + jj <= nn
        u = (ii[m] / nn)[None, :, None]
        w = (jj[m] / nn)[None, :, None]
        a, b, c = A[sel][:, None], B[sel][:, None], C[sel][:, None]
        pts.append((a + (b - a) * u + (c - a) * w).reshape(-1, 3))
    return np.concatenate(pts)


def _dil(m):
    o = m.copy()
    for ax in range(3):
        for s in (1, -1):
            r = np.roll(m, s, axis=ax)
            sl = [slice(None)] * 3
            sl[ax] = 0 if s > 0 else -1
            r[tuple(sl)] = False
            o |= r
    return o


def voxelize(pet, vox=VOX, sym=True, recolor=None):
    """-> lo (grid origin, studs), lab (int16 part index per brick, -1 empty), parts"""
    parts = load_parts()[pet]
    tris = part_tris(parts)
    allp = np.concatenate([t[0] for t in tris if t is not None])
    lo = allp.min(0) - 2 * vox
    hi = allp.max(0) + 2 * vox
    if sym:  # centre x on the model pivot so the mirror is exact
        ext = max(abs(lo[0]), abs(hi[0]))
        lo[0], hi[0] = -ext, ext
    n = np.ceil((hi - lo) / vox).astype(int)
    if sym and n[0] % 2:
        n[0] += 1
        lo[0] = -n[0] * vox / 2
    lab = np.full(n, -1, np.int16)
    order = sorted(range(len(parts)), key=lambda i: -np.prod(parts[i]['size']))   # small details win
    for i in order:
        if tris[i] is None:
            continue
        P = _sample(tris[i][0], tris[i][1], vox * 0.45)
        idx = np.clip(np.floor((P - lo) / vox).astype(int), 0, n - 1)
        lab[idx[:, 0], idx[:, 1], idx[:, 2]] = i
    surf = lab >= 0
    # exterior flood fill from the border through empty cells; the rest is inside
    ext = np.zeros(n, bool)
    ext[0], ext[-1], ext[:, 0], ext[:, -1], ext[:, :, 0], ext[:, :, -1] = True, True, True, True, True, True
    ext &= ~surf
    while True:
        e2 = _dil(ext) & ~surf
        if (e2 == ext).all():
            break
        ext = e2
    inside = ~ext & ~surf
    # inside cells take the label of the nearest surface cell (grow labels inward)
    while inside.any():
        grown = False
        for ax in range(3):
            for s in (1, -1):
                r = np.roll(lab, s, axis=ax)
                m = inside & (r >= 0)
                if m.any():
                    lab[m] = r[m]
                    inside &= ~m
                    grown = True
        if not grown:
            break
    if sym:
        half = n[0] // 2
        right = lab[half:]                     # +x side is the reference
        lab[:half] = right[::-1]
    return lo, lab, parts


def keep_main(solid, min_bricks=12):
    """drop floating bits: keep 26-connected components with at least min_bricks bricks."""
    lab = np.zeros(solid.shape, np.int32)
    idx = np.argwhere(solid)
    seen = np.zeros(solid.shape, bool)
    keep = np.zeros(solid.shape, bool)
    offs = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0)]
    for start in map(tuple, idx):
        if seen[start]:
            continue
        stack = [start]
        seen[start] = True
        comp = []
        while stack:
            p = stack.pop()
            comp.append(p)
            for o in offs:
                q = (p[0] + o[0], p[1] + o[1], p[2] + o[2])
                if 0 <= q[0] < solid.shape[0] and 0 <= q[1] < solid.shape[1] and 0 <= q[2] < solid.shape[2] \
                        and solid[q] and not seen[q]:
                    seen[q] = True
                    stack.append(q)
        if len(comp) >= min_bricks:
            c = np.array(comp)
            keep[c[:, 0], c[:, 1], c[:, 2]] = True
    return keep


def colour(lab, parts, recolor=None):
    """kind (1 = solid, 2.. = one glow kind per neon colour) + colour per brick in 4 tones by job:
    light where the top is open, dark where the bottom is open, a darker seam where two parts meet."""
    solid = lab >= 0
    base = np.zeros(lab.shape + (3,))
    kind = np.zeros(lab.shape, np.int8)
    neon = {}
    for i, p in enumerate(parts):
        m = lab == i
        if not m.any():
            continue
        c = hx(p['color'])
        if recolor:
            c = recolor(p, c)
        base[m] = c
        if p['material'] == 'Neon':
            k = neon.setdefault(p['color'], 2 + len(neon))
            kind[m] = k
        else:
            kind[m] = 1
    up_open = solid & ~np.roll(solid, -1, axis=1)
    up_open[:, -1] = solid[:, -1]
    dn_open = solid & ~np.roll(solid, 1, axis=1)
    dn_open[:, 0] = solid[:, 0]
    mul = np.ones(lab.shape)
    mul[up_open] = 1.16
    mul[dn_open & ~up_open] = 0.72
    # seam: a solid brick whose neighbour below belongs to another part darkens (pack rule)
    below = np.roll(lab, 1, axis=1)
    seam = solid & (below >= 0) & (below != lab) & ~up_open
    mul[seam] *= 0.85
    glow = kind >= 2
    mul[glow] = 1.0
    grey = base.mean(-1, keepdims=True)
    base = np.clip(grey + (base - grey) * SAT, 0, 1)            # Roblox part colours read greyish in bricks
    col = np.clip(base * mul[..., None], 0, 1)
    return kind, col


def _paint_wings(body, wing, wing_edge, body_half):
    """for single textured meshes (Imp, Bat): body colour near the centre, membrane colour on the wings, a darker
    rim on the wing edge (bricks with an empty neighbour below)."""
    def post(kind, col, lob):
        n = kind.shape
        x = (lob[0] + .5 + np.arange(n[0])) * VOX
        X = np.broadcast_to(x[:, None, None], n)
        solid = kind > 0
        up = solid & ~np.roll(solid, -1, axis=1)
        dn = solid & ~np.roll(solid, 1, axis=1)
        tone = np.where(up, 1.16, np.where(dn, .72, 1.0))[..., None]
        isw = solid & (np.abs(X) > body_half)
        col[solid & ~isw] = (hx(body) * tone)[solid & ~isw]
        col[isw] = (hx(wing) * tone)[isw]
        col[isw & dn] = hx(wing_edge)
    return post


def auto_rig(spec):
    """region rig -> rig(X, Y, Z, solid) for export(). Bones use the names OrbitPetsClient animates:
    Body, Head, LegFL/FR/BL/BR (quadruped legs), FootL/R (biped / bird feet), ArmL/R, Wing1L/R (inner), Wing2L/R
    (outer), Tail1. spec keys (fractions of the pet's height H / length L / studs):
      legs: leg height (fraction of H) for 4 legs; feet: same for 2 feet; head: (front fraction of L, min height
      fraction of H, max half width in studs or None); tail: back fraction of L (above the legs);
      wings: body half width in studs (|x| beyond it = wing, outer half = Wing2), wing_min_y: min height fraction;
      arms: body half width in studs for arms (bipeds)."""
    def rig(X, Y, Z, solid):
        V = VOX
        ys, zs = Y[solid], Z[solid]
        y0, y1, z0, z1 = ys.min(), ys.max() + 1, zs.min(), zs.max() + 1
        H, L = y1 - y0, z1 - z0
        free = solid.copy()
        regions = []

        def take(name, m):
            m = m & free
            if m.sum() >= 4:
                regions.append((name, m))
                free[m] = False

        if 'head' in spec:
            hf, hy, hw = spec['head']
            m = (Z < z0 + hf * L) & (Y > y0 + hy * H)
            if hw:
                m &= np.abs(X) * V < hw
            take('Head', solid & m)
        if 'wings' in spec:
            bw = spec['wings'] / V
            ymin = y0 + spec.get('wing_min_y', 0) * H
            ax = np.abs(X)
            span = ax[solid].max()
            mid = bw + (span - bw) / 2
            for sd, sg in (('L', 1), ('R', -1)):
                side = (X * sg > 0) & (Y > ymin)
                take('Wing2' + sd, solid & side & (ax > mid))
                take('Wing1' + sd, solid & side & (ax > bw))
        if 'arms' in spec:
            bw = spec['arms'] / V
            for sd, sg in (('L', 1), ('R', -1)):
                take('Arm' + sd, solid & (X * sg > bw))
        if 'legs' in spec:
            lm = solid & (Y < y0 + spec['legs'] * H)
            zm = np.median(Z[lm]) if lm.any() else (z0 + z1) / 2
            for nm, zc, sg in (('LegFL', True, 1), ('LegFR', True, -1), ('LegBL', False, 1), ('LegBR', False, -1)):
                take(nm, lm & ((Z < zm) if zc else (Z >= zm)) & (X * sg >= 0))
        if 'feet' in spec:
            fm = solid & (Y < y0 + spec['feet'] * H)
            take('FootL', fm & (X >= 0))
            take('FootR', fm & (X < 0))
        if 'tail' in spec:
            take('Tail1', solid & (Z > z1 - spec['tail'] * L))
        body = free & solid
        bc = (X[body].mean(), Y[body].mean(), Z[body].mean()) if body.any() else (0, (y0 + y1) / 2, (z0 + z1) / 2)
        RIG = [('root', None, (0, y0, 0), (0, y0 + 1, 0)), ('Body', 'root', bc, (bc[0], bc[1] + 2, bc[2]))]
        ov = [(body, 'Body')]
        for name, m in regions:
            xs, yy, zz = X[m], Y[m], Z[m]
            if name == 'Head':
                piv = (0.0, yy.min() + 0.25 * (yy.max() - yy.min()), zz.max())
            elif name.startswith('Wing1') or name.startswith('Arm'):
                edge = np.abs(xs).min()
                piv = (np.sign(xs.mean()) * edge, yy.mean(), zz.mean())
            elif name.startswith('Wing2'):
                edge = np.abs(xs).min()
                piv = (np.sign(xs.mean()) * edge, yy.mean(), zz.mean())
            elif name.startswith('Leg') or name.startswith('Foot'):
                piv = (xs.mean(), yy.max(), zz.mean())
            elif name == 'Tail1':
                piv = (0.0, yy.mean(), zz.min())
            else:
                piv = (xs.mean(), yy.mean(), zz.mean())
            parent = 'Wing1' + name[-1] if name.startswith('Wing2') else 'Body'
            RIG.append((name, parent, piv, (piv[0], piv[1] + 2, piv[2])))
            ov.append((m, name))
        return RIG, ov
    return rig


QUAD = dict(legs=0.33, head=(0.3, 0.45, None), tail=0.16)
RIGS = {
    'Imp': dict(wings=0.62, wing_min_y=0.3, feet=0.2, head=(1.0, 0.72, 0.6)),
    'Bat': dict(wings=0.6, feet=0.15, head=(1.0, 0.7, 0.6)),
    'Angel': dict(wings=0.62, head=(1.0, 0.72, 0.55)),
    'Phoenix': dict(wings=0.62, feet=0.15, head=(0.32, 0.6, 0.6), tail=0.2),
    'DarkDragon': dict(wings=0.85, wing_min_y=0.45, legs=0.3, head=(0.22, 0.4, 0.8), tail=0.22),
    'Griffin': dict(wings=0.8, wing_min_y=0.4, legs=0.3, head=(0.28, 0.45, 0.8), tail=0.15),
    'Rumblepaw': dict(QUAD, head=(0.25, 0.2, None), tail=0.25),
    'Cerbero': dict(QUAD),
    'RockGolem': dict(QUAD, legs=0.28, head=(0.22, 0.2, None), tail=0.12),
    'EvilWolf': dict(QUAD, legs=0.25, head=(0.32, 0.55, None), tail=0.2),
    'Hellhound': dict(QUAD, tail=0.2),
    'CryptGolem': dict(arms=0.75, feet=0.28, head=(1.0, 0.72, 0.7)),
}


STYLE = {   # per pet: mirror, extra post pass
    'CryptGolem': dict(sym=False),
    'Griffin': dict(sym=False),
    'Imp': dict(post=_paint_wings('8e2f3a', 'c8465a', '5a1a26', 0.62)),
    'Bat': dict(post=_paint_wings('5e3f92', 'e27ad2', '7a3a8a', 0.6)),
}


def export(pet, rig=None, overrides=None, vox=VOX, sym=True, recolor=None, post=None, render=True):
    """voxelize, colour, rig, write out_<pet>/<pet>_rig.glb and a textured render. rig(X, Y, Z, solid) ->
    (RIG, overrides) in brick coords; default = one root bone. post(kind, col, lo) may edit the grids in place."""
    import bpy
    st = STYLE.get(pet, {})
    sym = st.get('sym', sym)
    post = post or st.get('post')
    lo, lab, parts = voxelize(pet, vox, sym)
    solid = keep_main(lab >= 0)
    lab[~solid] = -1
    kind, col = colour(lab, parts, recolor)
    if post:
        post(kind, col, lo / vox)
    out = os.path.join(OUTD, 'out_' + pet)
    os.makedirs(os.path.join(out, 'render'), exist_ok=True)
    lob = lo / vox                                 # brick units
    n = kind.shape
    if rig is None and pet in RIGS:
        rig = auto_rig(RIGS[pet])
    if rig:
        cx, cy, cz = (lob[k] + .5 + np.arange(n[k]) for k in range(3))
        X, Y, Z = np.meshgrid(cx, cy, cz, indexing='ij')
        RIG, ov = rig(X, Y, Z, kind > 0)
    else:
        RIG, ov = [('root', None, (0, 0, 0), (0, n[1], 0)), ('Body', 'root', (0, 0, 0), (0, n[1] / 2, 0))], []
    brick_rig.S = vox
    brick_rig.UVD = 16.0
    brick_rig.verify = lambda *a, **k: True
    kinds = ('objects', 'meshes', 'materials', 'images', 'armatures', 'cameras', 'lights', 'worlds', 'actions', 'textures')
    before = {k: set(getattr(bpy.data, k)) for k in kinds}
    win = bpy.context.window
    old = win.scene if win else bpy.context.scene
    temp = bpy.data.scenes.new('PetVox_' + pet)
    if win:
        win.scene = temp
    try:
        brick_rig.export(pet, out, lob, kind, col, RIG, ov, glow=None, pose={}, render=False)
        for o in list(temp.objects):
            bpy.data.objects.remove(o)
        if render:
            ev = os.path.join(ASSETS, 'eggs', 'voxel')
            if ev not in sys.path:
                sys.path.insert(0, ev)
            import eggs_voxel
            eggs_voxel._render(os.path.join(out, pet + '_rig.glb'), os.path.join(out, 'render', pet + '_tex.png'))
    finally:
        if win:
            win.scene = old
        bpy.data.scenes.remove(temp)
        for k in kinds:
            coll = getattr(bpy.data, k)
            for d in [d for d in coll if d not in before[k]]:
                try:
                    coll.remove(d)
                except Exception:
                    pass
    return dict(pet=pet, bricks=int((kind > 0).sum()), grid=list(n), out=out,
                glow_kinds=int(kind.max()) - 1 if kind.max() > 1 else 0)


def bone_map(pet, path=None, px=6):
    """debug image: front view (left) and side view (right) of the brick grid coloured by bone."""
    import bpy
    st = STYLE.get(pet, {})
    lo, lab, parts = voxelize(pet, VOX, st.get('sym', True))
    solid = keep_main(lab >= 0)
    lob = lo / VOX
    n = solid.shape
    cx, cy, cz = (lob[k] + .5 + np.arange(n[k]) for k in range(3))
    X, Y, Z = np.meshgrid(cx, cy, cz, indexing='ij')
    RIG, ov = auto_rig(RIGS[pet])(X, Y, Z, solid)
    L = np.full(n, -1)
    names = [r[0] for r in RIG]
    for m, b in ov:
        L[m & solid] = names.index(b)
    pal = np.array([[.5, .5, .5], [.85, .85, .85], [.95, .3, .3], [.3, .8, .3], [.3, .4, .95], [.95, .85, .2], [.8, .3, .9],
                    [.2, .9, .9], [1, .6, .2], [.5, .25, .1], [.1, .5, .3], [.6, .6, 1], [1, .7, .8], [.4, .1, .5]])

    def proj(axis_order):
        # front: look along +z (first solid from z=0); side: look along -x (first from x max)
        if axis_order == 'front':
            idx = np.where(solid.any(2), solid.argmax(2), -1)                      # (x, y)
            img = np.zeros((n[1], n[0], 3))
            for x in range(n[0]):
                for y in range(n[1]):
                    if idx[x, y] >= 0:
                        img[n[1] - 1 - y, x] = pal[L[x, y, idx[x, y]] % len(pal)]
        else:
            fl = solid[::-1]
            idx = np.where(fl.any(0), fl.argmax(0), -1)                              # (y, z)
            img = np.zeros((n[1], n[2], 3))
            for y in range(n[1]):
                for z in range(n[2]):
                    if idx[y, z] >= 0:
                        img[n[1] - 1 - y, z] = pal[L[n[0] - 1 - idx[y, z], y, z] % len(pal)]
        return img
    a, b = proj('front'), proj('side')
    h = max(a.shape[0], b.shape[0])
    img = np.zeros((h, a.shape[1] + 2 + b.shape[1], 3)) + .15
    img[:a.shape[0], :a.shape[1]] = a
    img[:b.shape[0], a.shape[1] + 2:] = b
    img = img.repeat(px, 0).repeat(px, 1)
    H, W = img.shape[:2]
    path = path or os.path.join(OUTD, 'out_' + pet, 'render', pet + '_bones.png')
    im = bpy.data.images.new('bones_' + pet, W, H)
    rgba = np.concatenate([img[::-1], np.ones((H, W, 1))], 2).astype(np.float32)
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw = path
    im.file_format = 'PNG'
    im.save()
    bpy.data.images.remove(im)
    return {r[0]: int((L == i).sum()) for i, r in enumerate(RIG)}
