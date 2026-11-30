"""
Quality Gate Validator (A1-A15 + Rig/Ground/Loop) & GLB Roundtrip Re-Import Verifier
for CrimsonDragon_Hytale V2.

Usage:
  blender -b --factory-startup --python verify_gates_v2.py
"""
import os
import sys
import bpy
import bmesh
from mathutils import Vector
from mathutils.kdtree import KDTree

V2_DIR = r"C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\+1 orb leveling\assets\crimson_dragon_hytale_v2"
BLEND_PATH = os.path.join(V2_DIR, "CrimsonDragon_Hytale.blend")
GLB_PATH = os.path.join(V2_DIR, "CrimsonDragon_Hytale_rig.glb")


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

    mats = len([m for m in me.materials if m is not None])
    loc_ok = Vector(obj.location).length < 1e-4
    scale_ok = (Vector(obj.scale) - Vector((1.0, 1.0, 1.0))).length < 1e-4
    rot_ok = Vector(obj.rotation_euler).length < 1e-4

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
        "nm": non_manifold_edges,
        "uv_layers": uv_layers,
        "uv_oob": uv_oob,
        "mats": mats,
        "xform_ok": loc_ok and scale_ok and rot_ok,
        "unweighted_verts": v_unweighted,
    }


def check_symmetry(meshes):
    """Check both L/R paired vertex mirror symmetry and midline X=0 symmetry."""
    by_name = {o.name: o for o in meshes}
    pairs = [
        ("CrimsonDragon_wing_L", "CrimsonDragon_wing_R"),
        ("CrimsonDragon_foreleg_L", "CrimsonDragon_foreleg_R"),
        ("CrimsonDragon_hindleg_L", "CrimsonDragon_hindleg_R"),
    ]
    midlines = [
        "CrimsonDragon_torso",
        "CrimsonDragon_neck",
        "CrimsonDragon_head",
        "CrimsonDragon_jaw",
        "CrimsonDragon_tail_1",
        "CrimsonDragon_tail_2",
        "CrimsonDragon_tail_3",
    ]

    all_pts = [v.co.copy() for o in meshes for v in o.data.vertices]
    lo = Vector((min(p.x for p in all_pts), min(p.y for p in all_pts), min(p.z for p in all_pts)))
    hi = Vector((max(p.x for p in all_pts), max(p.y for p in all_pts), max(p.z for p in all_pts)))
    max_dim = max(hi - lo) or 1.0

    max_abs_err = 0.0
    for ln, rn in pairs:
        if ln not in by_name or rn not in by_name:
            continue
        pts_l = [v.co.copy() for v in by_name[ln].data.vertices]
        pts_r = [v.co.copy() for v in by_name[rn].data.vertices]
        kd_r = KDTree(len(pts_r))
        for i, p in enumerate(pts_r):
            kd_r.insert(p, i)
        kd_r.balance()
        for p in pts_l:
            q = Vector((-p.x, p.y, p.z))
            max_abs_err = max(max_abs_err, kd_r.find(q)[2])

        kd_l = KDTree(len(pts_l))
        for i, p in enumerate(pts_l):
            kd_l.insert(p, i)
        kd_l.balance()
        for p in pts_r:
            q = Vector((-p.x, p.y, p.z))
            max_abs_err = max(max_abs_err, kd_l.find(q)[2])

    for mn in midlines:
        if mn not in by_name:
            continue
        pts = [v.co.copy() for v in by_name[mn].data.vertices]
        kd = KDTree(len(pts))
        for i, p in enumerate(pts):
            kd.insert(p, i)
        kd.balance()
        for p in pts:
            q = Vector((-p.x, p.y, p.z))
            max_abs_err = max(max_abs_err, kd.find(q)[2])

    return max_abs_err, max_abs_err / max_dim


def check_idle_ground_and_loop(meshes):
    """Verify Idle frames 1..60 keep paws planted at Z=0 and loop frame 1 == frame 61."""
    scene = bpy.context.scene
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    if not arms:
        return 0.0, 0.0, 999.0
    arm = arms[0]
    arm.data.pose_position = "POSE"

    dg = bpy.context.evaluated_depsgraph_get()
    min_zs = []
    for f in (1, 16, 31, 46, 60):
        scene.frame_set(f)
        dg.update()
        z_low = 1e9
        for o in meshes:
            eo = o.evaluated_get(dg)
            me = eo.to_mesh()
            for v in me.vertices:
                z_low = min(z_low, (o.matrix_world @ v.co).z)
            eo.to_mesh_clear()
        min_zs.append(z_low)

    # Loop check: frame 1 vs frame 61 pose bones
    scene.frame_set(1)
    p1 = {pb.name: (pb.location.copy(), pb.rotation_euler.copy()) for pb in arm.pose.bones}
    scene.frame_set(61)
    loop_err = 0.0
    for pb in arm.pose.bones:
        l1, r1 = p1[pb.name]
        loop_err = max(loop_err, (pb.location - l1).length, (Vector(pb.rotation_euler) - Vector(r1)).length)
    scene.frame_set(0)
    return min(min_zs), max(min_zs), loop_err


