# Seções 4, 5 e 6 reescritas, com figuras nos apêndices

Texto pronto para colar no relatório (versão "2"). Substitui as Seções 4 (buffet), 5 (cozinha p95) e 6 (apêndice com texto) atuais. A Seção 3 não foi alterada. Os números vêm de `resultados-pcp/README.md` (uma réplica por cenário).

Marcações entre colchetes são pendências do grupo e devem sair antes da entrega.

---

## 4. MODELO DE SIMULAÇÃO NO FLEXSIM

### 4.1 Estrutura

O modelo reproduz o dia 01/09/2026, com 620 refeições. É uma simulação terminante: começa com a cozinha vazia e termina quando a última refeição é montada. Cada item é a porção de um estudante. O Apêndice A mostra o layout.

Há quatro linhas de produção: arroz, feijão, frango e salada. Arroz e feijão passam pela mesma triagem, e por isso a ordem entre eles pode alterar o resultado. O frango passa pela panela e depois pelo forno, e a salada passa pela lavagem e pelo corte. Cada linha tem um estoque final e um operador que leva o alimento até a cuba. As cubas abastecem a montagem da refeição, onde chegam os estudantes.

Catracas e filas de clientes ficam fora do modelo. A chegada dos estudantes é representada por uma única fonte, porque o foco do trabalho é a cozinha.

### 4.2 Parâmetros

Os tempos de processo de cada alimento estão na Tabela 5: 40 min para o arroz, 90 para o feijão, 40 em cada etapa do frango (panela e forno) e 20 para o corte da salada. O setup é de 30 min nas panelas e nos fornos (Tabela 2). A triagem leva 0,5 min por kg de arroz e 0,75 min por kg de feijão. O tamanho de cada lote vem da Tabela 5.

Como verificação, o tempo ocupado de cada equipamento no cenário base fecha com o número de ciclos esperado. A panela de arroz, por exemplo, trabalha 120 min de processo e 90 de setup, ou seja, 3 ciclos de 40 min com 3 setups de 30 min.

### 4.3 Indicadores

Medimos o tempo total de simulação, o tempo ocupado de cada equipamento, a espera do frango cru antes do forno e, em cada cuba, o estoque médio e a fração do tempo com comida. Todos os resultados vêm de uma única réplica.

---

## 5. CENÁRIOS E RESULTADOS

### 5.1 Cenários

Além do modelo base, simulamos quatro mudanças: zerar os setups, colocar o feijão antes do arroz na triagem (com e sem setup) e reduzir em 50% o tempo de processo da panela e do forno do frango. A Tabela 8 resume os resultados, e os painéis de cada cenário estão nos Apêndices B a F.

**Tabela 8 – Resultados dos cenários**

| Cenário | Tempo total (min) | Variação | Forno do frango ocupado (min) | Espera do frango cru (min) | Apêndice |
|---|---|---|---|---|---|
| Base | 524,2 | — | 420 | 98,9 | B |
| Sem setup | 478,8 | −45,4 (−8,7%) | 240 | 56,5 | C |
| Feijão antes do arroz, com setup | 524,4 | +0,2 | 420 | 98,9 | D |
| Feijão antes do arroz, sem setup | 429,3 | −94,9 (−18,1%) | 240 | 56,5 | E |
| Processo do frango −50% | 505,1 | −19,1 (−3,7%) | 300 | 70,7 | F |

Fonte: Elaborado pelos autores (2026). Tempo total contado a partir do início da simulação [A CONFIRMAR: 06:00].

### 5.2 Gargalo

No cenário base (Apêndice B), o forno do frango é o gargalo. Ele fica ocupado 420 dos 524 min, 180 deles em setup, e o frango cru espera em média 98,9 min para entrar nele. A proteína também é o produto com menos estoque na cuba: 13,0 porções, contra 52 a 77 dos outros alimentos.

### 5.3 Efeito de cada cenário

**Sem setup (Apêndice C).** Zerar os setups tira 45,4 min do tempo total (−8,7%). O forno passa a ficar ocupado 240 min e a espera do frango cru cai para 56,5 min. O frango cozido, porém, espera mais no estoque final (137 min contra 39), sinal de que o limite passou para depois do forno.

**Sequenciamento (Apêndices D e E).** Com setup, colocar o feijão antes do arroz não mudou nada (+0,2 min), porque o forno do frango continua definindo o fim. Sem setup, a mesma troca tira mais 49,5 min em relação ao cenário sem setup com a ordem original, e 94,9 min em relação ao base. Nesse caso o ciclo longo do feijão (90 min) passa a limitar, e começar por ele ajuda. Um ponto ficou em aberto: nos dois cenários com a sequência trocada a panela de arroz roda um ciclo a mais (4 em vez de 3), e ainda não sabemos por quê. Até conferir, tratamos os 49,5 min como indicativos [A VERIFICAR].

**Processo do frango −50% (Apêndice F).** Cortar pela metade o tempo da panela e do forno baixa a ocupação do forno de 420 para 300 min, mas o tempo total cai só 19,1 min (−3,7%). No forno, o setup (180 min) já pesa mais que o processo (120 min).

---

## 6. VIABILIDADE E LIMITAÇÕES

Reduzir o setup é a melhoria de maior efeito e a mais acessível. Zerar não é realista, mas pré-aquecer o forno e adiantar a limpeza e a preparação das panelas atacam a mesma perda. Trocar a ordem de arroz e feijão não custa nada, porém só rende depois que o setup foi reduzido. Forno e panelas 50% mais rápidos exigem investimento (cada forno custa cerca de R$ 150 mil) para um ganho de 3,7%, e ficam atrás das outras duas opções.

Cada cenário tem uma única réplica de um dia, sem intervalo de confiança. Rodar 30 réplicas no Experimenter daria esse intervalo. A antecedência com que a produção precisa começar antes da abertura ainda não foi medida; por enquanto, o tempo total de 429 a 524 min serve de referência.

---

## APÊNDICES

Cada apêndice leva a figura, a legenda "Apêndice X – descrição." e a linha "Fonte: Elaborado pelos autores (2026).".

| Apêndice | Figura | Arquivo |
|---|---|---|
| A | Layout e fluxo do modelo no FlexSim | `resultados-pcp/modelo/layout_atual_grupo.png` |
| B | Painéis do cenário base | `resultados-pcp/dashboards/C00_base_versao_inicial.png` |
| C | Painéis do cenário sem setup | `resultados-pcp/dashboards/C03a_sem_setup.png` |
| D | Painéis com feijão antes do arroz, com setup | `resultados-pcp/dashboards/C02_feijao_antes_arroz_com_setup.png` |
| E | Painéis com feijão antes do arroz, sem setup | `resultados-pcp/dashboards/C04_sem_setup_feijao_antes_arroz.png` |
| F | Painéis com o processo do frango −50% | `resultados-pcp/dashboards/C05_proteina_processo_menos50.png` |
