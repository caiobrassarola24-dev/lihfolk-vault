---
tags: [pixel-blade, armor, voxel, r15, modeling, rigging, pivot-offset, weld, vfx, teardown, reference, dressing, wings, capes, clearance]
status: approved
trust: Measured
---
# Pixel Blade - R15 Voxel Armor Architecture, PivotOffset Dressing and Tiered VFX

<!-- tldr:start -->
> [!tldr] TL;DR
> - Avoid: Using Roblox `Accessory` objects for full-body voxel armor: causes inconsistent attachment offsets across body packages and...
> - Avoid: Leaving underlying R15 limbs or face decals visible under armor: causes severe Z-fighting on joints during walk/attack...
> - Avoid: Forgetting to disable emitters inside hidden avatar hats: setting `Handle.Transparency = 1` leaves floating sparkles/flames...
> - Author voxel armor pieces on a clean uniform grid (`0.10` studs in Blender/MagicaVoxel) and pack each armor set into 1 shared...
> - Name direct children of the armor `Model` identically to the target R15 limbs (`Head`, `UpperTorso`, `LowerTorso`, etc.) and...
> - Make `LowerTorso` armor taller (`~1.3–1.6` studs) than the `0.40`-stud base R15 `LowerTorso` to eliminate waist gaps during...
>
> Cost: TL;DR ~240 tok · whole note ~3.8k tok. Read more: ## 1. 3D Asset & Voxel Modeling Spec · ## 3. Complete 28-Armor Catalog (`ReplicatedStorage.assets.armor`) · ## Common mistakes · ## Checklist
<!-- tldr:end -->

> **Source & Trust:** Every part count, `MeshSize`, `Size`, material count, and code mechanism below was measured directly (read-only) from `place 18172550962 MAGE CLASS Pixel Blade.rbxl` on 2026-12-04 (`ReplicatedStorage.assets.armor` = 28 models / 570 loaded `MeshPart`s; `ReplicatedStorage.assets.character` = R15 base rig; `ReplicatedStorage.src.client.*` dressing/animation systems). Intended strictly as a technical design reference.

---

## 1. 3D Asset & Voxel Modeling Spec

### 1.1 Mesh, Material & Texture Rules
- **Voxel authoring grid:** Inspected `MeshPart.MeshSize` values (`chainmail`, `blood_moon_armor`, `chronos`) are all exact multiples of **`0.10` studs** (e.g., `1.80×1.50×1.20`, `2.30×2.00×1.50`, `1.20×1.00×1.20`).
- **Studio scale multiplier:** Meshes are scaled uniformly in Studio to **`~1.23×–1.30×`** (`chainmail` ≈ `1.23×`; `blood_moon_armor` and `chronos` = `1.30×`).
- **Single-atlas texturing:** Modern sets (`blood_moon_armor`, `chronos`) share **one `TextureID` atlas** across every piece of the armor; older starter sets (`chainmail`) used per-limb textures.
- **Materials:** `Enum.Material.Plastic` is used on **26 of 28 sets** with **0 `SurfaceAppearance`** instances across the entire folder. Special thematic exceptions:
  - `chronos`: `Sandstone` (45 `MeshPart`s) + `Highlight` + 5 invisible `Plastic` emitter/root `Part`s.
  - `halo`: `Glass` (91 `MeshPart`s for angelic wings & halo) + 5 `Plastic` structural parts.
  - `elden`: 8 `Plastic` + 1 `Neon` accent.

### 1.2 Hierarchy & Naming Convention (No Roblox `Accessory`)
Each armor in `ReplicatedStorage.assets.armor` is a `Model` whose direct children are named after the 15 R15 limbs:

- `Head`, `UpperTorso`, `LowerTorso`
- `LeftUpperArm`, `LeftLowerArm`, `LeftHand`, `RightUpperArm`, `RightLowerArm`, `RightHand`
- `LeftUpperLeg`, `LeftLowerLeg`, `LeftFoot`, `RightUpperLeg`, `RightLowerLeg`, `RightFoot`

