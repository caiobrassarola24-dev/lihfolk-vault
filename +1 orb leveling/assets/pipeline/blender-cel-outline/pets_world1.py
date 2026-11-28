"""pets_world1.py: the first five block pets of +1 Orbit in the house style (voxel, blocky, cartoon, black outline).

Wolf, Bat, CrystalGolem, Dragon, VoidCube. Sizes in studs, pets face -Y, feet on z = 0, "Left" = +X.
Usage inside Blender:
    import sys, importlib
    sys.path.append(r"<folder of this file>")
    import blockpet as bp, pets_world1 as pw; importlib.reload(bp); importlib.reload(pw)
    result = pw.build_all()                      # or pw.build("Dragon", location=(0, 0, 0))
"""
import blockpet as bp

P, mirror, mirror_bones, eyes = bp.P, bp.mirror, bp.mirror_bones, bp.eyes
INK, WHITE = bp.INK, bp.WHITE


def D(bone, color, size, pos, rot=None):
    """decal: a thin detail box that stays out of the outline hull"""
    return P(bone, color, size, pos, rot, outline=False)


def wolf():
    fur, dark, light, cyan, pink = "#5b74e0", "#3f52b8", "#e3e9ff", "#6fe8ff", "#ff8fb1"
    bones = mirror_bones({
        "Body": (None, (0, 0.1, 0.8)), "Head": ("Body", (0, -0.45, 1.1)), "EarL": ("Head", (0.36, -0.6, 1.9)),
        "Tail1": ("Body", (0, 0.7, 1.0)), "Tail2": ("Tail1", (0, 1.0, 1.2)),
        "LegFL": ("Body", (0.3, -0.35, 0.45)), "LegBL": ("Body", (0.3, 0.55, 0.45)),
    })
    parts = [
        P("Body", fur, (0.9, 1.2, 0.7), (0, 0.1, 0.75)),
        P("Body", light, (0.7, 0.2, 0.5), (0, -0.55, 0.72)),
        P("Head", fur, (1.1, 0.9, 0.9), (0, -0.7, 1.45)),
        P("Head", light, (0.5, 0.3, 0.34), (0, -1.26, 1.22)),
        P("Head", INK, (0.18, 0.1, 0.12), (0, -1.43, 1.34)),
        D("Head", cyan, (0.16, 0.06, 0.16), (0, -1.17, 1.8), (0, 45, 0)),
        P("Tail1", fur, (0.3, 0.5, 0.3), (0, 0.85, 1.05), (-30, 0, 0)),
        P("Tail2", light, (0.26, 0.32, 0.26), (0, 1.12, 1.24), (-30, 0, 0)),
        P("Body", dark, (0.5, 1.0, 0.08), (0, 0.12, 1.12)),
        P("Head", dark, (0.5, 0.6, 0.08), (0, -0.6, 1.92)),
    ]
    parts += mirror([
        P("Body", cyan, (0.16, 0.16, 0.4), (0.2, 0.25, 1.22), (8, 14, 0)),
        P("Body", "#b9f6ff", (0.12, 0.12, 0.28), (0.14, 0.52, 1.16), (-10, 8, 0)),
        P("Head", light, (0.2, 0.5, 0.4), (0.62, -0.7, 1.25)),
        P("EarL", dark, (0.36, 0.2, 0.24), (0.36, -0.6, 2.0)),
        P("EarL", dark, (0.2, 0.2, 0.22), (0.41, -0.6, 2.22)),
        D("EarL", pink, (0.18, 0.05, 0.14), (0.36, -0.71, 2.0)),
        P("Head", WHITE, (0.08, 0.06, 0.1), (0.15, -1.36, 1.02)),
        P("LegFL", dark, (0.3, 0.3, 0.45), (0.3, -0.35, 0.225)),
        P("LegFL", light, (0.34, 0.36, 0.14), (0.3, -0.38, 0.07)),
        P("LegBL", dark, (0.3, 0.3, 0.45), (0.3, 0.55, 0.225)),
        P("LegBL", light, (0.34, 0.36, 0.14), (0.3, 0.52, 0.07)),
    ])
    parts += eyes("Head", 0.28, 1.56, -1.15)
    return bones, parts


