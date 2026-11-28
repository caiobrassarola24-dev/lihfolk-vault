"""weapons_world1.py: World 1 weapons in the house style (voxel, blocky, cartoon, black outline).
Weapons stand up: handle at the bottom, tip at +Z (= +Y "Blade up" in Roblox), flat faces toward +-Y, edge on -X.
Usage inside Blender:
    import sys, importlib
    sys.path.append(r"<folder of this file>")
    import blockpet as bp, weapons_world1 as ww; importlib.reload(bp); importlib.reload(ww)
    result = ww.build("RustyKnife")
"""
import blockpet as bp

P = bp.P
INK = bp.INK


def D(color, size, pos):
    """decal on both flat faces (rust, chips): thin, no outline"""
    x, y, z = pos
    return [P("Main", color, size, (x, y, z), outline=False), P("Main", color, size, (x, -y, z), outline=False)]


def rusty_knife():
    brass, brass_d, brass_l = "#d29a42", "#9c6a2a", "#f2c46a"
    leather, wrap = "#7e4c2e", "#4a2a1c"
    steel, steel_d, steel_l = "#a9adb8", "#6c7080", "#e2e6ee"
    rust, rust_d, rust_l = "#c4602c", "#8e3e1e", "#e08a48"
    t = 0.12  # blade thickness
    face = t / 2 + 0.006  # decals sit just off the flat faces
    parts = [
        # pommel + handle with leather wraps
        P("Main", brass, (0.36, 0.3, 0.16), (0, 0, 0.08)),
        P("Main", brass_d, (0.2, 0.32, 0.06), (0, 0, 0.0)),
        P("Main", leather, (0.24, 0.24, 0.62), (0, 0, 0.47)),
        P("Main", wrap, (0.28, 0.28, 0.07), (0, 0, 0.29)),
        P("Main", wrap, (0.28, 0.28, 0.07), (0, 0, 0.47)),
        P("Main", wrap, (0.28, 0.28, 0.07), (0, 0, 0.65)),
        # guard
        P("Main", brass, (0.82, 0.32, 0.14), (0, 0, 0.85)),
        P("Main", brass_d, (0.14, 0.34, 0.24), (-0.41, 0, 0.88)),
        P("Main", brass_d, (0.14, 0.34, 0.24), (0.41, 0, 0.88)),
        P("Main", brass_l, (0.16, 0.36, 0.1), (0, 0, 0.88)),
        # blade: body, dark spine (+X), bright edge (-X), stepped voxel tip toward the spine
        P("Main", steel, (0.38, t, 1.0), (0, 0, 1.42)),
        P("Main", steel_d, (0.07, t + 0.02, 1.0), (0.155, 0, 1.42), outline=False),
        P("Main", steel_l, (0.07, t + 0.01, 1.0), (-0.155, 0, 1.42), outline=False),
        P("Main", steel, (0.3, t, 0.18), (0.04, 0, 2.01)),
        P("Main", steel_l, (0.06, t + 0.01, 0.18), (-0.08, 0, 2.01), outline=False),
        P("Main", steel, (0.2, t, 0.14), (0.09, 0, 2.17)),
        P("Main", steel_l, (0.06, t + 0.01, 0.14), (0.02, 0, 2.17), outline=False),
        P("Main", steel_l, (0.1, t, 0.12), (0.14, 0, 2.3)),
        P("Main", steel_d, (0.07, t + 0.02, 0.18), (0.155, 0, 2.01), outline=False),
        P("Main", steel_d, (0.07, t + 0.02, 0.14), (0.155, 0, 2.17), outline=False),
    ]
    # rust patches (blocky, both faces) and chips in the edge
    for size, pos, c in [
        ((0.18, 0.012, 0.22), (0.04, face, 1.08), rust),
        ((0.1, 0.012, 0.1), (0.1, face, 1.24), rust_d),
        ((0.08, 0.012, 0.08), (-0.02, face, 0.98), rust_l),
        ((0.14, 0.012, 0.14), (-0.06, face, 1.62), rust),
        ((0.08, 0.012, 0.08), (0.02, face, 1.72), rust_d),
        ((0.1, 0.012, 0.1), (0.1, face, 1.86), rust),
        ((0.06, 0.012, 0.06), (0.14, face, 1.38), rust_l),
    ]:
        parts += D(c, size, pos)
    for size, pos in [((0.06, t + 0.02, 0.1), (-0.16, 0, 1.3)), ((0.05, t + 0.02, 0.07), (-0.165, 0, 1.78))]:
        parts.append(P("Main", INK, size, pos, outline=False))
    # a rusty stud on the guard
    parts += D(rust_d, (0.08, 0.012, 0.08), (0, 0.186, 0.88))
    return parts


