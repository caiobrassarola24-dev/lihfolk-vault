# Handoff 2026-11-09 click-power-packs

<!-- tldr:start -->
> [!tldr] TL;DR
> - Rebirth só apagado quando indisponível; cursor padrão (muda só no hover); 3 botões de comprar Power abaixo da barra com...
> - `MenuController`: botão Rebirth sempre "Rebirth"; indisponível = cinza do template + legenda/studs a 50%; disponível = tema verde.
> - 5 cliques espaçados: deltas +1, +1, +1, +2 (crítico), +1; 1 clique → servidor recebeu 1 `TrainClick`.
> - P0 Persistência (lihfolk-systems PlayerData).
>
> Cost: TL;DR ~150 tok · whole note ~650 tok. Read more: ## Done · ## Evidence (Play em Studio, mouse simulado)
<!-- tldr:end -->

## Goal of the session
Rebirth só apagado quando indisponível; cursor padrão (muda só no hover); 3 botões de comprar Power abaixo da barra com valores pela progressão; clique dá Power x1 e o primeiro Dummy começa em x1.5.

## Done
- `MenuController`: botão Rebirth sempre "Rebirth"; indisponível = cinza do template + legenda/studs a 50%; disponível = tema verde. Legendas dos Power Packs atualizadas em `refresh()` com `PowerPacks.amount(i, LevelPowerRequired)`.
- `ReplicatedStorage.OrbitTraining.PowerPacks` (novo): fatores 3/12/60, Robux 19/49/199, ProductId 0.
- `HUD.Bottom`: SmallBoost/MediumBoost/LargeBoost visíveis lado a lado (0.32 de largura cada), sem `OpenMenu`, com `PowerPack = i` e `ComingSoon = "POWER PACK"`.
- `OrbitButtonFX`: cursor padrão; PointingHand só com hover num botão `Interactable`; libera hover/cursor se o botão sumir, for destruído ou desativado.
- `Rules`: `ClickBasePower = 1`, `ClicksPerSecond = 10`, `ClickBurst = 12`.
- `OrbitTrainingServer`: remote `TrainClick` (sem argumentos, token bucket, fora de batalha, DataLoaded) → `Progression.gainPower` + fx `ClickGain`.
- `StarterPlayerScripts.OrbitClickClient` (novo): clique/toque fora da UI (toque curto, sem arrastar câmera) → `TrainClick`; popup "+N" (e CRITICAL!) no ponto clicado, com pool.
- `BasicDummy.PowerMultiplier` 1 → 1.5.
- Vault: `Game rules.md` §4, §6, §14 e §146 atualizados.

## Evidence (Play em Studio, mouse simulado)
- 5 cliques espaçados: deltas +1, +1, +1, +2 (crítico), +1; 1 clique → servidor recebeu 1 `TrainClick`.
- Power Packs no Level 1: +225 / +900 / +4.5K.
- Cursor: sobre o botão Rebirth do HUD = PointingHand; fora de botão = padrão.
- Menu Rebirth: Level 1 → "Rebirth" cinza apagado; Level 10 → verde.
- LogService sem erros de script.
- Observação: num primeiro lote de cliques o Power subiu 40 com 5 cliques; não se repetiu em nenhum teste controlado (todas as mudanças de Power rastreadas vieram de cliques). Se você vir Power subindo sem clicar/treinar, avise.

## Not done / next step (start here)
1. P0 Persistência (lihfolk-systems PlayerData).
2. Receipts (um ProcessReceipt) + Developer Products para Power Packs, ovos de Robux, x3 Luck, Auto Rebirth.
3. Decidir se Power comprado sobe vários Levels de uma vez (regra §17).

## State left behind
- Studio "+1 orb leveling" em Edit, Play parado. Mudanças não publicadas/salvas no arquivo.

## Learned
- `user_mouse_input` `mouseButtonClick` às vezes não gera `Activated`; usar `mouseButtonDown` + `mouseButtonUp`.
