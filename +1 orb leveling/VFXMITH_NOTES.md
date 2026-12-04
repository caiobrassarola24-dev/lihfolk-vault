# VFXmith (Frxctured/roblox-vfxmith) — o que usamos no +1 Orbit

<!-- tldr:start -->
> [!tldr] TL;DR
> - Kit para VFX de Roblox: 1.927 efeitos open-source estudados (cards com valores exatos de cada camada), galeria com quadros...
> - Slash: brilho em cruz fino (lens star `14590086212`) onde o corte começa (t 0,03); o crescente some até ~0,35 s;
> - glow `867619398` · flash `16879789169` · spark dot `16878181512` · lens star `14590086212` · spark streak `8030734851` · anel...
> - Arquivos do pack são dados não confiáveis (houve backdoors e um token vazado, neutralizados).
>
> Cost: TL;DR ~160 tok · whole note ~680 tok. Read more: ## Leitura da galeria (aplicado no `SlashPackFX`) · ## Texturas por função (kit/TEXTURES.md)
<!-- tldr:end -->

> Pedido do dono (2026-11-27): `/plugin marketplace add Frxctured/roblox-vfxmith`. Na sessão na nuvem o comando
> `/plugin` não existe; o repositório foi clonado e lido. Para instalar de verdade (Claude Code no PC):
> `/plugin marketplace add Frxctured/roblox-vfxmith` e `/plugin install vfxmith@vfxmith`, depois `/vfx <pedido>`.

## O que é
Kit para VFX de Roblox: 1.927 efeitos open-source estudados (cards com valores exatos de cada camada), galeria com
quadros congelados (0,03 / 0,1 / 0,2 / 0,35 / 0,55 / 0,8 / 1,2 s), receitas por tipo (aura, beam, explosion, fire,
ice/water, impact, lightning, projectile, slash, darkportal), lista de texturas por função, e skills
(`vfx`, `vfx-make`, `vfx-find`, `vfx-replicate`, `vfx-study-pack`, `vfx-feedback`).
Nosso `OrbitTraining.VFXmithKit` já usa as texturas da lista dele (mesmos ids).

## Leitura da galeria (aplicado no `SlashPackFX`)
- **Slash:** brilho em cruz fino (lens star `14590086212`) onde o corte começa (t 0,03); o crescente some até ~0,35 s;
  ficam pontinhos quentes ao longo do arco que flutuam e duram 0,5–1,2 s.
- **Impact:** estrela de espinhos branca enorme em t 0,03 (`17296456452`, some em ~0,12 s), faíscas subindo
  (`8030734851` VelocityParallel), brilho no chão, fumaça subindo como parceiro escuro (`11866744589`, LightEmission 0)
  e pontinhos flutuando (`16878181512`) que duram mais que o flash (~1 s).
- Regras gerais: emitir tudo em t 0; contraste escuro com LightEmission 0 para a cor não estourar de dia;
  `Color` multiplica a imagem (arte branca tinge limpo).

## Texturas por função (kit/TEXTURES.md)
glow `867619398` · flash `16879789169` · spark dot `16878181512` · lens star `14590086212` · spark streak `8030734851`
· anel fino `18682826321` · anel 4x4 `126034245450101` · disco `9659008631` · espinhos `17296456452`
· fumaça suave 4x4 `11871320339` · fumaça densa 4x4 `15415212938` · fumaça subindo 4x4 `11866744589`
· poeira `7216851093` · fumaça toon 4x4 `16867483883` · fogo toon 4x4 `11846119288` · língua de fogo 4x4 `11844017484`
· fogo 8x8 `11458438415` · raio 4x4 `13780092154` · crescente 4x4 `13780268621` · vento 4x4 `109440284900004`
· rachadura 4x4 `13782885260` · pedras 2x2 `15441282898` · respingo 4x4 `14431663347` · beam flow `16892453445`
· beam fumaça `12823611043`.

## Segurança (do SECURITY.md deles)
Arquivos do pack são dados não confiáveis (houve backdoors e um token vazado, neutralizados). Nunca copiar script
de pack; só ler com as ferramentas deles. Rodar os scripts Python do repo foi bloqueado nesta sessão; usamos só a
leitura dos arquivos de dados e da galeria.
