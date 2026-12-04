"""Universal Roblox-ready Textured PBR GLB Exporter for studlib.py Boss/Enemy .blend files.
Usage:
    blender -b --factory-startup --python export_boss_glb.py -- <blend_path> <out_glb_path> <model_name>

Bakes every polygon's face color & glow flag into a crisp 16x16-cell padded palette PNG
(zero mipmap bleed in Roblox Studio) + matching Emissive PNG for glowing eyes/cores/runes,
wires a clean glTF-2.0 / Roblox-3D-Importer Principled BSDF material, strips unused bone
custom-shape meshes, and exports a single lightweight rigged + animated .glb (all clips).
"""
import math
import os
import sys
import bpy

argv = sys.argv[sys.argv.index('--') + 1:]
BLEND_PATH, OUT_GLB_PATH, MODEL_NAME = argv[0], argv[1], argv[2]
os.makedirs(os.path.dirname(os.path.abspath(OUT_GLB_PATH)), exist_ok=True)


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lin_to_srgb(c):
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055


bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)

arm = None
mesh_ob = None
for ob in list(bpy.data.objects):
    if ob.type == 'ARMATURE':
        arm = ob
    elif ob.type == 'MESH' and ob.name == MODEL_NAME:
        mesh_ob = ob
if not mesh_ob:
    for ob in bpy.data.objects:
        if ob.type == 'MESH' and ob.name != 'Ground':
            mesh_ob = ob
            break

# Clear custom bone shapes so glTF does not bundle unused Icosphere meshes
if arm and arm.pose:
    for pb in arm.pose.bones:
        pb.custom_shape = None

me = mesh_ob.data
col_attr = me.color_attributes.get('Col')
glow_attr = me.color_attributes.get('Glow')

poly_orig = []
for poly in me.polygons:
    li = poly.loop_indices[0]
    if col_attr:
        r, g, b, _ = col_attr.data[li].color
        sr, sg, sb = lin_to_srgb(r), lin_to_srgb(g), lin_to_srgb(b)
    else:
        sr, sg, sb = 0.8, 0.8, 0.8
    is_glow = bool(glow_attr and glow_attr.data[li].color[0] > 0.5)
    key = (int(round(sr * 255)), int(round(sg * 255)), int(round(sb * 255)), is_glow)
    poly_orig.append((sr, sg, sb, is_glow, key))

unique_keys = []
key_to_idx = {}
for _, _, _, _, key in poly_orig:
    if key not in key_to_idx:
        key_to_idx[key] = len(unique_keys)
        unique_keys.append(key)

n_colors = max(1, len(unique_keys))
grid = max(4, math.ceil(math.sqrt(n_colors)))
cell_px = 16
tex_size = grid * cell_px

if not me.uv_layers:
    uv_layer = me.uv_layers.new(name='UVMap')
else:
    uv_layer = me.uv_layers.active
uv_data = uv_layer.data

for poly, (_, _, _, _, key) in zip(me.polygons, poly_orig):
    idx = key_to_idx[key]
    gx = idx % grid
    gy = idx // grid
    u = (gx + 0.5) / grid
    v = (gy + 0.5) / grid
    for li in poly.loop_indices:
        uv_data[li].uv = (u, v)


def make_palette_image(name, cell_colors_srgb):
    img = bpy.data.images.new(name=name, width=tex_size, height=tex_size, alpha=False, float_buffer=False)
    img.colorspace_settings.name = 'sRGB'
    px = [0.0] * (tex_size * tex_size * 4)
    for idx, (r, g, b) in enumerate(cell_colors_srgb):
        gx = idx % grid
        gy = idx // grid
        for dy in range(cell_px):
            row = (gy * cell_px + dy) * tex_size
            for dx in range(cell_px):
                off = (row + gx * cell_px + dx) * 4
                px[off] = r
                px[off + 1] = g
                px[off + 2] = b
                px[off + 3] = 1.0
    img.pixels.foreach_set(px)
    img.pack()
    return img


base_cells = []
emit_cells = []
has_emit = False
for r8, g8, b8, is_glow in unique_keys:
    bc = (r8 / 255.0, g8 / 255.0, b8 / 255.0)
    ec = bc if is_glow else (0.0, 0.0, 0.0)
    base_cells.append(bc)
    emit_cells.append(ec)
    if is_glow:
        has_emit = True

base_img = make_palette_image(f"{MODEL_NAME}_BaseColor", base_cells)
emit_img = make_palette_image(f"{MODEL_NAME}_Emissive", emit_cells) if has_emit else None

mat = bpy.data.materials.new(name=f"{MODEL_NAME}_Mat")
mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()

out = nt.nodes.new('ShaderNodeOutputMaterial')
bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
bsdf.inputs['Metallic'].default_value = 0.08
bsdf.inputs['Roughness'].default_value = 0.52
nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

tex_base = nt.nodes.new('ShaderNodeTexImage')
tex_base.image = base_img
tex_base.interpolation = 'Closest'
nt.links.new(tex_base.outputs['Color'], bsdf.inputs['Base Color'])

if emit_img:
    tex_emit = nt.nodes.new('ShaderNodeTexImage')
    tex_emit.image = emit_img
    tex_emit.interpolation = 'Closest'
    nt.links.new(tex_emit.outputs['Color'], bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = 0.90

me.materials.clear()
me.materials.append(mat)

# Select strictly Armature + Boss Mesh
bpy.ops.object.select_all(action='DESELECT')
if arm:
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
mesh_ob.select_set(True)

bpy.ops.export_scene.gltf(
    filepath=OUT_GLB_PATH,
    export_format='GLB',
    use_selection=True,
    export_apply=False,
    export_yup=True,
    export_skins=True,
    export_animations=True,
    export_texcoords=True,
    export_materials='EXPORT',
    export_image_format='AUTO',
    export_all_vertex_colors=False,
)

size_kb = os.path.getsize(OUT_GLB_PATH) / 1024.0
actions = [a.name for a in bpy.data.actions]
print(f"BOSS_GLB_OK {MODEL_NAME} ({len(me.polygons)} polys, {n_colors} swatches -> {tex_size}px atlas, actions={actions}) -> {OUT_GLB_PATH} ({size_kb:.1f} KB)")
