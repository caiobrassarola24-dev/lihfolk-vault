# Handoff 2026-11-11 — inimigos Soldier e Captain

<!-- tldr:start -->
> [!tldr] TL;DR
> - Prefabs em `ReplicatedStorage.OrbitTraining.BossModels`: `Soldier` e `Captain` (sem AnimationController/AnimSaves, partes...
> - Stage 1: 4 Soldier + 1 Captain com títulos/HP certos.
> - `ServerStorage._Backup_2026-11-11_SoldierCaptain` (OrbitBattleRules, OrbitBattleServer, OrbitBossClient, OrbitEnemyClient...
> - Persistência, compras Robux, som, World 2/portal, Server Boss/Crystals, efeitos de gamepass, bônus de amigo, polimento.
>
> Cost: TL;DR ~150 tok · whole note ~850 tok. Read more: ## Feito · ## Atualização — Captain mini boss (pedido do dono, mesmo dia)
<!-- tldr:end -->

Pedido do dono: trocar os inimigos pelos modelos `captain` e `soldier` importados, com animações básicas de andar e atacar com a espada (template de VFX/animações de combate se precisar).

## Feito
- Prefabs em `ReplicatedStorage.OrbitTraining.BossModels`: `Soldier` e `Captain` (sem AnimationController/AnimSaves, partes ancoradas sem colisão, pivô nos pés, frente = LookVector, EnemyDisplay + Telegraph copiados do BattleSkeleton). Rigs originais movidos para `ServerStorage.soldier` / `ServerStorage.Captain`.
- Andar: KeyframeSequences do Animation Editor do dono copiadas para `EnemyClips.SoldierWalk` (1 s) e `EnemyClips.CaptainWalk` (1,1 s), tocadas por Bone.Transform no cliente.
- Ataques: poses em código (`SWORD_POSES` no `OrbitBossClient`): SwingWindup/SwingStrike (golpe) e SlamCharge/SlamImpact (Slam). Rastro `SlashTrail` (TrailTemplate do 100+ Combat VFX Pack) no `Sword_Body`, ligado só no golpe (branco-azul Soldier, laranja Captain).
- Servidor (`OrbitBattleServer`): comum → Soldier ×1, Elite → Captain ×1,2, Slam → Captain ×1,7 (config.Visual sobrescreve). Altura de mira/contato acompanham a escala. Empurrão de separação entre mobs (não mexe em quem está atacando).
- `OrbitBattleRules`: nomes trocados (Skeleton→Soldier, Elite Skeleton→Captain, Bone Warden→Warden Captain etc.).

## Testado em Play
- Stage 1: 4 Soldier + 1 Captain com títulos/HP certos.
- Stage 2: Guard/Guard Captain/Scout andam até o jogador e atacam com a espada; rastro aparece no golpe.
- Stage 5: Warden Captain ×1,7 com barra roxa, Slam com espada acima da cabeça e disco no chão.
- Sem erros de script (só avisos de DataStore do Studio).

## Backup
`ServerStorage._Backup_2026-11-11_SoldierCaptain` (OrbitBattleRules, OrbitBattleServer, OrbitBossClient, OrbitEnemyClient antes da mudança).

## Não salvo/publicado. Pendências gerais
Persistência, compras Robux, som, World 2/portal, Server Boss/Crystals, efeitos de gamepass, bônus de amigo, polimento.

## Atualização — Captain mini boss (pedido do dono, mesmo dia)
"o captain tem que ser maior que os soldados normais... ele é o mini boss, e deve ter um ataque diferente e dar bem mais dano que os pequenos baseado no nivel do jogador"
- Bug achado: `model:ScaleTo(VisualScale)` é absoluto e o prefab já tinha escala 1,74, então o Captain "×1,2" ficava MENOR que o Soldier. Agora `ScaleTo(model:GetScale() * VisualScale)`.
- `OrbitBattleRules.Captain`: Scale 1,75 (Elite) / BossScale 2,15 (Warden), ReachScale 0,6, DamageMultiplier 2 + PerLevel 1,5 × Level (máx. 40% da MaxHealth), Spin {Radius 7,5 / 9, Windup 1 s, Duration 0,55, Cooldown 6, FirstDelay 2,5, ×1,5, máx. 55%}, Slam +2/Level (máx. 60%).
- `OrbitBattleServer`: `isCaptain`, `reachOf`, `hitDamage(enemy, humanoid, kind)`; Spin com `SpinStarted/SpinImpact`; checagem vertical agora a partir dos pés do inimigo (o ponto de mira alto do Captain grande impedia o golpe); contato também usa `hitDamage`.
- `OrbitBossClient`: poses `SpinWindup/SpinOut` (previstas em Studio), o modelo gira 2 voltas (`spinAngle`), círculo vermelho do Spin, rastro ligado no giro, barra de mini boss (`MiniBoss`).
- Play com Level 20: golpe do Captain 52, Spin 78, Slam do Warden 66 (com vida 100 o teto vira 40 / 55 / 60). Sem erros.
- Backup: `ServerStorage._Backup_2026-11-11_CaptainMiniBoss`.
