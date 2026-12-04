# Handoff 2026-11-09 auditoria-inicial

<!-- tldr:start -->
> [!tldr] TL;DR
> - Conectar ao vault e ao Studio, ler as regras (`Game rules.md`), o código e os templates, e listar o que está feito e o que...
> - Vault: `Game rules.md`, referências (Mapa/UI/Modelos), `AGENTS.md`, `ROUTER.md`, skills `lihfolk`, `lihfolk-systems`, nota de...
> - Responder as 4 perguntas abertas do PROJECT_STATE.
> - Studio "+1 orb leveling" em Edit, nada rodando, nada alterado.
>
> Cost: TL;DR ~140 tok · whole note ~1.8k tok. Read more: ## Matriz regra × implementação · ## Templates disponíveis para o que falta
<!-- tldr:end -->

## Goal of the session
Conectar ao vault e ao Studio, ler as regras (`Game rules.md`), o código e os templates, e listar o que está feito e o que falta, regra por regra.

## Método
- Vault: `Game rules.md`, referências (Mapa/UI/Modelos), `AGENTS.md`, `ROUTER.md`, skills `lihfolk`, `lihfolk-systems`, nota de handoff. O vault tem 1.300+ notas; pela regra do próprio vault ("nunca ler notas inteiras"), li roteador, skills e as notas do projeto, não as 1.300.
- Studio: li todos os scripts Orbit*, MenuController, configs, árvore de Workspace/StarterGui/ServerStorage, atributos dos dummies, e capturei a tela do Hub.
- Nada foi alterado no Studio. Nada foi testado em Play.

Legenda: ✅ feito · 🟡 parcial / diverge · ❌ falta · 🎨 só UI (sem servidor)

## Matriz regra × implementação

| § | Regra | Estado | Onde / observação |
|---|---|---|---|
| 2–4 | Power total + barra, Level, Wins pendentes | ✅ | OrbitProgression, OrbitBattleServer |
| 5 | Fórmula de Damage | 🟡 | Tem Power × Weapon × Rebirth × Aura. Faltam Pet, Orbit, TemporaryBoost, Critical em combate |
| 6–8 | Dummy sem HP, treino automático na área, vira pro dummy | ✅ | OrbitTrainingServer (AlignOrientation) |
| 9 | Pose telecinese | 🟡 | Braço direito levantado + recoil, só no treino; não há pose em batalha |
| 10–11 | Ciclo do objeto, Power por hit | 🟡 | Ciclo ok. PowerGain sem Pet, OrbitTraining, TemporaryPowerBoost |
| 12 | Critical 5% ×2, VFX, som, texto maior | 🟡 | Texto e VFX sim; som diferente não encontrado |
| 13–16 | Dummies por Rebirth, bloqueados visíveis "1 / 3 REBIRTHS" | ✅ | 9 dummies no mapa (regra lista 6) |
| 17–22 | Barra, curva, LEVEL UP, OrbitCount = Level | ✅ | Só sobe 1 Level por ganho, mesmo se o ganho cobrir vários |
| 24–25 | Contagem visual e formações | ✅ | Máx. 40 renderizados; formações futuras (Diagonal, Spiral…) ❌ |
| 26 | Idle com rotação, oscilação, sem física | ✅ | OrbitTrainingClient |
| 27–31 | Combate automático, alcance 18, multi-alvo | 🟡 | Alvo mais próximo ok; alvo manual e prioridade de Boss ❌ |
| 32 | Volleys `1+floor(L/3)` máx. 8, `Damage/√n` | 🟡 **diverge** | Código: todos os objetos, `n^0.35`. Burst ×3 |
| 33–39 | Run, Pending Wins, liquidação em coleta/Exit/morte/saída | ✅ | Rules.settle idempotente |
| 40, 109–110 | Botão EXIT no topo + confirmação | ✅ | Main.ExitBattle |
| 44–45 | Curva de Wins 2…140 | ✅ | OrbitBattleRules |
| 46, 108 | STAGE / Pending Wins / inimigos restantes | ✅ | HUD.Battle |
| 47 | Pads amarelo/roxo, ×3 "em breve" | ✅ | ×3 sem Developer Product (esperado) |
| 48, 112 | Summary | 🟡 | Aparece em Exit/morte; em Coleta só popup "+Wins" |
| 34 | Fluxo jogável 1–6 | 🟡 **diverge** | 10 Stages liberados |
| 50–51 | Current / Lifetime Wins | ✅ | Lifetime não é usado em nada ainda |
| 52–55 | Pilares físicos, estados LOCKED/AVAILABLE/OWNED/EQUIPPED, billboard | 🟡 | Pilares e prompt sim; estados e billboard dinâmicos ❌ |
| 56, 133 | Weapon define ThrowSpeed, Trail, Impact, Sound, Special | ❌ | Config só tem Name/Price/Training/Damage/Rarity |
| 57–58 | Equip troca todos os objetos; 10 armas W1 | ✅ | |
| 60 | 10 raridades | 🟡 | Usadas só Common→Mythic |
| 61–63, 143 | Auras + multiplicadores + qualidade | ✅ | Fontes além de Wins (Bosses, Crystals, Events) ❌ |
| 64–67 | Pets, slots, aditivo, Eggs, Fusion | 🎨 | Menu Pets, EggTerrace e FuseStation decorativos |
| 68–74 | Rebirth completo + feedback | ✅ | Bug: feixe pode apontar para backup em ServerStorage. Botão "Auto" sem função |
| 75–79 | Balanceamento de inimigos, TTK | 🟡 | Configurado; não verificado contra §77/§78 |
| 82–84 | Orbit Burst, nomes por arma, Dash | ✅ | |
| 85–87 | Boss ataca, 6 tipos, telegraph | 🟡 | Só Ground Slam telegrafado. Shockwave, Projectile, AoE, Dash, Summon ❌ |
| 89 | Server Boss com timer global | ❌ | Label "--:--" fixo |
| 90–91 | Crystals | ❌ | HUD já esconde até existir (correto p/ onboarding) |
| 92–93 | Quests | 🎨 | |
| 94 | Playtime rewards | 🎨 | Menu Free Gifts (Tier1–3) |
| 95 | Daily 7 dias | ❌ | Painel `Daily` existe só no GameUITemplate |
| 96–102 | Worlds 2–5, desbloqueio | 🎨 | Menu Worlds + WorldGate decorativo |
| 103–106 | Estilo studs, materiais, Hub visível do spawn | ✅ | Tamanho do mapa (3–8 s) não medido |
| 107 | HUD principal | ✅ | |
| 111, 135 | Run data no servidor | ✅ | |
| 128 | Formato de números | ✅ | |
| 129–132 | Configs data-driven | 🟡 | Existem Weapons, Auras, Rules, BattleRules. Faltam DummiesConfig (está em atributos), EnemiesConfig, WorldsConfig, PetsConfig, RebirthConfig, QuestsConfig, BossesConfig |
| 134 | Persistência | ❌ | `SAVE_ENABLED = false` |
| 136–139 | Autoridade do servidor | ✅ | Cliente não envia dano. Remotes com debounce simples (sem Net/RateLimit) |
| 140–142 | Pool, LOD, mobile | 🟡 | Lâminas criadas/destruídas sem pool |
| 144–147 | Monetização, x2 Wins, x2 Power | ❌ | Sem MarketplaceService. Botão "DoubleXP" contradiz §146 |
| 148 | Auto Train | ✅ | Treino já é automático |
| 149 | Bônus de amigos | ❌ | |
| 150 | Leaderboards | 🎨 | Modelo no Hub (392 instâncias), sem script |
| 117–120 | Primeiro minuto / FTUE | ❌ | Sem tutorial |

