# Estilo de mapa do +1 Orbit — "Stud clássico" (referência: My garden)

<!-- tldr:start -->
> [!tldr] TL;DR
> - Só Parts Plastic bloco, studs em todas as faces
> - Cor da tabela acima (nada de cor nova sem motivo; acentos só em pontos de interesse)
> - Formas orgânicas = 3–4 blocos sobrepostos e girados, base 5% maior
> - Medidas inteiras, nada flutuando, decoração Anchored + CanCollide off
> - Olhar com screen_capture de longe e de perto e comparar com os prints de referência
> - Não usar: MeshPart, Terrain, SmoothPlastic, Neon (exceto efeitos), materiais realistas, cilindros/esferas de Part.
>
> Cost: TL;DR ~160 tok · whole note ~1.7k tok. Read more: ## Regras de construção · ## Receitas (copiar e escalar) · ## Checklist antes de entregar algo no mapa
<!-- tldr:end -->

> Regra do dono (2026-11-13): **todo o mapa do +1 Orbit segue este estilo.** Sempre que pedirem para mexer, construir ou adicionar algo no mapa, construir assim. Lido peça por peça no place `My garden (4).rbxl` (aberto no Studio) em 2026-11-13.
> Prints: `Referencias/map_style_mygarden/` (overview, plot, closeup, road).

## A ideia em uma frase
Tudo é **Part bloco de Plastic com studs clássicos em todas as faces**, cores sólidas e saturadas, formas montadas com poucos blocos grandes **sobrepostos e girados** (45°/90°/135°) para virar silhueta orgânica. Sem MeshParts, sem texturas, sem Terrain, sem materiais realistas.

## Regras de construção
1. **Peça:** `Part`, `Shape = Block`, `Material = Plastic`. (No My garden: 6.335 Parts, 6.351 Plastic, 16 MeshParts só para cilindro e o texto "Soon".)
2. **Studs:** `TopSurface = BottomSurface = Front/Back/Left/Right = Studs` (ou `Universal`, que também mostra studs). 4.832 peças com studs nas 6 faces. Nada de Smooth (só peças técnicas/invisíveis). Em código: `for _, f in Enum.NormalId:GetEnumItems() do part[f.Name.."Surface"] = Enum.SurfaceType.Studs end`.
3. **Grade:** tamanhos e posições em inteiros (1, 2, 3, 4…); chão em placas grandes (ex.: 148×1×24, 760×1×31) e tiles 25×25.
4. **Silhueta orgânica com blocos:** um objeto "redondo" (moita, pedra, copa, ilha) = **3–4 blocos de tamanhos diferentes**, um deles girado 45° (Y = -45/-135), os outros a 0°/90°, deslocados um pouco entre si. Nunca um bloco só, nunca esfera.
5. **Camadas de terreno:** tampa verde por cima do "corpo" (terra marrom, areia ou pedra azulada). A base usa as **mesmas formas da tampa, ~5% maiores e mais baixas**, então a borda colorida aparece embaixo da grama (ilhas e barrancos).
6. **Detalhe pequeno espalhado:** tufos de grama (blocos finos), tiles de terra planos (0.2 de altura, 3–5 studs, girados 0/90), tocos, pedrinhas — sobre o chão, nunca flutuando.
7. **Sem CanCollide em decoração pequena**, Anchored em tudo.

## Paleta (Color3 das peças) — atenção à luz
A luz do place deixa tudo **muito mais claro e saturado** do que o hex sugere (Ambient branco + Brightness 3). Os hex abaixo são os das peças; o que se vê é a versão clara.

| Uso | Hex na peça | Aparece como |
|---|---|---|
| Grama principal / tampa de ilha | `506c28` | verde-limão vivo |
| Folhas, moitas, copa | `5f812f` | verde-folha |
| Grama dos tiles (xadrez) | `4f6b27` + `56732a` | dois verdes alternados |
| Pinheiro (folhas / tronco) | `475f23` / `664d36` | verde escuro / marrom |
| Tronco, terra, tiles de terra | `816244` | marrom-caramelo |
| Corpo de terra / areia | `887442`, `ac825a` | areia / marrom claro |
| Pedra, base de ilha, muros | `7b8c99`, `788996`, `6d7c88` | azul-claro pastel |
| Caminho / calçada | `648832`, `666a6c` | cinza-azulado claro |
| Estrada / esteira (com chevron) | `515456`, `363839` | cinza escuro |
| Água / chão do mundo | `0d69ac` | azul-turquesa |
| Placas de madeira | `705536`, `8c6a44` | madeira |
| Acentos (barracas, baús, "Soon") | `ff8c00`, `ffad29`, `781f18`, magenta | laranja/amarelo/vermelho/rosa |

