"""stud-animal-premium runner (headless Blender 4.2+ / 5.x).

    blender -b --factory-startup --python studanimal.py -- <animal.py> [all|render|anim|export] [outdir]
    (or: powershell -File scripts/run.ps1 <animal.py> [mode])

The animal file is written in ROBLOX space so numbers go straight into Studio:
    studs, Y up, ground at y = 0, the animal faces -Z (LookVector), its RIGHT side is +X, LEFT is -X.
It defines (see examples/capybara.py):
    NAME, PALETTE {key: 'RRGGBB'}, HRP = dict(pos=(0, y, 0), size=0.52),
    build(K)  -> K.part / K.sym / K.face   (every part = one Roblox Part)
    CLIPS {name: dict(length=1.0, loop=True, priority='Idle', keys=[(t, {part: dict(r=(rx,ry,rz deg), p=(x,y,z), ease='Linear')})])}
    PREVIEW = dict(yaw=35, pitch=12, shots=[('Idle', 0.5)])          (optional)

What it makes (outdir, default <animal dir>/out/<NAME>/):
    <NAME>_sheet.png   4 views + one pose per clip, stud overlay as in game
    <NAME>.blend       the scene (parts parented to joint empties; pose = empty transforms)
    <NAME>.json        parts, joints, clips (the contract)
    <NAME>_Build.luau  Studio Command Bar script: Parts + stud Textures + Motor6D + Humanoid + AnimSaves
    frames/<Clip>/     (mode anim) 12 fps frames -> run.ps1 turns them into <NAME>_<Clip>.gif
"""
import bpy, bmesh, math, json, os, sys, importlib.util
from mathutils import Matrix, Vector, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
STUD_PNG = os.path.normpath(os.path.join(HERE, '..', 'assets', 'stud_tile_4x4.png'))
TEMPLATE = os.path.join(HERE, 'BuildStudAnimal.luau')
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SRC = os.path.abspath(argv[0]); MODE = argv[1] if len(argv) > 1 else 'all'
spec = importlib.util.spec_from_file_location('animal', SRC); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
OUT = os.path.abspath(argv[2]) if len(argv) > 2 else os.path.join(os.path.dirname(SRC), 'out', C.NAME)
os.makedirs(OUT, exist_ok=True)

# Roblox (x, y, z) -> Blender (x, -z, y). Roblox front -Z becomes Blender +Y.
M = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
MT = M.transposed()
bl = lambda v: M @ Vector(v)


def rot_rbx(r):
    """CFrame.Angles(rx, ry, rz) in degrees = Rx * Ry * Rz (Roblox order)."""
    rx, ry, rz = (math.radians(a) for a in r)
    return (Matrix.Rotation(rx, 3, 'X') @ Matrix.Rotation(ry, 3, 'Y') @ Matrix.Rotation(rz, 3, 'Z'))


