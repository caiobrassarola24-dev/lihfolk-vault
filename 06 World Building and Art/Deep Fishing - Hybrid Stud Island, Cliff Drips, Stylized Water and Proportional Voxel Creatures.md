---
tags: [stud, stud-map, worldbuilding, blender, voxel, island, beach, cliffs, waterfall, water, creatures, fish, materialvariant, lighting, textures, deep-fishing, teardown, modeling]
status: approved
trust: Measured
---
# Deep Fishing - Hybrid Stud Island, Cliff Drips, Stylized Water and Proportional Voxel Creatures

<!-- tldr:start -->
- Complete art, map, and creature production blueprint reverse-engineered from `Deep Fishing` (`place 132239307080610`, **139,268 instances** including **1,046 fish models**, islands, boats, rods, chests, pets) and field-validated by building a full tropical World 2 island (`Coral Shores`).
- **4-Variant Stud System (`MaterialService` on `Plastic`):** `Studs_1` (`16`, square bevel stud for terrain/cliffs/palms/flowers/ship hulls), `Studs_2` (`16`, cleaner wood-friendly stud for piers/fences/crates/stalls/grass tufts/lighthouse), `FishStuds` (`9`, NormalMap-only for pure-Studio voxel bosses), `BossFishStuds` (`75`, NormalMap-only for giant bosses). Zero `UnionOperation` spam, `TopSurface = Smooth` everywhere.
- **Warm Tropical Lighting Recipe:** `LightingStyle = Soft`, `GlobalShadows = true` (`ShadowSoftness = 0.2`), `ClockTime = 14`, `Brightness = 1.8`, `ColorShift_Top = RGB(255,228,208)`, `Ambient = RGB(130,112,102)`, `OutdoorAmbient = RGB(158,158,158)`, `EnvironmentDiffuseScale = 0.6`, `EnvironmentSpecularScale = 0.6`, `ColorCorrection.Saturation = 0.5`, `Bloom.Threshold = 2` (glows only `Neon` accents).
- **Studio-Built Islands & Cliffs:** 2–4 stud merged voxel grids with 4 ground layers (`Sand` `255,170,85` -> stepped `Shore` `207,134,60` `-0.4` studs -> `UnderwaterShallows` -> `4×0.2×4` `StonePath` `180,145,95` `+0.15` studs), staggered vertical `Dirt` columns (`127,85,48`) + `2`-stud `Grass` caps (`145,163,27`) + **`1×1`..`5×1` hanging `Drips`** 1 stud below grass edges + `0.5×H×0.5` `Studs_2` grass tuft clusters.
- **Stylized Ocean & Waterfalls (Zero Terrain Water):** Flat `Plastic` ocean `Part`s (`Y = 15.5`, `RGB(73,144,207)`, `Transparency = 0.40`, `Reflectance = 0.334`) + caustic `Texture` on `Top` (`107043091666878`, `24×24`, `Tr = 0.55`, `RGB(116,225,255)`). Waterfalls = `SmoothPlastic` core + animated `Beam`s using the **same caustic texture** (`TextureSpeed = 0.25–0.42`) + `Plunge` mist `ParticleEmitter`s.
- **Proportional 6-Face Stud Overlay for Creatures (1,046 Fish Audited):** 90%+ of fish are rigid Blender voxel/low-poly `MeshPart`s (49% multi-mesh colored via `Color` + `Neon`, 41% shared palette `TextureID`, 6% legacy skinned `Bone`s, 2.5% pure-Studio `FishStuds` bosses) unified by **6 `Texture` overlays** (`132481682270335`, `Tr = 0.60`, all 6 `NormalId` faces) with `StudsPerTile ≈ 0.16 × maxDim` so 1.5-stud fish and 400-stud bosses share identical visual stud density.
- **Key Sections:** Material & Lighting Setup · Ground, Cliffs, Drips & Waterfalls · 5 Creature/Fish Pipelines & Mutations · Studio vs Blender Decision Matrix · Command-Bar Scripts · Common Mistakes & Checklist.
<!-- tldr:end -->

