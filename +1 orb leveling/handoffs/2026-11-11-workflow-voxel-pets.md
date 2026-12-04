# Handoff 2026-11-11 — workflow voxel com outline + 5 pets no Blender
<!-- tldr:start -->
> [!tldr] TL;DR
> - Vault: `assets/pipeline/blender-cel-outline/` com `SKILL.md` (texto do dono + seção do projeto), `bake_export_fbx.py` (igual...
> - Pesos: 0 vértices sem osso ou com mais de um.
> - `export_pet` (bake + FBX + script de rig) não foi rodado: `blockpet.export_pet` e o `_RIG_LUAU` ainda não foram testados nesta...
> - `bp.export_pet(nome, assets/pets/export, size=512)` rodado para os 5.
>
> Cost: TL;DR ~140 tok · whole note ~5.5k tok. Read more: ## Atualização — Flame Orb refeita + Energy Blade, Void Orb e 3 armas novas (ideias do dono) · ## Atualização — armas do Blender no jogo (testado em Play)
<!-- tldr:end -->


Pedido do dono: incorporar a skill `blender-cel-outline` e o `bake_export_fbx.py` ao workflow; todo asset do jogo passa a ser voxel, blocado, cartoon, com outline; fazer 5 pets nesse formato no Blender (referências de ovos/pets e vídeo do resultado em jogo).

## Feito
- Vault: `assets/pipeline/blender-cel-outline/` com `SKILL.md` (texto do dono + seção do projeto), `bake_export_fbx.py` (igual ao enviado), `blockpet.py` e `pets_world1.py`. Referências copiadas para `Referencias/Modelos/`. Regra de estilo em `Game rules.md` e `PROJECT_STATE.md`.
- `blockpet.py`: pet = lista de caixas `P(bone, cor, tamanho, posição, rot, outline)`; cada caixa 100% em um osso; `mirror`/`mirror_bones` (ossos terminados em L/R); `eyes()` = rosto padrão; `build_pet` cria `<Pet>_Rig` > `<Pet>` > `<Pet>_Outline` (casco invertido, Displace -0.06, material preto com backface culling, mesmos grupos + Armature); `check_pet`, `render_preview`, `export_pet` (chama `bake_export_fbx(pieces=True)` e escreve `<Pet>_Rig.luau`).
- Blender 5.2.2: Wolf (10 ossos), Bat (10), CrystalGolem (8), Dragon (12), VoidCube (5). 2,0 a 2,6 studs de altura, pés em z = 0 (Bat flutua 0,26), olhando para -Y. Salvo em `assets/pets/pets_world1.blend`; prévias em `assets/pets/preview/`.

## Conferido
- Pesos: 0 vértices sem osso ou com mais de um. Simetria em X: 0 vértices sem par (VoidCube: 64, o anel inclinado é de propósito).
- Outline cresce 0,035 stud por face além do corpo.
- Rig: girei um osso de cada pet (Head, Wing2L, ArmL, WingL, Crown); corpo e outline acompanharam juntos e voltaram ao lugar.

## Não feito
- `export_pet` (bake + FBX + script de rig) não foi rodado: `blockpet.export_pet` e o `_RIG_LUAU` ainda não foram testados nesta máquina.
- Nada importado no Studio; os pets do jogo continuam os do `_OrbitPetKit3`.
- Sem animações (idle/andar).

## Atualização — export feito (mesmo dia, pedido do dono)
- `bp.export_pet(nome, assets/pets/export, size=512)` rodado para os 5. Saída em `assets/pets/export/`: `<Pet>.fbx` (1 PNG embutido, peças rígidas sem armature), `<Pet>_Rig.luau`, `<Pet>_rig.json`, `textures/<Pet>.png`.
- Conferido: reimportei os 5 FBX no Blender. Wolf = 10 malhas (uma por osso), 1 material assado, ~1,5 × 2,9 × 2,4 studs. Render com backface culling (como o Roblox) igual ao modelo original, outline visível.
- `_RIG_LUAU` ainda não testado no Studio (falta o dono importar).
- Próximo: dono importa os 5 FBX no Studio (3D Importer); Claude roda os `_Rig.luau`, coloca em `PetModels` e troca o Normal Egg (hoje Wolf 45 / Gremlin 35 / Rumblepaw 15 / EvilWolf 5). Atenção: já existe um pet `Bat` (Chaos Egg) e um `Wolf` (Normal Egg) com esses nomes.

## Atualização — pets no jogo (dono importou os 5 FBX)
- Rig: `ServerStorage._BlenderPetRig` (mesma lógica dos `_Rig.luau`, dados embutidos). Os 5: erro de encaixe 0,000, escala 1,000, frente -Z, Motor6Ds na hierarquia dos ossos + AnimationController/Animator. Fontes guardadas em `ServerStorage.BlenderPets` (peças ancoradas, sem colisão/sombra).
- `_OrbitPetKit3`: `Source = "Blender"` (base em `ServerStorage.BlenderPets`); mutação = troca de `TextureID` quando `Textures[mutação]` existe, senão sem skin (o cliente cai no modelo normal). Roster: Wolf 2,5 / DuskBat 2,4 voa / CrystalGolem 2,8 / Dragon 2,9 / VoidCube 2,6 studs. `buildAll()` rodado.
- `PetsConfig`: pets novos + Normal Egg = Wolf 40, DuskBat 30, CrystalGolem 18, Dragon 9, VoidCube 3. O morcego novo chama "Dusk Bat" (id DuskBat) porque o "Bat" do Chaos Egg continua.
- Play: painel do Normal Egg com as 5 chances e silhuetas; OPEN 1 → "Gold Wolf" (modelo novo, cor normal); seguidores Dragon/DuskBat/VoidCube corretos (morcego voando). Sem erros.
- Pendente: 20 texturas de mutação em `assets/pets/export/textures/mutations/` (geradas com o mesmo tingimento do kit, mantendo outline e olhos) precisam de upload manual (Asset Manager → Bulk Import); depois preencher `Textures` no roster e rodar `buildAll()`. Animações (idle/andar) ainda não existem.

## Atualização — animação idle/andar (pedido do dono)
- `_OrbitPetKit3`: modelos `Source = "Blender"` (e skins) ganham atributo `BlockRig = true`; `buildAll()` rodado.
- `OrbitPetsClient`: `buildRig(model)` lê os Motor6D a partir do HumanoidRootPart; `animateRig` calcula cada peça (Part0 * C0 * T * C1⁻¹) e faz um `BulkMoveTo` por pet; pets sem `BlockRig` continuam com `PivotTo`. `boneTransform(nome, lado, t, andar, voa)`: Body (tombo lateral ±10° andando, respiração parado; inclinação suave voando), Head (contra-balanço), Leg* (pares diagonais, 34°), Arm*/Hand* (oposto à perna), Wing* (voadores 7→12 rad/s, Dragon batida lenta), Tail* (abano com atraso), Ear*/Horn* (piscada ocasional), Foot* (balança no voador, passo no chão), Crown (flutua e gira), Ring (gira). Mistura andar/parado suave (`walk`). Ritmo do passo = 11 rad/s, igual ao pulo do seguidor.
- Play: Dragon, Dusk Bat e Crystal Golem parados e andando; distância corpo-cabeça estável (peças não soltam); sem erros. Backup do cliente: `ServerStorage._Backup_2026-11-11_BlenderPets.OrbitPetsClient_beforeIdle`.

## Atualização — Rusty Knife no estilo novo (Blender, ainda não exportada)
- `blockpet.build_prop(nome, parts)`: modelo estático (arma/prop) = `<nome>` + `<nome>_Outline`, sem armature. `render_preview` corrigido para imagens em pé (o ortho_scale cobre o lado maior).
- `weapons_world1.py`: `rusty_knife()` — pomo e guarda de latão, cabo de couro com 3 voltas, lâmina de aço com lombada escura (+X), fio claro (-X), ponta em degraus voxel, ferrugem em blocos nas duas faces e 2 lascas no fio. Em pé: cabo embaixo, ponta em +Z (= +Y no Roblox, o "Blade" para cima que o jogo espera), 0,96 × 0,40 × 2,39 studs, 37 caixas, 612 triângulos com outline. Tiras de lombada/fio sem outline próprio (não dividem a lâmina).
- Arquivos: `assets/weapons/weapons_world1.blend` (cópia; a faca também está na coleção "Props" do `pets_world1.blend`), prévias em `assets/weapons/preview/`.
- Para ir ao jogo falta: export (`bake_export_fbx([faca, faca_Outline], ...)`, não em peças), dono importar, e trocar `ReplicatedStorage.OrbitTraining.RustyKnife` + pilar (o modelo de órbita precisa de uma peça chamada `Blade`).
- Obs. do processo: o envio de arquivos para o PC às vezes grava uma versão antiga quando o arquivo acabou de ser editado; gravar a partir de uma cópia com nome novo e conferir o conteúdo no Blender/listagem.

## Atualização — outline da Rusty Knife + Karambit
- Outline da faca: tiras sem outline (fio, lombada, lascas) passavam 0,03 da lâmina e cobriam a linha preta; agora ficam dentro. `blockpet.outline_gaps(parts)` (também no retorno de `build_prop` como `outline_gaps`) lista peças sem outline que saem mais de 40% da largura do outline — tem que voltar vazio. Faca: 624 triângulos.
- `weapons_world1.karambit()`: anel quadrado vazado, cabo escuro com bolsters de aço e incrustações turquesa, lâmina em degraus que sobe, curva para -X e desce numa ponta em gancho; fio turquesa na curva interna (lado/baixo/direita conforme o trecho), lombada escura na externa, serrilha para o polegar, brilho e faísca turquesa. 1,11 × 0,29 × 2,08 studs, 45 caixas, 756 triângulos, `outline_gaps` vazio.
- Ambas em `assets/weapons/weapons_world1.blend` (e na coleção "Props" do `pets_world1.blend`); prévias em `assets/weapons/preview/`. Ainda não exportadas.

## Atualização — Karambit mais curta embaixo + Twin Dagger cruzada
- Karambit: anel 0,4 e cabo 0,44 (a lâmina desceu 0,32); 1,06 × 0,29 × 1,76 studs.
- Twin Dagger = **duas adagas cruzadas em X** (dono: "ela é um modelo cruzado"). `_dagger()` = uma adaga esmeralda de uma ponta (pomo com pedra, cabo verde com faixas, anel e guarda dourados com pedra, lâmina menta com fio claro e faixa verde, ponta em degraus); `_place(parts, ângulo, deslocamento)` gira uma lista de peças em Y. Cruzam a 0,85 da base, ±24°, uma 0,075 à frente da outra. 0,93 × 0,41 × 1,63 studs, 40 caixas, 744 triângulos. Peças giradas não passam pelo `outline_gaps` (conferido nas prévias).
- Para modelos cruzados (pilares/órbita no estilo da referência), usar `_place` em vez de modelar torto.

## Atualização — Heavy Knife (cutelo pesado)
- `weapons_world1.heavy_knife()` (+ `WEAPONS["HeavyKnife"]`): mesma identidade do modelo atual do jogo (`_OrbitWeaponKit`: cabo vermelho com faixas escuras, lâmina larga de aço, listras laranja, furo de pendurar, rebites dourados, anel quadrado no pomo). Lâmina "laje" do fio claro (-X, x = -0,66) até a lombada escura (+X, x = 0,22), espessura 0,16 (mais grossa que as outras, para ler "pesada"), canto de corte em 2 degraus no lado do fio, faixa de ricasso escura, brilho. Lombada/fio divididos por degrau para cada tira ficar dentro de uma caixa com outline (`outline_gaps` vazio).
- 0,88 × 0,34 × 2,35 studs, 34 caixas, 564 triângulos com outline. Em `pets_world1.blend` (coleção Props, x = 9) e cópia em `assets/weapons/weapons_world1.blend`; prévias `HeavyKnife_front/_q/_back.png` e `weapons_world1_row.png` (as 4 armas lado a lado).
- Ainda não exportada nem importada (mesmo caminho das outras: `bake_export_fbx([HeavyKnife, HeavyKnife_Outline], ...)`, não em peças; o modelo de órbita do jogo precisa de uma parte `Blade`).

## Atualização — Kunai, Curved Saber e Flame Orb
- `weapons_world1.kunai()`: cabo escuro com 5 faixas vermelhas alternadas, colar dourado, anel no pomo, fita vermelha dupla (peças giradas), lâmina-folha em 7 degraus (diamante voxel) aço escuro azulado com fio claro dos dois lados e crista ciano dividida por degrau, ponta brilhante. 0,57 × 0,26 × 2,73 studs, 41 caixas, 744 triângulos.
- `weapons_world1.curved_saber()`: cimitarra violeta em 7 degraus que inclinam para a lombada (+X) ao subir; fio claro no lado -X, lombada roxa escura, sulco rosa nos degraus largos, ponta clara. Guarda dourada com caracol, arco de proteção dourado descendo até o pomo, gemas rosas (guarda e pomo). 0,75 × 0,29 × 2,42 studs, 38 caixas, 660 triângulos.
- `weapons_world1.flame_orb()`: orbe = 6 fatias empilhadas (cada uma 2 caixas cruzadas = quadrado arredondado), laranja escuro embaixo / claro em cima, coração amarelo nas 4 faces; berço de ferro com 4 garras nas diagonais e aro dourado, gema amarela na base; coroa de chamas em degraus (laranja → amarelo) e 4 línguas vermelhas inclinadas para dentro. 0,92 × 0,92 × 2,02 studs, 44 caixas, 960 triângulos.
- Todas com `outline_gaps` vazio. Em `pets_world1.blend` (Props, x = 12 / 15 / 18) e cópia em `weapons_world1.blend`; prévias `<Arma>_front/_q.png` e `weapons_world1_row.png` (as 7). Não exportadas.
- Processo: o primeiro envio do `weapons_world1.py` gravou a versão antiga de novo; resolvido gravando a partir de uma cópia com nome novo (`weapons_world1_v3.py` → `weapons_world1.py`) e conferindo o conteúdo dentro do Blender antes de rodar.

## Atualização — Flame Orb refeita + Energy Blade, Void Orb e 3 armas novas (ideias do dono)
- Ajudantes novos em `weapons_world1.py`: `_ball(parts, c, slices, colors)` (bola voxel: fatias empilhadas, cada uma = 2 caixas cruzadas + 1 quadrada → contorno redondo; `BALL` = fatias padrão de raio ~0,47), `_ring(parts, centro, raio, n, tamanho, cor, tilt, outline, phase)` (anel de caixas tangentes no plano X-Z, com inclinação opcional por Matrix), `_claw(...)` (garra curva em 7 degraus).
- `flame_orb()` **refeita** (dono: "não parece orb de magia"): bola de fogo flutuante sem berço — coração branco/amarelo aparecendo nas 4 faces, corpo laranja, base vermelha, brilho em cima à esquerda; anel inclinado dourado/vermelho orbitando (16 caixas), 3 brasas soltas e uma chama pequena no topo. 1,42 × 1,35 × 1,29 studs, 62 caixas, 1.296 tri.
- `energy_blade()` (Legendary): cabo escuro com 3 luzes ciano, pomo branco + gema ciano, emissor com núcleo violeta, guardas brancas em ângulo com luz ciano e aletas douradas, lâmina de luz ciano com núcleo branco e bordas violeta, ponta em degraus, 3 fragmentos flutuando de cada lado. 1,31 × 0,32 × 2,69, 32 caixas, 636 tri.
- `void_orb()` (Mythic): bola quase preta com faixa lilás e olho magenta (frente/trás), disco de acreção inclinado (anel roxo cristal de 20 caixas + anel magenta interno de 16), 6 cristais lilás/magenta apontando para fora. 1,86 × 1,78 × 1,76, 77 caixas, 1.752 tri.
- **Novas (não existem no jogo):** `eclipse_chakram()` — anel escuro (12 segmentos) com anel dourado de eclipse por dentro e linha dourada nas faces, 8 espinhos pretos em 3 degraus curvando no mesmo sentido com ponta dourada; 2,29 × 0,16 × 2,29, 80 caixas, 1.632 tri. `shadow_claw()` — 3 garras curvas violeta-escuro com fio magenta em leque (±20°), anéis prateados na base, barra dos nós com 3 luzes magenta, cabo com faixas prateadas e gema magenta; 1,67 × 0,24 × 2,46, 75 caixas, 1.296 tri. `flame_scythe()` — cabo escuro com 4 faixas vermelhas, colar de ferro, lâmina curva grande (8 degraus) com fogo laranja na borda de fora, vermelho na de dentro, núcleo brasa nas faces e 7 chamas subindo (laranja → amarelo → branco), espinho atrás; 1,84 × 0,24 × 2,86, 73 caixas, 1.356 tri.
- Todas com `outline_gaps` vazio. Props x = 18…33 no `pets_world1.blend` + cópia `weapons_world1.blend`. Prévias `<Arma>_front/_q.png`, `weapons_world1_row.png` (6 primeiras) e `weapons_world1_row2.png` (6 últimas). Nenhuma exportada.
- Para entrar no jogo, as 3 novas precisam de dados em `Weapons.lua` (preço/raridade/multiplicadores), pilar no `WeaponTerrace` e modelo de órbita com parte `Blade`. Orbs/anel (FlameOrb, VoidOrb, EclipseChakram) têm muitos triângulos para 40 cópias orbitando — conferir LOD no jogo.

## Atualização — export das 12 armas
- `bake_export_fbx([<Arma>, <Arma>_Outline], assets/weapons/export/<Arma>.fbx, size=512)` (não em peças) para RustyKnife, Karambit, TwinDagger, HeavyKnife, Kunai, CurvedSaber, FlameOrb, EnergyBlade, VoidOrb, EclipseChakram, ShadowClaw, FlameScythe. Cada arma foi levada para a origem só durante o export (as posições na coleção Props não mudaram).
- Conferido: cada FBX tem 2 PNG embutidos (corpo + outline); PNGs também em `assets/weapons/export/textures/`. Reimport no Blender de HeavyKnife, FlameOrb e ShadowClaw: 2 malhas (corpo + `_Outline`), textura do corpo colorida, do outline preta, escala 0,01 (= tamanho certo no Roblox, como os pets).
- Próximo: dono importa os 12 FBX no Studio (3D Importer, cada um vira corpo + outline com textura). Depois Claude troca os modelos de órbita/pilar (parte `Blade` + outline soldado, `CastShadow` falso no outline) e cria dados/pilares das 3 novas quando o dono definir preço/raridade.

## Atualização — armas do Blender no jogo (testado em Play)
- Imports do dono movidos de Workspace para `ServerStorage.BlenderWeapons/<Id>` (corpo `<Id>` + `<Id>_Outline`, MeshParts com textura).
- `ServerStorage._BlenderWeaponKit` (edit-time): `Kit.build(id)` = modelo de órbita com `Blade` (corpo) + `Outline` (sem sombra), centrado na origem só por posição (manter os eixos do import: ponta +Y, faces em Z), ancorado, sem colisão, no tamanho do modelo antigo (lado maior). `Kit.install()` troca `ReplicatedStorage.OrbitTraining.<Id>` e o `DisplayWeapon`/`CrossedBlade` de cada pilar (layout do `_OrbitWeaponKit`; orbs = uma cópia grande; TwinDagger = uma cópia em pé porque já é cruzada) e pinta o `PedestalGlow` com o `Accent`. Rodar: `require(game.ServerStorage._BlenderWeaponKit:Clone()).install()`.
- Trocadas: Rusty Knife, Karambit, Twin Dagger, Heavy Knife, Kunai, Curved Saber, Flame Orb, Energy Blade, Void Orb. Small Axe continua o modelo antigo (ainda não feita no Blender). Eclipse Chakram, Shadow Claw e Flame Scythe ganharam modelo de órbita em `OrbitTraining` mas ainda não estão em `Weapons` (sem preço/pilar).
- Efeitos (dono: "nas mais raras a partir da segunda fileira"): Kunai (Sparkles), Curved Saber (Star), Flame Orb (Ember), Energy Blade (Star + Sparkles), Void Orb (DarkFlame + Star) — emissores copiados dos modelos antigos; Eclipse Chakram (faíscas douradas), Shadow Claw (DarkFlame + Star), Flame Scythe (Ember + Star laranja). Primeira fileira sem efeito.
- Backup dos modelos antigos de órbita e dos pilares: `ServerStorage._Backup_2026-11-11_BlenderWeapons`.
- Play: Energy Blade equipada, 11 objetos orbitando e indo ao Dummy com rastro e brilho; sem erros novos (só os avisos de DataStore do Studio).


## Tremida, 3º degrau e VFX (2026-11-11)
- Causa da tremida: centenas de faces coplanares (0 a 0,01) entre caixas de cores diferentes (detalhes, faixas, decalques). `weapons_world1.zfix(parts)` (chamado no `build`) levanta cada face de uma caixa menor para +0,018 fora da maior (ou afunda 0,018 se escondida), em camadas. Sobra ≤2 pares por arma. Os 12 FBX foram reexportados (512px, 2 PNG cada) e o .blend salvo. O kit põe RenderFidelity Precise no corpo e no outline.
- Último pódio: UpperShowcases removido (backup `_Backup_2026-11-11_UpperPodium`), ImportedUpperDeck/UpperDeckTop +3 (topo 9,58), placa ORBIT WEAPONS em y 21,3, caveira +3, 4 degraus novos (Right/LeftTopStep1-4 + _Tread) de cada patamar lateral até o deck. Pilares clonados do VoidOrb: EclipseChakram x 81,2, ShadowClaw 71, FlameScythe 60,8 (mais barata à esquerda de quem olha, igual às outras fileiras), z 42,95.
- `_BlenderWeaponKit.Vfx`: emissores dos templates (Lightning Projectile, Purple1, Aura_VoidWalker, Aura_FlameCrown, Aura_ParadiseFlame, Aura_GoldenLockHeart, Aura_Sunshine, Aura_ShadowMonarch, Aura_DarkTyrant), tamanho em studs, Rate baixo, velocidade ≤2,5, vida ≤0,8.
- Testado em Play: as duas escadas sobem até o deck, os 3 pilares têm prompt, Flame Scythe equipada orbita sem erro no console.


## Chained Aura (2026-11-11)
- Import do dono (rig R6 sem nome no Workspace) -> backup em `ServerStorage._Backup_2026-11-11_ChainedAuraImport`, depois `Landmarks.ChainedAura`: pad (peças do pad do landmark Auras, base +2,5), `Showcase` (o rig, HRP e groundvfx ancorados, Animate removido, virado para +Z) e `Label` (placa clonada do landmark Auras: Title/Bonus/Price).
- Cor void: relógios/círculos roxo 170,90,255, corrente 130,60,255→255,64,224, névoa 80,30,160, luz 150,70,255.
- Versão vestível: `ReplicatedStorage.OrbitTraining.AuraEffects.Chained/HumanoidRootPart` (ChainClockL/R ±2,1 1,3 1,25 com emissores ×0,2, Chain até ChainClockL/RAnchor no chão, ChainSeal, ChainMist, ChainLight). Usa o `OrbitAurasClient` de sempre (qualidade/Reduced VFX).
- `OrbitAuraShowcaseClient`: veste o Showcase com o avatar do jogador local e pinta preço/prompt (BUY/EQUIP/EQUIPPED). O modelo precisa ser Persistent (com streaming o rig voltava sem as cópias).
- Testado em Play: compra pelo prompt (5M→2M Wins), EQUIPPED na placa, aura pequena no personagem andando com animação normal, boneco com cabelo/camiseta/cabeça do jogador, console sem erro.


## Dark Lord Aura (2026-11-11, substitui a Chained)
- Id `DarkLord` (Auras.Order, linha 12 do menu, SHOWCASES no server e no client). Kit `AuraEffects.DarkLord`: HumanoidRootPart (SigilL/R ±1,9 1,6 1,3 virados para trás, Seal, Glow, DarkAttachment do Aura_DarkRoger), LeftHand/RightHand e UpperTorso do Aura_DarkRoger (tamanho ×0,6/×0,55, rate ×0,7). Correntes e névoa removidas.
- Vitrine: rig em pé (juntas R6 padrão, braços 18° abertos), flutuando 0,6 acima do pad, kit ×1,6 com prefixo `Showcase_`.
- Bug do spawn: o acessório copiado para o boneco levava o `AccessoryRigidConstraint` preso na cabeça do jogador, e o jogador nascia puxado para dentro da vitrine. Agora toda junta/constraint da cópia é apagada. O boneco também se veste de novo quando o visual do jogador termina de chegar (contagem de acessórios/roupas).
- Testado em Play: nasce no Spawn (0,4,0) livre, compra pelo E (5M→2M), aura no personagem andando normal, boneco com cabelo/camiseta/calça/cabeça do jogador, console sem erro.
- Asas negras (dono, 2026-11-11, "em vez do rosto do leão"): saiu o `DarkAttachment` da raiz (emissor do Aura_DarkRoger com o rosto de leão). Entraram as asas do `Aura_quart` (UpperTorso: WingL/WingR, emissores BlackWing + BlackWing2 pretos sólidos e WingRim roxo 72% transparente, ×1,3, +0,7 de altura) e as penas (FeatherLeft/Right na raiz, roxo escuro). Vitrine igual, ×1,6.


## Especiais das armas (E) (2026-11-11)
- `ReplicatedStorage.OrbitTraining.Specials`: nome + `Hits` (segundos em que o dano cai) por arma, Cooldown 25.
- `OrbitBattleServer` (Burst): manda `fx:FireAllClients("Special", player, alvos, castTime, weapon)` e divide o mesmo dano total (3× ciclo) entre os Hits (`perHit = ceil(count/#hits)`). Sem `BattleThrow` no Burst.
- `ReplicatedStorage.OrbitTraining.SpecialVFX`: 25 kits copiados do 100+ Combat VFX Pack (Slash 12, RedSlash 22, Crescent 67, SparksRed/Orange/Blue 73/78/82, Electric 33, DomeBurst 13, StarBurst 14, Flash 7, Shatter 38, InkSplash 50, DarkBurst 54, BigBlast 58, InkBlast 19, FireRing 29, FireSparks 21, Shockwave 81, Ripple 83, Fireball 87, Tornado 59, Charge 48, Sparks 16, WindSwirl 26, Pillar 5 = ordem dos filhos do pack). Atributos EmitCount/EmitDelay do pack. Atributo Life = maior vida.
- `StarterPlayerScripts.OrbitSpecialsClient`: `play(kit, cf, {color, scale, amount})` tinge e escala; `ghost(id, tamanho)` clona o modelo da arma gigante; tremor de câmera só para quem usou; até 5 alvos; ignora casts a mais de 170 studs.
- Texturas do Crescent 106926966774026 e 14687560696 "not approved" (removidas).
- Testado em Play (Stage 5): METEOR pelo E real (dano chegou), e todos os 13 estilos disparados sem erro no console.
