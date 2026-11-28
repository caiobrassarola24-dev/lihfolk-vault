---
tags: [templates, rbxm, ui, hud, store, shop, modals, rebirth, stud, models, assets, worldbuilding]
status: approved
---
# Custom Roblox Templates Pack

<!-- tldr:start -->
- 4 verified, backdoor-free `.rbxm` templates stored under `LIHFOLK_ASSETS/Templates/` (`CATALOG.csv`) for reuse across future Roblox projects.
- **Stud Environment Pack** (`Templates/Models/Stud_Environment_Pack.rbxm`): 31 classic stud props (`Trees`, `Snowy Trees`, `Hills`, `Rocks`, `Flowers`, `Fountain`, `Fence`, `Box`, `Crate`). Zero executable code (`READ ME` comment only; credit `astarisborn.itch.io` if reselling modified).
- **HUD By Gomas** (`Templates/UI/HUD_ByGomas.rbxm`): complete simulator HUD (`Left` grid: Index, Rebirth, Shop, V.I.P; `Right` list: CustomSpeed, Stock, MegaTsunami; `Labels`: Advice, Money, Speed). Zero scripts.
- **Store Kalb** (`Templates/UI/Store_Kalb.rbxm`): 1:1 trend/simulator Store frame (`ServerLuck`, `StarterPackHolder`, `Gamepasses`, `CoinPacks`, `VIP`, `FreeBrainrot`, `LuckyBlock`, plus `Gift`/`Cancel`/`GiftingTo`). Zero scripts.
- **FreeFrames Modals** (`Templates/UI/FreeFrames_Modals.rbxm`): 3 full simulator modal frames (`RebirthFree`, `OfflineEarningsFree`, `ToolsShopFree`), each with `Cover` `CanvasGroup`, `Main`, `CoverText`, and `CloseButton`. Zero scripts.
<!-- tldr:end -->

## Location & Catalogue

- **Folder:** `C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\assets\Templates\`
- **Catalogue:** `C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\assets\Templates\CATALOG.csv`
- **Asset Pack Index:** `C:\Users\caiom\OneDrive\Documentos\LihFolk Vault V2\assets\INDEX.md`

## Included Templates

### 1. Stud Environment Pack (`Stud_Environment_Pack.rbxm`)
- **Path:** `Templates/Models/Stud_Environment_Pack.rbxm` (originally `stud.rbxm`, 50 KB)
- **Root:** `Folder` (`stud models`) — 1,124 instances (`1073 Part`, `41 Model`, `5 UnionOperation`, `4 Folder`, `1 Script` comment-only `READ ME`)
- **Security Scan:** Clean — the single `Script` contains only license comments (`astarisborn.itch.io`), zero executable code. Delete `READ ME` when importing into a live game.
- **Contents:**
  - `Trees` (14): `Tree 1`–`Tree 7`, `Snowy Tree 1`–`Snowy Tree 6`, `Snow Tree 7`
  - `Nature` (13): `Hill 1`–`Hill 3`, `Snowy Hill 1`–`Snowy Hill 3`, `Rock`, `Mossy Rock`, `Log`, `Mushroom`, `Flower 1`–`Flower 3`
  - `Misc` (4): `Fountain`, `Fence`, `Box`, `Crate`
- **License:** Free to use/modify in any game and commissions; do not resell unmodified.

### 2. HUD By Gomas (`HUD_ByGomas.rbxm`)
- **Path:** `Templates/UI/HUD_ByGomas.rbxm` (originally `HUDBYGOMAS.rbxm`, 21.7 KB)
- **Root:** `ScreenGui` (`GUI`) — 104 instances, 0 scripts, 12 referenced image/texture IDs.
- **Security Scan:** Clean (0 scripts).
- **Structure:**
  - `HUD > Left` (`UIGridLayout`): `Index`, `Rebirth`, `Shop`, `V.I.P` buttons
  - `HUD > Right` (`UIListLayout`): `CustomSpeed`, `Stock`, `MegaTsunami`
  - `HUD > Labels` (`UIListLayout`): `Advice`, `Money`, `Speed`

### 3. Store Kalb (`Store_Kalb.rbxm`)
- **Path:** `Templates/UI/Store_Kalb.rbxm` (originally `1 1 STORE KALB (1).rbxm`, 31.5 KB)
- **Root:** `Frame` (`Store`) — 456 instances, 0 scripts, 57 referenced image/texture IDs.
- **Security Scan:** Clean (0 scripts).
- **Structure:**
  - `Header > Holder`: `ExitButton`, `Icon`, `Txt` (`"Store"`)
  - `Content > ScrollingFrame`: `ServerLuck`, `StarterPackHolder`, `Gamepasses`, `CoinPacks`, `VIP`, `FreeBrainrot`, `LuckyBlock`
  - Gifting controls: `Gift` (`"GIFT! 🎁"`), `Cancel`, `GiftingTo`
- **Integration Note:** Place inside a `ScreenGui` and wire all purchase buttons to server-authoritative `MarketplaceService` + `ProcessReceipt` (never trust client purchase events).

### 4. FreeFrames Modals (`FreeFrames_Modals.rbxm`)
- **Path:** `Templates/UI/FreeFrames_Modals.rbxm` (originally `FreeFrame-2.rbxm`, 29.8 KB)
- **Root:** `ScreenGui` (`FreeGui`) — 630 instances, 0 scripts, 8 referenced image/texture IDs.
- **Security Scan:** Clean (0 scripts).
- **Structure (`FRAMESFree`):**
  - `RebirthFree` (`Cover`, `Main`, `CoverText`, `CloseButton`)
  - `OfflineEarningsFree` (`Cover`, `Main`, `CoverText`, `CloseButton`)
  - `ToolsShopFree` (`Cover`, `Main`, `CoverText`, `CloseButton`)

## Usage Checklist
- Drag & drop the `.rbxm` directly into Roblox Studio (`ServerStorage.Templates` or `StarterGui`), or import via `InsertService` / Studio File > Import.
- For UI templates (`HUD_ByGomas`, `Store_Kalb`, `FreeFrames_Modals`), verify all referenced icon `rbxassetid://` assets load in your target experience and replace any third-party icons or placeholder text (`"MIKIDGUY"`, Spanish advice text, `"FreeBrainrot"`) before shipping.
- For `Stud_Environment_Pack`, remove the comment-only `READ ME` `Script` before publishing and anchor/check collisions on placed props.
