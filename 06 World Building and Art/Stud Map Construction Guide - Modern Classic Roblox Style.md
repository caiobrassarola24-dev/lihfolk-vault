---
tags: [stud, stud-map, worldbuilding, level-design, materialvariant, lighting, props, trees, cliffs, stalls, simulator, trend-game, classic-roblox, tutorial]
status: approved
trust: Measured
---
# Stud Map Construction Guide - Modern Classic Roblox Style

<!-- tldr:start -->
- Complete production blueprint for building viral **Modern Classic Stud** Roblox maps, reverse-engineered part-by-part from `Mine with Brainrots! - SLBR.rbxl` (rich multi-surface classic stud) and `kick a lucky block template.rbxl` (ultra-clean PBR `MaterialVariant` stud).
- **Core Material System:** Install the 6 PBR `MaterialVariant`s under `MaterialService` (`Studs` `1.0`, `StudsSmall` `0.5`, `Universal` `2.0`, `Inlet` `1.0`, `Weld` `2.0`, `Glue` `1.0`) on `Enum.Material.Plastic` so crisp normal-mapped studs appear on **all 6 faces** of every `Block`, `Wedge`, `Union`, and `MeshPart`.
- **Visual Hierarchy by Surface:** Use `Studs` for terrain/wood/cliffs/props, `Universal` for interactive pads/stone roads/rocks/leaderboards, `Weld` for diamond-hatch tree canopies, and `Inlet`/`Glue` for metallic trim and dividers. Never paint everything with one flat surface.
- **High-Performance Checkerboard Floors:** Use **1 large `Part` + 1 `Texture`** (`rbxassetid://6905003203` `8×8` white `tr=0.90`, or `rbxassetid://6372755229` `8×8` black `tr=0.90`) instead of thousands of individual floor tiles — identical visual depth at 1/1000th the part count.
- **3-Layer Overhanging Cliffs:** Stack `26`-stud dark terracotta (`RGB(124,58,43)`) + `10`-stud warm terracotta (`RGB(175,84,61)`) + `4`-stud biome grass/sand/snow cap **+2 studs wider on every side** — delivers instant 3D depth even with `Lighting.GlobalShadows = false`.
- **2-to-3 Tone Props & Silhouette Rules:** Every tree, bush, rock, cliff, and stall uses 2–3 closely related shades, subtle tier tilts (`-2°` to `-9°` on pine foliage, `-45°` on striped stall awnings), `Anchored = true`, and `CanCollide = false` on small scatter.
<!-- tldr:end -->

> **Source & Trust:** Every measurement, RGB color, `MaterialVariant` ID, `Texture` ID, and lighting parameter in this guide was measured directly from two live reference `.rbxl` templates (`Mine with Brainrots! - SLBR.rbxl` and `kick a lucky block template.rbxl`) on 2026-11-25. Reference screenshots are stored in `_assets/stud_map_reference/`.

---

## 1. The Two Pillars of Modern Classic Stud Maps

Modern viral Roblox games don't build raw 2008 maps — they combine **classic stud readability** with **modern PBR stud normals, color-stratified geometry, subtle checkerboard overlays, and high-brightness pastel lighting**. Our two reference templates represent the two main flavors you can choose from (or blend):

| Pillar | Flavor A: Ultra-Clean PBR Stud (*Kick a Lucky Block*) | Flavor B: Rich Multi-Surface Classic (*Mine with Brainrots!*) |
|---|---|---|
| **Stud Method** | 99% `Plastic` + `MaterialVariant = "Studs"` (`2,915/2,956` parts) + `Universal` (`28` parts) | Mix of legacy `TopSurface/FrontSurface` (`Studs`, `Weld`, `Universal`, `Inlet`, `Glue`) + `MaterialVariant = "Studs"` on hero props |
| **Shadows** | `GlobalShadows = false` (mobile-first, zero dark harsh shadows, depth comes from 2-tone layering + overhangs) | `GlobalShadows = true` (`ShadowSoftness = 0.2`, crisp midday shadows + heavy color-correction saturation boost) |
| **Floor Checkers** | 1 giant `FloorPart` + white `Texture` (`6905003203`, `8×8`, `tr=0.90`) | Giant slabs + black `Texture` (`6372755229`, `8×8`, `tr=0.90`) |
| **Cliff Style** | Crisp 3-layer terraced walls (dark dirt + light dirt + overhanging +2 stud grass cap) | Massive stepped skyline mountains (blue-grey stone strata + warm gold/green tops) + giant landmarks |
| **Best For** | Track/arena/simulator/progression games, multi-biome corridors, maximum FPS on low-end phones | Tycoons, town hubs, collector/conveyor islands, rich decorative density |

