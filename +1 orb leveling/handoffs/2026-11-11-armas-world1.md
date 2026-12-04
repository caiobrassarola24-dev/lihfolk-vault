# Handoff 2026-11-11 — modelos novos das armas do World 1

<!-- tldr:start -->
> [!tldr] TL;DR
> - `ServerStorage._OrbitWeaponKit` (ModuleScript): constrói as 10 armas com Parts/Wedges em estilo bloco.
> - Órbita com 8 objetos de Energy Blade, Void Orb e Small Axe; sem erros.
> - `ServerStorage._Backup_2026-11-11_WeaponModels` (OrbitModels + Pillars antigos).
>
> Cost: TL;DR ~110 tok · whole note ~370 tok. Read more: ## Feito · ## Testado em Play
<!-- tldr:end -->

Pedido do dono (com print de referência de pilares com armas cruzadas): criar modelos bem trabalhados para substituir as armas do World 1, no padrão do jogo, podendo usar os VFX do template.

## Feito
- `ServerStorage._OrbitWeaponKit` (ModuleScript): constrói as 10 armas com Parts/Wedges em estilo bloco. `Kit.build(id)` devolve o modelo; `Kit.install()` troca os modelos de órbita e os dos pilares e guarda backup na primeira execução.
- Contrato com `OrbitTrainingClient.createWeapon`: parte chamada `Blade` (o rastro prende nela), arma ao longo de Y com a ponta em +Y.
- Pilares: par cruzado ±24° (orbes: uma peça ×1,25), levantado para não ficar atrás da placa; `OrbitWeaponPillarsClient` continua girando/flutuando sem mudanças.
- VFX: emissores clonados de `Templates.AuraVFX` / `Templates.Aura` (EmberEmitter, StarEmitter, Sparkles, darkflame), redimensionados. Kunai, Curved Saber, Flame Orb, Energy Blade e Void Orb têm partículas; luz só no pilar (até 40 armas orbitam ao mesmo tempo).
- Nomes, IDs, preços e multiplicadores iguais (`Weapons` não mudou).

## Testado em Play
Órbita com 8 objetos de Energy Blade, Void Orb e Small Axe; sem erros. Não testado: arremesso em Dummy/batalha com cada arma, e desempenho com 40 objetos das armas com partículas.

## Backup
`ServerStorage._Backup_2026-11-11_WeaponModels` (OrbitModels + Pillars antigos). Não salvo/publicado.
