# Referência de mapa: "Trow Food for Animal" (low poly + stud)

<!-- tldr:start -->
> [!tldr] TL;DR
> - Faixas de bioma em sequência no eixo −Z, uma atrás da outra.
> - Os studs são todos textura, nunca geometria.
> - Só Part (Block) e WedgePart. Não há MeshPart nem Union nos props; as Unions aparecem apenas no GrassTop.
> - Sem sombras globais e com ambiente alto, as cores ficam chapadas e saturadas, que é o "look" cartoon.
>
> Cost: TL;DR ~120 tok · whole note ~2.1k tok. Read more: ## 1. Como o mapa é montado · ## 3. Como os props são construídos
<!-- tldr:end -->

Fonte: place `trow food for animal fully script.rbxl`, aberto no Studio em 2026-11-13. O dono quer este estilo de mapa no +1 Orbit.
Fica junto com [[Map image reference]] (pasta `Referencias/Mapa/`). Veja também `MAP_STYLE_STUD.md` e `Referencias/map_style_mygarden/`.

Arquivos desta pasta:
- `screenshots/`: Forest, Desert, Winter, Hell, Shadow Realm e Lobby, vistos no Studio.
- `catalog.json`: todos os props com nome dos 19 biomas. Para cada um: número de cópias, de peças, tamanho total (studs), as 4 cores principais e os tipos de peça.
- `props.json`: receita completa, peça por peça, de 10 props de exemplo: ForestTree, ForestRock, ForestBush, SavanaAcacia, WinterPine, TaigaSpruce, HellSpireRock, MythicCrystals, RuinsColumn e ShadowLampPost.
  - Formato de cada peça: `[forma, sizeX, sizeY, sizeZ, posX, posY, posZ (relativos ao pivot do modelo), rotX, rotY, rotZ (graus), corHex, material, MaterialVariant]`.
- `lane_forest.json`: chão, CrossLine, parede e GrassTop da faixa Forest, com as Textures.

## 1. Como o mapa é montado

- **Faixas de bioma em sequência** no eixo −Z, uma atrás da outra.
  - Cada faixa tem 80 studs de largura e é feita de pisos de 80×1×56.
  - Uma `CrossLine` de Neon (80×0.25×1, cor `adadad`) marca a divisão entre pisos.
  - Cada bioma fica 3 studs abaixo do anterior.
- **Pastas de cada bioma** (`workspace.Biomes.<Nome>`): `FloorSegments`, `WallSegments` (28 Wall + 28 GrassTop no Forest), `Wall` e `<Nome>Props`.
- **Paredes laterais**:
  - Paredes de terra: Parts grandes (30×42×24), cor `a05f35`, sem MaterialVariant, colocadas em x = ±55.
  - Por cima, o `GrassTop`: uma UnionOperation de 31×12×24 com variant Studs, que forma a "borda de grama" escorrendo pela parede.
- Ordem dos biomas e z do 1º piso:

  | Bioma | z |
  |---|---|
  | Forest | −78 |
  | Savana | −246 |
  | Desert | −414 |
  | Jungle | −582 |
  | Ocean | −750 |
  | Mountains | −922 |
  | Taiga | −1118 |
  | Winter | −1338 |
  | PrehistoricForest | −1582 |
  | DeepWaters | −1850 |
  | Hell | −2146 |
  | AncientRuins | −2490 |
  | MythicalParadise | −2890 |
  | ShadowRealm | −3430 |
  | HarvestFields | −4310 |
  | PhantomHarbor | −5390 |
  | NuclearWasteland | −6578 |
  | CursedCarnival | −8306 |
  | EclipseKingdom | −10034 |

- Os últimos 5 biomas usam só props genéricos `PropN`, com 2 a 5 peças cada e de 250 a 400 cópias espalhadas. Eles servem de "preenchimento" barato.
- Outras partes do workspace:
  - Lobby: Grass de 250×3×140 e Walls de 50×27×100 com GrassTop;
  - Plots, SellPlace, StarterArea e Leaderboards.

## 2. O "stud" (o segredo do visual)

Os studs são todos **textura, nunca geometria**. São duas camadas.

1. **MaterialVariant em MaterialService**, sobre o material Plastic:

   | Variant | Id | StudsPerTile |
   |---|---|---|
   | `Studs` | `rbxassetid://10509831729` | 1 |
   | `Universal` | `rbxassetid://10509840768` | 2 |
   | `Inlet` | `rbxassetid://10509827175` | 1 |
   | `Weld` | `rbxassetid://10509843977` | 2 |

   - Existem cópias escaladas, como `Studs@2.000`, com StudsPerTile = 1/escala.
   - Cerca de 43 mil peças usam `Studs`.
   - Regra prática:
     - **Studs** em topos, bases, pedras e chão;
     - **Universal** (stud liso, maior) em blocos de folhagem e troncos grandes;
     - **Inlet** em galhos finos e rotacionados.
2. **Texture "Checker"** em todas as 6 faces dos pisos e paredes:
   - `rbxassetid://406701836`, StudsPerTileU/V = 8, Transparency 0.8;
   - Color3 por bioma: grama `90ff1a`, terra `7c5824`;
   - isso dá o xadrez suave sobre o stud.

Materiais no mapa todo: Plastic 51,6 mil peças, Neon 4,2 mil (lava, cristais, lâmpadas, CrossLine) e Glass 41. Não há mesh nem textura de imagem nos props.

## 3. Como os props são construídos

