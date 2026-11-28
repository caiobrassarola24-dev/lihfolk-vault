---
tags: [teardown, trend-game, monetization, purchase-fx, buy-transition, confetti, fireworks, chat-broadcast, textchatservice, ui-animation, hover, frame-animator, stud-map, sounds, polish, benchmark]
status: approved
trust: Measured
---
# Plus1 Drill Mine - Purchase Juice, Chat Broadcasts, Animations and Stud Polish

<!-- tldr:start -->
- Complete forensic teardown of `+1 Drill % Mine Admin Paine By Noctis.rbxl` — our **gold-standard polish blueprint** for Robux purchase juice, server-wide chat broadcasts, UI animations, SFX architecture, and modern stud map craft.
- **Robux Purchase Flow (6-layer pipeline):** `PromptSound` (`112283037672337`) + spinning Robux `BuyTransition` overlay (`0.25s` fade to `0.35`, spinning sunburst `90°/s` + Robux icon `180°/s`, `75s` timeout + client `Prompt*Finished` backstops) -> icon shrinks `0.25s Back In` -> **`"THANKS FOR SUPPORTING!"`** pops `0.45s Back Out` for `1.6s` -> `PurchasedSound` (`126236019008635`) + 4-ring `FireworkModule` + UI & 3D welded `ConfettiFX` (120 particles + SFX `134947109312227`) -> server-wide RichText chat broadcast + top HUD banner!
- **Server-Wide Chat Broadcast Trick:** Uses `TextChatService.TextChannels.RBXGeneral:DisplaySystemMessage(richText)` with official Roblox private-use font glyphs `utf8.char(0xE000)` (Verified) and `utf8.char(0xE001)` (Premium) placed **outside** the random bright player name `<font>` tag in white `#FFFFFF`, escaped against RichText injection, and mirrored on a top-screen `Anuncios` banner (`6s`, `0.4s` fade).
- **UI Animation & Micro-Juice Suite:** `FrameAnimator` (`0.22s Back Out`, FOV `70->50`, `BlurUi` enabled **only while open**), `HoverController` (`0.95` hover / `0.87` click / `10°` tilt + 6-slot SFX pool), `ShopSunburstSpin` (`CanvasGroup`-wrapped at `30Hz` so rotated bursts clip properly), `StudsTileFix` (`86:114` pixel `TileSize` lock), `UIClickSound` (`DescendantAdded` + `ProximityPromptService`), `ClickEffect` (8 circles + 8 radial streaks), and `AnimatedText` (2-layer `CanvasGroup` stroke-below-fill pass order).
- **Map & Rig Standards:** `GlobalShadows = false`, `Plastic` + PBR `MaterialVariant`s (`Inlet`, `Universal`, `Studs_2`, `Weld`, `Studs`, `2022 Stud`), `Texture` `6905003203` (`tr=0.95`), 3-column crimson/gold `Leaderboards` with dancing `#1` avatars (`71105746210464`), red-glowing `DevProduct` pedestals with DataStore-persisted 7-day countdowns, and 109 rig/character animations.
<!-- tldr:end -->

> **Source & Trust:** Measured directly (read-only) from `+1 Drill % Mine Admin Paine By Noctis.rbxl` on 2026-11-25. Visual captures saved in `_assets/drill_mine_reference/`.

---

## 1. The 6-Layer Robux Purchase Celebration Architecture

Never leave a Robux purchase silent or abruptly pop back to gameplay. Every Gamepass and Developer Product purchase in our games should follow this proven 6-layer sequence:

### Layer 1 — Prompting Overlay (`BuyTransitionController`)
- Triggered the instant the player clicks a Robux offer (`PurchaseResult:FireClient(player, "Prompting", ctx)` for server prompts, or `BuyTransitionController.PromptGamePass(id)` for client prompts).
- Plays `PromptSound` (`rbxassetid://112283037672337`, `Vol = 0.5`).
- Fades a fullscreen dark backdrop (`ZIndex + 1000`) from `1 -> 0.35` in `0.25s Quad Out`.
- Spins two layered images via `RunService.Heartbeat`:
  - `Shadow` sunburst (`rbxassetid://76388553302230`) `UIGradient.Rotation += 90 * dt`
  - Robux `Icon` (`rbxassetid://119844799298310`) `Rotation += 180 * dt`
