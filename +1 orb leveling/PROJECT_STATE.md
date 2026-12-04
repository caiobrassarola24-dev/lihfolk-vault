# Project state — +1 Orbit (atualizado 2026-11-27 por Claude: abertura de ovo igual ao vídeo + offline; VFX das skills com o pack Best Quality Slash + trailer F6 v2; antes 2026-11-26 noite: loading, evolve por clique, tutorial, portal, hit feel; antes: conferência do place salvo; antes 2026-11-23: trailer 30 s v3 (F8), admin panel, timers de boss/eventos, check-up)
<!-- tldr:start -->
> [!tldr] TL;DR
> - Dono: "os mobs estão nascendo muito perto do jogador, afaste um pouco e aumente levemente a velocidade deles".
> - Dono: "aumente levemente a área do goblin king, temos que quase encostar nele" + vídeo de referência (inimigos mortos voam...
> - Group Rewards: VERIFY & CLAIM agora abre o popup do Roblox para entrar no grupo (`GroupService:PromptJoinAsync(570130698)`)...
> - Dono: "em telas menores está pegando a tela toda ... não quero nada de GUI no tutorial, somente textos e setas o mais breve...
>
> Cost: TL;DR ~170 tok · whole note ~54.5k tok. Read more: ## Ajustes do dono (2026-11-26 — NÃO SALVO, Ctrl+S) — testado em Play via MCP · ## Works (lido no código em 2026-11-09 — NÃO testado em Play)
<!-- tldr:end -->


> Formato: vault `16 MCP and Agents/Agent Handoff Notes - Project State and Resume Templates`.
> Fonte de verdade do design: [[Game rules]]. Detalhe regra-a-regra: `handoffs/2026-11-09-auditoria-inicial.md`.

## Boss final do World 1: Arcane Tyrant (2026-12-03 — NÃO SALVO, Ctrl+S) — testado em Play
- Novo boss da fase 18 (W1) no lugar do Umbra Lich, feito com a skill lihfolk-stud-voxel (box rig). Fonte: `assets/bosses/arcane_tyrant/arcane_tyrant.py`, saída em `out/ArcaneTyrant/` (sheet, loop.gif, Data/Clips luau, `ArcaneTyrant_parts.luau`). Mago tirano índigo com coroa/chapéu, capa carmesim, cajado com cristal ciano (mão direita) e orbe (mão esquerda).
- Studio: `ReplicatedStorage.OrbitTraining.MiniBossModels.ArcaneTyrant` (149 Parts, Neon nos cristais, 2 PointLights).
- `OrbitBattleRules`: S[18] original (Umbra Lich) continua como fonte dos W2/W3; depois de `Rules.Worlds` o S[18] do W1 vira **só o boss, sem mini inimigos**: Arcane Tyrant HP 35,64e15 (= HP antigo do boss + dos adds; ×2 do World1HPMult = 71,3Qa no jogo), mesmas Wins (850K) e regras.
- Ataques especiais (só ele, `Finale` na config): Starfall (6 orbes, 9 enfurecido, círculos de aviso no chão), Arcane Blink (some, reaparece atrás do jogador e explode), Enrage abaixo de 50% HP (chamas + "THE TYRANT IS ENRAGED!", ataques mais rápidos). Dano limitado a 50% da vida máx. por golpe. Servidor: `updateFinale`/`finaleDamage`/`clampToArena` em `OrbitBattleServer`; poses em `OrbitMobClient` (StarCharge/StarCast/Blink*); VFX em `StarterPlayerScripts.OrbitFinalBossFX` (novo).
- Testado: nasce sozinho, anda, anima, especiais revezam, Blink teleporta o modelo junto, enrage dispara, morre → "You beat World 1!". Console limpo.
- Backup: `ServerStorage._Backup_2026-12-03_W1FinalBoss`. `balance_sim.py` NÃO atualizado (boss único em vez de boss + adds).

## Todas as auras compráveis com Robux + menu de Auras (2026-12-03 — NÃO SALVO, Ctrl+S) — testado em Play
- Dono: "arrume a UI de aura, deixe todas as auras compraveis por robux". Substitui a regra de 2026-11-19 (Robux só até Sun God).
- `Auras` agora lê preço e produto de `Products.Dev.Aura<Id>` (campos `Robux` + `ProductKey`). Todas as 24 auras pagas têm Robux; as exclusivas continuam também pelo caminho grátis (Daily dia 5, Boss Shop).
- 6 produtos novos em `Products` com **Id 0** (aparecem, mas o clique responde COMING SOON): Blue Storm 25, Gold Volt 49, Static Surge 79, Daily Star 129, Leviathan Tide 1299, Drowned Crown 1899. **Falta criar no Roblox** (Open Cloud POST `/developer-products/v2/universes/10775223439/developer-products`, ícones em `Icons/Auras_Kawaii`) e colar os Ids.
- Menu: botão de Wins (troféu, verde quando dá para pagar) + botão de Robux (dourado) em cada aura; exclusivas mostram "Daily Day 5 or Robux" / "Boss Shop or Robux"; cores próprias para Leviathan Tide e Drowned Crown; janela 491 → 565 de altura (cabe ~3,5 cards sem cobrir a barra do World Boss).
- `OrbitAuraServer`: ação "Robux" abre `aura.ProductKey`; se já tiver, só equipa. Testado: Robux em Blue → COMING SOON; compra por Wins (Angelic) funciona.
- Backup: `ServerStorage._Backup_2026-12-03_AuraRobux`.
- **2ª rodada (dono: "é pra ter 2 botões, um em cima de buy com o preço em wins e um embaixo que é pra comprar com robux direto, balanceie o preço")**: toda aura não comprada mostra 2 botões empilhados: em cima "Buy <Wins>" (troféu pequeno, verde se dá para pagar; nas exclusivas "Day 5" / "Boss Shop" cinza), embaixo Robux. A nota de texto das exclusivas saiu.
- Escada de Robux nova (`Products.Dev.Aura*`, ~14 × Power^0,94, preços terminados em 9): Blue Storm 19, Gold Volt 25, Static Surge 35, Angelic 45, Blue Flame 55, Sandstorm 69, Pharaoh 89, Sun God 119, Sakura Storm 149, Spirit Flame 189, Haunted Souls 239, Reaper's Harvest 289, Blizzard 349, Aurora Borealis 429, Lunar Shield 529, Abyss 649, Magma 799, Timebreaker 999, Celestial Dawn 1199, Blood Moon 1499; Daily Star 59, Leviathan Tide 449, Drowned Crown 849; Glitch Lord fica 559.
- **Lado Roblox feito (2026-12-03, Open Cloud, aprovado pelo dono)**: os 16 produtos de aura existentes receberam o preço novo, `isForSale = true` (Sakura Storm → Blood Moon estavam fora de venda), descrição "<Aura>: xN Strength, forever." e o ícone kawaii da aura (`Icons/Auras_Kawaii`; o PATCH só aceita multipart, então sempre vai com imagem). Criados 6 novos: Blue Storm 3739256482, Gold Volt 3739256613, Static Surge 3739256637, Daily Star 3739256651, Leviathan Tide 3739256660, Drowned Crown 3739256667 (Ids já em `Products`). Conferido com GET: as 24 auras à venda e com o mesmo preço do config. Glitch Lord não mudou.
- x2 Strength no Roblox (dono 2026-12-03: "isso, 4 9 e 19 em ordem"): `#1` 9 → 4, `#2` 29 → 9, `#3` 27 → 19 (mesmo ícone, Strength1/2/3.png). Agora bate com `Products` (StrengthBoost.Prices).

## Validação dos bosses novos dos World 2 e 3 (2026-12-03) — testado em Play, nada a corrigir
- Bosses BlockRig (`MiniBossModels`, clips em `BossClips`, animados por `stepBlockRig` no `OrbitMobClient`): W2 fases 9/12/15/18 = Sand Golem King, Mummy Lord, Anubis Warlord, The Pharaoh; W3 = King Crab, Ghost Captain, Shark Lord, The Sea King (`OrbitBattleRules` Bosses).
- Para cada um (`OrbitDevBattle "W:S"`): nasce com barra de boss; anda e persegue (4–30 studs em 12 s); usa swing, slam e spin; modelo do cliente em `LocalMobVisuals` com 129–181 Parts, membros animando (3,9–23 studs de movimento relativo) e preso à raiz (≤ 2,7 studs); morre por cliques e o modelo some. Matar o Pharaoh liga `World3Unlocked`. Console sem erros do jogo.
- Visual conferido lado a lado no Edit (cópias temporárias apagadas): todos inteiros e de frente.


## Mobs nascem mais longe e andam um pouco mais rápido (2026-11-28 — NÃO SALVO, Ctrl+S) — testado em Play
- Dono: "os mobs estão nascendo muito perto do jogador, afaste um pouco e aumente levemente a velocidade deles".
- `OrbitBattleServer.spawnStage`: cada ponto de `EnemySpawns` é empurrado `SPAWN_PUSH = 10` studs para o fundo da arena (direção PlayerEntry → centro do chão), sem passar a 4 studs da borda. Fase 1: inimigo mais próximo da entrada 25,4 → 34,4 studs.
- `OrbitBattleRules.EnemySpeedScale` 1,6 → 1,8 (+12,5%). Goblin Brute (Speed 8): ~12,8 → 14,6 studs/s medido.

## Morte dos inimigos com knockback + área do Orc King (2026-11-28 — NÃO SALVO, Ctrl+S) — testado em Play
- Dono: "aumente levemente a área do goblin king, temos que quase encostar nele" + vídeo de referência (inimigos mortos voam para trás de forma fluida, caem no chão e apagam devagar).
- O "goblin king" de treino é o `TrainingYard.CelestialDummy` (DISPLAY "ORC KING"; o Goblin King de verdade é um inimigo da fase 3). `TrainingZone` 20×7×7,9 → 22×7×10,5, crescendo só para o lado da entrada (a borda junto do boneco não mudou).
- Novo ModuleScript `ReplicatedStorage.OrbitTraining.EnemyDeathFX`: clarão branco → arremessado para trás (longe do jogador) e para cima com um mortal para trás num arco balístico → cai de costas no chão (raycast no ponto de queda, ajuste fino da pose deitada) com quique, arrasto e poeira → fica 0,45 s → some em 0,9 s. Inimigos grandes voam menos (escala pela altura).
- `OrbitBattleServer`: numa morte de verdade marca `Killed = true` e remove o inimigo 0,12 s depois (já fora da luta: HP 0, ancorado, sem colisão) para o atributo chegar ao cliente; limpezas de fase continuam sem a animação. `OrbitEnemyClient`, `OrbitMobClient` e `OrbitBossClient` entregam o modelo para o `EnemyDeathFX` quando `Killed`.
- Conferido: trajetória medida (sobe ~7, voa ~19 studs, deita em 0,8 s, some até 2,4 s), corpo deitado encosta no chão (folga 0–0,1), cliente recebe `Killed=true` (3 de 3 goblins animados). Não conferido: uma Battle Run inteira jogada à mão (no teste a run terminava sozinha) e bosses grandes.
- **Correção (dono: "caem duros no chão, depois voltam a ficar no ar na mesma posição estática"):** os modelos dos mobs têm um disco invisível de 8,5 studs (`Telegraph`, aviso de ataque) que entrava na medida do corpo; a altura e o ajuste ao chão saíam errados e, depois de cair, o corpo era levantado de volta e ficava parado no ar. Agora só partes visíveis contam. Movimento refeito num relógio contínuo: arco mais alto e solto (G 58), mortal que desacelera até a pose deitada, quique + arrasto que perdem velocidade, balanço amortecido de costas, afunda um pouco enquanto some. **Braços, pernas e cabeça** dos mobs (juntas de `MobStyles.Joints`, `opts.rig` vindo do `OrbitMobClient`) abrem no golpe, se agitam no ar e caem abertos; o ponto mais baixo visível nunca atravessa o chão. Medido em Play com goblins mortos pelas armas: sobe ~5 studs, deita em 0,8 s, fica no chão (sem voltar a subir).
- Dono: "quando encostarem no chão já é pra terem sumido" (substitui o item abaixo): some durante a 2ª metade do voo e desaparece no toque, com poeira no ponto de queda. Medido: some a partir de 0,45 s, 5% visível ao tocar o chão, fim em ~0,9 s.
- (anterior) Dono: "eles têm que sumir mais rápido". Fim encurtado: arrasto 0,32 s + 0,05 s parado + some em 0,4 s → ~1,5 s no total. Validado por vídeo (gravação do Studio a 10 fps, 3 goblins de teste no hub marcados como mortos): clarão → voa para trás girando com braços e pernas soltos → cai deitado → some.

## Grupo, X2 Strength, hover e Pets (2026-11-28 — NÃO SALVO, Ctrl+S) — testado em Play
- **Group Rewards:** VERIFY & CLAIM agora abre o popup do Roblox para entrar no grupo (`GroupService:PromptJoinAsync(570130698)`) quando o jogador ainda não é membro (`IsInGroupAsync`, fallback `IsInGroup`); depois o servidor confere e paga como antes. Não testado com conta fora do grupo (a do dono já é membro e já resgatou).
- **X2 Strength:** só 2 níveis — x2 por 9 e x4 por 29 Robux (`StrengthBoost.MaxLevel = 2`, `Prices = {9, 29}`, multiplicador = 2^nível). Antes o módulo dava +25%/nível até x3,5 mas o cartão mostrava até X1024. Saves antigos acima do nível 2 viram x4 (MAX). `Products.Dev.Strength1/2` com Robux 9/29 (3–10 ficam só para recibos pendentes). **Pendente do dono:** mudar o preço real dos produtos 3732469667 (→ 9) e 3732469676 (→ 29) no Creator Dashboard.
- **Hover bugado do X2:** `OrbitStrengthBoostClient` escrevia no mesmo UIScale (SizeScale) que o `OrbitButtonFX` usa para o hover; tirado o "respirar" do cartão (a espada continua balançando).
- **Pets:** o botão SELECT só aparece quando nenhum pet está aberto (antes ficava por cima de EQUIP/DELETE do painel da direita).

## Tutorial só com texto e setas (2026-11-28 — NÃO SALVO, Ctrl+S) — testado em Play
- Dono: "em telas menores está pegando a tela toda ... não quero nada de GUI no tutorial, somente textos e setas o mais breve possíveis, deixe só o texto e o 0/10".
- `OrbitTutorialClient`: os cartões Intro / Objective / BlockedNotice perdem fundo, borda e decoração (`textOnly`); a barra de progresso some e fica só o número "0 / 10"; a 2ª linha (dica) fica oculta; o escurecimento de tela (Spotlight) foi desligado — a seta que pula ao lado do botão e as setas no chão continuam.
- 1º passo numa linha: "TAP / CLICK / PRESS RT TO GET 10 POWER" + contador embaixo. Alturas menores (objetivo 26–46 px, intro 46–84 px) e sempre abaixo da barra do Roblox (`GuiService.TopbarInset`).
- Conferido em Play no PC (passos Click e Stage, só no cliente). Celular: pelas contas cabe numa linha; não conferido em aparelho.

## Auras em progressão (cada uma melhor que a anterior) + som no carregamento (2026-11-27 — NÃO SALVO, Ctrl+S) — testado em Play
- Pedido do dono: Blue Storm simples ok, Gold Volt tem que ser melhor, Static Surge ok, Angelic excelente, Blue Flame parecia inferior; "a cada aura que passe ela fique superior a última em vfx e estilo".
- **Causa da Blue Flame (e de várias auras caras) parecer pior:** o governador do `OrbitAurasClient` mantinha só os 18 emissores mais fortes; auras de corpo inteiro (4 emissores × 16 partes = 64+) perdiam a maior parte do corpo. Agora todos ficam ligados (até 140 para o próprio jogador, 24 para os outros) e a aura inteira divide um orçamento de 900 partículas/s (260 para os outros), escalando as taxas juntas.
- Novo ModuleScript `ReplicatedStorage.OrbitTraining.AuraBoost`: cada aura mantém o kit-base (identidade/nome/ícone) e ganha camadas de poder na sua cor, uma nova por posição em `Auras.Order`, crescendo com o nível: L2 halo + brilhos · L3 anel no chão · L4 partículas subindo · L5 chama de energia no corpo (Blue Flame passa a Angelic) · L6 rastros · L7 onda no chão · L8 brasas · L9 orbes girando (+1 a cada 3) · L10 círculo rúnico · L11 pilar de luz · L12 névoa escura de contraste · L13 raios + redemoinho · L14 auréola · L16 asas de luz · L18 raios de sol · L20 coroa de estrelas. Paleta por aura no módulo (`M.Palette`). Exclusivas/boss (Glitch Lord, Daily Star, Ignis, Umbra) ficam fora da escada.
- `OrbitAurasClient.attach` chama `AuraBoost.build` e registra as camadas (qualidade, Reduce VFX, limpeza e levitação das Evolutions); orbes giram no RenderStepped (`AuraBoost.step`).
- Conferido por vitrine em Play (cópias do personagem em fila, grupos de 5): progressão crescente do 1 ao 20; brilho reduzido para não estourar em branco; Trails removidos (a textura renderiza preta); Blizzard/Aurora/Lunar com cores mais saturadas. Equipar Magma no personagem: 19 peças de reforço + kit, removidas ao trocar. Console sem erros.
- Não conferido: celular com muitas auras na tela (o orçamento por aura foi pensado para isso), auras de outros jogadores de perto.
- Som de clique no carregamento: era o `OrbitSFXClient` tocando clique no botão invisível de bloqueio; agora ele tem `NoSFX`/`NoHoverFX`.

## Ícones da HUD no formato do "stud ui pack" + skill rei-ultra-ui (2026-11-27 — NÃO SALVO, Ctrl+S) — testado em Play
- Pedido do dono: instalar a skill `rei-ultra-ui` no vault e usar junto com a nossa em todas as UIs; deixar todos os ícones da tela no padrão do `stud ui pack (1).rbxm` (imagem de referência: tiles Store/Backpack/Teleport/Rebirth/Upgrades/Rewards).
- Skill instalada em `LihFolk Vault V2/skills/rei-ultra-ui` (pasta do plugin no vault). Só a cópia do vault; o plugin instalado vem do GitHub, então ela só carrega automaticamente depois de publicada no repositório do vault.
- O .rbxm não abre por script (LoadLocalAsset exige RobloxScript); foi lido por um leitor próprio do formato binário. O pack é uma `GameUI` completa; o tile da referência = TextButton branco + UIGradient 90° (2 cores) + UICorner + OuterStroke escuro + InnerStroke branco 50% (Inner) + "Texture" (Effect: faixas de vidro com UIGradient 21°, Studs `113575816791250` tile 0,5 a 60%, raios `136903211291979` girando só no Store) + Icon 0,9 + texto GothamSSm Heavy escuro com cópia branca por cima.
- Aplicado no lugar (mesmos botões, nomes que os scripts usam preservados: `Caption`, `Container`, `Icon`, `Cooldown`, `KeyHint`, selos): Left 8 tiles 80 px em 2 colunas com 14 px de espaço (Store amarelo com raios, Upgrades verde com o ícone de upgrade do pack `87899367172514`, Quests laranja, Inventory azul, Rebirth vermelho, Pets roxo, Auras rosa, Evolutions violeta); Abilities: Dash 78 px azul, Ability 100 px vermelho; ADMIN (ServerStorage.OrbitAdminButton) como tile vermelho.
- **Ícones do topo (Utility) ficam só ícones, sem botão** (dono): o Utility original foi restaurado do backup.
- 2ª rodada: Power Packs no formato "+100K" do pack (verde-amarelo, lábio verde escuro, raios, ícone à esquerda, preço embaixo com texto em gradiente); X2 Strength no formato "X2 Speed" (azul, raios, "X2" ciano); Auto Clickers com as camadas do pack (cores continuam vindo do OrbitClickClient).
- Novo LocalScript `GameUI.StudTileFX`: copia `Text` (e a cor, quando um script muda) do rótulo para o `InnerText` branco (cooldown "2.5s", "LOCKED" vermelho) e gira os raios.
- Mantidos: Starter Pack (já no formato da referência), moedas.
- 3ª rodada (dono): X2 Strength no modelo **"X2 Wins"** do pack (cartão amarelo→laranja, raios, ícone desbotado à direita, "X2" amarelo). Barra do World Boss (VOTE / WORLD BOSS IN / BOSS SHOP / IGNIS-UMBRA / pílula de dano) no estilo do pack, aplicado no `OrbitWorldBossClient` logo após montar a barra (a lógica de estado continua trocando cores e textos). Ícones de efeito da esquerda inferior no estilo dos boosts do pack (ícone grande + "X3.75" em gradiente; timer só nos temporários) — `OrbitEffectsClient.setText` escreve só o multiplicador. Título "OP Auto Clicker" estava preto: a cópia branca tinha nascido oculta (corrigido).
- Novo ModuleScript `ReplicatedStorage.OrbitTraining.StudPackSkin` (`text` = texto em relevo com cópia branca, `bind`, `surface` = camadas do pack). `StudTileFX` usa ele e também liga labels/raios criados em tempo de execução.
- 4ª rodada: tiles laterais 70 px (10 px de espaço); ícone de **Auras** trocado pelo adesivo de aura do pack (`75478230197254`, catálogo da rei-ultra-ui) para não repetir o do Evolutions; contadores (BottomLeft) ancorados na borda de baixo logo acima dos efeitos (linha de cristais em cima); efeitos com slot 62 px sem sobrepor.
- Checagem de telas (prévia: cópia da HUD real num quadro do tamanho do aparelho + fórmula do MenuController; não é aparelho real): iPhone 844x390, Android 800x360, iPad 1024x768 sem sobreposição e Dash/Ability acima do botão de pular; console 720p encostava nas bordas → em console (`IsTenFootInterface`) a HUD fica em 92% da tela (área segura de TV).
- 5ª rodada: contadores de Rebirths/Wins maiores (ícone 62 px, linhas de 70 px) logo abaixo dos tiles da esquerda (MenuController: `.155 + (Left.Size.Y*1.08 + 14)*scale`). Ícones de efeito como a referência: brilho na cor do boost atrás, "x2" pequeno no canto superior direito, tempo sobre a borda de baixo; **permanentes mostram só "∞"**.
- **Carregamento sem input** (dono): `OrbitLoadingScreen` põe o atributo `OrbitLoading` no jogador, um botão invisível em tela cheia (Modal) abaixo do SKIP engole cliques/toques e `ProximityPromptService.MaxPromptsVisible = 0` (mantido em 0 contra a replicação do servidor); `OrbitClickClient` e `OrbitAbilitiesClient` ignoram teclas com o atributo. Tudo volta quando a tela some; failsafe libera em 60 s. Testado em Play.
- Starter Pack "sumido": é o `StudsV2Client` escondendo porque a conta de teste já comprou (`BoughtStarterPack = true`); para quem não comprou continua aparecendo.
- Não conferido: tela de celular, gamepad.
- Backup: `ServerStorage._Backup_2026-11-27_HUDStudTiles` (HUD inteira).

## Especiais (E) do World 1 — 3ª rodada: armas 4 a 13 mais longas e com mais golpes (2026-11-27 — NÃO SALVO, Ctrl+S) — testado em Play
- Pedido do dono: "melhoramos as 3 primeiras, agora preciso melhorar o resto das armas para ficar com uma animação incrível e levemente mais demorada".
- `OrbitW1Specials`: Heavy Knife → Flame Scythe reescritas (helpers novos: `flight` = trajetória por segmentos no relógio, `beat` = pacote padrão de impacto, `fireball`, `spike`). `Specials.Hits`, `SFX_TIMELINE` e `SpecialPoses` acompanham os novos tempos. Último dano sempre antes do cooldown de 3 s.
- Hits novos: HeavyKnife {0.42, 0.7, 1.1} · SmallAxe {0.4, 0.68, 1.1} · Kunai {0.3, 0.55, 0.75, 0.95, 1.35} · CurvedSaber {0.4, 0.75, 1.2} · FlameOrb {0.45, 0.75, 1.5} · EnergyBlade {0.4, 0.62, 1.3} · VoidOrb {0.7, 1.0, 1.3, 1.6, 2.1} · EclipseChakram {0.5, 0.72, 0.94, 1.16, 1.38, 1.95} · ShadowClaw {0.3, 0.45, 0.6, 0.95, 1.4} · FlameScythe {0.55, 0.95, 1.3, 1.75}.
- Coreografia: Heavy Knife (cutelo gigante corta 2x como pêndulo, sobe, gira e crava; lajes de pedra erguem) · Small Axe (arremesso corta, machado fica girando no alto, coroa de gelo + bloco de gelo prendem o alvo, machado cai e estilhaça) · Kunai (leque de 5 kunais, 3 ondas de chuva com raios, selo forja kunai gigante que cai num raio grosso) · Curved Saber (2 varridas = 2 ondas de lua em X, lua cheia atrás do alvo, sabre sobe e corta vertical) · Flame Orb (orbe cospe 2 bolas de fogo, sobe para o portal e volta como meteoro) · Energy Blade (2 espadas de luz prendem o alvo, lâmina gigante cai; espadas explodem) · Void Orb (4 pulsos, "respiração presa" com anel branco fechando, implosão e 2 ondas) · Eclipse Chakram (5 cortes, raios dourados girando no sol negro, coluna + 3 anéis) · Shadow Claw (3 garradas, espinhos de sombra empalam, 2 garras gigantes fecham como pinça) · Flame Scythe (anel de fogo, foice arremessada atravessa o alvo, pilares até o alvo, mergulho + tornado de fogo).
- QA: as 10 rodadas 2x em Play via `PreviewWeaponSpecial`, console sem erros, nenhum objeto sobrando em `LocalSpecials`. Capturas congeladas conferidas (dica: além de `OrbitFXFreeze`, pôr `TimeScale = 0` nos ParticleEmitters para congelar partículas). Ajustes após as capturas: cutelo maior, lua do Curved Saber menos estourada e mais baixa, lâmina do Energy Blade mais baixa (cortava no topo da tela).
- Não conferido: Battle Run real com inimigos colados (só preview no hub), e o som por ouvido.
- Backup antes desta rodada: `ServerStorage._Backup_2026-11-27_W1SpecialsV3` (OrbitW1Specials, Specials, SpecialPoses).

## Especiais (E) do World 1 refeitos com o vfxmith (2026-11-27 — NÃO SALVO, Ctrl+S) — testado em Play (sem erros)
- Pedido do dono: "refaça as animações vfx das armas do primeiro mundo ... muito bem trabalhados para causar impacto".
- Novo módulo `ReplicatedStorage.OrbitTraining.OrbitW1Specials` (13 armas). Um relógio único por cast (`timeline`): partes, sprites, fantasmas e poses saem dele; `workspace:SetAttribute("OrbitFXFreeze", true)` congela o momento exato (QA no Studio; o `SlashPackFX.animate` também respeita).
- Regras do vfxmith (taste.md): tamanho em alturas de personagem, clarão de 1-3 quadros → corpo colorido → cauda de outro tipo (fumaça em volume, brasas, marca no chão, arma cravada), camada escura (ink) junto do brilho, uma luz curta por golpe, branco só no centro.
- Por arma: Rusty (3 facas em leque + X + facas cravadas no chão) · Karambit (2 lâminas em curva, espiral no alvo, X final, redemoinho) · Twin Dagger (cruzam em X, depois "mordida" de 2 crescentes verticais + veneno) · Heavy Knife (círculo de aviso, cutelo gigante dá cambalhota e crava, chão rachado, pedras/voxels, cutelo estilhaça) · Small Axe (machado em arco com rastro de gelo, coroa de espinhos de gelo que estilhaça) · Kunai (kunais sobem a um selo voxel no céu, caem em pares com raios, raio grosso final) · Curved Saber (céu violeta, varrida gigante 230°, onda de lua que risca o chão, crescente vertical) · Flame Orb (círculo de runas voxel + portal de fogo, meteoro com rastro de fogo/fumaça, bola de fogo, cratera, lava, coluna de fumaça) · Energy Blade (selo dourado, espada de luz 20 studs carregando raios, crava, pilar de luz) · Void Orb (buraco negro com anel de acreção em voxels, puxa rastros e pedras, 3 pulsos, implode e explode) · Eclipse Chakram (chakram orbita cortando 4x, sol negro com coroa dourada, coluna dourada) · Shadow Claw (3 rasgos triplos, garra gigante sobe do chão e rasga, explosão de tinta) · Flame Scythe (foice gira com anel de fogo, sobe, pilares de fogo marcham até o alvo, crescente de fogo).
- Selos/runas = **círculos de cubos neon girando** (estilo voxel). As texturas `CRYSTAL_RUNE` e `HOLY_RAYS` quase não aparecem de dia → trocadas por `SHOCK_DISC`/`RING_THIN`/`SPIKE_BURST`.
- Fogo toon (`FIRE_TOON`/`FLAME_TONGUE`) é para blending normal: LightEmission 0,12 e cor saturada (com LE alto vira borrão branco/bege).
- **Pose do personagem por arma:** novo `OrbitTraining.SpecialPoses` (poses + trilhas no mesmo tempo dos golpes). `OrbitCasterAnim` lê `weapon` do evento "Special" e usa a trilha no lugar do CHANNEL→THRUST genérico. No Studio a prévia usa o atributo `SpecialPosePreview`.
- `OrbitSpecialsClient`: carrega `OrbitW1Specials` depois do VFXmithWorld1 (sobrescreve as 13) e pula o `SlashPack.enhance` genérico para elas (elas desenham os próprios cortes do pack + crescente em flipbook). World 2, Premium e Default seguem iguais. `Specials.Hits` (dano no servidor) não mudou.
- QA: Studio → Play → no cliente `player:SetAttribute("PreviewWeaponSpecial", "<Arma>")`.
- Backup: `ServerStorage._Backup_2026-11-27_W1SpecialsV2` (VFXmithWorld1, Specials, SlashPackFX, VFXmithKit, OrbitSpecialsClient, OrbitCasterAnim). Para voltar: apagar `OrbitW1Specials` (o cliente cai no VFXmithWorld1).
- Testado também numa Battle Run real (Stages 2 e 3, via `OrbitDevBattle`): 12 armas disparadas pelo `OrbitAbility` "Burst" do servidor (Rusty Knife só no hub), cada uma com 8 alvos, sem erros no console. Nos stages os inimigos colam no jogador, então os efeitos caem bem perto da câmera. Ajuste feito: anel de acreção do Void Orb com mais cubos e maiores.
- Não conferido: as poses congeladas em captura (o relógio da animação não congela; checado pelo Transform dos ombros).
- **2ª rodada (dono: "as primeiras armas ... muito simples e rápido"):** Rusty, Karambit e Twin Dagger ficaram mais longos, com mais golpes. `Specials.Hits` mudou: Rusty {0.35, 0.62, 0.95} · Karambit {0.3, 0.5, 0.7, 1.05} · Twin {0.3, 0.55, 0.95}; sons e poses foram ajustados aos novos tempos.
  - Rusty: selo voxel no chão, auréola de 5 facas girando atrás do jogador, 2 pares disparam (2 cortes), a 5ª cresce sobre a cabeça e crava (X grande + ferrugem).
  - Karambit: as lâminas viram um tornado no alvo (casca de energia girando + anéis de vento empilhados), dão 3 cortes, sobem e mergulham cruzadas.
  - Twin: X, mordida e depois 6 adagas fantasmas em anel sobre um selo de veneno, que perfuram juntas (domo e nuvem tóxica).
- **Relógio em tempo real:** o `timeline` usava a soma dos dt limitada a 1/20 s e atrasava ~0,35 s com FPS baixo. Agora usa `os.clock()` menos o tempo congelado, então o visual sempre bate com o dano do servidor.

## Abertura de ovos igual ao vídeo do dono + power offline (2026-11-27 — NÃO SALVO, Ctrl+S) — testado em Play
- Referência: vídeo do dono (+1 Assassin Leveling), medido quadro a quadro (30 fps) e no áudio.
- Fase do ovo: ovo grande parado, mundo nítido e quase sem escurecer (sem blur), "CLICK!" pequeno e parado embaixo. Cada clique = squash de 0,17 s (-3,5% altura, +3% largura) + uma balançada esquerda-direita de ~6°, sem crescer, sem pular. Cliques com menos de 0,18 s de intervalo são ignorados.
- Último clique: o ovo estica ~12% para cima em 0,12 s → flash branco suave (0,35 s) → blur no mundo, pets com raios, "YOU OBTAINED!" branco, nome + raridade, confete branco/dourado saindo de cada pet (novo `Confetti` no `PetHatchReveal`).
- Mínimo de 1,2 s com os pets na tela antes de um clique fechar (`revealCloseAt`).
- Ovo sempre normal: tirada a tinta Gold/Emerald/... da arte e do modelo do ovo (a mutação só aparece no pet).
- Sons (como no vídeo): `EggTap` (mesmo pop curto e agudo em todo clique) e, na revelação, `EggReveal` (poof) + `EggConfetti`, iguais para toda raridade. Saíram EggShake subindo de tom, EggCrack longo, Chime/Success/Fanfare.
- O pet só é entregue depois da animação: `OrbitPetService` marca os pets chocados com `Pending = <lote>` (sem seguir, sem bônus, fora da lista e do PetCount); o cliente manda `PetAction("RevealDone")` quando termina todos os lotes e o servidor libera; segurança: cada lote se libera sozinho em 30 s.
- Highlights (contornos) dos ovos do terraço somem durante a revelação (desenhavam por cima do blur).
- Power offline: `Rules.Offline.ActiveShare = 0.025` (era 0,20 fixo no `OrbitTrainingServer`) → 8 h offline ≈ 12 min de treino ativo (8x menos).
- Backup: `ServerStorage._Backup_2026-11-27_EggReveal` (versões antes da mudança).

## VFX das skills — pack "Best Quality Slash VFX" (2026-11-27 — NÃO SALVO, Ctrl+S) — testado em Play (sem erros); visual ainda não conferido
- Pedido do dono: "melhorar ainda mais nossos vfx de skill, foque no nosso template e mais nesse que mandei agora e refaça todas as skills adicionando o máximo de efeitos detalhados".
- O .rbxm enviado (Trail Pack: 9 presets de rastro + 140 instâncias) foi decodificado e reconstruído 1:1 em `ServerStorage.Templates["Best Quality Slash VFX"]` (não editar). Conjuntos reutilizáveis em `ReplicatedStorage.OrbitTraining.SlashPackKit`: Impact (15 emissores), Flare (brilho de ponta), Embers, Specs, Spiral, Inferno, Smoke, Twin, Arcane.
- Novo módulo `OrbitTraining.SlashPackFX`: cortes em arco de verdade (cabeça invisível voando em arco com 3–4 rastros do pack empilhados: corpo colorido + gume claro + linhas escuras de contraste + streak; brilho na ponta e partículas atrás), impacto de 15 camadas, flare, anel de corte, rastro + brilho nas armas fantasmas, Dash.
- `OrbitSpecialsClient`: cada skill continua com o estilo VFXmith/Premium e agora recebe por cima `SlashPack.enhance` (sincronizado com `Specials[arma].Hits`): anel de corte em volta do jogador ao lançar, 1–3 cortes por hit (pelo tier da arma), impacto do pack nos 2 primeiros alvos, no último hit flare + anel no chão (tier 3+) + brasas. As armas fantasmas (`ghost`) ganham o rastro do pack (2 camadas nas pequenas, 4 + flare nas grandes). Vale para as 23 armas + PyroclastBlade/AstralScythe + Default.
- `OrbitAbilitiesClient`: Dash com fita de rastro no corpo, faíscas e poeira no chão.
- Orçamento: espectadores 0,55x, Reduced VFX 0,4x (1 corte por hit). Medido (1 alvo): 4–84 rastros e 60–270 emissores no pico por skill (Kunai é o mais pesado).
- Paletas por arma em `SlashPackFX.P` (mesmas cores dos estilos VFXmith) + look (blade/fire/energy/arcane/ink/toxic) + tier.
- Backup: `ServerStorage._Backup_2026-11-27_SlashPack` (versões novas). Para desligar: remover as 2 linhas `SlashPack.enhance`/`packGhost` no `OrbitSpecialsClient`.
- Pendente: conferir visual (o 3D das capturas do Studio estava preto — aba de script na frente da aba do jogo) e ajustar brilho/tamanho por arma.

## Trailer F6 v2 (2026-11-26/27 — NÃO SALVO, Ctrl+S)
- Refeito igual aos vídeos de referência: câmera atrás do herói com HUD, textos inclinados Luckiest Guy, boss fight real, final escuro com nome branco + PLAY NOW amarelo.
- Combate com Power 25M (inimigos sobrevivem até a habilidade); novo cue `Power:<n>` no `OrbitTrailerServer`, a habilidade (13.25 s) usa 400M e limpa a tela. Legenda "DESTROY EVERY ENEMY!".
- Bosses não piscam branco no trailer (`OrbitBossClient` pula o flash com `TrailerSoftHits`); só o knockback.

## Trailer "+1 hype" de 30 s — F6 (2026-11-26 noite — NÃO SALVO, Ctrl+S) — testado em Play
- Pedido do dono: trailer no estilo de +1 Bow Forge / +1 Power Fruit Evolution / +1 Assassin Leveling (os vídeos da página Roblox não puderam ser assistidos daqui; roteiro feito no padrão do gênero +1: contador gigante, "+1" saltando a cada batida, um corte por segundo, final com nome + PLAY NOW).
- **Como rodar:** Studio → Play → **F6** (ou atributo `TrailerHypePlay = true`). Só Studio. Grave em tela cheia (OBS ou gravador do Studio). O F8 antigo (Trailer V2 cinematográfico) continua igual.
- Script: `StarterPlayerScripts.OrbitTrailerHypeClient` (cópia das ferramentas do F8: prep com preload, bosses/pets pré-montados, câmera). Servidor: novo cue `CombatCenter:<stage>` no `OrbitTrailerServer` (põe o herói dentro da arena do stage).
- Roteiro: 0–3 "EVERY LEVEL = +1 WEAPON!" contador LEVEL 1→7 com +1 · 3–8 "TRAIN & EVOLVE!/UNLIMITED POWER!" x10→x25→x45→x70→x100 WEAPONS (um corte por segundo, formas e armas premium) · 8–12 "EVOLVE!" cutscene real acelerada · 12–15 "ONE SHOT EVERYTHING!" Stage 9 com números de dano reais (-106M) e mobs piscando branco · 15–17.6 "INSANE ABILITIES!" Volcanic Cataclysm (câmera de frente 3/4) · Ignis + Umbra "WORLD BOSSES" · Dark Lord / Blood Moon "LEGENDARY AURAS" · 2 pets "MYTHIC PETS" (herói sai do pedestal) · drone World 2 "NEW WORLDS!" · final "+1 ORBIT EVOLUTION" + "PLAY NOW!" pulsando.
- Durante o trailer `TrailerNoPrestige` (atributo local) zera o tier de prestígio no `OrbitTrainingClient`: armas premium com textura própria, sem tinta plasma/cosmic (pedido do dono). `TrainingPowerPopups` fica visível (números de dano).
- Duração real ~32 s (o T0 é empurrado ~1 s pelos flashes de troca de boss/combate). Prep antes do T0 ~4 s em tela preta.

## Pedidos do dono (2026-11-26, noite — NÃO SALVO, Ctrl+S) — testado em Play via MCP
- **Tela de carregamento** (`ReplicatedFirst.OrbitLoadingScreen`): fundo roxo com studs, "+1 ORBIT" com espadas orbitando, barra laranja de progresso real e dicas. Espera o jogo carregar e pré-carrega (PreloadAsync com as **instâncias**, 1 por id único) ovos, ícones de ovo, pets, StoreModels, bosses, armas, imagens da GameUI e o hub (~1080 assets, ~20 s no Studio). SKIP aparece aos 8 s, limite 45 s. Mutações de pets, auras e WorldPreviews continuam carregando em segundo plano depois que a tela some. Obs.: ids passados como texto dão "Asset type does not match" (mesh tratado como imagem) e `SurfaceAppearance.ColorMap` não pode ser lido por LocalScript.
- **Avisos do Admin Panel** (`StarterGui.Gui.OTHER.Announcement`): saíram do topo (ficavam em cima do contador do World Boss) → Y 0.30 (um pouco acima do centro). Votação do admin → Y 0.20.
- **Dano das habilidades:** `OrbitBattleServer` `SPECIAL_DAMAGE = 1.5` (era 3x um volley completo; com cooldown de 3 s agora soma ~+50% de DPS em vez de dobrar). World Boss: burst 3.2 → 1.6 **e** o E no World Boss não dava dano nenhum (o battle server disparava `OrbitWorldBossSpecialHit`, que não existe) → agora dispara `OrbitWorldBossBurst`.
- **Evolution só ao clicar:** `ClaimedEvolution` (atributo, não salvo; ao entrar/carregar/rebirth tudo o que já foi alcançado é marcado em silêncio). Ao passar de nível para uma forma nova, o servidor só manda `EvolutionReady`; `OrbitEvolutions.effectiveForm` usa no máximo a forma "claimed" (o dono continua podendo escolher qualquer forma à mão); `OrbitEvolutions.pendingForm(player)`. Card novo `StarterPlayerScripts.OrbitEvolvePrompt` (HUD.EvolvePrompt, topo central embaixo da barra do boss): "NEW EVOLUTION READY! / <FORMA • RARIDADE> / EVOLVE!" pulsando, cor da forma. Clique → `OrbitFormAction:FireServer("Evolve")` → `Progression.claimEvolution` → `EvolutionUnlocked` (cutscene + bursts). O "!" do botão Evolutions segue o pendente. O card fica escondido durante o tutorial e cutscenes.
- **Tutorial mais visível** (`OrbitTutorialClient`): trilha larga de setas amarelo-verdes andando até o objetivo + brilho por baixo, seta 3D grande pulando em cima do destino (vista através das paredes), seta 2D grande pulando ao lado do botão do passo (Rebirth / ABILITY) e escurecimento da tela também no passo da habilidade. **Foco:** durante o tutorial somem Utility, Right, BottomLeft, barra do World Boss, botões da esquerda (só Rebirth aparece no passo Rebirth), packs de power, auto clickers e Dash (ABILITY só em batalha); voltam ao estado anterior no fim. **Textos novos:** "GET 10 POWER", "GO TO STAGE 1", "DEFEAT THE ENEMIES", "USE YOUR ABILITY!", "GRAB YOUR WIN!", "BUY THE KARAMBIT", "TRAIN AT THE DUMMY", "REACH LEVEL X", "REBIRTH NOW!", "CONFIRM REBIRTH" + uma linha de como/por quê.
- **Portal WORLDS (hub W1 e W2)** refeito pela skill de construção stud (`lihfolk-stud-voxel` Buildings + `MAP_STYLE_STUD.md`), em Parts Plastic + MaterialVariant Studs: 3 faixas (plinto escuro saliente / pilares em 8 fiadas de pedra com 2 tons, 1 tom por bloco, quoins alternados / coroa escalonada mais saturada), faixas de acabamento lilás, abertura emoldurada, runas acesas DENTRO de molduras (sem cubos de luz soltos), pináculos escalonados, emblema losango na pedra-chave, muros laterais em degraus. `StoneFrame` dentro de `WorldGate`; PortalFace, WorldsPad, Label (subiu para y≈25), Entry e BaseRocks mantidos (o `OrbitPortalClient` usa).
- **Sensação de hit nos inimigos:** `OrbitMobClient` e `OrbitBossClient`: o mob fica **todo branco** (Highlight fill 0 por ~0.05 s, some em 0.22 s) e leva um **mini knockback** (~1.5 studs para longe do jogador + pulinho, volta em 0.3 s; bosses 0.6), inclinação maior. Só visual (o servidor manda na posição). Hits seguidos mantêm o mob empurrado (sem tremer de volta).
- Backup: `ServerStorage._Backup_2026-11-26_OwnerRequests2` (WorldGate W1/W2 antigos, Gui do admin, cópias dos scripts).

## Ajustes do dono (2026-11-26 — NÃO SALVO, Ctrl+S) — testado em Play via MCP
- **Música:** volumes em `OrbitSFX` 0.26→0.45 (hub) e 0.24/0.22→0.40/0.38 (batalha).
- **Evolutions "!"**: `StarterPlayerScripts.OrbitEvolutionNotify` + `HUD.Left.Evolutions.EvoBadge` (cópia do badge de Auras, canto sup. esquerdo). Aparece quando o OrbitCount alcança uma forma nova; some ao abrir a janela Evolutions.
- **Like the Game:** listras brancas flutuando = `Texture` no `Pad.Part` invisível do `CommunityRewards` (W1 e W2) → Transparency 1.
- **Fuse Machine:** HoldDuration 1 → 0.25 s (W1 e W2).
- **Vitrine Glitch Lord:** `OrbitAuraShowcaseClient.project()` mostra um clone local do personagem real do jogador (R15, roupas 3D, layered, cabeça dinâmica), escalado e posicionado sobre o rig R6, que fica invisível mas segue como âncora da aura. O `dress()` antigo fica de reserva.
- **Pets:** todas as 37 espécies têm Gold/Emerald/Ruby/Diamond. **Shiny** antes não tinha skin própria (só brilho); agora usa o mapa do Gold num dourado mais claro, mais o brilho. Pets sem textura (Gremlin) recebem a cor da mutação/shiny. As skins de mutação do FrosthornYeti usavam o mapa do CrystalLeviathan (UV errado) → trocadas pela textura do próprio Yeti.
- **Pets Robux no W2:** `PetsConfig.WorldRobuxBoost[2]` 1.5 → **10** (Robux x8–x120 viram x80–x1200 no W2; Wins W2 vão de x30 a x1000). O `OrbitWorldServer` já chama `PetService.refresh` ao trocar de mundo.
- **Vitrine Glitch Lord maior (2ª rodada):** rig `Showcase` escalado x1.75 (W1 e W2), pés no PadTop, placa `Label` subiu 3.6; avatar projetado fica com ~8 studs de altura.
- **Cutscenes de Evolution (jogo normal, não o trailer):** ~45–80% mais longas (ex.: Celestial Halo 6.8 s → 10.4 s), câmera ~1.3x mais aberta. Durante a cena o jogador vai para um **palco local 320 studs acima** (disco escuro com studs, aros neon pulsando, 8 pilares de luz, faíscas; só céu ao fundo, pets escondidos) e volta para o mesmo lugar no fim/skip/morte. Armas da órbita afastadas durante a cutscene (`cutSpread` em `OrbitTrainingClient`, até 1.85x conforme a quantidade) — sem armas uma dentro da outra.
- **Mapa com profundidade (W1 e W2):** os caminhos (`Hub.Paths.HubPaving`) agora são lajes de 1.25 de altura: Rims +1 de espessura com studs em todas as faces (borda escura visível), Tiles +1. Subiram junto (+1): Spawn, FeedbackMailbox, EggTerrace, ExclusivePetDisplay, TrainingYard (dummies — treino testado), WorldGate, BattlePennants, Markers. Backup `_Backup_2026-11-26_MapDepth` (Paths dos 2 mundos, grama W1, HUD.Left, HUD.Abilities, MenuController).
- **Grama W1 mais escura e verde de verdade** (era lima amarelado): GrassSquare `2a8424`, GrassFoundation `23731e`; topos de grama dos penhascos/acentos com o mesmo deslocamento (menos vermelho). Obs.: o MaterialVariant "Studs" clareia bastante a cor na tela.
- **HUD direita (ref. ATTACK/DASH):** `HUD.Abilities` virou uma linha: DASH roxo 82x96 (ícone em cima, texto embaixo, tecla Q) + BURST vermelho largo 152x96 (ícone à esquerda, texto grande à direita, tecla E). Larguras escolhidas para não encostar nos Auto Clickers. ADMIN continua acima do Dash.
- **HUD esquerda:** escala 1.22 → 1.08 (MenuController, layout e texto) e espaço entre botões 12 → 16 px.
- **Portal do Stage (glitch):** a laje do caminho elevado atravessava o portal do Stage 1 → BattlePath (Rims/Tiles) termina em z -110 (W1 e W2); em todos os 36 portais a placa rosa (`SignPlate`) foi afastada 0.7 do vidro e o texto (`StageName`/`Lettering`) 0.95 — eram folhas transparentes coladas que piscavam.
- **HUD direita v2:** coluna de 150 px: DASH (150x70, roxo) em cima, **ABILITY** (150x92, vermelho, antes "BURST") embaixo, ícone à esquerda + texto 26 alinhados; botão ADMIN redimensionado pela altura do Dash. **Celular:** em telas touch a coluna sobe acima do botão Jump do Roblox (MenuController `updateLayout`); simulado 750x390, 844x390 e 1180x820 sem sobrepor Jump nem HUD.Right.
- **Auto clicker:** só o FREE na HUD (OP escondido, continua na Store), cartão alto e parado (sem balanço). Desbloqueia para sempre quando `CommunityClaimed` = true (Like + Join verificados no CommunityRewards; servidor confere o grupo 570130698). Bloqueado mostra "LOCKED / Like + Join to unlock!" e abre a janela do Community. Admin sempre liberado. Substitui o timer de 5 min.
- **Console:** o aviso `14687560696` era textura de partícula "Circle" (não som) não aprovada para o place — 32 emissores trocados por `6659325109` (anel de ondas do Creator Store que já usamos na aura Blue; carrega OK).
- **Segurança (auditoria de 35 remotes):** todos validam tipo, cooldown e/ou admin no servidor; Admin pack, DevPanel e Tags checam `AdminAccess`; TrailerServer só roda no Studio; compras com PurchaseId idempotente. Único achado corrigido: `Vote_Remote` sem limite (cada voto fazia FireAllClients) → cooldown 0.75 s. Backup `_Backup_2026-11-26_LaunchPrep`.
- **Chão piscando no portal do Stage 1:** `GrassFoundation` do hub (topo y=0) se sobrepunha ao `ArenaGround` do Stage 1 (topo y=0) de z -140 a -111.7 → fundação termina no portão; faixa `GrassFoundationNorth` 0.1 mais baixa embaixo dos penhascos (W1 e W2).
- **Auto clicker = um botão normal** (124x74, sem cursor/brilho, parado) no mesmo lugar: FREE (Like + Join) até comprar o OP na Store; com OP ativo (`AutoClickOpUntil` > agora) o OP substitui o FREE (cliente troca a visibilidade; servidor desliga o FREE enquanto o OP existir).
- **Bordas invisíveis** (`InvisibleBorders`, Model Persistent, Transparency 1, CanQuery/CanTouch off, y -20..260): anel do hub nas bordas do terreno (x -230..146, z -140..96, +2000 no W2), corredor da Battle Run em x ±118 até z -2545.5 (peças de 500 studs — parte máx. 2048), e anel de 72 paredes seguindo a borda da ilha do World Boss. Testado andando contra as bordas sul/oeste/norte e laterais da run: ninguém cai.
- **Código RELEASE + título OG:** `Titles` ganhou o título **OG** (dourado, efeito animado "boss" na tag) antes dos títulos do Boss Shop; desbloqueia por `Code = "RELEASE"` em `RedeemedCodes` (já salvo), novo campo `Code` em `Titles.unlocked`; TagConfig aceita `Fx` por título. Código RELEASE agora: título OG + 250 Wins + 10 min 2x Power. Testado: resgata 1 vez, 2ª dá ALREADY REDEEMED, equipa OG (TitleTag = Title_OG). Backup `_Backup_2026-11-26_OGTitle`.
- Backup: `ServerStorage._Backup_2026-11-26_OwnerFixes`.

## Estado conferido em 2026-11-26 (Claude, via MCP)
- **Place aberto = versão salva na nuvem** (Studio id novo). `Specials.TestMode = false`.
- **Trailer F8 no place salvo é a "Trailer V2" de outra sessão** (coliseu no céu: abertura no dais, drone sobre os 9 dummies do W1 e W2, cutscene, auras, habilidades no coliseu, bosses, só pets Robux, final "COMING SOON..."). Tem `prebuiltPets`, `GetAssetFetchStatus` e o `Trailer30PetCC`, mas **não** tem o `wallSafe` nem o fly-by v5 descrito acima — as notas v3–v6 acima descrevem a versão anterior (backup em `_Backup_2026-11-23_Trailer30V2`).
- **Trabalho de 2026-11-25 sem nota no vault** (só backups): `_Backup_2026-11-25_VFXmithSpecials` (habilidades refeitas com `VFXmithKit` / `VFXmithWorld1` / `VFXmithWorld2`), `_Backup_2026-11-25_ActiveEffectsUI` (OrbitEffectsClient, ActiveEffects), `_Backup_2026-11-25_MapAndAurasOverhaul` (Auras, OrbitBattleRules, W1/W2 Landmarks).
- **Skill nova instalada (plugin):** `folk-stud-ui` — menus no estilo Folk Stud UI (folha branca com studs, contorno preto, rail de HUD à esquerda, shop/quests/backpack/index/settings/rebirth). As 22 skills do plugin do vault (`lihfolk` 2.5.0) já estavam instaladas na mesma versão.

## Trailer cinematográfico de 30 s — v3 (2026-11-23 — NÃO SALVO, Ctrl+S)
- **Como rodar:** Studio → Play → **F8** (F9 também; atributo `Trailer30Play = true`). O trailer antigo (Director V5, com combate) foi para **F7**. Só funciona no Studio. Grave com OBS/gravador do Studio em tela cheia; sem UI, nametags ou billboards.
- **v3 (dono: "rápido, sem combate, aura, evoluções, animações, habilidades no meio do mapa com foco, pets e dummies, sem zoom"):** cortes de 1.2–1.4 s, sem combate. 0–2.2 queda do céu no Basic Dummy com 1 órbita ("EVERY LEVEL...") · 2.2–6.2 treino nos dummies Iron → Crystal → Inferno, a forma evolui a cada corte ("= +1 WEAPON!", "TRAIN & EVOLVE") · 6.2–10.4 cutscene real da Singularity Sovereign (2.6x) · 10.4–14.6 auras Glitch Lord / Blood Moon / Ignis Sovereign · 14.6–20.6 Volcanic Cataclysm e Astral Requiem **no meio do hub**, câmera no ponto de impacto ("PREMIUM ABILITIES") · 20.6–24.2 Ignis e Umbra em idle, câmera orbitando o boss inteiro ("WORLD BOSSES") · 24.2–27.8 Kitsune, Leviathan e Phoenix em pedestal ("MYTHIC PETS") · 27.8–30 final só com **"COMING SOON..."** (dono: sem o nome do jogo). Props bem na frente da lente também somem.
- **v6:** câmera da transformação não atravessa mais paredes (`wallSafe`: raycast do herói até a lente, para antes de cenário sólido grande e desliza suave) e o giro ficou mais curto e mais perto. Pets do showcase são montados durante a tela preta (escondidos 500 studs abaixo) e o trailer só começa quando todos os MeshId/TextureID deles retornam `AssetFetchStatus.Success` (máx. 12 s). Cena dos pets sem cor estourada: sem luz extra, luzes/partículas do próprio pet desligadas, pedestal mais suave e, só nessa cena, `ExposureCompensation -0.45` + ColorCorrection (contraste 0.12, saturação 0.25) — restaurado no fim.
- **v5 (dono: "em vez de mostrar o personagem batendo nos dummies, passe rapidamente pelos dummies do world 1 e depois do world 2"):** 0–2.2 a câmera desce do céu no herói parado no meio do hub (1 órbita); 2.2–4.2 sweep aéreo rápido pelos 9 dummies do World 1 ("EPIC TRAINING AREAS"), 4.2–6.2 pelos 9 do World 2 ("NEW WORLDS!"), com as placas "xN Strength" visíveis e ninguém treinando. Os dois yards são carregados (RequestStreamAroundAsync + PreloadAsync) antes do T0. A v4 (treino com HUD e LevelCap) saiu do roteiro; o cue `LevelCap` e o `dummyShot` continuam no código, sem uso.
- Câmera: distância ajustada ao tamanho real da forma/órbitas (`heroFit` lê `LocalOrbitVisuals`); objetos entre a câmera e o herói somem localmente (`LocalTransparencyModifier`); troca de forma/aura/dummy é enviada ~0.3 s antes do corte (o servidor leva ~0.3 s).
- Cues novos no `OrbitTrailerServer`: `Dummy:<Nome>` (coloca o herói na TrainingPosition do dummy; o treino automático começa sozinho), `StreamArena`, `ArenaBack`, `BossStart:<Ignis|Umbra>` (liga `workspace.WorldBossTrailerIdle`: boss não ataca), `GivePets`, `Hub`. A cutscene de evolução respeita `TrailerCutsceneSpeed` e não esconde mais o `Trailer30Overlay`.
- Testado via MCP em Play (várias rodadas, screen_capture), console sem erros. Depois do trailer o raid do Umbra fica ativo no Studio (só teste).
- Backups: `ServerStorage._Backup_2026-11-23_Trailer30` (versões antigas de CutsceneClient, TrailerClient, TrailerServer/_v2, WorldBossServer, Trailer30Client/_v2).

## Admin Panel + timers + check-up (2026-11-23 — NÃO SALVO, Ctrl+S)
- **Admin Panel (G ou botão ADMIN acima do Dash):** aba nova **Orbit** em `ServerStorage.UltimateAdminAbusePack.AdminAbusePanel.Main.Orbit` (script `OrbitAdminTools`). Jogador alvo (nome/apelido, "me" = você) + quantidade (aceita 10k/2m/1b): +Wins, +Power, +Boss Coins, +Levels, Level =, Rebirths =, Pets x#, Power Pack #, Skip Rebirth, Area #, Heal, Reset; Battle Test S1–S10, Clear Stage, Play Tutorial; Tags: Developer/Admin/Staff/YouTuber/Member/Remover + abre o Roles Panel. Aba Player ganhou o item Boss Coins.
- Servidor: `OrbitDevCommand(command, amount, target)` agora aceita alvo (admin sempre rechecado com `AdminAccess`). Painel DEV flutuante antigo removido (tudo no Admin Panel). Bug corrigido no Give Items (Boss Coins usava variável inexistente). Toast "~ G ~ Open Admin Abuse Panel" desligado.
- **Botão ADMIN** (`ServerStorage.OrbitAdminButton`, cópia estilizada do Dash, vermelho): o `OrbitDevPanel` só clona essa ScreenGui para admins; jogadores nunca recebem. Testado: abre o painel e +Wins funciona.
- **World Boss:** só a cada 30 min, no mesmo relógio em todos os servidores (:00 e :30) — `WorldBossConfig.RaidInterval = 1800`, luta 3 min; o primeiro raid não começa mais 25 s após abrir o servidor.
- **Eventos (OrbitWeatherServer):** a cada 20 min (`CYCLE_SECONDS = 1200`), duram 5 min.
- **Check-up (Play):** console sem erros; todos os kits de aura e modelos de arma existem; nenhum produto/pass com Id 0; save cobre auras, armas, áreas, pets, poções, upgrades, títulos, quests, Boss Coins, World 2 (Studio não salva por regra). A lista "Broken or risky" abaixo (2026-11-09) está desatualizada: ProcessReceipt existe (`OrbitReceipts`), `MainScreen` foi removido, save ligado fora do Studio.
- Backup: `ServerStorage._Backup_2026-11-23_AdminPanel`.

## Combate das órbitas estilo Weapon Fighting Simulator + ajustes de HUD (2026-11-23 — NÃO SALVO, Ctrl+S)
- `OrbitBattleServer`: cada objeto da órbita escolhe o SEU inimigo (espalha pelos inimigos no alcance antes de repetir). Alcance = 18 + 0,45 por objeto (máx +18). Um inimigo sozinho leva o mesmo dano de antes (Power × multiplicador da órbita); com k inimigos cada um leva (parte dos objetos)^0,35 do total, então órbita grande limpa grupos bem mais rápido. Cada impacto respinga 30% em inimigos a até 7 studs. Testado: Stage 6 com 4 inimigos, os 4 tomam dano no mesmo ciclo.
- `Rules`: ThrowTime 0.18→0.26, RecoveryTime 0.34→0.26 (mesmo ciclo), ReturnTime 0.24.
- `OrbitTrainingClient.bladeFlight`: voo em curva (bezier) por objeto, lados alternados, gira no ar, segue o inimigo, faísca em cada impacto, volta em arco.
- `OrbitCasterAnim`: cintura e cabeça viram para o inimigo atingido, a mão do lado do alvo faz o golpe, e o próprio jogador gira para encarar o alvo quando está parado.
- HUD: botões de power com contorno preto 5 arredondado (LineJoin Round, cantos 11, studs/efeito também arredondados) e borda interna branca fina (1.6, opaca); barra de level arredondada. Stats só Multiplier, Pets, Rebirths, Friends e Orbit.
- `OrbitAuraNotify` (novo): "!" vermelho no botão Auras quando dá para comprar com Wins uma aura mais forte que a melhor que o jogador tem.
- Backups: `_Backup_2026-11-23_OrbitCombat` (BattleServer, Rules, TrainingClient, CasterAnim), `_Backup_2026-11-22_BottomBarRef.Bottom_v4`.

## Barra inferior 1:1 com a referência (2026-11-22/23, v3 — NÃO SALVO, dono salva com Ctrl+S)
- **v4 (2026-11-23, dono: "pegue os tamanhos do +1 stone skipping"):** medidas lidas via MCP no Studio do outro jogo (1919x1080): barra 786x79, botões 255x71 com 10 px entre eles e 16 px abaixo da barra, "Level" 38 px, XP 29 px, legenda 42 px, preço 27 px, cantos 7-8 px. Nosso `HUD.Bottom` agora escala `min(vy/916, vx/1600)` e bate com esses números (testado: barra 787x79, botões 255x71).
- Medidas da ref do dono (1 px da ref em tela 1018 px de altura = 1 unidade). `HUD.Bottom` 667x272; o MenuController escala a Bottom pela ALTURA da tela: `min(vy/1018, vx/1750)` (igual à ref em qualquer tela).
- Barra 659x62 em (4,124), contorno preto 4; Level texto 40, XP 36. Botões de power 211x59 em x 4/228/452, y 197: contorno preto 4 + borda interna branca suave (Inner th3, transp 0.5), sem lip; legenda 40, `PriceTag` (Robux 24 + preço 27) à direita. Texto de Power 58 com ícone 60. Auto clickers 124x62 e 124x60. Fonte FredokaOne.
- Lista de stats igual à ref: Multiplier (multiplicador total de força = `trainingMultiplier` do servidor), Pets, Rebirths, Friends, depois Crit Chance, stats da árvore e Orbit. Servidor publica `StatMultiplier/StatPets/StatRebirths/StatFriends` a cada 1 s (`OrbitTrainingServer`); `OrbitStatsClient` desenha.
- BUG corrigido: barra de level parada (MenuController quebrava em `hud.Bottom.Orbit`; agora `FindFirstChild("Orbit", true)`).
- Starter Pack encostado na direita. Boss Shop: barra do topo na escala do HUD (×0.8), botão BOSS SHOP 170x48; janela do tamanho da Store, título Montserrat Heavy, X maior.
- % do Rebirth no canto superior direito (verde em 100%). Free Auto Clicker: timer de 5 min recomeça ao terminar o tutorial.
- Backups em `ServerStorage._Backup_2026-11-22_BottomBarRef` (Bottom v0/v1/v2, Rebirth, MenuController v1/v2, OrbitTrainingServer, OrbitStatsClient, OrbitWorldBossClient).

## UI Studs v2 + premium weapons (2026-11-22) — testado em Play
- HUD no estilo do template `Studs UI Pack 2 V1.4.rbxl` (ver `UI_STYLE_STUDS_V2.md`): botões laterais, barra de level, Power Packs na coluna `HUD.PowerPacks` (canto inferior direito), card X2 Strength (estilo X2 Money), presente Starter Pack -> `Main.StarterPackOffer` (mesmo pacote da loja). `StudsV2Client` desenha as sombras de texto (tag `StudsV2Text`). Backup `_Backup_2026-11-22_EventsArena.GameUI_preStudsV2`.
- Armas premium da Boss Shop (Pyroclast Blade / Astral Scythe) = modelos importados do Blender (`assets/weapons/premium`, `premium_weapons.py`), especiais próprios em `OrbitTraining.PremiumSpecialFX` (VOLCANIC CATACLYSM / ASTRAL REQUIEM), sem luz nas órbitas.
- World Boss: Ignis (dragão) e Umbra (lich) importados com animação por junta + VFX por ataque; recompensas por tempo de luta; Boss Shop com Boss Coins e requisitos de rebirth.

## PENDENTE — lembretes do dono (2026-11-18, "deixe na memória para eu não esquecer")
- [x] **Ícones do Auto Clicker** (botões OP Auto Clicker / FREE Auto Clicker no HUD de baixo): trocar pelos ícones novos no mesmo estilo dos ícones da UI esquerda.
- [x] **Botões e UI de Auras**: refazer seguindo a referência `Referencias/Ui/ref_auras_ui.png` — cabeçalho vermelho com textura de studs e ícone grande da aura, cada linha com fundo em degradê na cor da raridade (rosa/vermelho/laranja), card do ícone com moldura, tag colorida (Exclusive / Halloween), "xN Strength" com ícone da espadinha, botões grandes à direita (preço em Wins cinza + Robux verde, Equipped verde, Locked vermelho), efeitos/brilhos. A nossa está muito abaixo dessa.
- [x] **Skill tree (Upgrades)**: aumentar o tamanho dos ícones dos nós, deixar a UI mais fluida (arrastar/zoom/animações suaves) e **triplicar o tamanho do botão Close**.
- [x] **UI de Titles**: refazer cores e efeitos para o jogador querer desbloquear — referência `Referencias/Ui/ref_titles_ui.png` (cabeçalho azul com studs + ícone de faixa/coroa, cards pretos com nome em degradê da cor do título, ornamento de losangos, cadeado, origem "Boss Shop"). Deixar mais chamativo que a referência (brilho/gradiente animado nos títulos, raridade visível).

## Refeito em 2026-11-19 (NÃO SALVO ainda — dono salva com Ctrl+S)
- Dummies: rebirth Basic/Iron/Boxing/Crystal = modelos novos; pagos (Robux): Void=Void Cerberus, Inferno=Infernal Dragon, Arcane=Ancient Golem, Celestial=Goblin King. Peças `Fig_*` (DummyFigure). Fontes `ServerStorage.NewDummySources_2026-11-19`, backup `_Backup_2026-11-19_NewDummies`.
- `OrbitDummyTilt` (tombo no hit), HUD esquerda +11% e cores da referência, ícones novos (IDs acima), placas com rebirth/preço 45% maiores (35 placas). Backup UI `_Backup_2026-11-19_UIRestyle`.
- Trailer: adiado pelo dono.
- **Salvamento / tutorial (regra do dono):** progresso só salva em servidor oficial (nunca no Studio). `AdminAccess.Ids = {[246721515]=true}` (CreatorId é 0 em arquivo local). Devs/admins pulam o tutorial; refazer em Settings > Tutorial > PLAY.
- **UI de Auras 1:1 com a referência:** janela 600x491 (48% da largura), cards horizontais 540x129 + gap 14, plate do ícone 111, fonte Fredoka, botões stud 134x52 (Wins cinza + Robux verde) ou 1 botão 134x57, brilho animado em todos os cards. Backups `_Backup_2026-11-19_AurasTitlesUpgrades`.
- **Titles:** cor por título, shimmer, losangos, chip de raridade, barra de progresso, bordas pulsando, animações (rainbow/fire/pulse/gold). **Upgrades:** arrastar + zoom (roda/pinça 1.0-1.9), ícones 60px, Close 330x92. **Auto Clicker:** ícone de cursor nos dois botões.
- **`OrbitCasterAnim`** (LocalScript): animação procedural de telecinese (6 variações de arremesso, especial CHANNEL→THRUST, pose READY com balanço).
- **Escada de 20 auras** (referência do dono, 23 auras): `OrbitTraining.Auras` reescrito. Ordem e força: Blue Storm x1.5, Gold Volt x2, Static Surge x2.5, Angelic x3, Blue Flame x4, Sandstorm x5, Pharaoh x6.5, Sun God x10, Sakura Storm x12, Spirit Flame x15, Haunted Souls x18, Reaper's Harvest x22, Blizzard x27, Aurora Borealis x33, Lunar Shield x40, Abyss x50, Magma x62, Timebreaker x78, Celestial Dawn x97, Blood Moon x121. Robux = referência (115 → 2799). Wins 500 → 15T (escalado à nossa economia). Dano = power^0.75. Especiais: Dark Lord (só Robux 559, "+150% melhor que a sua melhor") e Daily Star (x9, dia 5 do Daily).
  - IDs internos antigos mantidos (Blue, Verdant, Flame, Frost, Lightning, Solar, Void, Tempest, Astral, Cosmic) para não perder auras salvas; só nome/força/VFX mudaram. IDs novos: HauntedSouls, ReapersHarvest, Blizzard, AuroraBorealis, LunarShield, Abyss, Magma, Timebreaker, CelestialDawn, BloodMoon.
  - VFX: kits `X_*` em `OrbitTraining.AuraEffects` convertidos de `ServerStorage.Templates.Aura` (X_FurinaDeFontaine apagado: figura parecida com personagem protegido).
  - Dev products criados/atualizados com o mesmo nome e preço (Products.Dev.Aura<Id>); ícones gerados (PNG em `Icons/Auras/`), IDs em `Auras.lua` (tabela ICONS).
  - `OrbitAurasClient`: linhas extras clonadas do Aura2 em runtime, ícone de `aura.Icon`, cores por aura, Dark Lord sem botão de Wins. Testado em Play (23 linhas, ícones, Blood Moon e Haunted Souls equipadas). Backup `_Backup_2026-11-19_Auras20`.
- **Robux só até a Sun God (dono, 19/11 noite):** Sakura Storm em diante sem `Robux` no config (só Wins), botão único de Wins na UI, `OrbitAuraServer` recusa "Robux" para aura sem preço em Robux, e os 12 dev products (Sakura Storm…Blood Moon) ficaram **isForSale=false** no Roblox (entradas em Products mantidas só para recibos antigos).
- **Dark Lord V2:** o kit `AuraEffects.DarkLord` agora junta o antigo (asas, círculo de runas) + `Aura_patvi` (nuvem de tempestade e raios) + `Aura_DarkRoger` (chamas roxas), 90 efeitos; faísca vermelha recolorida para roxo. As vitrines R6 (TrainingGrounds e TrainingGrounds2) ganharam os mesmos efeitos (atributo `DarkLordV2`) e a placa subiu 3,5 studs. Bônus continua +150% sobre a sua melhor aura (com a Blood Moon = x302), 559 Robux. Backup `_Backup_2026-11-19_DarkLordV2`.
- **Dark Lord V3 (dono não gostou do combo V2, pediu "uma já pronta com bastante efeito"):** kit `AuraEffects.DarkLord` = a aura gigante pronta de `Templates["Alot vfx"].VFX.Aura` (vórtice de energia, 7 emissores no UpperTorso + Highlight no personagem), recolorida de azul para violeta (matiz +0.10). Shadow Monarch testada e descartada (só painéis holográficos, pouco efeito). Vitrines R6 dos dois mundos com o mesmo efeito. Combo V2 guardado em `_Backup_2026-11-19_DarkLordV2.DarkLord_V2combo`. Bônus/preço iguais (+150%, 559).

## Feito em 2026-11-18 (sessão trailer + UI) — ⚠️ PERDIDO: o place nunca foi salvo; em 2026-11-19 o Studio abriu a versão da nuvem de 2026-11-17. Tudo abaixo precisa ser refeito (os ícones enviados continuam valendo pelos IDs).
- Trailer F8 (`OrbitTrailerClient` / `OrbitTrailerServer`, Studio only): ~47 s; treino estilo gameplay (HUD real, 5 foices, barra enchendo, +6 níveis via `TrailerAttackSpeed` no `OrbitTrainingServer`, só Studio), 3 especiais, pets, auras de frente, voo pelos estágios, boss em idle girando, World 2. Backups `ServerStorage._Backup_2026-11-18_Trailer`.
- 4 dummies de rebirth do World 1 (Basic, Iron, Boxing, Crystal) trocados pelos modelos novos (peças `Fig_*`, DummyFigure). Backup `ServerStorage._Backup_2026-11-18_NewDummies`; fontes `ServerStorage.NewDummySources_2026-11-18`.
- `OrbitDummyTilt` (LocalScript): dummies tombam levemente para trás a cada hit (mola).
- HUD esquerda: botões +11% (fator 1.22 no MenuController), degradês 4 tons + brilho + borda 3D nas cores da referência; BottomLeft descido (396*scale).
- Ícones novos (Open Cloud): Store 123802350141225, Upgrade 123801884711051, Inventory 107758382777434, Rebirth 87174264284021, Aura 132174403320400 (substituídos em 35 imagens + OrbitQuestToasts). Pasta `+1 orb leveling\Icons` aprovada para upload.
- Placas dos dummies: linha do rebirth/preço 45% maior (31 placas). Backup UI `ServerStorage._Backup_2026-11-18_UIRestyle`.
- 10 armas do World 2 modeladas no Blender (`pets_world1.blend`, collection `Props_World2`), ainda não exportadas.

## Identity
- Jogo: +1 Orbit ("+1 orb leveling"), placeId 79786578436811 — abrir pelo PLACE ID, nunca pelo título da janela
- Outro Studio aberto: "A Ton Of VFX (1).rbxl" (não é o jogo; não editar)
- Sem Rojo/git: tudo vive no Studio. StreamingEnabled = true
- Templates do projeto: `ServerStorage.GameUITemplate` (UI), `ServerStorage.Templates` (packs: Combat VFX, Weapons structure, Studs Eggs, Steal a egg map, BrainrotGame assets, Aura, AuraVFX, Alot vfx), skills LihFolk (`skills/lihfolk-systems`, `lihfolk-ui`, `lihfolk-tutorial`, `lihfolk-vfx`, `lihfolk-sfx`, `lihfolk-worldbuilding`)

## Último trabalho (2026-11-11) — inimigos Soldier/Captain (testado em Play)
- Prefabs `ReplicatedStorage.OrbitTraining.BossModels.Soldier` / `.Captain` (rigs originais em `ServerStorage.soldier` / `ServerStorage.Captain`, ligados ao RBX_ANIMSAVES). Clipes de andar em `EnemyClips.SoldierWalk` / `CaptainWalk`
- `OrbitBattleServer`: `Visual` = config.Visual ou Captain (Elite/Slam) / Soldier; `VisualScale` 1 / 1,2 / 1,7; separação entre mobs
- `OrbitBossClient` generalizado (KINDS SkeletonKing/Soldier/Captain, poses `SWORD_POSES`, rastro `SlashTrail` no `Sword_Body` copiado do Combat VFX Pack)
- Nomes dos mobs trocados em `OrbitBattleRules`. Backup: `ServerStorage._Backup_2026-11-11_SoldierCaptain`
- Detalhe: `handoffs/2026-11-11-soldier-captain.md`
- **Captain mini boss (testado em Play):** `Rules.Captain` (escala 1,75 / Warden 2,15, alcance, dano por Level do jogador com teto em % da vida, ataque SPIN com atributos `SpinStarted/SpinImpact/SpinRadius/MiniBoss`). Corrigido: `ScaleTo` era absoluto e encolhia o Captain (agora relativo à escala do prefab). Backup: `ServerStorage._Backup_2026-11-11_CaptainMiniBoss`

## Workflow de assets (2026-11-11, dono) — vale para tudo daqui em diante
- Estilo: voxel, blocado, cartoon, outline preto. Pasta `assets/pipeline/blender-cel-outline/`: `SKILL.md` (outline + export), `bake_export_fbx.py`, `blockpet.py` (gerador de pets), `pets_world1.py` (definições)
- **5 pets feitos no Blender (não exportados nem importados no Studio ainda):** Wolf, Bat, CrystalGolem, Dragon, VoidCube em `assets/pets/pets_world1.blend`; prévias em `assets/pets/preview/`. Cada um: `<Pet>_Rig` (armature) > `<Pet>` > `<Pet>_Outline`; 5 a 12 ossos, 650 a 850 triângulos com o outline
- **Exportados e no jogo (2026-11-11, testado em Play):** FBX em `assets/pets/export/`, importados pelo dono. Fontes rigadas em `ServerStorage.BlenderPets` (Wolf, Bat, CrystalGolem, Dragon, VoidCube; rig por `ServerStorage._BlenderPetRig`, erro de encaixe 0). `_OrbitPetKit3` tem `Source = "Blender"`. **Normal Egg agora:** Wolf 40 (Common +5%), Dusk Bat 30 (Common +8%, voa), Crystal Golem 18 (Uncommon +12%), Dragon 9 (Rare +20%), Void Cube 3 (Rare +30%). Gremlin/Rumblepaw/Evil Wolf fora dos ovos (definições mantidas). Backup: `ServerStorage._Backup_2026-11-11_BlenderPets`
- **Animação idle/andar (2026-11-11, testado em Play):** `OrbitPetsClient` anima os pets com atributo `BlockRig` (só os do Blender): cada peça é posicionada pela cadeia de Motor6D (Part0 * C0 * T * C1⁻¹) e movida com um `BulkMoveTo` (peças ancoradas, sem física). Asas batem (mais rápido andando), pernas/braços alternam, corpo tomba de lado ao andar e respira parado, cauda abana, cabeça contra-balança, coroa/anel flutuam e giram. Curvas em `boneTransform` (por nome de osso)
- **Pendente:** mutações dos pets novos aparecem com a cor normal até subir as 20 texturas de `assets/pets/export/textures/mutations/` (o MCP só envia imagens por http) e preencher `Textures = {Gold=..., ...}` no `Kit.Roster` + `buildAll()`
- Detalhe: `handoffs/2026-11-11-workflow-voxel-pets.md`

## Último trabalho (2026-11-11) — modelos novos das armas do World 1 (testado em Play)
- Gerador: `ServerStorage._OrbitWeaponKit` → `require(...:Clone()).install()` refaz `ReplicatedStorage.OrbitTraining.<WeaponId>` (modelo que orbita; precisa de uma parte `Blade`, ponta em +Y; sem PointLight) e o par `DisplayWeapon`/`CrossedBlade` de cada pilar do `WeaponTerrace` (escala 2,3; cor do `PedestalGlow` = atributo `Accent`)
- VFX clonados de `ServerStorage.Templates` (AuraVFX/Aura) e redimensionados
- Backup dos modelos antigos: `ServerStorage._Backup_2026-11-11_WeaponModels`
- Detalhe: `handoffs/2026-11-11-armas-world1.md`

## Works (lido no código em 2026-11-09 — NÃO testado em Play)
- Treino: entra na área → vira pro Dummy → arremessos em ciclo → Power no total + barra (OrbitTrainingServer)
- Critical 5% ×2 com "CRITICAL!" e mais partículas
- Level: curva `round(75×1.2^(L−1))`, OrbitCount = Level, popup LEVEL UP / +1 ORBIT
- Dummies por Rebirth (9 no mapa), silhueta preta + "x / y REBIRTHS" quando bloqueado
- **Rebirth (testado em Play 2026-11-09):** Level 10+5R, reseta Power/Level/Orbit, bloqueado em batalha, ×(1+0.5R) treino / ×(1+0.25R) dano, "NEW DUMMY UNLOCKED" + feixe para o Dummy do mapa. Fórmulas só em `ReplicatedStorage.OrbitTraining.RebirthConfig`. Menu mostra o próximo Dummy desbloqueado e o próximo dano. Remote com cooldown de 1 s, recusa argumentos e avisa "NOT READY YET" / "Leave the battle first". Skip e Auto mostram "Coming soon"
- Battle Run: 10 Stages, barreira por jogador, Pending Wins, pad amarelo coleta → Hub, pad roxo ×3 "em breve", EXIT com confirmação, morte/desconexão liquidam, Summary, HighestStage + NEW BEST
- Stage 5 Mini Boss e Stage 10 Boss com Slam telegrafado
- 10 armas World 1 (preços/multiplicadores = §58) compradas em pilares com ProximityPrompt
- 11 Auras compráveis com Wins, VFX com qualidade e opção Reduced VFX
- Orbit Burst (25 s, nome por arma) e Dash (3 s)
- Formações 1–5 / 6–12 / 13–20 / 21+, render máx. 40, LOD 40/8/3, pool de impactos e popups
- HUD e Battle HUD conforme §19/§107/§108, formato K…Dc
- Painel DEV só para o dono (checado no servidor)
- **Pets (testado em Play 2026-11-09, com mouse simulado):** painel de tela ao chegar perto de um ovo (estilo da referência): título, grade de pets com bônus e chance em fração ("45/100", "1/1k", "4/100k", via `PetsConfig.formatChance`), **pets não obtidos em silhueta preta** (`Discovered` por jogador, salvo no export), OPEN 1 / OPEN 3 com custo (3 = mesmas checagens, tudo ou nada), card "x3 LUCK" ⏣105 só exibição. Painel some com menu aberto, em batalha e durante a revelação. Hatch via `PetAction("Hatch", eggId, count)` validado no servidor (sem ProximityPrompt). Normal 25 / Shock 2.500 Wins; Chaos ⏣69 e Celestial ⏣135 mostram "SOON!". 14 pets em estilo bloco (`PetModels`, gerados por `ServerStorage._OrbitPetKit`). Odds exibidas = sorteio (20.000 sorteios batem). 3 slots, 30 de espaço, auto-equip, Equip/Unequip/Equip Best/Unequip All/Delete/Delete Unlocked com confirmação. Bônus aditivo (§65) no Power do treino e no Dano. Seguidores no cliente (até 110 studs). Revelação de 1 ou 3 pets
- **Hover em todos os botões:** `StarterPlayerScripts.OrbitButtonFX` — mola suave (hover 1.06, press 0.94, quique leve ao soltar), vale para botões criados em runtime, respeita Reduce Motion. Opt-out: atributo `NoHoverFX`. Testado com mouse simulado: Skip do Rebirth vai a 1.06 no hover
- **Botões do template ligados:** 63 botões vinham com `Interactable = false` (sem hover nem clique, inclusive Dash/Orbit Burst no toque e os do painel Pets). Todos ligados; os ainda sem sistema têm atributo `ComingSoon` e mostram "SOON!" no próprio botão (dentro de menu) ou aviso no HUD. Card "x2 XP" da Store movido para o backup
- **Clique dá Power (testado com mouse simulado):** clique/toque no mundo = hit x1 com os multiplicadores do treino; servidor limita 10/s (token bucket, `Rules.ClicksPerSecond`); popup "+1" onde clicou (`StarterPlayerScripts.OrbitClickClient`, remote `TrainClick`). Basic Dummy agora x1.5
- **Power Packs:** 3 botões abaixo da barra (laranja/roxo/vermelho) mostram "+X Power" = 3x/12x/60x o requisito do Level atual (`PowerPacks`); "SOON!" até Developer Products + ProcessReceipt
- **Botão Rebirth:** sempre "Rebirth"; cinza e apagado (50%) quando não dá, verde quando dá
- **Cursor:** padrão; mãozinha (`SystemCursors/PointingHand`) só sobre botão clicável (OrbitButtonFX); volta ao padrão se o botão sumir/desativar
- **Preço no Auto do Rebirth:** "⏣69" acima do ícone; vem de `RebirthConfig.AutoRebirth` (GamePassId 0 → mostra o preço fixo; com ID real lê o preço ao vivo do MarketplaceService)
- **Store refeita (testado em Play 2026-11-09):** layout das referências — header com GIFT! (SOON, onde os presentes ficam por enquanto) + X; banner Celestial Egg (1 EGG ⏣135 / 3 EGGS ⏣405), Starter/Pro Pack; seções "- Gamepasses -" (3 colunas), "- Pets -" (4), "- Products -" (2: OP Auto Clicker, x3 Luck), "- Training Areas -" (4, placa cinza com cadeado "x REBIRTHS", não vende). Cards só com título, ícone, valor e botão de compra (sem gift nem texto atrás do ícone). Preços em `ReplicatedStorage.OrbitTraining.StoreConfig` (lê Rules/RebirthConfig/PetsConfig quando já existe preço lá); `StarterPlayerScripts.OrbitStoreClient` escreve o preço, centraliza ⏣+número e lê o preço ao vivo quando o ID existir. Compra continua "SOON!" (nunca abre prompt com ID 0)
- **Autoclickers no HUD (ajustados às referências):** OP card arco-íris levemente inclinado (⏣ + 39 + 30 MIN); FREE card cinza com contagem vermelha grande, cursor de studs azul do template à direita e barrinha verde de progresso dos 5 min; os dois balançam devagar ±4° (desliga com Reduce Motion). Dash/Orbit Burst reespaçados para as etiquetas Q/E não se sobreporem
- **Compras (2026-11-09, testado em Play com o painel DEV):** `ServerScriptService.OrbitPurchaseGrants` = o que cada compra entrega (o ProcessReceipt único vai chamar isso no passo de persistência + Robux). Power Pack → `Progression.grantPower`: guarda o excedente e **sobe vários Levels** (ex.: Level 9 + pack grande → Level 23); treino normal continua §17. Skip Rebirth → `Progression.forceRebirth`: dá o próximo Rebirth na hora, sem o Level (recusa só em Battle Run); mesmo feedback do Rebirth normal (evento `Progression.Rebirthed`). Training Area → atributo `AreaOwned_<Dummy>`: treina naquele Dummy para sempre sem o Rebirth; silhueta some, aviso "AREA UNLOCKED!" + feixe. Painel DEV ganhou 2ª linha: Pack # (1–3), Skip Rebirth, Area # (1–4)
- **Preços = referência:** Celestial 1 ⏣135 / 3 ⏣369 (`PetsConfig.robuxFor`, também no painel do ovo), Starter Pack 19, Pro Pack 135, +1/+2 Pet Equip 45/85, +20/+120 Storage 7/59, x3 Luck 105, Auto Rebirth 69, OP Auto Clicker 39, Auras 19/35
- **Training Areas na Store (vendidas):** `ReplicatedStorage.OrbitTraining.TrainingAreas` — Arcane x8 ⏣45, Void x30 ⏣135, Inferno x50 ⏣315, Celestial x75 ⏣810 (preços da referência, na ordem). Cards coloridos com botão verde de Robux; "OWNED" quando comprado; multiplicador lido ao vivo do Dummy. Compra real "SOON!" até criar os Game Passes
- **Pilares de arma §54/§55 (testado em Play):** regras de ordem/posse/estado em `ReplicatedStorage.OrbitTraining.WeaponShop` (servidor e cliente usam o mesmo). `StarterPlayerScripts.OrbitWeaponPillarsClient` pinta cada pilar por jogador: LOCKED (cadeado, preço cinza, brilho fraco, prompt "LOCKED" + "Buy the X first"), AVAILABLE ("N WINS", verde quando dá pra comprar, brilho pulsando), OWNED (prompt "EQUIP"), EQUIPPED (verde, sem prompt). Placa com NOME + RARIDADE (cor da raridade) + preço + bônus. Armas flutuam e giram devagar (desliga com Reduce Motion). E perto de um pilar compra/equipa e não dispara o Orbit Burst
- **Dummies vendidos na Store** mostram "REQUIRES N REBIRTHS • OR STORE" na placa
- **Fuse §67 (UI da referência, testado em Play com mouse):** ProximityPrompt "Fuse Machine / Fuse Pets" (E) na `FuseStation.PromptAnchor` abre o menu `Main.Fuse` (casca clonada do menu Pets: header laranja com o gato, X). Layout da referência: 4 slots (preenchidos com o pet + "+5%", vazios = círculo escuro com "+"), hastes e barra roxa de progresso, resultado Shiny no centro (silhueta até completar) + "SHINY", "+5% → +25%", "N more Dog to go!" / "Ready to fuse!", AUTO FILL (azul), botão cinza "n/4" que vira FUSE verde com 4/4, UPGRADE NOW ⏣99 INSTANT! (roxo, "SOON!"; `PetsConfig.FuseInstant`, grant pronto em `OrbitPurchaseGrants.fuseInstant`). Clicar num slot abre a lista dos seus pets. Abre já preenchido com o melhor pet; fecha sozinho se você se afastar. Regras: 4 iguais (não Shiny) → 1 Shiny com bônus x5 (`PetsConfig.ShinyMultiplier`, proposta), usa primeiro os desequipados, Shiny substitui o equipado mais fraco se for melhor; servidor confere distância (16 studs). Shiny: tom dourado, etiqueta SHINY, partículas no seguidor (`OrbitTraining.ShinySparkles`), revelação "FUSED!", salvo no export
- **Index (Inventory > INDEX, testado em Play):** mostra os 14 pets + o Shiny de cada (28), não descobertos em silhueta "???". +2% de **Power** por entrada (`PetsConfig.IndexBonusPerEntry`, proposta; "INDEX +% STRENGTH" da referência), só no treino. Botão mostra "INDEX +X%"
- **Menus abertos por outros scripts:** `GameUI.OpenMenuRequest:Fire("Nome")` (nil fecha)
- **Painel DEV:** botão "Pets x#" dá # cópias de um pet aleatório (para testar o Fuse)

- **Dano por contato (testado em Play 2026-11-10):** `OrbitBattleServer.checkContact` — encostar num mob vivo tira `Damage × 0,5` (cooldown 0,8 s por jogador) e manda `ContactHit` ao cliente; `OrbitEnemyClient` empurra o personagem ~5 studs com um `LinearVelocity` de 0,12 s (velocidade pura é anulada pelo Humanoid) e pisca vermelho
- **Botões do Stage 10:** Collect/Triple estavam dentro do `BattleRun.EndCliff` (frente em z −752); movidos 9,5 studs para frente, em cima do BossDais

- **Quests §92–93 (testado em Play 2026-11-10, com mouse):** `ServerScriptService.OrbitQuestService` (estado, contagem `add(player, kind, n)`, resgate, sequência, export/import já ligados no `OrbitDataServer`), config `ReplicatedStorage.OrbitTraining.QuestsConfig`, cliente `StarterPlayerScripts.OrbitQuestsClient`. Remotes `QuestSync`/`QuestAction`. Ganchos: inimigos/stages/BossKills (`OrbitBattleServer.strike`), ovos (`OrbitPetServer`), Free Gifts (`OrbitRewardsServer`), level ups e Rebirth (no próprio serviço). Bônus da sequência entra em `trainingMultiplier` (atributo `QuestStreakBonus`). Menu da referência: cards azuis, barra marinho → amarela → verde, selo "CLAIM!" pulsando no prêmio (card inteiro clica), concluídas vão para o fim, "Resets in", contador x/6, fogo da sequência + "Power", abas com destaque. Selo vermelho com a contagem no botão Quests do HUD. Ovo de recompensa usa `PetService.hatchFree` (só ovos de Wins) e a mesma revelação do Egg Terrace
- **Daily Rewards §95 (testado em Play com mouse):** menu `Main.Daily` (casca do Quests, ícone calendário), 6 dias em grade + Dia 7 grande dourado com "OP"; ovos mostrados em 3D (`OrbitTraining.EggModels`, cópias dos `TemplateEgg`). Hoje = borda verde + CLAIM! pulsando; resgatado = ✓ + CLAIMED; futuros escurecidos. Botão "Daily" no HUD com selo CLAIM!
- **Leaderboards §150:** `ServerScriptService.OrbitLeaderboardServer` preenche as 3 placas do Hub (avatar, nome, valor curto). Global via OrderedDataStore (`OrbitLB_*_v1`, valores grandes em log10); só grava quando o valor do jogador subiu. Sem DataStore → jogadores do servidor. Novo atributo `Playtime` (segundos, salvo no `OrbitDataServer`)

- **Pets/ovos novos (2026-11-10):** `ServerStorage._OrbitPetKit3` reconstruído (`require(...):buildAll()`): pets de `Templates.Animals` (mutações por tinta) e do pack "Eggs and animals" (Wolf, Bat, com skins reais); correção de giro por pet (`Yaw`). Ovos `EggModels/<Egg>/<Base|Gold|...>`: Studs `Eggs/BasicEgg` recolorido (Reflectance 0 — o 0.2 do pack embranquecia); Chaos = BatEgg. `EggTerrace/*/TemplateEgg` trocados e virados para +Z. Banner do Celestial Egg na Store desenha ovo e pets em 3D (`OrbitStoreClient`)
- **Botão Auras do HUD** refeito como clone do botão Pets (o antigo em backup)
- **Leaderboards** movidos para a grama ao lado dos ovos/armas (centro x 118, z 0, virados para -X); vegetação do lugar em backup
- **Painel DEV — TEST STAGE:** S1–S10 começam uma corrida direto no stage (S5 mini boss, S10 Skeleton King), Clear derrota o stage, Heal enche a vida (`OrbitBattleServer` evento `OrbitDevBattle`, só disparado pelo `OrbitDevPanel` depois do check de dev). Painel agora na direita, no meio da tela. Testado em Play com mouse

## In progress / shells (UI existe, sem lógica de servidor)
- Pets: falta ovos de Robux e x3 LUCK (precisam de Developer Products + ProcessReceipt + gate de PolicyService), "+" de slots/espaço (abre a Store, sem produto)
- Inventory/Titles, Store, Worlds, Boss Timer ("--:--"), botões de boost (x2 Power, Power/Wins Boost)
- Settings: só Reduced VFX funciona; Music/SFX não são lidos por nenhum script

## Broken or risky right now
- **P0 — Nada salva:** `OrbitDataServer` tem `SAVE_ENABLED = false`. Antes de ligar: compras de arma não checam `DataLoaded` (podem ser sobrescritas no load); lock próprio com timeout de 600 s em vez da lease do LihFolk `PlayerData`
- Sons `rbxassetid://107045675165118` e `105472898741879` sem permissão para esta experiência (aviso no console em Play)
- Rebirth ainda não salva (depende do P0 de persistência)
- `StarterGui.MainScreen` (UI do template Brainrot, 3.733 instâncias, Enabled=false) replica para todo cliente
- Nenhum `MarketplaceService`/`ProcessReceipt` no jogo

## Decisions (não reabrir sem evidência nova)
- **2026-11-16 (dono): usar sempre que der os assets de `ServerStorage.Templates.BrainrotGame_Assets_Pack`** (GeneralGame_Assets: GroupReward, Machines, Pads, Shops, SpinWheel, LeaderBoards, Signs, Gifts…; Theme_Assets; Shape_Models). Se não houver o item, construir o nosso usando os dele como base.
- **Estilo de UI (2026-11-22, dono): Studs UI Pack 2.** Toda UI nova ou refeita segue `UI_STYLE_STUDS_V2.md` (botão com lábio escuro, gradiente 2 cores, studs 0.20, listras, inner stroke, UIShadow, texto GothamSSm ExtraBold com cópia escura). Copiar só o estilo, manter nossos valores e ícones; nada dos botões do topo do template. Peças prontas em `ServerStorage.StudsV2Kit`.
- **Estilo do mapa (2026-11-13, dono): stud clássico do My garden.** Todo mapa novo ou mexida no mapa segue `MAP_STYLE_STUD.md` (Parts Plastic bloco, studs em todas as faces, paleta e receitas lá). Prints em `Referencias/map_style_mygarden/`.
- 2026-11-09: Persistência e qualquer sistema novo de dados/compras seguem `lihfolk-systems` (um único PlayerData, um único ProcessReceipt, remotes via Net)
- 2026-11-09: UI nova parte de `ServerStorage.GameUITemplate`; o que não existir lá é feito no mesmo estilo (skill `lihfolk-ui` / `stud-ui-clean-roblox`)
- 2026-11-09 (dono): §32 — vale o jogo: todos os objetos atacam e o dano total (`Damage × n^0.35`) é dividido entre as armas. Regra atualizada
- 2026-11-09 (dono): Stages e Dummies da regra são só a configuração inicial; o jogo terá mais. Regras §14/§34 atualizadas
- 2026-11-09 (dono): x2 XP não existe mais. Botão removido (cópia em `ServerStorage._Backup_2026-11-09_Rebirth`)
- 2026-11-09: números de Rebirth vivem só em `RebirthConfig` (vault: "formulas typed twice")
- 2026-11-09: não há modelos de pet nos templates; pets feitos no estilo de blocos do jogo pelo `_OrbitPetKit` (mesmo padrão do `_OrbitYardKit`). Trocar por modelos próprios = mesmo nome em `PetModels`
- 2026-11-09: quando Wins puderem ser compradas com Robux (x2 Wins, ×3 do estágio), ligar `PetsConfig.WinsArePaid = true` — ovos de Wins viram itens aleatórios pagos e o servidor recusa jogadores restritos (fail closed)

## Open questions (precisam de você)
- Pets: balanceamento dos bônus fica para a fase de balanceamento (dono, 2026-11-09) — inclui Shiny x5 e Index +2% por entrada
- Preços SEM referência (marcados "proposal"): Power Packs 19/49/199 (a referência mostra os botões de XP sem preço), Skip Rebirth (sem preço na referência — sem valor na config), VIP 199, Auto Train 99, x2 Power 149, x2 Wins 149, Chaos Egg 69, Auras Void 69 / Cosmic 135
- Training Areas: a referência vende x8 / x25 / x50 / x250; nossos Dummies vendidos são x8 / x30 / x50 / x75. Ajustar Void→x25 e Celestial→x250 para ficar 1:1? (balanceamento)
- "Special Mythic Pet ⏣359" da referência da Store ainda não existe (não há pet mítico definido)

- Skeleton King: não veio animação de ataque do Claude Design (só Walk). Se fizer uma no Animation Editor (rig `ServerStorage.SkeletonBoss`), dá para trocar as poses do código por ela

- Quests/Daily: metas e prêmios são proposta (QuestsConfig) — revisar no balanceamento. Faltam placas de Highest Stage / Rebirths / Boss Kills (§150)? (precisa de espaço no mapa)

## Armas 3º degrau (2026-11-11)
- Eclipse Chakram / Shadow Claw / Flame Scythe à venda no pódio de cima (preços proposta: 22K / 50K / 110K). Weapons.lua + pilares WeaponTerrace.<Id>.
- Pendente do dono: reimportar os 12 FBX de `assets/weapons/export/` (versão sem tremida) em `ServerStorage.BlenderWeapons` e rodar `require(game.ServerStorage._BlenderWeaponKit:Clone()).install()`.

## Dark Lord Aura (2026-11-11)
- Vitrine `Landmarks.DarkLordAura` (atrás dos ovos, x 74 z -39, Persistent) + `Auras.DarkLord` + kit `AuraEffects.DarkLord` + `OrbitAuraShowcaseClient` (veste o boneco com o avatar local) + prompt no `OrbitAuraServer`. Preço proposta 3M Wins.

## MODO TESTE LIGADO (2026-11-11)
- `ReplicatedStorage.OrbitTraining.Specials.TestMode = true`: E sem cooldown e funciona fora de batalha (só efeito, 16 studs à frente, sem dano; em batalha sem inimigo perto também); Dash 0,25 s. **Pôr `false` antes de publicar.**

## Upgrades (2026-11-12)
- Árvore funcionando: config `ReplicatedStorage.OrbitTraining.Upgrades` (nós, custos, Q/R do hex), servidor `OrbitUpgradeServer` (RemoteFunction `UpgradeAction`, WalkSpeed, FriendsInServer), cliente `StarterPlayerScripts.OrbitUpgradesClient`. Efeitos: Power em `OrbitTrainingServer.trainingMultiplier`, Crit em `Rules.gain(…, critMultiplier)`, Wins no `settle` do `OrbitBattleServer`, Luck no `roll` do `OrbitPetService`. Salva `data.Upgrades` no `OrbitDataServer`. Ícones Speed/Crit desenhados com Frames (PNGs em `assets/ui/icons/` para subir no Roblox se quiser). Backup da UI antiga: `ServerStorage._Backup_2026-11-12_Upgrades`.

## Do not touch
- `ServerStorage.SkeletonBoss` (rig original do chefe, ligado ao `RBX_ANIMSAVES` — para animar, arraste para o Workspace) e `ServerStorage.RBX_ANIMSAVES`.
- `ServerStorage.Templates` e `GameUITemplate` (fontes dos templates — copiar, não editar). `ServerStorage.StudsV2Kit` (peças da UI Studs V2).
- (2026-11-30: os backups antigos que estavam aqui — Auditoria 11-08, Rebirth/StoreRedo 11-09, PetsEggsBoards/QuestsDailyBoards/ContactAndPads/SkeletonBoss 11-10, ChainedAuraImport/UpperPodium 11-11 — e `SpawnLayoutBefore`, `TrainingYardOriginal`, `OriginalMapParts` foram excluídos a pedido do dono; continuam no histórico de versões do Roblox.)


## Ovos voxel novos (2026-11-12)
- 10 ovos simples, sem rosto, feitos com o pack lihfolk-stud-voxel (brick pipeline): BasicEgg, CrystalEgg, FrostEgg, BlossomEgg, LavaEgg, GoldenEgg, OceanEgg, GalaxyEgg, JungleEgg, CandyEgg.
- Script: `assets/eggs/voxel/eggs_voxel.py` (`build(name)` / `build_all()`, roda num Blender aberto sem mexer no .blend aberto).
- Saídas: `assets/eggs/voxel/out_<Egg>/<Egg>_rig.glb` (+ json, stud_mul.png) e `render/<Egg>_tex.png`.
- Importados no Studio (3D Importer, .glb) e guardados em `ServerStorage.VoxelEggs` (escala 0.32, Highlight preto `Outline`).
- No jogo (2026-11-12): NormalEgg=BasicEgg, ShockEgg=FrostEgg, ChaosEgg=LavaEgg, CelestialEgg=GalaxyEgg. `EggTerrace.<Egg>.TemplateEgg` e `OrbitTraining.EggModels.<Egg>/{Base,Gold,Emerald,Ruby,Diamond}` trocados; skins de mutação = casca `Tint` (cópia do mesh 1.5% maior, sem textura, cor da mutação, transparente). Preços e pets iguais.
- Os outros 6 (Crystal, Blossom, Golden, Ocean, Jungle, Candy) ficam em `ServerStorage.VoxelEggs` para mundos futuros.
- Backup dos ovos antigos: `ServerStorage._Backup_2026-11-12_VoxelEggs`.

## Abertura de ovos (2026-11-12)
- Reveal (`OrbitPetsClient`): ovos/pets com `SPACING = 10.5`; toda a UI some (ScreenGuis do jogo, CoreGui e Billboards dos Landmarks) e volta ao fechar.
- Texto "CLICK!": o jogador clica 3 vezes; cliques 1 e 2 balançam os ovos (mais forte no 2º), o 3º abre. Depois dos pets, um clique fecha (ou fecha sozinho em 2.6 s).
- Perto de um ovo, o atributo local `NearEgg` faz o `MenuController` esconder `HUD.Bottom` e `HUD.Right`.
- Painel do ovo 15% maior (`PANEL_BOOST = 1.15`).
- Backup dos scripts antes da mudança: `ServerStorage._Backup_2026-11-12_VoxelEggs`.

## Ovos, Free Gifts e Rebirth (2026-11-12)
- `PetsConfig`: pets com `Multiplier` (xN) e chances da referência; `formatMultiplier` / `formatOdds`. Chaos e Celestial têm `OpenCounts = {1, 3, 10}`. Faltam 3 pets (Chaos x50, Celestial x52 e x80).
- Painel do ovo: manchas de tinta (`OrbitTraining.UISplash`), "x1.5" + espada, "%" com 1 casa, OPEN 10 laranja, preço Robux em verde. Placas de preço Robux leem o config.
- Free Gifts: só ovos / x2 Strength / x2 Trophies (`PlaytimeRewards`), janela 840×570, slots montados pelo `OrbitRewardsClient`. Ovo de presente = `OrbitPetService.hatchGift` + reveal normal.
- Rebirth: `PowerPerRebirth = 1` (x1, x2, x3...).
- Backup: `ServerStorage._Backup_2026-11-12_EggsGiftsRebirth`.
- Terraço dos ovos (2026-11-12): ovos 14% menores e centrados no topo do pedestal; placa de preço refeita (selo SUPER OP / ULTRA OP em cima, ícone + preço embaixo, Robux em verde), 1 stud acima do ovo; nome do ovo na frente do pedestal. Placas antigas no backup `_Backup_2026-11-12_EggsGiftsRebirth.TerraceBillboards`.
- Dev (dono): abre Chaos/Celestial de graça (OPEN 1/3/10) enquanto os produtos Robux não existem. `OrbitPetServer` marca `IsDev` e usa `OrbitPetService.hatchDev`; os outros jogadores continuam vendo "SOON!".

## Store, placas dos ovos, pets vivos (2026-11-12, noite)
- Placas do terraço: preço 2.4 studs acima do ovo, selo SUPER OP / ULTRA OP separado (o `OrbitPetServer` agora só escreve no `Price.Frame.TextLabel`), nomes na frente do pedestal.
- Pets seguidores: todo pet balança/respira parado e rebola andando (`OrbitPetsClient`, pets sem ossos com o dobro de amplitude).
- Store (`OrbitStoreClient` + layout): janela 30% maior (`MenuScale` no MenuController), banner Celestial como a referência (pets 3D com xN e %, o mais raro em caixa dourada, botões 10 / 3 / 1 = 839 / 309 / 115 com SAVE 27% / 10%), título e selos com degradê brilhando, ovo balançando, sol girando, SAVE/NEW pulsando, zonas em cartões largos com o dummy real em 3D (`OrbitTraining.StoreModels`), Starter/Pro Pack com pet 3D. Backup `Store_before` em `_Backup_2026-11-12_EggsGiftsRebirth`.
- 3 pets novos feitos no Blender (`pets_world1b.py`): VoidReaper (Chaos x50), StarAngel (Celestial x52), AuroraBird (Celestial x80). FBX + `_Rig.luau` em `assets/pets/export`. Falta importar no Studio e ligar nos ovos.

## Pets dos ovos Shock / Chaos / Celestial refeitos no estilo stud-voxel (2026-11-12, noite — exportados, NÃO importados)
- Pedido do dono: os 3 ovos (menos o Normal) com 5 pets cada; refazer os pets que já estão neles, no formato dos pets do Normal Egg + o estilo do pack `lihfolk-stud-voxel` (skill instalada)
- `assets/pipeline/blender-cel-outline/pets_eggs.py` (reescrito): 4 tons por cor (L topo, M principal, S lados, D baixo), caixas escalonadas, traços grandes, outline preto, uma peça por osso. `blockpet.py` ganhou `STUD` (textura do stud quadrado do Roblox multiplicada 2×, projeção em caixa, stud = 0,5 stud; olhos, decalques e brilhos sem stud). Normal Egg continua sem studs (`STUD = None` por padrão)
- Shock: Imp, Rumblepaw, Cerbero, RockGolem, Angel (Withered Angel). Chaos: VampBat (= pet "Bat"), EvilWolf, CryptGolem, Hellhound, **VoidWidow (novo)**. Celestial: Griffin, Phoenix, **StarUnicorn (novo)**, **StarKitsune (novo)**, DarkDragon
- Export: `assets/pets/export_eggs/<Pet>.fbx` (textura 1024 embutida) + `_Rig.luau` + `_rig.json`; prévia `assets/pets/preview/eggs/v3_*.png`; conferido reimportando os FBX
- Próximo: dono importa os 15 FBX → DATA no `_BlenderPetRig`, rig para `ServerStorage.BlenderPets`, roster do `_OrbitPetKit3` com `Source="Blender"`, `PetsConfig` com os 3 pets novos (proposta: Chaos Bat 530 / EvilWolf 334 / CryptGolem 84 / Hellhound 42 / VoidWidow 10 x45; Celestial Griffin 530 / Phoenix 334 / StarUnicorn 84 x50 / StarKitsune 42 x75 / DarkDragon 10 x120), `buildAll()`, testar em Play
- **Atualização (2026-11-12, 22h):** o dono testou uma versão voxel/brick (malhas originais lidas do cache do Studio com `rbxmesh.py` e voxelizadas com `petvox.py`, saída em `assets/pets/voxel/`) e **não gostou**. Decisão: ficar com os pets chibi do `pets_eggs.py`, **sem textura de stud** (`USE_STUDS = False`), com mais detalhes e as cores reais das peças originais (Cerbero olhos vermelhos e presas, Rock Golem cristais teal, Crypt Golem pedra cinza + neon roxo, Hellhound espinhos laranja, Phoenix marrom com chamas, Griffin asas cinza com faixa marrom, Dark Dragon asas de couro bege e olhos teal). Exportados de novo em `assets/pets/export_eggs/` (15 FBX), prévia `assets/pets/preview/eggs/v4_*.png`. `petvox.py`/`rbxmesh.py` ficam como ferramenta (ler malhas do cache), não usados nos pets

## Pets dos ovos Shock / Chaos / Celestial NO JOGO (2026-11-13)
- Versão final = chibi com forma própria por pet (pets_eggs.py; Cerbero com 3 cabeças, Dark Dragon wyvern, Phoenix asas em V, Evil Wolf sentado, Crypt Golem gorila...). Dono importou os 15 FBX; rigados com `_BlenderPetRig` (DATA dos 15 incluída, erro de ajuste 0) e guardados em `ServerStorage.BlenderPets` (Bat do Chaos = modelo `VampBat`)
- `_OrbitPetKit3` roster: os 15 com `Source = "Blender"` (sem Yaw), `buildAll()` rodado. `PetsConfig`: novos VoidWidow (Mythic x50, Chaos 1%), StarUnicorn (Legendary x52, Celestial 8.4%), StarKitsune (Mythic x80, Celestial 4.2%); cada ovo com 5 pets
- `OrbitPetsClient.boneTransform`: novo ramo `HeadL/HeadR` (cabeças laterais do Cerbero balançam com ritmo próprio); os outros ossos novos (Horn, TailL/R, HandL/R, Crown) já tinham animação. Testado em Play: seguem o jogador, sem erros
- Backup: `ServerStorage._Backup_2026-11-13_EggPets`
- Pendente: ícones da Store (ovo, Starter Pack, Pro Pack) - os ícones que o dono importou não aparecem no place (Asset Manager), faltam os IDs. Os ícones dos pets no card do Celestial Egg da Store (Pet1-5) ainda são imagens dos pets antigos. Texturas de mutação dos pets Blender ainda não feitas

## Nametags (UIverse Nametag Kit, 2026-11-13)
- Kit de terceiros (UIverse) revisado: sem require por id/loadstring; HttpService só JSON/GUID; remote `TagAdmin` validado no servidor (cargo checado no servidor, Owner não pode ser dado/alterado, nomes filtrados com TextService)
- Instalado: `ReplicatedStorage.OverheadTags` (TagConfig + TagAdmin), `ServerScriptService.OverheadTagServer`, `StarterPlayerScripts.OverheadTagClient`, `StarterGui.RolesPanel` (tecla H). Resto do kit (READ ME + cópia) em `ServerStorage.Templates.UIverse Nametag Kit`
- Mudança nossa: `Config.DefaultRole = "Member"` + 2 linhas em `configRole` (OverheadTagServer): quem não tem cargo mostra MEMBER (o kit original dava Member só por grupo, GroupId = 0)
- Tags básicas: OWNER (dono do jogo, automático), DEVELOPER, ADMIN, STAFF, YOUTUBER, MEMBER. Dar cargos: tecla H (painel) - Owner dá qualquer um, Admin dá Staff/YouTuber/Member. Bandeira e microfone DESLIGADOS (`ShowCountry = false`, `ShowMic = false`, 2026-11-13): só nome + título. Futuro: sincronizar o título com os títulos ganhos no jogo
- Testado em Play: TagRank=Owner, país BR, painel responde. Cargos salvam em DataStore (OverheadTagRoles_v1 / OverheadTagCustom_v1) - no Studio só salvam com "Enable Studio Access to API Services"

## Sons do jogo (2026-11-13) — testado em Play
- Objetivo do dono: o jogo inteiro focado em dopamina/satisfação. Sons da comunidade (Creator Store), escolhidos por mim; o dono escuta e pede trocas. Ids reais vindos da busca (nenhum inventado); todos carregaram (Success) em Play.
- `ReplicatedStorage.OrbitTraining.OrbitSFX` (ModuleScript, só cliente): tabela `DEFS` (nome -> ids, volume, pitch, cooldown, vozes, `maxLength`, `source`). **Trocar um som = trocar o id ali.** Buses `SoundService > Master > SFX / UI / Music / Ambience` (criados em runtime), round-robin sem repetir take, jitter de pitch, cooldown, limite de vozes, corte com fade em arquivos longos, preload.
- `StarterPlayerScripts.OrbitSFXClient`: TrainingFX (ClickGain com escada de pitch por combo + brilho a cada 10 cliques; Throw/BattleThrow swing; Hit/BattleHit impacto; ContactHit; Special cast+boom; WinsCollected reward + chuva de moedas; NewBest; DummyUnlocked; WeaponNotice; TextNotice), RewardClaim, atributos Level (level up) e Rebirths (fanfarra), inimigos/boss pelo relógio do servidor (Swing/Slam/Spin, até 140 studs), "kill pop" quando inimigo some na batalha, todos os GuiButtons (clique + hover; atributo `NoSFX` desliga) e janelas de `GameUI.Main` abrindo. Ações de outros jogadores a 35%.
- `OrbitPetsClient`: ovo sacode com pop subindo de tom a cada clique, crack com confete, sting pela raridade (Common/Uncommon chime, Rare+ success, Legendary+/mutação fanfarra), Fuse com fanfarra. Backup em `ServerStorage._Backup_2026-11-13_SFX`.
- Ids por ação: ver `source` em cada def do OrbitSFX. Licenciados Roblox (APM/ProSoundEffects): Chime, Rebirth (Victory Fanfare Sting), Fanfare (Top Prize), BossSpin, UIClick (Roblox). O resto é upload da comunidade (direitos não verificáveis — o dono aceitou).
- Sem música de fundo ainda (bus Music existe).

## Sons trocados pelos do +1 Mine Per Click (2026-11-13, pedido do dono) — testado em Play
- O dono pediu para usar os sons do jogo "+1 Mine Per Click" (arquivo aberto no Studio, cópia SaveInstance). Só os ids de som foram reaproveitados, nenhum código. Os sons de susto do anticheat dele NÃO foram usados.
- `OrbitSFX.DEFS` agora usa: Pop 6586979979 (clique de treino, botões a 1.3x, hover, moedas, ovo), Training Hit 4088521402 (acerto no dummy; crítico = mesmo som mais alto), Hit 128981695210487 (acerto na batalha), Swoosh 9557857801 (swing/especial/boss, grave), Sound/slap 9117969687 (encostar), Impact 138533090376585 (especial, slam), Break 140558324601866 (inimigo morto, ovo quebrando), Purchase 1210852193 (Wins coletados, equipar), Confetti 7933571710 (chime/combo), Levelup 117945572498547, Rebirth 4612386064, Sucesss 1 17417730290 (novo recorde, dummy desbloqueado), Godly 4246396102 (pet Legendary+/mutação, Fuse), Notification 15884199061, Error 9066167010 (recusas: NEED/LOCKED/NOT/CAN'T/NO).
- Música de fundo nova: `SFX.startMusic()` alterna Theme 1 (1838583566) e Theme 2 (1840384241), APM, no bus Music (como o Mine faz). Volumes = os do Mine; buses SFX/UI/Music = 1.
- Todos os 17 ids carregaram no nosso universo. Versão anterior (sons da comunidade) em `ServerStorage._Backup_2026-11-13_SFX_v1`.
- **Ajuste do dono (2026-11-13):** música TIRADA (`SFX.Music = {}`; o estilo não combina). Clique = sempre o mesmo Pop, pitch fixo 1.0, sem escada de tom e sem brilho de combo; crítico = `ClickCrit` (mesmo Pop a 1.2x, levemente diferente). Vale para clique, auto-clique e acerto no dummy. Não reintroduzir variação no clique.

## Level up, montanhas em xadrez, sem sombras (2026-11-13) — testado em Play
- Level up: som "XP do Minecraft" (88387457337661, "[minecraft] XP gain", comunidade, pedido do dono) + empurrão sutil da câmera para frente e volta (1.6 studs, 0.12 s ida / 0.38 s volta, `BindToRenderStep` depois da câmera, não mexe no FieldOfView dos menus). Cooldown 2 s: subir vários níveis de uma vez faz 1 animação só. Em `OrbitSFXClient` (`levelZoom`).
- Montanhas do Hub (`Hub.Terrain`, 634 partes, tudo exceto CheckerboardGround): xadrez de 4 studs igual ao chão/caminho via `Texture` "Checker" (imagem 79331581842884, do decal 94612438094040 "Customizable 2x2 Checkerboard Pattern Transparent"), 8 studs/tile, preto a 84% de transparência, faces Top/Front/Back/Left/Right (3.170 Textures). Para tirar: apagar os filhos "Checker". BattleRun não foi mexido.
- Sombras: `Lighting.GlobalShadows = false` (pedido do dono: sem sombras no jogo todo).

## Inventário (Items) funcionando — armas + poções (2026-11-13) — testado em Play
- Pedido do dono: inventário com todas as armas e as poções de boost, layout de cards igual à referência "My Eyes" (card colorido por raridade, nome, ícone, multiplicador, botão), mantendo a aba Titles ao lado (não mexida).
- UI: `GameUI.Main.Inventory.ItemsPage` refeita: sub-abas WEAPONS / POTIONS, `Grid` (ScrollingFrame, UIGridLayout 4 por linha, cards 200x212), `CardTemplate`, `ActiveBoosts` (timer dos boosts ativos), `Empty`. CLEAR ALL escondido; EQUIP BEST funciona (só na aba Weapons). Backup da UI antiga e dos scripts em `ServerStorage._Backup_2026-11-13_Inventory`.
- Armas: as 13 em ordem de preço; ícone 3D (ViewportFrame com o modelo de `OrbitTraining.<Id>`), "x1.2 Power" + raridade/dano. Botões: EQUIPPED (azul), EQUIP (verde), "60 WINS" (laranja = comprar, mesma regra do Terrace: precisa da anterior), LOCKED (cinza, ícone escuro). Comprar/equipar agora também pelo inventário.
- Poções (`ReplicatedStorage.OrbitTraining.Potions`): Power3/6/12 e Wins3/4/8 (x2 por N minutos). Contagem em atributo `Potion_<id>`. USE soma os minutos no timer do boost (`RewardPowerBoostUntil`/`RewardWinsBoostUntil`, acumula). Ícone = frasco desenhado com Frames (cor por boost) + ícone do boost. Badge "x3" = quantidade. Só aparecem poções que você tem.
- **Free Gifts: os prêmios de boost agora viram poção no inventário** (antes ativavam na hora). Mensagem: "x2 POWER POTION · 3 MIN".
- Servidor: `ServerScriptService.OrbitWeaponService` (regra única de compra/equipar, usada pelo Terrace e pelo inventário), `OrbitPotionService` (grant/use/export/import, salvo em `data.Potions` no OrbitDataServer), `OrbitInventoryServer` (remote `InventoryAction`: "Equip", "EquipBest", "Use"; rate limit 0.25 s; sem troca de arma em batalha).
- Outros scripts podem abrir uma aba: `Inventory:SetAttribute("InventoryTab", "Potions")`.
- Falta: comprar poções na Store (não existe ainda), sistema de títulos (aba continua como template).

## HUD, Offline Earnings, 4 poções, crit, Store (2026-11-13) — testado em Play
- Topo: texto "Next BOSS fight" + SKIP removidos (`MenuController`: `hud.Top.Visible=false`).
- **Offline Earnings** (`GameUI.Main.OfflineEarnings`, `OrbitOfflineClient`, lógica em `OrbitTrainingServer`): `OrbitDataServer` grava `LastOnline` e no load seta `OfflineSeconds`; o servidor calcula `OfflinePower` = segundos (máx `Rules.Offline.MaxHours` 8h, mín 2 min) x 1 clique/s x multiplicador de treino atual sem boost x2. Claim = `Progression.grantPower` (sobe Level). Claim x2 = Developer Product (`Rules.Offline.DoubleProductId = 0` → botão mostra SOON!). Fechar a janela também dá o Claim normal. Só funciona de verdade quando `SAVE_ENABLED = true` (teste: setar `OfflineSeconds` no servidor).
- **Poções = artes do dono**: strpot 134895522823516 (x2 Power, "Strength Potion"), troppot 113232625193245 (x2 Wins, "Trophy Potion"), luckypot 82203461342756 (x2 Egg Luck), mutpot 98784135454333 (x2 Mutation). Boosts novos `RewardLuckBoostUntil` / `RewardMutationBoostUntil` aplicados em `OrbitPetService` (luck: pesos raros x2; mutation: chance de cada mutação x2). Toda recompensa de boost (Free Gifts, quests, daily rewards) vira poção no inventário. Quests mudadas: "Open 5 eggs" (diária) = Lucky Potion 10 min, "Open 30 eggs" (semanal) = Mutation Potion 15 min (antes: Normal Egg). Ícones das recompensas = as poções.
- **Crit**: `Rules.gain(..., critChance)`; chance = 5% + nós "Crit Chance I/II/III" (+1/+2/+3%, novos no Upgrades, depois de Crit I, posições Q0 R2-4). HUD: `OrbitStatsClient` mostra só os stats que você tem (Crit Chance sempre; Crit Damage, Power, Wins, Luck, Walk Speed, Friend Boost aparecem quando compra o nó). Labels antigos CritDamage/CritChance escondidos.
- **Store** (`OrbitStoreClient`): Celestial Egg = arte "galaxy egg" 81872878660592 (balança), botões de preço e "10 Eggs" não se sobrepõem mais; Starter Pack = arte 121625372007270, Pro Pack = 103916007949000 (no lugar dos pets 3D); Training Areas = só o boneco do dummy, colorido, de frente (StoreModels refeitos com as partes `DummyFigure`; silhuetas antigas em `ServerStorage._Backup_2026-11-13_Inventory.StoreModels_silhouettes`), texto "x8 POWER".
- **Ajustes Store/Offline (2026-11-13, 2ª rodada):** Claim x2 com brilho suave (faixa de luz passando + contorno pulsando, só com a janela aberta; hover/press = OrbitButtonFX). Botões do Celestial Egg mais estreitos com espaço entre eles (112 px, centros 281/412/543). Ícone "Starter pet"/"Premium pet" = recorte do pet da arte do pack (`PerkPet`). Cards de Training Areas no layout da referência (título, "x8" grande, botão de presente roxo `Gift` = SOON + botão de preço, modelo à direita dentro do card) — ícone/arte definitiva o dono vai gerar depois. Seção Boosters da referência NÃO foi adicionada (não existe no jogo por enquanto).

## Battle Run com 18 estágios e temas a cada 4 (2026-11-13) — testado em Play
- Pedido do dono: 18 áreas, tema muda a cada 4 estágios, estilo das referências (Referencias/Mapa) em studs. Temas: 1-3 campo (original), **4-7 deserto/costa** (areia + paredões de pedra azul, âncoras, barcos, caixotes, postes, cactos), **8-11 neve** (neve + paredões roxo-cinza com topo branco, fogueiras, pinheiros nevados, gelo, cercas), **12-15 void/cristal** (roxo, cristais neon rosa/ciano com luz, lanternas, árvores roxas), **16-18 castelo** (pedra lilás clara, tapete vermelho com borda dourada, estandartes, estátuas de cavaleiro, braseiros, suportes de armas).
- Stages 11-18 clonados (11-14,16,17 de Stage09; 15 de Stage05 = mini boss com Slam; 18 de Stage10 = boss final "Skeleton Emperor", SkeletonKing). Espaçamento 64.68 studs; EndCliff movido para o fim. Configs novas em `OrbitBattleRules.Stages[11..18]` (PROPOSTA: ~x1.4 por estágio, Reward 200→2800, RecommendedPower 1150→14000). Stage 10 continua boss.
- Tema aplicado por `ServerStorage.StageThemeBuilder` (`apply(stage, theme, seed)`; `themeFor(n)`): recolore chão/xadrez/caminho/paredões, coloca Checker nos paredões (todas as fases), remove flores/pedras/BanksAndRidges e põe props em `Scenery.ThemeProps` (Parts Plastic + Studs, CanCollide off).
- **Barreiras**: GateVisual agora 70 x 29 studs (de paredão a paredão, altura das montanhas), blocos "Soil/GrassLip" do portão removidos; texto "STAGE N / RECOMMENDED" a y=19 (metade de cima), "LOCKED" logo acima (y≈24). Corrigido bug: Signs dos estágios 7-9 estavam presos (Adornee) no portão do estágio 6.
- Backup do BattleRun antigo: `ServerStorage._Backup_2026-11-13_BattleRun18`.
- Falta: painel DEV só tem botões S1-S10; ícones/textos de quests que citam "Stage 10" continuam.
- **Ajuste 2 (2026-11-13):** cada fase 25% mais comprida (80.85 studs), Stage 18 com 2.5x o tamanho original (o dobro de uma fase nova, ~162 studs; boss no meio; props duplicados). Barreiras no tamanho da referência: painel 42 x 16 azul translúcido com placa rosa atrás do texto, encaixado entre dois blocos de montanha (`Gate.GateWall`, cor do tema da fase de trás, com xadrez); "LOCKED"/"COMING SOON" removidos (LockSign apagado). Pads de Wins logo antes da próxima barreira, x ±12, com o texto pequeno do lado de fora (como na referência). Backup da versão anterior: `ServerStorage._Backup_2026-11-13_BattleRun18_v1`.

## Placas de Wins, roleta do Free Gift, balanceamento dos treinos (2026-11-13) — testado em Play
- Placas Collect/Triple de todos os estágios giradas 90° (de frente, eixo longo em Z), em x = ±16, z = próximo portão + 7. Placa "RewardSign" 6,5×1,7 com ícone de troféu (`85191169051998`) à esquerda e texto "+X Wins" alinhado à esquerda (Detail escondido). `OrbitStageClient` escreve "+N Wins".
- Roleta estilo caixa de CS:GO ao pegar um Free Gift (`OrbitRewardsClient.playSpin`): faixa roxa translúcida na tela toda, título "REWARD ???" vermelho, linha branca com seta amarela, 46 itens sorteados pelos pesos do tier, o prêmio real (já sorteado pelo servidor) no item 40. Giro de 4,6 s (Quint Out) com clique a cada item, som Reward no fim, item vencedor cresce, título vira a mensagem do prêmio, some após 1,3 s. Ovo = egg do jogo em viewport + nome colorido + "EGG"; boost = poção + "x2" verde + "STRENGTH 6min"/"WINS 4min". Fecha o menu antes (`OpenMenuRequest:Fire(nil)`).
- `OrbitRewardsServer`: a revelação do ovo (PetSync "Hatched") agora espera 5,8 s, para tocar depois da roleta.
- Treinos (referência do dono): Basic x1,5 grátis · Iron x3 rebirth 2 · Boxing x5 rebirth 5 · Crystal x8 rebirth 9 · Energy x11 rebirth 14 · Arcane x25 R$29 · Void x50 R$215 · Inferno x100 R$899 · Celestial x250 R$1999. `TrainingAreas` com esses preços. Áreas pagas também liberam por rebirth 20/30/45/60 (proposta minha, a referência só mostra Robux).
- Placa dos bonecos: só "x3 Strength" na cor do boneco + ícone de rebirth (`73900694489568`) e o número (branco travado, verde liberado); áreas pagas mostram ícone Robux + preço (ou OWNED). x1,5 sem requisito. Estrutura `Display.Sign.Title` + `Sign.Req.Icon/Amount`; `Subtitle` escondido; `OrbitDummyLocks.setSign` atualiza.
- Ainda NÃO mudados (referência deixada pelo dono): inimigos, mapas, preço de armas e pets.
- Backup: `ServerStorage._Backup_2026-11-13_Spin` (RewardsClient/Server, DummyLocks, TrainingAreas, TrainingYard).

## Quests da referência, confete de recompensa, Power Packs por estágio, Daily atual (2026-11-13) — testado em Play
- **Quests** (`QuestsConfig`, referência `Referencias/Balanceamente`, imagens 190324/190333/190340). Diárias: Play 15 min → Strength Potion 10m · Use 25 specials → Lucky Potion 10m · Rebirth 1 times → Trophy Potion 5m · Earn 2K wins → Shock Egg · Defeat 200 enemies → Mutation Potion 10m · Clear 45 stages → +1K Wins. Semanais: Do 25 daily quests → 3x Chaos Egg · Defeat 150 bosses → Strength Potion 60m · Train 120 min in a zone → 3x Lucky Potion 30m · Rebirth 12 times → 10x Trophy Potion 30m. Valores de troféu escalados para a nossa economia (referência: 600K/500K troféus; inimigos 400 → 200 porque temos ~5 por estágio).
- Tipos novos contados no servidor: `Specials` (Orbit Burst em batalha, `OrbitBattleServer`), `Bosses` (estágio Boss ou de 1 inimigo = mini boss), `WinsEarned` (aumento de `LifetimeWins`, ignorado enquanto `DataLoaded == false`), `TrainMinutes` (minutos com atributo `TrainingDummy`), `DailyQuests` (cada diária resgatada). Recompensa aceita `Count` (N poções / N ovos, badge "xN").
- **Sensação de recompensa** (`OrbitQuestsClient.celebrate`): ao resgatar quest ou Daily → som Reward + Fanfare, confete saindo dos dois cantos de baixo (70 pedaços coloridos, ScreenGui `RewardConfetti`) e brilho dourado no personagem (Highlight + PointLight + faíscas, ~1 s).
- Cards de quest com ovo mostram o modelo 3D do ovo.
- **Daily Rewards** com recompensas atuais: D1 Strength Potion 10m, D2 +250 Wins, D3 Lucky Potion 10m, D4 Shock Egg, D5 Trophy Potion 15m, D6 Mutation Potion 15m, D7 Chaos Egg (OP).
- **Power Packs** (botões abaixo da barra de level, `PowerPacks`): baseados no ESTÁGIO, não no level. Base = RecommendedPower do próximo estágio (atributo `PowerPackBase`, setado pelo `OrbitBattleServer` a partir de `HighestStage`). Small 1x, Medium 5x, Large 25x. **Preços (não mostrados na UI): 6, 29 e 115 Robux**, da esquerda para a direita. ProductId = 0 (falta criar os Developer Products). `OrbitPurchaseGrants.powerPack` usa a mesma base.
- Barra de level: fundo 30% transparente (era preto sólido) e altura 46 (era 40); ícone 42.
- Backup: `ServerStorage._Backup_2026-11-13_QuestsPower` (QuestsConfig, QuestService, BattleServer, QuestsClient, XPBar).

## Ajustes: som suave, Free Gifts infinitos com presente pulsando, ovos novos na UI, avisos de arma (2026-11-13) — testado em Play
- Som de recompensa: `OrbitSFX.Reward` e `Success` agora = sino suave 103516326607012 ("mixkit-achievement-bell", Creator Store, grátis). `celebrate` toca só esse sino (sem Fanfare). `OrbitSFXClient` não toca mais Success+Chime nos avisos de quest/daily/streak nem no RewardClaim (a roleta toca o sino quando para).
- Free Gifts: sem `Limit` (infinitos; `OrbitRewardsServer` só desconta se o tier tiver Limit). Texto "x/x left" escondido. Caixa de presente pulsa e balança sempre (mais forte quando dá para pegar).
- Ovos na UI = modelos novos do Egg Terrace: pasta `ReplicatedStorage.OrbitTraining.EggIconModels` (cópia limpa do `TemplateEgg` de cada ovo). Usada pelo Free Gifts, roleta, Quests e Daily; `EggModels` (voxel antigo) continua só para a revelação de hatch e como reserva.
- Comprar/equipar arma: só o texto "X EQUIPPED" sem o card de fundo (`MenuController`, WeaponNotice terminando em " EQUIPPED"). Usar a habilidade da arma (Orbit Burst) não mostra mais texto nenhum.

## Inimigos novos por bioma + barras de vida da referência (2026-11-13) — testado em Play
- Referência: `Referencias/Inimigos/inimigos images.md` (15 prints). Inimigos agora são bonecos R6 blocados montados com peças (estilo voxel/cartoon, contorno preto por Highlight), um visual por inimigo: `ReplicatedStorage.OrbitTraining.MobStyles` (tabela de peças por estilo; trocar cor/acessório = editar ali).
- Elenco (`OrbitBattleRules`, bloco ROSTER no fim; mesmos HP/velocidade/dano por posição): campo 1-3 Goblin Brute / Goblin Shaman / Hobgoblin (elite) · deserto 4-7 Bandit / Raider / Outlaw (elite), Stage 5 = Outlaw King · neve 8, 9, 11 Barbarian / Berserker / Clan Chief (elite) · Stage 10 = Skeleton King (mantido) · void 12-14 Hooded Assassin / Lantern Stalker / Lantern Warden (elite), Stage 15 = Executioner · castelo 16-17 Knight / Blood Knight / Elite Knight / Crimson Commander (elite) · Stage 18 = Archmage (antes Skeleton Emperor; VisualScale 2.4).
- `StarterPlayerScripts.OrbitMobClient`: monta e anima localmente (andar, respirar, golpe, slam, spin, círculo de aviso, flash branco ao tomar dano, "pop" ao morrer). `OrbitBattleServer`: elites e chefes com Slam (menos o Skeleton King) usam as regras do Captain (spin, dano por Level); atributo `BossBar` no inimigo de estágio Boss ou de 1 inimigo.
- `StarterPlayerScripts.OrbitEnemyBarsClient`: barra sobre a cabeça igual à referência (nome branco + pílula verde com o HP; elites/chefes pílula vermelha "HP/Max") e barra grande vermelha no topo da tela para o chefe ("BOSS", nome à esquerda, "HP / Max" à direita, pedaço claro que some atrás do dano), logo abaixo do cabeçalho da batalha. A barra antiga do `OrbitBossClient` foi desligada.
- Soldier/Captain continuam em `BossModels` (não usados nos estágios). Backup: `ServerStorage._Backup_2026-11-13_Enemies`.

## Ajustes: volume, clique em todo lugar, barra de chefe em studs, esqueletos no void (2026-11-13) — testado em Play
- Volume geral ~40% mais baixo: `OrbitSFX.MasterVolume = 0.6` (grupo `SoundService.Master`; um botão para todos os sons).
- Clique dá Power em qualquer lugar: tirada a trava de Battle Run no `OrbitClickClient.canClick`, no `TrainClick` e no auto clicker do `OrbitTrainingServer` (nas áreas de treino o clique já funcionava).
- Barra do chefe no topo em versão stud (textura de stud quadrado 70699239093270 em cima do vermelho e do fundo), "BOSS" itálico; sem lista de itens (o jogo não tem drops).
- Esqueletos de volta, nas fases void (12-15, roxas/sombrias): Skeleton Soldier (modelo Soldier) + Hooded Assassin + Lantern Stalker, elite Skeleton Captain (12-13) / Executioner (14), Stage 15 = Skeleton King (scythe, alcance 7). Stage 10 (neve) agora = Clan Chief (como na referência), elite da neve = Clan Champion. Stage 18 continua Archmage.

## STAGE CLEAR em texto, 3 esqueletos, card x2 Strength empilhável (2026-11-13) — testado em Play
- "STAGE CLEAR!" só texto (dourado, pop + sobe e some): `StarterPlayerScripts.OrbitStageClearClient` (ouve `StageClearReward`); o card do `MenuController` para esse aviso foi tirado.
- Os 3 rigs de esqueleto nas fases void: Skeleton Soldier (Soldier), Skeleton Guard (Captain tamanho normal, mob comum) e Skeleton Captain (Captain elite) nos estágios 12-13; Stage 14 elite = Skeleton Lord (rig SkeletonKing a 0.62); Stage 15 boss = Skeleton King.
- Card "X2 Strength / ONLY 3" no HUD direito (espada grande balançando, igual à referência): cada compra dobra a força de treino (x2, x4 … x1024 = 10 compras) e o preço triplica (3, 9, 27, 81 … 59.049). `OrbitTraining.StrengthBoost` (regras), `OrbitStrengthBoostServer` (remote `StrengthBoostAction`; sem Developer Product ainda: só o dono compra de graça para testar, os outros veem COMING SOON), atributo salvo `StrengthBoostLevel` (OrbitDataServer), multiplicador no `trainingMultiplier`. Backup do HUD antigo: `_Backup_2026-11-13_Enemies.HUDRight_before`.

## Popups de clique, card x2 menor, compra = só texto + confete (2026-11-13) — testado em Play
- Clique para farmar: a espadinha "+N" aparece num lugar aleatório no meio da tela (como no treino), não onde clicou (`OrbitClickClient`).
- Card X2 Strength de volta ao tamanho original (186×70, espada 64 no canto superior direito).
- **Regra do dono (repetida várias vezes): compra NÃO mostra card/janela.** Evento `TrainingFX "PurchaseSuccess"` → `OrbitQuestsClient` mostra só "PURCHASE SUCCESSFUL!" + o item em texto, confete dos cantos, sino e brilho no personagem. Usado por: x2 Strength (`OrbitStrengthBoostServer`), aura (`OrbitAuraServer`), área de treino (`OrbitPurchaseGrants`). Toda compra nova deve usar esse evento.

## Balanceamento do World 1 pela referência (2026-11-13) — testado em Play
Fonte: `Referencias/Balanceamente` (placas dos estágios, pads de Wins, terraço de armas, dummies) e `Referencias/Inimigos` (vida de cada inimigo). Regra do dono: os Wins dos pads na frente da barreira N+1 são do estágio N. Tabela em `OrbitBattleRules.Stages` ([P] = proposta mantendo a razão da referência, vida ~15-25x a força recomendada).

| Estágio | Força recomendada | Wins (Collect / x3) | Inimigos e vida |
|---|---|---|---|
| 1 | 10 | 1 / 3 | 3 Goblin Brute 668 |
| 2 | 50 | 3 / 9 | [P] 3 Goblin Brute 1.4K + Goblin Shaman 1.6K |
| 3 | 500 | 10 / 30 | 3 Goblin Shaman 4.67K + Hobgoblin (elite) 11.21K |
| 4 | 1.5K | 25 / 75 | 3 Raider 40.13K |
| 5 | 10K | 50 / 150 | 3 Bandit 296.41K (não é mais mini boss) |
| 6 | 50K | 100 / 300 | 2 Bandit 768.29K, Raider 704.27K, Outlaw (elite) 1.08M |
| 7 | 250K | 250 / 750 | [P] 2 Bandit 6.25M, Raider 6M, Outlaw 9.5M |
| 8 | 1.5M | 500 / 1.5K | Barbarian 27.01M + 3 Berserker 29.26M |
| 9 BOSS | 10M | 1K / 3K | Clan Chief 203.45M + 2 Berserker 120.22M + 2 Barbarian 110.97M |
| 10 | 75M | 2.5K / 7.5K | [P] 2 Barbarian 1.6B, 2 Berserker 1.72B, Clan Champion 2.6B (não é mais boss) |
| 11 | 500M | 5K / 15K | [P] 2 Barbarian 7.99B, 2 Berserker 8.65B |
| 12 BOSS | 3B | 10K / 30K | Executioner 74.10B + 3 Lantern Stalker 41.88B |
| 13 | 15B | 25K / 75K | 4 inimigos 281.35B (Skeleton Soldier x2, Hooded Assassin, Skeleton Guard) |
| 14 | 48B | 50K / 150K | Skeleton Soldier 872.16B, Skeleton Guard 944.84B, Lantern Stalker 872.16B, Skeleton Lord 944.84B |
| 15 BOSS | 155B | 100K / 300K | Skeleton King 2.77T + Skeleton Captain 2.00T + 2 Skeleton Soldier 1.84T |
| 16 | 500B | 150K / 450K | [P] 2 Knight 9.4T, Blood Knight 9.4T, Elite Knight 10T |
| 17 | 1.6T | [P] 300K / 900K | [P] Knight 30T, Blood Knight 30T, 2 Elite Knight 32T, Crimson Commander 45T |
| 18 BOSS | [P] 5T | [P] 750K / 2.25M | Archmage 294.23T |

- Bosses a cada 3 estágios a partir do 9 (como na referência): só o boss tem a barra vermelha do topo (`IsBoss`), os outros mantêm a barra em cima da cabeça. Estágios 5 e 10 ganharam 5 spawns (cópia do layout dos estágios 4 e 9).
- Armas = terraço da referência ("+N Strength" por acerto, preço em Wins): Rusty Knife +1 grátis · Karambit +2 / 1 · Twin Dagger +5 / 5 · Heavy Knife +10 / 25 · Small Axe +25 / 100 · Kunai +60 / 250 · Curved Saber +150 / 750 · Flame Orb +400 / 2K · Energy Blade +1K / 5K · Void Orb +3K / 15K · Eclipse Chakram +8K / 50K · Shadow Claw +22K / 250K · Flame Scythe +60K / 1.2M (referência: Skip R$395, ainda não criado).
- Dano na batalha = Força (Power) x aura x (órbitas^0.35 por volley, a cada ~0.52 s). Arma, rebirth e pets NÃO multiplicam o dano de novo (já multiplicam a força treinada) — senão a força recomendada não significaria nada.
- Mantidos: dummies da referência (x1.5 grátis, x3 R2, x5 R5, x8 R9, x11 R14, pagos x25/x50/x100/x250), rebirth = +x1 de força por rebirth, Level do rebirth 10 + 5 x rebirths, curva de Level 75 x 1.2^(L-1).
- Simulação (jogador perfeito, sem pets/boosts/compras): estágio 5 ~9 min, estágio 10 ~31 min, estágio 15 ~1h45, estágio 18 ~3h20 com ~24 rebirths; jogador real ~2-3x isso. Na força recomendada exata o estágio 1 leva ~1:40 (como na referência, 3 brutes de 668 com 10 de força); com 2-3x a força cai para ~30-50 s.
- Backup: `ServerStorage._Backup_2026-11-13_Balance` (BattleRules, BattleServer, Weapons, InventoryClient, WeaponService, spawns antigos dos estágios 5/10).

## Habilidades (E): som próprio por arma + mira automática (2026-11-16) — testado em Play
- Pedido do dono: "todas as armas tem o mesmo som quando usam habilidade e algumas ainda o som nao combina com o impacto da arma" + "no estagio as habilidade mirem automaticamente nos inimigos igual o ataque basico".
- **Sons:** cada arma tem uma sequência própria em `ReplicatedStorage.OrbitTraining.Specials[arma].Sfx` = `{segundos depois do cast, def do OrbitSFX, pitch, volume}`, nos mesmos tempos dos `Hits`. 28 defs novas `Sp*` no `OrbitSFX` (ids e fonte em cada def; Creator Store grátis, ProSoundEffects onde deu). `OrbitSFXClient` toca a sequência (descontando o atraso de rede). Os acertos da habilidade não tocam mais o "hit" genérico do ataque básico (`BattleHit` leva `"Special"` no 5º argumento).
  - RustyKnife: swoosh + corte leve · Karambit: 2 cortes rápidos · TwinDagger: 2 cortes + "klang" · HeavyKnife: metal pesado + estrondo · SmallAxe: arremesso girando + gelo quebrando · Kunai: carga + 4 facadas com choque · CurvedSaber: swoosh de lua + corte com impacto · FlameOrb: fogo caindo + explosão de fogo · EnergyBlade: carga de energia + trovão · VoidOrb: buraco negro + pulsos sombrios + colapso · EclipseChakram: arremesso + 4 "shing" + explosão nova · ShadowClaw: 3 garradas + golpe final sombrio · FlameScythe: giro de fogo + anel + explosão.
  - Trocar um som = trocar o id da def `Sp*` no `OrbitSFX` ou a linha da arma em `Specials`.
- **Mira automática:** `OrbitBattleServer.findSpecialTargets` usa os mesmos alvos do ataque básico; se nenhum estiver no alcance básico (18), trava nos inimigos vivos mais próximos até `Specials.AimRange = 60` studs (sem precisar de linha de visão). Golpes seguintes pulam inimigos já mortos e re-miram se o grupo todo morreu. O personagem do jogador vira para o alvo ao usar (`OrbitSpecialsClient`).
- Backup: `ServerStorage._Backup_2026-11-16_SpecialSFX`.

## Ovos: sem OPEN 10, revelação igual à referência, sons de explosão e erro trocados (2026-11-16) — testado em Play
- Pedido do dono (vídeo de referência; o áudio do vídeo veio só com chiado, sem os sons do jogo): "os barulhos de explosão estão extremamente ruins e exagerados, retire a opção de comprar 10 ovos, mude o som de quando nao tem trofeus".
- **OPEN 10 removido:** `PetsConfig` Chaos/Celestial sem `OpenCounts` (usa o padrão {1, 3}) e sem `RobuxBundle[10]`. O servidor recusa 10 (testado).
- **Revelação (`OrbitPetsClient`), como no vídeo:** mundo desfocado (`Lighting.EggRevealBlur` 14) e só levemente escurecido (dim 0.72), sem texto em cima enquanto os ovos esperam (só "CLICK!"), flash rosado suave no crack (não branco), "YOU OBTAINED!" no topo, raio de sol girando atrás de cada pet na cor da raridade (`RAYS_IMAGE` 98508264222687, camada `Rays` atrás do ViewportFrame) e NOME (cor da raridade; Common branco) + raridade embaixo de cada pet (camada `PetTags`, posição projetada pela câmera do palco `stageToLayer`). A linha única de nomes/bônus foi tirada.
- **Sons (`OrbitSFX`):** crack do ovo = 121871959493028 "Egg hatching Sound" + `EggPoof` 9125641003 (sem explosão). Erro / sem troféus (`Error`) = 87519554692663 "ui-simple-negative-error". Explosões trocadas por impactos curtos e baixos: `SpecialBoom`/`SpBoom` = poof 9116406610, `SpFireBlast` = Fireball Impact 102578991097092, `SpExplosion` = poof 9125640290, `SpVoidCollapse` = Magic Burst Hit 137545490038565, `SpNova` = Magic Glow 9116393976, `SpThunder` = Electric Zaps 6 9114277402, `SpRend` = slash impact grave, `BossSlam` = poof grave. Todos com `maxLength` ≤ 1,2 s.
- Backup: `ServerStorage._Backup_2026-11-16_EggRevealSFX`.

## Compra de arma em silêncio + pet do dono "Crystal Leviathan" (2026-11-16) — testado em Play
- **Comprar/equipar arma:** sem sino e sem o som de confete (`OrbitSFXClient`: WeaponNotice terminando em " EQUIPPED" não toca nada). Continua só o texto "X EQUIPPED".
- **Crystal Leviathan** (feito pelo dono no Blender: `Downloads\Crystal Leviathan - Animado.blend`, 1 rig de 17 ossos, 16 malhas rígidas — cada uma presa a 1 osso —, 17 cores, ~15 mil triângulos, ação "Idle" de 97 frames a 24 fps). O dono importou o FBX como `Workspace.Scene`: veio cinza e em 153 MeshParts (o importador separa cada malha por material: 16 malhas × cores = 153) presas todas na raiz, por isso não animava.
  - **Pintura:** cada peça "<Osso> • Voxels<N>" = material N da malha <Osso> no .blend; cor = Base Color do material (convertida para sRGB), "Glow" e "Core" em Neon. Conferido pela posição de cada peça (erro 0,001). `Workspace.Scene` ficou pintado; original em `ServerStorage._Backup_2026-11-16_LeviathanImport`.
  - **Rig:** `ServerStorage.BlenderPets.CrystalLeviathan` = cópia sem os restos do import, `HumanoidRootPart` no osso Root, uma peça invisível por osso ("carrier", atributo `BoneCarrier`) na posição exata do Bone importado, Motor6D `<Osso>Joint` na hierarquia do .blend e cada MeshPart preso ao seu osso por Motor6D "Rigid".
  - **Animação:** a Idle do Blender foi amostrada (a cada 2 frames) e virou o ModuleScript `PetClip` dentro do modelo: rotação de cada junta em quaternion, já nos eixos do Roblox (Blender → Roblox: (x, y, z) → (−x, z, y), escala 1,7296 no import). `OrbitPetsClient` agora toca qualquer `PetClip` (função `loadClip`/`sampleClip`, loop contínuo, juntas fora do clip ficam rígidas); pets sem `PetClip` seguem a animação procedural. Conferido: o deslocamento das peças no Studio bate com o Blender em 4 casas decimais.
  - **No jogo:** `_OrbitPetKit3.Roster.CrystalLeviathan` (Height 3,6) + `PetsConfig.Pets.CrystalLeviathan` (Rarity Mythic, Multiplier 80 = **PROPOSTA**), modelo em `ReplicatedStorage.OrbitTraining.PetModels.CrystalLeviathan` (montado só ele, sem rodar o `buildAll`). **Não está em nenhum ovo** — o dono decide ovo, raridade e multiplicador. Sem skins de mutação ainda.
  - **Peso:** ~15 mil triângulos e 153 peças (+16 carriers) por pet — pesado para seguidor (3 pets × vários jogadores). A junção de peças dentro do Studio (UnionAsync) falha: as malhas voxel são "non-manifold". A otimização real = exportar do Blender pelo pipeline de pets (`bake_export_fbx(..., pieces=True)`: 16 peças, 1 textura) e reimportar; os dados para isso estão em `assets/pets/export/CrystalLeviathan/CrystalLeviathan_data.json` (cores por peça, ossos, clip). O `PetClip` e o código do cliente servem igual para a versão otimizada.

## 6 pets do dono otimizados e exportados (2026-11-16) — aguardando import no Studio
- Fontes copiadas para `assets/pets/owner_blend/` (Void_Griffin, Frosthorn_Yeti, Abyssal_Kraken, Royal_Mecha_Rabbit, Celestial_Kitsune, Crystal_Leviathan). Todos: 1 armature, malhas presas 100% a 1 osso cada, cores lisas por material, Idle de 97 frames (Void Griffin sem animação).
- Pipeline novo em `assets/pipeline/blender-cel-outline/`: `voxel_optimize.py` (tira faces escondidas dentro de outros blocos — teste centro + cantos, sem abrir buraco — e junta faces coplanares da mesma cor; boolean union foi testado e PIORA) + `owner_pet_export.py` (`export_owner_pet(pet, out_dir)`: cópias otimizadas, **textura paleta** = 1 quadrado 8x8 por material e cada face apontando para a sua cor — cores exatas, sem bake —, 1 peça por osso, FBX global_scale 0.01 sem armature, `<Pet>_rig.json` com centros, ossos e o clip Idle amostrado a cada 2 frames como rotação de cada junta em volta da cabeça do osso, relativa à peça-pai, eixos do Blender; translação ≈ 0 em todos).
- Rodar: abrir o .blend (uma chamada) e exportar em OUTRA chamada (abrir + exportar na mesma chamada quebra o contexto do FBX). O Blender CLI do MCP não acha o executável (sem BLENDER_PATH).
- Resultado (`assets/pets/export/<Pet>/<Pet>.fbx` + `_Palette.png` + `_rig.json`; prévia `assets/pets/export/owner_pets_preview.png`):

| Pet | Triângulos antes → depois | Peças | Materiais → 1 paleta |
|---|---|---|---|
| CelestialKitsune | 20.000 → 11.618 | 20 | 16 (32 px) |
| FrosthornYeti | 14.840 → 8.884 | 12 | 17 (64 px) |
| AbyssalKraken | 15.024 → 11.464 | 28 | 16 (32 px) |
| RoyalMechaRabbit | 18.128 → 12.019 | 16 | 16 (32 px) |
| VoidGriffin | 22.130 → 20.260 | 29 | 31 (64 px) |
| CrystalLeviathan | 14.950 → 10.718 | 16 | 16 (32 px) |

- Royal Mecha Rabbit: `Rotor.L/R` giram 2 voltas por loop (o resto ≤ 12°). Void Griffin sem Idle: ossos Fore/Hind (patas), Wing/WingTip, Tail.01-09 — precisa de animação procedural ou de uma Idle feita no Blender.
- **Próximo passo:** o dono importa os 6 FBX no Studio (Import 3D) e deixa no Workspace; aí o rig (Motor6D por osso, juntas em eixo do mundo) + `PetClip` (convertido com o eixo encontrado no import) + kit/PetsConfig. O Leviathan de 153 peças (`BlenderPets.CrystalLeviathan`) será trocado pela versão otimizada.

## 2026-11-16 — 6 pets do dono no jogo + pedestal do pet exclusivo (Celestial Kitsune)

- **Import feito:** os 6 FBX foram rigados (`ServerStorage._OwnerPetRig`: Motor6D por osso, eixo `1,3,2|-1,1,1`, erro 0.0001) e ficam em `ServerStorage.BlenderPets` + `ReplicatedStorage.OrbitTraining.PetModels` (BlockRig, PetClip em eixos do Blender com o atributo `BlenderAxis`). O Griffin não tem clip: anima só pelo procedural. O `OrbitPetsClient` mistura o andar (pernas Fore/Hind/Leg, Tentacle, Neck, Wing…Tip) por cima do clip. Testado em Play com W: as pernas balançam ±30° em Yeti, Rabbit e Griffin, sem erros.
- **Ovos** (`PetsConfig`), os mais raros de cada ovo:
  - Chaos Egg (1º ovo de Robux): VoidGriffin Legendary x30 (peso 42) e AbyssalKraken Mythic x50 (peso 10).
  - Celestial Egg (último ovo de Robux): FrosthornYeti Legendary x52 (84), RoyalMechaRabbit Mythic x80 (42) e CrystalLeviathan Secret x120 (10).
  - Saíram dos ovos: Hellhound, VoidWidow, StarUnicorn, StarKitsune e DarkDragon (os modelos continuam no jogo).
- **Celestial Kitsune: exclusivo, só por Robux.** Tem `BetterThanBest = 1` e `Exclusive = true`.
  - ALWAYS 100% BETTER: o multiplicador dela é o do melhor pet que o jogador tem (sem contar ela) × 2. O server põe esse melhor valor no atributo `BestPetMultiplier`. Teste: com o Leviathan (x120), a Kitsune dá x240.
  - Aura celestial azul: o attachment `CelestialAura` no Body, com 7 emitters de `Aura_BlueStarlight` + `Aura_IceBloom` e uma PointLight azul.
- **Pedestal:** o antigo `NightblazeDisplay` agora se chama `Hub.Landmarks.ExclusivePetDisplay` (`PetDisplayId = CelestialKitsune`).
  - A Kitsune tem 5.5 studs, fica virada para o spawn e tem a tag `AnimatedPetDisplay`: o cliente toca o clip, faz ela flutuar de leve e girar ±10°.
  - A placa mostra "CELESTIAL KITSUNE", "ALWAYS 100% BETTER" (com um gradiente arco-íris que corre, atributo `Rainbow`) e "499 ROBUX" (**proposta de preço**).
  - Ao apertar E (`BuyExclusivePet`), o `OrbitPetServer` faz o seguinte: se o dev, ganha grátis por `OrbitPurchaseGrants.exclusivePet` (só texto + confete); se for outro jogador, vê "Robux purchase coming soon".
  - Para ligar a venda: criar o Developer Product e colocar o id em `EXCLUSIVE_PRODUCT_ID` no `OrbitPetServer`; o ProcessReceipt chama `Grants.exclusivePet(player, "CelestialKitsune")`.
- Backup: `ServerStorage._Backup_2026-11-16_OwnerPetImports`.

## 2026-11-16 — Reveal de ovo maior + avisos de quest no topo

- **Reveal** (`OrbitPetsClient`): a área do ovo e do pet passou para 100% × 80% da tela, com a borda do enquadramento em 1.08. O sunburst agora vai até 820 px e o tag com nome e raridade ficou maior (340×80). "YOU OBTAINED!" fica em y 0.06 e "CLICK!" em y 0.84. Medido em 1920×1080: o ovo ocupa 59% da altura da tela e o pet 68%, como na referência.
- **Avisos de progresso de quest no topo da tela**, como na referência ("36/400 Enemies defeated"):
  - No server, `OrbitQuestService.add` dispara `TrainingFX "QuestProgress"` com (key, kind, progresso, meta, feito). Cada quest manda no máximo um aviso a cada 2.5 s; o passo que completa a quest sempre aparece.
  - No cliente, o novo LocalScript `StarterPlayerScripts.OrbitQuestToasts` mostra até 3 linhas, cada uma com uma faixa escura que some nas pontas, um ícone por tipo de quest e o texto "**verde N/Meta** texto branco". Quando completa, aparece "COMPLETE!" em dourado. Cada linha some depois de 3.2 s, e as linhas ficam escondidas durante o reveal do ovo.

## 2026-11-16 — Reveal 3x maior + pop-up, pets do dono maiores

- **Reveal 3x** (`OrbitPetsClient`):
  - `fitSpacing` encolhe as peças invisíveis (a RootPart de 5.2 studs do ovo) e calcula o espaço entre os modelos pelo modelo mais largo: ×1.12 nos ovos e ×0.98 nos pets.
  - Medido em 1920×1080: os 3 ovos ocupam 55–58% da altura da tela (antes ~39%) e os pets 41–46% (o Griffin, que é largo, ~26%).
- **Pop-up:** os ovos e os pets nascem em 5% do tamanho e crescem com overshoot (Back, 0.38 s), um depois do outro (0.08–0.1 s de atraso entre eles). O sunburst e o tag com o nome continuam usando o tamanho final.
- **Pets do dono ~1.5× maiores** (`PetModels` + roster do `_OrbitPetKit3`): VoidGriffin 5.1, AbyssalKraken 5.1, FrosthornYeti 5.4, RoyalMechaRabbit 5.0, CrystalLeviathan 6.0 e CelestialKitsune 5.4 studs. O `GroundOffset` é metade da altura.
- **Seguidores:** os slots se afastam conforme o pet mais largo equipado (`entry.spread`, de 1 a 1.8), para os pets grandes não se sobreporem.
- **Ovo do reveal = ovo novo do Egg Terrace** (2026-11-16):
  - O `eggCopy` agora clona primeiro o `TemplateEgg` do terrace (um MeshPart com textura) e guarda essa cópia em cache. Os skins antigos de `EggModels` (o ovo branco) só são usados se o terrace não existir.
  - O ovo ganha um contorno preto: uma cópia preta 6% maior, um pouco atrás dele, porque o ViewportFrame não desenha Highlight.
  - Um ovo com mutação ganha uma casca semitransparente na cor da mutação.
  - Antes, o `eggCopy` chamava `terraceModel()`, que é declarado mais abaixo no script, então essa chamada nunca funcionava.
- **Roll com a arte 2D dos ovos** (substitui o item acima para os 4 ovos; 2026-11-16):
  - `EGG_IMAGES` no `OrbitPetsClient` (imagens do inventário do dono):

    | Ovo | Imagem | Asset id |
    |---|---|---|
    | NormalEgg | "Normal egg" | 113714098534350 |
    | ShockEgg | "shock egg" | 77920961852957 |
    | ChaosEgg | "Chaos egg" | 88590370992680 |
    | CelestialEgg | "galaxy egg", a mesma do Store | 81872878660592 |

  - Cada ovo é um ImageLabel na camada `EggArt`. O lado é `min(62% da altura, 86% da largura / n)`: em 1920×1080, 1 ovo = 669 px e 3 ovos = 550 px cada, lado a lado sem se sobrepor nem enquanto tremem.
  - Os ovos têm o mesmo pop-up, tremem e pulam nos cliques 1 e 2 e dão a última balançada antes de quebrar. Ovo com mutação: `ImageColor3` tingido com a cor da mutação.
  - O ovo 3D do terrace só aparece para ovos sem imagem. As imagens são pré-carregadas.

## 2026-11-16 — Placas com Robux, Kitsune na ponta da estrada, inimigos mais rápidos, troféus voando, portal animado — testado em Play
- **Placa da aura Dark Lord** (Landmarks.DarkLordAura.Label.Sign) no estilo da referência: "DARK LORD" / "ALWAYS +250% BETTER" (gradiente arco-íris igual ao do pet) / ícone Robux + **559**. `OrbitAuraShowcaseClient` mostra Robux (some quando possui → OWNED/EQUIPPED); prompt "BUY • R$559" chama a ação "Robux" no `OrbitAuraServer` (compra por Robux ainda "coming soon", sem DevProduct).
- **Placa do Celestial Kitsune**: "499 ROBUX" virou ícone Robux + 499 (`Sign.PriceRow.RobuxIcon/Price`). Pedestal `ExclusivePetDisplay` movido para (20, 0, 29): no canto da praça, onde começa a estrada de pedra do portal (antes ficava na grama em z 52).
- **Inimigos**: `OrbitBattleRules.EnemySpeedScale` 1.12 → 1.35. Corrida mais fluida em `OrbitMobClient` (goblins/bandidos/etc.) e `OrbitBossClient` (soldier/captain/boss): ciclo de passos segue uma velocidade suavizada (antes a posição do servidor chegava em degraus e o passo travava); mobs com braço/perna 40° e inclinados para frente ao correr.
- **Wins coletados**: depois do popup "+N", 4–8 troféus saem do popup e voam até o contador de troféus (HUD esquerda), que pula a cada chegada + som Coin (`MenuController.showWinsCollected`, Frame `GameUI.TrophyFly`).
- **Portal (Landmarks.WorldGate)**: base extra (PortalDais/PortalDaisEdge) removida, portal assentado no chão (y 0.25); pedras/pilares com studs + Checker; pedrinhas em blocos na base (`BaseRocks`); `PortalFace` opaco (não é mais Neon translúcido atrás da SurfaceGui — era o que piscava), SurfaceGui com ZOffset 0. Animação nova `StarterPlayerScripts.OrbitPortalClient`: anéis girando em sentidos alternados e "respirando", gradiente girando, brilhos subindo, luz roxa pulsando (só a < 220 studs).
- Backup: `ServerStorage._Backup_2026-11-16_SignsPortal`.

## 2026-11-16 — Estoque 2000/2000, efeitos ativos no HUD, pad de Worlds no portal, inimigos mais rápidos — testado em Play
- **Estoque limitado** (`ServerScriptService.OrbitLimitedStock`): Celestial Kitsune e aura Dark Lord, 2000 cada, contagem GLOBAL (DataStore `OrbitLimitedStock_v1`, chave = id, guarda quantos foram VENDIDOS; UpdateAsync atômico; todo servidor relê a cada 60 s). Publica atributos `Stock`/`StockMax` nos modelos ExclusivePetDisplay / DarkLordAura; `OrbitStockClient` escreve "1999/2000" (azul escuro) acima do preço em Robux, "SOLD OUT" no 0. No Studio o DataStore é bloqueado → conta só local.
- **Efeitos ativos** (`HUD.ActiveEffects` + `OrbitEffectsClient`): canto inferior direito, ícone por poção ativa com "x2" e tempo; x2 Strength comprado com "xN" e "∞"; boosters da Store e x3 Luck também.
- **Pad de Worlds**: quadrado pontilhado branco 12×8 na frente do portal (`WorldGate.WorldsPad`). Pisar abre o menu Worlds (`OrbitPortalClient`).
- `EnemySpeedScale` 1.35 → **1.6**.

## 2026-11-16 — Monetização completa (loja, compras, efeitos) — testado em Play; IDs do Roblox ainda pendentes
- **Catálogo único** `ReplicatedStorage.OrbitTraining.Products`: `Passes` (game passes → atributo `Pass<Nome>`) e `Dev` (developer products). Preços: x2 Speed 19 · x3 Wins Pads 59 · Auto Rebirth 69 · x2 Wins 149 · +1 Pet Equip 45 · +2 Pets Equip 85 · +20 Storage 7 · +120 Storage 59 · Auto Clicker Forever 249 · Training Areas 29/215/899/1999 | Boosters x2 10min 8 · x5 15min 59 · x10 15min 279 · Auto Clicker 30min 39 · 2h 99 · Power Packs 6/29/115 · Celestial Egg 1/3/10 · Chaos Egg 1/3 · Starter Pack 19 · Pro Pack 135 · x3 Luck 15min 105 · Offline x2 3 · Fuse Instant 99 · Upgrade Bonus 15 · Celestial Kitsune 499 · Auras Flame 19/Lightning 35/Void 69/Cosmic 135/Dark Lord 559 · x2 Strength empilhável Strength1..10 = 3·3^(n-1).
- **`ServerScriptService.OrbitReceipts`**: único `ProcessReceipt` (dedupe por PurchaseId em DataStore `OrbitReceipts_v1`), checagem de game passes no join + `PromptGamePassPurchaseFinished`, remote `PurchaseRequest(key[, extra])` e BindableEvent `ServerScriptService.OpenPurchase` para outros scripts abrirem compras. Id 0 → "COMING SOON". Auto Rebirth (pass) roda aqui a cada 2 s.
- **Efeitos ligados**: x2 Speed (`OrbitUpgradeServer.applySpeed`), x3 Wins Pads (pisar no pad triplo = `settle("Triple")` x3; sem pass abre a compra), x2 Wins (settle), +slots/+storage (`OrbitPetService.maxEquipped/maxInventory`), Boosters (`Products.boosterMultiplier` no `trainingMultiplier`, atributos `BoosterUntil_2/5/10`, aparecem no HUD de efeitos), x3 Luck (`LuckX3Until`), Auto Clicker (`AutoClickOpUntil`; Forever = +100 anos), Offline x2, Fuse Instant (variante guardada no pedido), Robux eggs, packs (Starter: Wolf + Power M + 500 Wins; Pro: Griffin + Power L + 5000 Wins), auras Robux, Kitsune.
- **Botões**: todo botão da Store com `StoreItem` e botões com atributo `Product` (power packs) chamam `PurchaseRequest`; Auto Rebirth do menu Rebirth; botão OP Auto Clicker do HUD compra 30 min; ovos Robux, card x3 Luck, Upgrade Now (fuse), nó Robux do Upgrades, aura Robux e pedestal do Kitsune também.
- **Store**: VIP → **x2 Speed** (ícone bota), Auto Train → **x3 Wins Pads**; card "x2 Strength" espelha o card do HUD (mesma compra empilhável, preço do próximo nível, "MAX"); OP Auto Clicker saiu de Products; novas seções no final **Boosters** (x2/x5/x10) e **Auto Clicker** (30 MIN / 2 HOURS / FOREVER). Passes possuídos mostram OWNED. Pro Pack: arte do baú `105476770377707` (pro-pack-new) + ícone do Griffin `100050642811119` (griffinpack) no "Premium pet".
- **Power Packs por nível**: faixas 1–9, 10–49, 50–99 e depois a cada 50; 3 ofertas = 1x/5x/25x a Power de 1 nível no fim da faixa (2 dígitos). Preços 6/29/115 (não aparecem na UI). Bloco PowerPackBase do BattleServer removido.
- **Criados no Roblox (2026-11-16, Open Cloud)**: 13 game passes e 35 developer products, todos com `Id` preenchido em `Products` (nenhum Id 0). Ícones = `+1 orb leveling/Monetization Icons` (pasta aprovada para upload). Ex.: x2 Speed 2089049562, x3 Wins Pads 2089877563, Auto Rebirth 2089337577 (também em `RebirthConfig.AutoRebirth.GamePassId`), x2 Wins 2089709634, Auto Clicker Forever 2088251552, Areas 2089133673/2089697397/2088245593/2088551533; boosters 3732468709/3732469098/3732469115; x2 Strength #1..#10 3732469667…3732469785. Lista completa via GET `/developer-products/v2/universes/10775223439/developer-products/creator`.
- Teste: `ServerStorage.OrbitReceiptsTest:Invoke(player, key)` (só existe no Studio) paga qualquer produto/aplica qualquer pass sem Roblox — todos testados OK em Play. Store x2 Speed usa o ícone do dono "Blue Shoe 1st Outline 256px" (110572239489592); o ícone da game pass no Roblox continua o gerado (trocar no Creator Hub se quiser). Botão OP Auto Clicker mostra FOREVER com o pass. Skip Rebirth sem preço → continua SOON.
- Backup: `ServerStorage._Backup_2026-11-16_Monetization`.

## 2026-11-16 — Ajustes de monetização (2ª rodada) — testado em Play
- **Starter Pack** = pet **Void Cube** (1% do Normal Egg, x10) + **x2 Power e Wins por 1h**; **Pro Pack** = **Void Griffin** (Chaos Egg, x30) + **x4 Power e Wins por 3h** (`Products.Dev.*.PackPet/PackBoost/PackHours`, atributo `PackBoostUntil_2/4`, `Products.packMultiplier` no treino e nos Wins). Pet do pack vai pro inventário mesmo cheio + aviso "CHECK YOUR INVENTORY!". Textos dos cards e descrições dos produtos no Roblox atualizados.
- **x3 Luck** virou **game pass permanente** (2088983627, 105 R$, atributo `PassLuckX3`, multiplica a sorte e empilha com Lucky Potion); produto antigo 3732469316 tirado de venda. HUD: ícone x3 + ∞.
- **Ovos comprados**: abrem direto na tela (reveal); nunca são recusados por falta de espaço (`OrbitPetService.allowOverflow`); em batalha vão pro inventário com aviso.
- **Não começa mais com gamepasses**: `checkPasses` ignora o dono do jogo e o Studio (o dono "possui" todas as passes que criou).
- **OP Auto Clicker**: 4.5 cliques/s x1.3 (antes 10/s x3; Free = 3/s x1), popups espalhados pela tela como os cliques normais.
- Store: OWNED centralizado e maior, sem ícone; `setPrice` não sobrescreve OWNED (era o bug do botão sem ícone Robux).
- HUD Rebirth: **% para o próximo rebirth** no canto inferior direito (`HUD.Left.Rebirth.Percent`). "REBIRTH COMPLETE!" agora só texto (sem card amarelo).
- Backup: `ServerStorage._Backup_2026-11-16_Monetization2`.

## 2026-11-16 — Monetização 3ª rodada — testado em Play
- **Boosters x2/x5/x10**: comprar um com outro ativo abre a janela "REPLACE BOOST?" (`MenuController.confirmReplace`); o pago substitui o anterior (`OrbitReceipts` apaga os outros `BoosterUntil_n`).
- **% do rebirth** agora em cima do botão (centralizado no topo).
- **Ovos x10**: `OrbitPetService.hatchDev` aceita 1..10 (antes só 1/3, por isso o x10 não abria). Reveal em lotes de 3 (3, 3, 3, 1) no `OrbitPetsClient` (`revealChain`). Botões de ovo Robux não abrem mais grátis para o dono: sempre passam pela compra (no Studio é compra de teste).
- **Packs**: Starter = Void Cube + poções `Power60` e `Wins60` (x2 1h); Pro = Void Griffin + poções novas **`Power4x180` / `Wins4x180`** (x4 3h, timers próprios `Power4xUntil`/`Wins4xUntil`, `Potions.Big`, `Potions.bigMultiplier`, `Products.packMultiplier(player, now, kind)`). Tudo vai pro inventário + aviso; nenhum bônus substitui outro.
- **x3 Luck**: Store = game pass permanente (`PassLuckX3`); card do painel do ovo = produto de uso único `LuckCharge` (3732469316, reativado "x3 Luck (next egg)"): soma 1 carga em `LuckCharges`, a próxima abertura triplica a sorte e consome. HUD mostra "x3 / NEXT EGG".
- **Studio**: o Roblox sempre diz que o criador já tem as passes; no Studio o dono recebe compra simulada da pass (nada cobrado/salvo). `SAVE_ENABLED = false` no OrbitDataServer → cada Play é um jogador novo.
- Backup: `ServerStorage._Backup_2026-11-16_Monetization3`.

## 2026-11-16 — Packs uma vez, janela do inventário, aba Items — testado em Play
- Starter / Pro Pack: compra única (atributos `BoughtStarterPack` / `BoughtProPack`, salvos em `data.BoughtPacks`); botão vira OWNED; `OrbitReceipts.open` recusa "ALREADY OWNED".
- Depois do pack: janela "CHECK YOUR INVENTORY!" (`GameUI.PackInventoryHint`, criada pelo `OrbitStoreClient` ao receber fx "PackBought") com OPEN INVENTORY (abre Inventory na aba Items) e LATER.
- Inventário: aba POTIONS → **ITEMS**.
- Som de level up: cooldown 5 s (`OrbitSFX.LevelUp`).
- Game passes conferidas na API: todas as 14 existem e estão à venda (x2 Speed 2089049562, x2 Wins 2089709634, +1 Pet Equip 2088359676, +2 Pets Equip 2089811576, …). No Studio, para o dono, a compra é simulada (o Roblox não abre janela porque o criador já "possui" as passes); jogadores normais veem a janela real.

## 2026-11-16 — Títulos, Community Rewards, mapa menor, habilidade 3 s, MainScreen fora — testado em Play
- **Habilidade (E):** `Specials.TestMode = false`. Agora tem o cooldown real de 3 s (`Specials.Cooldown`) e só funciona em batalha.
- **`StarterGui.MainScreen`** (UI do template Brainrot, 3.733 instâncias, nenhum script usava) foi movido para `ServerStorage._Backup_2026-11-16_MainScreenTemplate`.
- **Títulos (§63):**
  - Config `ReplicatedStorage.OrbitTraining.Titles`, com metas que são **proposta**:

    | Título | Meta |
    |---|---|
    | ROOKIE | Level 10 |
    | REBORN | 1 rebirth |
    | COMMUNITY | Community Rewards |
    | STAGE HUNTER | Stage 10 |
    | BOSS HUNTER | 10 bosses |
    | VOID MASTER | ter o Void Orb |
    | TROPHY KING | 100K Wins no total |
    | DEDICATED | 10 h jogadas |
    | REBIRTH MASTER | 25 rebirths |
    | LEGEND | Stage 18 |

  - O desbloqueio é calculado pelos stats; só a escolha (`TitleChoice`: Auto / None / Id) é salva, no `OrbitDataServer`.
  - `OrbitTitleServer` publica `TitlesUnlocked` e `TitleTag`, mostra o aviso em texto "NEW TITLE!" e recebe o remote `TitleAction("Equip", id)`.
  - Ligado ao **UIverse Overhead Tags**: o `TagConfig` cria um papel `Title_<Id>` por título (abaixo de todos os cargos) e o `OverheadTagServer.refresh` mostra o `TitleTag` acima da cabeça no lugar do cargo. O `TagRank` e o painel não mudam.
  - Na UI, `OrbitTitlesClient` monta Inventory > Titles: AUTO ("SHOWING: X"), NONE e uma linha por título com o progresso ("2/25"). Os botões são EQUIP / EQUIPPED / LOCKED.
  - Testado: ROOKIE aparece acima da cabeça.
- **Community Rewards:**
  - O baú FREE REWARD virou `Landmarks.CommunityRewards`, com o baú do template `Steal a egg map/Build/GroupRewards/Chest` (mesma malha, textura do template). A placa diz "COMMUNITY REWARD".
  - Um círculo tracejado (`RewardPad`) fica 13 studs à frente do baú. Pisar nele abre a janela `GameUI.Main.CommunityRewards`, no estilo da referência: +500 TROPHIES, +10% STRENGTH, "1. LIKE THE GAME", "2. JOIN THE COMMUNITY" e o botão VERIFY & CLAIM.
  - **Verificação no server** (`OrbitCommunityServer`, RemoteFunction `CommunityClaim`): checa se o jogador está no grupo (GroupService:GetGroupsAsync, que não usa o cache do IsInGroup).
    - O like não é verificável pela API do Roblox.
    - Paga +500 Wins e `CommunityClaimed` (+10% Strength para sempre no `trainingMultiplier` e o título COMMUNITY). Uma vez só; fica salvo.
  - **`GROUP_ID = 0`**: o dono ainda não tem comunidade. Até ter, os jogadores veem "COMING SOON" e o dev testa no Studio. Quando criar a comunidade, pôr o id em `OrbitCommunityServer.GROUP_ID` e em `TagConfig.GroupId`.
  - Os menus não abrem durante o tutorial (por isso o pad só abre a janela depois dele).
  - **Boss Shop removido.**
  - Backup: `_Backup_2026-11-16_CommunityRewards`.
- **Mapa menor** (backup completo do Hub em `ServerStorage._Backup_2026-11-16_MapShrink`):
  - Sul (faixa atrás do portal): as encostas, árvores das encostas e cantos foram puxados 40 studs para a frente (a borda interna agora fica em z≈77). O portal `WorldGate` (e o pad de Worlds) foi para z≈63. Foram apagadas as encostas laterais do trecho cortado, os pisos e as árvores fora da área nova, e o `PortalPath` termina no portal.
  - Leste: as encostas foram puxadas 55 studs (a borda interna agora fica em x≈127). As peças das fileiras norte/sul além disso foram apagadas.
  - O `GrassFoundation` agora tem 376×236 (x −230..146, z −140..96).
  - **Leaderboards** 10 studs para a frente (x 105–117), com ~10 studs de grama atrás.
  - Conferido por amostragem: nenhum buraco nas encostas novas.

## 2026-11-16 — Community Rewards e Fuse Machine com os assets do BrainrotGame_Assets_Pack — testado em Play
- **Community Rewards** = `GeneralGame_Assets/GroupReward/GroupReward` (presentes + estrelas + pad brilhante NO MEIO dos presentes, como no template), escala 0.85, em (-32, 0, -55), virado para o spawn. Billboard do pack: "JOIN THE COMMUNITY!" / "And Like The Game!" / "Do the steps and claim this amazing reward!". Pisar no pad (`CommunityRewards.Pad.Part`) abre a janela; o baú e o círculo anteriores saíram.
- **Fuse Machine** = `GeneralGame_Assets/Machines/Machine1`, escala 0.8, em (38, 0, -60) virada para +Z (pad verde na frente). Nome do modelo continua `FuseStation` (o `OrbitPetServer` mede `FuseRange` 16 a partir do pivot; o pad fica a ~6 studs). Billboard do pack: "FUSE MACHINE". Pisar no pad verde abre o menu Fuse (`OrbitPetsClient.openFuseMenu`; o ProximityPrompt antigo saiu junto com o modelo velho).
- Backup dos modelos antigos: `ServerStorage._Backup_2026-11-16_BrainrotPackSwap`.
- **Ajuste (mesmo dia):**
  - Fuse Machine sem o pad verde (o pad foi para o backup `FuseStation_GreenPad`). Abre segurando **E por 1 s** (ProximityPrompt `FuseMachine`, HoldDuration 1, em `FuseStation.PromptAnchor`, na frente da máquina).
  - Testado: um toque rápido não abre o menu; segurar abre.

## 2026-11-16 — Caixa de correio de Feedback — testado em Play
- Não existe caixa postal no BrainrotGame_Assets_Pack, nos outros templates nem no inventário do dono. Por isso foi construída `Landmarks.FeedbackMailbox` com Parts, no estilo do pack (roxo/lilás, detalhes amarelos, bandeira vermelha, carta saindo da fenda, MaterialVariant Studs).
  - Fica em (-19.7, 0, 29.3): espelho do pedestal da Kitsune do outro lado do caminho do portal, virada para o spawn.
  - Placa "FEEDBACK / Tell us your ideas!".
  - Prompt `FeedbackMailbox`: E (sem segurar) abre a janela `GameUI.Main.Feedback` (caixa de texto, contador 0/300, SEND, texto de status).
- `ServerScriptService.OrbitFeedbackServer` (RemoteFunction `SendFeedback`):
  - Aceita de 5 a 300 letras e no máximo 1 envio a cada 120 s por jogador.
  - Salva no DataStore `OrbitFeedback_v1`, uma chave por dia UTC ("2026-11-16") com a lista `{u, n, t, m}`, até 500 por dia.
  - No Studio não salva: só imprime "[Feedback] ..." no Output.
  - Não é mostrado a ninguém, então não passa pelo filtro de texto.
  - Para ler: Open Cloud Data Stores API ou a Command Bar num servidor publicado.

## 2026-11-17 — 10 pets do deserto para o World 2 (exportados, NÃO importados)
- Estilo igual aos pets dos ovos (`pets_eggs.py`): chibi em caixas, 4 tons por cor, rosto da casa, outline preto, uma peça por osso, sem studs. Script `assets/pipeline/blender-cel-outline/pets_world2.py` (reusa os helpers do `pets_eggs.py`; `pw2.build_all()` cria na coleção `Pets_World2`).
- Pets (ids para o PetsConfig) e ovos propostos (**proposta**):
  - **Sand Egg**: Fennec, CactusPal, Camel, Scarab, Scorpion.
  - **Pharaoh Egg**: Cobra, MummyCat, HorusFalcon (voa), Anubis, Sphinx.
- Exportados em `assets/pets/export_world2/<Pet>.fbx` + `_Rig.luau` + `_rig.json` + `textures/<Pet>.png` (textura 1024 embutida). Prévia: `assets/pets/preview/world2/v2_SandEgg.png` e `v2_PharaohEgg.png`. Cópia do .blend: `assets/pets/world2_pets.blend` (o arquivo aberto do dono, `Downloads/pets_world1 (1).blend`, não foi salvo).
- **Próximo:** o dono importa os 10 FBX no Studio (Import 3D, Workspace). Depois: rig com `_BlenderPetRig` (DATA dos 10), `ServerStorage.BlenderPets`, roster do `_OrbitPetKit3` (`Source = "Blender"`), PetsConfig e os ovos do World 2 (o World 2 ainda não existe no jogo).

## 2026-11-17 — 2 ovos voxel do deserto para o World 2 (exportados, NÃO importados)
- Mesmo pipeline dos ovos do World 1: `assets/eggs/voxel/eggs_voxel.py` (brick pipeline do lihfolk-stud-voxel, grade fina R=3, textura de stud, sem rosto). Funções novas `sand` e `pharaoh` em `EGGS` (`ev.build_all(["SandEgg","PharaohEgg"])`).
- **SandEgg**: ovo de areia com faixas de duna onduladas e brilhinhos, um cacto com flor rosa no topo e montinhos de areia e pedrinhas no pé.
- **PharaohEgg**: ovo azul-lápis. A metade de cima tem listras ouro/azul (nemes), há um cinto de ouro com gemas vermelhas e turquesa, um ankh dourado na frente, uma tampa de pirâmide em degraus com uma gema e um anel de ouro no pé.
- Saídas: `assets/eggs/voxel/out_<Egg>/<Egg>_rig.glb` (+ json, stud_mul.png) e `render/<Egg>_tex.png` (fundo transparente, serve de base para a arte 2D do roll).
- **Próximo:** o dono importa os 2 .glb no Studio (3D Importer). Depois: `ServerStorage.VoxelEggs` (escala 0.32 + Highlight preto), `EggModels/<Egg>/{Base,Gold,...}` (casca `Tint`), imagem 2D do ovo para o roll (`EGG_IMAGES`) e o terraço de ovos do World 2.

## 2026-11-17 — 10 armas do World 2 exportadas (feitas pelo dono no Blender; NÃO importadas)
- Coleção `Props_World2` do .blend aberto do dono (`Downloads/pets_world1 (1).blend`): AnkhStaff, CobraWhip, DesertBlade, FalconBow, PharaohScepter, PyramidShard, SandHourglass, SandstormScythe, ScarabTome, SunChakram (cada uma com `_Outline`).
- Exportadas como as do World 1, com `bake_export_fbx([arma, arma_Outline], ..., size=512)`: `assets/weapons/export_world2/<Arma>.fbx` (texturas embutidas + `textures/<Arma>.png` e `_Outline.png`). Cada arma tem ~3 studs de altura e 1.6k–3.2k triângulos. Prévia: `assets/weapons/preview/world2_weapons.png`.
- **Próximo:** o dono importa os 10 FBX. Depois: `ServerStorage.BlenderWeapons` + `_BlenderWeaponKit` (install), `Weapons.lua` (preços e +Strength do World 2 = proposta) e as vitrines do World 2.

## 2026-11-17 — WORLD 2 (Deserto) completo e jogável (testado em Play)
- **Mapa:** `workspace.TrainingGrounds2` (atributo WorldId 2), cópia do World 1 deslocada +2000 em X. Hub = areia/arenito (verdes → areia, terra → arenito, piso roxo → ladrilho de arenito), árvores → palmeiras (Beach do BrainrotGame_Assets_Pack), arbustos → cactos, abóboras → caveiras/ossos/areia, pedras → DesertRocks (Desert do pack). Fora do World 2: DarkLordAura, ExclusivePetDisplay, Leaderboards, CommunityRewards, FeedbackMailbox, FuseStation. Spawn do World 2 é `Enabled = false` (só destino de viagem).
- **Battle Run:** 18 fases clonadas com tema novo no `StageThemeBuilder` (`themeFor(stage, 2)`: dunes 1–6, tomb 7–12, pharaoh 13–18 com tapete azul/ouro; props novos palm/desertRock/cactusB/bones/skull/sandpile (pack) + obelisk/urn/pyramidMini). Placas das fases e dos pads com os valores do World 2.
- **Balanceamento (PROPOSTA, em `OrbitBattleRules` → `Rules.Worlds[2]`, gerado do World 1):** RecommendedPower ×2e12 (fase 1 = 20T, fase 18 = 10Sp), HP ×2,5e12 (25% mais HP por Power recomendado = mais difícil), Reward ×1,5e6 (fase 1 = 1,5M, fase 18 = 1,1T), dano ×1,35+15, velocidade +0,6. Chefes 9/12/15/18.
- **Inimigos novos (MobStyles):** Nomad, DuneStalker, Mummy, ScarabWarrior, SandGolem, AnubisGuard, TombPriest, RoyalGuard; chefes GolemKing, MummyLord, AnubisWarlord, Pharaoh.
- **Servidor de batalha por mundo:** `OrbitBattleServer` tem `worlds[w]` (maps, portão, hubSpawn, floors); `Rules.newRun(world)` guarda `run.world/run.stages`; recorde do World 2 em `HighestStage2` (salvo). Dev: `OrbitDevBattle:Fire(p, "Stage", "2:5")`.
- **Viagem:** `ServerScriptService.OrbitWorldServer` (RemoteEvent `WorldTravel`, atributo `CurrentWorld`, respawn volta ao mundo atual). Desbloqueio: `World2Unlocked` quando `HighestStage` ≥ 18 (chefe do World 1, Game rules §96–102), salvo no OrbitDataServer. `StarterPlayerScripts.OrbitWorldsClient` liga os botões World1/World2 do menu Worlds (World 2 = "Desert Kingdom"). Portal de cada hub abre o menu (`OrbitPortalClient` agora trata os dois portões).
- **Training dummies do deserto:** `ServerStorage._OrbitYardKit2` (usa `_OrbitYardKit.pen/finish`). Rebirths / multiplicador (**proposta**): Sand 70/×400, Cactus 80/×600, Mummy 95/×900, Scarab 110/×1.4K, Nomad 130/×2.2K, Sand Golem 150/×3.5K, Anubis 175/×5.5K, Sphinx 200/×9K, Pharaoh 230/×15K.
- **Armas (pilares de arenito, `TrainingGrounds2...WeaponTerrace`):** `_BlenderWeaponKit.install(terrace, Kit.Order2)`. Preço / +Strength (**proposta**): Desert Blade 3M/150K, Cobra Whip 10M/460K, Scarab Tome 40M/1.4M, Ankh Staff 150M/4.3M, Falcon Bow 500M/13M, Sand Hourglass 2B/40M, Pyramid Shard 8B/120M, Sun Chakram 40B/370M, Pharaoh Scepter 200B/1.15B, Sandstorm Scythe 1.5T/3.5B. Corrente única depois da Flame Scythe. Especiais: `Specials.Alias` reaproveita os efeitos do World 1 com nomes novos.
- **Ovos/pets:** 10 pets rigados (`_BlenderPetRig` DATA + `BlenderPets`), roster no `_OrbitPetKit3` (`Kit.buildSome`), ovos em `ServerStorage.VoxelEggs` + `EggModels` (`Voxel =` no Kit.Eggs). PetsConfig (**proposta**): Sand Egg 40M Wins (Fennec ×30, Cactus Pal ×45, Camel ×70, Scarab ×100, Scorpion ×160); Pharaoh Egg 4B Wins (Cobra ×150, Mummy Cat ×250, Horus Falcon ×400 voa, Anubis ×650, Sphinx ×1000). Odds 53/33,4/8,4/4,2/1%.
- Scripts tornados "multi-mundo": OrbitWeaponServer, OrbitWeaponPillarsClient, OrbitPetServer, OrbitPetsClient, OrbitPortalClient, OrbitDataServer, MenuController (Best Stage), OrbitSpecialsClient.
- Backup: `ServerStorage._Backup_2026-11-17_World2`.
- **Pendente:** arte 2D dos ovos do World 2 para o roll (prontas em `assets/eggs/voxel/art/SandEgg_art.png` e `PharaohEgg_art.png`; o dono sobe e coloca os ids em `EGG_IMAGES` do OrbitPetsClient — sem isso o roll usa o ovo 3D, testado); prévias no menu Worlds (MapPreview) do World 2; leaderboards/fuse no World 2 se o dono quiser.
- **Teste do dono (2026-11-17):** `OrbitTutorial.OwnerStudioSkip = true` → só no Studio e só para o dono (game.CreatorId), o tutorial começa como "Complete" e `World2Unlocked = true`. Servidores ao vivo e outros jogadores não mudam. **Antes de lançar: pôr `false`** se quiser testar o tutorial de novo.
- **Ajustes World 2 (2026-11-17, noite):** ovos do terraço do World 2 do mesmo tamanho (Pharaoh 5,6 de altura, Sand com a mesma largura) e PriceAnchor acertados; **Chaos Egg e Celestial Egg (Robux) também no terraço do World 2** (mesmo EggId; `OrbitPetServer.eggModelFor(eggId, posição)` escolhe a cópia mais perto do jogador). Armas do World 2 reduzidas para o tamanho das do World 1 (Size 1,8–3,0 no `_BlenderWeaponKit`, reinstaladas). **VFX das armas em órbita:** `OrbitTrainingClient.setBladeVfx` — até 4 objetos todos emitem; acima disso só ~3 objetos mantêm o efeito, com metade da taxa (testado: 30 objetos → 6 de 60 emissores ligados).

## 2026-11-17/18 — ajustes pedidos pelo dono (testado em Play)
- **Preços curtos:** `OrbitPetServer.withCommas` agora escreve 25 / 2.5K / 40M / 4B / 1T (sem vírgulas). Placas estáticas corrigidas.
- **Upgrades:** +20 nós (Power VI–IX, Wins V–VIII, Luck VI–VIII, Friends III–IV, Speed IV–V, Crit Damage IV–VI, Crit Chance IV–V; custos 20M → 1T, **proposta**). Totais: Power +142%, Wins +116%, Luck +56,5%, Crit Chance +13%, Crit Damage +74%. `OrbitUpgradesClient` cria os hexágonos que faltam (inclusive Crit Chance I–III, que nunca tinham aparecido) na grade x = 300 + Q·52, y = 330 + R·60 + Q·30.
- **Pets de Robux no World 2:** `PetsConfig.WorldRobuxBoost = {[2] = 10}` (**proposta**): no World 2 os pets dos ovos de Robux valem ×10 (Chaos ×80–×500, Celestial ×150–×1200), um pouco acima dos ovos de Wins do World 2. Recalculado ao viajar (OrbitWorldServer → OrbitPetService.refresh); painéis dos ovos e cards da Store mostram o valor do mundo atual.
- **Menu Worlds (igual à referência):** World 1 / World 2 com foto do hub (ViewportFrame com cópia recortada do hub em `OrbitTraining.WorldPreviews/World<N>` + câmera), "Stages 1 - 18" ou "World 2 (LOCKED)" / "Clear Stage 18". World 3–5 sem foto: só "Coming Soon".
- **Dummies do World 2 (valores da referência):** Sand x12 (14 rebirths), Cactus x15 (26), Mummy x18 (34), Scarab x21 (38, proposta), Nomad x24 (42). Os 4 de Robux têm os valores do World 1 (Golem x25, Anubis x50, Sphinx x100, Pharaoh x250) e são o MESMO passe da Store (`TrainingAreas` Aliases: comprar libera nos dois mundos). Cercados com props blocados (feno, potes, caixotes, barris, cactos, urnas, ossos, tochas, braseiros, obeliscos).
- Corrigido erro no `OrbitStoreClient` (PetsConfig fora de escopo ao viajar).
- **2026-11-18:** grupo do jogo = **Infinity incremental (570130698)** → `OrbitCommunityServer.GROUP_ID` e `TagConfig.GroupId`. Bonecos de rebirth do World 2 1,35x maiores (`_OrbitYardKit2.FigureScale`, placa em `LabelY` 16,5); os 4 de Robux do World 2 são cópias do dono dos dummies do World 1 e o kit não os refaz (`mult < 25`). Câmera do Studio estava em Scriptable (sobrou de um screenshot) → voltou para Fixed.
- **Pendente:** ids das 2 imagens dos ovos do World 2 (não achei no inventário pela busca); checagens de dono/dev usam `game.CreatorId` de usuário e param de reconhecer o dono quando o jogo for transferido para o grupo (painel DEV, atalho do tutorial, tags) — precisa trocar para "dono do grupo" antes da transferência.

## 2026-11-30 — 13 armas do World 3 (oceano) modeladas no Blender (exportadas, NÃO importadas)
- Dono: mandou 3 folhas de referência (Driftwood Harpoon … Black Tide Singularity) e pediu as armas do World 3 "exatamente no mesmo estilo" das armas dos outros mundos, no .blend aberto (`Downloads/pets_world1 (1).blend`).
- Estilo lido das armas do World 2 (`Props_World2`): pixel art em voxel, grade de 0,075 stud no plano X/Z, um material por cor (`<Arma>_<hex>`), profundidade por material (anel escuro #2b1a10 0,075 · lâmina/osso 0,08 · metal 0,11 · madeira/tecido 0,12 · gema/brilho 0,15), 3 tons por material (luz em cima/esquerda, sombra embaixo/direita) e contorno preto de casco invertido (`_Outline`, Displace -0,06, culling).
- Gerador novo: `assets/pipeline/blender-cel-outline/weapons_world3.py` (`Canvas` com formas em pixel → caixas por linha; `w3.build_all()` cria a coleção `Props_World3`). Ordem/ids: DriftwoodHarpoon, CoralFang, BarnacleCrusher, CursedPirateHook, NautilusChakram, UrchinMace, TidebreakerAnchor, MantaRayBlade, JellyfishCore, SeaSerpentWhip, AbyssalTrident, LeviathanFang, BlackTideSingularity. Tamanho ~2,3–3,6 studs, 250–540 caixas cada.
- Exportados: `assets/weapons/export_world3/<Arma>.fbx` (+ `textures/`, 512 px, `bake_export_fbx`). Prévias: `assets/weapons/preview/world3_weapons_a.png` / `_b.png`. Cópia do .blend: `assets/weapons/world3_weapons.blend` (o arquivo aberto do dono ficou com a coleção nova, sem salvar).
- **Correção das "linhas esquisitas" (dono, após importar):** a 1ª exportação era uma sopa de caixas sobrepostas. As faces laterais de caixas vizinhas ficavam no mesmo plano (z-fighting), e o contorno, feito da mesma sopa, empurrava faces internas para fora pela frente (listras pretas e azuis no Studio). Agora `build_mesh` gera uma **superfície única e fechada** (frente/trás por pixel, só os degraus entre profundidades diferentes, parede em volta, vértices compartilhados), o contorno é uma **placa única da silhueta** (0,09 de cada lado, invertida, Displace -0,06), e `w3.export_all()` exporta **sem bake**: UVs no centro do texel da cor numa paleta PNG pequena (`textures/<Arma>.png`) e textura preta 4×4 no contorno. Conferido reimportando o FBX no Blender com backface culling: limpo. **O dono precisa apagar os 13 importados e importar de novo.**
- **Próximo:** o dono importa os 13 FBX no Studio. Depois: `ServerStorage.BlenderWeapons` + `_BlenderWeaponKit.install` (Order3), `Weapons.lua` (preços e +Strength do World 3 = proposta, ajustar com `balance_sim.py`), pilares do `TrainingGrounds3`, skills das armas.
- Pendente de antes: o Studio travou depois do Play (pedido de melhorar os inimigos do World 3 com blocos mais trabalhados está parado até ele voltar).

## 2026-11-30 — Armas do World 3 no jogo: pedestais marinhos + preços (testado em Play)
- Dono importou os 13 FBX (corrigidos, sem listras). Movidos para `ServerStorage.BlenderWeapons/<Id>`; `_BlenderWeaponKit`: entradas novas em `Kit.Weapons` (Size/Accent; Orb = exibição única para Nautilus, Anchor, Manta, Jellyfish, Singularity) + `Kit.Order3`; `Kit.install(terraço W3, Kit.Order3)` refez os modelos de órbita e as exibições.
- **Terraço** `TrainingGrounds3.Hub.Landmarks.WeaponTerrace`: os 10 pedestais do deserto saíram; 13 pedestais no arranjo do World 1 (5 + 5 + 3, da direita para a esquerda na ordem de compra). Pedestal marinho (`MarineStand`): base de pedra de recife com plinto escuro e pedras em degrau, borda verde-água, topo azul-recife, 3 pérolas na frente, 2 tufos de coral atrás e uma concha de vieira. Placa "OCEAN WEAPONS"; faixa laranja do deserto e decks repintados (azul-recife / areia / pedra).
- **Preços e bônus** (`Weapons.lua`, `World = 3`; ×2,6 no preço e ×2 no +Strength por arma): Driftwood Harpoon 1Qa/+400M · Coral Fang 2.6Qa/+800M · Barnacle Crusher 6.76Qa/+1.6B · Cursed Pirate Hook 17.6Qa/+3.2B · Nautilus Chakram 45.7Qa/+6.4B · Urchin Mace 119Qa/+12.8B · Tidebreaker Anchor 309Qa/+25.6B · Manta Ray Blade 803Qa/+51.2B · Jellyfish Core 2.09Qi/+102B · Sea Serpent Whip 5.43Qi/+205B · Abyssal Trident 14.1Qi/+410B · Leviathan Fang 36.7Qi/+819B · Black Tide Singularity 95.4Qi/+1.64T (Godly).
- **Balanceamento:** com as armas o World 3 ficava fácil (simulador: 3h01). `OrbitBattleRules.World3Balance.PowerExponent` 0,39 → **0,69** (fase 1 igual: 35.9Sx; fase 18 agora 19.3No). Simulador: World 3 termina em **3h25–3h31** (meta 3h30), armas compradas de 2h18 a ~3h22, nenhum rebirth acima de ~6 min. Placas "Recommended Power" das 18 fases do W3 atualizadas. Recompensas não mudaram. Padrões novos no `_tools/balance_sim.py`.
- **Habilidades (E):** ainda não há especiais próprios do oceano. `Specials.Borrow` empresta o especial de outra arma com nome próprio (Tide Harpoon ← Desert Blade, Coral Bite ← Cobra Whip, Barnacle Quake ← Scarab Tome, Cursed Hook ← Ankh Staff, Nautilus Spiral ← Sun Chakram, Urchin Barrage ← Falcon Bow, Tidebreaker ← Sand Hourglass, Manta Sweep ← Curved Saber, Jellyfish Storm ← Pharaoh Scepter, Serpent Tide ← Sandstorm Scythe, Abyssal Judgement ← Energy Blade, Leviathan Rend ← Shadow Claw, Black Tide Collapse ← Void Orb). `OrbitSpecialsClient` desenha o efeito emprestado trocando o modelo-fantasma pela arma do oceano (`ghostRemap`). O cartão de título ainda mostra o nome da arma de origem.
- Testado em Play: compra da Coral Fang pelo pedestal (3Qa → 400T), equipada e orbitando; prévias das habilidades da Coral Fang e da Black Tide sem erros (só avisos temporários do Roblox processando as malhas novas).
- Backup: `ServerStorage._Backup_2026-11-30_W3Weapons` (OrbitBattleRules, Weapons, _BlenderWeaponKit, terraço antigo, Specials, OrbitSpecialsClient). **Place não salvo pelo Claude.**
- Pendente: especiais próprios das 13 armas; VFX nas armas raras em órbita (`Kit.Vfx`, hoje sem efeito); ovos, pets e dummies do oceano (aí refazer o balanceamento).

## 2026-11-30 — Balanceamento do World 3 levemente mais difícil (dono: "zerar em 3:30 a 4h")
- Conferido: valores do Studio (curva, fases, armas, dummies do oceano R46–R62) = simulador. Antes: zerava em 3h22–3h31.
- `OrbitBattleRules.World3Balance.PowerExponent` 0,69 → **0,73**. Simulador (6 sementes): zera o World 3 em **3h38–3h53**, rebirth mais longo 8–13 min, última arma ~15–20 min antes do fim; jogador com pouca sorte nos ovos (3/rebirth) 4h13–4h35. Placas "Recommended Power" das 18 fases atualizadas (37: 35.9Sx … 54: 61.9No). Tabela em `Balanceamento - simulacao 2026-11-30.md`. Backup `ServerStorage._Backup_2026-11-30_W3Balance073`. **Place não salvo pelo Claude.**

## 2026-11-30 — Revisão dos multiplicadores dos dummies (dono: "o X dos dummies não estão muito OP? os do world 3 também não têm multiplicador")
- **Placas do World 3:** a outra sessão pôs o nome novo no `Display.Sign.Title` dos 5 dummies de rebirth e do Golem, sumindo o "xN Power". Voltou: Diver x150, Coral Crab x200, Pirate x280, Captain x380, Kraken x520, Arcane x25; o nome novo ficou no `Subtitle` (oculto, como nos outros mundos).
- **OP? Não.** Valores atuais (= simulador): W1 x1.5 → x11 grátis, W2 x28 → x120, W3 x150 → x520; os 4 de Robux (x25/x50/x100/x250, também liberados por rebirth R20/R30/R45/R60) iguais nos 3 mundos. O ritmo aprovado (W2 ~2h15, W3 ~3h45) já é medido com eles; os pets pesam muito mais (x21K no fim do W2).
  - Simulador com a área de Robux comprada no início (`ROBUX_AREAS=...`, opção nova do script): x25 → W1 57 min / W3 3h29; x50 → 53 min / 3h24; x100 → 51 min / 3h22; **x250 (1999 Robux) → W1 50 min (−30%), W2 1h51, W3 3h20 (−10%)**. Vantagem razoável para um passe caro, não quebra o jogo.
- **Problema encontrado (decisão do dono):** no World 3 as áreas de Robux ficam fracas: a x250 (1999 Robux) vale menos que o Pirate grátis (x280, R54) e metade do Kraken (x520). Os pets de Robux já ganham ×10 nos mundos seguintes (`PetsConfig.WorldRobuxBoost`); as áreas não.
- **Resolvido — áreas de Robux escalam com o jogador** (dono: "a de 1999 robux 100% a mais que o seu dummie mais forte liberado, com mínimo de 250x, e os outros escalando 25%, 50% com o mínimo sendo o valor que já estão"):
  - `TrainingAreas`: `Bonus` por área (Rune Golem 29 R$ +25% mín x25 · Void Cerberus 215 R$ +50% mín x50 · Inferno Dragon 899 R$ +75% mín x100 · Orc King 1999 R$ +100% mín x250). `TrainingAreas.multiplier(player, dummy)` = máx(mínimo, melhor dummy de **rebirth** liberado no mesmo mundo × (1 + Bonus)), só quando a área foi **comprada** (`AreaOwned_*`); liberada por rebirth continua no valor fixo. `preview` (mostra o valor mesmo antes de comprar) e `dummyIn(mundo, área)`.
  - `OrbitTrainingServer`: o acerto no dummy e o Power offline usam `TrainingAreas.multiplier`. `OrbitDummyLocks`: placa "xN Strength" com o valor do jogador. `OrbitStoreClient`: cartão da área mostra o valor no mundo atual e atualiza com Rebirths/CurrentWorld.
  - Exemplos: W1 = x25/x50/x100/x250 (mínimos); fim do W2 (melhor x120) = x150/x180/x210/x250; fim do W3 (melhor x520) = x650/x780/x910/**x1040**.
  - Simulador (`ROBUX_AREAS="4"` = comprou a área 4 no início; agora usa a regra nova): sem área W1 1h11 / W3 3h44 · área 1 57 min / 3h25 · área 2 53 min / 3h18 · área 3 51 min / 3h13 · **área 4 50 min / 3h10 (−15% no W3)**.
  - Testado em Play: valores do servidor e placas no World 3 batem (R62: x650/x780/x910/x1040), sem erros. Backup `ServerStorage._Backup_2026-11-30_AreaBonus`. **Place não salvo pelo Claude.**

## 2026-11-30 — Evoluções em capítulos + estrelas (dono: "melhorar as evoluções ... acompanhe a evolução do player durante os worlds ... 10 está pouco") — testado em Play
- **Problema medido:** 8 das 10 formas chegavam no World 1 (até ~44 min), a 10ª no meio do World 2 (~1h43) e depois ~2 h sem forma nova.
- **24 formas em 3 capítulos** (`OrbitEvolutions.Forms`, campo `Chapter`, `Finale`; `OrbitEvolutions.Chapters`). Desbloqueio continua por `MinOrbits` (teto de Orbits do rebirth), redistribuído para uma forma a cada ~7–13 min (timeline do `balance_sim`):
  - Cap. 1 LÂMINAS (World 1, as 10 antigas): MinOrbits 1/9/13/21/28/34/43/52/61/70 (R0/1/2/4/6/8/11/14/17/20).
  - Cap. 2 SOL & AREIA (World 2): Dune Drifter 80 (R25), Scarab Carapace 90 (R30), Sun Disk 98 (R34), Ankh Ascendant 104 (R37), Sandstorm Cyclone 110 (R40), Wings of Horus 116 (R43), **Sun God Pharaoh** 120 (R45, final).
  - Cap. 3 MARÉS & ABISMO (World 3): Tide Ring 136 (R53), Coral Crown 146 (R58), Manta Glide 156 (R63), Maelstrom 164 (R67), Kraken Lord 170 (R70), Leviathan Coil 174 (R72), **Abyssal Sovereign** 178 (R74, final).
- **Formações novas** em `ReplicatedStorage.OrbitTraining.EvolutionFormations` (anéis de areia, carapaça + asas de escaravelho, roda solar, ankh gigante, ciclone, asas de Horus + olho, trono-pirâmide; onda, chifres de coral, asas de manta + prancha, funil de redemoinho, 8 tentáculos, serpente em espiral, soberano do abismo). `OrbitTrainingClient.orbitCFrame` chama o módulo para formas > 10 (`EVO_HELPERS` = wingPose/armorSlotPose/surfDiskPose); lâminas mega (1–4) só nas finais.
- **Cutscenes:** `AssemblyStages` 11–24 (3–5 etapas com textos próprios); `assemblyStageOf` divide por índice; `OrbitEvolutionCutsceneClient.chapterProfile` (tier pelo lugar no capítulo, textos "THE DESERT SUN RISES…" / "THE TIDE IS TURNING…", finais com "CHAPTER N FINALE").
- **Estrelas ★1–★3** (`OrbitEvolutions.stars(form, rebirths)`: a forma mais alta enche as estrelas conforme o teto de Orbits sobe até a próxima; as anteriores ficam ★3). Novo LocalScript `OrbitEvolutionStars`: ★1 anel de faíscas nos pés, ★2 + partículas do capítulo subindo (faíscas azuis / grãos de areia dourada + faixa de poeira / bolhas) e brilho no corpo, ★3 + coroa de estrelas e anel de pulso a cada ~1,2 s; finais com o dobro; orçamento (outros 50%, Reduced VFX 40%), some em batalha (PlayerVisibility) e a mais de 120 studs.
- **Bônus de Power:** +4% por forma alcançada (`OrbitEvolutions.powerBonus`, aditivo, até +92%), no `trainingMultiplier` do `OrbitTrainingServer`. Para manter o ritmo, `World3Balance.PowerExponent` 0,73 → **0,76** (fase 54 = 148No, placas atualizadas). Simulador (`FORM_BONUS`, padrão 0,04): libera W2 ~1h08, zera W2 ~2h11, zera W3 3h40–3h51.
- **Menu Evolutions:** trilha com cabeçalhos "CHAPTER 1 • BLADES / 2 • SUN & SAND / 3 • TIDES & ABYSS" (com o mundo), estrelas ★☆☆ em cada cartão, resumo "forma • n/24 • +X% Power", paletas das 14 formas novas.
- Testado em Play (dono, R60–R80): formas 11, 13, 14, 16, 17, 20, 22, 24 e 19 conferidas em captura; Manta (asas em 2 fileiras) e Ankh (laço tangente) corrigidas depois; cutscene do Sun God Pharaoh com as etapas novas; menu com capítulos e estrelas; estrelas no personagem; console sem erros.
- Backup `ServerStorage._Backup_2026-11-30_EvoChapters`. **Place não salvo pelo Claude.**
- Não conferido: as formas 12, 15, 18, 21, 23 em captura e as asas da Manta e o Ankh depois da correção; celular com muitas formas na tela.

## 2026-11-30 — Skills do World 1 no estilo anime do World 2 (testado em Play)
- Dono: "gostei muito do ataque das armas [do World 2], melhore nossas skills do world 1 tambem no mesmo estilo".
- O que o dono gostou no World 2 (feito em 2026-11-29, `OrbitTraining.OrbitW2Specials`, backup `_Backup_2026-11-29_W2Anime`): por cima de cada habilidade, **clones de energia do jogador** (corpo escuro, contorno na cor da arma, arma na mão) aparecem, dão dash até o alvo deixando afterimages e cortam em cada tempo de `Specials[arma].Hits`; o último golpe é um finisher cinematográfico (barras pretas, clones vindo de todos os lados, corte na tela) que cresce com o tier da arma; camadas do template `ReplicatedStorage.VFX` (auras e bursts).
- **Novo módulo compartilhado `ReplicatedStorage.OrbitTraining.AnimeLayer`** (clones, afterimages, finisher, `packAura`/`packBurst` do template). `OrbitW2Specials` agora usa ele (mesmo comportamento, tiers 1–10); `OrbitW1Specials` também.
- **World 1:** as 13 armas ganharam a camada anime, um degrau abaixo do World 2 (tiers 1→9: Rusty/Karambit 1, Twin/Heavy 2, Small Axe/Kunai 3, Curved Saber 4, Flame Orb 5, Energy Blade 6, Void Orb 7, Eclipse/Shadow Claw 8, Flame Scythe 9). Barras pretas a partir do tier 3; 2 clones por golpe a partir do tier 7. Finisher de cada arma com uma camada do template: Speed (Rusty, Karambit, Twin, Kunai), Rebirth (Heavy Knife, Energy Blade, Flame Scythe), auras Diamond (Small Axe, Energy Blade), Rainbow (Curved Saber), Ruby (Flame Orb, Flame Scythe), Void (Void Orb), Golden (Eclipse), Cursed (Shadow Claw). Orbes (Flame/Void) sem arma na mão, clones em pose de palma.
- Ajustar: lista no fim do `OrbitW1Specials` (tier, `aura`, `burst`); comportamento geral no `AnimeLayer`.
- Testado em Play (Flame Scythe, Rusty Knife, Void Orb, Desert Blade): sem erros no console. Backup `ServerStorage._Backup_2026-11-30_W1Anime`. **Place não salvo pelo Claude** — salvar no Studio.

## 2026-11-30 — Preços X2 Strength, ovos do World 2, simulação e Analytics
- **X2 Strength (Creator Dashboard, via Open Cloud):** produto 3732469667 (x2 Strength #1) 3 → **9 Robux**, 3732469676 (#2) 9 → **29 Robux**, conferido. O ícone foi reenviado igual (`Monetization Icons/Strength1.png` / `Strength2.png`); os ids de ícone mudaram (81434126983050 / 126331314218002), nenhum script usava os antigos.
- **Imagens 2D dos ovos do World 2:** enviadas e aprovadas (Sand 70731417791790, Pharaoh 121158727715995, mesma conta das imagens dos outros ovos) e colocadas em `EGG_IMAGES` do `OrbitPetsClient`. No Studio o preload falha para todas as imagens (até as antigas); conferir no jogo publicado.
- **Correção da nota antiga:** o jogo já é do grupo (CreatorType Group 570130698) e as checagens de dono já usam `AdminAccess` (id do dono + rank ≥254 no grupo) desde 2026-11-20. Só `OverheadTagServer` linha 107 ainda compara com `game.CreatorId` (papel da tag; a linha 207 já trata o grupo).
- **Simulação da progressão:** `_tools/balance_sim.py` + nota `Balanceamento - simulacao 2026-11-30.md`. Com auras, pets (mutação + Shiny), upgrades e streak: jogador ativo sem Robux libera o World 2 em ~1h10 e termina em ~2h10 (até ~3h20 com pouca sorte nos ovos); nenhum rebirth passa de 5 min. (A 1ª versão, sem auras/mutação/Shiny, mostrava travamento falso de 1–2 h no fim do W1.) Pets são o maior multiplicador. **Decisão do dono:** o ritmo atual está bom; o World 3 virá com meta de ~3h30 para completar o 3º mundo. Nenhum valor mudado.
- **Analytics (`ServerScriptService.Analytics`):** `Currency` (Economy de Wins), `Custom` (eventos), `OrbitAnalyticsServer` (Script).
  - Funil de onboarding (só jogador novo: 0 rebirths e tutorial não terminado quando os dados carregam): 1 Player Joined → 2 First Click → 3 Entered Battle → 4 Collected Wins → 5 Bought Weapon → 6 Trained On Dummy → 7 First Rebirth.
  - Eventos custom: `Rebirth` (valor = nº de rebirths, campos Mundo e Arma) e `NewBestStage` (valor = fase, campos Mundo e faixa de rebirths). Servem para conferir a simulação com jogadores reais.
  - Economy "Wins": entradas em BattleRun W1/W2, Quest, DailyArea, Reward, WorldBoss, Code, Community; saídas em Weapon, Egg, Upgrade, Aura (uma linha `require(...Analytics.Currency)` depois de cada escrita de `CurrentWins`, marcada "analytics 2026-11-30").
  - Não cobre: Wins dados pelo painel DEV / admin pack.
  - Os eventos só são enviados do jogo publicado. Ver em Creator Dashboard → Analytics → Economy / Funnels / Custom (gráficos aparecem ~24 h depois).
  - Testado em Play: compra de arma 100 → 92 Wins pela linha nova, sem erros.
- **Place não salvo pelo Claude** — salvar no Studio e publicar para o Analytics começar.
- **Funis recorrentes (2026-11-30, skill rbx-instrument-analytics):** módulo `Analytics.Funnels`.
  - `BattleRunW1` / `BattleRunW2` (uma sessão por corrida, no `OrbitBattleServer`): 1 Run Started → 2..19 Cleared Stage 1..18 (passo = fase + 1) → 20 Collected Wins (pad ou portal).
  - Evento `RunEnded`: valor = fases limpas; campos: como acabou (Collect / Exit / Died or Left / Disconnect), mundo, faixa de rebirths.
  - `RobuxPurchase` (no `OrbitReceipts`): 1 Prompt Opened → 2 Purchased; campo `Item - <chave do Products>`; vale para dev products e game passes.
  - Limites do Roblox em uso: 3 funis + onboarding (de 10), 4 eventos custom (de 100), 1 moeda (de 10).
  - Testado em Play: entrar na batalha, limpar a fase 1, sair com Exit e abrir a compra do X2 Strength dispararam os eventos certos, sem erros.
  - Onde ver: Creator Dashboard → Analytics → Funnels / Custom / Economy (só do jogo publicado; ~24 h para aparecer). **Place não salvo pelo Claude.**

## 2026-11-30 — Jogadores invisíveis fora do lobby
- Dono: "quando um player passar o primeiro portal, ele fica invisivel para os outros, os players so vão conseguir se ver no lobby".
- **Regra única** `ReplicatedStorage.OrbitTraining.PlayerVisibility.hidden(outro)`: o outro jogador some se **qualquer um dos dois** estiver numa Battle Run (atributo `BattleActive`, ligado ao passar o 1º portal até a corrida acabar). No lobby todos se veem.
- `StarterPlayerScripts.OrbitPlayerVisibilityClient` (novo, só no cliente, nada replica):
  - personagem: `LocalTransparencyModifier = 1` nas partes e decals; efeitos dentro do personagem desligados (aura, luzes, billboards);
  - **colisão**: o cliente deixa de colidir com o personagem escondido;
  - tag acima da cabeça (`PlayerGui.OverheadTags.<nome>`) desligada.
  - Tudo volta ao normal quando os dois estão no lobby.
- Mesma regra nos scripts de cada sistema: `OrbitPetsClient` (pets dos outros), `OrbitAurasClient` (aura), `OrbitTrainingClient` (armas em órbita), `OrbitSpecialsClient` (habilidades dos outros), `OrbitSFXClient` (sons dos outros). Os inimigos já eram desenhados só para o dono (`OwnerUserId`).
- A colisão no lobby não mudou (os grupos de colisão do servidor não foram mexidos).
- Testado em Play com 1 jogador: entrar na batalha mantém os próprios pets, órbitas e aura; o próprio personagem não some; sem erros. **Falta testar com 2 jogadores** (Studio → aba Test → Clients and Servers, 2 jogadores): um entra no portal e o outro deve parar de vê-lo.
- **Place não salvo pelo Claude.**

## 2026-11-30 — World 3: Oceano (mapa, inimigos, sistemas) — testado em Play
- Dono: "crie o world 3 da mesma forma que os outros, tema oceânico ... foque no design do mapa"; ovos, armas e dummies ficam iguais aos do World 2 até ele importar os do oceano.
- **Mapa** `workspace.TrainingGrounds3` (atributo WorldId 3): cópia do World 2 deslocada +2000 em X (spawn 4000, 1.5, 0; spawn desligado, só destino de viagem).
  - Hub repintado: areia dourada, passarelas água-clara, paredes de rocha de recife cinza-esverdeada com topo verde-alga, palmeiras com tronco de madeira. Removidos cactos/abóboras/pedras do deserto.
  - `TrainingGrounds3.Ocean`: mar ao redor de todas as ilhas (superfície + fundo), espuma branca no contorno, **farol** (marco do mundo) numa rocha a nordeste, 22 rochedos no mar, 5 **tentáculos de kraken** saindo da água.
  - `Hub.OceanDressing` (grupos com história): praia NO (guarda-sóis, cadeiras, pranchas, castelo de areia), enseada NE (naufrágio, baú de tesouro, caixotes, âncora), tochas tiki na entrada da batalha, jardim de corais no sul, canto do cais (bote, boia salva-vidas), corais/algas no topo das paredes.
  - **Battle Run (18 fases)**: recife 1–6 (areia, faixa d'água, corais/algas/baús), naufrágio 7–12 (passarela de madeira, navios, âncoras, barris, boias, tochas), Atlântida 13–18 (mármore, caminho turquesa com borda dourada, colunas, tridentes, lâmpadas-água-viva, ostras com pérola). Placas de fase e pads com os valores do World 3.
  - Construtor: `ServerStorage.OceanThemeBuilder` (props em stud: coral, leque, cérebro, alga, concha, estrela-do-mar, baú, âncora, boia, bote, castelo de areia, tocha, naufrágio, farol, rochedo, tentáculo, coluna, tridente, lâmpada-água-viva, ostra; + guarda-sol/cadeira/prancha/palmeira do BrainrotGame_Assets_Pack).
- **Inimigos** (`OrbitTraining.MobStyles`): Fishman, Crab Warrior, Puffer Brute (recife); Pirate Skeleton, Drowned Sailor, Shark Raider (naufrágio); Atlantean Guard, Siren, Mer-Knight (Atlântida). Chefes: King Crab (9), Ghost Captain (12), Shark Lord (15), The Sea King (18). `OrbitMobClient` aceita `t` (transparência) por peça.
- **Balanceamento (PROPOSTA)** `OrbitBattleRules.World3Balance` / `Rules.Worlds[3]` (gerado do World 1 como o World 2): fase 1 pede ~3× a fase 18 do World 2 (108Sx) e paga ~3× (11.5T); fase 18 pede 24No e paga 9.8Qi. Ajustar com `_tools/balance_sim.py` (meta do dono: ~3h30 para zerar o World 3).
- **Sistemas ligados**: `OrbitWorldServer` (viagem, `World3Unlocked` ao limpar a fase 18 do World 2), `OrbitBattleServer` (corrida do World 3, portal da fase 18 leva ao próximo mundo), **portal "WORLD 3 / OCEAN" no fim do World 2** (cópia do portal do World 1; pads dessa fase escondidos), `OrbitWorld2PortalClient` (banner/setas por mundo), `OrbitDataServer` (salva `World3Unlocked`, `HighestStage3`), menu Worlds (card do World 3 + foto `WorldPreviews/World3`), armas (botão em cada pilar; cliente por mundo), ovos (terraço do World 3), fuse, portal do hub, quests, World Boss, MenuController (melhor fase), Analytics (`HighestStage3`, funil `BattleRunW3`), dono no Studio (`World3Unlocked`). `PetsConfig.WorldRobuxBoost[3] = 10` (proposta).
- Testado em Play: viagem ao World 3, 10 botões de arma ativos, entrar na batalha (inimigos do oceano desenhados: Puffer Brute, Crab Warrior, Fishman), placa da fase com valor novo, resumo da batalha com a melhor fase do World 3, card do menu com foto. Sem erros no console.
- **Pendente:** ovos/pets, armas e dummies do oceano (dono importa); preços do World 3 com o simulador; skills das armas do World 3 (hoje usam as do World 2 por id). **Place não salvo pelo Claude.**
- **Balanceamento do World 3 aplicado (2026-11-30):** `World3Balance` com fase 1 = fase 18 do W2 (35.9Sx), curva 0,39 (fase 18 = 3.1Oc), recompensas 11.5T → 9.8Qi. Dummies de rebirth do World 3: Sand R46 ×150, Cactus R50 ×200, Mummy R54 ×280, Scarab R58 ×380, Nomad R62 ×520 (só as cópias do World 3; placas atualizadas). Placas e pads das 18 fases atualizados. Simulador: termina o World 3 em 3h17–3h36. Refazer quando as armas e ovos do oceano chegarem. Testado em Play: treino no Sand Dummy do World 3 com ×150, sem erros. **Place não salvo pelo Claude.**
- **Numeração contínua das fases (2026-11-30, dono: "o numero dos stages é continuo, 1-18 no world 1, 19-36 no world 2 e assim por diante"):** só a exibição muda; por dentro cada mundo continua com fases 1–18 (regras, `HighestStage`/`HighestStage2`/`HighestStage3`, analytics). Número mostrado = fase + 18 × (mundo − 1).
  - Placas dos portões: World 2 mostra STAGE 19–36, World 3 mostra STAGE 37–54.
  - `MenuController`: HUD da batalha, janela de sair ("Current Stage"), aviso "NEW BEST!", resumo da batalha ("Stage Reached", "Best Stage").
  - Menu Worlds: "Stages 1 - 18", "Stages 19 - 36", "Stages 37 - 54"; bloqueados "Clear Stage 18" (W2) e "Clear Stage 36" (W3).
  - `OrbitWorldServer`: aviso de mundo bloqueado "Beat Stage 18" / "Beat Stage 36".
  - Testado em Play: no World 3 o HUD mostra STAGE 37 e a saída "Current Stage: 37"; menu com as faixas certas; sem erros. **Place não salvo pelo Claude.**

## 2026-11-30 — World 3: câmera, limpeza e mais decoração (parcial)
- Câmera do Studio estava em Scriptable (sobra dos screenshots) → voltou para Fixed.
- Removidos do World 3 todos os caixotes, barris e restos do deserto (cactos, arbustos secos, caveira, arenito, cupinzeiro).
- `OceanThemeBuilder`: novos `B.place`/`B.nature`/`B.animal` (kit costeiro `AssetLibrary.StudNature600` + animais de `Templates.Animals`, estáticos).
- Lobby (`Hub.OceanNature`): 46 plantas de praia nas paredes, 14 rochas, 14 conchas, 6 troncos, 6 palmeiras pequenas, 7 caranguejos, 3 tartarugas; 15 floreiras de coral + 7 tochas na borda da praça. Mar (`Ocean.SeaLife`): 8 focas, 13 peixes saltando com espuma, 10 águas-vivas, 5 arraias, baleia com esguicho.
- Terraço de armas repintado (mármore/azul); cercados dos 5 dummies de rebirth do World 3 com areia, madeira e corais.
- **Falta:** decorar mais as 18 fases (ideias: caranguejos/tartarugas/peixes no recife, troncos e ossos de tubarão no naufrágio, estátua de Poseidon e águas-vivas na Atlântida). **Place não salvo pelo Claude.** → feito na seção abaixo.

## 2026-11-30 — World 3: decoração terminada (só oceano, sem sobreposição, fases cheias) — testado em Play
- Dono: "termine de arrumar as decorações do world 3 ... tudo em tema de oceano, não deixe assets um dentro do outro, retire as palmeiras ... densidade ok e deixe os stages bem mais decorados".
- **Fora do tema, removido:** 52 palmeiras/árvores do hub (`Palm_*`, `NatureFill`, `PALM_TALL/SMALL`) e os 2 `PharaohObelisk` do paredão do fim (EndCliff). As árvores eram a maior causa de itens um dentro do outro (copas cobrindo guarda-sóis, baús, caranguejos). Lugares das árvores reaproveitados: 34 corais/algas em `Hub.OceanReplace`.
- **Flutuando, corrigido:** 2 focas a 13 studs acima do mar (apagadas), 6 focas ~3 studs acima dos rochedos e 2 corais no ar junto do farol (assentados).
- **Sobreposição:** 56 itens afastados um do outro e 4 corais apagados (sem espaço). Auditoria final em 2.267 itens: só 8 pares que se tocam, todos objetos apoiados de propósito (focas em rochedos, corais no topo da rocha do farol).
- **Fases (`StageNN.Scenery.OceanDecor2`, novo):** ferramentas em `ServerStorage.W3StageDecor` (`decorate(i)`) + `ServerStorage.W3DecorPlacer` (só aceita peça cuja caixa não encosta em nada, com margem; áreas proibidas: caminho, inimigos, pads de Wins). Por fase:
  - faixas laterais: grupos com história (recife: jardim de coral, rocha+algas, tesouro com moedas, tartaruga e caranguejos, poça de maré; naufrágio: mastro quebrado com âncora, canhão com balas, bote com boia, ossada de megalodonte, baú com moedas e tocha; Atlântida: ruína de colunas, santuário do tridente com lâmpadas-água-viva, concha gigante com pérola, monumento de cavalo-marinho no pedestal, arco com dourado);
  - pé da parede: alga/coral (lâmpada-água-viva na Atlântida) a cada ~26 studs;
  - topo das paredes: coral, alga, foca / tocha, âncora / lâmpada, coluna;
  - no mar ao lado: rochedos, navios naufragados, monumentos de Poseidon (Atlântida);
  - na arena: peças médias (coral, rocha, baú, coluna quebrada) longe dos pontos de nascimento, e miúdas na altura do tornozelo (capim marinho, conchas, estrelas, pedrinhas, moedas).
  - Total: 62 a 166 peças por fase (fase 18 = chefe, 166), ~10,2 mil partes novas, todas ancoradas, sem colisão, sem toque e sem consulta.
- Rochas da biblioteca (lilás) repintadas como pedra de recife. Paredão do fim repintado com as cores da Atlântida + 2 tridentes e 4 lâmpadas (`EndCliff.OceanCrown`).
- Testado em Play: fases 37, 44, 50 e 54 (chefe The Sea King) carregam e lutam, sem erros no console. Câmera do Studio voltou para Fixed.
- Backup: `ServerStorage._Backup_2026-11-30_W3Decor` (cenários do hub, das 18 fases, EndCliff, SeaLife e a lista das posições das árvores).
- Não conferido: desempenho no celular com o World 3 inteiro (StreamingEnabled ajuda; ~38 mil instâncias no `TrainingGrounds3`). **Place não salvo pelo Claude.**
- **Teleporte do World 3 no menu Worlds (dono: "cadê o teleporte do world 3"):** no `StarterGui.GameUI.Main.Worlds.List.World3` o botão `Travel`, o `State` e a `MapPreview` estavam `Visible = false` (sobra do card "Coming Soon"); o `OrbitWorldsClient` só troca textos, então o card aparecia roxo e vazio. Ligados como no World 2, título na mesma posição do World 2. Foto `OrbitTraining.WorldPreviews.World3` refeita a partir do hub atual + mar/farol (a antiga ainda tinha cactos, caixotes e palmeiras; cópia antiga no backup `_Backup_2026-11-30_W3Decor`). Testado em Play: card com foto e Teleport, viagem ao World 3 (4000, 4.7, 0), "You are here" depois. O portal no fim do World 2 (fase 36) também levou ao World 3 no teste.

## 2026-11-30 — World 3: lagos, baús e árvores (dono: "os lagos nas decorações estão flutuando, os baús estão virados pra parede e as árvores estão finas igual papel, use árvores do nosso pack de 600+ assets")
- **Poças de maré (`TidePool`, 14 nas fases do recife):** a água era um bloco 14×14 em pé (parecia lago flutuando). Refeitas: disco de água deitado no chão (cilindro 6,5 de diâmetro) com as pedras em anel ao redor; 22 itens que ficavam dentro da poça foram afastados para fora do anel.
- **Baús (`TreasureChest`, 47):** virados com a frente (fecho dourado e moedas) para o meio da arena nas fases e para a praça no lobby.
- **Itens flutuando:** 9 assentados no chão. (Os que pareciam flutuar no topo das paredes estão apoiados nas peças `CapOverhang` a 24 studs; não flutuam.)
- **Árvores "de papel" trocadas:** todos os leques de coral (`CoralFan`) e as algas altas soltas (`Kelp`, `KelpClump`) do World 3 saíram. No lugar, árvores do pack de 600+ (`AssetLibrary.StudNature600`): fases do recife = palmeiras (`PALM_TALL/SMALL`) e mangue (`TREE_MANGROVE`), naufrágio = mangue, Atlântida não tinha (mantém colunas e lâmpadas). Fases: 200 itens finos trocados por 50 árvores + 102 plantas sólidas do pack (`BEACH_PLANT`, `JUNGLE_BUSH`, `BEACH_GRASS`). Lobby: 35 trocados por 12 árvores + 18 plantas; os 30 leques dentro das floreiras viraram corais redondos. Árvores a 16–18 studs uma da outra, fora da faixa de luta, dos inimigos, dos pads e dos portões (`W3DecorPlacer`, sem encostar em outro item).
- Backup antes das mudanças: `ServerStorage._Backup_2026-11-30_W3DecorFix`. Câmera do Studio de volta para Fixed. **Place não salvo pelo Claude.**

## 2026-11-30 — Limpeza e otimização do place (dono: "o studio está travando bastante, otimize e exclua tudo que não usamos há mais de 4 dias")
- Antes: 469 mil instâncias (ServerStorage 355 mil, Workspace 68 mil). Depois: ~405 mil.
- **Excluídos (71 itens, 74.810 instâncias):** todos os `_Backup_*` e fontes de importação datados até 2026-11-25 (`NewDummySources_*`, `MiniBossSources_*`, `PetSources_*`), menos os protegidos na seção "Do not touch".
- **Mantidos:** backups de 26 a 30/11 (21 itens), os 9 backups da seção "Do not touch" (aguardando o dono), `SpawnLayoutBefore`, `TrainingYardOriginal`, `OriginalMapParts`, `Templates`, `GameUITemplate`, `RBX_ANIMSAVES`, `SkeletonBoss` e todos os kits/modelos usados por scripts.
- **World 3:** 322 luzes (PointLight) tiradas de peças pequenas repetidas (164 lâmpadas-água-viva, 55 tochas, 47 baús, 29 boias, 15 tridentes, 12 ostras). As partes Neon continuam brilhando. Ficaram 20 luzes (farol, portões, portal, prédios do lobby, vitrines).
- **Sombras:** desligadas em 1.419 peças de decoração (menores que 30 studs ou Neon) nos 3 mundos.
- Testado em Play: o jogo carrega sem erros. **Place não salvo pelo Claude.** As versões antigas continuam no histórico de versões do Roblox.
- **Segunda rodada (dono: "se forem coisas que não iremos usar mais com certeza pode excluir"):** excluídos os 9 backups antigos da seção "Do not touch", `SpawnLayoutBefore`, `TrainingYardOriginal`, `OriginalMapParts` (31.611 instâncias; nenhum script apontava para eles) e `Templates.UIverse Nametag Kit` (o kit já está instalado no jogo). Mantidos por estarem em uso ou serem fonte: o resto de `Templates` (VFX das habilidades/cutscenes, animais, ovos, auras, pack Brainrot), `OrbitEventTemplates` (clima), `GameUITemplate`, `StudsV2Kit`, `RBX_ANIMSAVES`, `SkeletonBoss`, `OrbitBattleAssets`, `UltimateAdminAbusePack` e os backups de 26 a 30/11. Place: 469 mil → 373 mil instâncias (ServerStorage 355 mil → 249 mil). Testado em Play: carrega sem erros. **Place não salvo pelo Claude.**

## 2026-11-30 — Novo Lich do World Boss e 6 dummies oceânicos no World 3 (dono: "importei um boss no workspace para substituir nosso lich atual, veja se está muito pesado e se dá pra fazer animações e ataque com ele, também importei 6 dummies para colocar no world 3")
- **Peso:** chefe = 1 MeshPart com skin (`ConnectedShell`), 4.000 triângulos, 1 textura, 9 bones. Dummies: 3,8k–8,4k triângulos cada. Tudo leve (limite de 20k por malha).
- **Chefe:** o novo Lich (encapuzado com foice) agora é o `ServerStorage.OrbitWorldBossModels.Umbra`. O nome "Umbra" foi mantido, então votação, ataques e VFX do Umbra continuam iguais. O Umbra de voxel antigo está em `ServerStorage._Backup_2026-11-30_UmbraVoxel`.
  - Escala ajustada para a altura do antigo (≈39 studs antes do BossScale). O pivô está virado para que a frente da malha seja o -Z (o jogo vira o chefe para os jogadores). Atributos: `JointRig`, `BoneRig`, `HoverOffset=4`.
  - Peças invisíveis `handL` (Hand.L), `handR` (ponta da foice) e `head` seguem os bones a cada frame. Os VFX de mão e boca saem delas.
  - `OrbitWorldBossClient`: `buildJoints` reconhece `BoneRig` e `animateBoneRig` anima o `Bone.Transform` (poses escritas no espaço do modelo e convertidas para o bone):
    - parado: levitação e robe/cauda balançando;
    - CleaveCone: foice puxada e golpe lateral girando o tronco;
    - Slam: foice por cima da cabeça e golpe para baixo;
    - Barrage/NormalStrike: golpe e mão esquerda conjurando;
    - Sweep (lasers em cruz): braços abertos;
    - Nova/Enrage/VoidBlink: sobe, braços abertos, cabeça para cima.
  - Testado em Play com `OrbitTriggerWorldBoss:Fire("Umbra")`: aparece, levita, encara o jogador, ataques e lasers funcionam, console sem erros.
- **Dummies do World 3** (`TrainingGrounds3.Hub.Landmarks.TrainingYard`): reduzidos a 1/15, virados para a TrainingPosition, peças `Fig_*` com `DummyFigure` (o tilt do hit funciona) e o bullseye na frente do torso. Nomes dos modelos, requisitos e multiplicadores não mudaram.

  | Slot | Novo nome | Requisito |
  |---|---|---|
  | Sand | DIVER DUMMY | R46 ×150 |
  | Cactus | CORAL CRAB DUMMY | R50 ×200 |
  | Mummy | PIRATE DUMMY | R54 ×280 |
  | Scarab | CAPTAIN DUMMY | R58 ×380 |
  | Nomad | KRAKEN DUMMY | R62 ×520 |
  | Golem (Robux, área Arcane) | LOBSTER KING DUMMY | Robux, igual |

  - As figuras antigas estão em `ServerStorage._W3OldDummyFigures`. Os 3 de Robux restantes (Void, Inferno, Celestial) seguem com o visual do World 2.
- Os modelos "Scene" importados foram removidos do Workspace. **Place não salvo pelo Claude.**
- **Correção (dono: "Volte o golem"):** o dummy de Robux `GolemDummy` do World 3 voltou a ser o golem ARCANE DUMMY (figura, nome, cor e bullseye copiados do World 2). O rei lagosta ficou guardado em `ServerStorage._W3SpareDummyFigures.LobsterKingFigure`, já na escala certa, para usar depois. No World 3, só os 5 dummies de rebirth são oceânicos.

## 2026-11-30 — Skills das armas do World 3 (dono: "agora vamos fazer as skills das armas do world 3, elas tem que ser feitas da mesma forma idêntica do world 1 e 2")
- Novo módulo `ReplicatedStorage.OrbitTraining.OrbitW3Specials`, no mesmo formato do `OrbitW2Specials`. O kit de ferramentas foi copiado dele: um relógio de efeito por cast (`OrbitFXFreeze` congela), cartão de título com raridade, beats nos tempos de dano do servidor, camadas do template (`ReplicatedStorage.VFX`) e a `AnimeLayer` por cima (clones nos hits e finisher).
- `OrbitSpecialsClient` carrega o W3 logo depois do W2. `Specials` ganhou Hits e sons próprios das 13 armas, e `Specials.Borrow` ficou vazio: nada mais é emprestado do W1 ou W2. `SpecialPoses` ganhou a pose do corpo de cada arma.
- Cada arma é um degrau acima da anterior e acima do World 2 (LEGENDARY → GODLY). A AnimeLayer vai do tier 4 ao 10 (o W2 vai do 1 ao 10).

| Arma | Skill | Hits (s) | O que acontece |
|---|---|---|---|
| Driftwood Harpoon | TIDE HARPOON | 0,35 / 0,62 / 1,1 | 2 arpões em jatos d'água; arpão gigante cai do céu e sobe um gêiser |
| Coral Fang | CORAL BITE | 0,3 / 0,52 / 0,74 / 1,2 | 3 cortes com espinhos de coral; mandíbula de coral fecha no alvo |
| Barnacle Crusher | BARNACLE QUAKE | 0,45 / 0,75 / 1,05 / 1,45 | 3 marteladas com pedras; martelo gigante, anel de tremor e 6 gêiseres |
| Cursed Pirate Hook | CURSED HOOK | 0,4 / 0,7 / 1,0 / 1,5 | ganchos fantasmas em correntes verdes; gancho gigante sobe de um poço fantasma |
| Nautilus Chakram | NAUTILUS SPIRAL | 0,35 / 0,55 / 0,75 / 0,95 / 1,55 | chakram em espiral dourada cortando; mergulha num redemoinho |
| Urchin Mace | URCHIN BARRAGE | 0,3 / 0,48 / 0,66 / 0,84 / 1,45 | chuva de ouriços; maça gigante explode em espinhos |
| Tidebreaker Anchor | TIDEBREAKER | 0,55 / 1,0 / 1,7 | âncora girando na corrente; cai do céu com uma onda gigante |
| Manta Ray Blade | MANTA SWEEP | 0,4 / 0,62 / 0,84 / 1,06 / 1,7 | 4 raias espectrais cortando; raia gigante mergulha |
| Jellyfish Core | JELLYFISH STORM | 0,5 / 0,8 / 1,1 / 1,4 / 2,0 | águas-vivas com raios; água-viva gigante descarrega (cúpula elétrica) |
| Sea Serpent Whip | SERPENT TIDE | 0,4 / 0,65 / 0,9 / 1,15 / 1,9 | 4 chicotadas; serpente marinha se enrola e ataca |
| Abyssal Trident | ABYSSAL JUDGEMENT | 0,5 / 0,85 / 1,2 / 2,0 | 3 tridentes de portais; tridente gigante num pilar d'água, o chão racha em 3 |
| Leviathan Fang | LEVIATHAN REND | 0,35 / 0,55 / 0,75 / 1,1 / 2,1 | garras e corte em X; boca do leviatã sai do chão e morde |
| Black Tide Singularity | BLACK TIDE COLLAPSE | 0,6 / 0,9 / 1,2 / 1,5 / 1,8 / 2,4 | singularidade de água negra puxa tudo; colapsa e explode com 6 gêiseres |

- Testado em Play com o preview do Studio (`PreviewWeaponSpecial`): as 13 rodaram sem nenhum aviso ou erro no console, com capturas do Black Tide, da Tidebreaker e da Leviathan. **Place não salvo pelo Claude.**

## 2026-11-30 — Skills do World 3 refeitas: v2 com água texturizada e criaturas (dono: "ficou bom mas tá praticamente idêntico ao do world 2, queria habilidades novas, talvez alguma animação texturizada de água, ou jogando peixes, algo criativo, novo, bem visual")
- **Substitui a tabela da seção anterior.** A v1 está em `ServerStorage._Backup_2026-11-30_W3SpecialsV1`.
- O `OrbitW3Specials` mantém só a parte técnica do W2 (relógio de efeito e cartão de título). Saíram a AnimeLayer (clones, barras pretas), os sigilos e os cortes do slash pack, que deixavam tudo igual ao W2.
- **Assets novos em `ReplicatedStorage.OrbitTraining.W3FX`:**
  - `Water`: emissores de água animada (flipbooks) copiados de `Templates/Alot vfx` (Particle Pack Water Based e Golden Particle Pack Anime): water9, WaterSlash, AnimeWater1/2, AnimeSplash, Water1/3/4/5, Pulse, mist, shards, Fishes2 e outros.
  - O `bubbles` original (16694595394) não é liberado para o jogo e foi trocado por um sprite de bolha (456477850).
  - `Creatures`: 20 criaturas de `Templates/Animals`, malhas com skin e cabeça em −Z: Whale, Skeleton Megalodon, Swordfish, Sailfish, Tuna, Barracuda, Stingray, Pufferfish, Jellyfish, Crab, Turtle, Goldfish, Lionfish, Butterflyfish, Regal Angelfish, Moorish Idol, Coral Goby, Boxfish, Kraken, Aqua Dragon.
  - As criaturas nadam curvando os bones em onda (`creature().swim`) ou balançando os membros (`.wave`, para kraken e caranguejo).
- **Base comum:**
  - `whit`: golpe de água com explosão 8×8, slash de água, gotas e splash no chão.
  - `crash`: finalização com anéis de água, névoa, chuva de gotas e bolhas.
  - `waterPortal`: portal de água girando.
  - Tom azul "debaixo d'água" no começo de cada cast.

| Arma | Skill nova | Hits (s) | O que acontece |
|---|---|---|---|
| Driftwood Harpoon | BIG CATCH | 0,35 / 0,62 / 1,15 | arpão com jato d'água; atum gigante pula do portal e cai em cima |
| Coral Fang | REEF FRENZY | 0,4 / 0,65 / 0,9 / 1,35 | cardume de peixes tropicais circula e atravessa o alvo |
| Barnacle Crusher | CRAB CRUSH | 0,5 / 0,85 / 1,2 / 1,6 | caranguejo gigante sai da areia, dá botes e pula em cima |
| Cursed Pirate Hook | GHOST SHIP | 0,55 / 0,85 / 1,15 / 1,7 | navio fantasma atira balas de canhão e mergulha no alvo |
| Nautilus Chakram | WATER TORNADO | 0,4 / 0,65 / 0,9 / 1,15 / 1,65 | tornado de água texturizada com peixes girando; explode |
| Urchin Mace | PUFFER BOMBS | 0,35 / 0,55 / 0,75 / 0,95 / 1,55 | baiacus incham e estouram; baiacu gigante explode em espinhos |
| Tidebreaker Anchor | TSUNAMI | 0,6 / 1,0 / 1,75 | âncora; onda gigante (parede de vidro + água presa às peças + crista de espuma) com 3 tartarugas surfando |
| Manta Ray Blade | STINGRAY SQUADRON | 0,4 / 0,62 / 0,84 / 1,06 / 1,7 | esquadrão de arraias; arraia gigante mergulha |
| Jellyfish Core | JELLY STORM | 0,5 / 0,8 / 1,1 / 1,4 / 2,0 | 5 águas-vivas com raios; água-viva gigante descarrega |
| Sea Serpent Whip | AQUA DRAGON | 0,4 / 0,65 / 0,9 / 1,15 / 1,9 | chicotes de água; dragão de água sai do portal, dá a volta e mergulha |
| Abyssal Trident | KRAKEN CALL | 0,5 / 0,85 / 1,2 / 2,0 | tridente abre o abismo; kraken sobe, ataca e esmaga |
| Leviathan Fang | MEGALODON | 0,4 / 0,7 / 1,0 / 2,1 | tubarão circula com a barbatana de fora, morde e salta de baixo do alvo |
| Black Tide Singularity | WHALE FALL | 0,6 / 0,9 / 1,2 / 1,5 / 2,4 | singularidade negra; baleia colossal cai em cima, chuva de peixes |

- `Specials`: hits, nomes e sons atualizados. `SpecialPoses` sem mudança.
- Testado em Play: as 13 sem nenhum aviso ou erro, 59–60 FPS durante os casts, e cada uma conferida em captura. **Place não salvo pelo Claude.**

## 2026-11-30 — Ovos do World 3 (oceano)
- Mesmo pipeline dos ovos anteriores: `assets/eggs/voxel/eggs_voxel.py`, funções `coral_reef` e `abyss` em `EGGS` (`ev.build_all(["CoralEgg","AbyssEgg"])`).
- **CoralEgg**: turquesa de laguna com crista de espuma, faixa dourada em zigue-zague, pintinhas de coral, arbusto de coral rosa e azul-piscina no topo, estrela-do-mar laranja na frente, areia e conchas no pé.
- **AbyssEgg**: azul-meia-noite e violeta com runas de losango ciano (padrão dos pets do oceano), faixa dourada com gemas ciano e magenta, coroa dourada com dois chifres e a isca luminosa de peixe-pescador no topo, anel violeta e pontas de tentáculo no pé.
- Saída: `out_CoralEgg/CoralEgg_rig.glb` e `out_AbyssEgg/AbyssEgg_rig.glb` (~3k tris cada), com prévias em `out_<Egg>/render/<Egg>_tex.png`.
- **Proposta de pets** (os 10 pets do oceano em `assets/pets/*Pet_rig.glb`, que ainda não estão no Studio):
  - Coral Egg: CoralCrab, TempleTurtle, Nautilus, CoralAxolotl, RoyalSeahorse.
  - Abyss Egg: LunarJelly, AbyssAngler, CelestialManta, SpectralSerpent, KrakenKing.
- **Próximo:**
  - O dono importa os 2 .glb dos ovos e os 10 pets no Studio.
  - Montar `VoxelEggs` (escala 0.32 + Highlight), `EggModels/{Base,Gold,...}`, `EggIconModels` e o terraço do World 3 (trocar Sand e Pharaoh).
  - Preencher o PetsConfig (preços, odds e multiplicadores) e rodar o `balance_sim.py`: os pets são o maior multiplicador, então o ritmo de 3h40–3h51 vai mudar.

## 2026-11-30 — Pets do World 3 (oceano), formato dos pets do World 2
- Feitos a partir das 10 folhas de referência do dono, no mesmo formato dos pets do World 2: pets chibi de blocos com contorno preto, um osso por parte e 4 tons por cor.
- Script: `assets/pipeline/blender-cel-outline/pets_world3.py`.
  - Funções novas para o detalhe pedido: `rbox` (bloco arredondado), `ball`, `cyl`, `diamond` (losangos concêntricos), `gem` (gema em engaste dourado), `swirl`, `curl` (tentáculo enrolado) e `sea_eyes` (olho ciano).
  - Para rodar: `pw3.build_all()`.
- **Coral Egg:**
  - CoralCrab: carapaça em 3 níveis com losangos, corais, olhos em hastes e estrela-do-mar.
  - TempleTurtle: casco com ondas, faixa dourada, emblema solar e templo nas costas.
  - Nautilus: concha redonda com espiral em relevo, faixas e calombos.
  - CoralAxolotl: brânquias de coral, escamas em losango e cauda de cristal.
  - RoyalSeahorse: corpo em S, coroa, peitoral com esmeralda e crista rubi. Voa.
- **Abyss Egg:**
  - LunarJelly: sino em 3 níveis com lua dourada, saia luminosa e 6 tentáculos. Voa.
  - AbyssAngler: bola com boca de presas, pontos ciano e isca luminosa.
  - CelestialManta: asas em degradê com constelação e estrela dourada. Voa.
  - SpectralSerpent: anel com espinhos de cristal, chevrons, faixas de âncora e leme, e crânio. Voa.
  - KrakenKing: manto com losangos verdes, coroa com chifres, colar de placas e 8 tentáculos com ventosas.
- Export em `assets/pets/export_world3/`:
  - `<Pet>.fbx`, `<Pet>_Rig.luau`, `<Pet>_rig.json` e `textures/<Pet>.png`.
  - Prévias em `assets/pets/preview/world3/` (`sheet_coral.png`, `sheet_abyss.png`).
  - .blend em `assets/pets/world3_pets.blend`. O arquivo aberto do dono não foi salvo.
- Os .glb antigos `assets/pets/*Pet_rig.glb` (outro estilo, de outra sessão) não são usados.
- **Próximo:**
  - O dono importa os 10 FBX e os 2 ovos no Studio.
  - Depois: `_BlenderPetRig` (DATA), `BlenderPets`, roster no `_OrbitPetKit3`, PetsConfig, ovos no terraço do World 3 e `balance_sim.py`.

## 2026-11-30 — Pets do oceano no Studio + balanceamento dos ovos do World 3
- Os 10 FBX foram importados pelo dono. Fiz o rig com o `_BlenderPetRig` (DATA dos 10; erro de encaixe < 0,001 stud, todos virados para -Z) e guardei em `ServerStorage.BlenderPets`.
- Roster do `_OrbitPetKit3`: alturas 3,3 a 4,8; Manta 3,0 e Serpente 3,7, porque são largas. Montados com `Kit.buildSome` em `OrbitTraining.PetModels`.
- `Kit.Eggs` recebeu `CoralEgg` e `AbyssEgg` com `Voxel =` (falta importar os .glb em `VoxelEggs`).
- **PetsConfig** (odds 53 / 33,4 / 8,4 / 4,2 / 1%):
  - **Coral Egg**, 1Qa de Wins: Coral Crab ×600, Temple Turtle ×900, Nautilus ×1.400, Coral Axolotl ×2.100, Royal Seahorse ×3.250 (voa).
  - **Abyss Egg**, 3Qi de Wins: Lunar Jelly ×3K (voa), Abyss Angler ×5K, Celestial Manta ×8K (voa), Spectral Serpent ×13K (voa), Kraken King ×20K (Secret).
  - `WorldRobuxBoost[3]` 10 → **175**: os pets de Robux ficam um pouco acima dos pets de Wins do oceano (Celestial até ×21K, Chaos ×1,4K–×8,75K), como no World 2.
- **Curva do World 3:** 0,76 → **0,80**. Placas: fase 37 = 35.9Sx, fase 54 = 476No.
- **Simulador** (`balance_sim.py`, padrões novos; `NOW3EGGS=1` desliga os ovos):
  - Coral comprado em ~2h17 e Abyss em ~3h00.
  - **Zera o World 3 entre 3h38 e 3h55.** O rebirth mais longo leva 6–11 min.
  - Com os multiplicadores cheios (×2) e Abyss a 15Qa, o World 3 caía para 3h25.
- Backup: `ServerStorage._Backup_2026-11-30_W3EggsPets`.
- **Pendente:**
  - Os 2 ovos .glb ainda não foram importados. Depois: `VoxelEggs` (escala 0,32 + Highlight), `buildSome({}, {"CoralEgg","AbyssEgg"})`, `EggIconModels`, e no terraço do World 3 trocar SandEgg/PharaohEgg (x 4068 e 4080) por CoralEgg/AbyssEgg (EggId + TemplateEgg).
  - Imagens 2D para `EGG_IMAGES` (sem elas o roll usa o ovo 3D).
  - Teste de hatch em Play.
- **Coral Egg montado (2026-11-30):**
  - `VoxelEggs.CoralEgg` + Highlight.
  - Terraço do World 3: o slot `SandEgg` (x 4068) virou `CoralEgg`, com EggId, TemplateEgg na escala 0,264, placa "CORAL EGG" e preço 1Qa vindo do config.
  - `EggIconModels.CoralEgg` e `EggModels.CoralEgg` (Base + 4 mutações).
  - Testado em Play: hatch ×3 com a revelação 3D, pets seguindo o jogador e console sem erros.
- **Abyss Egg:** o dono importou o `OceanEgg` antigo (deixado em `workspace.EggBuild_OceanEgg`) no lugar de `out_AbyssEgg/AbyssEgg_rig.glb`. O slot `PharaohEgg` (x 4080) continua até a importação certa.
- **Abyss Egg montado (2026-11-30):**
  - `VoxelEggs.AbyssEgg` + Highlight.
  - O slot `PharaohEgg` (x 4080) do terraço do World 3 virou `AbyssEgg`, com placa "ABYSS EGG" e preço 3Qi.
  - `EggIconModels` e `EggModels` (Base + 4 mutações) prontos.
  - Em Play o hatch ×3 deu certo no servidor, e o painel do ovo mostra 53/33,4/8,4/4,2/1% com ×3K a ×20K.
  - A revelação não foi conferida porque o 3D do Studio ficou preto (também no modo Edit, problema de renderização do Studio).
- Terraço do World 3 agora: Chaos (Robux), Coral, Abyss, Celestial (Robux). Sand e Pharaoh saíram do World 3 e continuam no World 2.
- **Imagens 2D dos ovos do World 3** (arte do dono, cópias em `assets/eggs/voxel/art/CoralEgg_art.png` e `AbyssEgg_art.png`): Coral `89135103580705`, Abyss `135363714900049`, ambas imagens (tipo 1) do grupo. Entraram em `EGG_IMAGES` do `OrbitPetsClient`. O nome da imagem do Abyss aparece filtrado ("########"), mas a imagem é válida.

## 2026-12-01 — Pets do oceano do dono + World Bosses novos
- O dono importou 10 pets skinned (.glb de `Downloads`, uma MeshPart + Bones + clip "Idle" no `RBX_ANIMSAVES`) e 2 bosses. Eles **substituem** os 10 pets de bloco de 2026-11-30, que foram para `ServerStorage._Backup_2026-12-01_OceanPetsSwap.BlockOceanPets` e saíram do PetsConfig e do roster.
- **Animação sem upload:** o Idle de cada modelo virou um ModuleScript `BoneClip` (97 quadros, 24 fps, 7 números por osso). O cliente põe `Bone.Transform` a cada frame.
  - `OrbitPetsClient` ganhou `buildBoneRig` e `animateBones` (pets que seguem o jogador e vitrines).
  - O kit (`_OrbitPetKit3`) marca `BoneRig` em vez de `BlockRig` quando o modelo tem `BoneClip`.
- **Coral Egg** (×600 → ×3.250): Pebble Hermit (Common), Coral Clownfish (Rare, voa), Ember Sea Star (Epic), Twilight Sea Snail (Legendary), Coral Lobster (Mythic).
- **Abyss Egg** (×3K → ×20K): Polar Penguin (Rare), Prism Nudibranch (Epic), Ink Drop Octopus (Legendary), Moon Tide Seal (Mythic), Reef Hammerhead (Secret, voa).
- Multiplicadores, preços e chances iguais aos de ontem, então o balanceamento continua: World 3 zerado em 3h38–3h55.
- **World Bosses:** os ids `Ignis` e `Umbra` ficaram (votos, dados salvos, loja), mas os modelos e nomes mudaram.
  - **Ignis = ABYSSAL LEVIATHAN** ("Tyrant of the Deep Trench"), azul profundo e ciano. Escala guardada 1,91 (27 studs × 1,8 na arena); `ClipScale` 1,849 é a escala do import.
  - **Umbra = DROWNED ABYSSAL KING** ("Sunken Lord of the Abyss"), verde-mar e teal. Escala 2,6 (31 studs × 1,8).
  - `OrbitWorldBossModels` têm `BoneRig` + `BoneClip`, RootPart no pé e partes auxiliares `head`/`handL`/`handR` (`FollowBone`) para os efeitos.
  - `OrbitWorldBossClient`: `animateClipRig` = Idle importado + poses de ataque por boss. O Leviathan empina, dá bote, abre a mandíbula, varre o pescoço, bate as garras e balança a cauda. O King usa o braço da âncora para golpes, a garra de caranguejo para conjurar, gira o tronco e anda.
  - Cores dos efeitos trocadas para oceano, botões de voto LEVIATHAN / DROWNED, e avisos novos (TIDAL CHARGE, RIPTIDE BLINK, TSUNAMI STORM, DROWNED BARRAGE, TRIDENT CROSS BEAMS, ABYSSAL BREATH, ANCHOR SLASH).
- Testado em Play:
  - Pets seguem o jogador com os ossos animando.
  - Os dois raids sobem com o boss novo, nome no HUD e Idle animando, sem erros no console.
  - Não testado: ataques vistos de perto lutando (precisa clicar FIGHT).
- Backup: `ServerStorage._Backup_2026-12-01_WorldBosses` (modelos Ignis/Umbra antigos e os 3 scripts).
- **Pendente:** a Boss Shop ainda vende itens com o tema antigo (aura Ignis Sovereign, Umbra Eclipse, títulos WYRM SLAYER / LICH BANE, Pyroclast Blade…).

## 2026-12-01 — Boss Shop no tema do oceano + ataques e animações novos dos bosses
- **Loja.** Ids, TargetIds e atributos de posse ficaram iguais (quem comprou continua dono); mudaram nomes, textos, cores e efeitos.
  - Auras: IgnisSovereign virou **Leviathan Tide** (azul abissal) e UmbraEclipse virou **Drowned Crown** (verde-mar). Partículas, beams e luzes das `AuraEffects` foram recoloridas por matiz.
  - Títulos: WyrmSlayer virou **LEVIATHAN SLAYER** e LichBane virou **ABYSS BANE**. RAID CHAMPION e INFINITY BREAKER não mudaram.
  - Armas:
    - PyroclastBlade virou **Tidefang Greatsword**, com o especial **TSUNAMI CATACLYSM**.
    - AstralScythe virou **Drowned King's Trident**, com o especial **ABYSSAL REQUIEM**.
    - Mudaram as cores de PremiumSpecialFX, SlashPackFX e PremiumWeaponFX.
    - Modelos novos em `assets/pipeline/blender-cel-outline/weapons_boss_ocean.py`, no estilo voxel das armas do World 3. Export em `assets/weapons/export_boss_ocean/` (TidefangGreatsword.fbx, DrownedTrident.fbx), .blend em `assets/weapons/boss_ocean_weapons.blend` e prévia em `boss_ocean_preview.png`.
  - Backup: `ServerStorage._Backup_2026-12-01_BossShopOcean`.
  - **Pendente:**
    - O dono importa os 2 FBX. Depois eles substituem `OrbitTraining.PyroclastBlade` e `OrbitTraining.AstralScythe`, levando as partículas.
    - Ícones novos das 2 auras (os `Icon` ainda são a arte de fogo e vazio).
- **Ataques (`ReplicatedStorage.OrbitTraining.BossOceanFX`).** Feito como os especiais das armas do World 3:
  - Base: um relógio de efeito por ataque, flipbooks de água do `W3FX.Water`, criaturas do `W3FX.Creatures`, flash + corpo + cauda, ink escuro e tamanhos tirados do raio de dano do servidor.
  - Slam: água se junta nas mãos ou na boca, ondulações e bolhas no círculo, splash do tamanho do raio, 6 gêiseres e crista de espuma na onda pulável.
  - ChargeLane: um megalodonte-esqueleto de água puxa a investida, com splashes, gêiseres e rastro molhado.
  - VoidBlink (King): redemoinho na saída, gêiser na chegada, runa girando e 8 lanças de água.
  - CleaveCone: 3 garras de água (Leviathan) ou o arco dourado da âncora (King), com gêiseres.
  - Barrage e NormalStrike: bolha de água caindo do céu (Leviathan) ou barracuda ou peixe-espada arremessados (King).
  - Sweep: feixe em 3 camadas (ink, corpo, núcleo) com névoa na fonte e spray no chão; o King usa 4 feixes e uma runa.
  - Nova: esfera de mar acima do boss, tsunami de splashes e gêiseres até a borda.
  - Enrage: anel de gêiseres e a criatura do boss (Aqua Dragon ou Kraken) emergindo atrás.
  - Ambiente no boss: bolhas, névoa, gotas e uma luz na garra.
- `OrbitWorldBossClient` chama `OceanFX.cast` e mantém os telegraphs vermelhos, SFX, callouts e shake. Os efeitos neon antigos só rodam se o módulo falhar.
- Animação (`animateClipRig`): tremor no fim da preparação, recuo amortecido depois do impacto e cabeça seguindo o jogador local (até ±0,55 rad) quando não está atacando.
- Testado em Play: os dois raids, os ataques chegando (Slam, Charge, Strike, Sweep, Nova, Blink, Cleave), capturas congeladas e console sem erros.

## 2026-12-01 — Armas da loja de volta, auras de água, mira automática, admin UIverse
- **Armas da Boss Shop:** por pedido do dono, voltaram ao original (Pyroclast Blade / Astral Scythe: nomes, modelos, partículas, especiais VOLCANIC CATACLYSM / ASTRAL REQUIEM, cores do SlashPack), restauradas de `_Backup_2026-12-01_BossShopOcean`. O `weapons_boss_ocean.py` e o export ficam no vault, sem uso.
- **Auras** (ids iguais):
  - **Leviathan Tide** (IgnisSovereign) e **Drowned Crown** (UmbraEclipse) refeitas com emissores de água do `W3FX.Water`. Saíram as partículas de fogo e de raio; ficaram os beams em espiral, recoloridos.
  - Leviathan Tide: bolhas, redemoinhos de água azul, água subindo, névoa, anel pulsando, gotas nas mãos e splash nos pés.
  - Drowned Crown: peixes nadando em volta, bolhas, névoa verde-mar, cacos de água e uma coroa de brilhos dourados na cabeça.
  - **Pendente:** os ícones das 2 auras (Icon em Auras/WorldBossConfig) ainda são a arte antiga.
- **Mira automática do E:**
  - `OrbitBattleServer.findSpecialTargets` agora pega todos os inimigos vivos dentro de `Specials.AimRange`, do mais próximo para o mais longe (antes preferia quem estava no alcance básico e em linha de visão).
  - `OrbitSpecialsClient` mira o mais próximo e vira o personagem para ele, mesmo se estiver atrás (antes pegava o primeiro "à frente").
  - No raid do World Boss (arena) o E agora mira o boss (WorldBossRoot) e pontua via `OrbitWorldBossBurst`; antes não fazia nada lá.
- **Admin, um botão só (coroa do UIverse Admin Kit):**
  - Kit instalado conforme o README: `Workspace.HD Admin`, `StarterGui.AdminPanel`, `ServerStorage.UIverseJail`, `MaterialService.Studs`.
  - Auditado: o único código remoto é o loader oficial do HD Admin (MainModule 3239236979, modelo 857927023).
  - Cargo Dev do HD Admin = UserId 246721515 + grupo 570130698 rank 254/255. O Owner é o criador (preset).
  - Páginas novas na barra lateral, visíveis só com `IsDev`:
    - **+1 Orbit**: as ferramentas de dev pelo `OrbitDevCommand` (Wins, Power, Boss Coins, Levels, Rebirths, Pets, Pack, Skip Rebirth, Area, Stage #, Clear, Heal, Reset, Play Tutorial, e os novos **Boss: Leviathan / Drowned**, comando `WorldBoss` que dispara um raid).
    - **Events**: clima e sorte do antigo admin-abuse, pelas mesmas remotes.
    - **Tags**: abre a janela de Roles/tags sobre a cabeça.
  - Removidos: o quadrado ADMIN (`OrbitAdminButton` não é mais dado), o painel admin-abuse (o `attachPanel` retorna, mas as remotes e eventos continuam no servidor) e o tile H do Roles (escondido).
  - Correção: `SoundService.SFX` é uma Folder neste jogo e quebrava o AdminController na linha 63 (sem coroa e sem abas). Agora só usa se for um SoundGroup (também no ControlCards e no ToastController).
  - O backup do kit rodava um segundo HD Admin: a cópia foi apagada e os scripts do backup desativados.
  - Testado em Play: coroa visível, painel abre, OWNER, +Wins pelo Orbit (0 → 1000), Events e Tags funcionando.
  - **Celular não testado:** a ferramenta não emula celular. O painel e a janela de Roles se ajustam à tela (FitScale / doFit) e os botões usam Activated.
- Backups: `_Backup_2026-12-01_AdminMerge` (botão, Roles, painel abuse, OrbitDevPanel), `_Backup_2026-12-01_BossShopOcean`.
- Para salvar bans/cargos no Studio: Game Settings > Security > Studio Access to API Services. O HD Admin também pede Allow HTTP Requests (opcional).
