# Handoff — 2026-11-10 — O que falta segundo o Game rules.md

<!-- tldr:start -->
> [!tldr] TL;DR
> - Salvar progresso — `OrbitDataServer` com `SAVE_ENABLED = false`: Power, Level, Wins, Rebirths, armas, Auras, Pets, Index somem...
> - World 2 + portal (§96–102) — `Hub.Landmarks.WorldGate` só visual; falta World 2 (Elemental Temple), regra de desbloqueio...
> - Bosses: som/VFX no telegraph (§87), recompensa própria de boss (§88), outros ataques opcionais (§86), animação de ataque...
> - Treino/Power/Level/Orbit, Dummies por Rebirth, Rebirth completo, Battle Run 10 Stages com Pending Wins/Exit/Summary/NEW BEST...
>
> Cost: TL;DR ~170 tok · whole note ~690 tok. Read more: ## P0 — bloqueia lançar · ## P1 — sistemas das regras sem código
<!-- tldr:end -->

Conferido no código do Studio (busca nos scripts, sem Play), não só nas anotações.

## P0 — bloqueia lançar
1. **Salvar progresso** — `OrbitDataServer` com `SAVE_ENABLED = false`: Power, Level, Wins, Rebirths, armas, Auras, Pets, Index somem ao sair (§134). Seguir `lihfolk-systems` PlayerData
2. **Compras reais** — nenhum script usa `MarketplaceService`; não existe ProcessReceipt. As entregas já estão prontas em `OrbitPurchaseGrants`; faltam os Game Passes/Developer Products (IDs) e o ProcessReceipt único (§144). Depende do item 1
3. **Som** — o jogo não tem nenhum objeto Sound nem script de áudio. Faltam SFX (hit, level up, compra, telegraph de boss §87) e música; Settings Music/SFX não fazem nada. Dois IDs de som sem permissão ainda aparecem no console

## P1 — sistemas das regras sem código
4. **World 2 + portal** (§96–102) — `Hub.Landmarks.WorldGate` só visual; falta World 2 (Elemental Temple), regra de desbloqueio (Skeleton King derrotado / Lifetime Wins / Highest Stage) e o teleporte. `BossKills` existe no save mas nunca é somado (§88, §150)
5. ~~**Quests** (§92–93)~~ — FEITO 2026-11-10 (handoff quests-daily-leaderboards)
6. ~~**Daily Rewards 7 dias** (§95)~~ — FEITO 2026-11-10
7. ~~**Leaderboards** (§150)~~ — FEITO 2026-11-10 (Playtime/Power/Wins; Highest Stage/Rebirths/Boss Kills sem placa ainda)
8. **Server Boss + timer** (§89) — HUD mostra "Next BOSS --:--"; **Crystals** (§90–91) só existem no save, sem fonte nem uso
9. **Efeito dos Game Passes** — Auto Train (§148), x2 Power (§147), x2 Wins permanente (§145), VIP: só cards na Store, sem efeito no jogo (os x2 temporários do Free Gifts já funcionam)
10. **Bônus de amigos** (§149) — +5% por amigo, máx. 25%: não existe

## P2 — parcial / polimento
11. Bosses: som/VFX no telegraph (§87), recompensa própria de boss (§88), outros ataques opcionais (§86), animação de ataque própria do Skeleton King
12. Inventory/Titles e Achievements (§63, §71): botões em SOON; menus Worlds (5 SOON) e Upgrades sem lógica
13. Balanceamento: TTK/HP (§77–78), parede de Stage (§121–123), preços "proposal" — fase do dono
14. Mobile/perf (§142): `StarterGui.MainScreen` (3.733 instâncias do template Brainrot, desligado) ainda replica para todo cliente

## Já cobre as regras (não refazer)
Treino/Power/Level/Orbit, Dummies por Rebirth, Rebirth completo, Battle Run 10 Stages com Pending Wins/Exit/Summary/NEW BEST, Orbit Burst e Dash, armas e pilares §52–58, Auras, Pets/Eggs/Fuse/Index, Free Gifts de playtime (§94, com Bat Egg e x2 temporários), clique e autoclickers, Store, Skeleton King, dano por contato