> **Source & Trust:** Every instance count, RGB value, `MaterialVariant`, `Lighting` property, `Texture` tiling ratio, and creature architecture was measured directly from `place 132239307080610 Deep Fishing.rbxl` on 2026-12-02 (`Workspace` = 24,267 instances; `ReplicatedStorage.Prefabs` = 113,871 instances; `Prefabs.Items.Fish` = 1,046 models). Field-validated on the same day by constructing a complete World 2 tropical beach island (`Coral Shores`) with zero modifications to World 1.

---

## 1. Visual Unification Formula (Why Studio Parts + Blender Meshes Look Identical)

The secret to *Deep Fishing*'s top-tier visual craft is **not** high-poly sculpting — it is **strict visual cohesion** across both Roblox Studio `Part`s and Blender `MeshPart`s:

1. **Terrain, cliffs, docks, shops, paths, pools, and exclusive voxel bosses** are built directly in **Roblox Studio** using axis-aligned `Part`s on a clean **2-stud / 4-stud voxel grid**.
2. **Organic/curved silhouettes** (palm trees, fish, boats hulls, fishing rods, lighthouse, flowers, umbrellas, crates, buoys) are modeled simply in **Blender** (voxel/low-poly faceted) and **wrapped in the exact same `Studs_1` / `Studs_2` `MaterialVariant` or 6-face proportional stud `Texture`**.
3. **Warm sunlight + `GlobalShadows = true` + `Saturation = 0.5`** turns simple staggered brown/green/golden blocks into rich illustrated dioramas.

### 1.1 The 4 `MaterialVariant`s (`MaterialService`, all on `Enum.Material.Plastic`)

| Variant Name | `BaseMaterial` | `StudsPerTile` | `ColorMap` | `NormalMap` | Role |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **`Studs_1`** | `Plastic` | `16` | `rbxassetid://92917325314079` | `rbxassetid://122161009514629` | Terrain, sand, wet shore, dirt cliffs, grass caps, grass drips, stone paths, rocks, palm trees, flowers, umbrellas, boat hulls (crisp square-framed bevel stud). |
| **`Studs_2`** | `Plastic` | `16` | `rbxassetid://71025948668881` | `rbxassetid://113903816414100` | Wood & built props: piers, fences, shop frames, crates, lighthouse, potions, cages, grass tufts (softer/cleaner stud that visually separates man-made structures from terrain). |
| **`FishStuds`** | `Plastic` | `9` | *(empty)* | `rbxassetid://122161009514629` | Pure-Studio voxel exclusive fish/bosses (NormalMap-only preserves pure saturated `Part.Color` without darkening white/pastel shades). |
| **`BossFishStuds`** | `Plastic` | `75` | *(empty)* | `rbxassetid://122161009514629` | Colossal bosses where normal-scale studs would turn into noisy aliasing. |

### 1.2 Exact Tropical `Lighting` & Post-Processing Recipe

| Property / Child | Value | Why It Matters |
| :--- | :--- | :--- |
| `Lighting.LightingStyle` | `Enum.LightingStyle.Soft` (`PrioritizeLightingQuality = true`) | Clean stylized soft shadows without harsh photoreal noise |
| `Lighting.GlobalShadows` | `true` (`ShadowSoftness = 0.2`) | **Crucial for cliffs:** staggered dirt columns cast vertical shadow bands that create depth |
| `Lighting.ClockTime` / `GeographicLatitude` | `14` / `357` | High slightly angled sun — crisp readable overhangs without long dark shadows |
| `Lighting.Brightness` | `1.8` | Bright, sunny daylight |
| `Lighting.Ambient` / `OutdoorAmbient` | `RGB(130, 112, 102)` / `RGB(158, 158, 158)` | Warm brown-tinted shadow fill (shadows never turn muddy black) |
| `Lighting.ColorShift_Top` | `RGB(255, 228, 208)` | Warm golden sunlight wash across all upward faces |
| `Lighting.EnvironmentDiffuseScale` / `SpecularScale` | `0.6` / `0.6` | Subtle specular glint along stud bevel `NormalMap` edges |
| `Lighting.FogStart` / `FogEnd` / `FogColor` | `2000` / `3000` / `RGB(135, 235, 246)` | Melts distant ocean horizon seamlessly into the cyan cartoon sky |
| `ColorCorrectionEffect` | **`Saturation = 0.5`**, `Contrast = 0.1`, `Brightness = 0.02` | Delivers the signature vibrant tropical pop |
| `BloomEffect` | `Intensity = 1`, `Size = 56`, **`Threshold = 2`** | Keeps normal parts crisp while making `Neon` fish eyes, gems, lanterns, and portals glow |
| `Sky` | Painted cartoon clouds (`SunAngularSize = 0`) | Clean sky silhouette with no photoreal sun disc |

