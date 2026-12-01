"""
Assembler, Rigger & Studio Renderer for CrimsonDragon_Hytale V2.

Usage:
  blender -b --factory-startup --python build_crimson_dragon_v2.py
  blender -b --factory-startup --python build_crimson_dragon_v2.py -- idle
"""
import os
import sys
import math
import bmesh
import bpy
from mathutils import Vector, Matrix, Euler

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import voxel_kit as vk
import parts_body_head as pbh
import parts_legs_pauldrons as plp
import parts_wings_tail as pwt


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "NONE"
    scene.unit_settings.scale_length = 1.0


def build_r6_scale_dummy(mat):
    """1.25x miniature blocky R6 scale reference next to front-left paw (+X, -Y)."""
    uv_reg = vk.load_uv_reg()
    bm, uv = vk.make_bm()
    s = 1.25
    cx, cy = 4.65, -3.85
    vk.add_px_box(bm, uv, uv_reg, (cx - 0.11 * s, cy, 0.20 * s), (0.18 * s, 0.18 * s, 0.40 * s), tile="scale_dummy")
    vk.add_px_box(bm, uv, uv_reg, (cx + 0.11 * s, cy, 0.20 * s), (0.18 * s, 0.18 * s, 0.40 * s), tile="scale_dummy")
    vk.add_px_box(bm, uv, uv_reg, (cx,            cy, 0.60 * s), (0.40 * s, 0.20 * s, 0.40 * s), tile="scale_dummy")
    vk.add_px_box(bm, uv, uv_reg, (cx - 0.29 * s, cy, 0.60 * s), (0.16 * s, 0.18 * s, 0.40 * s), tile="scale_dummy")
    vk.add_px_box(bm, uv, uv_reg, (cx + 0.29 * s, cy, 0.60 * s), (0.16 * s, 0.18 * s, 0.40 * s), tile="scale_dummy")
    vk.add_px_box(bm, uv, uv_reg, (cx,            cy, 0.91 * s), (0.22 * s, 0.22 * s, 0.22 * s), tile="scale_dummy")
    dummy_obj = vk.finish_bm("Preview_R6_ScaleDummy", bm, mat)
    dummy_obj.hide_render = True
    return dummy_obj


