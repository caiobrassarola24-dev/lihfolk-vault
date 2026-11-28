# +1 ORBIT — GAME DESIGN & DEVELOPMENT BIBLE

# 0. FUNÇÃO DESTE DOCUMENTO

Este documento representa a referência principal de design, gameplay, progressão, balanceamento e arquitetura funcional do jogo **+1 Orbit**.

Toda nova funcionalidade deve respeitar as regras descritas aqui.

O diferencial fundamental do jogo é:

> Objetos ficam orbitando o jogador e são arremessados automaticamente contra Dummies e inimigos.

O Orbit não é apenas um efeito visual.

O Orbit é:

- sistema de progressão;
    
- sistema de ataque;
    
- principal elemento visual;
    
- principal identidade do jogo.
    

---

# 1. FANTASIA PRINCIPAL

O jogador começa controlando apenas um objeto simples.

Exemplo:

**Rusty Knife**

Esse objeto permanece orbitando o personagem.

Conforme o jogador progride, passa a controlar:

facas;

karambits;

kunais;

espadas;

machados;

chakrams;

orbs;

elementos;

energia;

meteoros;

luas;

planetas;

singularidades;

black holes;

objetos ainda mais absurdos em conteúdos futuros.

A fantasia final deve ser:

> “Comecei com uma faca pequena e agora controlo um arsenal cósmico inteiro orbitando meu personagem.”

---

# 2. RECURSOS PRINCIPAIS

**Power total** é obtido no treino e define o dano. O mesmo ganho alimenta o **Power do nível atual**. A barra mostra progresso / requisito sem sufixo de XP.

**Level** sobe ao completar a barra e acrescenta um Orbit. Ao subir, só a barra zera. O Power total continua.

**Wins** vêm dos estágios concluídos, permanecem pendentes durante a run e entram no saldo ao coletar ou encerrar a run.

---

# 3. LOOP PRINCIPAL

Treinar → ganhar Power → encher a barra → subir Level → +1 Orbit → lutar → limpar estágios → avançar a pé ou coletar Wins → comprar armas → treinar mais rápido → cumprir o Level do Rebirth → liberar dummies.

---

# 4. POWER

Cada impacto válido em Dummy soma o mesmo ganho ao Power total e à barra do nível atual. Inimigos e estágios não concedem Power. Power total não é consumido ao atacar.

**Clique (2026-11-09):** cada clique ou toque no mundo (fora da UI) também dá Power, como um hit de base **x1** com os mesmos multiplicadores do treino (arma, Rebirth, Aura, Pets, Critical). O servidor limita a 10 cliques/s (autoclicker não ganha mais). Fora de Battle Run. Valores em `Rules.ClickBasePower` e `Rules.ClicksPerSecond`.

---

# 5. POWER E DAMAGE

Power é o principal componente de Damage.

Fórmula base:

```
Damage =
Power
× WeaponDamageMultiplier
× AuraDamageMultiplier
× PetDamageMultiplier
× RebirthDamageMultiplier
× OrbitDamageMultiplier
× TemporaryBoost
× CriticalMultiplier
```

Power nunca é consumido ao atacar.

---

# 6. TRAINING DUMMIES

Dummies não têm HP, não morrem e não dão Wins ou itens. São a principal fonte de Power que também alimenta a barra de Level. O clique é a base x1; o primeiro Dummy já começa em **x1.5** e cada Dummy seguinte multiplica mais.

---

# 7. INTERAÇÃO COM DUMMY

O treinamento começa automaticamente quando o jogador entra na área de treino de um Dummy desbloqueado. Sair da área interrompe o ciclo. O corredor central fica fora das áreas de ativação.

---

# 8. TRAINING STATE

Ao entrar na área, o avatar vira suavemente para o Dummy e mantém a movimentação livre. Os objetos continuam orbitando, são arremessados em sequência e retornam à formação. Cada impacto validado soma Power.

---

# 9. ANIMAÇÃO DE TREINAMENTO

O personagem não deve parecer estar fisicamente jogando cada objeto com a mão.

Ele deve parecer estar controlando os objetos através de:

telecinese;

energia;

força sobrenatural.

A pose deve funcionar com qualquer Orbit Item.

Exemplo:

Knife;

Sword;

Axe;

Fire Orb;

Planet;

Black Hole.

O personagem pode:

estender uma mão;

manter braço apontado;

possuir pequeno recoil;

movimentar levemente o corpo.

---

# 10. CICLO DO OBJETO CONTRA DUMMY

Cada Orbit Item possui:

```
ORBITING
↓
SELECTED
↓
THROWING
↓
HIT DUMMY
↓
AWARD POWER
↓
RETURNING
↓
REJOIN ORBIT
```

Power somente deve ser concedido após Hit válido.

---

# 11. POWER POR HIT

Fórmula:

```
PowerGain =
DummyBasePower
× WeaponTrainingMultiplier
× AuraPowerMultiplier
× PetPowerMultiplier
× RebirthPowerMultiplier
× OrbitTrainingMultiplier
× TemporaryPowerBoost
× CriticalTrainingMultiplier
```

---

# 12. CRITICAL TRAINING

Chance base sugerida:

**5%**

Critical:

**x2 Power**

Feedback:

**CRITICAL!**

**+250 POWER**

Critical deve possuir:

VFX;

som diferente;

texto maior.

---

# 13. DUMMIES NÃO SÃO LIBERADOS POR WINS

Esta é uma regra fundamental.

Dummies são desbloqueados por:

# REBIRTH COUNT

Wins não possuem nenhuma influência sobre acesso aos Dummies.

Power também não é utilizado para desbloquear Dummies.

---

# 14. PROGRESSÃO DOS DUMMIES

Exemplo inicial:

### BASIC DUMMY

Rebirth Requirement:

**0**

Multiplier:

x1.5 (o x1 agora é o clique).

---

### IRON DUMMY

Requirement:

**1 Rebirth**

Multiplier:

x2.

---

### CRYSTAL DUMMY

Requirement:

**3 Rebirths**

Multiplier:

x5.

---

### ENERGY DUMMY

Requirement:

**7 Rebirths**

Multiplier:

x12.

---

### VOID DUMMY

Requirement:

**15 Rebirths**

Multiplier:

x30.

---

### CELESTIAL DUMMY

Requirement:

**30 Rebirths**

Multiplier:

x75.

---

Os valores devem ser configuráveis.

Esta lista é **apenas inicial**: o jogo pode ter mais Dummies. No mapa atual (2026-11-09): Basic 0 (x1.5), Iron 1 (x2), Boxing 2 (x3), Crystal 3 (x5), Arcane 5 (x8), Energy 7 (x12), Void 15 (x30), Inferno 20 (x50), Celestial 30 (x75). Cada Dummy guarda `RequiredRebirths`, `PowerMultiplier` e `DisplayName` nos próprios atributos.

---

# 15. OBJETIVO DOS DUMMIES

O Rebirth deve produzir uma sensação muito clara:

Antes:

Basic Dummy.

Depois do Rebirth:

novo Dummy disponível.

O jogador percebe fisicamente no mapa:

> “Agora consigo treinar naquela área.”

Isso cria um objetivo visual para Rebirth.

---

# 16. DUMMIES BLOQUEADOS

Dummies bloqueados continuam visíveis.

Mostrar:

**CRYSTAL DUMMY**

**Requires 3 Rebirths**

Se jogador possui:

1 / 3

mostrar:

**1 / 3 REBIRTHS**

Assim o próximo objetivo fica claro.

---

# 17. POWER DO NÍVEL

O Power do nível atual (`LevelPower`) acompanha o progresso da barra. A cada ganho de Power, o servidor acrescenta o valor também à barra. Ao alcançar o requisito, sobe um Level e zera o progresso da barra. O excedente do último ganho fica no total de Power.

---

# 18. FONTE DO PROGRESSO DE LEVEL

No loop inicial, o treino alimenta simultaneamente o Power total e o progresso de Level. A vitória sobre inimigos conta para liberar a próxima barreira e para a recompensa do estágio.

---

# 19. LEITURA DA BARRA

Acima da barra, exibir o Power total. Dentro dela, exibir Level e `progresso / requisito`. Ao subir de nível, mostrar `0 / próximo requisito`, com abreviações como K quando necessário.

---

# 20. LEVEL

Completar a barra sobe um Level. O HUD mostra **LEVEL UP!** e **+1 ORBIT**. A barra recomeça em zero e o Power total continua acumulado.

---

# 21. LEVEL E ORBIT

