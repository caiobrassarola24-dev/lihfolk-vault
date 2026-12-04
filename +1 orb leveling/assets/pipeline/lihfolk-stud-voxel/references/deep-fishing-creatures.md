# Creatures, fish and props in a stud world (Deep Fishing standard)

<!-- tldr:start -->
> [!tldr] TL;DR
> - Avoid: Fixed MaterialVariant on creatures of very different sizes: under 3 studs looks blurred, over 100 shimmers.
> - Avoid: Placing imported models with the `GetBoundingBox()` CFrame: oblique boxes turn palms and boats sideways.
> - Avoid: Overlay on hitboxes or the root part: skip invisible parts (`Transparency = 1`, `Hitbox`, `HumanoidRootPart`).
> - Rigid meshes split by colour (or on a shared palette), Neon only on focal accents.
> - Proportional 6-face stud overlay on every visible creature part (pets excepted).
> - White/grey `Mutated` template next to `Default` if the game has mutations.
>
> Cost: TL;DR ~190 tok · whole note ~1.5k tok. Read more: ## Production pipelines found (1,046 fish) · ## Proportional 6-face stud overlay (the key trick) · ## Mistakes · ## Checklist
<!-- tldr:end -->

Source: vault `06 World Building and Art/Deep Fishing - Hybrid Stud Island, Cliff Drips, Stylized Water and
Proportional Voxel Creatures.md` (all 1,046 fish models of the Deep Fishing place 132239307080610 audited on
2026-12-02). The map side (islands, cliffs, water, lighting) lives in `lihfolk-worldbuilding`
(`references/stud-island-deep-fishing.md`).

## The idea: one stud look for Studio parts and Blender meshes
Models stay simple (voxel or low-poly faceted). What makes them belong to the world is the SAME stud surface:
a stud MaterialVariant on props, and a proportional 6-face stud texture on creatures. Neon only on focal accents
(eyes, gems, stripes).

## Production pipelines found (1,046 fish)
| Pipeline | Share | Tool | Build |
|---|---|---|---|
| A. Multi-mesh colour + Neon (default in newer worlds and events) | 49% | Blender | 2-16 rigid MeshParts split by colour, `TextureID = ""`, tinted with `Part.Color`, Neon eyes/gems, 6-face stud overlay |
| B. Multi-mesh + shared palette atlas (bosses, detailed fish) | 23% | Blender | 2-65 segments (`Head`, `Body01..05`, `Arm1Segment1..9`) UV'd onto one palette texture, separate Neon glow meshes, overlay |
| C. Single mesh + shared palette atlas (mass-produced commons) | 18% | Blender | 1 rigid MeshPart on a shared palette PNG (one texture reused by 38-72 meshes), overlay |
| D. Single skinned mesh (legacy) | 6% | Blender/Maya | 10-26 bones + SurfaceAppearance; dropped later for rigid meshes swum by CFrame |
| E. Pure-Studio voxel bosses (mythic showcases) | 2.5% | Studio | 66-552 Parts with `FishStuds` + 7-73 Neon parts |
| F. Hybrid mesh + parts | 1% | both | 1 MeshPart + helper parts / Motor6D |

Takeaway: rigid meshes split by colour (A) or on a shared palette (B, C) are the fast, modern path; animate by
CFrame instead of skinning when the motion is simple (swim, bob, wobble).