def run_checks():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    meshes = sorted(
        [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("CrimsonDragon_")],
        key=lambda o: o.name,
    )
    reports = [check_mesh_gates(o) for o in meshes]
    total_tris = sum(r["tris"] for r in reports)
    sym_abs_err, sym_norm_err = check_symmetry(meshes)

    all_verts = [v.co for o in meshes for v in o.data.vertices]
    min_x = min(v.x for v in all_verts)
    max_x = max(v.x for v in all_verts)
    min_y = min(v.y for v in all_verts)
    max_y = max(v.y for v in all_verts)
    min_z = min(v.z for v in all_verts)
    max_z = max(v.z for v in all_verts)

    anim_z_min, anim_z_max, loop_err = check_idle_ground_and_loop(meshes)

    print("=== V2 QUALITY GATES REPORT ===")
    print(f"Total Meshes: {len(meshes)} (Expected: 13) | Total Tris: {total_tris} (Limit: 20000)")
    print(f"Dimensions (studs): W={max_x-min_x:.2f}, D={max_y-min_y:.2f}, H={max_z-min_z:.2f}")
    print(f"Ground contact min_Z: {min_z:.6f} (Required: [-0.002, +0.005])")
    print(f"A15 X-Symmetry max error: abs={sym_abs_err:.6f} norm={sym_norm_err:.6f} (Limit: <= 0.001)")
    print(f"Idle Anim ground Z range: [{anim_z_min:.5f}, {anim_z_max:.5f}] | loop_err={loop_err:.6f}")

    fails = []
    if len(meshes) != 13:
        fails.append(f"MESH_COUNT({len(meshes)}!=13)")
    if total_tris > 20000:
        fails.append(f"A1_TOTAL_TRIS({total_tris}>20000)")
    if sym_abs_err > 0.001:
        fails.append(f"A15_SYMMETRY({sym_abs_err:.6f}>0.001)")
    if not (-0.002 <= min_z <= 0.005):
        fails.append(f"GROUND_MIN_Z({min_z:.6f})")
    if anim_z_min < -0.005 or anim_z_max > 0.005 or loop_err > 1e-4:
        fails.append(f"IDLE_ANIM(z=[{anim_z_min:.4f},{anim_z_max:.4f}],loop={loop_err:.5f})")

    for r in reports:
        if r["tris"] > 20000:
            fails.append(f"A1_{r['name']}")
        if r["nm"] != 0:
            fails.append(f"A2_nm_{r['name']}({r['nm']})")
        if r["ngons"] != 0:
            fails.append(f"A4_ngons_{r['name']}({r['ngons']})")
        if r["degen"] != 0:
            fails.append(f"A5_degen_{r['name']}({r['degen']})")
        if r["loose"] != 0:
            fails.append(f"A5_loose_{r['name']}({r['loose']})")
        if not r["xform_ok"]:
            fails.append(f"A6_xform_{r['name']}")
        if r["uv_layers"] != 1 or r["uv_oob"] != 0:
            fails.append(f"A8_uv_{r['name']}(layers={r['uv_layers']},oob={r['uv_oob']})")
        if r["mats"] != 1:
            fails.append(f"A10_mat_{r['name']}({r['mats']})")
        if r["unweighted_verts"] != 0:
            fails.append(f"RIG_unweighted_{r['name']}({r['unweighted_verts']})")
        print(
            f"  {r['name']:26s} tris={r['tris']:4d} nm={r['nm']} ngons={r['ngons']} "
            f"degen={r['degen']} loose={r['loose']} uv_oob={r['uv_oob']} unw={r['unweighted_verts']}"
        )

    # GLB Re-import roundtrip check in an empty scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=GLB_PATH)
    imp_arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    imp_all_meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    imp_meshes = [o for o in imp_all_meshes if o.name.startswith("CrimsonDragon_")]
    imp_extra = [o.name for o in imp_all_meshes if not o.name.startswith("CrimsonDragon_") and o.name != "Icosphere"]
    imp_bones = len(imp_arms[0].data.bones) if imp_arms else 0
    imp_imgs = [img for img in bpy.data.images if img.name not in ("Render Result", "Viewer Node") and img.size[0] > 0]
    imp_acts = list(bpy.data.actions)

    print(
        f"GLB Re-Import: Armatures={len(imp_arms)}, Bones={imp_bones}, "
        f"CrimsonDragon_* Meshes={len(imp_meshes)} (UnexpectedMeshes={imp_extra}), "
        f"EmbeddedImages={len(imp_imgs)} {[i.name for i in imp_imgs]}, "
        f"Actions={len(imp_acts)} {[a.name for a in imp_acts]}"
    )

    if len(imp_arms) != 1:
        fails.append(f"GLB_ARMATURES({len(imp_arms)})")
    if imp_bones != 14:
        fails.append(f"GLB_BONES({imp_bones})")
    if len(imp_meshes) != 13 or len(imp_extra) != 0:
        fails.append(f"GLB_MESHES({len(imp_meshes)},extra={imp_extra})")
    if len(imp_imgs) < 2:
        fails.append(f"GLB_EMBEDDED_IMAGES({len(imp_imgs)})")
    if len(imp_acts) < 1:
        fails.append(f"GLB_ACTIONS({len(imp_acts)})")

    print("GATE_STATUS:", "PASS" if not fails else f"FAIL: {fails}")


if __name__ == "__main__":
    run_checks()