- **Anti-Softlock Safety Nets (MANDATORY):**
  1. `PROMPT_TIMEOUT = 75` seconds forced hide if Roblox swallows the finished event.
  2. Client-side listeners on BOTH `MarketplaceService.PromptProductPurchaseFinished` AND `MarketplaceService.PromptGamePassPurchaseFinished` as backstops so a rapid double-click or server mismatch NEVER leaves the spinning Robux icon frozen on screen.

### Layer 2 — Thank-You Screen (`"THANKS FOR SUPPORTING!"`)
- On `"Success"`:
  1. Stop spinning.
  2. Shrink Robux `Icon` to `0,0` in `0.25s Back In` + fade `ImageTransparency -> 1`.
  3. Wait `0.18s`.
  4. Spring in double-layered `GothamBlack` text **`"THANKS FOR SUPPORTING!"`** (outer `Double` + inner `Amount`, each with `UIGradient` + `UIStroke`) from `Size = 0` to `originalTextSize` in **`0.45s Back Out`**, fading text & strokes in over `0.35s Quad Out`.
  5. Hold **`1.6s`** (`SUCCESS_HOLD_TIME`), then fade entire overlay out over `0.30s Quad In`.

### Layer 3 — Layered Celebration SFX + 3D World Fireworks (`FireworkModule`)
- Plays `PurchasedSound` (`rbxassetid://126236019008635`, `Vol = 0.3`) + `FireworkSound` (`rbxassetid://6958700030`, `Vol = 0.5`, cleaned up on `Sound.Ended` + `30s` Debris failsafe — NEVER use `TimeLength + 1` on a fresh clone because unloaded sounds report `TimeLength == 0`!).
- Spawns **4 firework burst parts (`Fireworks1..4`) in a ring around the player (`RADIUS = 8` studs)**:
  - `t = 0.0s`: emit `dust` + `dust2` (`5` particles each)
  - `t = 0.3s`: emit all `Attachment` child `ParticleEmitter`s (`10` particles each)
  - `t = 3.0s`: `Debris:AddItem(part, 3)`

### Layer 4 — Dual Screen + 3D Welded Confetti (`ConfettiFX`)
- **2D UI Rainbow Confetti:** Spawns falling/spinning `ImageLabel`s using verified textures:
  - Green: `rbxassetid://70595396202234`
  - Red: `rbxassetid://135285110603696`
  - Blue: `rbxassetid://125037894780909`
- **3D Overhead Player Burst:** Creates a massless invisible `Part` welded (`WeldConstraint`) to `HumanoidRootPart` at `CFrame.new(0, 4, 0)` so it moves with the player, clones `confettiemitter`, emits **`120` particles**, plays positional 3D firework pop (`rbxassetid://134947109312227`, `RollOffMaxDistance = 200`), and cleans up after `4s`.

### Layer 5 — Server-Wide Chat Broadcast WITH Official Badges (`PurchaseService` + `GlobalMessageService`)
- Runs asynchronously (`task.spawn`) inside `recordPurchase` for BOTH DevProducts (after `PurchaseGranted`) and GamePasses (`PromptGamePassPurchaseFinished` with `wasPurchased == true`).
- Records `data.TotalRobuxSpent += price` and appends `{ Id, Price, Playtime }` to `data.PurchaseHistory`.
- **Official Roblox Chat Badge Glyph Trick:**
  ```lua
  local VERIFIED_GLYPH = utf8.char(0xE000) -- Official Roblox Verified checkmark
  local PREMIUM_GLYPH  = utf8.char(0xE001) -- Official Roblox Premium icon
  -- Keep badges OUTSIDE the name's color tag in white (#FFFFFF) so they look authentic!
  ```
