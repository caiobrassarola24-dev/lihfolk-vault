# Estudo do place de referência: "Mine with Brainrots! - SLBR.rbxl"

Lido no Roblox Studio em modo Edit pelo MCP em 2026-12-04, só leitura (nenhum script do place foi rodado ou copiado).
Arquivo: `C:/Users/caiom/Downloads/Mine with Brainrots! - SLBR.rbxl`. Capturas em `examples/previews/REF_slbr_*.jpg`.

## Onde ficam os modelos
- `ReplicatedStorage.Assets.Units`: 27 brainrots = 9 bases (Boneca Ambalabu, Capuccino Assassino, Chimpanzini Bananini,
  Frulli Frulla, Gangster Footera, Lirilì Larilà, Trippi Troppi, Trulimero Trulichina, Tung Tung Sahur) + variantes
  `Gold <nome>` e `Diamond <nome>` (mesma geometria, cores trocadas, 2 `ParticleEmitter`, sem AnimSaves).
- `Workspace.Extra Assets.Using Brainrots.{Normal,Gold,Diamond}`: cópias de exibição em escala ~1,7x
  (`Model:GetScale()` reporta valores diferentes de 1; o `StudsPerTile` das Textures escalou junto: 1,575 → 3).
- `ReplicatedStorage.Animations.{Idle,Movement,Mining}`: 1 `Animation` publicada por brainrot (27 ids).

## Estrutura de um brainrot (todos seguem o mesmo molde)
| Item | Valor medido |
|---|---|
| Classes | `Part` (Block) + `UnionOperation`; MeshPart só em 2 modelos (1-2 peças) |
| Peças | 9 a 48 BaseParts (Gangster 9, Boneca 15, Tung 18, Trippi 48) |
| Material | 100 % `Plastic`, Reflectance 0, CastShadow true, Anchored false |
| Unions | `UsePartColor = false` (multicor), `SmoothingAngle 0`, `RenderFidelity Automatic` |
| Root | `HumanoidRootPart` Part 0,52³, Transparency 0,5, CanCollide false, cor padrão #CF792D, no nível do chão (as peças ficam acima dele) |
| Controle | `Humanoid` (RigType R6 só como flag) + `Animator`; `PrimaryPart = HumanoidRootPart` |
| Juntas | `Motor6D` peça-a-peça (sem ossos invisíveis), **parentado ao Part0**, nomes soltos ("Part", "Union", "A", "AA") |
| Cadeias | pernas e braços em 3 segmentos (Upper → Lower → Foot/Hand); caudas e cascas em cadeias de 4-5 (`B → BB → BBB → BBBB`); antenas 3 segmentos |
| Acessórios | `Weld` parentado ao Part0 (taco na mão, rosto na cabeça) |
| Contorno | **nenhum**: zero `Highlight`/`SelectionBox` nos brainrots (só a lixeira do plot tem Highlight) |
| Decals / SurfaceAppearance / MaterialVariant | nenhum |

### Tamanhos (unidade nativa, em studs)
| Modelo | Caixa (L x A x C) | Cabeça | Tronco | Membro |
|---|---|---|---|---|
| Tung Tung Sahur (bípede) | 2,96 x 5,46 x 2,28 | 1,25 x 1,57 x 1,43 | 1,12 x 1,30 x 1,26 + quadril 0,97 x 0,37 x 1,06 | braço 0,20 x 0,87 x 0,20; perna 0,20 x 0,87 + 0,21 x 0,93; pé 0,50 x 0,13 x 0,35 |
| Trippi Troppi (quadrúpede) | 1,48 x 3,91 x 5,32 | 1,08 x 1,46 x 1,48 | corpo em 5 blocos encadeados 1,18 x 1,46 x 1,35 → 1,07 x 0,27 x 1,17 | pernas 0,17 x 0,48 x 0,14 → 0,13 x 0,38 → 0,10 x 0,31 |
| Frulli Frulla (ave) | 2,56 x 4,06 x 3,20 | 1,34 x 1,40 x 1,69 | 0,70 x 1,52 x 1,61 | perna 0,19 x 0,45 x 0,19; asa 1,00 x 1,98 x 0,10 |
| Lirilì Larilà (gigante) | 4,02 x 7,53 x 6,00 | — | partes até 3,8 | — |
Regras tiradas daí: altura 3,5-5,5 studs (7,5 no gigante); a cabeça é o maior bloco (~25-30 % da altura);
membros magros 0,13-0,21 de espessura; pés achatados (0,13 de altura).

## Studs: Texture por face (a chave do visual)
- Cada peça visível tem **6 `Texture`** (Top, Bottom, Left, Right, Front, Back), todas com a mesma imagem
  `rbxassetid://108893269524650`, `Color3` branco, `OffsetStudsU/V = 0`.
