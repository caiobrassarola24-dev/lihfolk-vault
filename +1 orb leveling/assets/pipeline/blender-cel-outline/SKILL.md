---
name: blender-cel-outline
description: Outline cartoon (casco invertido) no Blender e export FBX com textura assada para o Roblox. Use em todo asset do +1 Orbit - estilo voxel, blocado, cartoon com outline.
---

# blender-cel-outline

<!-- tldr:start -->
> [!tldr] TL;DR
> - Duplicate the object with its own mesh copy, named `<obj>_Outline`, in the same collections.
> - Select nothing special: pass the object name.
> - Thickness is in the original's local units.
> - Every Blender export for Roblox goes through `bake_export_fbx.py` (next to this file).
>
> Cost: TL;DR ~110 tok · whole note ~2.1k tok. Read more: ## Export to Roblox: always a baked FBX · ## Rigged models
<!-- tldr:end -->

Inverted hull outline. The duplicate has flipped normals, so with backface culling on, only its far side shows around the silhouette of the original. Tested on Blender 5.2 (EEVEE).

## Steps (what the script does)

1. Duplicate the object with its own mesh copy, named `<obj>_Outline`, in the same collections.
2. Parent it to the original with identity local transform, so it follows the original.
3. Flip all normals on the duplicate (bmesh `reverse_faces`).
4. Fatten it with a non-destructive Displace modifier along normals. The normals are flipped, so strength is negative. Thickness is tunable later in the modifier.
5. New material on the duplicate: Base Color pure black, Roughness 1.0, IOR 1.0, backface culling on.

## Run it (execute_blender_code)

Select nothing special: pass the object name. `result` must be a dict.

```python
import bpy, bmesh

def add_outline(obj, thickness=0.02):
    dup = obj.copy()
    dup.data = obj.data.copy()
    dup.name = obj.name + "_Outline"
    for c in obj.users_collection:
        c.objects.link(dup)
    dup.parent = obj
    dup.location, dup.rotation_euler, dup.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
    dup.modifiers.clear()

    bm = bmesh.new(); bm.from_mesh(dup.data)
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(dup.data); bm.free()

    d = dup.modifiers.new("Fatten", 'DISPLACE')
    d.direction, d.mid_level, d.strength = 'NORMAL', 0.0, -thickness  # negative: normals are flipped

    mat = bpy.data.materials.new(obj.name + "_OutlineMat")
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.0
    mat.use_backface_culling = True
    dup.data.materials.clear(); dup.data.materials.append(mat)
    return dup

d = add_outline(bpy.data.objects["OBJECT_NAME"], thickness=0.02)
result = {"outline": d.name}
```

## Notes

- Thickness is in the original's local units. If the original is scaled, the parented outline inherits that scale, so the visible thickness scales too. Apply the original's scale first (`Ctrl+A`) for even results.
- "Barely bigger" means roughly 0.5-2% of the object size. Raise it for a bolder line.
- Only meshes work. Flat-shaded hard-edged meshes are fine (the Displace modifier uses shared vertex normals, so no cracks), but a very thick outline on a sharp cube rounds the corners.
- Backface culling is an EEVEE setting. In Cycles it is ignored, so the hull would render as a black blob. Use EEVEE for this look.
- Don't touch the original's materials. To remove the outline, delete `<obj>_Outline` and its `_OutlineMat`.
- Verify by evaluating the outline object (`obj.evaluated_get(depsgraph)`) and checking its max vertex radius is slightly larger than the original's, then render a viewport or thumbnail.

## Export to Roblox: always a baked FBX

Every Blender export for Roblox goes through `bake_export_fbx.py` (next to this file). Never export the working objects straight. Roblox ignores Blender shader nodes, so anything not baked into a texture is lost.

For each object it works on a throwaway copy: it applies the modifiers (so the outline keeps its Fatten), makes a fresh `BakeUV` smart-UV unwrap, bakes the Cycles diffuse color into a `<name>.png`, swaps in one material using only that image, and exports all copies to one FBX with the textures embedded (`path_mode='COPY'`, `embed_textures=True`). The PNGs are also saved to `textures/` next to the FBX. Afterwards it deletes the copies and restores names, render engine, selection and mode. The working scene is not changed.

```python
import bpy
exec(open("/path/to/skills/blender-cel-outline/bake_export_fbx.py").read())  # where this skill is installed
objs = [bpy.data.objects["OBJECT_NAME"], bpy.data.objects["OBJECT_NAME_Outline"]]
result = bake_export_fbx(objs, "/abs/path/OBJECT_NAME.fbx", size=1024)
```