def karambit():
    """hooked claw blade (rises, bends toward -X and hooks down to a point; edge on the inner curve, teal) with a
    finger ring under the grip"""
    steel, steel_d, steel_l = "#b9bfcc", "#6a7086", "#e8ecf4"
    grip, grip_d, teal, teal_l = "#2f3142", "#1f2030", "#2fd8bf", "#8af5e4"
    t = 0.12
    face = t / 2 + 0.006
    # lower half kept short (owner 2026-11-11): small ring + short grip, the blade is the star
    parts = [
        # finger ring (square, block style, open centre)
        P("Main", steel_d, (0.4, 0.12, 0.08), (0, 0, 0.30)),
        P("Main", steel_d, (0.4, 0.12, 0.08), (0, 0, 0.04)),
        P("Main", steel_d, (0.08, 0.12, 0.26), (-0.16, 0, 0.17)),
        P("Main", steel_d, (0.08, 0.12, 0.26), (0.16, 0, 0.17)),
        # grip between two bolsters, teal inlay
        P("Main", steel, (0.32, 0.26, 0.08), (0, 0, 0.37)),
        P("Main", grip, (0.26, 0.24, 0.44), (0, 0, 0.63)),
        P("Main", grip_d, (0.3, 0.27, 0.06), (0, 0, 0.55)),
        P("Main", grip_d, (0.3, 0.27, 0.06), (0, 0, 0.73)),
        P("Main", steel, (0.36, 0.28, 0.08), (0, 0, 0.88)),
        P("Main", teal, (0.12, 0.29, 0.12), (0, 0, 0.88)),
    ]
    for y in (0.126, -0.126):
        parts += [P("Main", teal, (0.08, 0.012, 0.08), (0, y, z), outline=False) for z in (0.46, 0.64, 0.8)]
    dz = -0.32  # the blade moved down with the shorter grip
    # blade: overlapping steps (x0, x1, z0, z1, edge side). Edge = inner curve (teal), spine = outer curve (dark)
    steps = [(-0.17, 0.19, 1.24, 1.47, "L"), (-0.24, 0.12, 1.46, 1.67, "L"), (-0.33, 0.03, 1.66, 1.84, "L"),
             (-0.45, -0.11, 1.83, 1.98, "B"), (-0.59, -0.27, 1.93, 2.07, "B"), (-0.71, -0.45, 1.93, 2.08, "B"),
             (-0.80, -0.63, 1.83, 2.02, "R"), (-0.86, -0.75, 1.72, 1.90, "R")]
    steps = [(x0, x1, z0 + dz, z1 + dz, e) for x0, x1, z0, z1, e in steps]
    for i, (x0, x1, z0, z1, edge) in enumerate(steps):
        cx, cz, w, h = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
        parts.append(P("Main", steel_l if i == len(steps) - 1 else steel, (w, t, h), (cx, 0, cz)))
        if edge == "L":
            parts.append(P("Main", teal, (0.06, t + 0.01, h), (x0 + 0.03, 0, cz), outline=False))
            parts.append(P("Main", steel_d, (0.06, t + 0.02, h), (x1 - 0.03, 0, cz), outline=False))
        elif edge == "B":
            parts.append(P("Main", teal, (w, t + 0.01, 0.05), (cx, 0, z0 + 0.025), outline=False))
            parts.append(P("Main", steel_d, (w, t + 0.02, 0.045), (cx, 0, z1 - 0.0225), outline=False))
        elif i < len(steps) - 1:
            parts.append(P("Main", teal, (0.05, t + 0.01, h), (x1 - 0.025, 0, cz), outline=False))
            parts.append(P("Main", steel_d, (0.05, t + 0.02, h), (x0 + 0.025, 0, cz), outline=False))
    # thumb jimping on the spine, a glint on each face, a teal spark near the hook
    parts += [P("Main", steel_d, (0.05, t + 0.02, 0.03), (0.135, 0, z + dz), outline=False) for z in (1.3, 1.36, 1.42)]
    parts += [P("Main", steel_l, (0.06, 0.012, 0.14), (-0.04, y, 1.55 + dz), outline=False) for y in (face, -face)]
    parts += [P("Main", teal_l, (0.05, 0.012, 0.05), (-0.5, y, 2.0 + dz), outline=False) for y in (face, -face)]
    return parts


def _dagger(gold, gold_d, grip, grip_d, green, green_l, blade, edge, t):
    """one emerald dagger pointing up (+Z), base of the pommel at z = 0"""
    face = t / 2 + 0.006
    return [
        P("Main", gold, (0.26, 0.24, 0.12), (0, 0, 0.06)),
        P("Main", green, (0.12, 0.25, 0.08), (0, 0, 0.06), outline=False),
        P("Main", grip, (0.2, 0.2, 0.46), (0, 0, 0.35)),
        P("Main", grip_d, (0.23, 0.23, 0.05), (0, 0, 0.24)),
        P("Main", grip_d, (0.23, 0.23, 0.05), (0, 0, 0.42)),
        P("Main", gold, (0.24, 0.24, 0.07), (0, 0, 0.55)),
        P("Main", gold, (0.5, 0.24, 0.1), (0, 0, 0.63)),
        P("Main", gold_d, (0.09, 0.26, 0.16), (-0.25, 0, 0.66)),
        P("Main", gold_d, (0.09, 0.26, 0.16), (0.25, 0, 0.66)),
        P("Main", green, (0.11, 0.26, 0.11), (0, 0, 0.63), (0, 45, 0), outline=False),
        # blade + stepped tip, bright edges both sides, green fuller
        P("Main", blade, (0.26, t, 0.8), (0, 0, 1.08)),
        P("Main", blade, (0.18, t, 0.12), (0, 0, 1.54)),
        P("Main", edge, (0.1, t, 0.1), (0, 0, 1.65)),
        P("Main", edge, (0.045, t + 0.01, 0.8), (-0.1075, 0, 1.08), outline=False),
        P("Main", edge, (0.045, t + 0.01, 0.8), (0.1075, 0, 1.08), outline=False),
        P("Main", edge, (0.035, t + 0.01, 0.12), (-0.0725, 0, 1.54), outline=False),
        P("Main", edge, (0.035, t + 0.01, 0.12), (0.0725, 0, 1.54), outline=False),
        P("Main", green, (0.06, t + 0.01, 0.68), (0, 0, 1.06), outline=False),
        P("Main", green_l, (0.025, 0.008, 0.46), (-0.012, t / 2 + 0.009, 1.1), outline=False),
        P("Main", green_l, (0.025, 0.008, 0.46), (-0.012, -t / 2 - 0.009, 1.1), outline=False),
    ]