def lum(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


# ---------------------------------------------------------------- spec API
PARTS, BY = [], {}
HRP = dict(pos=(0, 1.5, 0), size=0.52); HRP.update(getattr(C, 'HRP', {}))


def part(name, size, pos, col, parent=None, pivot=None, rot=(0, 0, 0), weld=None, studs=True, spt=None, T=None, group=None):
    """One Roblox Part. parent=<part> -> Motor6D at pivot (default: this part's centre); weld=<part> -> rigid Weld.
    col = PALETTE key. rot = CFrame.Angles degrees. studs=False for face details (eyes, mouth, brows: never studded)."""
    assert name not in BY and name != 'HumanoidRootPart', 'duplicate part name ' + name
    assert (parent is None) != (weld is None), name + ': give exactly one of parent= (Motor6D) or weld='
    assert col in C.PALETTE, name + ': colour key not in PALETTE: ' + col
    d = dict(name=name, size=tuple(size), pos=tuple(pos), rot=tuple(rot), col=col, parent=parent, weld=weld,
             pivot=tuple(pivot) if pivot else tuple(pos), studs=studs, spt=spt, T=T, group=group)
    PARTS.append(d); BY[name] = d
    return d


def _mir(v):
    return (-v[0], v[1], v[2]) if v else v


def sym(name, size, pos, col, parent=None, pivot=None, rot=(0, 0, 0), weld=None, **kw):
    """Left/Right pair. Write the RIGHT side (+X); '{s}' in name / parent / weld becomes Right then Left."""
    out = []
    for s, flip in (('Right', False), ('Left', True)):
        f = lambda t, s=s: t.replace('{s}', s)
        p = pos if not flip else _mir(pos)
        pv = (pivot if not flip else _mir(pivot)) if pivot else None
        r = rot if not flip else (rot[0], -rot[1], -rot[2])
        out.append(part(f(name), size, p, col, parent=f(parent) if parent else None, pivot=pv, rot=r,
                        weld=f(weld) if weld else None, **kw))
    return out


def face(name, size, pos, col, on='Head', rot=(0, 0, 0)):
    """Face detail (eye white, pupil, glint, brow, mouth, nostril): no studs, welded to the head, group Face."""
    return part(name, size, pos, col, weld=on, rot=rot, studs=False, group='Face')


def face_sym(name, size, pos, col, on='Head', rot=(0, 0, 0)):
    return [face(name.replace('{s}', s), size, pos if s == 'Right' else _mir(pos), col, on,
                 rot if s == 'Right' else (rot[0], -rot[1], -rot[2])) for s in ('Right', 'Left')]


class K:   # what build(K) sees
    part, sym, face, face_sym = staticmethod(part), staticmethod(sym), staticmethod(face), staticmethod(face_sym)


C.build(K)

# ---------------------------------------------------------------- derived values (reference rules)
def corners(d):
    R = rot_rbx(d['rot']); s = d['size']
    return [Vector(d['pos']) + R @ Vector((sx * s[0] / 2, sy * s[1] / 2, sz * s[2] / 2))
            for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]


ALL = [c for d in PARTS for c in corners(d)]
LO = Vector((min(c.x for c in ALL), min(c.y for c in ALL), min(c.z for c in ALL)))
HI = Vector((max(c.x for c in ALL), max(c.y for c in ALL), max(c.z for c in ALL)))
HEIGHT = HI.y - LO.y
for d in PARTS:
    if d['spt'] is None:      # reference: 1.575 on everything, 1.24-1.35 on thin limb bits, 2.1 on the 7.5-stud giant
        d['spt'] = 2.1 if HEIGHT > 6.5 else (1.25 if max(d['size']) <= 0.45 else 1.575)
    if d['T'] is None:        # reference: 0.6, 0.8 on near-black parts, 0.7 on very pale parts
        L = lum(C.PALETTE[d['col']])
        d['T'] = 0.8 if L < 0.2 else (0.7 if L > 0.85 else 0.6)

JOINTS = [d for d in PARTS if d['parent']]
for d in JOINTS:
    assert d['parent'] == 'HumanoidRootPart' or (d['parent'] in BY and BY[d['parent']]['parent']), \
        d['name'] + ': a Motor6D parent must be HumanoidRootPart or another jointed part'
for d in PARTS:
    if d['weld']:
        assert d['weld'] in BY or d['weld'] == 'HumanoidRootPart', d['name'] + ': unknown weld target'
# order parents first
ORDER, seen = [], {'HumanoidRootPart'}
while len(ORDER) < len(JOINTS):
    n = len(ORDER)
    for d in JOINTS:
        if d['name'] not in seen and d['parent'] in seen:
            ORDER.append(d); seen.add(d['name'])
    assert len(ORDER) > n, 'joint cycle'
PIV = {'HumanoidRootPart': Vector(HRP['pos'])}
PIV.update({d['name']: Vector(d['pivot']) for d in JOINTS})
PARENT = {d['name']: d['parent'] for d in JOINTS}


def owner_joint(d):   # which joint empty carries this part
    if d['parent']: return d['name']
    t = d['weld']
    while t != 'HumanoidRootPart' and not BY[t]['parent']:
        t = BY[t]['weld']
    return t


# ---------------------------------------------------------------- Blender scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = bpy.data.collections.new(C.NAME); sc.collection.children.link(col)
img = bpy.data.images.load(STUD_PNG)
MATS = {}


def material(key, studs, T):
    k = (key, studs, round(T, 2))
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new('%s_%s%s' % (C.NAME, key, '_s%02d' % round(T * 100) if studs else '_plain'))
    if not m.node_tree: m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.6
    for nm in ('Specular IOR Level', 'Specular'):
        if nm in b.inputs: b.inputs[nm].default_value = 0.15
    rgb = nt.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = lin(C.PALETTE[key])
    if studs:   # Roblox Texture over the part: out = mix(base, tile.rgb, tile.alpha * (1 - Transparency))
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img; tex.interpolation = 'Linear'
        mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 1 - T
        nt.links.new(tex.outputs['Alpha'], mul.inputs[0])
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        nt.links.new(mul.outputs[0], mix.inputs['Factor'])
        nt.links.new(rgb.outputs[0], mix.inputs[6]); nt.links.new(tex.outputs['Color'], mix.inputs[7])
        nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    else:
        nt.links.new(rgb.outputs[0], b.inputs['Base Color'])
    MATS[k] = m
    return m


EMP = {}


def empty(name, parent):
    e = bpy.data.objects.new('J_' + name, None); e.empty_display_size = 0.15; col.objects.link(e)
    if parent: e.parent = EMP[parent]
    e.matrix_basis = Matrix.Translation(bl(PIV[name] - (PIV[parent] if parent else Vector())))
    EMP[name] = e; return e


empty('HumanoidRootPart', None)
for d in ORDER: empty(d['name'], d['parent'])
REST = {n: e.matrix_basis.copy() for n, e in EMP.items()}

FACES = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
TRIS = 0
for i, d in enumerate(PARTS):
    s = Vector(d['size']); e = 1e-4 * (i + 1)      # render-only anti z-fight: later parts a hair bigger
    me = bpy.data.meshes.new(d['name']); bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    loc = [Vector((sx * (s.x + e) / 2, sy * (s.y + e) / 2, sz * (s.z + e) / 2)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    vs = [bm.verts.new(M @ v) for v in loc]
    for fi in FACES:
        f = bm.faces.new([vs[j] for j in fi]); f.normal_update()
        if f.normal.dot(M @ (sum((loc[j] for j in fi), Vector()) / 4)) < 0: f.normal_flip()
        n = MT @ f.normal; ax = max(range(3), key=lambda a: abs(n[a])); a, b = [x for x in range(3) if x != ax]
        for l in f.loops:
            lv = MT @ l.vert.co
            l[uvl].uv = ((lv[a] + s[a] / 2) / d['spt'], (lv[b] + s[b] / 2) / d['spt'])
    bm.to_mesh(me); bm.free(); TRIS += 12
    me.materials.append(material(d['col'], d['studs'], d['T']))
    ob = bpy.data.objects.new(d['name'], me); col.objects.link(ob)
    j = owner_joint(d); ob.parent = EMP[j]
    ob.matrix_basis = Matrix.Translation(bl(Vector(d['pos']) - PIV[j])) @ (M @ rot_rbx(d['rot']) @ MT).to_4x4()

# ---------------------------------------------------------------- clips
EASE = {'Linear': lambda u: u, 'Constant': lambda u: 0.0, 'Sine': lambda u: 0.5 - 0.5 * math.cos(math.pi * u),
        'Cubic': lambda u: 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2}


def norm_clip(clip):
    """fills every key with every part the clip animates (identity where a key leaves it out)"""
    names = sorted({n for _, ps in clip['keys'] for n in ps}, key=lambda n: [d['name'] for d in ORDER].index(n) if n in PARENT else -1)
    for n in names: assert n in PARENT, 'clip animates %s, which is not a jointed part' % n
    keys = []
    for t, ps in sorted(clip['keys'], key=lambda k: k[0]):
        keys.append((t, {n: dict(r=tuple(ps.get(n, {}).get('r', (0, 0, 0))), p=tuple(ps.get(n, {}).get('p', (0, 0, 0))),
                                 ease=ps.get(n, {}).get('ease', clip.get('ease', 'Linear'))) for n in names}))
    return names, keys


CL = {name: norm_clip(c) for name, c in C.CLIPS.items()}


def xf(v):
    return Matrix.Translation(bl(v['p'])) @ (M @ rot_rbx(v['r']) @ MT).to_4x4()


def pose(clip, t):
    for n, e in EMP.items(): e.matrix_basis = REST[n].copy()
    if clip is None: return
    names, keys = CL[clip]
    t = max(keys[0][0], min(t, keys[-1][0]))
    for i in range(len(keys) - 1):
        (t0, a), (t1, b) = keys[i], keys[i + 1]
        if t <= t1 or i == len(keys) - 2:
            for n in names:
                u = 0 if t1 == t0 else (t - t0) / (t1 - t0)
                u = EASE.get(a[n]['ease'], EASE['Linear'])(max(0, min(1, u)))
                A, B = xf(a[n]), xf(b[n])
                q = A.to_quaternion().slerp(B.to_quaternion(), u)
                tr = A.to_translation().lerp(B.to_translation(), u)
                EMP[n].matrix_basis = REST[n] @ Matrix.Translation(tr) @ q.to_matrix().to_4x4()
            break


# ---------------------------------------------------------------- render
def setup_render():
    for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
        try: sc.render.engine = eng; break
        except TypeError: pass
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.resolution_x = sc.render.resolution_y = 640; sc.render.film_transparent = False
    w = bpy.data.worlds.new('W'); sc.world = w
    if not w.node_tree: w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.62, 0.80, 0.98, 1)   # light sky, like the reference
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); col.objects.link(sun)
    sun.data.energy = 3.2; sun.data.angle = math.radians(8)
    sun.rotation_euler = (math.radians(50), 0, math.radians(150))
    fill = bpy.data.objects.new('Fill', bpy.data.lights.new('Fill', 'SUN')); col.objects.link(fill)
    fill.data.energy = 0.8; fill.rotation_euler = (math.radians(65), 0, math.radians(-60))
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); col.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    return cam


