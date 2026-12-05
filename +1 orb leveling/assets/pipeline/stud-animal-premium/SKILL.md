---
name: stud-animal-premium
description: "Workflow exato para criar no Blender um animal/pet/brainrot de studs no estilo dos modelos do place 'Mine with Brainrots' (Parts lisas em Plastic + 6 Textures de stud por peça, rosto plano sem studs, cabeça grande e membros finos, Motor6D peça-a-peça, Humanoid + AnimSaves) e levá-lo ao Roblox Studio com rig e animações. Use sempre que pedirem um animal, pet, criatura ou brainrot 'com studs', 'estilo brainrot', 'estilo Mine with Brainrots', 'igual aos modelos do place de referência', 'stud animal premium', ou um pet blocado com studs para o +1 Orbit, mesmo que Blender ou Roblox não sejam citados."
---

# stud-animal-premium

Cria um animal no estilo exato dos brainrots do place de referência (estudo completo, com números e paleta, em
`references/reference-study.md`; leia antes do primeiro modelo). O animal é escrito em Python, visto no Blender em
modo headless, e chega ao Studio como **Parts de verdade** (não MeshParts), do mesmo jeito que o place faz.
Por que Parts: o visual do place vem de Plastic + Texture de stud por face + iluminação; peças reais dão o mesmo
resultado sem bake, mantêm a densidade de studs certa em qualquer tamanho e deixam o rig editável no Studio.

Base: `lihfolk-stud-voxel` (studs por textura, caixas com dono único, clipes) e `blender-cel-outline` (render no
EEVEE, export para o Roblox, outline opcional). Esta skill troca o export de malha por um builder de Parts.

## Arquivos
| Arquivo | Para quê |
|---|---|
| `examples/capybara.py` | animal validado (quadrúpede, 38 peças, 15 juntas, Idle/Walk/Munch). **Copie e edite** |
| `scripts/studanimal.py` | runner do Blender: monta, renderiza (folha + GIFs), exporta `.json` + `_Build.luau` |
| `scripts/run.ps1` | `powershell -File scripts/run.ps1 <animal.py> [all\|render\|anim\|export]` |
| `scripts/BuildStudAnimal.luau` | molde do builder do Studio (o runner injeta os dados) |
| `assets/stud_tile_4x4.png` | tile de stud próprio (4 x 4 studs), refeito do close-up do place; `scripts/make_stud_tile.py` redesenha |
| `examples/previews/` | `REF_slbr_*` = capturas do place; `Capybara_*` = folha, GIFs e capturas no Studio |
| `examples/output_sample/` | `Capybara.json` e `Capybara_Build.luau` gerados |

Requisitos: Blender 4.2+ (usa o mais novo em `C:\Program Files\Blender Foundation`, ou `$env:BLENDER_EXE`),
`py` com Pillow + numpy. Roda headless: nunca mexe na cena aberta do dono.

## Workflow (siga na ordem)

### 1. Ficha do animal (antes de modelar)
Anote: o que é, 2-4 traços de assinatura (a capivara: focinho largo, laranja na cabeça, orelhinhas), o tom
dominante e 1-3 acentos, e os clipes: `Idle`, `Walk` (slot "Movement") e uma ação (slot "Mining" do place, ex.
`Munch`). Se houver imagem de referência, ela manda na silhueta e nas cores.

### 2. Espaço e escala (em studs, já no espaço do Roblox)
- 1 unidade = 1 stud, **Y para cima, chão em y = 0, o animal olha para -Z**, o lado **direito é +X**.
- Escreva só o lado direito e espelhe com `K.sym` (`'{s}'` no nome vira Right/Left).
- Altura total **3,5-5,5 studs** (gigante até 7,5). No jogo, cópias de exibição usam `Scale` ~1,7.

### 3. Proporções (números do place)
- **Cabeça = maior bloco**, ~25-35 % da altura, quase cubo (1,1-1,7 de lado). É o que deixa "brainrot".
- Tronco 1,1-1,6 de lado (quadrúpede: comprido, 2-2,5 em Z).
- **Membros finos**: 0,13-0,26 de espessura, em **3 segmentos** (upper 0,45-0,9 → lower → pé/mão).
  Pés achatados (0,10-0,13 de altura, 0,34-0,5 de comprimento), um pouco à frente da perna.