## Proportional 6-face stud overlay (the key trick)
A fixed MaterialVariant looks blurry on a 1.5-stud fish and shimmers (moire) on a 400-stud boss. Instead, every
visible BasePart of a creature, chest, bait or egg gets 6 `Texture` children (all NormalId faces):
- `Texture = rbxassetid://132481682270335` (Deep Fishing's id; upload your own before publishing)
- `Transparency = 0.60`, `Color3 = 255,255,255`
- `StudsPerTileU = StudsPerTileV = clamp(maxBoundingBoxSide * 0.16, 0.25, 50)`
- Measured: Goldfish 1.9 -> 0.33, Carp 5.6 -> 0.91, Bass 6.7 -> 1.12, Sunken Queen 309 -> 22.4, Kraken 413 -> 41.35.
Alternative for Studio-built creatures: NormalMap-only variants sized to the model (`FishStuds` 9, `BossFishStuds` 75).

Studio command bar (select the models, run once; re-running replaces the old overlay):
```lua
local Selection = game:GetService("Selection")
local STUD_TEX = "rbxassetid://132481682270335" -- replace with your own stud texture id
local TILE_RATIO = 0.16
for _, model in ipairs(Selection:Get()) do
	if model:IsA("Model") then
		local _, size = model:GetBoundingBox()
		local tile = math.clamp(math.max(size.X, size.Y, size.Z) * TILE_RATIO, 0.25, 50)
		for _, part in ipairs(model:GetDescendants()) do
			if part:IsA("BasePart") and part.Transparency < 1 and part.Name ~= "Hitbox" and part.Name ~= "HumanoidRootPart" then
				for _, child in ipairs(part:GetChildren()) do
					if child:IsA("Texture") and child.Name == "StudOverlay" then child:Destroy() end
				end
				for _, face in ipairs(Enum.NormalId:GetEnumItems()) do
					local t = Instance.new("Texture")
					t.Name = "StudOverlay"
					t.Texture = STUD_TEX
					t.Face = face
					t.StudsPerTileU = tile
					t.StudsPerTileV = tile
					t.Transparency = 0.60
					t.Color3 = Color3.fromRGB(255, 255, 255)
					t.Parent = part
				end
			end
		end
	end
end
```

## Mutations from one template
Each world keeps a `Default` folder and a `Mutated` folder. `Mutated` models are the same geometry painted only
white 255,255,255 and neutral grey 190,190,190. At runtime the mutation code clones the `Mutated` template, applies
the mutation colour/material and adds 6-face "speckle" textures with random `OffsetStudsU/V`: one asset becomes
Gold, Diamond, Rainbow, Neon, YinYang, Radioactive and so on. Build the white/grey template from the start when a
game has mutations.

## Studio or Blender
| Asset | Tool | Method |
|---|---|---|
| Islands, cliffs, piers, stalls, towers, fences | Studio | merged 2-4 stud voxel parts, `Studs_1` / `Studs_2` (`lihfolk-worldbuilding`) |
| Palms, cacti, flowers, crates, umbrellas, life rings, lighthouse | Blender, untextured | low-poly meshes split by colour, no UVs; colour + `Studs_1`/`Studs_2` in Studio |
| Creatures, fish, bosses, boat hulls, chests | Blender | multi-mesh colour split or shared palette, Neon accents, proportional overlay (0.16 x max side) |
| Hero weapons, tools, rods | Blender, single mesh | 1 MeshPart + SurfaceAppearance + Handle (Motor6D) + rarity particles |
| Animated chibi pets | Blender, skinned | 1 MeshPart + 15-25 bones + SurfaceAppearance; NO stud overlay, so pets stand out from the studded world and fish |

## Mistakes
- Fixed MaterialVariant on creatures of very different sizes: under 3 studs looks blurred, over 100 shimmers. Use
  the proportional overlay or size-matched NormalMap-only variants.
- Placing imported models with the `GetBoundingBox()` CFrame: oblique boxes turn palms and boats sideways. Use the
  world-axis AABB, move from bottom centre `(cx, minY, cz)`, rotate on Y only.
- Overlay on hitboxes or the root part: skip invisible parts (`Transparency = 1`, `Hitbox`, `HumanoidRootPart`).

## Checklist
- [ ] Rigid meshes split by colour (or on a shared palette), Neon only on focal accents.
- [ ] Proportional 6-face stud overlay on every visible creature part (pets excepted).
- [ ] White/grey `Mutated` template next to `Default` if the game has mutations.
- [ ] Imported props upright (world AABB, Y-only rotation) and flush with the ground.
