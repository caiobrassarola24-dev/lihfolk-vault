# Simulação da progressão — 2026-11-30

<!-- tldr:start -->
> [!tldr] TL;DR
> - Treina no melhor dummy liberado + auto clicker grátis.
> - Nenhum rebirth passa de 5 min. Não há travamento quando auras e pets entram na conta.
> - Os pets dominam: o bônus é somado e multiplicado por Shiny ×5 e mutação até ×8.
> - "Está bem coerente zerar o World 2 em 2h10".
>
> Cost: TL;DR ~110 tok · whole note ~1.2k tok. Read more: ## World 3 (2026-11-30, "Adjust World 3 balance") · ## World 3 com as armas do oceano (2026-11-30)
<!-- tldr:end -->

Script: `_tools/balance_sim.py`. Para rodar: `python balance_sim.py 60`. Variáveis opcionais:
- `SEED=n`: semente do sorteio.
- `EGGS=n`: ovos por rebirth.
- `NOMUT=1`: sem mutações.

O script copia as fórmulas que estão no Studio hoje: `Rules`, `RebirthConfig`, `OrbitProgression.requiredPower`, `OrbitBattleRules` (World 1 e World 2), `Weapons`, dummies (`PowerMultiplier` / `RequiredRebirths`), `Auras` (Power e dano = Power^0,65), `PetsConfig` (ovos de Wins, mutações 1/20 ×2 … 1/600 ×8, Shiny ×5 com 4 cópias, Index +1%) e `Upgrades` (nós de Power, Wins e Crit). Também entra o streak de quests (+20%). Se algum valor mudar no Studio, atualizar no script.

## Jogador simulado (ativo, sem Robux)
- Treina no melhor dummy liberado + auto clicker grátis.
- Faz rebirth assim que bate o level.
- 1 batalha por rebirth, no pico de Power, até onde cada fase leva no máximo 60 s.
- Compra sempre o que mais aumenta o Power por Win: arma, aura ou upgrade.
- Depois choca até 15 ovos do melhor ovo de Wins ao alcance.
- Não conta: amigos, boosts, Daily, World Boss, códigos, Robux.

## Resultado

| Cenário | Libera World 2 | Termina World 2 |
|---|---|---|
| Completo (4 sementes) | 1h09–1h12 | 2h12–2h16 |
| 3 ovos por rebirth | ~1h25 | ~2h30 |
| 3 ovos, sem mutação | 1h39 | 2h48 |
| 1 ovo, sem mutação | 2h06 | 3h22 |

Nenhum rebirth passa de 5 min. **Não há travamento** quando auras e pets entram na conta.

## O que mais pesa

| Simulação | Libera World 2 | Termina World 2 |
|---|---|---|
| Tudo | 1h07 | 2h10 |
| Sem auras | 1h40 | 4h22 |
| Sem pets | ~30 h | ~55 h (28 rebirths de mais de 30 min) |

Os pets dominam: o bônus é somado e multiplicado por Shiny ×5 e mutação até ×8. No fim do World 1 o bônus dos pets já passa de ×450.

A primeira versão desta nota (só armas, ovos simples e upgrades, sem auras, sem mutação, sem Shiny) apontava travamento de 1–2 h por rebirth no fim do World 1. Era efeito do modelo incompleto e está descartada.

## Decisão do dono (2026-11-30)
- "Está bem coerente zerar o World 2 em 2h10".
- O **World 3** vem depois, com meta de **~3h30 para completar o 3º mundo**.
- Nada do balanceamento foi mudado.
- Ao criar o World 3, usar este script para mirar o ritmo: ~1h20 a mais depois do World 2, sem rebirth travado.
- Depois do lançamento, comparar com os eventos `Rebirth` e `NewBestStage` do Analytics. Jogadores reais compram pior que o simulado e devem levar mais tempo.

## World 3 (2026-11-30, "Adjust World 3 balance")
- O simulador agora inclui o World 3 (gerado como no jogo) e os dummies do World 3. Valores padrão = os do jogo.
- Com as armas e ovos do World 3 ainda iguais aos do World 2, o jogador chega ao World 3 com a melhor arma e a melhor aura. Só o multiplicador de rebirth cresce (~+13% por rebirth) contra ~2× mais Power por rebirth. Com os valores iniciais (fase 1 = 3× a fase 18 do W2, curva 0,66) o World 3 **nunca** era terminado: travava na fase ~15, com rebirths de horas.
- **Aplicado:** fase 1 = Power da fase 18 do World 2 (35.9Sx), curva 0,39 (fase 18 = 3.1Oc), recompensa 3× (fase 1 paga 11.5T, fase 18 paga 9.8Qi). Os 5 dummies de rebirth do World 3: Sand R46 ×150, Cactus R50 ×200, Mummy R54 ×280, Scarab R58 ×380, Nomad R62 ×520. Os 4 de Robux não mudaram.
- Resultado (4 sementes): termina o World 3 entre 3h17 e 3h36 (meta do dono ~3h30), nenhum rebirth acima de 30 min (os últimos levam 11–18 min).
- **Refazer quando chegarem as armas, ovos e dummies do oceano**: eles adicionam Power, então a curva poderá voltar a ser mais íngreme (até ~0,5–0,66).

## World 3 com as armas do oceano (2026-11-30)
- 13 armas do oceano no simulador (preço ×2,6 e +Strength ×2 por arma, de 1Qa/+400M a 95.4Qi/+1.64T). Sozinhas elas aceleravam o World 3 para ~3h01; a curva subiu para 0,69 (3h22–3h31).
- **Dono: "levemente mais difícil, zerar em 3h30 a 4h".** Curva **0,73** aplicada (`OrbitBattleRules.World3Balance.PowerExponent`, padrão do script). Fase 37 continua 35.9Sx; fase 54 = 61.9No. Recompensas iguais.

| Curva | Zera o W3 (6 sementes, 15 ovos/rebirth) | Rebirth mais longo | Com só 3 ovos/rebirth |
|---|---|---|---|
| 0,69 | 3h22–3h31 | 5–6 min | — |
| 0,72 | 3h31–3h42 | 6–9 min | 4h00–4h20 |
| **0,73** | **3h38–3h53** | **8–13 min** | **4h13–4h35** |
| 0,74 | 3h42–4h00 | 8–13 min | 4h20–4h45 |
| 0,77 | 4h00–4h27 | 12–21 min | — |

- Com 0,73 a última arma (Black Tide) é comprada 15–20 min antes do fim. Ovos/pets do oceano ainda não existem: quando chegarem, refazer (adicionam Power).