- **RichText Escape + Broadcast Format:**
  ```lua
  local NAME_COLORS = { "#FF4D6D", "#FFB703", "#00D4FF", "#7CFF6B", "#B967FF", "#FF7A00", "#00FFC6" }
  local function escapeRichText(v)
      return tostring(v or ""):gsub("&","&amp;"):gsub("<","&lt;"):gsub(">","&gt;"):gsub('"',"&quot;"):gsub("'","&apos;")
  end
  local msg = '<font color="' .. nameColor .. '"><b>' .. escapeRichText(player.Name) .. '</b></font>'
      .. (badges ~= "" and '<font color="#FFFFFF">' .. badges .. '</font>' or "")
      .. ' <font color="#FFFFFF">has purchased the <b>' .. escapeRichText(info.Name) .. '</b> for </font>'
      .. '<font color="#00FF66"><b>' .. price .. ' Robux</b></font>'
      .. '<font color="#FFFFFF"><b>!</b></font>'
  GlobalMessageService.Send(msg) -- FireAllClients
  ```
- **Client Receiver (`GlobalMessageController`):**
  - Uses `WaitForChild` all the way down (`Remotes:WaitForChild("GlobalMessageService"):WaitForChild("GlobalSystemMessage")` and `TextChatService:WaitForChild("TextChannels", 10):WaitForChild("RBXGeneral", 10)`) so fast/slow clients never miss announcements.
  - Calls `channel:DisplaySystemMessage(text)`.

### Layer 6 — Top-Screen RichText Announcement Banner (`AnnouncementDisplayClient`)
- Listens to the **exact same** `GlobalSystemMessage` RemoteEvent!
- Sets `label.RichText = true`, fades in `TextTransparency: 1 -> 0` over `0.4s`, holds **`6s`**, fades out over `0.4s`, and hides the frame.

---

## 2. UI Animation, Hover, Click & Toast Polish Standards

### Modal Open / Close (`FrameAnimator`)
- **Open:** `0.22s Back Out`, tweens camera `FieldOfView: 70 -> 50` (`0.22s Sine Out`), slides HUD offscreen (`0.19s Back In`, `36px` padding), enables `Lighting.BlurUi` (`Size: 0 -> 24`, `0.22s Sine`).
- **Close:** Faster (`0.09s Quad In`), restores FOV `50 -> 70` (`0.11s Sine In`), slides HUD back (`0.19s Back Out`), **disables `BlurUi.Enabled = false`** once at 0 (critical perf rule: an enabled `BlurEffect` costs a fullscreen pass every frame even at `Size = 0`!).

### Button Hover & Click Tactile Feel (`HoverController`, `UIClickSound`, `ClickEffect`)
- **Scale & Tilt (`HoverController`):**
  - Hover in: `UIScale -> 0.95` (`0.12s Quad Out`) + icon tilt `10°` + pooled hover SFX (`139295675611093`, 6-sound pool so rapid sweeps never clip or spam instances).
  - MouseDown: `UIScale -> 0.87` (`0.06s Quad Out`), release bounce `0.98` (`0.25s Back Out`).
  - Spinning button sunbursts (`45°/s`) and rainbow gradients (`90°/s`) throttled to `30Hz`.
- **Global Click SFX (`UIClickSound`):** Hooks every `GuiButton.Activated` via `PlayerGui.DescendantAdded` PLUS `ProximityPromptService.PromptTriggered` using preloaded click SFX (`rbxassetid://72297116609623`, `Vol = 0.3`).
- **Screen-Space Click Sparkle (`ClickEffect`):** On every click/tap, bursts `8` white rounded circles (`4–10px`) + `8` radial white streaks (`12–28 × 2px`, rotated to angle) outward `30–60px` over `0.5s Quad Out` while shrinking to `0` and fading out.