No começo:

Level 1:

1 Orbit.

Level 2:

2 Orbit.

Level 3:

3.   
    

Level 4:

4.   
    

etc.

Portanto:

```
OrbitCount = Level
```

durante a progressão inicial.

Essa relação pode receber limites visuais posteriormente.

---

# 22. CURVA DE POWER POR LEVEL

Configuração inicial: `PowerRequired = round(75 × 1.20^(Level − 1))`. É o requisito da barra daquele Level, separado apenas para apresentação e contabilização do progresso.

---

# 23. OBJETIVO DO LEVEL

Level precisa provocar duas sensações:

### Gameplay

mais objetos disponíveis.

### Visual

Orbit ficando progressivamente maior.

---

# 24. ORBIT VISUAL COUNT

Não é necessário renderizar centenas de objetos.

Estratégia:

1–20 Orbit:

renderização próxima da quantidade real.

21–40:

Double Ring.

41+:

usar representação visual otimizada.

O valor lógico pode continuar crescendo.

---

# 25. ORBIT FORMATIONS

Progressão sugerida:

1–5:

Single Ring.

6–12:

Wide Ring.

13–20:

Double Ring.

21+:

Double Ring aprimorado.

Posteriormente:

Diagonal Orbit.

Vertical Orbit.

Spiral.

Triple Orbit.

Cosmic Orbit.

---

# 26. ORBIT IDLE

Sem alvo:

objetos permanecem orbitando o jogador.

Movimento deve possuir:

rotação;

leve oscilação vertical;

interpolação suave.

Não usar física real constantemente.

---

# 27. COMBAT ORBIT

Ao existir inimigo dentro do alcance:

objeto disponível sai do Orbit.

Fluxo:

```
ORBIT
↓
TARGET
↓
THROW
↓
HIT
↓
DAMAGE
↓
RETURN
↓
ORBIT
```

---

# 28. AUTO ATTACK

Ataque contra inimigos é automático.

O jogador não precisa clicar.

O gameplay ativo vem de:

movimentação;

posicionamento;

desviar ataques;

entrar no Attack Range;

utilizar Dash;

utilizar Special.

---

# 29. ATTACK RANGE

Valor inicial sugerido:

**18 studs**

Configurável.

---

# 30. TARGET PRIORITY

Prioridade:

1. alvo manual caso exista;
    
2. inimigo mais próximo;
    
3. Boss prioritário quando necessário.
    

---

# 31. MULTI TARGET

Vários objetos podem atacar alvos diferentes.

Exemplo:

3 objetos disponíveis.

3 inimigos.

Cada objeto pode atacar um.

Contra Boss:

todos podem concentrar ataques.

---

# 32. ATTACK VOLLEYS

Revisado para o jogo ser focado em satisfação: muitos ataques por segundo, sem ficar OP.

Ataques por ciclo (combate): **todos os objetos visíveis do Orbit atacam** (até o máximo renderizado, 40).

Dano total do ciclo:

`DanoDoCiclo = Damage × n^0.35` (n = objetos atacando)

Esse total é **dividido igualmente entre as armas**: `DanoPorAtaque = DanoDoCiclo / n`.

Referência: 1 objeto = 1× | 6 = 1,87× | 12 = 2,39× | 20 = 2,85× | 40 = 3,64× o Damage. O jogador vê muitos impactos e números por segundo, mas o dano total cresce de forma suave.

Ataques extras se espalham primeiro entre alvos diferentes e depois concentram (regra 31).

Os objetos saem em sequência com um leve atraso entre eles, como golpes individuais. O ciclo mantém o mesmo ritmo: o atraso extra é descontado da pausa de recuperação.

Orbit Burst: todos os objetos atacam de uma vez com **3× o dano total do ciclo**, dividido entre eles.

Valores em `ReplicatedStorage.OrbitTraining.Rules` (`CycleDamageExponent`, `MaxBlades`). Decisão de 2026-11-09: o comportamento do jogo é a referência.

No treino (Dummy) cada objeto do Orbit continua contando como um hit de Power (regras 10 e 11).

---

# 33. BATTLE RUN

A área de combate funciona através de uma:

# RUN

O jogador entra e começa no primeiro Stage disponível da sequência.

Enquanto estiver na Run:

avança Stage após Stage.

O objetivo é chegar o mais longe possível.

---

# 34. ESTRUTURA DOS STAGES

Cada Stage define inimigos, ondas opcionais, HP, dano, comportamento, Power recomendado e recompensa em Wins. A configuração inicial tem 10 Stages (Stage 5 é Mini Boss e Stage 10 é Boss); o jogo vai ter mais Stages que isso. Os valores daqui são só o ponto de partida.

---

# 35. INIMIGOS E RECOMPENSAS

Derrotar um inimigo conta para concluir o Stage. A recompensa da run vem de Stages concluídos.

---

# 36. WINS SÃO POR STAGE

Limpar um Stage marca a etapa como concluída, acrescenta sua recompensa a Pending Wins e libera a próxima barreira para aquele jogador. O saldo permanece separado até a coleta.

---

# 37. PENDING WINS

Durante a Battle Run existem:

```
PendingWins
```

Exemplo:

Stage 1 concluído:

Pending Wins:

+2.

Stage 2:

+3 adicionais.

Agora:

Pending Wins:

5.   
    

Stage 3:

+5.

Total:

10.   
    

O jogador ainda não recebeu nenhuma delas oficialmente.

---

# 38. WINS NÃO SÃO ENTREGUES IMEDIATAMENTE

Essa é uma regra central.

Completar um Stage:

não aumenta CurrentWins diretamente.

A recompensa fica armazenada dentro da Run.

---

# 39. QUANDO AS WINS SÃO ENTREGUES

O botão amarelo à direita coleta todas as Pending Wins da run e volta ao Hub. Exit e morte também liquidam as recompensas dos estágios concluídos. Sair do servidor encerra a run e liquida a recompensa enquanto a sessão estiver disponível.

---

# 40. EXIT BUTTON

Durante uma Battle Run deve existir no topo da tela:

# EXIT

O botão precisa estar sempre acessível.

Ao clicar:

mostrar confirmação rápida:

**EXIT BATTLE?**

**You will receive 235 Wins from your completed Stages.**

[EXIT]

[CANCEL]

---

# 41. EXEMPLO DE EXIT

Jogador:

completou Stage 1;

completou Stage 2;

completou Stage 3;

está enfrentando Stage 4.

Percebe que Stage 4 está demorando demais.

Pressiona:

EXIT.

Resultado:

recebe recompensas somente dos:

Stages 1;

2;

3.   
    

Stage 4 não concede nada porque não foi concluído.

---

# 42. EXEMPLO DE MORTE

Jogador completa:

Stage 1;

Stage 2;

Stage 3;

Stage 4.

Morre no Stage 5.

Resultado:

recebe as Pending Wins dos Stages:

1–4.

Não recebe Stage 5.

---

# 43. PRINCÍPIO DE RISCO X RECOMPENSA

Esse sistema deve fazer o jogador pensar:

> “Continuo tentando passar mais um Stage ou saio agora?”

Stages posteriores precisam oferecer recompensas proporcionalmente maiores.

Caso contrário, será sempre mais eficiente sair cedo.

---

# 44. CURVA DE WINS POR STAGE

Exemplo inicial:

Stage 1:

2 Wins.

Stage 2:

3.   
    

Stage 3:

5.   
    

Stage 4:

8.   
    

Stage 5:

14.   
    

Stage 6:

22.   
    

Stage 7:

35.   
    

Stage 8:

55.   
    

Stage 9:

85.   
    

Stage 10:

140.   
    

---

# 45. CUMULATIVE WINS EXAMPLE

Se sair após Stage 1:

2 Wins.

Após Stage 2:

5 total.

Após Stage 3:

10.   
    

Após Stage 4:

18.   
    

Após Stage 5:

32.   
    

Após Stage 6:

54.   
    

Após Stage 7:

89.   
    

Após Stage 8:

144.   
    

Após Stage 9:

229.   
    

Após Stage 10:

369.   
    

Isso incentiva progressão.

---

# 46. STAGE REWARD DISPLAY

Durante Battle:

topo da tela deve mostrar algo semelhante a:

**STAGE 7**

e:

**Pending Wins: 89 🏆**

Isso cria tensão e mostra o que está em risco/progresso.

---

# 47. TRANSIÇÃO CONTÍNUA E BOTÕES DE WINS

