# Estilo de UI do +1 Orbit — "Studs UI Pack 2" (template do dono)

<!-- tldr:start -->
> [!tldr] TL;DR
> - Botão = lábio escuro + Container com gradiente 2 cores + Studs (0.20) + Effect listrado + Inner stroke + UIShadow
> - Texto GothamSSm ExtraBold branco + tag `StudsV2Text`
> - Ícone nosso; ImageBg do mesmo ícone apagado no fundo (botões quadrados)
> - Preço com gradiente verde e ícone Robux `rbxassetid://132185731364109`
> - Nada dos botões do topo do template
>
> Cost: TL;DR ~130 tok · whole note ~1.1k tok. Read more: ## Anatomia de um botão (igual ao template) · ## Cores do template (para peças novas) · ## Checklist para UI nova
<!-- tldr:end -->

> Regra do dono (2026-11-22): **toda UI nova ou refeita do +1 Orbit usa este estilo.** Copiar SÓ o estilo do template
> (`Studs UI Pack 2 V1.4.rbxl`), mantendo os nossos valores, textos e ícones. Os botões do topo do template (Shop / My Base /
> Upgrades) NÃO entram no jogo. Studs um pouco **mais aparentes** que no template.

## Onde está pronto
- Place `+1 orb leveling`: `ServerStorage.StudsV2Kit` = peças prontas para clonar
  (`SideButton`, `WideButton`, `GreenButton`, `OfferCard` (X2 Strength), `GiftButton` (Starter Pack), `LevelBar`, `OfferWindow`).
- `StarterPlayerScripts.StudsV2Client` = desenha a cópia escura embaixo de todo texto com a tag `StudsV2Text` e controla o
  presente Starter Pack (preço, some depois de comprado).
- Script de restyle (edit-time) que aplicou o estilo no HUD: `UI/StudsUIPack2/studsv2_restyle.lua` (esta pasta).
- Backup do HUD antes do restyle: `ServerStorage._Backup_2026-11-22_EventsArena.GameUI_preStudsV2`.

## Anatomia de um botão (igual ao template)
```
TextButton (fundo = "lábio" escuro: cor de baixo do gradiente x0.45)
├─ Container (Size 1,0,1,-3/-5 | ClipsDescendants)
│  ├─ UIGradient 2 cores, Rotation 90 (claro em cima, saturado embaixo)
│  ├─ Studs  ImageLabel  rbxassetid://70699239093270  Tile 26–40 px, ImageTransparency 0.20 (template 0.33)
│  │   └─ UIGradient Transparency 0.55 (topo) -> 0 (base)  + UICorner 0.1
│  ├─ Effect Frame branco BgT 0.5 + UIGradient "listras" (Rotation 41 botões quadrados / 21 botões largos)
│  ├─ Inner UIStroke branco, Transparency 0.33, 2 px
│  └─ ImageBg = o próprio ícone gigante, ImageTransparency 0.5–0.62, Pos (-0.3,-0.7) Size (1.35,2.8)
├─ UIStroke externo (cor de baixo x0.82 = quase preto da mesma cor), Miter
├─ UIShadow (brilho colorido, BlurRadius 16)
├─ Icon (nosso ícone)  + Caption (nosso texto)
```
Listras do Effect (NumberSequence de transparência):
`0:1, .0237:.247, .1297:1, .2768:.247, .3479:1, .3628:.253, .6559:1, .8367:.284, .8404:1, .9913:.237, 1:1`

## Texto
- Fonte **GothamSSm ExtraBold** (`rbxasset://fonts/families/GothamSSm.json`), branco, contorno `#191919` (Round).
- Embaixo, uma cópia escura `#191919` deslocada ~9% da altura (2–5 px) = efeito 3D do template (feito pelo `StudsV2Client`).
- Preços: gradiente `#ffff00 -> #15ff00` (verde) no texto.

## Cores do template (para peças novas)
| Peça | Gradiente | Lábio / contorno | Brilho |
|---|---|---|---|
| Botão verde (+Levels / Power Packs / Buy) | `#ffff00 -> #15ff00` | `#078a00` / preto | `#aaff7f` |
| Shop (vermelho) | `#ff008c -> #ff0004` | `#8a0000` / `#270006` | `#ff557f` |
| Pass (amarelo) | `#ffea00 -> #ff6a00` | `#a65300` / `#272200` | — |
| Rebirth (roxo) | `#ea00ff -> #6a00ff` | `#630089` / `#150027` | — |
| Index (azul) | `#90ebfd -> #077efe` | `#00478a` / `#002726` | — |
| X2 Money -> **X2 Strength** | arco-íris `#ea00ff,#ff008c,#ffea00,#00eeff,#ea00ff` Rot -160 | `#191919` / `#272200` | `#ff55ff` |
| Barra de level | fundo `#e1e1e1 -> #ffffff`, fill `#ffea00 -> #ff6a00` + listras | contorno preto + linha branca 0.33 | — |

## O que já está no HUD (2026-11-22)
- Botões laterais (Store, Upgrades, Quests, Inventory, Rebirth, Auras, Pets) no estilo novo, cores e ícones nossos.
- Barra de level no estilo do template (barra clara, fill laranja listrado).
- Power Packs (+Power S/M/L) saíram de baixo da barra e foram para a coluna `HUD.PowerPacks` (canto inferior direito), botões verdes.
- Card X2 Strength (x2 -> x4 -> ... mesma compra empilhável de sempre) no estilo do botão "X2 Money".
- Presente **Starter Pack** acima do X2 Strength (arte do template) -> abre `Main.StarterPackOffer` com o mesmo pacote da loja
  (Void Cube x10, x2 Power 1h, x2 Wins 1h, 19 Robux, produto `StarterPack`). Some quando o jogador já comprou.

## Checklist para UI nova
- [ ] Botão = lábio escuro + Container com gradiente 2 cores + Studs (0.20) + Effect listrado + Inner stroke + UIShadow
- [ ] Texto GothamSSm ExtraBold branco + tag `StudsV2Text`
- [ ] Ícone nosso; ImageBg do mesmo ícone apagado no fundo (botões quadrados)
- [ ] Preço com gradiente verde e ícone Robux `rbxassetid://132185731364109`
- [ ] Nada dos botões do topo do template
