# Handoff — 2026-11-09 — Store refeita + autoclickers

<!-- tldr:start -->
> [!tldr] TL;DR
> - Melhorar proporções dos autoclickers (FREE estava ruim), tirar texto atrás dos ícones na loja, corrigir espaçamento, tirar os...
> - `HUD.Bottom.AutoClickOp/Free` + títulos reposicionados (x 490, OP y 8 112×64 rot -3, FREE y 96 112×52).
> - Loja aberta e rolada por todas as seções; clique no preço → "SOON!" (ícone ⏣ some durante o flash); hover dá zoom no card e no...
> - Preços (proposal) e IDs reais → ProcessReceipt único (lihfolk-systems) → tirar ComingSoon dos itens com ID.
>
> Cost: TL;DR ~170 tok · whole note ~630 tok. Read more: ## Feito (Studio, Edit; nada salvo em arquivo nem publicado) · ## Ajuste 15:30 — balanço, ícone e habilidades
<!-- tldr:end -->

## Pedido do dono
Melhorar proporções dos autoclickers (FREE estava ruim), tirar texto atrás dos ícones na loja, corrigir espaçamento, tirar os ícones de gift dos cards (deixar um GIFT em cima para arrumar depois), deixar só o botão de comprar e refazer o layout da loja pelas referências.

## Feito (Studio, Edit; nada salvo em arquivo nem publicado)
- `HUD.Bottom.AutoClickOp/Free` + títulos reposicionados (x 490, OP y 8 112×64 rot -3, FREE y 96 112×52). Tamanho de texto: o `MenuController` usa `TextSize` como base do `MaxTextSize` — por isso TextSize 40/34/24
- FREE: `CursorIcon` (TextLabel 👆 com UIStroke) + `Progress/Fill` (OrbitClickClient preenche durante os 5 min, some quando libera)
- Store: cards antigos e gifts removidos (originais em `ServerStorage._Backup_2026-11-09_StoreRedo`); novos cards gerados a partir do card do template (gradiente + studs + InnerLine dourada), posição absoluta centrada (sem UILayout, para o hover crescer do centro), `HoverZoom 1.03`, atributos `StoreBuilt` e `StoreItem` no botão
- Header: botão `Gift` (verde, ícone de presente, ComingSoon "GIFT")
- Novo `ReplicatedStorage.OrbitTraining.StoreConfig` e `StarterPlayerScripts.OrbitStoreClient`
- Ícones das imagens do Toolbox não carregaram no jogo (IDs de decal); o cursor usa emoji 👆 (nítido em qualquer tamanho)

## Testado em Play
Loja aberta e rolada por todas as seções; clique no preço → "SOON!" (ícone ⏣ some durante o flash); hover dá zoom no card e no botão; HUD com 4:57 grande + barra. Console: só os 2 sons sem permissão já conhecidos.

## Próximo
Preços (proposal) e IDs reais → ProcessReceipt único (lihfolk-systems) → tirar ComingSoon dos itens com ID. Persistência continua P0.

## Ajuste 15:30 — balanço, ícone e habilidades
- Os dois autoclickers balançam devagar ±4° em fases opostas (período 3,2 s), no `OrbitClickClient`; desligado com Reduce Motion
- FREE: ícone trocado pelo cursor de studs do próprio template (`rbxassetid://73432100212609`, azul) + brilho (`133378433620004`). O mesmo cursor (dourado) substituiu o emoji no card OP Auto Clicker da Store
- Dash e Orbit Burst: Dash y -36 e Orbit Burst y 14 (x 398) — sobra espaço para as etiquetas Q/E; autoclickers movidos para x 502 (títulos 492)
- Ícone próprio desenhado em `assets/free_autoclick_cursor.png` (não usado: o upload do MCP só aceita URL http). Antes: `_Backup_2026-11-09_StoreRedo.BeforeRockAndIcon`