Three structural patterns are supported cleanly by the same loader (`RigDressUtil`):
1. **Single `MeshPart` per limb:** Direct child named `UpperTorso`, offset stored in `MeshPart.PivotOffset`.
2. **Multiple children sharing a limb name:** E.g., `chronos` has 4 `RightUpperArm` `MeshPart`s (pauldron, trim, secondary plates), 2 `Head` `MeshPart`s, 4 `LowerTorso` `MeshPart`s, and 2 invisible `Part`s named `LowerTorso` (`Transparency = 1`, `5.5×6.0×1.6` & `7.2×6.3×2.2`) that host `ParticleEmitter`s. Every matching child gets welded independently to that limb.
3. **Sub-model or pre-welded accent:**
   - Pre-welded accent child (e.g., `blood_moon_armor.Head` contains `MoonCescent` attached via `WeldConstraint`).
   - Limb `Model` wrapper containing a root `BasePart` with the exact same name as the `Model`.
   - Special mythic sub-models (`Halo`, `LeftWing1`, `RightWing1`, `RavenCape`, `ChronosClock`, `ChronosWings`, `SerpentCape`, `SerpentCapeHip`, `SerpentAura`) mapped to a host limb table (`Head`, `UpperTorso`, or `LowerTorso`).

---

## 2. Base R15 Character vs. Armor Proportions

Measured from `ReplicatedStorage.assets.character`:

| R15 Limb | Base Character (`studs`) | Starter (`chainmail`) | Epic (`blood_moon_armor`) | Mythic (`chronos` main piece) |
| :--- | :---: | :---: | :---: | :---: |
| `Head` | `1.20 × 1.20 × 1.20` | `1.97 × 1.72 × 1.48` | `3.38 × 3.51 × 1.69` | `1.56 × 1.30 × 1.56` (+ crest `2.34 × 1.69 × 0.39`) |
| `UpperTorso` | `2.00 × 1.60 × 1.00` | `1.97 × 1.85 × 1.55` | `2.34 × 1.95 × 1.56` | `2.34 × 2.34 × 1.69` |
| `LowerTorso` | `2.00 × 0.40 × 1.00` | `2.22 × 1.36 × 1.51` | `2.86 × 1.56 × 1.82` | `2.51 × 0.42 × 1.40` (+ 4 hip tassets) |
| `UpperArm` (L/R) | `1.00 × 1.17 × 1.00` | `1.36 × 1.23 × 1.51` | `2.99 × 2.60 × 1.95` | `1.96 × 1.44 × 1.83` (+ 3 layered plates) |
| `LowerArm` (L/R) | `1.00 × 1.05 × 1.00` | `0.99 × 1.36 × 1.23` | `1.43 × 1.43 × 1.30` | `1.17 × 0.91 × 1.30` |
| `Hand` (L/R) | `1.00 × 0.30 × 1.00` | *(omitted)* | `1.43 × 1.17 × 1.82` | `1.30 × 1.04 × 1.30` |
| `UpperLeg` (L/R) | `1.00 × 1.22 × 1.00` | `1.02 × 1.23 × 1.29` | `1.04 × 1.04 × 1.30` | `1.36 × 1.17 × 1.30` |
| `LowerLeg` (L/R) | `1.00 × 1.19 × 1.00` | `1.04 × 0.99 × 1.01` | `1.69 × 1.43 × 2.34` | `1.36 × 0.91 × 1.30` |
| `Foot` (L/R) | `1.00 × 0.30 × 1.00` | `1.04 × 0.33 × 1.23` | `1.04 × 0.52 × 1.30` | `1.39 × 0.40 × 1.33` (+ ankle guard) |

**Design takeaway:** Silhouette progression comes primarily from **pauldrons (`UpperArm`), helmet crown/horns (`Head`), waist belt/tassets (`LowerTorso`), and shin flares (`LowerLeg`)** — while keeping leg thickness modest so walk/run animations do not clip thighs together.

---

## 3. Complete 28-Armor Catalog (`ReplicatedStorage.assets.armor`)