def _place(parts, angle, offset):
    """turn a whole part list about Y (in the weapon plane) around the origin, then move it"""
    import math
    from mathutils import Euler, Matrix, Vector
    turn = Matrix.Rotation(math.radians(angle), 3, "Y")
    out = []
    for p in parts:
        q = dict(p)
        q["pos"] = tuple(turn @ Vector(p["pos"]) + Vector(offset))
        r = p["rot"]
        base = r if isinstance(r, Matrix) else (Euler([math.radians(a) for a in r]).to_matrix() if r else Matrix.Identity(3))
        q["rot"] = turn @ base
        out.append(q)
    return out


def twin_dagger():
    """two emerald daggers crossed in an X (owner 2026-11-11: "ela e um modelo cruzado"), crossing just above the
    guards, one slightly in front of the other"""
    colors = dict(gold="#f2c040", gold_d="#b8862a", grip="#1f6a46", grip_d="#134530", green="#3ee07e",
                  green_l="#a6ffc9", blade="#a8dcc2", edge="#f4fffa", t=0.12)
    cross, tilt, gap = 0.85, 24, 0.075  # crossing height on each dagger, tilt each way, front/back offset
    parts = []
    for side in (1, -1):
        one = [dict(p, pos=(p["pos"][0], p["pos"][1], p["pos"][2] - cross)) for p in _dagger(**colors)]
        parts += _place(one, side * tilt, (0, side * gap, cross))
    lowest = min(p["pos"][2] for p in parts)
    return [dict(p, pos=(p["pos"][0], p["pos"][1], p["pos"][2] - lowest + 0.12)) for p in parts]


def heavy_knife():
    """heavy cleaver (Uncommon, same identity as the in-game model: red wrapped grip, wide steel slab, hot-orange
    stripes, hanging hole, gold rivets). Slab blade from the bright edge (-X, x = -0.66) to the dark spine (+X, x = 0.22),
    stepped chopping corner on the edge side, square ring pommel. Thicker blade (t = 0.16) so it reads heavy."""
    steel, steel_d, steel_l = "#a7adbb", "#5e6478", "#e4e8f0"
    red, red_d, orange, orange_l = "#b02c36", "#601620", "#ff9636", "#ffc460"
    gold = "#f2c040"
    t = 0.16
    face = t / 2 + 0.006
    parts = [
        # square ring pommel (open centre)
        P("Main", steel_d, (0.36, 0.14, 0.08), (0, 0, 0.30)),
        P("Main", steel_d, (0.36, 0.14, 0.08), (0, 0, 0.04)),
        P("Main", steel_d, (0.08, 0.14, 0.26), (-0.14, 0, 0.17)),
        P("Main", steel_d, (0.08, 0.14, 0.26), (0.14, 0, 0.17)),
        # red grip with dark wraps
        P("Main", steel, (0.3, 0.28, 0.07), (0, 0, 0.37)),
        P("Main", red, (0.26, 0.26, 0.56), (0, 0, 0.68)),
        P("Main", red_d, (0.3, 0.3, 0.06), (0, 0, 0.5)),
        P("Main", red_d, (0.3, 0.3, 0.06), (0, 0, 0.68)),
        P("Main", red_d, (0.3, 0.3, 0.06), (0, 0, 0.86)),
        # heavy bolster
        P("Main", steel_d, (0.42, 0.32, 0.16), (0, 0, 1.03)),
        # slab blade + two steps toward the spine
        P("Main", steel, (0.88, t, 1.0), (-0.22, 0, 1.61)),
        P("Main", steel, (0.72, t, 0.13), (-0.14, 0, 2.175)),
        P("Main", steel, (0.52, t, 0.11), (-0.04, 0, 2.295)),
    ]
    # spine / edge strips split per step, so each stays inside one outlined box (outline_gaps empty)
    for z, h, x0 in [(1.61, 1.0, -0.66), (2.175, 0.13, -0.50), (2.295, 0.11, -0.30)]:
        parts.append(P("Main", steel_d, (0.08, t + 0.02, h), (0.18, 0, z), outline=False))
        parts.append(P("Main", steel_l, (0.08, t + 0.01, h), (x0 + 0.04, 0, z), outline=False))
    parts.append(P("Main", steel_d, (0.88, t + 0.02, 0.06), (-0.22, 0, 1.14), outline=False))  # ricasso band
    for y in (face, -face):
        parts += [
            P("Main", INK, (0.14, 0.012, 0.14), (0.0, y, 1.96), outline=False),  # hanging hole
            P("Main", orange, (0.07, 0.012, 0.68), (-0.42, y, 1.66), outline=False),
            P("Main", orange_l, (0.06, 0.012, 0.4), (-0.28, y, 1.56), outline=False),
            P("Main", gold, (0.08, 0.012, 0.08), (0.05, y, 1.24), outline=False),
            P("Main", gold, (0.08, 0.012, 0.08), (-0.45, y, 1.24), outline=False),
            P("Main", gold, (0.08, 0.012, 0.08), (0, 0.166 if y > 0 else -0.166, 1.03), outline=False),
            P("Main", steel_l, (0.05, 0.012, 0.2), (-0.12, y, 1.8), outline=False),  # glint
        ]
    return parts