---

## 2. Islands, Ground, Cliffs, Drips & Waterfalls (100% Studio Terrain Method)

### 2.1 Tropical Beach Palette (2–3 Tones per Surface)

| Surface | Primary RGB | Secondary / Accent RGB | `MaterialVariant` |
| :--- | :--- | :--- | :--- |
| **Dry Sand / Bright Sand** | `RGB(255, 170, 85)` | `RGB(255, 194, 114)` | `Studs_1` |
| **Wet Shore Rim** | `RGB(207, 134, 60)` | `RGB(235, 195, 130)` (underwater shallow) | `Studs_1` |
| **Stone Paths / Rocks** | `RGB(180, 145, 95)` | `RGB(136, 114, 78)` | `Studs_1` |
| **Cliff Dirt** | `RGB(127, 85, 48)` | `RGB(108, 70, 38)` | `Studs_1` |
| **Grass Cap / Drips / High Ledge** | `RGB(145, 163, 27)` | `RGB(160, 178, 34)` / `RGB(86, 121, 3)` (stems) | `Studs_1` (`Studs_2` on tufts) |
| **Palm Trunk / Fronds** | `RGB(185, 115, 57)` | `RGB(220, 208, 36)` | `Studs_1` |
| **Wood (Piers, Stalls, Posts)** | `RGB(159, 106, 60)` | `RGB(175, 117, 66)` (light), `RGB(127, 85, 48)` (mid), `RGB(103, 86, 59)` (dark) | `Studs_2` |
| **Coastal Accents (Watchtower/Stalls)** | `RGB(217, 69, 32)` (coral), `RGB(255, 239, 213)` (cream) | `RGB(39, 168, 214)` (cyan), `RGB(255, 152, 25)` (orange), `RGB(255, 92, 148)` (pink) | `Studs_1` |

### 2.2 4-Layer Island Ground Architecture
1. **Merged Voxel Grid (`2` or `4` stud cells):** Always merge adjacent same-height cells along horizontal runs into rectangular `Part`s (cuts 3,000+ voxels down to ~50–120 Parts!).
2. **Main Beach Sand (`Y_top = 16.9` over `Water Y = 15.5`):** Organic curved footprint (crescent bay + flanking headlands + optional bridge-connected sandbar islet), never a raw square.
3. **Stepped Wet Shore Rim (`Y_top = 16.5`, `-0.4` studs lower):** Rings the entire perimeter in darker wet sand `RGB(207,134,60)` with pixel-stepped corners.
4. **Underwater Sandy Shallows (`Y_top = 13.8`):** Extends 12–20 studs past the shoreline below water so the semi-transparent ocean reveals a natural bright turquoise coastal shelf.
5. **Organic Stone Paths (`4 × 0.22 × 4` at `Y_top = 17.0`):** Scattered in jagged stepped trails (`0.1–0.2` studs proud of sand) connecting pier, plaza, shops, lagoon, and portal.

