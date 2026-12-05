# Roteiro do FlexSim: o que montar, mudar e medir

Grupo LE801 – RU-FCA · versão de 04/12/2026

Este roteiro cobre só o que se faz dentro do FlexSim. Ninguém do grupo rodou este modelo ainda, então os nomes de campo podem variar um pouco na versão 27.1. Se um campo não aparecer, procure o equivalente.

## 1. A ideia do modelo

A cozinha recebe uma ordem de serviço (OS) no começo do turno e produz tudo em lotes. Queremos saber **em quanto tempo a última cuba fica pronta** (makespan), **onde os lotes esperam** e **o que acontece quando mudamos setup, número de panelas, capacidade ou potência dos equipamentos**.

**O item que circula é o lote, e não a cuba.** Um lote é um ciclo de cozimento: entra no equipamento, paga um setup, cozinha e sai. Assim cada lote tem um sorteio de tempo e um setup, como na cozinha real. Se o item fosse a cuba, o FlexSim sortearia o tempo de cada cuba separadamente e cobraria um setup por cuba.

Cada equipamento processa um lote por vez (Maximum Content = 1). Os 4 panelões são fixos: A e B fazem arroz, C e D fazem feijão.

Não é fluxo contínuo. Cada réplica é a OS de um turno, começa vazia e não carrega nada do turno anterior.

![layout](img/01_layout_modelo.png)

## 2. Montar o modelo

1. Configure o tempo em **minutos** (Model Units). Salve como `RU_producao.fsm`.
2. Crie e renomeie os objetos da figura: 6 Sources, 6 Queues (`Q_`), 9 Processors, `Q_Manuseio`, `Manuseio` (Processor) e `Sink_Pronto`.
3. Conecte com a tecla A (origem, depois destino). Cada `S_x` vai à sua `Q_x`, a fila vai aos processadores do desenho, e **os 9 processadores vão à `Q_Manuseio`**, depois `Manuseio` e `Sink_Pronto`. Nas filas com duas saídas, Send To Port = *First Available*.
4. Em cada Source, Arrival Style = *Arrival Schedule*, com uma linha: Time = 0, Quantity = nº de lotes, Item Type = 1 a 6.
5. Em cada Processor, digite os valores da figura abaixo.

![parametros](img/03_parametros.png)

6. Run Time = 240 min.

**Teste antes de seguir.** Rode o T0 e olhe um dos panelões: ele deve passar pelos estados de setup e de processamento, nessa ordem. Entram 9 lotes e chegam 9 ao `Sink_Pronto`. O makespan deve ficar perto de 105 a 110 min (setup 10 + feijão 90 + manuseio e fila de operador). É uma conta com os parâmetros, não um resultado.

## 3. Dúvidas sobre o que mudar

**Para mudar o setup, basta mexer no tempo do Processor?** Sim. É o campo **Setup Time** de cada Processor. No T1 você multiplica os valores por 0,5 e por 1,5. Se o seu FlexSim não tiver esse campo, some o setup ao Process Time (o efeito no makespan é o mesmo).

**O setup acontece uma vez ou por lote?** Uma vez **por lote**, antes de cada ciclo. Se um panelão roda 2 lotes em sequência, paga 2 setups e 2 ciclos. Por isso lote e setup andam juntos: quanto menor a capacidade da panela, mais lotes, mais ciclos e mais setups no mesmo equipamento.

**E se a panela tiver capacidade menor?** O número de lotes sobe. Troque o Quantity de `S_Arroz` e `S_Feijao` pela tabela abaixo. O ciclo de cada lote não muda (o feijão leva 90 min seja qual for a quantidade), mas passa a haver mais de um ciclo no mesmo panelão.

![lotes](img/07_lotes_capacidade.png)

**Dá para aumentar o número de panelas?** Dá, como "e se". Adicione `Panelao_E` (arroz) ou `Panelao_F` (feijão), conecte à fila e rode junto com a capacidade pequena (T3 com 4 cubas), que é quando a panela extra faz diferença. Mais panelões terminam lotes ao mesmo tempo, e isso aumenta a fila no manuseio. Por isso observe também a espera na `Q_Manuseio` e teste com 1, 2 e 3 operadores.

