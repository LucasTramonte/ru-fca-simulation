# FlexSim – passo a passo (versão 2)

Imagens em `img/`, todas **ilustrativas** (nenhuma é resultado de simulação). Não há script: tudo pelas janelas Properties. Não consegui abrir o FlexSim nem os `.fsm`; os nomes de campo seguem o que o FlexSim costuma ter, e onde houver dúvida há uma alternativa.

## 0. Leia primeiro: o que estamos modelando

**Estamos em fluxo contínuo? Não.** O modelo é de **lotes discretos**:
- A unidade de fluxo é a **cuba de 10 kg** (item discreto), não um fluido. A biblioteca de fluidos do FlexSim serve para tanques e tubulações; aqui o RU opera panelas em ciclos fechados.
- Cada ciclo de cozimento é um bloco: a cuba entra, fica o tempo do ciclo e sai. Não há vazão.
- A simulação é **terminante**: uma réplica = uma ordem de serviço (OS) de um turno, começando vazia, sem aquecimento e sem sobra herdada do turno anterior.
- O único trecho parecido com "contínuo" é o consumo na expedição (Bloco B). Mesmo ali é discreto: uma cuba retirada a cada X minutos.

**Estamos trabalhando com a demanda? Sim, mas de forma limitada.** Os usuários não são simulados. A demanda entra de duas formas:
1. **Tamanho da OS:** quantas cubas o turno precisa produzir (regressão kg = 62,45 + 0,46·n, Equação 5). Dia baixo = 25 cubas (400 refeições), médio = 35 (623), pico = 49 (938).
2. **Ritmo de retirada na expedição**, só no Bloco B.

Por isso o estudo tem **dois blocos**:

| Bloco | Pergunta | Depende da demanda? | Indicadores |
|---|---|---|---|
| **A – Produção** (principal) | Em quanto tempo e com que eficiência a cozinha produz a OS? Onde está o gargalo? | só no tamanho da OS | makespan, utilização, filas, eficiência de fluxo |
| **B – Demanda** (complementar) | Produzir para o dia médio funciona quando a demanda muda? | sim | falta, sobra, espera quente |

**Sobra e falta não são indicadores de eficiência da cozinha.** Elas dependem de o quanto se produziu em relação à demanda do dia, e não de quão bem a cozinha trabalha. Ficam só no Bloco B, descritas como efeito do dimensionamento.

## 1. Definições e premissas (copie para o relatório)

| Termo | Definição neste estudo | Valor | Origem |
|---|---|---|---|
| **Ciclo** | tempo de uma cuba (ou lote) dentro do equipamento | arroz 40, feijão 90, legumes 20–30, frango 40+40 min; triangular ±15% | INFORMADO RU + variação `PREMISSA` |
| **Setup** | tempo para preparar o equipamento antes de **cada ciclo** (limpeza, carga, ajuste). Independe da sequência de receitas | panelão tri (5, 10, 15) min; forno, fogão e bancada tri (3, 5, 8) min | `PREMISSA` (o RU não mediu) |
| **Manuseio** | tempo de levar uma cuba pronta até a expedição, feito por operador | tri (1, 2, 3) min por cuba | `PREMISSA` |
| **Operadores** | quem faz o manuseio | base 2 (testar 1, 2, 3) | `PREMISSA` |
| **OS** | todas as cubas do turno, liberadas juntas em t = 0 | 35 cubas no almoço médio | CALCULADO |

Por que o setup é "por ciclo" e não "por troca de receita": no layout adotado cada equipamento faz um só tipo de item, então não há troca para medir. Definir assim mantém o setup relevante e testável. O valor é chute de ordem de grandeza e por isso é variado em ±50% (cenário T4). **Não afirme conclusões que dependam de um valor exato de setup.**

## 2. Indicadores e como melhorá-los

**Indicadores definitivos (Bloco A):**