### 2.3 Staggered Cliffs + Hanging `Drips` + `GrassTufts`
1. **Dirt Columns:** Stagger front cliff faces forward/backward by 4–8 studs every 8–16 studs horizontally so sunlight creates vertical shadow stripes. Quantize terrace heights into clean steps (e.g., `Y = 25, 33, 43, 55, 67, 77`).
2. **2-Stud `Grass` Caps:** Every terrace gets a `2.0`-stud thick `Grass` layer (`Studs_1`) directly on top of `Dirt`.
3. **Signature Hanging `Drips`:** Along every exposed front/side cliff edge (`southH < h - 4`), place `1×1` to `3×2` green `Part`s (`Studs_1`, `0.8` thick, `0.15` proud of the brown wall) hanging `1–2` studs below the grass cap. This single detail breaks hard horizontal lines and makes blocky cliffs feel handcrafted.
4. **Micro-Grass Tufts:** Clusters of 10–18 thin `0.5 × (0.5..1.75) × 0.5` vertical `Part`s (`CanCollide = false`, `Studs_2`, `RGB(145,163,27)`) on grassy ledges and plaza garden beds.

### 2.4 Stylized Ocean & Animated `Beam` Waterfalls
- **Ocean (`Workspace.Water` / `WaterPatch`):** Flat `Part`s (`2048×0.05×2048` far, `128×0.05×128` near islands) at `Y = 15.5`, `Material = Plastic`, `Color = RGB(73, 144, 207)`, `Transparency = 0.40`, `Reflectance = 0.334`, with 1 `Texture` on `Top` (`rbxassetid://107043091666878`, `24×24`, `Transparency = 0.55`, `Color3 = RGB(116, 225, 255)`). Invisible `SwimVolumes` (`Transparency = 1`, `CanCollide = false`) handle swim detection.
- **Waterfalls:** Solid `SmoothPlastic` column (`RGB(68, 188, 232)` or `RGB(75, 121, 163)`) + caustic `Texture` (`107043091666878`) on exposed vertical faces + animated `Beam` (`Texture = 107043091666878`, `TextureSpeed = 0.25–0.42`, `LightEmission = 0.15–0.45`, `FaceCamera = false`) + invisible `Plunge` part at the base emitting 2 white mist `ParticleEmitter`s (`rbxassetid://11515182515`, `LightEmission = 0.85–1.0`).

---

## 3. Creatures & Fish — 5 Real Production Pipelines (1,046 Models Audited)

Audit of every model inside `ReplicatedStorage.Prefabs.Items.Fish` (`World 1..6`, `Exclusive`, `Halloween`, `Ice Fishing`, `Thanksgiving`):

| Pipeline | Count | Share | Tool | Structure |
| :--- | :---: | :---: | :--- | :--- |
| **A. Multi-Mesh Color + Neon** *(default modern pipeline — Worlds 4–6, Events)* | 511 | **49%** | **Blender** | 2–16 rigid voxel/low-poly `MeshPart`s split by color (`TextureID = ""`), tinted via `Part.Color` + `Neon` eyes/gems/stripes + **6-face proportional stud `Texture`**. |
| **B. Multi-Mesh + Shared Palette Atlas** *(bosses & detailed fish)* | 242 | **23%** | **Blender** | 2–65 segmented `MeshPart`s (`Head`, `Body01..05`, `Arm1Segment1..9`) UV-mapped onto a shared palette `TextureID` + separate `Neon` glow meshes + 6-face stud overlay. |
| **C. Single-Mesh + Shared Palette Atlas** *(common/fast mass-production fish)* | 190 | **18%** | **Blender** | 1 rigid `MeshPart` mapped to a shared palette PNG (e.g., 1 texture reused across 38–72 meshes!) + 6-face stud overlay. |
| **D. Single-Mesh Skinned (`Bone`s + `SurfaceAppearance`)** *(legacy Worlds 1–3)* | 66 | **6%** | **Blender/Maya** | 1 skinned `MeshPart` (10–26 `Bone`s) + `SurfaceAppearance` (`ColorMap` + `RoughnessMap`, `Overlay`) + 6-face stud overlay. *(Dropped in later worlds in favor of rigid meshes + procedural CFrame swimming!)* |
| **E. Pure-Studio Voxel Bosses** *(Mythic/Exclusive showcases)* | 26 | **2.5%** | **Roblox Studio** | 66–552 individual `Part`s (`Crownbreaker Leviathan` = 406, `Sunken Queen` = 552) using `MaterialVariant = "FishStuds"` + 7–73 `Neon` parts. |
| **F. Hybrid Mesh + Parts** | 11 | **1%** | Both | 1 `MeshPart` + helper `Part`s / `Motor6D`. |

