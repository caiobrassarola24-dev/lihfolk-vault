# Handoff 2026-11-09 egg-panel-buttons

<!-- tldr:start -->
> [!tldr] TL;DR
> - UI dos ovos no estilo da referência, com chance em fração ("1/1k", "4/100k") e pets pretos até serem obtidos. 2.
> - Causa do hover faltando: 63 GuiButtons do template tinham `Interactable = false` (não recebem MouseEnter nem Activated).
> - Clique real no OPEN 1: 1000 → 975 Wins, 1 pet.
> - P0 Persistência (lihfolk-systems PlayerData): pets, descobertos, Rebirth e Wins se perdem ao sair.
>
> Cost: TL;DR ~140 tok · whole note ~740 tok. Read more: ## Done · ## Evidence (Play test em Studio, 2026-11-09, com `user_mouse_input`)
<!-- tldr:end -->

## Goal of the session
1. UI dos ovos no estilo da referência, com chance em fração ("1/1k", "4/100k") e pets pretos até serem obtidos. 2. Hover também nos botões de dentro dos menus.

## Done
- **Causa do hover faltando:** 63 GuiButtons do template tinham `Interactable = false` (não recebem MouseEnter nem Activated). Todos ligados. Os sem sistema receberam `ComingSoon = "<TÍTULO>"`; o MenuController responde com "SOON!" no próprio botão (dentro de menu) ou aviso no HUD. Efeito colateral corrigido: Dash/Orbit Burst agora funcionam ao tocar/clicar; botões do painel Pets agora clicam de verdade.
- Card "XPBoost" da Store movido para `ServerStorage._Backup_2026-11-09_Rebirth` (x2 XP não existe).
- `PetsConfig`: `OpenCounts {1,3}`, `LuckBoost` (⏣105, ProductId 0), `formatChance`.
- `OrbitPetService`: `hatchMany` (tudo ou nada, capacidade para os N, auto-equip), `Discovered` por jogador (export/import), `discovered()`.
- `OrbitPetServer`: sem ProximityPrompt; `PetAction("Hatch", eggId, count)` validado (egg, count ∈ OpenCounts, distância, cooldown, batalha, DataLoaded); sync envia `discovered`.
- `OrbitPetsClient` reescrito (v1 em backup): painel em ScreenGui `EggPanels` (BillboardGui com AlwaysOnTop não aparecia na captura e, sem ele, o personagem cobria os botões), botões clonados de `Pets.EquipBest` (verde recolorido com o tema do Auras), ícones do template (Wins, Robux, Power, trevo do Lucky), pop-in, escala pela tela, some com menu aberto/batalha/revelação; revelação para 3 pets.

## Evidence (Play test em Studio, 2026-11-09, com `user_mouse_input`)
- Clique real no OPEN 1: 1000 → 975 Wins, 1 pet. Clique real no OPEN 3: −75 Wins, "YOU HATCHED 3 PETS! Cat • Dog • Dog", painel atualiza (Cat/Dog coloridos, Bunny/Fox pretos).
- Mouse em cima do Skip do Rebirth: HoverScale 1.060; clique → "SOON!".
- Painel do Shock Egg: 4 silhuetas, 50/100 · 35/100 · 13/100 · 2/100, botões no visual de studs.
- `formatChance`: 45%→45/100, 0.35%→3.5/1k, 0.1%→1/1k, 0.004%→4/100k, 0.0001%→1/1M.
- LogService sem erros/avisos de script (servidor e cliente).

## Not done / next step (start here)
1. **P0 Persistência** (lihfolk-systems PlayerData): pets, descobertos, Rebirth e Wins se perdem ao sair.
2. Index de pets usando `Discovered`; Fuse/Shiny na FuseStation.
3. Robux: Developer Products (ovos Chaos/Celestial, x3 LUCK), Game Pass (Auto Rebirth), um único ProcessReceipt, gate de PolicyService.

## State left behind
- Studio "+1 orb leveling" em Edit, Play parado. Mudanças não publicadas/salvas no arquivo.

## Learned
- Botões do template com `Interactable = false` = "ainda não ligado"; agora o padrão é `ComingSoon`.
- `screen_capture` não mostra BillboardGui com `AlwaysOnTop`; usar ScreenGui para painéis de interação.
- Em ScreenGui nova, usar `ZIndexBehavior = Sibling` (igual à GameUI) ao clonar botões do template.