def bat():
    purple, dark, light, membrane, pink = "#7d52dc", "#4a2f9a", "#c3adf9", "#ff6fb8", "#ff8fb1"
    bones = mirror_bones({
        "Body": (None, (0, 0, 0.75)), "Head": ("Body", (0, 0, 1.1)), "EarL": ("Head", (0.38, 0, 2.0)),
        "Wing1L": ("Body", (0.35, 0.1, 1.05)), "Wing2L": ("Wing1L", (1.05, 0.1, 1.15)),
        "FootL": ("Body", (0.2, 0, 0.42)),
    })
    parts = [
        P("Body", purple, (0.7, 0.6, 0.7), (0, 0, 0.75)),
        D("Body", light, (0.44, 0.05, 0.4), (0, -0.32, 0.7)),
        P("Head", purple, (1.1, 0.9, 0.9), (0, -0.05, 1.55)),
        D("Head", pink, (0.2, 0.08, 0.12), (0, -0.53, 1.36)),
    ]
    parts += mirror([
        D("Head", WHITE, (0.1, 0.06, 0.14), (0.14, -0.52, 1.17)),
        P("EarL", dark, (0.42, 0.2, 0.3), (0.38, 0, 2.14)),
        P("EarL", dark, (0.22, 0.2, 0.24), (0.46, 0, 2.38)),
        D("EarL", pink, (0.22, 0.05, 0.18), (0.38, -0.11, 2.13)),
        P("Wing1L", dark, (0.75, 0.14, 0.2), (0.72, 0.1, 1.15)),
        P("Wing1L", membrane, (0.7, 0.08, 0.6), (0.72, 0.1, 0.78)),
        P("Wing1L", membrane, (0.24, 0.08, 0.2), (0.52, 0.1, 0.4)),
        P("Wing1L", membrane, (0.24, 0.08, 0.2), (0.92, 0.1, 0.4)),
        P("Wing2L", dark, (0.65, 0.14, 0.2), (1.38, 0.1, 1.25)),
        P("Wing2L", membrane, (0.6, 0.08, 0.55), (1.38, 0.1, 0.9)),
        P("Wing2L", membrane, (0.22, 0.08, 0.2), (1.22, 0.1, 0.55)),
        P("Wing2L", membrane, (0.22, 0.08, 0.2), (1.56, 0.1, 0.55)),
        P("Wing2L", WHITE, (0.12, 0.12, 0.2), (1.66, 0.1, 1.45)),
        P("FootL", dark, (0.2, 0.2, 0.16), (0.2, -0.02, 0.34)),
    ])
    parts += eyes("Head", 0.28, 1.62, -0.5)
    return bones, parts


