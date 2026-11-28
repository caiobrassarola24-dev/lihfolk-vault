"""pets_world1b.py: the 3 pets that complete the World 1 paid eggs (owner 2026-11-12, reference egg panels).

VoidReaper (Chaos Egg x50, 1%), StarAngel (Celestial x52, 8.4%), AuroraBird (Celestial x80, 4.2%).
Same house style and conventions as pets_world1.py: studs, pets face -Y, feet on z = 0, "Left" = +X.
Bone names follow the follower animator in OrbitPetsClient (Body, Head, Wing1L/Wing2L, Crown, Tail1/2, ArmL, FootL).
Usage inside Blender:
    import sys, importlib
    sys.path.append(r"<folder of this file>")
    import blockpet as bp, pets_world1b as pb; importlib.reload(bp); importlib.reload(pb)
    result = pb.build_all()
"""
import blockpet as bp

P, mirror, mirror_bones, eyes = bp.P, bp.mirror, bp.mirror_bones, bp.eyes
INK, WHITE = bp.INK, bp.WHITE


def D(bone, color, size, pos, rot=None):
    """decal: a thin detail box that stays out of the outline hull"""
    return P(bone, color, size, pos, rot, outline=False)


def void_reaper():
    robe, hood, hem, void, glow, bone_c = "#2a2238", "#1f1a2c", "#4b2b7a", "#0d0a14", "#ff3048", "#d8d2e8"
    purple, membrane = "#8b3cf0", "#6a2bd1"
    bones = mirror_bones({
        "Body": (None, (0, 0, 0.9)), "Head": ("Body", (0, 0, 1.3)), "HornL": ("Head", (0.35, 0.05, 2.15)),
        "Tail1": ("Body", (0, 0, 0.55)),
        "Wing1L": ("Body", (0.4, 0.25, 1.2)), "Wing2L": ("Wing1L", (1.0, 0.3, 1.3)),
        "ArmL": ("Body", (0.55, 0, 1.15)),
    })
    parts = [
        P("Body", robe, (1.0, 0.9, 0.8), (0, 0, 0.95)),
        P("Body", hem, (1.1, 1.0, 0.14), (0, 0, 0.6)),
        D("Body", purple, (0.14, 0.05, 0.5), (0, -0.47, 0.95)),
        P("Tail1", robe, (0.75, 0.65, 0.4), (0, 0.02, 0.38)),
        P("Tail1", hem, (0.45, 0.45, 0.3), (0, 0.06, 0.12)),
        P("Head", hood, (1.15, 1.0, 1.0), (0, 0, 1.75)),
        P("Head", hood, (0.5, 0.5, 0.3), (0, 0.22, 2.35)),
        D("Head", void, (0.82, 0.05, 0.62), (0, -0.51, 1.68)),
        P("Head", hem, (1.2, 1.05, 0.12), (0, 0, 1.3)),
    ]
    parts += mirror([
        D("Head", glow, (0.22, 0.05, 0.12), (0.2, -0.54, 1.74)),
        P("HornL", purple, (0.16, 0.16, 0.42), (0.38, 0.05, 2.32), (0, 22, 0)),
        P("HornL", glow, (0.1, 0.1, 0.16), (0.45, 0.05, 2.55), (0, 22, 0)),
        P("Wing1L", hood, (0.7, 0.12, 0.18), (0.75, 0.25, 1.4)),
        P("Wing1L", membrane, (0.65, 0.08, 0.55), (0.75, 0.25, 1.05)),
        P("Wing2L", hood, (0.6, 0.12, 0.18), (1.3, 0.3, 1.5)),
        P("Wing2L", membrane, (0.55, 0.08, 0.5), (1.3, 0.3, 1.15)),
        P("Wing2L", membrane, (0.2, 0.08, 0.2), (1.18, 0.3, 0.82)),
        P("Wing2L", glow, (0.12, 0.12, 0.2), (1.62, 0.3, 1.66)),
        P("ArmL", robe, (0.3, 0.35, 0.5), (0.62, 0, 1.0)),
        P("ArmL", bone_c, (0.22, 0.22, 0.2), (0.64, -0.05, 0.68)),
    ])
    return bones, parts


