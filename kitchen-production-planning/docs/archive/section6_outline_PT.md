# Seção 6 – Simulação no FlexSim: roteiro de escrita

Rascunho de estrutura. Os números vêm de `../resultados-pcp/README.md` e são de **uma réplica por cenário**. Antes de entrar no relatório, rodar 30 réplicas.

## 6.1 Modelo (escopo, 1 parágrafo + Figura)

- Escopo: cardápio de arroz, feijão e frango (o de strogonoff vira cenário extra, se houver tempo). Dia simulado: 01/09/2026, 620 refeições (Tabela 3).
- Simulação terminante: começa vazia, termina quando as 620 refeições são servidas. Cada item é a porção de uma pessoa.
- Figura: layout do modelo (`../resultados-pcp/modelo/layout_atual_grupo.png`). Citar que arroz e feijão compartilham a Triagem.

## 6.2 Parâmetros (Tabela 8)

Uma tabela só com: equipamento, tempo de processo, setup, porções por lote, nº de lotes no dia. Valores do modelo base: arroz 40 min, feijão 90, frango 40 + 40, setup 30 min. Marcar [RU], [MED] ou [PREMISSA] em cada célula.

## 6.3 Verificação do modelo base (3 linhas de texto)

Os minutos ocupados batem com lotes × tempo (arroz 3 × 40, feijão 2 × 90, setup 30 por ciclo). Isso mostra que o modelo faz o que a Tabela 8 diz.

## 6.4 Cenários (Tabela 9) e resultados (Tabela 10)

| Cenário | O que muda | Makespan | Variação |
|---|---|---|---|
| Base | nada | 524,2 min | — |
| Sequência | feijão antes do arroz | 524,4 | +0,2 |
| Proteína −50% | processo da Panela e do Forno do frango | 505,1 | −19,1 (−3,7%) |
| Sem setup | todos os setups = 0 | 478,8 | −45,4 (−8,7%) |
| Sem setup + sequência | as duas mudanças | 429,3 | −94,9 (−18,1%) |

Acrescentar quando rodar: proteína e feijão −30% (C01), setup × 0,5 (C03b).

Também na Tabela 10: ocupação do forno em minutos, espera do frango cru, estoque médio da cuba da proteína.

## 6.5 Gargalo e discussão

- Gargalo da base: forno do frango (420 de 524 min ocupado; frango cru espera 98,9).
- Setup é a maior alavanca (180 min no forno), maior que cortar o processo pela metade.
- Sequência só ajuda sem setup. Explicar pelo caminho crítico.
- Depois de aliviar o forno, o limite vai para a saída do frango e para o consumo (estoque final do frango sobe de 39 para 121–137).
- A proteína é o produto com menos estoque na cuba em todos os cenários.

## 6.6 Viabilidade prática (Tabela 11)

| Melhoria | Ganho simulado | Esforço | Leitura |
|---|---|---|---|
| Reduzir setup (pré-aquecer forno, pré-limpeza, panela reserva) | até −8,7% (sem setup) | baixo a médio | Setup zero não é realista; usar setup × 0,5 |
| Trocar sequência | 0 com setup | nenhum | Só vale junto com redução de setup |
| Forno ou panela mais rápidos (−50% no processo) | −3,7% | alto (cada forno custa cerca de R$ 150 mil) | Retorno baixo perto do ganho de setup |

## 6.7 Limitações

Uma réplica por cenário, sem intervalo de confiança. Tempos de setup e transporte são premissas. Início do dia às 06:00 inferido. O resultado de sequência depende de verificar o ciclo extra de arroz.

## Antes de escrever

1. **Confirmar o ciclo extra de arroz** nos cenários com sequência trocada (arroz roda 4 ciclos em vez de 3).
2. **Confirmar o que o relógio mede** (fim da última refeição servida) e a hora de início do modelo.
3. **Antecedência necessária** (o indicador que vocês listaram): medir a hora em que cada cuba recebe o primeiro lote e usar a maior delas como antecedência antes da abertura. Ainda não está nos dashboards.
4. Rodar 30 réplicas.

## Seções 3, 4 e 5 (para revisar)

- **Seção 2:** a Tabela 4 e o texto 2.1 se contradizem (620 refeições com 17,42 s, e 600 usuários com 18,00 s). Os dados médios do almoço são 623 refeições e 17,33 s. O jantar da Tabela 4 (350 e 18,00 s) não bate com os dados (414 e 15,2 s). Usar 620 e 17,42 s se o dia simulado é 01/09.
- **Seção 3:** na Tabela 5, "Quantidade consumida (kg)" é na verdade produzida. "Quantidade de caixa por lote" deve ser porções por lote. Acrescentar o nº de lotes (620 ÷ porções por lote, arredondado para cima). A Tabela 2 deve listar tempo por produto (40, 90, 40 + 40), não 40 min para panela e forno.
- **Seção 4 (buffet, catraca, M/G/c):** fora do escopo (sem catraca e sem fila de clientes). Remover, ou reduzir a um parágrafo sobre a chegada dos alunos na Montagem da refeição.
- **Seção 5 (Tabela 7):** os p95 e os nomes dos equipamentos não batem com as tabelas do repositório nem com o modelo atual. Substituir por capacidade e gargalo vindos da simulação.