### Studded UI Aspect Lock & Clipped Sunbursts
- **`StudsTileFixClient` (`AspectTrueTile` tag):** Authored `TileSize` in `Scale` squishes studs on wide buttons. Lock `TileSize` in exact pixels on `AbsoluteSize` change using `TILE_ASPECT = 86 / 114`.
- **`ShopSunburstSpinClient`:** Rotated `GuiObject`s escape `ClipsDescendants` in Roblox. Wrap every spinning `Sunburst` `ImageLabel` inside a card-sized `CanvasGroup` (`ClipsDescendants = true`) and update `Rotation` at **`30Hz`** (`25°/s`) only while the shop frame is visible.

### Color-Coded Pop Toasts (`NotificationsController`)
- `SCALE_START = 0 -> SCALE_OVERSHOOT = 1.15` (`0.2s Back Out`), visible `1.6s`, pop out `0.2s Back In`.
- Preloaded per-type sounds (`ContentProvider:PreloadAsync` on boot so first toast is never late!):
  - Error / Red: `rbxassetid://123430321654900`
  - Success / Green: `rbxassetid://136993031050456`
  - Default / Rainbow: `rbxassetid://116155134441855`

### Animated Per-Character Text (`AnimatedText`)
- **Dual-CanvasGroup Stroke Pass Order:** Never stack stroked per-character `TextLabel`s sequentially (each glyph's stroke bites into its neighbor's fill!). Split into 2 `CanvasGroup` layers: **all stroke layers at `ZIndex z`**, **all fill layers at `ZIndex z+1`**, animating only `Position` + `UIScale` (`0.22s` enter cubic-bezier `(.34, 1.56, .64, 1)`). Use `TextService:GetTextBoundsAsync` with `FontFace` (never `GetTextSize` on modern fonts!).

---

## 3. Verified SFX Library (Measured from `SoundService`)

| Role | Asset ID | Default Vol | Notes |
|---|---|---|---|
| Robux Prompt Open | `rbxassetid://112283037672337` | `0.50` | Plays immediately on clicking any Robux offer |
| Purchase Click | `rbxassetid://118810705698560` | `0.30` | Tactile button confirmation |
| Purchase Success Chime | `rbxassetid://126236019008635` | `0.30` | Plays with Thank-You banner |
| Celebration Firework | `rbxassetid://6958700030` | `0.50` | Plays with 4-ring world fireworks |
| 3D Overhead Confetti Pop | `rbxassetid://134947109312227` | `1.00` | Positional 3D burst above buyer's head |
| Global UI Click | `rbxassetid://72297116609623` | `0.30` | Buttons + ProximityPrompts |
| UI Hover Sweep | `rbxassetid://139295675611093` | `0.60` | 6-slot sound pool |
| Toast Green (Success) | `rbxassetid://136993031050456` | `0.60` | Preloaded on join |
| Toast Red (Error) | `rbxassetid://123430321654900` | `0.60` | Preloaded on join |
| Toast Default / Pop | `rbxassetid://116155134441855` | `0.60` | Preloaded on join |
| Upgrade / Cash | `rbxassetid://137771197859895` / `100369772444661` | `0.50` / `0.30` | Upgrades & coin pickups |
| Leaderboard `#1` Dance Anim | `rbxassetid://71105746210464` | N/A | Looped on #1 player pedestal rig |

---

## 4. Map, Pedestal & Animation Architecture Highlights

