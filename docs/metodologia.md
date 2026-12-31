# Como o CCQI mede a qualidade

A referência é a operação sintética de 1 a 30 de novembro de 2026. A meta de 90% serve para o exercício. O filtro de período usa a data do atendimento. Uma segunda leitura permite comparar avaliadores e fica fora das métricas de produção.

## Seleção e avaliação

Na base inicial há 360 interações, com 260 monitorias e 100 pendências. Em **Monitoria**, a seleção aleatória simples sorteia entre os pendentes filtrados, sem reposição. A opção proporcional calcula a quantidade desejada por canal, considera a parte inteira e distribui as vagas restantes pelas maiores frações. Para repetir a seleção, mantenha a mesma fila, ordem, filtros, método e semente.

Na fila inicial, há 43 pendências de telefone, 35 de chat e 22 de e-mail. Para uma amostra proporcional de 12, a distribuição é de 5, 4 e 3 casos, respectivamente. Uma amostra pequena pode deixar um canal sem representação.

| Critério | Peso | Evidência a procurar |
|---|---:|---|
| Segurança e privacidade | 15 | Identidade validada antes da consulta e proteção dos dados |
| Procedimento e solução | 20 | Solução de acordo com o fluxo e a alçada |
| Compreensão da demanda | 10 | Necessidade do cliente identificada |
| Precisão da informação | 15 | Orientação coerente com a política simulada |
| Comunicação e empatia | 15 | Linguagem respeitosa e escuta ativa |
| Registro e evidências | 10 | Motivo, decisão e encaminhamento documentados |
| Encerramento e próximos passos | 10 | Solução confirmada ou próximos passos informados |
| Escalonamento adequado | 5 | Fila e histórico corretos quando há encaminhamento |

A classificação **Conforme** vale 1, **Parcial** vale 0,5 e **Não conforme** vale 0. Todo desvio exige evidência. Segurança e procedimento são críticos, admitem apenas 0 ou 1 e zeram a nota final quando recebem 0. Somente o escalonamento pode ser N/A, quando a interação dispensa encaminhamento.

**QA bruto** = 100 × soma dos pesos multiplicados pelas classificações ÷ soma dos pesos aplicáveis. O sistema arredonda a nota individual para duas casas. O QA final equivale ao bruto, salvo falha crítica. Se o escalonamento for N/A e apenas o encerramento for parcial, o agente recebe 90 de 95 pontos, ou 94,74%.

## Dicionário de indicadores

As proporções abaixo são multiplicadas por 100. Uma base vazia deixa a taxa indefinida. Os cálculos usam a precisão disponível antes de formatar o resultado.

| Indicador | Cálculo | Referência inicial |
|---|---|---:|
| QA médio | Média das notas finais principais, com zeros | 87,83% |
| Saldo de QA | QA médio menos 90%, em pontos percentuais | −2,17 p.p. |
| Aprovação | Notas finais ≥ 90 ÷ monitorias | 185/260 = 71,15% |
| Falhas críticas | Monitorias com uma ou mais falhas críticas ÷ monitorias | 17/260 = 6,54% |
| Cobertura | Monitorias principais ÷ interações | 260/360 = 72,22% |
| CSAT | Respostas de 4 ou 5 estrelas ÷ respostas válidas | 231/270 = 85,56% |
| FCR | Resoluções no primeiro contato ÷ interações | 227/360 = 63,06% |
| SLA | Atendimentos dentro do prazo ÷ interações | 323/360 = 89,72% |
| TMA (AHT) | Duração total em segundos ÷ interações ÷ 60 | 8,76 min |
| Taxa de desvio | Itens parciais ou não conformes ÷ itens aplicáveis | 211/1.888 = 11,18% |
| Concordância por item | Classificações iguais ÷ itens aplicáveis nas duas leituras | 354/388 = 91,24% |

**Pareto.** O percentual acumulado divide os desvios somados até cada posição pelo total de desvios. Um atendimento pode gerar vários desvios. Encerramento lidera em volume (44/260 aplicáveis). Escalonamento tem uma taxa maior (12/68). A fila de investigação coloca os critérios críticos primeiro e depois ordena por volume dentro de cada grupo.

**Calibração.** Nos 53 pares, a concordância por item dá o mesmo peso a cada item comparável. A média por atendimento dá o mesmo peso a cada par com itens comparáveis. Divergências sobre N/A são contadas separadamente. O Kappa de Cohen por par é (concordância observada − esperada) ÷ (1 − esperada). A concordância esperada soma os produtos das proporções de cada categoria nas duas leituras. A média exclui valores indefinidos. Cada par tem no máximo oito critérios, portanto interprete o Kappa junto com as evidências.

**Consenso.** O responsável decide os critérios divergentes, documenta a justificativa e registra feedback e acompanhamento. A rubrica recalcula a nota de referência sem alterar o QA de produção nem a concordância original.

## Eficácia e limites

O plano usa canal e equipe próprios. A data de implementação inicia a segunda janela. O sistema compara períodos de igual duração e calcula a taxa posterior menos a anterior em pontos percentuais. Se faltar a amostra mínima ou a base não abranger as extremidades das janelas, a comparação fica inconclusiva. Confira também lacunas internas e o perfil dos atendimentos.

No [exercício de encerramento](estudos.md), a ação consta como concluída. A taxa subiu de 21/131 para 23/129. A variação foi de +1,80 p.p. e a taxa final ultrapassou a meta de 12%. Não há grupo de controle para atribuir essa mudança à intervenção.

O [gerador](../ccqi/seed.py) usa o número de desvios para simular satisfação, cumprimento de prazo e resolução. As relações entre essas medidas refletem, em parte, as regras do gerador. A segunda leitura também parte da primeira e altera algumas classificações. A concordância simulada não mede a confiabilidade de avaliadores reais.

[Regras de pontuação](../ccqi/scoring.py) · [Cálculos e amostragem](../ccqi/analytics.py) · [Medição dos planos](../ccqi/improvement.py) · [Indicadores em CSV](../data/demo_kpis.csv)