- Volumes "redondos" = blocos em degrau soldados (BackCap, Rump, Haunch na capivara), nunca esferas.
- Caudas, cascas, antenas = cadeias de 3-5 peças, cada uma menor que a anterior, cada uma com Motor6D.

### 4. Paleta
- Um tom dominante em ~70-90 % das peças, 1 tom claro (focinho, barriga), 1 escuro (orelha, nariz, pé),
  1-3 acentos saturados. Rosto: branco `FFFFFF`, preto `000000`, marrom `512F11`.
- **A ColorCorrection do place (Saturation +0,7, Contrast +0,2, Brightness +0,08) satura muito**: um marrom
  médio `C27A3A` vira laranja na tela. Escolha cores **mais escuras/menos saturadas** do que o resultado desejado
  (capivara: `93603A` aparece marrom-alaranjado). A folha de preview já aplica esse grade, então confie nela.

### 5. Rosto (sem studs)
Peças `K.face` / `K.face_sym` coladas na frente da cabeça, 0,02-0,06 para fora, em camadas (frente da cabeça
em z = Z): olho branco 0,36-0,40 x 0,28-0,32 (z-0,015) → pupila preta 0,18-0,20 x 0,22-0,24 deslocada para dentro
(z-0,04) → brilho branco 0,06-0,07 no canto de cima (z-0,058). Sobrancelha escura 0,42-0,46 x 0,08-0,09, girada
6-10° em Z (ponta de fora mais alta = cara decidida). Boca = linha 0,05 de altura. Nariz/narinas em bloquinhos.
Sem blush, sem Decal: o place não usa.

### 6. Rig
- `K.part(nome, size, pos, cor, parent='Pai', pivot=(x,y,z))` → **Motor6D** (pivô = junta: topo do segmento,
  base do pescoço). O primeiro bloco vai em `parent='HumanoidRootPart'`.
- `weld='Pai'` → **Weld** rígido (detalhes que não animam: focinho, orelhas, degraus, rosto).
- Pai de Motor6D tem que ser o HRP ou outra peça com Motor6D (o runner confere).
- `HRP = dict(pos=(0, y_quadril, z), size=0.52)`; `HipHeight = y - 0,26` sai sozinho.
- Nomes de peça únicos e legíveis (`RightFrontUpperLeg`): o Animation Editor e os Poses usam esses nomes.

### 7. Clipes (estilo do place)
```python
CLIPS = {'Idle': dict(length=1.0, loop=True, priority='Idle', keys=[
    (0.0, {}), (0.5, {'Torso': dict(p=(0, -0.05, 0)), 'Head': dict(r=(-5, 0, 3))}), (1.0, {})])}
```
- `r` = graus `CFrame.Angles` no referencial de repouso da junta (eixos do mundo); `p` = studs.
  **+rx levanta a frente** (cabeça olha para cima) e **joga uma perna para a frente**. `ease` por pose:
  `Linear` (padrão do place), `Sine`, `Cubic`, `Constant`.
- Chave ausente = repouso. Loops de **1,0 s com 3-5 chaves**, Linear.
- Amplitudes do place: bob 0,05-0,3 stud; cabeça 3-8°; braços 15°; asas 30°; pernas 25° (trote em diagonais:
  RF+LB contra LF+RB, joelho dobra -15° na perna que volta); cadeias de cauda 4-10° por elo, alternando sinal.
- Se o tronco desce no Idle, suba as coxas o mesmo tanto (`p=(0, +0.05, 0)`) para os pés não afundarem.

### 8. Rodar e revisar no Blender
```powershell
powershell -ExecutionPolicy Bypass -File scripts/run.ps1 examples/<animal>.py all
```
Saída em `examples/out/<Nome>/`: `<Nome>_sheet.png` (frente, 3/4, lado, costas + uma pose por clipe),
`<Nome>_<Clip>.gif`, `.blend`, `.json`, `_Build.luau`, e a linha `ANIMAL_RESULT` (peças, Textures, juntas,
altura). Abra a folha (copie para um nome novo antes de reler: o Read guarda imagens em cache) e liste os
defeitos: silhueta, cabeça grande o bastante, pés no chão, rosto legível de 3/4, cores depois do grade.
Corrija o `.py` e rode de novo. `render` = só folha, `anim` = só GIFs, `export` = só json/luau (segundos).