| Armor | Bounding Box (`studs`) | `MeshPart`s | `Part`s | `Motor6D` / `Bone` | `Emitter`s / `Beam`s / `Light`s | Notable Structure |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `bear` | `4.8 × 5.4 × 1.9` | 15 | 0 | 0 / 0 | 0 / 0 / 0 | Standard 15-limb |
| `blood_moon_armor` | `6.7 × 7.7 × 2.3` | 16 | 0 | 0 / 0 | 0 / 0 / 0 | Pre-welded `MoonCescent` on `Head` |
| `cactus` | `4.4 × 5.5 × 1.9` | 15 | 0 | 0 / 0 | 0 / 0 / 0 | Standard 15-limb |
| `chainmail` | `4.4 × 5.4 × 1.6` | 13 | 0 | 0 / 0 | 0 / 0 / 0 | Open hands (no `LeftHand`/`RightHand`) |
| `chronos` | `13.1 × 18.5 × 6.7` | 45 | 5 | 0 / 0 | 25 / 0 / 0 | `Sandstone`, `Highlight`, `ChronosClock`, `ChronosWings` (tier pairs) |
| `coral` | `5.2 × 6.0 × 1.8` | 15 | 0 | 0 / 0 | 0 / 0 / 0 | Standard 15-limb |
| `crystal` | `5.3 × 6.2 × 2.2` | 15 | 0 | 0 / 0 | 0 / 0 / 0 | Standard 15-limb |
| `dark_steel` | `5.1 × 5.4 × 1.8` | 15 | 0 | 0 / 0 | 0 / 0 / 0 | Standard 15-limb |
| `dragonfly` | `4.3 × 4.7 × 2.0` | 6 | 0 | 0 / 0 | 0 / 0 / 0 | Partial torso/arms/head; exempt from hat hiding |
| `elden` | `4.6 × 5.6 × 2.7` | 9 | 0 | 0 / 0 | 0 / 0 / 0 | 8 `Plastic` + 1 `Neon` |
| `elk` | `5.7 × 7.2 × 2.2` | 22 | 0 | 0 / 0 | 0 / 0 / 0 | Multi-piece limbs (antlers/layers) |
| `gold` | `4.7 × 6.0 × 1.7` | 15 | 0 | 0 / 0 | 0 / 0 / 0 | Standard 15-limb |
| `halo` | `20.9 × 12.1 × 6.9` | 91 | 5 | 61 / 0 | 161 / 3 / 2 | `Glass` wings (`LeftWing1`/`RightWing1`) + `Halo` |
| `ice_samurai` | `4.9 × 6.7 × 2.0` | 15 | 0 | 0 / 0 | 0 / 0 / 0 | Standard 15-limb |
| `iron` | `4.4 × 5.9 × 1.7` | 15 | 0 | 0 / 0 | 0 / 0 / 0 | Standard 15-limb |
| `leather` | `4.4 × 4.1 × 1.5` | 11 | 0 | 0 / 0 | 0 / 0 / 0 | Helmetless/partial starter |
| `molten` | `5.9 × 6.6 × 2.2` | 34 | 0 | 0 / 0 | 0 / 0 / 0 | 19 internal `WeldConstraint` accents |
| `mushroom` | `6.2 × 6.7 × 3.6` | 15 | 0 | 0 / 0 | 0 / 0 / 0 | Wide mushroom cap `Head` |
| `ninja` | `5.1 × 5.6 × 1.5` | 15 | 0 | 0 / 0 | 0 / 0 / 0 | Slim silhouette |
| `onyx` | `6.1 × 6.6 × 2.3` | 13 | 0 | 0 / 0 | 0 / 0 / 0 | Heavy shoulders, open hands |
| `pharaoh` | `5.8 × 6.8 × 2.3` | 16 | 0 | 0 / 0 | 6 / 0 / 1 | Subtle glow + `PointLight` |
| `raven` | `4.4 × 6.1 × 3.9` | 24 | 3 | 9 / 13 | 57 / 8 / 0 | `RavenCape` (skinned + `AnimationController`) + `ShadowBoots` FX |
| `rogue` | `4.4 × 5.4 × 1.5` | 15 | 0 | 0 / 0 | 0 / 0 / 0 | Slim silhouette |
| `seashell` | `4.9 × 6.1 × 3.0` | 15 | 0 | 0 / 0 | 0 / 0 / 0 | Standard 15-limb |
| `serpent` | `4.1 × 5.8 × 6.2` | 33 | 4 | 0 / 0 | 16 / 10 / 1 | `SerpentCape`, `SerpentCapeHip`, `SerpentAura` |
| `soul` | `4.9 × 6.2 × 1.8` | 15 | 0 | 0 / 0 | 0 / 0 / 0 | Standard 15-limb |
| `valor` | `7.4 × 7.6 × 3.9` | 27 | 0 | 0 / 0 | 0 / 0 / 0 | Layered heavy paladin silhouette |
| `void_reaper` | `5.3 × 6.9 × 2.7` | 15 | 5 | 0 / 0 | 60 / 33 / 0 | Heavy emitter + beam aura overlay |