### 3.1 The Proportional 6-Face Stud Overlay Secret
Fixed `MaterialVariant` tiling looks giant on 1.5-stud fish and noisy on 400-stud bosses. *Deep Fishing* solves this by placing **6 `Texture` children** (`Front, Back, Top, Bottom, Left, Right`) on every visible `BasePart`/`MeshPart` of every creature, chest, bait, and egg:
- `Texture = rbxassetid://132481682270335`
- `Transparency = 0.60`, `Color3 = RGB(255, 255, 255)`
- **`StudsPerTileU = StudsPerTileV = clamp(maxBBoxDim * 0.16, 0.25, 50)`**
  - Measured examples: Goldfish (`1.9` studs -> `0.33`), Carp (`5.6` -> `0.91`), Bass (`6.7` -> `1.12`), SunkenQueen (`309` -> `22.4`), Kraken (`413` -> `41.35`).

### 3.2 `Default` vs `Mutated` Recolorable Template Pattern
Every world maintains a `Default` folder and a `Mutated` folder:
- `Mutated` models are identical geometry painted strictly in **white `RGB(255,255,255)` and neutral gray `RGB(190,190,190)`**.
- At runtime, `Mutation.lua` clones the `Mutated` template, applies the mutation color/material, and attaches 6-face `Speckle` `Texture` overlays with random UV offsets (`OffsetStudsU/V`) — turning 1 asset into unlimited mutations (Gold, Diamond, Rainbow, Neon, YinYang, Radioactive).

### 3.3 Studio vs Blender Decision Matrix (All Asset Types)

| Asset Type | Recommended Tool | Method |
| :--- | :--- | :--- |
| **Islands, cliffs, beaches, piers, bridges, stalls, watchtowers, sandcastles, fences** | **Roblox Studio** | Merged 2–4 stud voxel `Part`s + `Studs_1` (terrain/awnings) & `Studs_2` (wood/tufts). |
| **Palms, cacti, flowers, crates, umbrellas, liferings, lighthouse** | **Blender (Untextured)** | Low-poly/voxel `MeshPart`s split by color, **no UV needed**, apply `Color` + `Studs_1` or `Studs_2` in Studio! |
| **Creatures, fish, bosses, boats hulls, chests** | **Blender** | Multi-mesh color-split (or shared palette atlas) + `Neon` eyes/gems + proportional 6-face stud overlay (`0.16 × maxDim`). |
| **Hero weapons/tools/rods** | **Blender (Single Mesh)** | 1 `MeshPart` + `SurfaceAppearance` + `Handle` (`Motor6D`) + rarity `ParticleEmitter`s. |
| **Animated chibi pets** | **Blender (Skinned)** | 1 `MeshPart` + 15–25 `Bone`s + `SurfaceAppearance` (omit stud overlay so pets contrast cleanly against studded world/fish). |

---

## 4. Reusable Studio Command-Bar Script (Proportional 6-Face Stud Overlay)

```lua
local Selection = game:GetService("Selection")
local STUD_TEX = "rbxassetid://132481682270335" -- replace with your own stud texture ID if publishing independently
local TILE_RATIO = 0.16

for _, model in ipairs(Selection:Get()) do
	if model:IsA("Model") then
		local _, sz = model:GetBoundingBox()
		local tile = math.clamp(math.max(sz.X, sz.Y, sz.Z) * TILE_RATIO, 0.25, 50)
		for _, d in ipairs(model:GetDescendants()) do
			if d:IsA("BasePart") and d.Transparency < 1 and d.Name ~= "Hitbox" and d.Name ~= "HumanoidRootPart" then
				for _, ch in ipairs(d:GetChildren()) do
					if ch:IsA("Texture") and ch.Name == "StudOverlay" then ch:Destroy() end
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
					t.Parent = d
				end
			end
		end
	end
end
```