| Indicador | Definição | Por que importa |
|---|---|---|
| **Makespan (média e P95)** | minutos de t = 0 até a última cuba entregue à expedição | define a antecedência segura: começar a produção pelo menos P95 do makespan antes de abrir |
| **Tempo de preparo por cuba** | tempo médio de cada cuba, da liberação à entrega | mostra o atraso típico |
| **Utilização por recurso** | tempo em Processing ÷ makespan | acha o gargalo e a folga |
| **Fila (WIP) e espera** | cubas aguardando antes de cada recurso e tempo de espera | fila que cresce indica o gargalo |
| **Eficiência de fluxo** | tempo de processamento ÷ tempo total da cuba | mede quanto do tempo é cozimento e quanto é espera, setup e manuseio |
| **Vazão da OS** | kg da OS ÷ makespan em horas | produtividade em kg/h |
| **Utilização dos operadores** | tempo ocupado ÷ makespan | mostra se o manuseio é gargalo |

**Indicadores do Bloco B:** falta (minutos), sobra (cubas e %), espera quente (tempo que a cuba pronta aguarda na expedição).

**Como melhorar (alavancas testadas):**

| Alavanca | Efeito esperado | Cenário |
|---|---|---|
| Encurtar o item mais longo (feijão) | única forma de baixar o piso do makespan | T8 |
| Reduzir setup | cada ciclo perde menos tempo | T4 |
| Mais operadores | menos fila de manuseio, o que ajuda quando as cubas terminam juntas | T5 |
| Mais panelões ou lote maior | evita 2 ciclos em fila | T2×T3 |
| Mudar a ordem | só ajuda com fila única (avançado) | T1 |

**Regra de decisão:** uma melhoria só conta se o IC de 95% do makespan **não se sobrepõe** ao do T0 e a queda é de **pelo menos 5 min** (`PREMISSA`). Se não houver queda, escreva que o recurso não é gargalo.

## 3. Montar o modelo do Bloco A

![layout](img/01_layout_modelo.png)

O layout acima é o do Bloco A. Neste bloco **não há `Servimento`**: depois dos processadores entram `Q_Manuseio`, `Manuseio` e `Sink_Pronto`.

1. **Configuração:** Model Units com tempo em **minutos**. Salve como `RU_producao.fsm` (e versões `_v1`, `_v2`).
2. **Objetos (renomeie):**
   - 6 Sources: `S_Arroz`, `S_Feijao`, `S_Forno_Leg`, `S_Forno_Ass`, `S_Fogao`, `S_Salada`.
   - 6 Queues `Q_` (uma por Source).
   - 9 Processors: `Panelao_A..D`, `Forno_1`, `Forno_2`, `Fogao_1`, `Fogao_2`, `Bancada_fria`.
   - 1 Queue `Q_Manuseio`, 1 Processor `Manuseio`, 1 Sink `Sink_Pronto`.
3. **Conexões** (tecla A com o mouse sobre o objeto de origem, clique no destino): `S_x → Q_x → processadores` conforme a figura; **todos os 9 processadores → `Q_Manuseio` → `Manuseio` → `Sink_Pronto`**. Em Queues com duas saídas, Send To Port = *First Available*.
4. **Sources:** Arrival Style = *Arrival Schedule*; uma linha com Time = 0, Quantity = N, Item Type = 1..6.

| Source | Cubas | Representa |
|---|---|---|
| S_Arroz | 12 | 10 de arroz + 2 de guarnição cremosa `PREMISSA` |
| S_Feijao | 7 | feijão |
| S_Forno_Leg | 3 | legumes e guarnição `PREMISSA` |
| S_Forno_Ass | 1 | assado |
| S_Fogao | 10 | misturas e uma guarnição |
| S_Salada | 2 | saladas |

5. **Processadores:** parâmetros da Figura 3.

![parametros](img/03_parametros.png)

   - **Process Time** = distribuição triangular (min, moda, max) em minutos.
   - **Maximum Content** = cubas por ciclo (8 é provisório).
   - **Setup Time** = triangular da tabela. Confira se o seu FlexSim aplica o setup uma vez por cuba ou por ciclo. Com as cubas entrando juntas ele roda em paralelo e o efeito é um setup por ciclo. Se não achar o campo, some o setup ao tempo de ciclo.