def crystal_golem():
    stone, dark, light, cyan, pale = "#7c8cb8", "#55628f", "#a9b9de", "#5fe3ff", "#b9f6ff"
    bones = mirror_bones({
        "Body": (None, (0, 0, 0.9)), "Head": ("Body", (0, 0, 1.45)),
        "ArmL": ("Body", (0.72, 0, 1.45)), "HandL": ("ArmL", (0.86, 0, 0.78)), "LegL": ("Body", (0.32, 0, 0.5)),
    })
    parts = [
        P("Body", stone, (1.2, 0.8, 0.95), (0, 0, 0.975)),
        P("Body", light, (1.26, 0.86, 0.12), (0, 0, 0.6)),
        D("Body", dark, (0.5, 0.05, 0.5), (0, -0.42, 1.02)),
        D("Body", cyan, (0.3, 0.08, 0.3), (0, -0.45, 1.02), (0, 45, 0)),
        P("Head", light, (0.9, 0.8, 0.7), (0, -0.05, 1.8)),
        P("Head", dark, (0.96, 0.2, 0.14), (0, -0.38, 2.1)),
        P("Head", dark, (0.6, 0.1, 0.16), (0, -0.47, 1.54)),
        P("Head", pale, (0.18, 0.18, 0.5), (0, 0.2, 2.36)),
    ]
    parts += mirror([
        P("Head", cyan, (0.16, 0.16, 0.4), (0.22, 0.08, 2.3), (0, 12, 0)),
        P("ArmL", stone, (0.5, 0.6, 0.5), (0.86, 0, 1.45)),
        P("ArmL", dark, (0.36, 0.44, 0.5), (0.86, 0, 1.0)),
        P("ArmL", cyan, (0.18, 0.18, 0.5), (0.94, 0.05, 1.9), (0, 12, 0)),
        P("ArmL", pale, (0.14, 0.14, 0.34), (0.72, 0.16, 1.82), (0, -10, 0)),
        P("HandL", light, (0.5, 0.6, 0.46), (0.86, -0.02, 0.55)),
        P("LegL", dark, (0.45, 0.5, 0.5), (0.32, 0, 0.25)),
        P("LegL", light, (0.45, 0.14, 0.16), (0.32, -0.3, 0.08)),
    ])
    parts += eyes("Head", 0.23, 1.84, -0.45, s=0.26, cheek=False)
    return bones, parts


def dragon():
    red, dark, snout, cream, cream_d = "#e5463e", "#b32c33", "#f2675a", "#ffe4ad", "#e9c382"
    orange, yellow = "#ff9c2f", "#ffd84a"
    bones = mirror_bones({
        "Body": (None, (0, 0.1, 0.8)), "Head": ("Body", (0, -0.4, 1.2)), "HornL": ("Head", (0.36, -0.5, 2.05)),
        "WingL": ("Body", (0.4, 0.3, 1.2)), "Tail1": ("Body", (0, 0.7, 0.7)), "Tail2": ("Tail1", (0, 1.1, 0.8)),
        "LegFL": ("Body", (0.33, -0.33, 0.45)), "LegBL": ("Body", (0.33, 0.52, 0.45)),
    })
    parts = [
        P("Body", red, (1.0, 1.2, 0.8), (0, 0.1, 0.8)),
        D("Body", cream, (0.6, 0.05, 0.5), (0, -0.52, 0.75)),
        D("Body", cream_d, (0.6, 0.06, 0.05), (0, -0.53, 0.66)),
        D("Body", cream_d, (0.6, 0.06, 0.05), (0, -0.53, 0.84)),
        P("Body", orange, (0.16, 0.24, 0.22), (0, 0.05, 1.3)),
        P("Body", orange, (0.16, 0.24, 0.22), (0, 0.45, 1.3)),
        P("Head", red, (1.1, 1.0, 0.9), (0, -0.75, 1.65)),
        P("Head", snout, (0.7, 0.4, 0.45), (0, -1.4, 1.42)),
        P("Head", orange, (0.16, 0.24, 0.22), (0, -0.6, 2.2)),
        P("Tail1", red, (0.4, 0.5, 0.4), (0, 0.9, 0.7)),
        P("Tail2", red, (0.3, 0.4, 0.3), (0, 1.3, 0.8), (-20, 0, 0)),
        P("Tail2", orange, (0.26, 0.26, 0.36), (0, 1.55, 1.05)),
        P("Tail2", yellow, (0.16, 0.16, 0.24), (0, 1.55, 1.3)),
    ]
    parts += mirror([
        D("Head", INK, (0.09, 0.05, 0.09), (0.18, -1.61, 1.55)),
        P("Head", WHITE, (0.1, 0.08, 0.12), (0.26, -1.5, 1.14)),
        P("HornL", cream, (0.18, 0.18, 0.45), (0.36, -0.5, 2.3), (-15, 0, 0)),
        P("WingL", dark, (0.12, 0.14, 0.8), (0.66, 0.12, 1.57), (0, 35, 0)),
        P("WingL", orange, (0.07, 0.66, 0.7), (0.66, 0.5, 1.5), (0, 35, 0)),
        P("WingL", orange, (0.07, 0.4, 0.4), (0.6, 0.98, 1.32), (0, 35, 0)),
        P("LegFL", dark, (0.34, 0.34, 0.45), (0.33, -0.33, 0.225)),
        P("LegFL", cream, (0.34, 0.08, 0.1), (0.33, -0.54, 0.05)),
        P("LegBL", dark, (0.34, 0.34, 0.45), (0.33, 0.52, 0.225)),
        P("LegBL", cream, (0.34, 0.08, 0.1), (0.33, 0.31, 0.05)),
    ])
    parts += eyes("Head", 0.3, 1.78, -1.25)
    return bones, parts