---

## Common mistakes

- **Cloning Blender models using `GetBoundingBox()` CFrame rotation:** Many imported `Model`s (especially tilted palm trees or boats) have an oblique oriented `GetBoundingBox()` CFrame — using `bbCF:ToObjectSpace(pivot)` flips palms **sideways**! Always compute a world-axis AABB (`minX..maxX`, `minY`, `minZ..maxZ`), translate from bottom-center `(cx, minY, cz)` to `(wx, wy, wz)`, and apply **only** a Y-axis rotation (`CFrame.Angles(0, yaw, 0)`).
- **Putting `SurfaceGui` text on `NormalId.Front` for `+Z`-facing signs:** In Roblox, `Front` is `-Z` and `Back` is `+Z`. Always verify sign `SurfaceGui.Face` visually with `screen_capture` from the player side.
- **Wrong `Beam` attachment axis on waterfalls (`FaceCamera = false`):** Default `Attachment` orientation makes vertical `Beam`s render edge-on and invisible from the front. Rotate both attachments (`CFrame.Angles(0, 0, math.rad(90))` on `+Z` face) AND pair with a `Texture` on the `WaterfallCore` front face so it reads cleanly from every angle.
- **Using fixed `MaterialVariant` on scale-varying creatures:** Small fish (`< 3` studs) look blurred and giant bosses (`> 100` studs) shimmer with moiré noise. Use proportional 6-face `Texture` (`tile ≈ 0.16 × maxDim`) or size-matched NormalMap-only variants (`FishStuds` vs `BossFishStuds`).
- **Flat straight cliff walls without `Drips`:** A straight wall of brown blocks looks like programmer art. Stagger columns every 4–12 studs, add `2`-stud `Grass` caps, hang `1×1..3×2` `Drips` along exposed edges, and enable `GlobalShadows = true` (`Soft`, `ShadowSoftness = 0.2`).
- **One flat stud on everything:** Using `Studs_1` on both sand and wooden piers blends them together. Always contrast `Studs_1` (terrain/natural) against `Studs_2` (wood/structures/tufts).

## Checklist

- [ ] `MaterialService` has `Studs_1` (terrain) and `Studs_2` (wood/props) + `FishStuds`/`BossFishStuds` if using Studio-voxel creatures.
- [ ] `Lighting` uses `Soft`, `GlobalShadows = true`, warm `ColorShift_Top`, warm non-black `Ambient`, `ColorCorrection.Saturation ≈ 0.45–0.5`, and `Bloom.Threshold = 2`.
- [ ] Island beaches have 4 distinct layers: dry `Sand`, stepped wet `Shore` (`-0.4` studs), `UnderwaterShallows`, and raised `StonePath` (`+0.15` studs).
- [ ] Cliffs use merged staggered `Dirt` columns, `2`-stud `Grass` caps, overhanging `Drips`, and `0.5×H×0.5` `Studs_2` grass tufts.
- [ ] Ocean uses semi-transparent reflective flat `Part`s + caustic `Texture`; waterfalls reuse the same caustic texture on `Beam`s + base mist `ParticleEmitter`s.
- [ ] Blender props (palms, lighthouse, crates, flowers) sit flush via downward raycast using world-AABB upright placement (zero sideways palms, zero floating props).
- [ ] Creatures use rigid multi-mesh/shared-palette Blender geometry + `Neon` focal accents + proportional 6-face stud overlay (`0.16 × maxDim`) and `Mutated` white/gray templates if mutations exist.
- [ ] Verified with multi-angle `screen_capture` (hero overview, player-eye plaza, left/right wings) before sign-off.
