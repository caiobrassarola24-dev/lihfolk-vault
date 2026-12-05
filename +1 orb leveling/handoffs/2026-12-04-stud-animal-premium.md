# 2026-12-04 — skill `stud-animal-premium` (animais de studs no estilo do "Mine with Brainrots")

Pedido: estudar os animais/brainrots do place baixado `Mine with Brainrots! - SLBR.rbxl` e criar uma skill com o
workflow exato Blender → Roblox para fazer animais nesse estilo, com um animal de teste.

## O que foi feito
- Place lido no Studio (modo Edit, só leitura, nenhum script dele rodado/copiado). Estudo completo:
  `assets/pipeline/stud-animal-premium/references/reference-study.md`.
- Skill: `assets/pipeline/stud-animal-premium/` (fonte, no vault) e instalada em `~/.claude/skills/stud-animal-premium/`.
  Pacote para claude.ai: `C:\Users\caiom\Downloads\stud-animal-premium.skill`.
- Animal de teste: **Capybara** com laranja na cabeça (`examples/capybara.py`): 38 Parts, 156 Textures de stud,
  15 Motor6D, 23 Weld, clipes Idle/Walk/Munch. Folha, GIFs e capturas no Studio em `examples/previews/`.
- Testado no Studio do +1 Orbit numa pasta temporária `_StudAnimalTest` (y = 800), conferido e **apagado**; nada salvo.
  `Animator:StepAnimations` confirmou o rig (Walk t=0,25: perna dianteira direita +25°, pé 0,40 stud à frente).

## O que o place ensina (resumo)
- Brainrots = **Parts Plastic + Unions**, sem MeshPart/Decal/SurfaceAppearance/MaterialVariant e **sem outline**.
- Studs = **6 `Texture` por peça** (uma por face), tile de **4 x 4 studs**, `StudsPerTile` 1,575 (passo 0,39 stud;
  1,24-1,35 em peças finas; 2,1 no gigante), `Transparency` 0,6 (0,8 em cores quase pretas, 0,7 nas muito claras).
- Rosto = peça multicor soldada na frente da cabeça, sem studs (olho branco + pupila preta + brilho, sobrancelha grossa).
- Proporções: 3,5-5,5 studs de altura, cabeça = maior bloco, membros de 0,13-0,21 em 3 segmentos, pés achatados.
- Rig: HumanoidRootPart 0,52 + Humanoid (R6 como flag) + Animator; Motor6D peça-a-peça parentado ao Part0;
  AnimSaves com KeyframeSequence (1 s, 3 chaves, Linear, Priority Action).
- ColorCorrection do place (Sat +0,7, Contrast +0,2, Bright +0,08) é parte do visual: escolher cores mais escuras.

## Pendências / decisões do dono
- Subir `assets/stud_tile_4x4.png` como imagem própria e trocar `CONFIG.StudTexture` (hoje aponta para o tile do
  place, só para pré-visualizar). Não foi feito upload.
- Outline: o place não usa; a regra da casa do +1 Orbit (2026-11-11) pede contorno preto. A skill deixa
  `Outline = false` por padrão e `true` adiciona um Highlight. Decidir qual vale para os pets novos.
- Publicar as animações (Animation Editor › AnimSaves › Publish) só quando o dono pedir.
