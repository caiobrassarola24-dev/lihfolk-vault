# Handoff 2026-11-09 pets-hover-auto

<!-- tldr:start -->
> [!tldr] TL;DR
> - Animação de hover suave em todos os botões do jogo. 2.
> - `StarterPlayerScripts.OrbitButtonFX` (LocalScript): mola por botão via UIScale (hover 1.06 suave, press 0.94, quique leve ao...
> - 4 hatches pelo prompt real: eventos Hatched + Inventory, Wins 5.000 → 4.900, 4 tiles, 3 equipados, ×1,18.
> - P0 Persistência (lihfolk-systems PlayerData) — pets, Rebirth e Wins se perdem ao sair.
>
> Cost: TL;DR ~140 tok · whole note ~870 tok. Read more: ## Done · ## Evidence (Play test em Studio, 2026-11-09)
<!-- tldr:end -->

## Goal of the session
1. Animação de hover suave em todos os botões do jogo. 2. Preço em Robux em cima do Auto do Rebirth. 3. Começar os Pets usando os templates.

## Done
- `StarterPlayerScripts.OrbitButtonFX` (LocalScript): mola por botão via UIScale (hover 1.06 suave, press 0.94, quique leve ao soltar), cobre todo `PlayerGui` + botões criados depois, gamepad (SelectionGained), Reduce Motion, opt-out `NoHoverFX`. O hover antigo do MenuController (tween linear 1.04) foi removido para não brigar.
- `Main.Rebirth.Auto.Price` (Frame com ícone Robux do menu de Auras + texto clonado do label "Auto"). Preço de `RebirthConfig.AutoRebirth` (GamePassId 0, DisplayRobux 69); com ID real lê `GetProductInfoAsync`.
- Pets (vault: Pet Hatching and Following End to End + Paid Random Items and Odds Disclosure):
  - `ReplicatedStorage.OrbitTraining.PetsConfig`: 14 pets, 4 ovos (chaves = `EggId` do EggTerrace), pesos, `oddsPercent`, `formatPercent`, `multiplier`.
  - `ReplicatedStorage.OrbitTraining.PetModels` gerados por `ServerStorage._OrbitPetKit` (estilo bloco, Studs, Neon só em destaque, sem luzes/partículas).
  - `ServerScriptService.OrbitPetService` (estado por uid, sorteio no servidor, sem yield entre checar Wins e gastar, gate de PolicyService fail-closed atrás de `WinsArePaid`, export/import para o save).
  - `ServerScriptService.OrbitPetServer` (ProximityPrompt em cada ovo, preço da placa vindo da config, remotes `PetAction`/`PetSync`, cooldowns, validação de uid `^p%d+$`).
  - `StarterPlayerScripts.OrbitPetsClient` (seguidores locais, painel Pets a partir do `PetTile` do template, quadro ODDS do ovo mais próximo, revelação).
  - Treino (§11) e dano (§5) multiplicados por `PetPowerMultiplier`/`PetDamageMultiplier`. `OrbitDataServer` salva/carrega pets (quando ligado).
  - Painel: `UIGridLayout` no `PetGrid`, `PetDetails` controlado pelo novo script, "+" de slots/espaço abrem a Store.

## Evidence (Play test em Studio, 2026-11-09)
- 4 hatches pelo prompt real: eventos Hatched + Inventory, Wins 5.000 → 4.900, 4 tiles, 3 equipados, ×1,18.
- Shock Egg: 4 hatches; Unequip ×1,9 → ×1,5; Equip Best → ×2,05 (40+40+25); Delete ok; entradas inválidas ("../../x", 5, "Nuke") ignoradas.
- Odds exibidas = sorteio: Dog 45/44,7, Cat 35/35,5, Bunny 15/14,7, Fox 5/5,1 (20.000 sorteios).
- Só o quadro ODDS do ovo mais próximo aparece. LogService sem erros/avisos de script (servidor e cliente).
- Capturas: revelação ("YOU HATCHED! Cat COMMON +8%"), painel Pets, Rebirth com "⏣69" no Auto.
- Hover: instalado em 259/260 botões; a sensação do hover não pôde ser testada com mouse via MCP.

## Not done / next step (start here)
1. **P0 Persistência** (lihfolk-systems PlayerData) — pets, Rebirth e Wins se perdem ao sair.
2. Fuse/Shiny (§67) na FuseStation; pet no Index.
3. Ovos de Robux + Auto Rebirth: criar Developer Products/Game Pass, instalar Receipts (um único ProcessReceipt), gate de PolicyService nos ovos pagos.
4. Revisar balanceamento dos pets com o dono.

## State left behind
- Studio "+1 orb leveling" em Edit, Play parado. Mudanças não publicadas/salvas no arquivo.

## Learned
- `execute_luau` (Server) faz `require` numa cópia própria do módulo: para testar estado de serviço, use o caminho real (ex.: `ProximityPrompt:InputHoldBegin/End` no cliente).
- `screen_capture` durante Play mostra a tela do cliente (útil para checar UI).