## Receitas (copiar e escalar)
Medidas relativas à base do objeto (Y = 0 no chão).

**Árvore folhosa (≈25×23×24):** tronco `816244` 3.6×6.1×3.6 na base + 2.9×8.6×2.9 em cima; 3–5 galhos 1.4–2.1 de grossura girados 15–75° saindo do topo do tronco; copa = 4 blocos `5f812f` (≈12×5–7×10–17) entre Y 16–20, um girado -135°, os outros -90°.

**Pinheiro (13×21×13):** tronco `664d36` 4×4×4 → 3×6×3 → 2×6×2 → 1×4.5×1 empilhados; camadas de folha `475f23` quadradas 13×2×13 (Y 7.5), 10×2×10 (Y 11.5), 7×2×7 (Y 15.5), 4×1.5×4 + topo 2×3×2 (Y 19).

**Pedra (14×5×15):** 4 blocos `7b8c99`: 10.3×5.1×7.7 girado -45°, 9×3.9×9, 9×3.9×7.7, 9×2.6×7.7 deslocados (o mais alto no meio).

**Moita (16×5×16):** a mesma receita da pedra em `5f812f`.

**Ilha / morro flutuante:** 4 blocos de grama `506c28` (1 a 180°, 3 a -135°, alturas diferentes) + os mesmos 4 em `7b8c99` (ilha azul) ou `816244` (morro de terra) **5% maiores** e um pouco mais baixos. Pequena ≈24×9×22, média ≈73×21×66, grande ≈233×67×211.

**Barranco em degraus (beira do plot):** placas `506c28` compridas (160×1×5, 160×2×5, 160×4×11) em degraus, studs no topo.

**Tiles de terra no chão:** 6 placas `816244` 3–5 × 0.2 × 3–4, espaçadas ~1 stud, giradas 0/90.

**Plot / jardim:** placa de grama em xadrez de tiles 25×25 (`4f6b27` / `56732a` / `5f812f`), moldura de calçada `648832` larga com cantos em degrau, tufos + tocos + pedrinhas espalhados dentro.

**Placa de madeira:** poste `705536` 2×1×11 + painel `8c6a44` 10×1×6.

## Regras do dono que valem por cima do My garden (2026-11-13)
- **Sem sombras:** `Lighting.GlobalShadows = false` no +1 Orbit (o My garden tem sombras; nós não).
- **Xadrez em tudo:** chão, caminho e montanhas têm o padrão xadrez de 4 studs em dois tons. Chão/caminho = quadrados de Part (`GrassSquare`, `LavenderSquare`); montanhas/paredes = `Texture` "Checker" `rbxassetid://79331581842884`, 8 studs/tile, Color3 preto, Transparency 0.84, em todas as faces menos a de baixo. Toda montanha ou parede nova recebe esse Checker.

## Iluminação e céu do My garden (aplicar junto)
- Lighting: `Ambient = (255,255,255)`, `OutdoorAmbient = (70,70,70)`, `Brightness = 3`, `ClockTime = 13.1`, `GlobalShadows = true`, `ColorShift_Top/Bottom = (70,70,70)`, `EnvironmentDiffuse/SpecularScale = 1`, `GeographicLatitude = 0`, sem Atmosphere, fog longe (10000).
- Efeitos: Bloom (Intensity 0.1, Size 8, Threshold 4), ColorCorrection (Brightness 0.05, Contrast 0.1, Saturation 1), SunRays (Intensity 1, Spread 1); DepthOfField e Blur desligados.
- Sky `rbxassetid://591059642` (céu azul com nuvens), SunAngularSize 60.
- Texturas só em lugares específicos: esteira/estrada com chevron `rbxassetid://10051771444` (Top, 10–12 studs/tile, Transparency 0.8) e chão `rbxassetid://6372755229` (8 studs/tile, Transparency 0.8).

## Checklist antes de entregar algo no mapa
- [ ] Só Parts Plastic bloco, studs em todas as faces
- [ ] Cor da tabela acima (nada de cor nova sem motivo; acentos só em pontos de interesse)
- [ ] Formas orgânicas = 3–4 blocos sobrepostos e girados, base 5% maior
- [ ] Medidas inteiras, nada flutuando, decoração Anchored + CanCollide off
- [ ] Olhar com screen_capture de longe e de perto e comparar com os prints de referência
- Não usar: MeshPart, Terrain, SmoothPlastic, Neon (exceto efeitos), materiais realistas, cilindros/esferas de Part.