A entrada do Stage 1 exige Power maior que 0 e libera a barreira individualmente. A placa recomenda 10 Power.

Os Stages ficam em sequência no mesmo corredor, sem teleporte ou contagem regressiva para o próximo. Após eliminar os inimigos, o jogador pode atravessar a barreira a pé para iniciar a etapa seguinte.

- **Direita, amarelo** — coletar as Pending Wins acumuladas e retornar ao Hub.
- **Esquerda, roxo** — oferta de Robux para triplicar a recompensa **do estágio recém-concluído**. O multiplicador deve substituir o valor base daquele estágio uma única vez (somar apenas o bônus de `2 × recompensa base`). As etapas anteriores mantêm o próprio valor.
- Com os Developer Products pendentes de configuração, a oferta roxa fica sinalizada como em breve. Habilitar a compra só quando os IDs e o registro durável do recibo estiverem integrados. A compra não pode cobrar nem pagar em duplicidade.

---

# 48. RUN END

O resumo exibe Stage alcançado, inimigos derrotados, Stages concluídos, Wins recebidas e melhor Stage. Depois, o jogador pode fechar o resumo e continuar no Hub.

---

# 49. PLAYER LEAVING SERVER

Se o jogador desconectar durante Battle:

servidor deve tratar como encerramento da Run.

Pending Wins dos Stages concluídos devem ser liquidadas antes da remoção do Player sempre que tecnicamente possível.

Isso evita perda injusta e também mantém comportamento semelhante ao botão Exit.

---

# 50. CURRENT WINS

CurrentWins representa saldo disponível.

Pode ser gasto.

Usado para:

Weapons;

Eggs;

alguns sistemas.

---

# 51. LIFETIME WINS

LifetimeWins representa Wins totais já liquidadas ao longo da conta.

Nunca diminui.

Pode ser utilizado para:

Achievements;

Leaderboards;

alguns requisitos de Worlds;

estatísticas.

Não desbloqueia Dummies.

---

# 52. WEAPON PILLARS

Weapons são compradas fisicamente no mapa.

Cada World possui sequência de pedestais.

Cada pedestal contém:

modelo;

nome;

raridade;

preço;

estado.

---

# 53. WEAPON PURCHASE

Weapons usam:

# CURRENT WINS

A compra desconta CurrentWins. Jogadores comuns compram na ordem dos pódios. Só o dono identificado pelo painel dev pode pular a ordem, mantendo o preço em Wins, o bloqueio durante a batalha e o fluxo do tutorial.

---

# 54. WEAPON PILLAR STATES

LOCKED.

AVAILABLE.

OWNED.

EQUIPPED.

---

# 55. PILLAR DESIGN

Modelo da Weapon deve flutuar sobre pedestal.

Rotação lenta.

Billboard:

```
KARAMBIT
10 WINS
COMMON
```

Itens futuros permanecem visíveis.

Isso cria desejo de progressão.

---

# 56. WEAPON FUNCTION

Weapon define:

modelo;

Damage Multiplier;

Training Multiplier;

Throw Speed;

Trail;

Impact;

Sound;

Special visuals.

---

# 57. EQUIP LOGIC

No sistema inicial:

uma Weapon equipada define todos os objetos do Orbit.

Karambit equipado:

todos os objetos = Karambit.

Sword:

todos = Sword.

Fire Orb:

todos = Fire Orb.

---

# 58. WORLD 1 WEAPONS — BALANCE INICIAL

### Rusty Knife

Free.

Training:

x1.

Damage:

x1.

---

### Karambit

10 Wins.

Training:

x1.20.

Damage:

x1.25.

---

### Twin Dagger

25 Wins.

Training:

x1.45.

Damage:

x1.60.

---

### Heavy Knife

60 Wins.

Training:

x1.75.

Damage:

x2.

---

### Small Axe

150 Wins.

Training:

x2.10.

Damage:

x2.60.

---

### Kunai

400 Wins.

Training:

x2.60.

Damage:

x3.40.

---

### Curved Saber

900 Wins.

Training:

x3.20.

Damage:

x4.50.

---

### Flame Orb

2K Wins.

Training:

x4.

Damage:

x6.

---

### Energy Blade

4.5K Wins.

Training:

x5.

Damage:

x8.

---

### Void Orb

10K Wins.

Training:

x6.5.

Damage:

x11.

---

# 59. WHY WEAPON TRAINING MULTIPLIER EXISTS

Nova Weapon melhora:

Combat;

Training.

Isso fecha o loop:

Battle;

Wins;

Weapon;

Dummy;

Power;

Battle.

---

# 60. WEAPON RARITIES

Common.

Uncommon.

Rare.

Epic.

Legendary.

Mythic.

Secret.

Celestial.

Void.

Godly.

Rarity deve comunicar principalmente:

prestígio;

visual;

progressão.

---

# 61. AURAS

Aura representa camada visual + multiplicador.

Não deve esconder:

Avatar;

Weapon Orbit.

---

**Dark Lord Aura (2026-11-11, dono; antes "Chained Aura"):** sem correntes. Dois selos void (os "quadrados" de relógio da aura importada) atrás do jogador, asas negras com contorno roxo e penas escuras caindo (do Aura_quart, recoloridas), a aura escura do pack de templates (Aura_DarkRoger: chamas roxas nas mãos, fumaça escura no tronco; sem o rosto de leão das costas) e o círculo embaixo. Vendida numa vitrine atrás dos ovos (`Landmarks.DarkLordAura`), onde um boneco em pé, com o avatar de quem está olhando (cores, roupas, cabeça e acessórios rígidos), usa uma cópia maior. Quem compra usa a versão menor e anda e anima normalmente. Compra no pad (E) ou no menu Auras (linha 12). A Dark Lord aplica +150% ao Power e ao Damage da melhor outra aura que o jogador possui (×2,5), com Basic como referência inicial. A placa mostra 559 Robux. A vitrine está nos Worlds 1 e 2. Ambos usam o mesmo produto Roblox e o mesmo estoque global da aura. A vitrine da Celestial Kitsune também está nos dois Worlds, com o modelo de exposição 12% maior, pelo mesmo produto de 499 Robux e com estoque compartilhado entre os Worlds.

# 62. AURA STATS

Auras podem aumentar:

Power Gain;

Damage.

Exemplo:

Basic:

Power x1.

Damage x1.

Blue:

x1.15;

x1.05.

Flame:

x1.35;

x1.15.

Lightning:

x1.70;

x1.25.

Void:

x2.20;

x1.40.

Cosmic:

x3;

x1.60.

---

# 63. AURA SOURCES

Wins.

Crystals.

Bosses.

Achievements.

Events.

Rare Drops.

---

# 64. PETS

Pets são multiplicadores secundários.

Não são foco principal.

Inicial:

3 equip slots.

---

# 65. PET MULTIPLIER

Bonuses devem inicialmente ser aditivos.

Exemplo:

+10%.

+15%.

+20%.

Total:

+45%.

PetMultiplier:

x1.45.

---

# 66. EGGS

Eggs podem utilizar Wins.

Worlds avançados podem possuir Eggs de Crystals.


**Pets e ovos (2026-11-10, dono):** sem gatos/cachorros — criaturas dos packs (lobos, morcego, golems, cães infernais, grifo, fênix, dragão), as melhores nos ovos pagos. Normal: Wolf, Gremlin, Rumblepaw, Evil Wolf. Shock: Imp, Cerbero, Rock Golem, Withered Angel. Chaos (morcego): Bat, Crypt Golem, Hellhound. Celestial: Griffin, Phoenix, Dark Dragon. Ovos lisos sem rosto (ovo de blocos do pack Studs Eggs recolorido), exceto o Chaos Egg (ovo de morcego); todos virados para o caminho.
---

# 67. PET FUSION

4 iguais:

Shiny.

Futuro:

Void;

Cosmic.

---

# 68. REBIRTH

Rebirth é uma das progressões principais porque:

# LIBERA NOVOS DUMMIES.

Essa deve ser uma das maiores motivações para Rebirth.

---

# 69. REBIRTH REQUIREMENT

O Rebirth exige um Level mínimo, sem cobrança em Power ou Wins. Configuração inicial: `RequiredLevel = 10 + 5 × Rebirths`. O primeiro exige Level 10 fora do tutorial. Durante o tutorial, o primeiro Rebirth fica disponível depois de subir um nível a partir da compra do Karambit e acertar o Basic Dummy. O segundo exige Level 15. A interface exibe o Level atual e o necessário. Rebirth fica disponível no Hub.