**E equipamentos mais potentes?** Dois sentidos. Mais rápido: reduza o Process Time em 30% de um equipamento por vez (T5). Maior: aumente a capacidade e use menos lotes (T3). No T5, o makespan cai até outro equipamento virar o mais lento, e esse é o novo gargalo.

**O que muda com a demanda?** Só o tamanho da OS, isto é, o Quantity dos Sources (T6).

![lotes demanda](img/08_lotes_demanda.png)

## 4. Cenários

Rode cada um com 30 réplicas no Experimenter. Altere um fator por vez, salvo onde indicado.

![cenarios](img/04_experimenter.png)

## 5. O que medir e onde ler

| Medida | Onde ler | O que significa |
|---|---|---|
| **Makespan** | Statistics do `Sink_Pronto`, **Staytime máximo** (todos os lotes nascem em t = 0). Para o P95, exporte as 30 réplicas e use PERCENTIL no Excel | Minutos até o último lote entregue |
| **Espera em cada fila** | Staytime (média e máximo) e Content máximo de cada `Q_x` e da `Q_Manuseio` | Quanto um lote espera antes de entrar no equipamento ou no manuseio |
| **Utilização** | Tempo em Processing (e em setup) de cada Processor ÷ makespan | Quem está ocupado e quem sobra |
| **Operadores** | Utilização do `Manuseio` | Se o manuseio é limitante |

Como ler a espera: fila com espera maior que zero significa que o equipamento seguinte está saturado e é candidato a gargalo. Espera zero em todas as filas significa que o makespan é só a soma do setup, do ciclo e do manuseio do lote mais longo, e nenhum recurso limita. Espera na `Q_Manuseio` indica falta de operador.

O tempo total de um lote se decompõe em espera na fila + setup + ciclo + espera no manuseio + manuseio. Quanto maior a parte que não é ciclo, pior o fluxo.

![makespan](img/06_makespan.png)

A figura ilustra o makespan. No painel (a) ele é o item mais longo (feijão). No (b), hipotético, falta recurso e o feijão roda duas vezes em fila.

Uma melhoria só conta se o intervalo de confiança de 95% do makespan não encosta no do T0 e a queda é de pelo menos 5 min.

No Experimenter, adicione o Staytime máximo do `Sink_Pronto` e a espera média de cada fila como medidas de desempenho. Se o seletor de variáveis não alcançar o campo que você quer mudar (a célula do Arrival Schedule, por exemplo), crie uma Global Variable e aponte o campo para ela.

## 6. Bloco B (opcional, se sobrar tempo)

Liga o modelo à demanda. Copie o modelo e troque `Sink_Pronto` por `Q_Expedicao`, `Servimento` e `Sink_Expedicao`.

- `Servimento`: Process Time = **23,1 min por lote** (5,94 min por cuba × 3,9 cubas por lote, no almoço médio). Time Table ativa só de 240 a 420 min. Run Time = 420 min.
- **Sobra** é o que sobra na `Q_Expedicao` no fim (lotes × 3,9 cubas). **Falta** é o tempo de ociosidade do `Servimento` dentro do serviço.
- B0 (validação): dia médio, esperado sobra perto de 13% e falta zero.
- B1: dia de pico com a OS do dia médio. `Servimento` com 4,2 × 3,9 = 16,4 min por lote.

Sobra e falta aqui dependem de quanto se produziu em relação à demanda, e não de quão eficiente é a cozinha. Não use esses números para comparar os cenários do Bloco A.

## 7. Ordem de trabalho

1. Montar o modelo e conferir o T0 (passos 1 e 2).
2. Rodar T0, T1, T2, T3 e T5. Cobre setup, operadores, capacidade e potência.
3. Se der tempo: T4 e T6, depois o Bloco B.
4. Para cada cenário, anotar makespan (média e P95) e a espera por fila.