def kunai():
    """shinobi kunai (Rare, in-game identity: dark leaf blade, glowing cyan ridge, red wraps, gold collar, ring pommel,
    red ribbon). Leaf blade = stepped diamond, bright edges on both sides, cyan ridge split per step."""
    steel, steel_d, steel_l = "#4a5274", "#2c3048", "#c6d0ee"
    cyan, cyan_l = "#54e0ff", "#c4f6ff"
    dark, red, red_d, gold = "#22202e", "#d62c42", "#8c182c", "#f2c040"
    t = 0.12
    parts = [
        # ring pommel (open centre)
        P("Main", steel_d, (0.42, 0.12, 0.08), (0, 0, 0.36)),
        P("Main", steel_d, (0.42, 0.12, 0.08), (0, 0, 0.04)),
        P("Main", steel_d, (0.08, 0.12, 0.38), (-0.17, 0, 0.2)),
        P("Main", steel_d, (0.08, 0.12, 0.38), (0.17, 0, 0.2)),
        # dark grip, alternating red wraps
        P("Main", dark, (0.18, 0.18, 0.7), (0, 0, 0.75)),
    ]
    for i in range(5):
        parts.append(P("Main", red if i % 2 == 0 else red_d, (0.22, 0.22, 0.08), (0, 0, 0.48 + i * 0.135)))
    parts.append(P("Main", gold, (0.32, 0.26, 0.08), (0, 0, 1.14)))
    # leaf blade: (width, z0, z1)
    steps = [(0.22, 1.18, 1.28), (0.42, 1.27, 1.42), (0.56, 1.41, 1.62), (0.5, 1.61, 1.82), (0.4, 1.81, 1.99),
             (0.28, 1.98, 2.14), (0.16, 2.13, 2.27)]
    for i, (w, z0, z1) in enumerate(steps):
        h, z = z1 - z0, (z0 + z1) / 2
        parts.append(P("Main", steel, (w, t, h), (0, 0, z)))
        if w > 0.2:
            for s in (-1, 1):
                parts.append(P("Main", steel_l, (0.05, t + 0.01, h), (s * (w / 2 - 0.025), 0, z), outline=False))
        parts.append(P("Main", cyan, (0.07, t + 0.02, h), (0, 0, z), outline=False))
    parts.append(P("Main", cyan_l, (0.08, t, 0.1), (0, 0, 2.31)))  # glowing tip
    # cross ridge at the blade base, ribbon hanging from the ring
    parts.append(P("Main", cyan, (0.3, t + 0.02, 0.06), (0, 0, 1.36), outline=False))
    parts.append(P("Main", red, (0.1, 0.05, 0.42), (0.16, 0, -0.16), (0, -24, 0)))
    parts.append(P("Main", red_d, (0.1, 0.05, 0.34), (-0.12, 0, -0.12), (0, 18, 0)))
    lowest = min(p["pos"][2] - p["size"][2] / 2 for p in parts)
    return [dict(p, pos=(p["pos"][0], p["pos"][1], p["pos"][2] - lowest)) for p in parts]


def curved_saber():
    """royal scimitar (Epic, in-game identity: violet blade, gold guard with knuckle bow, pink gems). Blade = stepped
    curve that leans toward the spine (+X) as it rises; bright edge on the inner -X side, dark spine on +X."""
    blade, edge, spine, fuller = "#a77cff", "#f2dcff", "#4e2896", "#d47cff"
    gold, gold_d, deep, pink = "#f2c040", "#b8862a", "#3e1e7c", "#ff5cdc"
    t = 0.12
    parts = [
        P("Main", pink, (0.16, 0.16, 0.16), (0, 0, 0.1), (0, 45, 0)),  # pommel gem
        P("Main", gold, (0.3, 0.26, 0.1), (0, 0, 0.24)),
        P("Main", deep, (0.2, 0.2, 0.58), (0, 0, 0.58)),
        P("Main", gold, (0.24, 0.24, 0.05), (0, 0, 0.45)),
        P("Main", gold, (0.24, 0.24, 0.05), (0, 0, 0.71)),
        # guard, curl on the spine side, knuckle bow down the edge side to the pommel
        P("Main", gold, (0.7, 0.28, 0.12), (-0.04, 0, 0.93)),
        P("Main", gold_d, (0.12, 0.26, 0.2), (0.3, 0, 1.03)),
        P("Main", gold, (0.08, 0.12, 0.74), (-0.35, 0, 0.58)),
        P("Main", gold, (0.32, 0.12, 0.08), (-0.2, 0, 0.24)),
        P("Main", pink, (0.11, 0.29, 0.11), (-0.04, 0, 0.93), (0, 45, 0), outline=False),
    ]
    steps = [(-0.16, 0.14, 0.99, 1.24), (-0.17, 0.15, 1.23, 1.47), (-0.16, 0.18, 1.46, 1.69), (-0.13, 0.23, 1.68, 1.89),
             (-0.08, 0.29, 1.88, 2.06), (0.0, 0.33, 2.05, 2.2), (0.1, 0.35, 2.19, 2.31)]
    for x0, x1, z0, z1 in steps:
        w, h, cx, cz = x1 - x0, z1 - z0, (x0 + x1) / 2, (z0 + z1) / 2
        parts.append(P("Main", blade, (w, t, h), (cx, 0, cz)))
        parts.append(P("Main", edge, (0.06, t + 0.01, h), (x0 + 0.03, 0, cz), outline=False))
        parts.append(P("Main", spine, (0.05, t + 0.02, h), (x1 - 0.025, 0, cz), outline=False))
        if w > 0.28:
            parts.append(P("Main", fuller, (0.05, t + 0.015, h), (cx + 0.03, 0, cz), outline=False))
    parts.append(P("Main", edge, (0.1, t, 0.1), (0.27, 0, 2.36)))  # point
    return parts