O Auto Rebirth tem um switch horizontal ON/OFF abaixo de Auto para quem possui a Game Pass. A preferência é salva no perfil. Skip Rebirth custa 15 Robux e concede um Rebirth sem exigir Level. Caso a compra chegue durante uma batalha, o crédito é aplicado ao sair da batalha.

---

# 70. REBIRTH RESET

Resetar Power total, barra de Power, Level e Orbit para o estado inicial. O Rebirth só pode ser feito fora de uma Battle Run.

---

# 71. O QUE REBIRTH MANTÉM

Weapons.

Auras.

Pets.

World Unlocks.

LifetimeWins.

CurrentWins preferencialmente.

Index.

Achievements.

Cosmetics.

---

# 72. REBIRTH REWARD

Multiplicadores configuráveis. Power do treino (dono, 2026-11-12): cada Rebirth soma x1 de força, `1 + 1 × Rebirths` (0 = x1, 1 = x2, 2 = x3...). Dano: `1 + 0.25 × Rebirths`. Fonte única: `ReplicatedStorage.OrbitTraining.RebirthConfig` (servidor e menu usam o mesmo módulo). O mesmo Power ganho no treino também preenche a barra de Level.

---

# 73. REBIRTH + DUMMY LOOP

Exemplo:

0 Rebirth:

Basic Dummy.

1 Rebirth:

Iron Dummy.

3:

Crystal.

7:

Energy.

15:

Void.

30:

Celestial.

Isso cria objetivos claros de longo prazo.

---

# 74. FIRST REBIRTH EXPERIENCE

Ao realizar primeiro Rebirth:

mostrar:

**REBIRTH COMPLETE!**

**Power Multiplier Increased!**

e:

# NEW DUMMY UNLOCKED!

Mostrar câmera ou seta apontando para:

Iron Dummy.

---

# 75. BALANCEAMENTO DE INIMIGOS

Ajustar HP, alcance, movimento, ritmo de ataque e dano conforme a dificuldade do Stage. O incentivo de avançar vem das Wins por Stage.

---

# 76. EXEMPLO DE PROGRESSÃO DE INIMIGOS

Os primeiros Stages começam com esqueletos, batedores e elites. Estágios posteriores aumentam HP, velocidade ou dano. O jogador pode voltar ao treino para ganhar Power antes de tentar avançar.

---

# 77. ENEMY HP

HP baseado no dano esperado do jogador.

Normal:

aproximadamente 8–12 impactos.

Elite:

25–35.

Boss:

80–120.

A referência mais recente de HP do World 1 está em [[HP inimigos]]. Para esta revisão, os valores e o tamanho das ondas foram conferidos pelas 17 capturas. A configuração ativa fica em OrbitBattleRules.

Revisões de HP e contagem: Stage 1: 3 × 150. Stage 2: 3 × 668. Stage 7: 4 × 6,25M. Stage 10: 3 × 1,72B. Stage 14: 1 × 872,16B e 3 × 944,84B. Stage 15: chefe de 2,77T, um inimigo de 2T e 3 × 1,84T. Stage 16: 3 × 17,59T. Stage 17: 3 × 16,91T e 3 × aproximadamente 18,4T. O Stage 12 mantém os valores anteriores, pois ficou de fora da nova sequência de imagens.

No tutorial, os três inimigos do Stage 1 têm 30 HP cada.

---

# 78. TIME TO KILL

Com Power recomendado:

Normal:

2–4 segundos.

Elite:

7–12.

Mini Boss:

15–25.

Boss:

25–45.

---

# 79. BATTLE DIFFICULTY

Cada Stage deve aumentar dificuldade.

Pode aumentar:

Enemy HP;

Enemy Damage;

Enemy Count;

Enemy Type;

Enemy Speed;

Enemy Abilities.

---

# 80. STAGE FAILURE

Não existe necessariamente mensagem de “Failed” enquanto jogador ainda estiver vivo.

Se não consegue matar:

pode escolher Exit.

Se morrer:

Run termina automaticamente.

---

# 81. WHY EXIT EXISTS

Exit evita que jogador fique preso durante minutos em um Stage acima da sua força.

A decisão deve ser:

> “Ainda vale tentar?”

Se não:

Exit;

collect Wins;

upgrade;

train;

return.

---

# UPGRADES (árvore de hexágonos, 2026-11-12, dono)

Aba Upgrades igual à referência: hexágonos em volta do hexágono vermelho "Upgrades", comprados com Wins (as Trophies da referência). Azul = comprado, cinza com preço = disponível (amarelo dá para comprar, vermelho ainda não), verde = Robux, "?" = próximo da trilha ainda escondido. Passar o mouse mostra a caixinha da referência (nome, preço ou OWNED, efeito). Upgrades são permanentes (não resetam no Rebirth).

Valores da referência mantidos onde aparecem nas imagens; o resto é **proposta** na mesma curva:
- Power (Strength): I 50 +2% · II 600 +3% · III 8K +5% · IV 810K +8% · V 5M +12% (Power por hit/clique)
- Wins (Trophies): I 75 +2% · II 1.2K +3% · III 20K +5% · IV 650K +8%
- Luck: I 100 +1% · II 2K +1,5% · III 40K +2,5% · IV 1M +4% · V 6M +6% (pets mais raros dos ovos pesam mais)
- Friend Boost: I 1.4K +11% Power por amigo no servidor · II 250K +6% (máx. 5 amigos)
- Walk Speed: I 150 +0,3 · II 15K +0,5 · III 400K +0,8
- Crit Damage: I 1.8K +4% · II 60K +6% · III 1.5M +10%
- Bonus: 15 Robux, +10% Power (SOON, sem Developer Product); SKIP com Robux nos tiers caros (SOON)

---

# 82. SPECIAL ATTACK

Habilidade principal:

# ORBIT BURST

Todos os ataques disponíveis são lançados rapidamente.

Cooldown:

3 segundos após cada uso válido.

---

# 83. SPECIAL VISUAL VARIATION

Karambit:

Blade Barrage.

Fire Orb:

Firestorm.

Planet:

Planetary Strike.

Black Hole:

Singularity Collapse.

Lógica permanece semelhante.

---

**Especial de cada arma (2026-11-11, dono):** o E (Orbit Burst) tem um visual próprio por arma, feito com o pack 100+ Combat VFX. Mesma regra do §82: 3× o dano do ciclo, 3 s, só em batalha nos servidores publicados; o dano cai nos momentos do efeito. Comuns simples, raras mais elaboradas: Rusty Knife = Rusty Slash (corte laranja); Karambit = Hook Frenzy (redemoinho + 2 cortes); Twin Dagger = Twin Fang (cortes em X duplos); Heavy Knife = Cleaver Drop (cutelo gigante cai do céu, onda de choque); Small Axe = Frost Cleave (machado girando, estilhaço de gelo); Kunai = Kunai Rain (chuva de kunais com raios); Curved Saber = Crescent Moon (sabre gigante varre em meia-lua); Flame Orb = Meteor (orbe vira meteoro, cai do céu com rastro de fogo e explosão); Energy Blade = Judgement Blade (espada gigante carrega no céu e crava no chão com pilar de luz); Void Orb = Singularity Collapse (buraco negro cresce, puxa e explode); Eclipse Chakram = Total Eclipse (chakram gigante circula cortando, clarão dourado); Shadow Claw = Shadow Rend (3 rasgos de garra + garra gigante + explosão sombria); Flame Scythe = Reaper's Harvest (foice gigante gira 360° em fogo, depois erupções). A câmera de quem usou treme nos impactos grandes; outros jogadores perto também veem o efeito.

**Especiais do World 1 refeitos (2026-11-27, dono):** mesmos nomes, tempos de dano e cooldown. Cada arma agora tem coreografia própria com a arma gigante, pose do personagem e golpe em três tempos (clarão, corpo, cauda com fumaça, brasas e marca no chão). Detalhe por arma no PROJECT_STATE.

O dono identificado pelo painel dev pode pré-visualizar o Orbit Burst fora da batalha após concluir o tutorial. A prévia aparece só para ele, usa o cooldown normal de 3 s e serve apenas para testar o visual e o som.

**Especiais das armas do World 2 (2026-11-17):** cada arma do deserto tem aura própria na órbita e nos pódios, além de som e sequência de impactos próprios no Orbit Burst.

