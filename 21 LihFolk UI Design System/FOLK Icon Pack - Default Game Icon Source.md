---
tags: [icons, icon-pack, folk-icon-pack, folk-stud-ui, ui, hud, menu, currency, eggs, emojis, ranks, keyboard-keys, assets, default-source]
status: approved
---
# FOLK Icon Pack - Default Game Icon Source

<!-- tldr:start -->
- **Default primary source for ALL game icons going forward:** `C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\Icons\FOLK Icon Pack (1)` (4,132 files: 3,152 PNG + 971 SVG across 6 categories).
- Always search this folder **first** before generating new icons or inventing Roblox asset IDs, using `py "C:\Users\caiom\.gemini\config\skills\folk-stud-ui\scripts\icons.py" find <keywords>` (auto-configured to resolve this exact path by default).
- Categories: `Currency and Items` (691 PNG), `Eggs` (150 PNG), `Emojis` (224 PNG), `Keyboard Keys` (1,825 files / 1,216 PNG), `Menu and Controls` (514 files / 508 PNG), and `Ranks` (727 files / 363 PNG).
- **Selection rules:** use `.png` only (Roblox rejects `.svg`), prefer `Outline` / `1st Outline 256px` / `Golden_Outline` for Folk Stud UI and cartoon simulator HUDs, and use `_4x.png` inside `Keyboard Keys` (base icons are too small).
- **Upload workflow:** never bulk-upload the whole pack — copy only the needed PNGs with `icons.py get`, upload via `RobloxStudio.upload_image`, and cache returned `rbxassetid://` IDs in a game config table.
- **Licence check:** `Ranks` and `Keyboard Keys` are CC0 (RhosGFX). The remaining folders originate from a community UI icon catalog (`README.txt`) — verify commercial licence compliance before publishing a monetised release.
<!-- tldr:end -->

## Default Path (Mandatory First Lookup)

- **Folder:** `C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\LihFolk Vault V2\Icons\FOLK Icon Pack (1)`
- **Paired Global Skill:** `folk-stud-ui` (`C:\Users\caiom\.gemini\config\skills\folk-stud-ui\`)
- **Helper CLI:** `py "C:\Users\caiom\.gemini\config\skills\folk-stud-ui\scripts\icons.py"` (pre-configured with this folder as its #1 default pack location)

Whenever a game UI, HUD, shop, quest, currency, rebirth, egg, emoji, rank badge, or keybind prompt needs an icon, **check `FOLK Icon Pack (1)` first** before generating custom artwork.

## Folder & Category Breakdown (4,132 Total Files)

| Folder | Total Files | PNGs | Naming & Variants | Best Use |
|---|---:|---:|---|---|
| `Currency and Items` | 691 | 691 | `1st`, `2nd`, `Outline`, `Black`, `White` at `256px` | Currencies, gems, coins, hearts, potions, weapons, boosts, auras, items |
| `Eggs` | 150 | 150 | `Regular`, `Outline`, `Golden_Regular`, `Golden_Outline` | Pet eggs, gacha/hatch UI, crates, shop banners |
| `Emojis` | 224 | 224 | `Outline` & `No Outline` at `256px` | Reactions, chat/toast badges, status/emote buttons |
| `Keyboard Keys` | 1,825 | 1,216 | Base + `_4x`, `_black`, `_white`, `_noOutline` (PNG + SVG) | PC keybind prompts (`E`, `Q`, `F`, `Space`, arrows, modifiers) — **always pick `_4x.png`** |
| `Menu and Controls` | 514 | 508 | `1st`, `2nd`, `Outline`, `Black`, `White` at `256px` | Left-rail HUD buttons (Shop, Quests, Backpack, Rebirth, Settings, Trade, Invite, Close, Audio) |
| `Ranks` | 727 | 363 | Tiered rank emblems (PNG + SVG, e.g. `diamond-amethyst-1..12`) | Leaderboards, rebirth tiers, mastery ranks, VIP/season badges |

## Quick CLI Workflow (`folk-stud-ui/scripts/icons.py`)

```powershell
# Confirm the pack resolves automatically to FOLK Icon Pack (1)
py "C:\Users\caiom\.gemini\config\skills\folk-stud-ui\scripts\icons.py" where

# Search for icons by keyword (ranks Outline / Glossy / 256px highest, skips SVG)
py "C:\Users\caiom\.gemini\config\skills\folk-stud-ui\scripts\icons.py" find coin gem shop sword rebirth

# Copy only the chosen PNGs to a staging folder (spaces replaced with underscores for upload)
py "C:\Users\caiom\.gemini\config\skills\folk-stud-ui\scripts\icons.py" get "<staging_folder>" "<rel/path1.png>" "<rel/path2.png>"
```

## Common Mistakes & Selection Rules

- **Uploading `.svg` files:** Roblox `ImageLabel`/`ImageButton` only accepts raster images (`.png`/`.jpg`). Always pick the `.png` sibling.
- **Using tiny base `Keyboard Keys`:** Base key PNGs are small and blur when scaled. Always select the `_4x.png` variants.
- **Flat/White icons on vivid stud cards:** `Black`/`White`/flat icons wash out on saturated cartoon buttons. Prefer `Outline` (`1st Outline 256px`, `Golden_Outline`) or wrap in `FolkStudUI.sticker` (black outline + drop shadow).
- **Bulk-uploading the pack:** Never upload unused icons. Upload only what the current screen needs and store the returned `rbxassetid://` IDs in a central Lua config module so no icon is uploaded twice.
- **Ignoring spaces in filenames:** Filenames in `Currency and Items`, `Menu and Controls`, and `Emojis` contain spaces. `icons.py get` automatically replaces spaces with `_` on export.

## Licences & Shipping Checklist

- `Ranks` and `Keyboard Keys` include a **CC0 licence** (by RhosGFX, see `Ranks/License.txt`).
- `Currency and Items`, `Eggs`, `Emojis`, and `Menu and Controls` come from `https://noobiscool0.github.io/UI-Icon-Pack-Catalog/` (`README.txt`) and carry no bundled licence file — confirm commercial rights before shipping a live monetised experience, or swap any unverified icon with custom/licensed art.
- Before shipping, confirm every uploaded icon loads cleanly in Studio Play (`Image` uses Image ID, never a Decal ID) and appears in the game's icon ID table.