def _ball(parts, c, slices, colors, x=0.0, y=0.0):
    """voxel ball: stacked slices (z offset, height, width), each slice = 3 boxes (two crossed + a wide square) so the
    outline reads round. colors(dz) -> colour of that slice."""
    for dz, h, w in slices:
        col = colors(dz)
        for sx, sy in ((1, 0.56), (0.56, 1), (0.84, 0.84)):
            parts.append(P("Main", col, (w * sx, w * sy, h), (x, y, c + dz)))


BALL = [(-0.42, 0.1, 0.42), (-0.3, 0.14, 0.7), (-0.14, 0.18, 0.88), (0.04, 0.18, 0.92), (0.21, 0.16, 0.84),
        (0.35, 0.12, 0.64), (0.45, 0.08, 0.38)]


def _ring(parts, centre, radius, count, size, color, tilt=None, outline=True, phase=0.0):
    """ring of boxes around `centre`, in the X-Z plane, tangent to the circle; tilt = 3x3 Matrix applied after"""
    import math
    from mathutils import Matrix, Vector
    tilt = tilt or Matrix.Identity(3)
    for i in range(count):
        a = phase + 2 * math.pi * i / count
        local = Vector((radius * math.cos(a), 0, radius * math.sin(a)))
        rot = tilt @ Matrix.Rotation(-(a + math.pi / 2), 3, "Y")
        parts.append(P("Main", color[i % len(color)] if isinstance(color, list) else color, size,
                       tuple(Vector(centre) + tilt @ local), rot, outline=outline))


def flame_orb():
    """magic fire orb (Epic): a glowing voxel ball (hot white-yellow heart showing through every face, orange body,
    red base), a tilted gold-and-red ring orbiting it, three floating embers and a small flame on top. No stand: it
    floats like a spell."""
    import math
    from mathutils import Matrix
    white, yellow, orange, orange_d, red = "#fff6d0", "#ffe26e", "#ff8a24", "#ff5a1a", "#e8361c"
    gold, gold_d = "#f2c040", "#b8862a"
    c = 0.82
    parts = []
    _ball(parts, c, BALL, lambda dz: red if dz < -0.35 else (orange_d if dz < -0.2 else (yellow if dz > 0.4 else orange)))
    # glowing heart on the 4 side faces (inside the two widest slices) + a highlight up-left on the front and back
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        def deco(col, w, h, z, along=0.0, o=0.466):
            size = (0.012, w, h) if sx else (w, 0.012, h)
            pos = (sx * o, sy * o + (along if sx else 0), z) if sx else (along, sy * o, z)
            parts.append(P("Main", col, size, pos, outline=False))
        deco(yellow, 0.4, 0.16, c + 0.04)
        deco(white, 0.18, 0.1, c + 0.04)
        deco(yellow, 0.26, 0.14, c - 0.14, o=0.446)
        deco(white, 0.1, 0.06, c + 0.22, along=-0.16, o=0.426)
    # orbiting ring, tilted like an atom
    tilt = Matrix.Rotation(math.radians(68), 3, "X") @ Matrix.Rotation(math.radians(18), 3, "Y")
    _ring(parts, (0, 0, c), 0.66, 16, (0.24, 0.09, 0.09), [gold, red], tilt=tilt)
    # three floating embers around the ball
    for ang, z in ((30, c + 0.5), (150, c + 0.1), (270, c - 0.38)):
        x, y = 0.68 * math.cos(math.radians(ang)), 0.68 * math.sin(math.radians(ang)) * 0.4
        parts.append(P("Main", orange, (0.12, 0.12, 0.12), (x, y, z)))
        parts.append(P("Main", yellow, (0.07, 0.07, 0.1), (x, y, z + 0.11)))
    # little flame on top
    for size, dz, col in [((0.24, 0.24, 0.12), 0.54, orange), ((0.15, 0.15, 0.12), 0.66, yellow),
                          ((0.07, 0.07, 0.1), 0.77, white)]:
        parts.append(P("Main", col, size, (0, 0, c + dz)))
    lowest = min(p["pos"][2] - p["size"][2] / 2 for p in parts)
    return [dict(p, pos=(p["pos"][0], p["pos"][1], p["pos"][2] - lowest)) for p in parts]