def star_angel():
    robe, hem, gold, skin, hair, wing, sky = "#f4f1ff", "#dfe8ff", "#ffcf4a", "#ffe0c2", "#ffd75e", "#ffffff", "#bfe0ff"
    bones = mirror_bones({
        "Body": (None, (0, 0, 0.8)), "Head": ("Body", (0, 0, 1.2)), "Crown": ("Head", (0, 0, 2.45)),
        "Wing1L": ("Body", (0.35, 0.3, 1.1)), "Wing2L": ("Wing1L", (0.95, 0.35, 1.25)),
        "ArmL": ("Body", (0.5, 0, 1.05)), "FootL": ("Body", (0.18, 0, 0.42)),
    })
    parts = [
        P("Body", robe, (0.8, 0.7, 0.7), (0, 0, 0.8)),
        P("Body", gold, (0.84, 0.74, 0.1), (0, 0, 0.88)),
        P("Body", hem, (0.92, 0.82, 0.16), (0, 0, 0.48)),
        D("Body", gold, (0.16, 0.05, 0.16), (0, -0.37, 0.7), (0, 45, 0)),
        P("Head", skin, (1.0, 0.9, 0.85), (0, 0, 1.62)),
        P("Head", hair, (1.06, 0.96, 0.25), (0, 0.03, 2.05)),
        P("Head", hair, (1.06, 0.3, 0.75), (0, 0.33, 1.72)),
        D("Head", "#ff8fb1", (0.16, 0.05, 0.08), (0, -0.46, 1.4)),
        P("Crown", gold, (0.7, 0.1, 0.1), (0, -0.32, 2.45)),
        P("Crown", gold, (0.7, 0.1, 0.1), (0, 0.32, 2.45)),
        P("Crown", gold, (0.1, 0.7, 0.1), (0.32, 0, 2.45)),
        P("Crown", gold, (0.1, 0.7, 0.1), (-0.32, 0, 2.45)),
    ]
    parts += mirror([
        P("Head", hair, (0.2, 0.7, 0.5), (0.5, 0.05, 1.78)),
        P("Wing1L", wing, (0.6, 0.1, 0.7), (0.65, 0.3, 1.2)),
        P("Wing1L", sky, (0.3, 0.1, 0.25), (0.55, 0.3, 0.78)),
        P("Wing2L", wing, (0.55, 0.1, 0.62), (1.15, 0.35, 1.38)),
        P("Wing2L", sky, (0.3, 0.1, 0.25), (1.35, 0.35, 1.78)),
        P("Wing2L", sky, (0.22, 0.1, 0.22), (1.22, 0.35, 0.98)),
        P("ArmL", skin, (0.22, 0.25, 0.36), (0.52, 0, 0.88)),
        P("ArmL", robe, (0.3, 0.32, 0.26), (0.52, 0, 1.06)),
        P("FootL", gold, (0.22, 0.26, 0.14), (0.18, -0.02, 0.34)),
    ])
    parts += eyes("Head", 0.25, 1.62, -0.46)
    return bones, parts


def aurora_bird():
    white, light, blue, deep, beak = "#f5f9ff", "#cfe4ff", "#5aa8ff", "#2f6fd6", "#ffb23e"
    bones = mirror_bones({
        "Body": (None, (0, 0.05, 0.85)), "Head": ("Body", (0, -0.3, 1.25)), "Crown": ("Head", (0, -0.15, 2.05)),
        "Wing1L": ("Body", (0.45, 0.1, 1.15)), "Wing2L": ("Wing1L", (1.05, 0.15, 1.3)),
        "Tail1": ("Body", (0, 0.55, 0.8)), "Tail2": ("Tail1", (0, 0.95, 0.85)),
        "FootL": ("Body", (0.2, -0.05, 0.45)),
    })
    parts = [
        P("Body", white, (0.9, 1.1, 0.8), (0, 0.05, 0.85)),
        D("Body", light, (0.6, 0.05, 0.5), (0, -0.52, 0.8)),
        P("Head", white, (0.95, 0.85, 0.85), (0, -0.35, 1.62)),
        P("Head", beak, (0.32, 0.36, 0.22), (0, -0.9, 1.52)),
        P("Head", "#e8902a", (0.24, 0.26, 0.12), (0, -0.85, 1.36)),
        P("Head", light, (0.97, 0.3, 0.2), (0, -0.2, 2.0)),
        P("Crown", blue, (0.14, 0.3, 0.4), (0, -0.2, 2.2), (-25, 0, 0)),
        P("Crown", deep, (0.12, 0.26, 0.34), (0, 0.05, 2.15), (-35, 0, 0)),
        P("Tail1", light, (0.5, 0.5, 0.25), (0, 0.75, 0.8)),
        P("Tail2", blue, (0.6, 0.5, 0.15), (0, 1.1, 0.9), (-20, 0, 0)),
        P("Tail2", deep, (0.3, 0.3, 0.12), (0, 1.35, 1.0), (-20, 0, 0)),
    ]
    parts += mirror([
        P("Wing1L", white, (0.65, 0.6, 0.16), (0.75, 0.1, 1.15)),
        P("Wing1L", blue, (0.65, 0.14, 0.18), (0.75, 0.38, 1.15)),
        P("Wing2L", light, (0.6, 0.55, 0.14), (1.3, 0.15, 1.3)),
        P("Wing2L", blue, (0.25, 0.5, 0.14), (1.62, 0.2, 1.35)),
        P("Wing2L", deep, (0.16, 0.32, 0.14), (1.8, 0.2, 1.4)),
        P("FootL", beak, (0.16, 0.2, 0.22), (0.2, -0.05, 0.36)),
    ])
    parts += eyes("Head", 0.26, 1.66, -0.78)
    return bones, parts


PETS = {"VoidReaper": void_reaper, "StarAngel": star_angel, "AuroraBird": aurora_bird}
SPACING = 3.6


def build(name, location=(0, 0, 0)):
    bones, parts = PETS[name]()
    return bp.build_pet(name, bones, parts, location=location)


def build_all(offset_y=8.0):
    names = list(PETS)
    return [build(n, ((i - (len(names) - 1) / 2) * SPACING, offset_y, 0)) for i, n in enumerate(names)]