- Desert Blade: Dune Slash abre um leque de lâminas de areia.
- Cobra Whip: Venom Lash desfere dois botes verdes com trajetórias curvas.
- Scarab Tome: Scarab Swarm invoca escaravelhos sobre um selo turquesa.
- Ankh Staff: Ankh Judgement acende selos e colunas douradas.
- Falcon Bow: Falcon Volley dispara três salvas de flechas luminosas.
- Sand Hourglass: Sands of Time fecha dois anéis de marcações de ampulheta.
- Pyramid Shard: Pyramid Strike ergue e estilhaça uma pirâmide de luz ciano.
- Sun Chakram: Sun Disc lança um disco solar que atinge os alvos e volta para o jogador.
- Pharaoh Scepter: Pharaoh's Wrath ergue obeliscos que disparam raios azuis.
- Sandstorm Scythe: Sandstorm Harvest arrasta um ciclone de areia na trajetória da foice.

Os emissores vieram de Aura e Alot vfx. As geometrias das armas e o escaravelho usam os modelos do jogo. O servidor usa o mesmo cálculo de dano do Orbit Burst, a mira automática e o cooldown de 3 s. Cada arma define os tempos de impacto em Specials, usados pelo servidor, pelos efeitos e pelo som.

# 84. DASH

Dash simples.

Cooldown:

aproximadamente 3 segundos.

Serve para:

Boss;

dodges;

positioning.

---

# 85. BOSSES

Bosses precisam atacar.

Não devem apenas possuir HP alto.

---

**Boss final do World 1 (2026-11-10, dono):** o Stage 10 (último antes de liberar o World 2) é o **Skeleton King**, o modelo `SkeletonBoss` importado pelo dono. Anda com a animação Walk feita no Animation Editor e tem dois ataques telegrafados: golpe de foice (círculo vermelho de alcance durante a preparação) e Ground Slam (foice acima da cabeça → pancada no chão, círculo vermelho de 12 studs). Números no `OrbitBattleRules` (HP 24000, Reach 7, Slam 40 de dano).

---

**Visual dos inimigos (2026-11-11, dono):** todos os mobs comuns usam os modelos **Soldier** e **Captain** importados pelo dono (cavaleiros de espada). Comum = Soldier; Elite = Captain (×1,2); Mini Boss com Slam (Stage 5, "Warden Captain") = Captain grande (×1,7). Andam com a animação Walk do Animation Editor de cada modelo e atacam com a espada: golpe (ergue a espada → corte) e Slam (espada com as duas mãos acima da cabeça → pancada no chão), com rastro de corte do template Combat VFX. Nomes trocados para combinar: Soldier, Guard, Scout, Captain, Guard Captain, Knight, Knight Captain, Vanguard, Vanguard Captain, Warden Captain, Sentinel, Sentinel Captain, Stalker, Dark Knight, Dark Captain, Royal Guard, Royal Captain, Death Knight, Death Captain. Skeleton King continua o boss do Stage 10. Mobs se afastam um pouco uns dos outros para não ficarem empilhados.

**Estilo de arte de todos os assets (2026-11-11, dono):** tudo no jogo é **voxel, blocado e cartoon, com outline preto**. Modelos novos são feitos no Blender pelo workflow `assets/pipeline/blender-cel-outline/` (outline de casco invertido + export FBX com textura assada; pets saem em peças rígidas, uma por osso, com script de rig Motor6D). Referências: `Referencias/Modelos/ref-ovos-voxel.png`, `ref-pets-voxel-1.png`, `ref-pets-voxel-2.png`. Rosto padrão dos pets: olhos quadrados brancos com moldura escura, pupila e brilho, bochechas rosa.

**Balanceamento dos ovos do World 1 (2026-11-12, dono, painéis da referência):** cada pet mostra um multiplicador de força "xN" (Bonus aditivo = (N − 1) × 100%).
- Normal Egg (25 Wins): Wolf x1.5 47,8% · Gremlin x2 29,3% · Dusk Bat x4 12,5% · Crystal Golem x4.5 6,3% · Dragon x7 3,1% · Void Cube x10 1%.
- Shock Egg (2.5K Wins): Imp x4 53% · Rumblepaw x7 33,4% · Cerbero x12 8,4% · Rock Golem x16 4,2% · Withered Angel x20 1%.
- Chaos Egg (59 / 139 / 449 Robux): Bat x8 53% · Evil Wolf x14 33,4% · Crypt Golem x22 8,4% · Hellhound x30 4,2% · **falta o pet x50 (1%)**.
- Celestial Egg (115 Robux; 3 e 10 ainda proposta): Griffin x15 53% · Phoenix x30 33,4% · **faltam os pets x52 (8,4%) e x80 (4,2%)** · Dark Dragon x120 1%.
- Enquanto os 3 pets não existem, as chances mostradas saem da tabela real (Chaos e Celestial somam menos e o jogo recalcula).

**Pets do Normal Egg (2026-11-11, dono):** os primeiros pets no estilo novo (voxel com outline, feitos no Blender): Wolf 40/100 (Common, +5%), Dusk Bat 30/100 (Common, +8%, voa), Crystal Golem 18/100 (Uncommon, +12%), Dragon 9/100 (Rare, +20%), Void Cube 3/100 (Rare, +30%). Substituem Wolf (antigo), Gremlin, Rumblepaw e Evil Wolf.

**Modelos das armas do World 1 (2026-11-11, dono):** as 10 armas foram refeitas em estilo bloco, cada raridade mais trabalhada que a anterior, expostas em par cruzado nos pilares (orbes: uma peça grande). Rusty Knife (faca gasta com ferrugem e lasca), Karambit (garra curva com anel), Twin Dagger (adaga dupla esmeralda), Heavy Knife (cutelo), Small Axe (machadinha de gelo), Kunai (lâmina-folha com nervura neon e fita), Curved Saber (cimitarra roxa com guarda dourada), Flame Orb (orbe em berço de ferro com coroa de chamas), Energy Blade (espada de luz com estilhaços flutuando), Void Orb (singularidade com disco e cristais). VFX dos packs do template (brasas, estrelas, faíscas, chama escura) a partir do Kunai. Nomes, preços e multiplicadores não mudaram.

**Terceiro degrau de armas (2026-11-11, dono):** as 3 armas novas feitas no Blender ficam no último pódio (antes eram 3 vitrines "locked"), que subiu 3 studs para ter o mesmo passo dos degraus 1 e 2, com escadinha de 4 degraus em cada patamar lateral. Ordem e preços são **proposta (revisar no balanceamento)**, seguindo ~x2,2 por arma (§126) e as raridades do §60 depois de Mythic: Eclipse Chakram 22K Wins (x8 Training, x15 Damage, Secret), Shadow Claw 50K (x10, x20, Celestial), Flame Scythe 110K (x12,5, x27, Void). Efeitos das armas a partir do Kunai: emissores dos templates Aura e Alot vfx (raios, faíscas, estrelas, fogo, chama escura, cadeados dourados), reduzidos ao tamanho da arma. Texturas tremendo: corrigido no modelo (sem faces coplanares entre cores, `weapons_world1.zfix`) e MeshParts com RenderFidelity Precise.

**Captain = mini boss do Stage (2026-11-11, dono):** o Captain de cada Stage (os Elite e o Warden Captain do Stage 5) é o mini boss: bem maior que os soldados (×1,75 do tamanho do Soldier; Warden ×2,15, quase do tamanho do Skeleton King), barra roxa de boss, alcance maior. Dano **baseado no Level do jogador**: golpe = Dano × 2 + 1,5 × Level, no máximo 40% da vida do jogador. Ataque próprio **SPIN**: abaixa e puxa a espada (círculo vermelho de 7,5 studs; 9 no Warden) por 1 s e gira duas vezes com a espada esticada, acertando tudo dentro do círculo com 1,5× o golpe (máx. 55% da vida), a cada ~6 s. O Slam do Warden também cresce com o Level (+2 por Level, máx. 60%). Números em `OrbitBattleRules.Captain`.

**Dano por contato (2026-11-10, dono):** encostar no corpo de um mob tira metade do dano dele (`ContactDamageScale` 0,5), no máximo uma vez a cada 0,8 s, e empurra o jogador uns 5 studs para fora com um flash vermelho. Tamanho do corpo: raio 1,7 / altura 5 (Elite ×1,22, bosses de Slam ×1,8, Skeleton King 3,2 / 13). Config em `OrbitBattleRules`.

---

# 86. BOSS ATTACKS

Ground Slam.

Shockwave.

Projectile.

AoE.

Dash.

Summon.

---

# 87. BOSS TELEGRAPH