---

## 4. Client Dressing, Scaling, Clearance & Clipping Pipeline

### 4.1 Core Dressing (`ReplicatedStorage.src.client.rig_dress_util`)
1. Clones the armor `Model` and names it `_armor:<ModelName>`, storing `_dressed_scale` and `_dressed_height` attributes for dirty-checking.
2. Applies uniform scale (`clone:ScaleTo(clone:GetScale() * scale)`).
3. Applies non-uniform height stretching (`Vector3.new(1, heightScale, 1)`) to `BasePart.Size`, `PivotOffset.Position`, `Attachment.Position`, `Motor6D`/`Weld` `C0`/`C1` positions, and `SpecialMesh` scale/offset — **skipping any part whose host limb is in `class_config.height_proportional_parts`** (prevents heads, helmets, and wings from stretching vertically on tall classes).
4. Welds every direct `BasePart` child (or inner same-named root of a `Model` child) to the matching R15 limb via `joint_util.weld(limb, piece, piece.PivotOffset)`.

### 4.2 Zero-Clipping Body & Hat Hiding (`render_armor` + `hide_hats_for_helmet_armor`)
- **Underlying limbs & face decals:** When an armor covers the body, each R15 limb (except `HumanoidRootPart`) and its child `Decal`s have their original transparency cached in the attribute `body_hidden_transparency` and set to `1`. When unequipped or switched, original transparency is restored cleanly from the attribute.
- **Avatar hats / hair (`Accessory`):** Any equipped armor containing a `Head` child (except `Dragonfly` or when `helmetless == true`) hides every `Humanoid:GetAccessories()` `Handle` (`Transparency = 1`) and disables all child `ParticleEmitter`, `Trail`, `Beam`, `Light`, `Fire`, `Smoke`, and `Sparkles` while storing their original state in `_hat_hidden_orig_enabled`.
- **Re-dress reconciliation:** Every 6 frames (full check every 30 frames), `render_armor` compares `_dressed_unlocks`, `_dressed_tier_stage`, `_dressed_scale`, `_dressed_height`, and `_dressed_helmetless` against current state; if any changed, it destroys and re-dresses cleanly.

### 4.3 Overhang Clearance Math (`armor_clearance_util`)
Computes the exact projection of an armor piece beyond its host limb along any unit direction `dir`:
```lua
extent = pos:Dot(dir)
       + math.abs(halfSize.X * cf.XVector:Dot(dir))
       + math.abs(halfSize.Y * cf.YVector:Dot(dir))
       + math.abs(halfSize.Z * cf.ZVector:Dot(dir))
clearance = math.max(0, maxArmorExtent - baseLimbExtent)
```
Use this pattern whenever mounting back weapons, shields, or shoulder pets on armored avatars so props automatically clear bulky pauldrons/chestplates.

---

## 5. Tiered Visual Evolution & Mythic Back-Attachment Animations

High-tier armors visually evolve as the player upgrades tiers / unlocks passives (`armor_dress_util` + `armor_animations` + `chronos_wing_util`):

1. **Procedural `Weld.C0` Wing Wave (`ChronosWings`):**
   - Authoring: `ChronosWings` has a temporary `WingRoot` part with `Weld`s to each wing disc. Each disc carries attribute `_chronos_wing_pair` (tier gate).
   - On dress: discs below unlocked pair count are destroyed; remaining `Weld.Part0` is reparented from `WingRoot` to `LowerTorso`, rest `C0` is saved in `_chronos_wing_rest`, and `WingRoot` is deleted.
   - Runtime (`ChronosWingUtil:step`): drives `bob` (Y sine), `flap` (Y rotation mirrored by `side = sign(rest.X)`), and `rock` (Z roll) with phase `lag` proportional to `abs(rest.X)` (creating an organic feather ripple from inner to outer discs) and smoothstep `presence` ease-in — **0 `AnimationTrack` overhead**.
   - `ChronosClock` welds `ClockRoot` to `UpperTorso`, clamps part transparency to `>= 0.5`, caches original transparency/emitter flags, and fades smoothly (`0.25s`) in/out via `fade_chronos_clock`.