6. **Manuseio (operadores):** `Manuseio` = Processor com **Process Time = triangular (1, 2, 3)** e **Maximum Content = número de operadores** (1, 2 ou 3). Isso representa operadores levando cubas ao mesmo tempo, sem precisar criar objetos Operator. A utilização dele é a utilização dos operadores. Se o grupo preferir Operators + Dispatcher, funciona também.
7. **Run Time = 240 min.**

**Checkpoint A:**
- Entram 35 itens e chegam 35 ao `Sink_Pronto`.
- O makespan do T0 deve ficar na casa de **100 a 110 min** (feijão 90 + setup 10 + manuseio e fila de operador). É uma expectativa pela soma dos parâmetros, não um resultado. Se vier bem menor ou maior, revise o setup e o `Maximum Content`.

![makespan](img/06_makespan.png)

## 4. Como medir

| Medida | Onde ler |
|---|---|
| **Makespan** | aba Statistics do `Sink_Pronto`: **Staytime máximo** (todas as cubas nascem em t = 0, então o tempo da última cuba é o makespan) |
| **Tempo de preparo por cuba** | Staytime **médio** do `Sink_Pronto` |
| **Utilização** | tempo em Processing de cada processador (States/Statistics) ÷ makespan; faça a divisão no Excel |
| **Fila e espera** | Content (médio e máximo) e Staytime de cada `Q_x` |
| **Eficiência de fluxo** | média do ciclo (parâmetros) ÷ Staytime médio do sink |
| **Utilização dos operadores** | utilização do `Manuseio` |
| **Vazão da OS** | 350 kg ÷ (makespan ÷ 60) |

Experimenter: adicione o Staytime máximo do `Sink_Pronto` como medida de desempenho. Rode 30 réplicas por cenário. O **P95** vem de exportar os 30 valores para o Excel e usar PERCENTIL. Se o seletor de variáveis não alcançar o campo (por exemplo, a célula do Arrival Schedule), crie uma Global Variable e aponte o campo para ela.

## 5. Cenários do Bloco A e como interpretar

![cenarios](img/04_experimenter.png)

| Cenário | Como configurar | Como ler |
|---|---|---|
| **T0 – Base** | 35 cubas, 2 operadores, setup base | referência. Se o P95 for muito maior que a média, há muita variabilidade |
| **T1 – Sequência** (avançado) | uma fila única para os 4 panelões, com feijão primeiro × cardápio. Exige tempo de ciclo por tipo de item (expressão curta no campo); se não for fazer, **remova o T1** | só muda o makespan se houver fila |
| **T2×T3 – Panelões e lote** | 3 ou 4 panelões × `Maximum Content` 4, 8, 12 | se o makespan não muda, o panelão não é gargalo; sobe quando surge um 2º ciclo |
| **T4 – Setup** | setup × 0,5, × 1 e × 1,5 | se o makespan quase não muda, a premissa não pesa e dá para dizer que o resultado é robusto |
| **T5 – Operadores** | `Manuseio` com 1, 2 e 3 | se o makespan cai de 1 para 2 e para de cair em 3, 2 operadores bastam |
| **T6 – Fornos** | 1 ou 2 | o forno tem folga; deve ficar igual |
| **T7 – Demanda** | OS de 25, 35 e 49 cubas | mostra como o makespan e a utilização crescem com a demanda e quando a cozinha passa a ser limitada |
| **T8 – Feijão −30%** (hipotético) | ciclo do feijão 90 → 63 min | o makespan cai e o **novo gargalo** aparece (frango, 80 min). Não há dado do RU sobre viabilidade (demolhar, pré-cozer): trate como "se fosse possível" |

Leitura geral: se T2, T4 e T6 não mexem no makespan, ele é determinado pelo item mais longo, não pela capacidade. A melhoria real vem de encurtar o feijão (T8) ou de reduzir manuseio (T5).