- Include the `_Outline` object in `objs` so it ships in the same FBX. It bakes black, so 256 is plenty there. Call it separately with `size=256` if you want to save texture memory.
- The bake captures base color only, with no lighting. Emission-only or transparent materials bake black or opaque.
- Check after export: open the PNG in `textures/` and make sure it isn't black or mostly empty, and look for the `\x89PNG` count in the FBX matching the object count.
- In Studio, import the FBX with the 3D Importer. Each object becomes a MeshPart with its texture. Set the outline MeshPart's `CastShadow` to false and weld it to the main part.

## Rigged models

Pets are rigged: every limb piece has its own bone (legs, feet, arms, hands, wings, ears, beak, each tail segment). For blocky pets, a generator script (a project helper such as `blockpet.py`, not included in this skill) takes `BONES {bone: (parent, pivot)}` and a bone per part, puts each bone's head on its joint, and gives every block 100% weight on its bone. The outline gets the same vertex groups plus an Armature modifier, so it deforms with the body.

**Pets ship as separate pieces + a rig script** (chosen over a skinned mesh). Pets use `bake_export_fbx(objs, path, pieces=True)`:
- It joins the body and outline at rest pose and bakes them into ONE shared texture.
- It splits the result into one rigid mesh per bone, named after the bone. Each piece includes its own slice of the outline.
- It exports those meshes with no armature, at `global_scale=0.01`, and returns each piece's bounding-box centre.

The generator then writes `<Pet>_Rig.luau`, a Command Bar script. Import the FBX, select the model and run the script. It:
- fits the Blender→Roblox axes, scale and offset from the piece centres;
- adds an invisible, anchored `HumanoidRootPart` (PrimaryPart);
- adds a `Motor6D` named `<Bone>Joint` for each piece, at its joint and parented to the nearest parent piece;
- adds an AnimationController + Animator, ready for the Animation Editor.

Tested end to end on 2026-11-06 with a real File > Import of Monkey.fbx (17 MeshParts), then the rig script: fit error 0, scale 1.0, about 2.7 studs tall. In a play test, rotating `LeftArmJoint` moved the hand 1.46 studs with zero shoulder drift. The tail tip followed Tail2, the ear followed the head, and the body stayed still. Joints only visibly move in play or through an Animator, not by editing Transform in edit mode.

**Scale:** Blender's default FBX imports 100x too big in Roblox (a 242-stud monkey). `global_scale=0.01` fixes it for every export.

`pieces=False` (the default) exports a skinned mesh + armature for non-pet assets. That also works in Roblox: the importer builds a RootPart with Bones and an AnimationController. Keep body and `_Outline` as two meshes there, because merging them into one skinned mesh made Roblox import it lying flat with broken skinning.

Verify a pieces export by reimporting it in Blender. It should have one mesh per bone, a single embedded PNG, and no armature.

Testing an import yourself: File > Import opens the macOS file picker, which needs full-screen control. Press Cmd+Shift+G, type the path, then Return twice. Untick "Upload to Roblox" for test imports. Watch out: the Import button can also re-import older entries from Studio's import queue, so check Workspace for duplicates afterwards.

## +1 Orbit: regra de estilo e arquivos do projeto (dono, 2026-11-11)

Todo asset do +1 Orbit é **voxel, blocado e cartoon, com outline preto** (este casco invertido), e todo export do Blender para o Roblox passa pelo `bake_export_fbx.py`. Referências visuais: `+1 orb leveling/Referencias/Modelos/` (ovos e pets).

Ao lado deste arquivo:
- `bake_export_fbx.py`: o export com textura assada descrito acima.
- `blockpet.py`: o gerador de pets blocados (`P`, `mirror`, `mirror_bones`, `eyes`, `build_pet`, `check_pet`, `render_preview`, `export_pet`). Um bloco = um osso com peso 100%; o outline leva os mesmos grupos de vértice e um Armature. `export_pet` roda o `bake_export_fbx(..., pieces=True)` e escreve `<Pet>_Rig.luau`.
- `pets_world1.py`: os 5 primeiros pets (Wolf, Bat, CrystalGolem, Dragon, VoidCube). Copie um deles para criar um pet novo.

```python
import sys, importlib
sys.path.append(r"<pasta deste arquivo>")
import blockpet as bp, pets_world1 as pw; importlib.reload(bp); importlib.reload(pw)
result = {"pets": pw.build_all()}
```