def energy_blade():
    """hard-light sword (Legendary, in-game identity: white/dark hilt with cyan lights, violet emitter core, angled white
    guards with gold fins, cyan beam blade with a white core and violet glow, floating shards both sides)."""
    import math
    cyan, cyan_l, violet, white, hilt, gold = "#4cccff", "#bff4ff", "#ac70ff", "#f4f6ff", "#282c44", "#f2c040"
    t = 0.1
    parts = [
        P("Main", cyan, (0.16, 0.16, 0.16), (0, 0, 0.1), (0, 45, 0)),
        P("Main", white, (0.3, 0.26, 0.12), (0, 0, 0.24)),
        P("Main", hilt, (0.2, 0.2, 0.62), (0, 0, 0.6)),
        P("Main", hilt, (0.38, 0.3, 0.22), (0, 0, 1.0)),
    ]
    for z in (0.42, 0.6, 0.78):
        parts.append(P("Main", cyan, (0.23, 0.23, 0.05), (0, 0, z)))
    for y in (0.156, -0.156):
        parts.append(P("Main", violet, (0.14, 0.012, 0.12), (0, y, 1.0), outline=False))
    for s in (1, -1):
        parts.append(P("Main", white, (0.42, 0.2, 0.12), (s * 0.34, 0, 1.06), (0, -s * 26, 0)))
        parts.append(P("Main", cyan, (0.26, 0.21, 0.04), (s * 0.34, 0, 1.06), (0, -s * 26, 0), outline=False))
        parts.append(P("Main", gold, (0.1, 0.16, 0.18), (s * 0.57, 0, 1.2), (0, -s * 26, 0)))
    # beam blade + stepped point
    for w, z0, z1 in [(0.32, 1.11, 2.39), (0.22, 2.38, 2.5), (0.12, 2.49, 2.6)]:
        h, z = z1 - z0, (z0 + z1) / 2
        parts.append(P("Main", cyan, (w, t, h), (0, 0, z)))
        parts.append(P("Main", white, (min(0.08, w - 0.06), t + 0.015, h), (0, 0, z), outline=False))
        if w > 0.2:
            for s in (1, -1):
                parts.append(P("Main", violet, (0.045, t + 0.01, h), (s * (w / 2 - 0.0225), 0, z), outline=False))
    parts.append(P("Main", cyan_l, (0.06, t, 0.07), (0, 0, 2.64)))
    # floating shards
    for s in (1, -1):
        for size, z, col in [((0.1, 0.06, 0.22), 1.42, cyan), ((0.08, 0.06, 0.16), 1.84, violet), ((0.06, 0.06, 0.12), 2.2, cyan_l)]:
            parts.append(P("Main", col, size, (s * 0.34, 0, z)))
    return parts


def void_orb():
    """singularity (Mythic, in-game identity: near-black void ball, magenta eye, tilted crystal accretion disc with a
    magenta inner ring, six crystals around)."""
    import math
    from mathutils import Matrix, Vector
    void, void_l, rim, magenta, lilac, crystal = "#140a26", "#2a1352", "#4a2a8a", "#ff40e0", "#d6aaff", "#5422aa"
    c = 1.0
    parts = []
    _ball(parts, c, BALL, lambda dz: void_l if dz > 0.3 else void)
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        o = 0.466
        rim_size = (0.012, 0.44, 0.06) if sx else (0.44, 0.012, 0.06)
        parts.append(P("Main", rim, rim_size, (sx * o, sy * o, c + 0.1), outline=False))
    for sy in (1, -1):  # the eye, front and back
        parts.append(P("Main", magenta, (0.26, 0.012, 0.14), (0, sy * 0.466, c + 0.04), outline=False))
        parts.append(P("Main", lilac, (0.1, 0.012, 0.06), (0, sy * 0.466, c + 0.04), outline=False))
    tilt = Matrix.Rotation(math.radians(72), 3, "X") @ Matrix.Rotation(math.radians(14), 3, "Y")
    _ring(parts, (0, 0, c), 0.86, 20, (0.28, 0.06, 0.12), crystal, tilt=tilt)
    _ring(parts, (0, 0, c), 0.64, 16, (0.24, 0.07, 0.08), magenta, tilt=tilt, phase=0.2)
    # six crystals around, pointing outward
    for i in range(6):
        a = math.radians(i * 60 + 30)
        d = Vector((math.cos(a), 0, math.sin(a)))
        rot = Matrix.Rotation(math.pi / 2 - a, 3, "Y")
        col = lilac if i % 2 == 0 else magenta
        parts.append(P("Main", col, (0.16, 0.12, 0.22), tuple(Vector((0, 0, c)) + d * 0.62), rot))
        parts.append(P("Main", col, (0.09, 0.08, 0.16), tuple(Vector((0, 0, c)) + d * 0.8), rot))
    lowest = min(p["pos"][2] - p["size"][2] / 2 for p in parts)
    return [dict(p, pos=(p["pos"][0], p["pos"][1], p["pos"][2] - lowest)) for p in parts]