def void_cube():
    purple, dark, screen, lilac = "#6a3fe0", "#3a2196", "#1d1640", "#b9a0ff"
    gold, pink, cyan = "#ffc93c", "#ff5fc8", "#5ff0ff"
    bones = mirror_bones({
        "Body": (None, (0, 0, 0.75)), "Crown": ("Body", (0, 0, 1.7)), "Ring": ("Body", (0, 0, 0.52)),
        "FootL": ("Body", (0.4, -0.1, 0.2)),
    })
    parts = [
        P("Body", purple, (1.4, 1.3, 1.2), (0, 0, 0.8)),
        P("Body", dark, (1.5, 1.4, 0.25), (0, 0, 0.3)),
        D("Body", screen, (1.0, 0.05, 0.75), (0, -0.67, 0.92)),
        # ring tilted 12 degrees around the body (one bone, so it can spin)
        P("Ring", gold, (2.0, 0.1, 0.1), (0, -0.95, 0.52), (0, 12, 0)),
        P("Ring", gold, (2.0, 0.1, 0.1), (0, 0.95, 0.52), (0, 12, 0)),
        P("Ring", gold, (0.1, 2.0, 0.1), (0.93, 0, 0.32)),
        P("Ring", gold, (0.1, 2.0, 0.1), (-0.93, 0, 0.72)),
        P("Ring", cyan, (0.22, 0.22, 0.22), (0.93, -0.95, 0.32)),
        P("Ring", pink, (0.22, 0.22, 0.22), (-0.93, -0.95, 0.72)),
        P("Ring", pink, (0.22, 0.22, 0.22), (0.93, 0.95, 0.32)),
        P("Ring", cyan, (0.22, 0.22, 0.22), (-0.93, 0.95, 0.72)),
        P("Crown", gold, (0.6, 0.6, 0.16), (0, 0, 1.75)),
        D("Crown", pink, (0.14, 0.05, 0.1), (0, -0.32, 1.75)),
    ]
    parts += mirror([
        P("Body", lilac, (0.22, 0.22, 0.1), (0.52, -0.48, 1.44)),
        P("Body", lilac, (0.22, 0.22, 0.1), (0.52, 0.48, 1.44)),
        P("Crown", gold, (0.14, 0.14, 0.2), (0.23, -0.23, 1.92)),
        P("Crown", gold, (0.14, 0.14, 0.2), (0.23, 0.23, 1.92)),
        P("Crown", lilac, (0.16, 0.16, 0.16), (0.62, 0.1, 1.72)),
        P("FootL", dark, (0.3, 0.34, 0.2), (0.4, -0.1, 0.1)),
    ])
    parts += eyes("Body", 0.27, 0.97, -0.7, s=0.28)
    return bones, parts


PETS = {"Wolf": wolf, "Bat": bat, "CrystalGolem": crystal_golem, "Dragon": dragon, "VoidCube": void_cube}
SPACING = 3.6


def build(name, location=(0, 0, 0)):
    bones, parts = PETS[name]()
    return bp.build_pet(name, bones, parts, location=location)


def build_all():
    names = list(PETS)
    return [build(n, ((i - (len(names) - 1) / 2) * SPACING, 0, 0)) for i, n in enumerate(names)]