**Recommended Default for New LihFolk Games:** Use **Flavor A's PBR `MaterialVariant` + 3-Layer Overhanging Cliffs + 1-Part Checkerboard Floors** as your core architecture, and borrow **Flavor B's Surface Contrast** (`Weld` foliage, `Universal` stone/roads, `Inlet` trim, distant skyline landmarks, and 2–3 tone color variation) for extra polish!

> **Flavor C — Hybrid Tropical Voxel-Stud (*Deep Fishing* Standard):** For high-craft island/fishing/adventure games that mix **Studio voxel cliffs + hanging `1×1` grass `Drips` + flat caustic ocean/Beam waterfalls + warm `Soft` `GlobalShadows = true` + Blender voxel props/creatures unified by `Studs_1`/`Studs_2` and proportional 6-face stud overlays (`0.16 × maxDim`)**, read [[Deep Fishing - Hybrid Stud Island, Cliff Drips, Stylized Water and Proportional Voxel Creatures]].

---

## 2. Step 1 — Install the PBR Stud `MaterialVariant` Kit

Always set up `MaterialService` **first** before building a single part. Both reference templates use the **exact same** proven Roblox PBR stud asset IDs:

| MaterialVariant Name | `BaseMaterial` | `StudsPerTile` | `ColorMap` | `NormalMap` | Primary Role |
|---|---|---|---|---|---|
| `Studs` | `Plastic` | `1.00` | `rbxassetid://10509831729` | `rbxassetid://10509831753` | Grass, sand, cliffs, wood, stalls, trees, snow, most world props |
| `StudsSmall` | `Plastic` | `0.50` | `rbxassetid://10509831729` | `rbxassetid://10509831753` | Micro-props, fine trim, small collectibles |
| `Universal` | `Plastic` | `2.00` | `rbxassetid://10509840768` | `rbxassetid://10509840812` | Interactive plot pads, stone walkways, leaderboards, boulders |
| `Inlet` | `Plastic` | `1.00` | `rbxassetid://10509827175` | `rbxassetid://10509827228` | Metal strips, road divider bars, industrial bases |
| `Weld` | `Plastic` | `2.00` | `rbxassetid://10509843977` | `rbxassetid://10509844001` | Blocky diamond-hatch tree canopies & dense hedges |
| `Glue` | `Plastic` | `1.00` | `rbxassetid://10509635556` | `rbxassetid://10509645465` | Dark iron hardware, lamp sockets, gate hinges |

### Why `MaterialVariant` Beats Legacy `SurfaceType`
- Applies crisp normal-mapped studs to **all 6 faces automatically** (even when `TopSurface = Smooth`).
- Works cleanly on **`WedgePart`, `UnionOperation`, and `MeshPart`** (legacy `SurfaceType.Studs` fails or smears on non-block shapes).
- Lets you switch between `Studs`, `Universal`, and `Weld` via a single string property (`part.MaterialVariant = "Universal"`).

### Copy-Paste Setup Script (Studio Command Bar)
```lua
local MaterialService = game:GetService("MaterialService")

local VARIANTS = {
	{ Name = "Studs",      Tile = 1.0, Color = "rbxassetid://10509831729", Normal = "rbxassetid://10509831753" },
	{ Name = "StudsSmall", Tile = 0.5, Color = "rbxassetid://10509831729", Normal = "rbxassetid://10509831753" },
	{ Name = "Universal",  Tile = 2.0, Color = "rbxassetid://10509840768", Normal = "rbxassetid://10509840812" },
	{ Name = "Inlet",      Tile = 1.0, Color = "rbxassetid://10509827175", Normal = "rbxassetid://10509827228" },
	{ Name = "Weld",       Tile = 2.0, Color = "rbxassetid://10509843977", Normal = "rbxassetid://10509844001" },
	{ Name = "Glue",       Tile = 1.0, Color = "rbxassetid://10509635556", Normal = "rbxassetid://10509645465" },
}

for _, def in ipairs(VARIANTS) do
	local existing = MaterialService:FindFirstChild(def.Name)
	local mv = existing or Instance.new("MaterialVariant")
	mv.Name = def.Name
	mv.BaseMaterial = Enum.Material.Plastic
	mv.StudsPerTile = def.Tile
	mv.ColorMap = def.Color
	mv.NormalMap = def.Normal
	mv.Parent = MaterialService
end
```

---

## 3. Step 2 — Verified Overlay Textures & Decals (The Secret Polish)

Plain stud parts look clean, but **large flat areas** (hub grass, roads, cliffs, water) feel flat without a low-opacity geometric overlay. Use these exact verified IDs:

| Purpose | Class | Asset ID | `StudsPerTile` | `Color3` | `Transparency` | Faces | Visual Effect |
|---|---|---|---|---|---|---|---|
| Bright Floor Checkerboard | `Texture` | `rbxassetid://6905003203` | `8 × 8` | `RGB(255,255,255)` | `0.90` | `Top` | Subtle sunlit 2-tone square grid on grass & sand paths (from *Kick a Lucky Block*) |
| Classic Dark Checkerboard | `Texture` | `rbxassetid://6372755229` | `8 × 8` | `RGB(0,0,0)` | `0.90` | `Top` | Crisp subtle checker on stone plazas, grass, railings, gates (from *Mine with Brainrots!*) |
| High-Contrast Wall Checker | `Texture` | `rbxassetid://79331581842884` | `8 × 8` | `RGB(0,0,0)` | `0.84` | All except `Bottom` | Bold blocky texture on steep cliffs & walls (from `+1 Orbit`) |
| Stylized Water Shimmer | `Texture` | `rbxassetid://6794047304` | `12 × 12` | `RGB(255,255,255)` | `0.90` | All 6 faces | Soft bright caustic/tile grid on water rivers & ocean dividers |
| Deep Ocean Wave Layer | `Texture` | `rbxassetid://6126332496` | Default | `RGB(255,255,255)` | `0.00` | All 6 faces | Used on Layer 3 of 4-layer stylized ocean |
| Conveyor / Road Chevrons | `Texture` | `rbxassetid://10024485365` | `10 × 10` | `RGB(255,255,255)` | `0.90` | `Top` / All | Directional chevrons guiding player movement along central spine |
| Voxel Edge/Gradient Shading | `Decal` | `rbxassetid://82988580875671` | N/A | `RGB(0,0,0)` | `0.60` | Top/Front/Back/Left/Right | Gives stylized warm-to-deep shading on hero voxel trees & glowing blocks |

> **Performance Golden Rule:** NEVER build a checkerboard lawn out of 800 separate `4×0.1×4` `GrassSquare` parts! Put **one single `Part`** (`280 × 16 × 124`, `Plastic / Studs`) with **one `Texture`** (`rbxassetid://6905003203`, `8×8`, `tr=0.90`). It looks identical (in fact sharper, with zero seam z-fighting!) and saves ~800–2,000 instances per hub.

---

## 4. Step 3 — Lighting, Sky & Post-FX Presets

Lighting makes or breaks stud maps. Raw Roblox default lighting makes bright stud colors look muddy and grey. Always apply one of these two tested presets:

### Preset A — Pastel Shadowless Simulator (*Kick a Lucky Block* — Best for Mobile & Bright Simulators)
- **`Lighting`:**
  - `GlobalShadows = false` (eliminates ugly black blobs; lets 2-tone block colors carry readability)
  - `Brightness = 1.6`, `ClockTime = 11.3`, `GeographicLatitude = 21`, `ExposureCompensation = 0`
  - `Ambient = RGB(170, 207, 255)` (cool sky fill)
  - `OutdoorAmbient = RGB(216, 211, 226)` (soft lavender neutral fill)
  - `ColorShift_Top = RGB(255, 195, 184)` (warm sunlit peach top highlights)
  - `ColorShift_Bottom = RGB(158, 255, 236)` (fresh mint bounce light)
  - `EnvironmentDiffuseScale = 0.1`, `EnvironmentSpecularScale = 0.4`
- **`Atmosphere`:** `Density = 0`, `Offset = 0`, `Glare = 1.3`, `Haze = 0.35`, `Color = RGB(217,255,252)`, `Decay = RGB(54,90,102)`
- **`ColorCorrectionEffect`:** `Brightness = 0.30`, `Contrast = 0.30`, `Saturation = 0.20`, `TintColor = RGB(184, 190, 237)`
- **`BloomEffect`:** `Intensity = 0.50`, `Size = 50`, `Threshold = 2.0`
- **`SunRaysEffect`:** `Intensity = 0.01`, `Spread = 1.0`
- **`Sky`:** Cartoon bright sky (`Bk=58372690`, `Dn=58372722`, `Ft=58372742`, `Lf=58372777`, `Rt=58372794`, `Up=58372812`, `CelestialBodiesShown = true`)

### Preset B — Candy-Pop High-Saturation Classic (*Mine with Brainrots!* — Best for Tycoons & Shadowed Worlds)
- **`Lighting`:**
  - `GlobalShadows = true`, `ShadowSoftness = 0.20`
  - `Brightness = 1.3`, `ClockTime = 12.0`, `GeographicLatitude = 0`, `ExposureCompensation = 0.10`
  - `Ambient = RGB(213, 230, 255)` (bright sky-blue shadows — never black!)
  - `OutdoorAmbient = RGB(246, 208, 255)` (soft pastel pink-lavender shadows!)
  - `ColorShift_Top = RGB(173, 147, 108)`, `ColorShift_Bottom = RGB(255, 255, 255)`
  - `EnvironmentDiffuseScale = 0.33`, `EnvironmentSpecularScale = 0.25`, `FogEnd = 10000`