def eclipse_chakram():
    """new idea (owner reference): dark spiked ring with a golden eclipse glow on the inside, eight black spikes
    curling around the outside. Stands upright, flat faces toward +-Y."""
    import math
    from mathutils import Matrix, Vector
    dark, dark_l, gold, gold_l, spike = "#2a2234", "#463a56", "#ffc828", "#fff09a", "#14101c"
    R = 0.6
    c = R + 0.5
    parts = []
    _ring(parts, (0, 0, c), R, 12, (0.34, 0.14, 0.18), dark)
    _ring(parts, (0, 0, c), R - 0.14, 12, (0.26, 0.12, 0.09), gold)
    # gold eclipse line on both flat faces of the outer ring
    for y in (0.076, -0.076):
        _ring(parts, (0, y, c), R + 0.02, 12, (0.3, 0.012, 0.04), gold_l, outline=False)
    # spikes: point outward and lean (curl) the same way round
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        d = Vector((math.cos(a), 0, math.sin(a)))
        tang = Vector((-math.sin(a), 0, math.cos(a)))
        rot = Matrix.Rotation(math.pi / 2 - a - math.radians(22), 3, "Y")
        base = Vector((0, 0, c)) + d * (R + 0.15)
        parts.append(P("Main", spike, (0.26, 0.13, 0.22), tuple(base), rot))
        parts.append(P("Main", spike, (0.17, 0.12, 0.18), tuple(base + d * 0.15 + tang * 0.07), rot))
        parts.append(P("Main", spike, (0.1, 0.11, 0.16), tuple(base + d * 0.27 + tang * 0.17), rot))
        parts.append(P("Main", gold, (0.06, 0.09, 0.08), tuple(base + d * 0.34 + tang * 0.25), rot))
    lowest = min(p["pos"][2] - p["size"][2] / 2 for p in parts)
    return [dict(p, pos=(p["pos"][0], p["pos"][1], p["pos"][2] - lowest)) for p in parts]


def _claw(blade, edge, spine, t=0.1):
    """one curved claw blade from z = 0 up, curving toward +X; glowing edge on -X, dark spine on +X"""
    steps = [(-0.12, 0.12, 0.0, 0.28), (-0.1, 0.13, 0.27, 0.52), (-0.06, 0.15, 0.51, 0.74), (0.0, 0.18, 0.73, 0.94),
             (0.07, 0.21, 0.93, 1.1), (0.14, 0.24, 1.09, 1.22), (0.2, 0.27, 1.21, 1.3)]
    parts = []
    for i, (x0, x1, z0, z1) in enumerate(steps):
        w, h, cx, cz = x1 - x0, z1 - z0, (x0 + x1) / 2, (z0 + z1) / 2
        parts.append(P("Main", blade, (w, t, h), (cx, 0, cz)))
        parts.append(P("Main", edge, (0.045, t + 0.01, h), (x0 + 0.0225, 0, cz), outline=False))
        if w > 0.1:
            parts.append(P("Main", spine, (0.035, t + 0.015, h), (x1 - 0.0175, 0, cz), outline=False))
    parts.append(P("Main", edge, (0.06, t, 0.08), (0.27, 0, 1.33)))
    return parts


def shadow_claw():
    """new idea (owner reference): three curved shadow claws (dark violet blades, magenta glow on the edge) fanned out of
    a knuckle bar with silver bands, short grip and a magenta gem pommel."""
    blade, edge, spine = "#2e1846", "#ff4ae0", "#120822"
    grip, silver, silver_d, magenta = "#1e1430", "#c8c8d8", "#8a8aa0", "#ff4ae0"
    parts = [
        P("Main", magenta, (0.16, 0.16, 0.16), (0, 0, 0.1), (0, 45, 0)),
        P("Main", silver, (0.3, 0.24, 0.1), (0, 0, 0.24)),
        P("Main", grip, (0.22, 0.2, 0.58), (0, 0, 0.58)),
        P("Main", silver_d, (0.25, 0.23, 0.05), (0, 0, 0.45)),
        P("Main", silver_d, (0.25, 0.23, 0.05), (0, 0, 0.7)),
        P("Main", grip, (0.94, 0.22, 0.18), (0, 0, 0.96)),
    ]
    for y in (0.116, -0.116):
        parts += [P("Main", magenta, (0.08, 0.012, 0.08), (x, y, 0.96), outline=False) for x in (-0.28, 0, 0.28)]
    for angle, x in ((-20, -0.3), (0, 0.0), (20, 0.3)):
        claw = _claw(blade, edge, spine)
        claw.append(P("Main", silver, (0.3, 0.16, 0.08), (0, 0, 0.02)))
        parts += _place(claw, angle, (x, 0, 1.06))
    return parts