def rig_dragon(bone_groups):
    """Build 14-bone CrimsonDragon_Rig from vk.SPEC['bones'], apply xforms & assign 100% rigid weights."""
    arm_data = bpy.data.armatures.new("CrimsonDragon_Armature")
    arm_obj = bpy.data.objects.new("CrimsonDragon_Rig", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    for bname, (parent_name, head_xyz, tail_xyz) in vk.SPEC["bones"].items():
        eb = arm_data.edit_bones.new(bname)
        eb.head = Vector(head_xyz)
        eb.tail = Vector(tail_xyz)
        if parent_name:
            eb.parent = arm_data.edit_bones[parent_name]

    bpy.ops.object.mode_set(mode="OBJECT")

    all_meshes = []
    for objs, bname in bone_groups:
        for obj in objs:
            bpy.ops.object.select_all(action="DESELECT")
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            vg = obj.vertex_groups.new(name=bname)
            vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
            obj.parent = arm_obj
            mod = obj.modifiers.new(name="Armature", type="ARMATURE")
            mod.object = arm_obj
            all_meshes.append(obj)

    return arm_obj, all_meshes


def _set_pose_from_arm_delta(pb, D_self, D_parent):
    """
    Convert desired armature-space delta transform D_self (given parent delta D_parent)
    into exact bone-local location and XYZ rotation_euler.
    """
    B = pb.bone.matrix_local
    M_local = B.inverted() @ D_parent.inverted() @ D_self @ B
    loc, rot_q, _ = M_local.decompose()
    pb.location = loc
    pb.rotation_euler = rot_q.to_euler("XYZ")


def animate_boss_idle(arm_obj, n_frames=60):
    """
    Author 60-frame looping breathing 'Idle' animation at 30 fps:
      - Subtle chest heave + pitch on torso
      - Exact opposite leg counter-heave so all 4 paws stay planted at Z=0
      - Neck/head breathing counter-nod & subtle gaze sway
      - Jaw breathing snarl
      - Mirror-symmetric wing breathing flap
      - Progressive 3-segment tail sway
    """
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = n_frames

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    bones_spec = vk.SPEC["bones"]
    rest_heads = {name: Vector(data[1]) for name, data in bones_spec.items()}
    parents = {name: data[0] for name, data in bones_spec.items()}

    def rot_around(pivot, rx_deg=0.0, ry_deg=0.0, rz_deg=0.0):
        R = Euler((math.radians(rx_deg), math.radians(ry_deg), math.radians(rz_deg)), "XYZ").to_matrix().to_4x4()
        return Matrix.Translation(pivot) @ R @ Matrix.Translation(-pivot)

    TAU = 2.0 * math.pi
    for f in range(1, n_frames + 2):
        scene.frame_set(f)
        ph = TAU * ((f - 1) / float(n_frames))

        deltas = {"root": Matrix.Identity(4)}

        # Torso: breathing chest heave (+Z) + gentle pitch around torso head
        heave = math.sin(ph) * 0.085
        torso_pitch = math.sin(ph - 0.15) * 1.4
        deltas["torso"] = (
            Matrix.Translation(Vector((0.0, 0.0, heave)))
            @ rot_around(rest_heads["torso"], rx_deg=torso_pitch)
        )

        # Legs: exact opposite counter-heave (D_leg = Identity) so paws stay locked on Z=0
        for lname in ("foreleg_L", "foreleg_R", "hindleg_L", "hindleg_R"):
            deltas[lname] = Matrix.Identity(4)

        # Neck & Head: counter-stabilizing breathing nod + gentle gaze sway
        deltas["neck"] = deltas["torso"] @ rot_around(
            rest_heads["neck"],
            rx_deg=-math.sin(ph - 0.25) * 2.8,
            rz_deg=math.sin(ph) * 2.0,
        )
        deltas["head"] = deltas["neck"] @ rot_around(
            rest_heads["head"],
            rx_deg=math.sin(ph - 0.50) * 3.4,
            rz_deg=-math.sin(ph - 0.25) * 2.6,
        )

        # Jaw: breathing snarl (+X opens lower jaw further without clipping upper fangs)
        deltas["jaw"] = deltas["head"] @ rot_around(
            rest_heads["jaw"],
            rx_deg=3.5 + math.sin(ph - 0.35) * 3.5,
        )

        # Wings: symmetric slow breathing flap & pitch (upward bias keeps wingtips cleanly above Z=0)
        for wname, sgn in (("wing_L", 1.0), ("wing_R", -1.0)):
            deltas[wname] = deltas["torso"] @ rot_around(
                rest_heads[wname],
                rx_deg=math.sin(ph - 0.40) * 2.5,
                ry_deg=-sgn * (2.6 + math.sin(ph - 0.20) * 2.6),
                rz_deg=sgn * math.sin(ph - 0.50) * 2.5,
            )

        # Tail: progressive 3-segment sinuous sway (gentle upward bias keeps tail_2 safely above Z=0)
        tail_params = (
            ("tail_1", 0.30, 5.5, 0.6),
            ("tail_2", 0.85, 8.5, 0.8),
            ("tail_3", 1.40, 11.5, 1.2),
        )
        for tname, lag, amp_z, amp_x in tail_params:
            par = parents[tname]
            deltas[tname] = deltas[par] @ rot_around(
                rest_heads[tname],
                rx_deg=0.7 + math.sin(ph - lag) * amp_x,
                rz_deg=math.sin(ph - lag) * amp_z,
            )

        for bname, D_self in deltas.items():
            pb = arm_obj.pose.bones[bname]
            par = parents[bname]
            D_par = deltas[par] if par else Matrix.Identity(4)
            _set_pose_from_arm_delta(pb, D_self, D_par)
            pb.keyframe_insert("location", frame=f)
            pb.keyframe_insert("rotation_euler", frame=f)

    if arm_obj.animation_data and arm_obj.animation_data.action:
        arm_obj.animation_data.action.name = "Idle"

    bpy.ops.object.mode_set(mode="OBJECT")


def setup_studio():
    scene = bpy.context.scene
    eevee_items = bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    scene.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in eevee_items else "BLENDER_EEVEE_NEXT"

    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.24

    world = bpy.data.worlds.new("World")
    scene.world = world
    nt = world.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()
    out_w = nodes.new("ShaderNodeOutputWorld")
    mix_s = nodes.new("ShaderNodeMixShader")
    lp = nodes.new("ShaderNodeLightPath")
    bg_cam = nodes.new("ShaderNodeBackground")
    bg_cam.inputs[0].default_value = vk.srgb("#15141A")
    bg_cam.inputs[1].default_value = 1.00
    bg_env = nodes.new("ShaderNodeBackground")
    bg_env.inputs[0].default_value = vk.srgb("#382A33")
    bg_env.inputs[1].default_value = 1.25
    links.new(lp.outputs["Is Camera Ray"], mix_s.inputs["Fac"])
    links.new(bg_env.outputs["Background"], mix_s.inputs[1])
    links.new(bg_cam.outputs["Background"], mix_s.inputs[2])
    links.new(mix_s.outputs["Shader"], out_w.inputs["Surface"])

    def add_sun(name, energy, rot_deg, color, angle_deg=20.0):
        ld = bpy.data.lights.new(name=name, type="SUN")
        ld.energy = energy
        ld.color = color
        ld.angle = math.radians(angle_deg)
        lo = bpy.data.objects.new(name=name, object_data=ld)
        bpy.context.collection.objects.link(lo)
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        return lo

    add_sun("KeySun",    2.65, (42, -18,  36), (1.00, 0.97, 0.94), angle_deg=20.0)
    add_sun("FrontFill", 1.90, (64,   8, -18), (0.98, 0.96, 0.98), angle_deg=26.0)
    add_sun("BackRim",   1.85, (48,  14, 162), (1.00, 0.90, 0.80), angle_deg=22.0)
    add_sun("SideFill",  1.80, (52,  24, -95), (0.97, 0.97, 1.00), angle_deg=28.0)
    # Gentle lower-front bounce so shadowed wing arm & lower trident facets never crush pitch-black
    add_sun("SoftBounce", 0.55, (118, 0, -40), (1.00, 0.88, 0.84), angle_deg=55.0)
    bot_sun = add_sun("BottomFill", 1.15, (175, 0, 0), (1.00, 0.92, 0.85), angle_deg=42.0)
    bot_sun.hide_render = True

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 68.0
    cam_data.clip_end = 250.0
    cam_obj = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj, bot_sun


def point_camera(cam_obj, pos, target, lens=68.0, roll_deg=0.0):
    cam_obj.data.lens = lens
    cam_obj.location = Vector(pos)
    q = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y")
    if abs(roll_deg) > 1e-3:
        q = q @ Euler((0.0, 0.0, math.radians(roll_deg)), "XYZ").to_quaternion()
    cam_obj.rotation_euler = q.to_euler()


def main():
    os.makedirs(vk.REN_DIR, exist_ok=True)
    os.makedirs(vk.ANIM_DIR, exist_ok=True)
    render_idle = ("idle" in sys.argv)

    reset_scene()
    mat = vk.make_pixel_art_material()
    uv_reg = vk.load_uv_reg()

    g_torso = pbh.build_torso(mat, uv_reg)
    g_neck  = pbh.build_neck(mat, uv_reg)
    g_head, g_jaw = pbh.build_head_and_jaw(mat, uv_reg)
    g_wl = pwt.build_wing( 1, mat, uv_reg)
    g_wr = pwt.build_wing(-1, mat, uv_reg)
    g_fl = plp.build_foreleg( 1, mat, uv_reg)
    g_fr = plp.build_foreleg(-1, mat, uv_reg)
    g_hl = plp.build_hindleg( 1, mat, uv_reg)
    g_hr = plp.build_hindleg(-1, mat, uv_reg)
    g_tails = pwt.build_tail_segments(mat, uv_reg)

    bone_groups = [
        (g_torso,    "torso"),
        (g_neck,     "neck"),
        (g_head,     "head"),
        (g_jaw,      "jaw"),
        (g_wl,       "wing_L"),
        (g_wr,       "wing_R"),
        (g_fl,       "foreleg_L"),
        (g_fr,       "foreleg_R"),
        (g_hl,       "hindleg_L"),
        (g_hr,       "hindleg_R"),
        (g_tails[0], "tail_1"),
        (g_tails[1], "tail_2"),
        (g_tails[2], "tail_3"),
    ]
    arm_obj, all_meshes = rig_dragon(bone_groups)

    animate_boss_idle(arm_obj, n_frames=60)
    bpy.context.scene.frame_set(0)

    # Export clean GLB (ONLY Armature + 13 CrimsonDragon_* meshes; NO dummy, NO studio lights/cameras)
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.context.scene.objects:
        o.select_set(o == arm_obj or o.parent == arm_obj)
    bpy.context.view_layer.objects.active = arm_obj

    glb_path = os.path.join(vk.V2_DIR, "CrimsonDragon_Hytale_rig.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        use_selection=True,
        export_format="GLB",
        export_image_format="AUTO",
        export_yup=True,
        export_skins=True,
        export_animations=True,
    )
    print("GLB_OK ->", glb_path)

    # Preview dummy + EEVEE Studio setup
    dummy_obj = build_r6_scale_dummy(mat)
    cam, bot_sun = setup_studio()
    scene = bpy.context.scene

    # Put armature in exact REST pose for all static turnaround + closeup renders
    arm_obj.data.pose_position = "REST"
    scene.frame_set(0)

    # 10 Turnaround Views: (name, pos, target, lens, res_x, res_y, show_dummy, roll_deg, use_bot_fill)
    # Calibrated to exact H=9.0 (Z=0..9.0), wings X=+-8.2 Y=-0.5..+6.85, tail Y=+11.6..+12.5
    views = [
        ("view_front",      (  0.0, -45.5,  4.45), (0.0,  1.20, 4.45), 68.0, 960, 520, False,  0.0, False),
        ("view_left_side",  ( 50.0,  2.55,  4.45), (0.0,  2.55, 4.45), 68.0, 960, 520, False,  0.0, False),
        ("view_back",       (  0.0,  47.5,  4.45), (0.0,  1.50, 4.45), 68.0, 960, 520, False,  0.0, False),
        ("view_right_side", (-50.0,  2.55,  4.45), (0.0,  2.55, 4.45), 68.0, 960, 520, False,  0.0, False),
        ("view_q_fl",       ( 28.5, -27.5, 10.20), (0.0,  2.20, 4.10), 54.0, 960, 520, False,  0.0, False),
        ("view_q_fr",       (-28.5, -27.5, 10.20), (0.0,  2.20, 4.10), 54.0, 960, 520, False,  0.0, False),
        ("view_q_bl",       ( 28.5,  29.5, 10.60), (0.0,  2.40, 4.10), 54.0, 960, 520, False,  0.0, False),
        ("view_q_br",       (-28.5,  29.5, 10.60), (0.0,  2.40, 4.10), 54.0, 960, 520, False,  0.0, False),
        ("view_top",        (  0.0,  2.55, 84.00), (0.0,  2.55, 4.00), 60.0, 960, 440, False, 90.0, False),
        ("view_bottom",     (  0.0,  2.55,-76.00), (0.0,  2.55, 4.00), 60.0, 960, 440, False, 90.0, True),
    ]
    for vname, cpos, ctgt, lens, rx, ry, show_d, roll, use_bot in views:
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        dummy_obj.hide_render = not show_d
        bot_sun.hide_render = not use_bot
        point_camera(cam, cpos, ctgt, lens=lens, roll_deg=roll)
        scene.render.filepath = os.path.join(vk.REN_DIR, f"{vname}.png")
        bpy.ops.render.render(write_still=True)

    bot_sun.hide_render = True
    dummy_obj.hide_render = True

    # 7 Closeups: (name, pos, target, lens, res_x, res_y)
    closeups = [
        ("c_head",       ( 8.6, -12.8, 7.25), (-0.15, -5.45, 6.45), 48.0, 640, 480),
        ("c_horns_back", ( 0.0,   3.4, 8.45), ( 0.00, -4.60, 7.15), 50.0, 600, 480),
        ("c_pauldron",   ( 7.4,  -5.6, 5.75), ( 2.55, -3.10, 4.55), 64.0, 600, 480),
        ("c_chest",      ( 0.9, -10.4, 3.55), ( 0.00, -3.60, 3.25), 54.0, 600, 480),
        ("c_wing",       (14.4,  -8.0, 9.20), ( 4.75,  1.60, 5.20), 42.0, 600, 480),
        ("c_foot",       ( 5.8,  -7.6, 1.85), ( 2.78, -3.95, 0.52), 64.0, 600, 480),
        ("c_tail",       ( 7.2,  12.6, 4.40), ( 0.00,  9.55, 1.95), 45.0, 640, 480),
    ]
    for cname, cpos, ctgt, lens, rx, ry in closeups:
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        point_camera(cam, cpos, ctgt, lens=lens, roll_deg=0.0)
        scene.render.filepath = os.path.join(vk.REN_DIR, f"{cname}.png")
        bpy.ops.render.render(write_still=True)

    if render_idle:
        # Hero HD (1024x1024, REST pose, R6 dummy visible)
        dummy_obj.hide_render = False
        scene.render.resolution_x = 1024
        scene.render.resolution_y = 1024
        point_camera(cam, (24.5, -24.5, 9.60), (0.3, 1.80, 4.10), lens=52.0)
        scene.render.filepath = os.path.join(vk.V2_DIR, "CrimsonDragon_V3_Hero_HD.png")
        bpy.ops.render.render(write_still=True)

        # 60-frame Idle animation renders (560x560, POSE mode, R6 dummy hidden)
        dummy_obj.hide_render = True
        arm_obj.data.pose_position = "POSE"
        scene.render.resolution_x = 560
        scene.render.resolution_y = 560
        point_camera(cam, (24.5, -24.5, 9.60), (0.3, 1.80, 4.10), lens=52.0)
        for f in range(1, 61):
            scene.frame_set(f)
            scene.render.filepath = os.path.join(vk.ANIM_DIR, f"idle_{f:03d}.png")
            bpy.ops.render.render(write_still=True)

    arm_obj.data.pose_position = "POSE"
    scene.frame_set(0)

    total_tris = sum(sum(max(1, len(p.vertices) - 2) for p in o.data.polygons) for o in all_meshes)
    print(f"CRIMSON_DRAGON_V2_OK pieces={len(all_meshes)} total_tris={total_tris}")
    blend_path = os.path.join(vk.V2_DIR, "CrimsonDragon_Hytale.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print("BLEND_OK ->", blend_path)


if __name__ == "__main__":
    main()