- **Lighting (`GlobalShadows = false`):** `Brightness = 1.5`, `ClockTime = 12`, `Ambient = RGB(255,252,245)`, `OutdoorAmbient = RGB(111,111,111)`, `EnvironmentDiffuseScale = 0.75`, `EnvironmentSpecularScale = 0`, `ColorCorrection (Contrast = 0.25, Saturation = 0.10)`, `Bloom (Intensity = 0.10)`, Cartoon Sky (`6295671271`..`6295671667`).
- **Stud Materials & Overlays:** Uses `MaterialVariant`s (`Inlet`, `Universal`, `Studs_2`, `Weld`, `Studs`, plus `2022 Stud` `Glacier` + normal `10509831753`) paired with subtle `Texture` `rbxassetid://6905003203` (`tr=0.95`) and `10035903047` (`tr=0.75`).
- **DevProduct Pedestals (`DevProduct1` + `DevProductPedestalServer`):**
  - `Universal` slate-grey beveled base (`8.3×0.5×8.2`, `RGB(115,117,133)`) + glowing crimson top pad (`7.4×0.4×7.4`, `RGB(158,28,34)`) + 4 corner `Glow` emitters + floating rotating hero model + `AnimatedText` rainbow billboard + **DataStore-persisted 7-day offer deadline** (`PedestalOfferDeadlines`) synced via attribute `OfferDeadline` so timers never reset on server reboot!
- **3-Column Hub Leaderboards:** Crimson framed (`Leaderboards` header), 3 glowing yellow boards with tilted crowns, stepped podiums in front, and live `#1` top player avatars playing dance animation `rbxassetid://71105746210464`.
- **Animation Pipeline:** Separates creature/lucky-block locomotion into clean `Idle` + `Walk` / `Idle_Box` / `Idle_Winged` `KeyframeSequence` clips (`109` active animations) plus procedural `DrillClient` camera shake and `PadUnboxing` tween choreography.

---

## 5. Common Mistakes (Caught & Fixed in the Reference Codebase)

- **Forgetting client-side `Prompt*Finished` backstops on `BuyTransition`:** If a player double-clicks or Roblox throttles a prompt, the server skips the mismatched `pending.ProductId` and the spinning Robux icon freezes permanently on screen. Always pair server `PurchaseResult` with client `Prompt*Finished` + a `75s` timeout.
- **Using `FindFirstChild` instead of `WaitForChild` for `GlobalSystemMessage`:** Clients joining slowly silently miss the event connection and never see server purchase broadcasts for the whole session.
- **Using `Debris:AddItem(soundClone, soundClone.TimeLength + 1)`:** Unloaded cloned sounds report `TimeLength == 0`, cutting a 4-second firework sound off at 1 second! Always clean up on `sound.Ended:Once(...)` with a long failsafe (`Debris:AddItem(sound, 30)`).
- **Leaving `Lighting.BlurUi.Enabled = true` at `Size = 0`:** Still consumes a fullscreen GPU pass every frame. Toggle `.Enabled = false` when closed.
- **Rotating `ImageLabel` sunbursts directly inside `ClipsDescendants` frames:** Rotated `GuiObject`s escape `ClipsDescendants` in Roblox. Wrap in a `CanvasGroup` and throttle rotation updates to `30Hz`.
- **Trusting client `context` string on Robux grants:** Always verify `receiptInfo.ProductId == expectedProductIdForContext` server-side before granting any item.

## 6. Checklist Before Shipping Monetization & UI Polish
- [ ] Every Robux prompt opens a `BuyTransition` overlay with `75s` timeout + client `Prompt*Finished` backstops.
- [ ] Successful purchases trigger `"THANKS FOR SUPPORTING!"` (or game-specific success banner), preloaded SFX, 3D fireworks/confetti, AND a server-wide `RBXGeneral:DisplaySystemMessage` broadcast (RichText-escaped, Verified/Premium glyphs in white outside player name color).
- [ ] All toast/click/hover sounds are preloaded on join (`ContentProvider:PreloadAsync`) and pooled where rapid-fired.
- [ ] `BlurUi` is disabled when no modal is open; rotating card sunbursts live inside `CanvasGroup`s throttled to `30Hz`.
- [ ] Limited-offer pedestals persist their deadline in a `DataStore` and sync displayed values from config at runtime.

## Visual References
- `_assets/drill_mine_reference/drill_mine_overview.jpg`
- `_assets/drill_mine_reference/drill_mine_pedestal.jpg`
- See also: `06 World Building and Art/Stud Map Construction Guide - Modern Classic Roblox Style.md`