def flame_scythe():
    """new idea (owner reference): dark shaft with red bands, iron collar, a big curved blade sweeping to -X and down
    with fire on the outer (top) edge and flames rising off it, a hot inner edge, and a small back spike."""
    shaft, band, iron = "#2b1a1a", "#c22a24", "#4a3434"
    blade, fire, fire_l, hot, ember = "#4a2622", "#ff7a1e", "#ffd25a", "#ff3a18", "#ff9a3c"
    t = 0.12
    parts = [
        P("Main", iron, (0.2, 0.2, 0.08), (0, 0, 0.04)),
        P("Main", shaft, (0.14, 0.14, 2.3), (0, 0, 1.23)),
        P("Main", iron, (0.24, 0.24, 0.14), (0, 0, 2.33)),
        P("Main", fire, (0.12, 0.12, 0.08), (0, 0, 2.44)),
    ]
    for z in (0.5, 1.0, 1.5, 2.0):
        parts.append(P("Main", band, (0.18, 0.18, 0.07), (0, 0, z)))
    steps = [(-0.3, 0.12, 2.0, 2.42), (-0.6, -0.28, 2.0, 2.44), (-0.88, -0.58, 1.92, 2.38), (-1.1, -0.86, 1.78, 2.26),
             (-1.26, -1.08, 1.6, 2.06), (-1.36, -1.22, 1.42, 1.82), (-1.42, -1.32, 1.28, 1.58), (-1.45, -1.39, 1.16, 1.32)]
    for i, (x0, x1, z0, z1) in enumerate(steps):
        w, h, cx, cz = x1 - x0, z1 - z0, (x0 + x1) / 2, (z0 + z1) / 2
        parts.append(P("Main", blade, (w, t, h), (cx, 0, cz)))
        parts.append(P("Main", fire, (w, t + 0.01, 0.07), (cx, 0, z1 - 0.035), outline=False))
        parts.append(P("Main", hot, (w, t + 0.01, 0.05), (cx, 0, z0 + 0.025), outline=False))
        if h > 0.25 and w > 0.12:  # glowing core on both faces
            for y in (t / 2 + 0.006, -t / 2 - 0.006):
                parts.append(P("Main", ember, (w - 0.08, 0.012, h * 0.3), (cx + 0.02, y, cz - 0.02), outline=False))
        if i >= 3:  # the outer curve turns down: fire on the outside (-X) too
            parts.append(P("Main", fire, (0.05, t + 0.012, h), (x0 + 0.025, 0, cz), outline=False))
    # flames rising off the outer edge (bigger toward the middle of the curve)
    for x, z, s in ((-0.1, 2.44, 0.9), (-0.42, 2.46, 1.3), (-0.72, 2.42, 1.5), (-0.98, 2.3, 1.3), (-1.18, 2.1, 1.1),
                    (-1.33, 1.86, 0.9), (-1.42, 1.62, 0.7)):
        parts.append(P("Main", fire, (0.14 * s, 0.1, 0.14 * s), (x, 0, z + 0.05 * s)))
        parts.append(P("Main", fire_l, (0.08 * s, 0.09, 0.12 * s), (x + 0.03 * s, 0, z + 0.17 * s)))
        parts.append(P("Main", "#fff2b0", (0.04 * s, 0.08, 0.06 * s), (x + 0.05 * s, 0, z + 0.26 * s)))
    parts.append(P("Main", fire_l, (0.08, t, 0.08), (-1.43, 0, 1.1)))  # glowing tip
    parts.append(P("Main", iron, (0.2, 0.1, 0.1), (0.18, 0, 2.3)))  # back spike
    parts.append(P("Main", fire, (0.1, 0.08, 0.08), (0.32, 0, 2.3)))
    return parts

WEAPONS = {"RustyKnife": rusty_knife, "Karambit": karambit, "TwinDagger": twin_dagger, "HeavyKnife": heavy_knife,
           "Kunai": kunai, "CurvedSaber": curved_saber, "FlameOrb": flame_orb,
           "EnergyBlade": energy_blade, "VoidOrb": void_orb, "EclipseChakram": eclipse_chakram,
           "ShadowClaw": shadow_claw, "FlameScythe": flame_scythe}


# --- anti z-fighting (owner 2026-11-11: "as texturas estao dando tremidas") -----------------------------------
# Boxes of different colours whose faces were flush (0) or barely proud (0.005-0.01) of a bigger box flickered in
# Roblox. Every smaller box face that sits within LIFT of a bigger, overlapping, different-colour box face is lifted
# to exactly LIFT outside it (per layer; stacks of 2-3 details end up 0.018 / 0.036 out, still inside the hull).
LIFT = 0.018


def _box(p):
    return [[p["pos"][i] - p["size"][i] / 2, p["pos"][i] + p["size"][i] / 2] for i in range(3)]


def zfix(parts, lift=LIFT):
    """every face of a smaller box closer than `lift` to a face of a bigger, overlapping, different-colour box is
    either lifted to +lift outside it (visible detail) or sunk to -lift inside it (hidden), until nothing is left
    within `lift` of another colour."""
    flat = [i for i, p in enumerate(parts) if not p["rot"]]
    vol = {i: parts[i]["size"][0] * parts[i]["size"][1] * parts[i]["size"][2] for i in flat}
    order = sorted(flat, key=lambda i: (-vol[i], i))  # big first; equal size: earlier first
    boxes = {}
    done = []
    for i in order:
        b = _box(parts[i])
        for _ in range(6):
            moved = False
            for j in done:
                if parts[j]["color"] == parts[i]["color"]:
                    continue
                a = boxes[j]
                for ax in range(3):
                    o = [k for k in range(3) if k != ax]
                    if not all(min(a[k][1], b[k][1]) - max(a[k][0], b[k][0]) > 1e-4 for k in o):
                        continue
                    if min(a[ax][1], b[ax][1]) - max(a[ax][0], b[ax][0]) < -1e-4:
                        continue  # apart on this axis
                    for s, sign in ((1, 1), (0, -1)):
                        d = (b[ax][s] - a[ax][s]) * sign  # > 0: b sticks out of a on this side
                        if -lift + 1e-4 < d < lift - 1e-4:
                            thick = b[ax][1] - b[ax][0]
                            if d >= -0.004 or thick - (lift + d) < 0.02:
                                b[ax][s] = a[ax][s] + lift * sign
                            else:
                                b[ax][s] = a[ax][s] - lift * sign
                            moved = True
            if not moved:
                break
        boxes[i] = b
        done.append(i)
    out = list(parts)
    for i in flat:
        b = boxes[i]
        out[i] = dict(parts[i], size=tuple(b[k][1] - b[k][0] for k in range(3)),
                      pos=tuple((b[k][1] + b[k][0]) / 2 for k in range(3)))
    return out


def build(name, location=(0, 0, 0)):
    return bp.build_prop(name, zfix(WEAPONS[name]()), location=location)