## Templates disponíveis para o que falta
| Falta | Usar |
|---|---|
| Persistência | `skills/lihfolk-systems` → PlayerData (substitui OrbitDataServer) |
| Pets / Eggs / odds | lihfolk-systems EggHatch + Inventory + Policy; modelos `Templates/Studs Eggs - Uqel` (75 eggs) |
| Quests / Daily | lihfolk-systems Quests + DailyRewards; UI `GameUITemplate.Main.Daily` + `GameUI.Main.Quests` |
| Leaderboards | lihfolk-systems Leaderboard; modelo `Hub.Landmarks.Leaderboards` |
| Loja Robux / boosts / Starter Pack | lihfolk-systems Receipts + Shop; UI `GameUITemplate.Main.Shop`, `StarterPack`, `Pass` |
| Tutorial | skill `lihfolk-tutorial` |
| VFX/SFX por arma, boss attacks | `Templates/100+ Combat VFX Pack`, `Alot vfx`; skills `lihfolk-vfx`, `lihfolk-sfx` |

## Not done / next step (start here)
1. Responder as 4 perguntas abertas do PROJECT_STATE.
2. **P0 Persistência:** instalar PlayerData do lihfolk-systems, migrar os campos de OrbitDataServer, bloquear compras até `DataReady`, rodar os testes do skill em Studio.
3. Corrigir o bug do feixe de Rebirth (filtrar dummies fora do Workspace).
4. Criar RebirthConfig + DummiesConfig e tirar os números duplicados.
5. Estados dos pilares de arma (§54) + Weapon config completa (§133).
6. Pets + Eggs (entram na fórmula de Power/Damage), depois Quests, Daily, Leaderboards, tutorial.
7. Server Boss, mais ataques de Boss, Worlds 2–5, monetização (Receipts) por último.

## State left behind
- Studio "+1 orb leveling" em Edit, nada rodando, nada alterado.

## Evidence
- Sem score de qualidade (nenhum sistema novo construído). Nenhum Play test executado.