2. **Dedicated `AnimationController` Cape (`RavenCape`):**
   - Only kept when unlocked passives `>= 2`; pivots to `UpperTorso` and welds `PrimaryPart`.
   - Uses its own `AnimationController` + `Animator` playing `idle_cape` vs `glide_cape`; enables cape `Beam`/`ParticleEmitter` trails and `glide` `Sound` only while gliding.
   - `ShadowBoots` emitters enable at passives `>= 1`.
3. **Humanoid-Driven `Motor6D` Wings (`Halo`):**
   - `Halo` welds `HaloRing` to `Head`.
   - `LeftWing1` / `RightWing1` (passives `>= 2`) attach to `LowerTorso` via `Motor6D` (scaling `C0`/`C1` translation by character scale) and play `idle`, `wing_idle`, and `wing_moving` on the character's `Humanoid.Animator`.
4. **Two-Part Articulated Cape (`Serpent`):**
   - Splits cloak into `SerpentCape` (`UpperTorso`) + `SerpentCapeHip` (`LowerTorso`) unlocked at `serpent_cape_config.worn_from_tier`, saving each `Weld.C0` in `_serpent_cape_rest` for procedural motion, plus `SerpentAura` welded to `UpperTorso`.
5. **Multiplayer FX Budget Culling:**
   - Every armor animation and emitter respects `fx_budget_util.HIDDEN_ATTRIBUTE` and stops playing animations on other players outside `clip_radius` from `CurrentCamera.CFrame.Position`.

---

## Common mistakes

- **Using Roblox `Accessory` objects for full-body voxel armor:** causes inconsistent attachment offsets across body packages and complicates multi-piece limb layering; Pixel Blade avoids `Accessory` entirely in favor of direct limb-named parts + `PivotOffset` welds.
- **Leaving underlying R15 limbs or face decals visible under armor:** causes severe Z-fighting on joints during walk/attack animations; always hide covered limbs/decals with reversible attribute caching (`body_hidden_transparency`).
- **Forgetting to disable emitters inside hidden avatar hats:** setting `Handle.Transparency = 1` leaves floating sparkles/flames around the helmet unless descendant emitters/beams/lights are also paused and cached.
- **Uniformly stretching helmets and wings on tall characters:** stretches heads into eggs; exclude `Head` and back attachments via a `height_proportional_parts` whitelist during vertical scaling.
- **Spawning `AnimationTrack`s for rigid floating wing blades:** wastes Animator budget across 20+ players; procedural `Weld.C0` sine/ripple motion (as in `ChronosWings`) is cheaper and scales cleanly.
- **Animating other players' capes/wings at infinite distance:** always cull off-range `Animator` tracks using camera distance (`clip_radius`).

## Checklist

- [ ] Author voxel armor pieces on a clean uniform grid (`0.10` studs in Blender/MagicaVoxel) and pack each armor set into **1 shared texture atlas** (`Plastic`, no `SurfaceAppearance`).
- [ ] Name direct children of the armor `Model` identically to the target R15 limbs (`Head`, `UpperTorso`, `LowerTorso`, etc.) and encode attachment offsets in `PivotOffset`.
- [ ] Make `LowerTorso` armor taller (`~1.3–1.6` studs) than the `0.40`-stud base R15 `LowerTorso` to eliminate waist gaps during combat leans.
- [ ] Scale silhouette aggressively by rarity via `UpperArm` pauldrons, `Head` silhouette, and tier-unlocked back sub-models (`Wings` / `Cape` / `Aura`), keeping thigh width conservative for clean running.
- [ ] Hide covered R15 limbs, face `Decal`s, and avatar `Accessory` handles + emitters with reversible original-state attributes on equip/unequip.
- [ ] Gate mythic back attachments by upgrade tier/passives, use procedural `Weld.C0` for rigid floating parts, and distance-cull animations/FX for non-local players.