- A imagem tem **4 x 4 studs por tile** (medido: tile de 3 studs no modelo 1,7x mostra 4 studs) → passo do stud
  = `StudsPerTile / 4`.
- `StudsPerTile`: **1,575** em quase tudo (passo 0,39 stud); **1,24-1,35** nas peças finas de membro (maior lado ≤ 0,45);
  **2,1** no gigante de 7,5 studs. Não escala com o tamanho do modelo entre 3,5 e 5,5 studs.
- `Transparency`: **0,6** padrão; **0,8** em peças quase pretas (#1D1C18, #28271F, #212121, #2B2B2C, #484138);
  **0,7** nas muito claras (#F3E096). Contagem: 743 + 72 Textures a 0,6, 240 a 0,8, 60 a 0,7.
- Peças **sem** Texture: o rosto (Face union), olhos, badge, detalhes da boca — sempre lisos.
- Desenho do stud (close-up): quadrado arredondado ~55 % do passo, face um pouco mais clara, bisel claro em cima e à
  direita, escuro à esquerda e embaixo, transparente entre studs. Recriado em `assets/stud_tile_4x4.png`.

## Rosto
- Uma peça `Face` (Union multicor) soldada na frente da cabeça, 0,07-0,42 de espessura, sem studs.
- Olhos: retângulo branco com pupila preta quadrada e um brilho branco pequeno; sobrancelhas grossas escuras
  (#512F11 / preto), levemente inclinadas; nariz em bloco; boca = linha fina escura. Tudo geometria, nada de Decal.

## Paleta (cores base dos 9 brainrots)
Um tom dominante em ~80 % das peças + 1-3 acentos + escuros do rosto:
Tung #CF792D (16/18 peças) + #6A3E17 + rosto #512F11 · Trippi #FF682C (43/48) + #FFC694/#FFDDB7 ·
Chimpanzini #FCAC00/#CBCB67 + verdes #60A60F/#A3CB12 · Lirilì verdes #4C8F28/#5BAC30 + #887E54/#F3E096 ·
Capuccino #1D1C18 + #BFBFBF/#F9F2CF · Frulli #28271F/#484138 + #14438D/#BF5F1A · Trulimero #FFC47B + #DD5153 + #7A8C93.

## Iluminação (parte do visual)
`Lighting.Brightness 1,3`, `ClockTime 12`, `Ambient #D5E6FF`, `OutdoorAmbient #F6D0FF`, `ExposureCompensation 0,1`,
`EnvironmentDiffuseScale 0,33`, `EnvironmentSpecularScale 0,25`, `GlobalShadows on`,
**`ColorCorrection` Brightness 0,08 · Contrast 0,20 · Saturation 0,70** (deixa #CF792D com cara de laranja vivo na tela),
Blur desligado. O +1 Orbit já copiou essa iluminação.

## Animação
- Ids publicados em `ReplicatedStorage.Animations` (Idle / Movement / Mining por brainrot).
- `AnimSaves` (Model) dentro de cada unidade base com o `KeyframeSequence` de trabalho: `Priority = Action`,
  `Loop = true` (1 exceção), **1,0 s**, **3 keyframes** (0 / 0,5 / 1,0) e easing **Linear** na maioria;
  alguns com 5 chaves ou baked a 60 fps (Gangster, Trulimero).
- Amplitudes: sobe-e-desce 0,18-0,33 stud; cabeça 5-8°; braços 15°; asas ~30°; cadeias de cauda 4-10° por segmento
  (até 17-28° na ponta) alternando sinais; pernas com posição -0,2 no bob.

## O que dá para reproduzir no Blender (e como a skill faz)
| Do place | No pipeline |
|---|---|
| Parts em bloco | cada `K.part` = 1 Part (caixa) com tamanho/CFrame exatos |
| Unions de detalhe (rosto, curvas) | rosto = peças planas `K.face` soldadas; curvas = blocos em degrau. Union só se quiser fundir no Studio depois |
| 6 Textures de stud | geradas pelo builder com `StudsPerTile`/`Transparency` pelas regras acima; o Blender mostra o mesmo tile |
| Motor6D peça-a-peça + Weld | `parent=` vira Motor6D (pivô explícito), `weld=` vira Weld |
| Humanoid + Animator + AnimSaves | gerados; clipes viram KeyframeSequence prontos para o Animation Editor publicar |
| ColorCorrection | aplicada no render de preview (`grade`) para a folha bater com o jogo |
| Sem outline | `Outline = false` por padrão (casco/Highlight só no estilo +1 Orbit) |
