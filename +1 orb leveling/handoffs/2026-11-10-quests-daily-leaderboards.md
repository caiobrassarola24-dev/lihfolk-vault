# Handoff — 2026-11-10 — Quests, Daily Rewards e Leaderboards (§92–95, §150)

<!-- tldr:start -->
> [!tldr] TL;DR
> - Fazer os passos 5, 6 e 7 da análise (Quests, Daily Rewards, Leaderboards), revisando sozinho até funcionar e ficar igual à...
> - Novo `ReplicatedStorage.OrbitTraining.QuestsConfig` (quests diárias/semanais, Daily Rewards, sequência, ícones, describe/clock)
> - Quests: 5 level ups → "Level up 5 times" pronto, selo vermelho "1" no HUD, CLAIM pelo servidor → +10 Wins; 5 ovos abertos pelo...
> - Mouse simulado: GameUI tem IgnoreGuiInset=true → coordenada do clique = AbsolutePosition (sem somar 58)
>
> Cost: TL;DR ~170 tok · whole note ~620 tok. Read more: ## Arquivos · ## Testado em Play
<!-- tldr:end -->

## Pedido do dono
Fazer os passos 5, 6 e 7 da análise (Quests, Daily Rewards, Leaderboards), revisando sozinho até funcionar e ficar igual à referência (`Referencias/Ui`: Pasted image 20261107174755 = Quests; 20261107175306 = placas PLAYTIME/STRENGTH/TROPHIES; HUD com botão Daily = 20261109102332; template `GameUITemplate.Main.Daily`).

## Arquivos
- Novo `ReplicatedStorage.OrbitTraining.QuestsConfig` (quests diárias/semanais, Daily Rewards, sequência, ícones, describe/clock)
- Novo `ServerScriptService.OrbitQuestService` (ModuleScript) + remotes `QuestSync`, `QuestAction`
- Novo `StarterPlayerScripts.OrbitQuestsClient`
- Novo `ServerScriptService.OrbitLeaderboardServer`
- Novo `ReplicatedStorage.OrbitTraining.EggModels` (cópias dos TemplateEgg, para ícones 3D)
- Novo menu `StarterGui.GameUI.Main.Daily`; `HUD.Utility.Daily`; `HUD.Left.Quests.CountBadge`; `Main.Quests.ClaimTemplate` / `StreakLabel`
- Alterados: `OrbitBattleServer` (Enemies/Stages/BossStage + BossKills), `OrbitPetServer` (Eggs), `OrbitRewardsServer` (Gifts), `OrbitTrainingServer` (bônus da sequência), `OrbitDataServer` (Quests + Playtime no save), `OrbitPetService.hatchFree`, `MenuController.showPage` (gradiente das abas do Quests)
- Backup: `ServerStorage._Backup_2026-11-10_QuestsDailyBoards`

## Testado em Play
- Quests: 5 level ups → "Level up 5 times" pronto, selo vermelho "1" no HUD, CLAIM pelo servidor → +10 Wins; 5 ovos abertos pelo remote real → "Open 5 eggs" + Weekly 5/30; resgate com mouse → CLAIMED ✓, Normal Egg revelado, card vai para o fim, contador 2/6; batalha Stage 1 → Enemies 5/25 e 5/300, Stages 1/3; Playtime conta por minuto; aba WEEKLY mostra "Resets in 5d 3h"
- Daily: botão do HUD com CLAIM!, Dia 1 resgatado com mouse → +10 Wins, ✓ CLAIMED, "Next in 3h 3m", selo some; lógica de dias (ontem → próximo dia, depois do 7 → 1, faltou → 1) conferida
- Leaderboards: Studio sem DataStore → "THIS SERVER • LIVE" com avatar, nome, 9.62M / 48.35K / 1m; para de tentar o DataStore depois do primeiro "sem acesso"
- Console: só os avisos esperados do DataStore no Studio e os 2 sons sem permissão

## Notas
- Mouse simulado: GameUI tem IgnoreGuiInset=true → coordenada do clique = AbsolutePosition (sem somar 58)
- Tudo salva só quando a persistência (P0) for ligada; export/import já prontos
- A sequência usa o relógio do servidor (UTC), não o do jogador