- **`ColorCorrectionEffect`:** `Brightness = 0.08`, `Contrast = 0.20`, `Saturation = 0.70`, `TintColor = RGB(255,255,255)`
  - *Note:* Because `Saturation = 0.70` boosts colors dramatically, build parts with slightly earthier/deeper base RGBs (`100,127,60` green, `109,81,66` brown, `84,91,100` slate) so they render vivid without blowing out!
- **`Sky`:** Clean cartoon blue sky (`Bk=528480826`, `Dn=528481890`, `Ft=528481964`, `Lf=528482047`, `Rt=528482365`, `Up=528484371`, `CelestialBodiesShown = false`)

---

## 5. Step 4 — Master Color Palette (Always Use 2–3 Tonal Steps)

Never build a cliff, tree, rock, road, or stall in **1 flat color**. Both templates consistently pair a **base tone** with a **darker shadow/trim tone** and a **lighter highlight tone**:

| Element | Primary Color (RGB / Hex) | Secondary / Shadow Tone | Highlight / Accent Tone | Surface |
|---|---|---|---|---|
| **Meadow Grass** | `110, 180, 29` (`#6EB41D`) | `98, 157, 25` (`#629D19`) | `128, 163, 77` (`#80A34D`) | `Studs` + Checker |
| **Deep Forest Grass** | `83, 134, 22` (`#538616`) | `44, 101, 29` (`#2C651D`) | `100, 127, 60` (`#647F3C`) | `Studs` / `Weld` |
| **Sand Path / Promenade** | `248, 196, 91` (`#F8C45B`) | `218, 133, 65` (`#DA8541`) | `255, 214, 120` | `Studs` + Checker |
| **Terracotta Cliff Walls** | `175, 84, 61` (`#AF543D`) *(upper 10 studs)* | `124, 58, 43` (`#7C3A2B`) *(lower 26 studs)* | Biome cap on top (`4` studs) | `Studs` |
| **Stone Road / Pads / Boards** | `127, 145, 165` (`#7F91A5`) | `85, 98, 111` (`#55626F`) | `163, 162, 165` (`#A3A2A5`) | `Universal` |
| **Dark Asphalt / Conveyor** | `84, 91, 100` (`#545B64`) | `50, 54, 59` (`#32363B`) | `102, 111, 121` (`#666F79`) | `Universal` + `Inlet` |
| **Rocks / Boulders** | `98, 98, 127` (`#62627F`) | `77, 77, 100` (`#4D4D64`) | `109, 118, 129` (`#6D7681`) | `Studs` or `Universal` |
| **Tree Trunks / Wood** | `160, 95, 53` (`#A05F35`) | `131, 77, 43` (`#834D2B`) | `100, 53, 29` (`#64351D`) *(dark roots)* | `Studs` |
| **Market Stall Wood** | `200, 96, 70` (`#C86046`) *(panels)* | `134, 64, 47` (`#86402F`) *(posts/counter)* | `175, 84, 61` *(upper pillars)* | `Studs` |
| **Desert Biome** | `218, 133, 65` (`#DA8541`) | `175, 84, 61` (`#AF543D`) | `195, 194, 198` *(bones)* | `Studs` |
| **Snow / Ice Biome** | `202, 203, 209` (`#CACBD1`) | `197, 197, 197` (`#C5C5C5`) | `232, 230, 235` + `180, 210, 228` *(ice grass)* | `Studs` |
| **Water Progression** | `4, 175, 236` -> `9, 137, 207` | `13, 105, 172` -> `51, 88, 130` | White wave texture `6794047304` | `Studs` + Tex |
| **Points of Interest (Stalls/Signs)** | Vivid saturated primaries (`0,255,0`, `0,190,255`, `255,58,61`, `255,205,0`) paired with crisp white `205,205,205` stripes | Dark outline/trim | `Neon` ring on ground (`0.1` high) | `Studs` + `Neon` |

---

## 6. Step 5 — Macro Map Architecture & Framing

### Layout Pattern A: Hub + Multi-Biome Progression Corridor (*Kick a Lucky Block*)
1. **Hub Courtyard (`280 × 124` studs, top at `Y = 0`):**
   - Giant `FloorPart` (`280 × 16 × 124`, centered at `Y = -8`) with `Studs` + white `8×8` checker texture (`6905003203`).
   - **5 Plot Pads** lined up cleanly across the back (`40 × 0.2 × 48`, spaced `52` studs apart, `Universal` slate-blue `RGB(127,145,165)`).
   - **Sand Promenade** (`30 × 16 × 280` rotated across the front of the hub, `RGB(248,196,91)`) separating the safe hub from the action track — visually tells players *"Safe Zone ends here!"* without needing walls.
   - **Shop Stalls** (`Sell`, `Upgrades`, `Weights/Special`) sit right along the border between the grass hub and sand promenade, flanked by two angled **Leaderboards** (`Top Rebirths`, `Top Power`) on the left and right corners.