Ataques fortes sempre devem ter aviso.

Exemplo:

círculo no chão;

charge animation;

sound;

VFX.

---

# 88. RECOMPENSAS DE BOSS

Bosses podem liberar recompensas próprias, como Wins de Stage ou drops configurados, sem introduzir uma moeda separada para a barra de Level.

---

# 89. SERVER BOSS

Sistema independente de Battle Stages.

Timer global.

Exemplo:

**NEXT BOSS: 08:20**

Server Boss pode fornecer:

Crystals;

Auras;

Pets;

Cosmetics.

---

# 90. CRYSTALS

Moeda avançada.

Introduzida posteriormente.

Não poluir onboarding.

---

# 91. CRYSTAL SOURCES

Server Boss.

Special Boss.

Events.

Daily.

Rare Drops.

---

# 92. QUESTS

Exemplos: ganhar 1K Power, subir de Level, derrotar 25 inimigos, concluir Stage 5, fazer um Rebirth e comprar uma arma.


**Implementado (2026-11-10):** menu Quests da referência com abas DAILY (6 quests, reset 00:00 UTC) e WEEKLY (5, reset segunda 00:00 UTC). Contam: minutos jogados, inimigos, stages, level ups, ovos abertos, Free Gifts resgatados, Rebirths e Skeleton King derrotado. Recompensas: Wins, boosts x2 Power/Wins por minutos, ovo. Resgatar todas as diárias soma 1 dia na **sequência** (fogo): +2% de Power no treino por dia, máx. +20%; perder um dia zera. Números em `ReplicatedStorage.OrbitTraining.QuestsConfig`.
---

# 93. QUEST WINS

Quests podem dar Wins diretamente se desejado.

Porém isso deve representar uma fonte secundária.

A fonte principal de Wins continua:

# STAGES.

---

# 94. PLAYTIME REWARDS

O botão Rewards abre Free Gifts. Os presentes de 5, 15 e 60 minutos têm contadores independentes e resgates ilimitados na mesma sessão. Cada faixa reinicia sua contagem após o resgate. Morrer durante a sessão preserva os contadores. Entrar em outro servidor reinicia a contagem.

| Faixa | Prêmios e chances |
| --- | --- |
| 5 min | Normal Egg 38,6%, Shock Egg 18%, poção ×2 Power por 3 min 23%, poção ×2 Wins por 3 min 20%, Chaos Egg 0,4% |
| 15 min | Normal Egg 30%, Shock Egg 30%, poção ×2 Power por 6 min 19%, poção ×2 Wins por 4 min 19%, Chaos Egg 2% |
| 60 min | Shock Egg 30%, poção ×2 Power por 12 min 19%, poção ×2 Wins por 8 min 19%, Chaos Egg 30%, Celestial Egg 2% |

O servidor sorteia um prêmio por resgate. Ovos concedem um pet gratuitamente e usam a animação de abertura. Se o inventário estiver cheio, o prêmio sorteado fica reservado até uma nova tentativa na mesma sessão. Poções vão para Items no inventário. O ×2 Wins usado na corrida entra no pagamento final (§145). Chances e tempos são definidos em PlaytimeRewards.

---

# 95. DAILY REWARDS

Sequência de 7 dias.

Rewards:

Boosts;

Wins;

Crystals;

Eggs;

Cosmetics.


**Implementado (2026-11-10):** botão "Daily" no HUD (entre Invite e Rewards) abre os 7 dias: 1 resgate por dia UTC; dias seguidos avançam, faltar um dia volta ao Dia 1, depois do Dia 7 recomeça. Dia 1 +10 Wins, 2 x2 Power 15 min, 3 +25 Wins, 4 Normal Egg, 5 x2 Wins 15 min, 6 +50 Wins, 7 (OP) Shock Egg. Sem Crystals/Cosmetics ainda (não existem no jogo).
---

# 96. WORLDS

Cada World possui:

Hub;

Dummies;

Weapon Pillars;

Battle Area;

Enemies;

Stages;

Boss;

Eggs;

Auras;

Portal.

---

# 97. WORLD 1

Training Grounds.

Estética:

studs;

verde;

amarelo;

cinza;

madeira;

pedra.

Orbit progression:

knives;

karambits;

daggers;

axes;

first magic.

---

# 98. WORLD 2

Elemental Temple.

Fire;

Ice;

Lightning.

---

# 99. WORLD 3

Arcane Realm.

Magic;

Energy;

Dark Powers.

---

# 100. WORLD 4

Celestial Realm.

Meteors;

Moons;

Stars.

---

# 101. WORLD 5

Void Realm.

Planets;

Singularities;

Black Holes.

---

# 102. WORLD UNLOCK

Novo World pode exigir:

Boss anterior derrotado;

Lifetime Wins;

Highest Stage.

Nunca depender dos Dummies.

Dummies dependem apenas de:

Rebirth.

---

# 103. STUD STYLE

Todo o jogo utiliza estética de Roblox studs.

Chão:

studs claros e visíveis.

Estruturas:

blocos.

Paredes:

cores saturadas.

Arquitetura:

simples;

grande;

legível.

---

# 104. MATERIALS

Plastic.

SmoothPlastic.

Neon apenas para destaque.

Evitar:

realismo;

PBR pesado;

ambientes hiper detalhados.

---

# 105. MAP SIZE

Maps devem ser compactos.

Spawn → Dummy:

3–5 segundos.

Spawn → Weapons:

3–5.

Spawn → Battle:

5–8.

---

# 106. HUB

Elementos principais visíveis do Spawn:

Dummies.

Weapons.

Battle.

Pets.

Auras.

Rebirth.

World Gate.

Boss Timer.

---

# 107. HUD

Exibir Power total acima da barra, Level e progresso / requisito dentro da barra, além de Orbit, Wins, Rebirths e Crystals após o desbloqueio.

---

# 108. BATTLE HUD

Ao entrar em Run:

HUD adicional.

Topo:

```
STAGE 6
Pending Wins: 54
[EXIT]
```

Também:

Enemy/Wave progress.

---

# 109. EXIT BUTTON POSITION

Sempre no topo.

Grande o suficiente para ser encontrado.

Não tão grande a ponto de provocar cliques acidentais.

---

# 110. EXIT CONFIRMATION

Mostrar:

```
EXIT BATTLE?

Current Stage: 7
Completed: 6
You'll receive: 54 Wins

EXIT
CANCEL
```

---

# 111. RUN DATA

Durante Battle, o servidor mantém Stage atual, Stages concluídos, Pending Wins, inimigos derrotados e horário de início quando aplicável.

---

# 112. RUN SETTLEMENT

Função central:

```
SettleBattleRun()
```

Ela:

valida PendingWins;

adiciona a CurrentWins;

adiciona a LifetimeWins;

zera PendingWins;

encerra Run;

teleporta jogador ao Hub;

mostra Summary.

---

# 113. STAGE CLEAR

Concluir uma etapa marca seus inimigos como derrotados, acrescenta sua recompensa a Pending Wins, atualiza Highest Stage e habilita os botões. O próximo Stage começa quando o jogador atravessa a barreira liberada.

---

# 114. ENEMY DEATH

A derrota validada no servidor atualiza o contador de inimigos e a conclusão do estágio.

---

# 115. DUMMY HIT

O impacto validado concede Power total e o mesmo progresso para o Level atual. Ao completar o requisito, sobe o Level e acrescenta um Orbit.

---

# 116. PROGRESSÃO PRINCIPAL RESUMIDA

Dummy → Power total + barra → Level → Orbit. Inimigos → conclusão do Stage. Stage concluído → Pending Wins. Coleta, morte ou Exit → Wins disponíveis. Wins → armas. Level mínimo → Rebirth → novos dummies.

---

# 117. PRIMEIRO MINUTO

O jogador nasce com a Rusty Knife, entra na área do Dummy e vê a barra subir junto com o Power. Quando estiver pronto, entra a pé na área de batalha, derrota inimigos e escolhe entre coletar ou avançar.

---

# 118. PRIMEIROS 5 MINUTOS

O tutorial começa com o texto de clicar ou tocar para ganhar Strength e uma barra grande até 10. Uma trilha luminosa no chão acompanha o destino atual. No primeiro combate, o guia destaca Orbit Burst e indica E no teclado, toque no celular ou Y no controle. O jogador entra no Stage 1, derrota os três mobs (30 HP cada nas corridas do tutorial), coleta 1 Win no pad amarelo, compra o Karambit por 1 Win e sobe um nível no Basic Dummy. Ao alcançar essa meta, o primeiro Rebirth do tutorial fica disponível e a tela escurece em volta do botão indicado.