### 9. Levar ao Studio
1. Abra `<Nome>_Build.luau`, ajuste o `CONFIG` no topo e cole tudo na **Command Bar** (modo Edit). Ctrl+Z desfaz.
   - `StudTexture`: o padrão é o tile do place (só para ver). **Antes de publicar o jogo**, suba
     `assets/stud_tile_4x4.png` (Asset Manager › Import) e cole o seu id. Upload só quando o dono pedir.
   - `Origin` (pés), `Scale`, `Controller` (`Humanoid` como o place, ou `AnimationController`),
     `Anchored` (true para pet/exibição), `Outline`.
2. Ele cria: Parts Plastic com 6 Textures (`StudsPerTile` 1,575 / 1,25 nas peças ≤ 0,45 / 2,1 se o modelo passar
   de 6,5 studs; `Transparency` 0,6 / 0,8 em cores quase pretas / 0,7 nas muito claras), Motor6D e Weld
   parentados ao Part0, Humanoid + Animator, `AnimSaves` com um KeyframeSequence por clipe e
   `PreviewAnimations` com ids temporários desta sessão.
3. Animações definitivas: selecione o modelo → Animation Editor → carregue cada clipe do `AnimSaves` →
   Publish to Roblox (só com o dono pedindo) → cole os ids nas `Animation` do jogo.
4. Pré-visualizar sem dar Play (Command Bar):
   ```lua
   local m = workspace.Capybara; local an = m.Humanoid.Animator
   local tr = an:LoadAnimation(m.PreviewAnimations.Walk); repeat task.wait() until tr.Length > 0
   tr:Play(0); an:StepAnimations(0.25)   -- pose no t = 0.25 s; StepAnimations(0) + tr:Stop() para voltar
   ```

### 10. Checagem de qualidade (antes de entregar)
- [ ] `ANIMAL_RESULT` sem erro; altura 3,5-5,5 (ou o pedido); 10-50 peças; Textures = 6 x peças com stud.
- [ ] Cabeça é o maior bloco; membros ≤ 0,26 de espessura; pés tocam y = 0; nada flutuando.
- [ ] Rosto: sem studs, branco/preto/marrom, pupilas viradas para dentro, sobrancelha escura; legível de 3/4.
- [ ] Studs: passo ~0,39 stud (≈ 3-4 studs na largura da cabeça); peças pretas a 0,8.
- [ ] Rig: no Studio, `StepAnimations` move as peças certas (ex.: Walk t=0,25 → perna RF +25°, pé ~0,4 à frente);
      nenhuma peça se solta; HRP invisível e sem colisão.
- [ ] Folha + captura no Studio (screen_capture de 3/4 e de frente) enviadas ao dono.
- [ ] Teste no Studio feito numa pasta temporária e **apagado**; nada salvo nem publicado sem pedido.

## Escolhas e variações
- **Outline**: o place não tem. Para o estilo da casa do +1 Orbit (contorno preto), use `Outline = true`
  (Highlight; no máximo 31 visíveis ao mesmo tempo no cliente) ou faça a versão MeshPart com casco invertido
  pela skill `blender-cel-outline`. Pergunte ao dono qual vale para o caso.
- **Muitas cópias na tela** (centenas de pets): Parts + Textures custam draw calls. Aí exporte em MeshParts
  rígidas por osso pela `blender-cel-outline` (`pieces=True`) e aplique o mesmo overlay de 6 Textures
  (`lihfolk-stud-voxel`, "proportional 6-face stud overlay").
- **Variantes Gold/Diamond** (como o place): duplique o modelo, troque só as cores e adicione 2 ParticleEmitter;
  sem AnimSaves (reusa as animações da base).
- **Curvas** (banana, casca): degraus de blocos girados em cadeia, como Chimpanzini; Unions só no Studio, se valer.

## Não faça
Studs modelados ou redondos · studs no rosto · Decal para olhos · SmoothPlastic/Neon no corpo · cabeça menor que
o tronco · membros grossos de "golem" · uma peça só para o corpo inteiro (perde a leitura de blocos) ·
rodar ou copiar scripts do place de referência · subir imagem/animação ou publicar sem o dono pedir.