def shoot(cam, path, yaw, pitch):
    """yaw 0 = looking at the animal's face; +yaw swings round to its right side"""
    ctr = bl((LO + HI) / 2); r = (HI - LO).length * 2.5
    y, p = math.radians(yaw), math.radians(pitch)
    # animal faces Blender +Y; camera in front = +Y side
    d = Vector((math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)))
    cam.location = ctr + d * r
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = max(HI - LO) * 1.25; cam.data.clip_end = r * 3
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    if getattr(C, 'PREVIEW', {}).get('grade', True): grade(path)


# The reference place's Lighting.ColorCorrection (Brightness 0.08, Contrast 0.20, Saturation 0.70) is a big part of the
# look: it turns #CF792D into a vivid orange on screen. The preview applies the same grade so the sheet matches the game.
CC = dict(brightness=0.08, contrast=0.20, saturation=0.70)


def grade(path):
    import numpy as np
    im = bpy.data.images.load(path); w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    c = a[..., :3] + CC['brightness']
    c = (c - 0.5) * (1 + CC['contrast']) + 0.5
    L = (c * np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)).sum(-1, keepdims=True)
    a[..., :3] = np.clip(L + (c - L) * (1 + CC['saturation']), 0, 1)
    im.pixels = a.ravel().tolist(); im.filepath_raw = path; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)