- Só **Part (Block) e WedgePart**. Não há MeshPart nem Union nos props; as Unions aparecem apenas no GrassTop.
- Cada prop é **um Model** com 4 a 100 peças. A média é de 15 a 40.
- **Paleta de 2 a 4 tons por prop**:
  - um tom base;
  - um tom mais escuro para volume ou embaixo;
  - um tom claro para o topo;
  - um acento (Neon) quando brilha.
- Tamanhos em múltiplos de **0.375 / 0.75 / 1.125 / 1.5**, ou seja, grade de 3/8 de stud.
- Padrões que se repetem:
  - **Árvore redonda** (ForestTree, 18 peças):
    - tronco em 2 a 3 blocos empilhados que afinam (3.75 → 3 → 2.25);
    - base larga de 4.88×3.75 com 4 WedgeParts como raízes;
    - galhos finos (1.5×1.5×8, Inlet) inclinados ~30–35°;
    - 4 a 6 cubos de folha (6³ a 10×8×10) em 2 tons, `79ff13` e `a3ff1a`, espalhados.
  - **Pinheiro** (WinterPine com 76 peças, TaigaSpruce com 36):
    - camadas quadradas empilhadas que diminuem de 12 → 1 de largura e 3 de altura;
    - **cada camada é girada em Y** (0/15/30/45/60/75…), o que dá a silhueta "estrela";
    - na neve, uma placa fina branca (0.56–0.75 de altura) por cima de cada camada, mais "pingentes" de neve de 1.13×1.13×0.75 nas bordas.
  - **Acácia** (SavanaAcacia):
    - copa feita de placas largas e finas (25×1.5×13, 21×1.9×12) empilhadas com deslocamento;
    - galhos Inlet saindo do tronco em leque.
  - **Pedra** (ForestRock, HellSpireRock):
    - 2 a 3 blocos maiores levemente girados em Y (10–20°);
    - WedgePart no topo para o chanfro;
    - tufos de grama de 0.75×1.5×0.75 inclinados ±10–15° em Z na base;
    - pedra clara `c2baae` e escura `968d82`.
  - **Pináculo / espinho** (HellSpireRock):
    - torre de cubos de 2 de altura que afinam (4.88 → 1.13), alternando rotação Y de 0 e 45°;
    - "dedos" laterais inclinados;
    - base escura com uma placa Neon de lava (`ff4a12` / `c4180a`) quase na mesma altura.
  - **Cristais** (MythicCrystals):
    - prismas finos (1–2.3 × 3–8) com rotações aleatórias em X/Y/Z, de cor `6fe8ff` / `b8f6ff`;
    - pontas pequenas em Neon `3fffe8`;
    - base escura `1e1a36`.
  - **Coluna** (RuinsColumn):
    - fuste de 2.6×15.6 (Universal);
    - 4 "caneluras" finas coladas nas faces;
    - base e capitel em 2 degraus;
    - placa de musgo no topo.
  - **Poste** (ShadowLampPost): haste fina, braço inclinado e uma lanterna com núcleo Neon `ffc85a` dentro de uma gaiola de 4 barras.
- Cada bioma tem de 8 a 32 tipos de prop. Os de "herói" (árvores) têm 10 a 20 cópias; os detalhes (grama, arbusto, pedra) têm de 2 a 17.

## 4. Lighting (copiar igual)

| Objeto | Valores |
|---|---|
| Lighting | Ambient 185,185,185 · OutdoorAmbient 70,70,70 · Brightness 3 · ClockTime 12 · GlobalShadows **false** · EnvironmentSpecularScale 0.3 · ShadowSoftness 0.2 |
| Atmosphere | Density 0.25 · Haze 0 · Glare 0 |
| Bloom | Intensity 1 · Size 24 · Threshold 2 |
| ColorCorrection | Contrast 0.05 · Saturation 0.15 |
| DepthOfField | FarIntensity 0.1 · NearIntensity 0.75 · InFocusRadius 30 |
| SunRays | Intensity 0.01 |
| Sky | Bk 10930707221 · Dn 10930708281 · Ft 10930708925 · Lf 10930709518 · Rt 10930710052 · Up 10930710574 (`http://www.roblox.com/asset/?id=`) · SunAngularSize 21 |

Sem sombras globais e com ambiente alto, as cores ficam chapadas e saturadas, que é o "look" cartoon.

## 5. Para reconstruir um prop no nosso jogo

Cole o array do prop (de `props.json`) e rode no Command Bar.

```lua
local MS = game:GetService("MaterialService") -- precisa das MaterialVariants Studs/Universal/Inlet acima
local function build(name, parts, origin)
  local m = Instance.new("Model"); m.Name = name
  for _, e in ipairs(parts) do
    local p = Instance.new(e[1] == "WedgePart" and "WedgePart" or "Part")
    p.Size = Vector3.new(e[2], e[3], e[4])
    p.CFrame = origin * CFrame.new(e[5], e[6], e[7]) * CFrame.fromOrientation(math.rad(e[8]), math.rad(e[9]), math.rad(e[10]))
    p.Color = Color3.fromHex(e[11]); p.Material = Enum.Material[e[12]]; p.MaterialVariant = e[13]
    p.Anchored = true; p.TopSurface = Enum.SurfaceType.Smooth; p.BottomSurface = Enum.SurfaceType.Smooth
    p.Parent = m
  end
  m.Parent = workspace; return m
end
```

Regras do nosso projeto continuam valendo:
- use os templates (copie, não edite o original);
- trabalhe no estilo voxel/cartoon;
- outline preto só em personagens e pets, não nos props deste mapa;
- salve o place com Ctrl+S.