O servidor registra cada etapa concluída. O progresso acompanha o perfil em novas sessões. No primeiro Rebirth do tutorial, o jogador vê TUTORIAL COMPLETE!, ouve o som de vitória e recebe 1 Normal Egg grátis pela abertura padrão. O pet e a conclusão do tutorial fazem parte do mesmo perfil salvo. O Daily Rewards abre ao terminar a revelação do ovo.

Durante o tutorial, a interface mostra o guia, o objetivo atual e os números de dano. Os avisos comuns e as quests ficam escondidos até o fim. A compra do Karambit tem texto, confete e som de vitória. Durante o tutorial, menus e ações fora da etapa atual ficam bloqueados e exibem “Complete the tutorial first!”. A saída da batalha e os controles de combate ficam disponíveis durante a corrida. No Rebirth, o destaque abre espaço somente para o botão correto.

Perfis antigos com Rebirth já concluído começam com o tutorial finalizado. Se o jogador antigo ainda tiver o Karambit ou saldo para comprá-lo, o tutorial começa pela próxima etapa correspondente.

---

# 119. PRIMEIROS 10 MINUTOS

Jogador deve:

ter vários Orbit;

possuir algumas Weapons;

chegar a Stages mais difíceis;

ter utilizado Exit pelo menos potencialmente;

compreender Pending Wins;

ter objetivo de primeiro Boss.

---

# 120. PRIMEIROS 20–35 MINUTOS

Primeiro Rebirth.

Novo Dummy liberado.

Progressão acelera.

Jogador sente:

“Agora consigo chegar muito mais longe.”

---

# 121. BALANCEAMENTO DE RUN

Battle não deve ser simplesmente:

“chegue até o último Stage sempre.”

Idealmente existe um ponto em que:

enemy HP aumenta;

TTK cresce;

risco cresce;

jogador percebe que seria melhor sair.

---

# 122. STAGE WALL

Se jogador está no Power correto:

Stage:

rápido.

Se levemente abaixo:

possível.

Se muito abaixo:

inimigos demoram demais.

Isso naturalmente incentiva:

Exit → Upgrade → Train.

---

# 123. WINS SCALING

Stages mais profundos precisam ser proporcionalmente mais lucrativos.

Objetivo:

evitar estratégia dominante:

“farmar Stage 1 e sair”.

Quanto mais longe:

melhor Wins/minute.

---

# 124. PROGRESSÃO EM STAGES POSTERIORES

Os Stages posteriores aumentam a dificuldade e o retorno em Wins. O ganho de Level continua ligado ao Power do treino.

---

# 125. POWER SCALING

Dummies melhores são ligados aos Rebirths.

Isso significa:

Rebirth melhora multiplicador permanente;

e libera Training Multipliers muito melhores.

Os dois efeitos juntos tornam Rebirth extremamente valioso.

---

# 126. WEAPON COST CURVE

World 1 exemplo:

10.   
    
11.   
    
12.   
    
13.   
    
14.   
    
15.   
    

2K.

4.5K.

10K.

Progressão média:

aproximadamente 2–2.5x.

---

# 127. REWARD CADENCE

Micro: impactos, Power e progresso da barra. Médio: Level, +1 Orbit, Stage Clear e coleta. Grande: arma, novo Dummy, Boss e Rebirth.

---

# 128. NUMBER FORMAT

K.

M.

B.

T.

Qa.

Qi.

Sx.

Sp.

Oc.

No.

Dc.

Nunca mostrar números enormes completos.

---

# 129. CONFIG SYSTEMS

Todos os valores precisam ser Data Driven.

Configs:

WeaponsConfig.

DummiesConfig.

EnemiesConfig.

StagesConfig.

WorldsConfig.

AurasConfig.

PetsConfig.

RebirthConfig.

QuestsConfig.

BossesConfig.

---

# 130. STAGE CONFIG

Cada Stage deve possuir:

Id.

World.

StageNumber.

EnemyGroups.

EnemyCount.

Boss.

WinReward.

RecommendedPower.

TransitionTime.

MapArea.

---

# 131. ENEMY CONFIG

Cada inimigo configura Id, nome, World, HP, dano, velocidade, intervalo de ataque, distância de detecção, alcance, modelo e tipo de IA.

---

# 132. DUMMY CONFIG

Dummy:

Id.

Name.

World.

PowerMultiplier.

RequiredRebirths.

Model.

Position.

VFXTheme.

---

# 133. WEAPON CONFIG

Weapon:

Id.

Name.

World.

Price.

Currency.

Rarity.

Model.

DamageMultiplier.

TrainingMultiplier.

ThrowSpeed.

Trail.

HitVFX.

Sound.

---

# 134. PLAYER DATA

Dados de progressão: Power total, progresso do nível, Level, Current Wins, Lifetime Wins, Rebirths, arma equipada, armas compradas, Auras, Pets, Worlds, Highest Stage, Boss Kills, Crystals, Index, Quest Data, Playtime e Settings. Servidores publicados usam o perfil persistente, incluindo recibos e preferências de música, efeitos sonoros e VFX reduzidos. Testes no Roblox Studio usam somente a memória da sessão, inclusive para ranking, tags e estoque limitado. Ao encerrar a sessão, as Wins de estágios concluídos são liquidadas antes de salvar o perfil.

---

# 135. PENDING RUN DATA

PendingWins não precisa obrigatoriamente ser persistência permanente.

Mas precisa ser mantido server-side durante a sessão.

BattleRun:

Active.

CurrentStage.

CompletedStages.

PendingWins.

RunXP.

EnemiesKilled.

StartTime.

---

# 136. SERVER AUTHORITY

O servidor controla Power, progresso do nível, Level, dano, HP, ativação da próxima barreira, Stages concluídos, Pending Wins, coleta, compras, Rebirth e desbloqueios.

---

# 137. CLIENT AUTHORITY

Cliente controla somente apresentação:

Orbit visual.

Throw animation.

Trails.

Particles.

Damage Numbers.

Power Popups.

UI.

Sounds.

Camera.

---

# 138. ORBIT PERFORMANCE

Não utilizar física server-side para Orbit.

Utilizar:

CFrame;

interpolação;

client-side rendering.

---

# 139. HIT VALIDATION

Servidor determina:

target válido;

attack cooldown;

damage;

Dummy hit;

Enemy hit.

Cliente não informa quanto dano causou.

---

# 140. OBJECT POOLING

Utilizar Pool para:

Orbit projectiles;

Hit VFX;

Damage numbers;

Power popups.

---

# 141. LOD

Player local:

Orbit completo.

Players próximos:

versão reduzida.

Players distantes:

simplificado.

Muito distantes:

sem Orbit rendering.

---

# 142. MOBILE

Performance mobile é prioridade.

Evitar:

particles excessivas;

Lights excessivas;

physics;

muitos transparent parts;

centenas de models.

---

# 143. AURAS E PERFORMANCE

Auras precisam possuir níveis de qualidade.

High.

Medium.

Low.

Settings pode reduzir VFX.

---

# 144. MONETIZAÇÃO

Possibilidades: x2 Power, x2 Wins, ×3 Wins de um estágio específico, +Pet Equip, VIP, Starter Pack, Boss Spawn e boosts. O fluxo de Robux depende de Developer Products e confirmação durável do recibo.

---

# 145. X2 WINS

x2 Wins deve ser aplicado durante:

# RUN SETTLEMENT.

Exemplo:

Pending:

100.   
    

x2 Wins:

payout:

200.   
    

LifetimeWins:

+200.

---

# 146. BOOST DE PROGRESSO

Boosts de Power aplicam o ganho ao total e à barra. Não há boost de XP separado na progressão atual.


**Power Packs (2026-11-09):** três botões abaixo da barra de Level (laranja, roxo, vermelho) vendem Power. O valor acompanha a progressão: `Factor × Power necessário para o Level atual` (3x, 12x, 60x; config `ReplicatedStorage.OrbitTraining.PowerPacks`). Ficam em "SOON!" até existirem os Developer Products e o ProcessReceipt.

---

# 147. X2 POWER

Power entregue por Dummy hit é multiplicado.

---

# 148. AUTO TRAIN

Auto Train mantém Training State sem necessidade de interação repetida.

Não aumenta Power por si só.

---

# 149. SOCIAL BONUS

Friends podem aumentar Power.

Exemplo:

+5% por friend.

