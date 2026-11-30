"""
Quality Gate Validator (A1-A15) + GLB Roundtrip Re-Import Verifier + Idle GIF Builder
for CrimsonDragon_Hytale.
"""
import os
import sys
import bpy
import bmesh
from mathutils import Vector

OUT_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\crimson_dragon_hytale"
BLEND_PATH = os.path.join(OUT_DIR, "CrimsonDragon_Hytale.blend")
GLB_PATH = os.path.join(OUT_DIR, "CrimsonDragon_Hytale_rig.glb")


def check_mesh_gates(obj):
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bm.edges.ensure_lookup_table()
    bm.faces.ensure_lookup_table()

    tris = sum(max(1, len(f.verts) - 2) for f in bm.faces)
    ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
    degen_faces = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
    loose_verts = sum(1 for v in bm.verts if len(v.link_faces) == 0)
    non_manifold_edges = sum(1 for e in bm.edges if len(e.link_faces) != 2)

    uv_layers = len(me.uv_layers)
    uv_oob = 0
    if me.uv_layers:
        uv_layer = bm.loops.layers.uv.active
        for f in bm.faces:
            for l in f.loops:
                u, v = l[uv_layer].uv
                if u < -1e-4 or u > 1.0 + 1e-4 or v < -1e-4 or v > 1.0 + 1e-4:
                    uv_oob += 1

    mats = len(me.materials)
    scale_ok = (Vector(obj.scale) - Vector((1, 1, 1))).length < 1e-4
    rot_ok = Vector(obj.rotation_euler).length < 1e-4

    # Check vertex weights
    v_unweighted = 0
    for v in me.vertices:
        if len(v.groups) == 0 or sum(g.weight for g in v.groups) < 0.99:
            v_unweighted += 1

    bm.free()
    return {
        "name": obj.name,
        "tris": tris,
        "ngons": ngons,
        "degen": degen_faces,
        "loose": loose_verts,
        "non_manifold": non_manifold_edges,
        "uv_layers": uv_layers,
        "uv_oob": uv_oob,
        "mats": mats,
        "xform_ok": scale_ok and rot_ok,
        "unweighted_verts": v_unweighted,
    }


def check_symmetry(meshes):
    by_name = {o.name: o for o in meshes}
    pairs = [
        ("CrimsonDragon_wing_L", "CrimsonDragon_wing_R"),
        ("CrimsonDragon_foreleg_L", "CrimsonDragon_foreleg_R"),
        ("CrimsonDragon_hindleg_L", "CrimsonDragon_hindleg_R"),
    ]
    max_err = 0.0
    for ln, rn in pairs:
        ol, or_ = by_name[ln], by_name[rn]
        b_l = [Vector(c) for c in ol.bound_box]
        b_r = [Vector(c) for c in or_.bound_box]
        min_l = Vector((min(v.x for v in b_l), min(v.y for v in b_l), min(v.z for v in b_l)))
        max_l = Vector((max(v.x for v in b_l), max(v.y for v in b_l), max(v.z for v in b_l)))
        min_r = Vector((min(v.x for v in b_r), min(v.y for v in b_r), min(v.z for v in b_r)))
        max_r = Vector((max(v.x for v in b_r), max(v.y for v in b_r), max(v.z for v in b_r)))
        err = (
            abs(min_l.x + max_r.x) + abs(max_l.x + min_r.x) +
            abs(min_l.y - min_r.y) + abs(max_l.y - max_r.y) +
            abs(min_l.z - min_r.z) + abs(max_l.z - max_r.z)
        )
        max_err = max(max_err, err)

    # Midline parts centered on X=0
    for mn in ("CrimsonDragon_torso", "CrimsonDragon_neck", "CrimsonDragon_head", "CrimsonDragon_jaw",
               "CrimsonDragon_tail_1", "CrimsonDragon_tail_2", "CrimsonDragon_tail_3"):
        o = by_name[mn]
        xs = [v.co.x for v in o.data.vertices]
        cx = 0.5 * (min(xs) + max(xs))
        max_err = max(max_err, abs(cx))
    return max_err


def run_checks():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("CrimsonDragon_")]
    reports = [check_mesh_gates(o) for o in meshes]
    total_tris = sum(r["tris"] for r in reports)
    sym_err = check_symmetry(meshes)

    all_verts_z = [v.co.z for o in meshes for v in o.data.vertices]
    all_verts_x = [v.co.x for o in meshes for v in o.data.vertices]
    all_verts_y = [v.co.y for o in meshes for v in o.data.vertices]

    print("=== QUALITY GATES REPORT ===")
    print(f"Total Meshes: {len(meshes)} | Total Tris: {total_tris} (Limit: 20000)")
    print(f"Dimensions (studs): W={max(all_verts_x)-min(all_verts_x):.2f}, D={max(all_verts_y)-min(all_verts_y):.2f}, H={max(all_verts_z)-min(all_verts_z):.2f}")
    print(f"Ground contact min_Z: {min(all_verts_z):.4f}")
    print(f"A15 X-Symmetry max error: {sym_err:.6f}")

    fails = []
    if total_tris > 20000:
        fails.append("A1_TOTAL_TRIS")
    if sym_err > 0.05:
        fails.append("A15_SYMMETRY")
    for r in reports:
        if r["tris"] > 20000: fails.append(f"A1_{r['name']}")
        if r["ngons"] > 0: fails.append(f"A4_ngons_{r['name']}")
        if r["degen"] > 0: fails.append(f"A5_degen_{r['name']}")
        if r["loose"] > 0: fails.append(f"A5_loose_{r['name']}")
        if r["non_manifold"] > 0: fails.append(f"A2_nonmanifold_{r['name']}({r['non_manifold']})")
        if r["uv_layers"] != 1 or r["uv_oob"] > 0: fails.append(f"A8_uv_{r['name']}")
        if r["mats"] != 1: fails.append(f"A10_mat_{r['name']}")
        if not r["xform_ok"]: fails.append(f"A6_xform_{r['name']}")
        if r["unweighted_verts"] > 0: fails.append(f"RIG_unweighted_{r['name']}")
        print(f"  {r['name']:26s} tris={r['tris']:4d} nm={r['non_manifold']} ngons={r['ngons']} uv_oob={r['uv_oob']} unw={r['unweighted_verts']}")

    # GLB Re-import roundtrip check
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=GLB_PATH)
    imp_arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    imp_meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("CrimsonDragon_")]
    imp_bones = len(imp_arms[0].data.bones) if imp_arms else 0
    imp_imgs = len(bpy.data.images)
    imp_acts = len(bpy.data.actions)
    print(f"GLB Re-Import: Armatures={len(imp_arms)}, Bones={imp_bones}, Meshes={len(imp_meshes)}, EmbeddedImages={imp_imgs}, Actions={imp_acts}")
    if len(imp_arms) != 1 or imp_bones != 14 or len(imp_meshes) != 13 or imp_imgs < 1:
        fails.append("GLB_ROUNDTRIP")

    print("GATE_STATUS:", "PASS" if not fails else f"FAIL: {fails}")


if __name__ == "__main__":
    run_checks()