## 6. Bloco B – ligar à demanda (só depois do A)

Copie o modelo do A e troque `Sink_Pronto` por: `Q_Expedicao → Servimento → Sink_Expedicao`.

**Premissas do B (escreva no relatório):**
- Usuários não são simulados: a expedição retira **uma cuba a cada X minutos, constante** durante o serviço.
- X = (consumo do turno em cubas) ÷ (janela). Almoço médio: 349 kg × (1 − 13,1%) = 30,3 cubas em 180 min → **5,94 min/cuba**. Jantar: 286 kg × (1 − 19,2%) = 23,1 cubas em 105 min → **4,55 min**. Pico (938): 429 kg = 42,9 cubas → **4,2 min**.
- A demanda de cada réplica é fixa, sem variar dentro do turno.
- Time Table do `Servimento`: ativo de 240 a 420 min (almoço) ou 240 a 345 (jantar). Run Time = 420 (ou 345).
- O limite de saída da Estação 2 (440 usuários/h, uma cuba a cada 2,8 min) não é atingido nesses ritmos; fica nas Equações (7) a (9).

**Cenários:**

| Cenário | Como configurar | Como ler |
|---|---|---|
| **B0 (validação)** | dia médio, OS liberada em t = 0 e abertura em t = 240 | esperado: sobra de 4 a 5 cubas (cerca de 13%) e falta zero. Se não bater, revise os parâmetros |
| **B1 – Pico com OS do dia médio** | retirada a 4,2 min/cuba, OS de 35 cubas | mostra a **falta** que o dimensionamento pelo dia médio causa em dia forte |
| **B2 – 2 remessas** | 60% das cubas em t = início e 40% depois de 30, 60 ou 90 min | veja falta, sobra e espera quente; mostra se produzir em etapas funciona se a 2ª não atrasa |

**Indicadores do B:** falta = % de Idle do `Servimento` dentro do serviço (se a Time Table registrar o fora-do-horário como outro estado, o Idle já vale só o serviço); sobra = Content final da `Q_Expedicao` (cubas × 10 kg); espera quente = Staytime da `Q_Expedicao`.

![ler sobra e falta](img/05_ler_sobra_falta.png)

**Interpretação (cuidado):** sobra e falta aqui são consequência de **quanto se produziu em relação à demanda**, não da eficiência da cozinha. Use-as só para mostrar o efeito do piso fixo de produção (H1), e não para comparar cenários do Bloco A.

## 7. O que levar ao relatório

- **Tabela 9 (nova):** por cenário do Bloco A, média e P95 do makespan, utilização do recurso mais carregado e vazão (kg/h).
- **Figura 9:** makespan por cenário (barras com IC).
- **Figura 10:** utilização por recurso no T0.
- **Bloco B, no máximo uma figura:** o conteúdo da `Q_Expedicao` no tempo para B0 e B1.
- Os marcadores `[FLEXSIM: …]` do relatório são substituídos por esses números. Depois que você tiver os resultados, eu atualizo as Seções 8, 10 e 11.

## 8. Pontos de atenção

- **Tabela 3 não fecha com a Tabela 5** (cerca de 407 kg contra 349 kg para 623 refeições). Use 349 kg (regressão) no FlexSim e corrija a Tabela 3 antes de entregar.
- **A divisão entre equipamentos é premissa.** A classificação por nome do prato dá só 4% da massa no forno, mas o RU diz que ele também faz guarnições e legumes.
- **Dados que ainda faltam:** kg por lote do panelão, capacidade e tempo dos fogões e da bancada fria, tempo de polenta e guarnições cozidas. Use valores provisórios e marque `PREMISSA`.
- **Resultado provável:** com os valores atuais, o makespan deve ser dominado pelo feijão e a capacidade instalada deve sobrar. Isso é uma hipótese até as réplicas rodarem.
- **Mínimo para hoje:** montar o Bloco A (passos 3 e 4), rodar T0, T4, T5, T7 e T8, e o B0/B1 se der tempo. T1 e T2×T3 viram trabalho futuro.
