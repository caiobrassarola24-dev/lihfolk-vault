# Handoff 2026-11-09 rebirth-fix

<!-- tldr:start -->
> [!tldr] TL;DR
> - Arrumar o Rebirth (regras §68–§74) seguindo o vault (`24 Worked Builds/Rebirth and Prestige System End to End`) e registrar as...
> - Novo `ReplicatedStorage.OrbitTraining.RebirthConfig` (ModuleScript): `requiredLevel`, `powerMultiplier`, `damageMultiplier`...
> - Level 10, R0 → Rebirth: R1, Level 1, Power 0, Orbit 1; eventos "REBIRTH COMPLETE! ×1.5" e "NEW DUMMY UNLOCKED!
> - P0 Persistência (lihfolk-systems PlayerData) — sem isso o Rebirth se perde ao sair.
>
> Cost: TL;DR ~160 tok · whole note ~730 tok. Read more: ## Done · ## Evidence (Play test em Studio, 2026-11-09)
<!-- tldr:end -->

## Goal of the session
Arrumar o Rebirth (regras §68–§74) seguindo o vault (`24 Worked Builds/Rebirth and Prestige System End to End`) e registrar as decisões do dono.

## Done
- Novo `ReplicatedStorage.OrbitTraining.RebirthConfig` (ModuleScript): `requiredLevel`, `powerMultiplier`, `damageMultiplier`, `canRebirth`, `count` (sanitiza NaN/infinito/frações). Servidor e menu usam o mesmo módulo.
- `OrbitProgression`: `requiredLevel` e `tryRebirth` usam o RebirthConfig; nenhum yield entre a checagem e o reset.
- `OrbitTrainingServer`:
  - **Bug corrigido:** o feixe "NEW DUMMY UNLOCKED" só considera Dummies no Workspace (antes podia apontar para backups em ServerStorage).
  - `RequestRebirth`: cooldown de 1 s por jogador, recusa argumentos, avisos "NOT READY YET — Reach Level X" e "Leave the battle first".
  - Atributos `NextDummyName` / `NextDummyRebirths` por jogador, recalculados sempre que `Rebirths` muda (rebirth, painel dev, load de dados).
  - Multiplicador de Power do treino vindo do RebirthConfig.
- `OrbitBattleServer`: multiplicador de dano vindo do RebirthConfig.
- `MenuController`: menu de Rebirth mostra ×Power atual → próximo, "Unlocks IRON DUMMY! • ×1.25 Damage" (ou "X DUMMY at N Rebirths"), botão "LEVEL N REQUIRED" / "LEAVE BATTLE FIRST". Skip e Auto mostram "Coming soon" em vez de não fazer nada.
- Botão `HUD.Right.DoubleXP` removido (x2 XP não existe mais).
- Backups: `ServerStorage._Backup_2026-11-09_Rebirth` (versões antigas dos 4 scripts, desativadas, + DoubleXP).
- Vault: `Game rules.md` §14, §32, §34, §72 atualizados com as decisões; PROJECT_STATE atualizado.

## Evidence (Play test em Studio, 2026-11-09)
- Level 10, R0 → Rebirth: R1, Level 1, Power 0, Orbit 1; eventos "REBIRTH COMPLETE! ×1.5" e "NEW DUMMY UNLOCKED! IRON DUMMY"; feixe na posição do IronDummy do mapa (-85.18, 1.2, 0).
- Segundo pedido imediato ignorado pelo cooldown. Pedido com Level 1 → "Reach Level 15 to Rebirth". Pedido com argumento extra → ignorado.
- `tryRebirth` com BattleActive → false. Rebirths=4 via atributo → próximo "ARCANE DUMMY@5", requisito Level 30.
- Menu antes/depois: "×1→×1.5" / "×1.5→×2", "Unlocks IRON DUMMY!" → "Unlocks BOXING DUMMY!".
- Console sem erros de script (só os 2 sons sem permissão, pré-existentes).
- Sem score de qualidade formal (rubric system) nem revisão independente.

## Not done / next step (start here)
1. **P0 Persistência** (lihfolk-systems PlayerData) — sem isso o Rebirth se perde ao sair. O vault pede salvar logo após cada Rebirth.
2. Definir Skip/Auto do Rebirth (Robux? gamepass?).
3. Estados dos pilares de arma (§54) e Weapon config completa (§133).

## State left behind
- Studio "+1 orb leveling" em Edit, Play parado. Mudanças não publicadas.

## Learned
- `script_grep` do MCP do Studio usa padrão Luau e não aceita `|`; é case-insensitive.