2. **Enclosed Multi-Biome Track (`156` studs wide, sunk down to `Y = -12`):**
   - Each biome slab is **`156 × 4 × 224`** separated by **`156 × 4 × 32`** water rivers that darken as you progress (`Light Cyan -> Sky Blue -> Ocean Blue -> Deep Navy`).
   - Biome sequence: **Meadow (`110,180,29`) -> Dark Forest (`83,134,22`) -> Desert (`218,133,65`) -> Snow (`202,203,209`)**.
   - Both sides are framed by continuous **3-layer terraced cliff walls** (`24` studs tall above track, matching each biome's grass/sand/snow cap!), topped with **stepped `Hill` blocks (`24×40×24`), `Tree1/Tree2/Tree3`, `Rock`s, `Grass` tufts, `Pyramid`s, `Bones`, and `Snowman`s** to create a rich, unbroken skyline.

### Layout Pattern B: Central Conveyor Spine + Flanking Tycoon Plots (*Mine with Brainrots!*)
1. **Central Road / Conveyor (`25 × 1 × 537`, `Universal` dark slate `84,91,100`):**
   - Bordered by raised dark trim strips (`4 × 0.2 × 537`, `RGB(50,54,59)`, `Studs`), `Inlet` steel cross-bars (`1.5 × 1.1 × 26.5`) at regular intervals, `1 × 3` outer railings (`RGB(71,77,85)`), and glowing chevron strips (`10024485365`).
   - Lined with blocky stud **street lamps** every ~60–90 studs and **Entry Shops** (`Ores`, `Sell`) at the two ends of the road (with red carpet accents `RGB(115,62,58)` leading right to the booth!).
2. **Surrounding Perimeter & Horizon Storytelling:**
   - Place dense clusters of **mixed trees + bushes + rocks + micro-flowers** in the green buffer zones between plots and the edge of the island.
   - Surround the outer perimeter with **tiered blocky horizon mountains** (blue-grey stone lower walls + warm contrasting caps) and **1–3 oversized landmarks** (rainbow arch, giant event monument, glowing tower) visible from Spawn so the player immediately feels the world is huge and alive.

### The 3-Layer Terraced Cliff Formula (Zero Flat Walls!)
Every perimeter wall AND side cliff mound uses **3 stacked `Part`s (`Plastic / Studs`)**:
1. **Lower Deep Strata:** `Size = (Length, 26, 20)`, `CenterY = -3` (spans `Y = -16..+10`), `Color = RGB(124, 58, 43)`
2. **Upper Warm Strata:** `Size = (Length, 10, 20)`, `CenterY = 15` (spans `Y = +10..+20`), `Color = RGB(175, 84, 61)`
3. **Overhanging Biome Cap:** `Size = (Length + 4, 4, 24)`, `CenterY = 22` (spans `Y = +20..+24`, **+2 studs overhang on EVERY side!**), `Color = BiomeColor`

> **Corner Flush Rule:** Always trim perimeter backing walls to end **exact flush** with perpendicular corner walls (`minX..maxX`, `minZ..maxZ` inside the grass foundation envelope). Never leave long backing beams jutting outside the island into the void!

---

## 7. Step 6 — Part-by-Part Model Construction Recipes

All offsets below are **relative to the model's ground pivot `(0, 0, 0)`** (`Y = 0` sits cleanly on the floor). Every part is `Part (Block)`, `Anchored = true`, `Material = Enum.Material.Plastic`.

### Recipe 1 — Signature Stylized Pine Tree (`Tree1`, 22 parts, `9 × 21.5 × 9`)
*Measured from `kick a lucky block template.rbxl` — the single best-looking low-part stud pine!*
- **MaterialVariant:** `"Studs"` on all parts.
- **Root Flare (Y `0.0..2.5`, 8 parts):**
  - Core base block `3.4 × 1.7 × 3.4` at `(0, 0.85, 0)` in dark brown `RGB(131,77,43)`.
  - 5–6 protruding root toes around it (`1.1..2.3` wide, `0.6..1.7` tall) alternating `RGB(160,95,53)` and `RGB(131,77,43)`.
- **Trunk + Vertical Bark Ribs (4 parts):**
  - Inner shaft `2.3 × 17.0 × 2.3` (`RGB(131,77,43)`) + tall tip core `1.1 × 20.9 × 1.1` (`RGB(160,95,53)`).
  - 3–4 thin protruding vertical bark slats (`0.3 × 2.8 × 1.1`, `RGB(160,95,53)`) glued flush on the trunk sides around `Y = 4.8..5.4`.
- **Tilted Tapering Canopy Tiers (8–10 parts, Y `6.2..21.5`):**
  - Stack decreasing square slabs: `9.0×2.3×9.0` -> `7.9×3.4×7.9` -> `6.8×3.4×6.8` -> `5.7×3.4×5.7` -> `4.5×3.0×4.5` -> `3.2×2.6×3.2` -> `2.0×2.2×2.0` -> `1.0×1.5×1.0`.
  - **The Magic Detail:** Tilt each tier subtly by **`-2°` to `-9°` on X or Z**, and alternate **2 greens** (`RGB(110,180,29)` and `RGB(98,157,25)`). Set `CanCollide = false` on canopy parts!

### Recipe 2 — Broadleaf Classic Stud Tree (`Tree-1`, 14 parts, `8 × 24 × 10`)
*Measured from `Mine with Brainrots! - SLBR.rbxl` — iconic classic Roblox silhouette with `Weld` foliage!*
- **Trunk (5 parts, `Studs` on all faces):**
  - Base `2.3 × 1.4 × 2.3` (`Y=0.7`, dark brown `109,81,66`)
  - Lower shaft `1.4 × 6.7 × 1.4` (`Y=4.7`, lighter brown `132,97,80`)
  - Upper shaft `0.9 × 4.6 × 0.9` (`Y=10.3`, `109,81,66`)
  - 2 angled branches (`0.9 × 0.8 × 1.6` tilted `20°`; `0.9 × 0.7 × 2.0` tilted `-65°`, `109,81,66`)
- **Canopy (9 parts, `Weld` on all faces — creates crisp diamond-hatch texture!):**
  - 2 big lighter-green inner cores (`5.0×5.0×5.0` at `Y=14.0`, `5.0×10.0×6.3` at `Y=17.8`, `RGB(128,163,77)`).
  - 7 darker-green overhanging outer cubes (`2.5..5.0` wide, `1.3..6.3` tall, `RGB(100,127,60)`) clustered around `Y=13.4..23.4`, snapped to `90°` rotations.

### Recipe 3 — Striped Market Stall / Shop Booth (`Stand`, 44 parts, `11.9 × 8.4 × 15.2`)
*Measured from `kick a lucky block template.rbxl` — reusable for Sell, Upgrades, Eggs, Weapons, Quests!*
- **MaterialVariant:** `"Studs"` on stall wood & awning; `"Universal"` (`16 × 0.4 × 16`, `RGB(127,145,165)`) for the floor pad beneath.
- **Counter Base (Y `0.0..3.2`):**
  - 3 inner wooden walls (`RGB(200,96,70)`): front `11.2×2.8×0.4`, left/right `0.4×2.8×5.6` (open at back for NPC).
  - 4 thicker dark corner posts (`0.8×2.4×0.8`, `RGB(134,64,47)`) at `(±5.4, 1.6, ±2.8)`.
  - Overhanging counter top (`RGB(134,64,47)`): front slab `11.9×0.6×1.6` + side slabs `1.0×0.6×5.0` at `Y = 2.9`.
- **Support Pillars & Roof Frame (Y `3.0..7.8`):**
  - 4 base collars (`0.8×0.4×0.8`, `RGB(130,76,43)`) + 4 slim pillars (`0.4×5.2×0.4`, `Y=5.4`, alternating `175,84,61` & `134,64,47`).
  - 3 horizontal beams (`11.6×0.4×0.4`, `Y=7.4`) + 9 rafters (`0.4×0.4×5.6`, `Y=7.8`, `RGB(134,64,47)`).
- **Striped Awning Roof (14 parts — THE signature silhouette!):**
  - **7 roof planks** at `Y = 8.2`, `Size = (1.6, 0.4, 6.4)`, placed at `X = -4.8, -3.2, -1.6, 0.0, +1.6, +3.2, +4.8`, alternating **Accent Color** (e.g. Green `0,255,0` for Sell, Cyan `0,190,255` for Upgrades, Yellow `255,205,0` for VIP) and **White** (`RGB(205,205,205)`).
  - **7 front valance flaps** at `Y = 7.7, Z = -3.8`, `Size = (1.6, 0.4, 1.6)`, **rotated `-45°` on X**, matching each roof plank's alternating color!
- **Interactive Zone:** Flat glowing `Neon` ring/pad right in front (`Y = 0.15`, `CanCollide = false`) + `BillboardGui` (`Sell` / `Upgrades`) in *FredokaOne* with thick dark `UIStroke`.

### Recipe 4 — Terraced Side Hill (`Hill`, 3 parts, `24 × 40 × 24`)
- Bottom: `20 × 26 × 20` at `Y = 13`, `RGB(124, 58, 43)`, `Studs`
- Middle: `20 × 10 × 20` at `Y = 31`, `RGB(175, 84, 61)`, `Studs`
- Top Cap: `24 × 4 × 24` at `Y = 38`, biome grass/sand/snow color, `Studs` (**+2 studs overhang all around!**)
- Cluster 2–3 Hills at different heights/rotations along cliff rims and drop `Tree1` + `Rock` on top!

### Recipe 5 — Rocks, Bushes, Flowers & Micro-Scatter
- **Minimalist Stud Rock (2 parts, `Studs`):** Wide base `10×3×7` (`RGB(98,98,127)`) + taller offset core `6×6×7` (`RGB(77,77,100)`), rotated freely on Y.
- **Classic Cluster Rock (7 parts, `Universal`):** 7 interlocking orthogonal cubes (`1.5..3.8` wide, `1.5..5.3` tall) alternating `RGB(84,91,100)` and `RGB(109,118,129)`.
- **Classic Stud Bush (5–7 parts, `CanCollide = false`):** Mix `Studs` outer blocks (`1..3` studs) with one central `Universal` block (`4×2.4×3.2`) in 3 forest greens (`73,89,54`, `79,98,59`, `99,122,73`).
- **Grass Tuft (3 parts, `Studs`, `CanCollide = false`):** Three `0.6`-wide stalks clustered within `1.5` studs at staggered heights `0.6`, `0.9`, `1.5` in slightly lighter grass color (or ice-blue `180,210,228` in snow!).
- **Stud Flower Cluster (3 flowers × 6 parts = 18 parts, `CanCollide = false`):** Each flower = 1 green stem (`0.5×1.5×0.5`, `85,170,0`) + 1 yellow center cube (`0.5×0.5×0.5`, `255,255,0`) + 4 surrounding petal cubes (`0.5×0.5×0.5`, `Studs` on top, purple `170,85,255` or sky-blue `85,170,255` or pink `255,0,174`).

### Recipe 6 — Architectural Props (Leaderboard, Street Lamp, Pyramid, 4-Layer Water)
- **Leaderboard Frame (10 parts, `Universal`, `12.8 × 17.5 × 19`):**
  - Base plinth (`2×0.5×9.5`) + 2 corner footing cubes (`2×1×2`) + 2 side pillars (`1.5×11.5×1.5`) + 2 top capitals (`2×1×2`) in dark slate `RGB(85,98,111)`.
  - Recessed screen board (`1×12×10.2`) + overhanging top title header (`2.5×5×19` frame + `1.5×3.5×15.5` recessed title board) in lighter slate `RGB(127,145,165)`.
- **Street Lamp (12 parts, mixed `Studs`/`Universal`/`Inlet`/`Glue`):**
  - Stepped plinth (`5×1×5` `Studs` -> `3×1×3` `Inlet` -> `1×13.5×1` `Universal` pole) + top cross-arm (`4.5×1×1`) + hanging lamp lantern (`2×2×2` `Glue` cap + `Neon` warm yellow bulb).
- **Desert Stepped Pyramid (10 parts, `Studs`, `27 × 15 × 26`):**
  - Alternate thin step (`1` stud tall) + thick riser (`3` studs tall) shrinking by `2`–`4` studs per tier: `27→25→21→19→15→13→9→7→5→3`, all in warm desert sand `RGB(218,133,65)`.
- **4-Layer Stylized Ocean (`Water`, 4 stacked sheets `0.05..0.1` studs apart):**
  1. `Y + 0.00`: `Neon` deep navy (`RGB(45,69,98)`)
  2. `Y + 0.05`: `SmoothPlastic` abyssal blue (`RGB(27,42,53)`)
  3. `Y + 0.10`: `Neon` bright ocean (`RGB(13,105,172)`) + `Texture` `rbxassetid://6126332496` on all faces
  4. `Y + 0.20`: `Glass` crisp reflection sheet (`RGB(248,248,248)`, high transparency)

---

## 8. Reusable Luau Starter Snippet (Build a 3-Layer Cliff + Pine + Stall)

```lua
-- Helper to spawn a MaterialVariant stud block cleanly
local function studPart(parent, name, size, cframe, color, variant, canCollide)
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cframe
	p.Color = color
	p.Material = Enum.Material.Plastic
	p.MaterialVariant = variant or "Studs"
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Anchored = true
	p.CanCollide = if canCollide == nil then true else canCollide
	p.Parent = parent
	return p
end

-- Build a 3-layer overhanging terraced cliff wall along X at (cx, cz)
local function buildCliffWall(parent, length, cx, cz, yawDeg, capColor)
	local m = Instance.new("Model")
	m.Name = "TerracedCliff"
	local rot = CFrame.Angles(0, math.rad(yawDeg or 0), 0)
	local base = CFrame.new(cx, 0, cz) * rot
	studPart(m, "DirtLower", Vector3.new(length, 26, 20), base * CFrame.new(0, -3, 0), Color3.fromRGB(124, 58, 43))
	studPart(m, "DirtUpper", Vector3.new(length, 10, 20), base * CFrame.new(0, 15, 0), Color3.fromRGB(175, 84, 61))
	studPart(m, "GrassCap",  Vector3.new(length + 4, 4, 24), base * CFrame.new(0, 22, 0), capColor or Color3.fromRGB(110, 180, 29))
	m.Parent = parent
	return m
end

-- Apply bright 8x8 checkerboard texture to any top floor slab
local function addFloorChecker(part, darkMode)
	local tex = Instance.new("Texture")
	tex.Name = "Checker"
	tex.Face = Enum.NormalId.Top
	tex.Texture = darkMode and "rbxassetid://6372755229" or "rbxassetid://6905003203"
	tex.StudsPerTileU = 8
	tex.StudsPerTileV = 8
	tex.Color3 = darkMode and Color3.new(0, 0, 0) or Color3.new(1, 1, 1)
	tex.Transparency = 0.90
	tex.Parent = part
end
```

---

## 9. Common Mistakes

- **Building checkerboard floors out of hundreds of individual `4×4` Parts:** Destroys part budgets and creates z-fighting seams. Always use **1 Part + 1 `Texture`** (`6905003203` or `6372755229`, `8×8`, `tr=0.90`).
- **Forgetting the +2 stud grass cap overhang and 2-tone dirt band on cliffs:** A 1-color vertical wall looks flat and amateurish, especially with `GlobalShadows = false`.
- **Using `Studs` on every single object without contrast:** Mixing `Universal` on pads/stone/leaderboards and `Weld` on broadleaf tree canopies instantly elevates visual hierarchy.
- **Letting cliff backing beams jut outside the island perimeter:** Always compute exact `minX..maxX` and `minZ..maxZ` bounds so backing walls stop flush at the corners.
- **Using raw Roblox default lighting (`Ambient = 70,70,70`, `ColorCorrection` off):** Makes stud plastic look dull and grey instead of vibrant and inviting.
- **Leaving `CanCollide = true` on grass tufts, flowers, bushes, or overhead pine leaves:** Causes players to snag and stutter while running around the hub.
- **Using `SmoothPlastic` or realistic PBR textures (`WoodPlanks`, `Cobblestone`, `LeafyGrass`) next to classic studs:** Breaks style cohesion immediately.

---

## 10. Pre-Ship Checklist

- [ ] `MaterialService` has the 6 PBR stud `MaterialVariant`s installed (`Studs`, `StudsSmall`, `Universal`, `Inlet`, `Weld`, `Glue`).
- [ ] Lighting + `ColorCorrection` + `Sky` match either **Preset A** (shadowless pastel) or **Preset B** (high-saturation shadowed).
- [ ] Large grass/sand/stone slabs use a **single Part + `8×8` checkerboard `Texture` (`tr=0.90`)** rather than tiled micro-parts.
- [ ] Every perimeter cliff uses **3 layers** (dark terracotta + warm terracotta + `+2` stud overhanging biome cap) and all corners are **100% flush** with zero protrusions outside the island.
- [ ] Interactive zones (pads, leaderboards, shops) use `Universal` stone bases + `Neon` floor rings + clear striped awnings (`Stand` recipe) so players read where to go in < 1 second.
- [ ] Every tree, rock, bush, and prop uses **2–3 tonal color steps**, is `Anchored = true`, sits grounded (`Y = 0`, zero floating), and has `CanCollide = false` on small scatter/foliage.
- [ ] Visually verified from **aerial overview** (all 4 corners + horizon) AND **player-eye close-up** (hub, stalls, paths, trees) via `screen_capture`.

## Visual References
- `_assets/stud_map_reference/kick_lucky_block_overview.jpg`
- `_assets/stud_map_reference/kick_lucky_block_closeup.jpg`
- `_assets/stud_map_reference/mine_brainrots_overview.jpg`
- `_assets/stud_map_reference/mine_brainrots_closeup.jpg`
- `_assets/stud_map_reference/stud_ref_archipelago_hub_islands.jpg` — Ocean archipelago hub islands, rope bridges, radial plaza, wooden portals
- `_assets/stud_map_reference/stud_ref_twilight_purple_forest.jpg` — Twilight/corrupted purple forest, crooked dark fences, pink-slate ruins
- `_assets/stud_map_reference/stud_ref_autumn_savanna_forest.jpg` — Autumn ochre forest, stepped mud paths, radial ferns, striped market stall
- `_assets/stud_map_reference/stud_ref_birch_autumn_meadow.jpg` — Emerald meadow with white notched birch trunks & layered orange canopies
- `_assets/stud_map_reference/stud_ref_meadow_hub_courtyard_cliffs.jpg` — Enclosed starter meadow courtyard, 3-strata drip cliffs, stepped stone plaza & NPC booth
- `_assets/stud_map_reference/stud_ref_frost_glacier_pond_forest.jpg` — Winter frost forest, sunken cyan ice pond with jagged rock curb & footbridge
- Full breakdown & embedded gallery: [[Stud Map Visual Reference Pack - Multi-Biome Stud Worlds]]
- See also: `46 Resource Library/Custom Roblox Templates Pack.md` (`Stud_Environment_Pack.rbxm` + UI templates) and `06 World Building and Art/Voxel Art - Studs Outlines and Style Kits.md`.