Cap:

25%.

---

# 150. LEADERBOARDS

Power.

Highest Stage.

Lifetime Wins.

Rebirths.

Boss Kills.

Highest Stage é particularmente importante por combinar com Battle Run.


**Implementado (2026-11-10):** as 3 placas do Hub (PLAYTIME, POWER, WINS = Lifetime Wins), como na referência: top 8 global (OrderedDataStore, atualiza a cada 60 s, guarda o melhor de cada jogador) com foto, nome e valor curto. Sem acesso a DataStore (Studio) mostram os jogadores do servidor ("THIS SERVER • LIVE"). Highest Stage / Rebirths / Boss Kills ainda sem placa no mapa.
---

# 151. BEST STAGE

Registrar:

HighestStage.

Quando jogador supera recorde:

mostrar:

# NEW BEST!

**Stage 12**

Grande celebração.

---

# 152. PURPOSE OF BATTLE SYSTEM

Battle precisa criar a sensação:

> “Só mais um Stage.”

O jogador vê:

Pending Wins.

Próximo Stage.

Power atual.

Recompensa seguinte.

E toma decisão.

Esse é um dos principais elementos de retenção do jogo.

---

# 153. PURPOSE OF REBIRTH SYSTEM

Rebirth precisa criar:

> “Se eu resetar agora, meu treinamento vai ficar muito mais rápido porque libero outro Dummy.”

Portanto o próximo Dummy deve estar fisicamente visível antes do jogador conseguir utilizá-lo.

---

# 154. PURPOSE OF WEAPON SYSTEM

Weapon cria antecipação visual.

O jogador precisa conseguir olhar para os pilares e pensar:

> “Quero aquele próximo.”

Nunca esconder toda Weapon progression apenas em menus.

---

# 155. PURPOSE OF LEVEL SYSTEM

Level mostra o avanço alcançado pelo Power acumulado na barra e determina quantos objetos orbitam o jogador.

---

# 156. PURPOSE OF POWER

Power responde:

> “Quanto dano meus Orbit Items causam?”

---

# 157. PURPOSE OF LEVEL POWER

A barra mostra quanto Power falta para o próximo Level. O número acima mostra quanto Power o jogador acumulou desde o início ou último Rebirth.

---

# 158. PURPOSE OF WINS

Wins respondem:

> “Qual será meu próximo Orbit Item?”

---

# 159. PURPOSE OF DUMMIES

Dummies respondem:

> “Quão rápido consigo aumentar meu Power?”

---

# 160. PURPOSE OF REBIRTH

Rebirth responde:

> “Quão rápido consigo voltar ainda mais forte?”

---

# 161. IDENTIDADE FINAL

O jogador treina os objetos em Dummies para ganhar Power e Levels. Cada Level adiciona um Orbit. Na batalha, limpa Stages, atravessa as barreiras a pé e escolhe quando coletar Wins. As Wins compram armas e o Level necessário libera o Rebirth.

## Balanceamento do World 1 pela referência (2026-11-13) — testado em Play
Fonte: `Referencias/Balanceamente` (placas dos estágios, pads de Wins, terraço de armas, dummies) e `Referencias/Inimigos` (vida de cada inimigo). Regra do dono: os Wins dos pads na frente da barreira N+1 são do estágio N. Tabela em `OrbitBattleRules.Stages` ([P] = proposta mantendo a razão da referência, vida ~15-25x a força recomendada).

| Estágio | Força recomendada | Wins (Collect / x3) | Inimigos e vida |
|---|---|---|---|
| 1 | 10 | 1 / 3 | 3 Goblin Brute 668 |
| 2 | 50 | 3 / 9 | [P] 3 Goblin Brute 1.4K + Goblin Shaman 1.6K |
| 3 | 500 | 10 / 30 | 3 Goblin Shaman 4.67K + Hobgoblin (elite) 11.21K |
| 4 | 1.5K | 25 / 75 | 3 Raider 40.13K |
| 5 | 10K | 50 / 150 | 3 Bandit 296.41K (não é mais mini boss) |
| 6 | 50K | 100 / 300 | 2 Bandit 768.29K, Raider 704.27K, Outlaw (elite) 1.08M |
| 7 | 250K | 250 / 750 | [P] 2 Bandit 6.25M, Raider 6M, Outlaw 9.5M |
| 8 | 1.5M | 500 / 1.5K | Barbarian 27.01M + 3 Berserker 29.26M |
| 9 BOSS | 10M | 1K / 3K | Clan Chief 203.45M + 2 Berserker 120.22M + 2 Barbarian 110.97M |
| 10 | 75M | 2.5K / 7.5K | [P] 2 Barbarian 1.6B, 2 Berserker 1.72B, Clan Champion 2.6B (não é mais boss) |
| 11 | 500M | 5K / 15K | [P] 2 Barbarian 7.99B, 2 Berserker 8.65B |
| 12 BOSS | 3B | 10K / 30K | Executioner 74.10B + 3 Lantern Stalker 41.88B |
| 13 | 15B | 25K / 75K | 4 inimigos 281.35B (Skeleton Soldier x2, Hooded Assassin, Skeleton Guard) |
| 14 | 48B | 50K / 150K | Skeleton Soldier 872.16B, Skeleton Guard 944.84B, Lantern Stalker 872.16B, Skeleton Lord 944.84B |
| 15 BOSS | 155B | 100K / 300K | Skeleton King 2.77T + Skeleton Captain 2.00T + 2 Skeleton Soldier 1.84T |
| 16 | 500B | 150K / 450K | [P] 2 Knight 9.4T, Blood Knight 9.4T, Elite Knight 10T |
| 17 | 1.6T | [P] 300K / 900K | [P] Knight 30T, Blood Knight 30T, 2 Elite Knight 32T, Crimson Commander 45T |
| 18 BOSS | [P] 5T | [P] 750K / 2.25M | Archmage 294.23T |

- Bosses a cada 3 estágios a partir do 9 (como na referência): só o boss tem a barra vermelha do topo (`IsBoss`), os outros mantêm a barra em cima da cabeça. Estágios 5 e 10 ganharam 5 spawns (cópia do layout dos estágios 4 e 9).
- Armas = terraço da referência ("+N Strength" por acerto, preço em Wins): Rusty Knife +1 grátis · Karambit +2 / 1 · Twin Dagger +5 / 5 · Heavy Knife +10 / 25 · Small Axe +25 / 100 · Kunai +60 / 250 · Curved Saber +150 / 750 · Flame Orb +400 / 2K · Energy Blade +1K / 5K · Void Orb +3K / 15K · Eclipse Chakram +8K / 50K · Shadow Claw +22K / 250K · Flame Scythe +60K / 1.2M (referência: Skip R$395, ainda não criado).
- Dano na batalha = Força (Power) x aura x (órbitas^0.35 por volley, a cada ~0.52 s). Arma, rebirth e pets NÃO multiplicam o dano de novo (já multiplicam a força treinada) — senão a força recomendada não significaria nada.
- Mantidos: dummies da referência (x1.5 grátis, x3 R2, x5 R5, x8 R9, x11 R14, pagos x25/x50/x100/x250), rebirth = +x1 de força por rebirth, Level do rebirth 10 + 5 x rebirths, curva de Level 75 x 1.2^(L-1).
- Simulação (jogador perfeito, sem pets/boosts/compras): estágio 5 ~9 min, estágio 10 ~31 min, estágio 15 ~1h45, estágio 18 ~3h20 com ~24 rebirths; jogador real ~2-3x isso. Na força recomendada exata o estágio 1 leva ~1:40 (como na referência, 3 brutes de 668 com 10 de força); com 2-3x a força cai para ~30-50 s.
- Backup: `ServerStorage._Backup_2026-11-13_Balance` (BattleRules, BattleServer, Weapons, InventoryClient, WeaponService, spawns antigos dos estágios 5/10).


### Ajustes de progressão World 2 — 2026-11-17
Árvore de upgrades com 46 nós e bônus aditivos moderados até a economia do World 2. Dummies gratuitos seguem x12/R14, x15/R26, x18/R34, x21/R38 (estimado na referência) e x24/R42. Pagos conservam os modelos e os passes do World 1, com x25/x50/x100/x250. Pets dos ovos de Robux recebem o fator contextual WorldRobuxBoost no World 2, incluindo pets já possuídos. Valores da UI usam K/M/B/T/Qa/Qi e seguintes. World 1 e 2 têm prévias do próprio mapa, Worlds futuros exibem somente Coming Soon.