def sheet(paths, out, cols):
    import numpy as np
    ims = []
    for p in paths:
        im = bpy.data.images.load(p); w, h = im.size
        a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4); ims.append(a); bpy.data.images.remove(im)
    h, w = ims[0].shape[:2]; rows = (len(ims) + cols - 1) // cols
    big = np.ones((rows * h, cols * w, 4), dtype=np.float32); big[:] = ims[0][2, 2]   # empty cells = background
    for i, a in enumerate(ims):
        r, c = divmod(i, cols); big[(rows - 1 - r) * h:(rows - r) * h, c * w:(c + 1) * w] = a
    o = bpy.data.images.new('sheet', cols * w, rows * h, alpha=True); o.pixels = big.ravel().tolist()
    o.filepath_raw = out; o.file_format = 'PNG'; o.save()


def render_all():
    cam = setup_render(); R = os.path.join(OUT, 'render'); os.makedirs(R, exist_ok=True)
    PV = getattr(C, 'PREVIEW', {}); yaw, pitch = PV.get('yaw', 35), PV.get('pitch', 12)
    paths = []
    pose(None, 0)
    for nm, yw, pt in (('front', 0, 6), ('three_quarter', yaw, pitch), ('side', 90, 4), ('back', 180 - yaw, pitch)):
        p = os.path.join(R, nm + '.png'); shoot(cam, p, yw, pt); paths.append(p)
    shots = PV.get('shots') or [(n, (CL[n][1][len(CL[n][1]) // 2][0])) for n in CL]
    for clip, t in shots:
        pose(clip, t); p = os.path.join(R, 'pose_%s.png' % clip); shoot(cam, p, yaw, pitch); paths.append(p)
    pose(None, 0)
    sheet(paths, os.path.join(OUT, C.NAME + '_sheet.png'), 4)


def render_anim(fps=12):
    cam = setup_render(); PV = getattr(C, 'PREVIEW', {})
    sc.render.resolution_x = sc.render.resolution_y = 420
    for clip, (names, keys) in CL.items():
        d = os.path.join(OUT, 'frames', clip); os.makedirs(d, exist_ok=True)
        L = keys[-1][0]; n = max(2, round(L * fps))
        for f in range(n):
            pose(clip, L * f / n); shoot(cam, os.path.join(d, 'f%03d.png' % f), PV.get('yaw', 35), PV.get('pitch', 12))
    pose(None, 0)


# ---------------------------------------------------------------- export (Roblox contract)
r4 = lambda x: float('%.4f' % x) if abs(x) > 5e-5 else 0


def lua(v, ind=''):
    if isinstance(v, dict):
        items = ['%s\t%s = %s,' % (ind, k if k.isidentifier() else '["%s"]' % k, lua(x, ind + '\t')) for k, x in v.items()]
        return '{\n' + '\n'.join(items) + '\n' + ind + '}'
    if isinstance(v, (list, tuple)):
        if all(isinstance(x, (int, float, str, bool)) for x in v): return '{' + ', '.join(lua(x) for x in v) + '}'
        return '{\n' + '\n'.join('%s\t%s,' % (ind, lua(x, ind + '\t')) for x in v) + '\n' + ind + '}'
    if isinstance(v, bool): return 'true' if v else 'false'
    if v is None: return 'nil'
    if isinstance(v, str): return '"%s"' % v
    return repr(r4(v))


def export():
    parts = []
    for d in PARTS:
        R = rot_rbx(d['rot']); p = d['pos']
        cf = [p[0], p[1], p[2]] + [R[i][j] for i in range(3) for j in range(3)]
        e = dict(name=d['name'], size=list(d['size']), cf=cf, color=C.PALETTE[d['col']].upper(), studs=d['studs'])
        if d['studs']: e.update(spt=d['spt'], t=d['T'])
        if d['parent']: e.update(joint=d['parent'], pivot=list(d['pivot']))
        else: e.update(weld=d['weld'])
        parts.append(e)
    clips = {}
    for name, c in C.CLIPS.items():
        names, keys = CL[name]
        clips[name] = dict(loop=c.get('loop', True), priority=c.get('priority', 'Action'), animated=names,
                           keys=[dict(t=t, poses={n: list(v['r']) + list(v['p']) + [v['ease']] for n, v in ps.items()}) for t, ps in keys])
    hrp = dict(pos=list(HRP['pos']), size=HRP['size'])
    J = dict(name=C.NAME, height=r4(HEIGHT), hrp=hrp, hipHeight=r4(HRP['pos'][1] - HRP['size'] / 2),
             jointOrder=[[d['name'], d['parent']] for d in ORDER], parts=parts, clips=clips)
    json.dump(J, open(os.path.join(OUT, C.NAME + '.json'), 'w', encoding='utf8'), indent=1)
    src = open(TEMPLATE, encoding='utf8').read()
    marker = '--[[DATA]] nil'
    assert marker in src
    luau = src.replace(marker, lua(J)).replace('--[[NAME]]', C.NAME)
    open(os.path.join(OUT, C.NAME + '_Build.luau'), 'w', encoding='utf8').write(luau)
    return J


if MODE in ('all', 'render'): render_all()
if MODE in ('all', 'anim'): render_anim()
if MODE in ('all', 'export'): export()
pose(None, 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, C.NAME + '.blend'), compress=True)
if os.path.exists(os.path.join(OUT, C.NAME + '.blend1')): os.remove(os.path.join(OUT, C.NAME + '.blend1'))
n_stud = sum(1 for d in PARTS if d['studs'])
print('ANIMAL_RESULT', C.NAME, '%d parts (%d studded = %d Textures, %d face)' % (len(PARTS), n_stud, 6 * n_stud, len(PARTS) - n_stud),
      '%d joints' % len(ORDER), 'height %.2f studs' % HEIGHT, 'size %.2f x %.2f x %.2f' % tuple(HI - LO),
      'clips ' + ','.join(CL), 'out=' + OUT)
