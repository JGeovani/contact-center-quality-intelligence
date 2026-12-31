# Cinco decisões de qualidade em um contact center

Novembro de 2026 · Operação fictícia · Meta simulada de QA de 90%

A primeira decisão proposta é revisar as 17 avaliações zeradas. A segunda é investigar os desvios frequentes que persistem nos demais atendimentos. As recomendações são propostas para a simulação. Nenhum ganho operacional foi medido em uma empresa real.

Os estudos usam a base inicial de [interações](../data/demo_interactions.csv), [avaliações](../data/demo_audits.csv) e [critérios](../data/demo_ratings.csv). Em **Estudos de caso** no Streamlit, abra a base de cada análise ou exporte os registros em CSV. Alterações da sessão não modificam estes resultados.

## 1. Por que o QA ficou abaixo da meta?

**Decisão proposta.** Revisar as 17 avaliações zeradas antes de escolher o tema de um treinamento geral.

| Indicador | Resultado |
|---|---:|
| Cobertura de monitoria | 260 de 360 (72,22%) |
| Média antes da penalidade crítica | 92,79% |
| Média final | 87,83% |
| Diferença frente à meta | −2,17 p.p. |
| Monitorias abaixo da meta | 75 de 260 |

A regra de zerar avaliações com falha crítica reduziu a média em **4,96 pontos percentuais**. A média bruta já desconta o peso dos critérios perdidos. A diferença mede o efeito adicional da regra de pontuação. Ela não estima quanto a operação ganharia com treinamento.

Dos 75 atendimentos abaixo de 90%, 58 não tiveram falha crítica. Mesmo que a equipe resolva as falhas críticas, ainda precisará investigar esses 58 casos.

**Próxima verificação.** Na reunião semanal, a Qualidade deve separar erros confirmados de divergências de avaliação. Para os outros 58 casos, deve identificar os critérios recorrentes. No próximo ciclo, apresentar QA final, taxa de falha crítica e cobertura por canal. Cem interações ficaram sem monitoria.

## 2. Qual canal deve receber a primeira revisão?

**Decisão proposta.** Revisar as nove falhas de telefone e as oito de chat. Se houver capacidade para ampliar a amostra em um único canal, começar pelo chat e manter uma amostra de controle nos demais canais.

| Canal | Monitorias | Segurança | Procedimento | Falhas críticas | Taxa |
|---|---:|---:|---:|---:|---:|
| Chat | 97 | 3 | 5 | 8 | 8,25% |
| Telefone | 118 | 3 | 6 | 9 | 7,63% |
| E-mail | 45 | 0 | 0 | 0 | 0,00% |

O telefone concentra mais casos e o chat tem a maior proporção observada. A diferença de 0,62 p.p. é pequena. Uma falha a mais no telefone elevaria a taxa para 8,47%, invertendo a ordem. O e-mail tem a menor amostra, e zero ocorrências observadas não excluem risco.

**Próxima verificação.** Na calibração semanal, iniciar por CC-0069 (chat) e CC-0002 (telefone). Confrontar a decisão com o registro e a regra aplicável. Contar atendimentos únicos ao calcular a taxa, pois uma mesma interação pode falhar em mais de um critério.

## 3. Onde investigar o resultado da Equipe B?

**Decisão proposta.** A supervisão deve começar pelas cinco ligações da Equipe B que receberam zero. Conferir o motivo do contato e a evidência de cada marcação antes de atribuir o resultado ao desempenho dos agentes.

| Canal da Equipe B | Monitorias | QA médio | Falhas críticas | Abaixo de 90% |
|---|---:|---:|---:|---:|
| Telefone | 43 | 82,44% | 5 | 15 |
| Chat | 33 | 86,38% | 2 | 12 |
| E-mail | 12 | 93,53% | 0 | 3 |
| **Total** | **88** | **85,43%** | **7** | **30** |

O QA médio da Equipe B ficou 4,57 p.p. abaixo da meta. O telefone concentra cinco das sete falhas críticas e metade das 30 avaliações abaixo da meta. Nas outras duas equipes, o QA por telefone foi de 87,83% na A e 91,40% na C.

**Próxima verificação.** Na próxima semana, comparar ligações do mesmo motivo entre equipes e examinar também as dez ligações da B abaixo da meta sem falha crítica. Se os registros confirmarem o mesmo erro de procedimento, testar uma orientação específica e medir a reincidência. Diferenças de complexidade e cobertura podem afetar a comparação.

## 4. Como resolver a divergência no CC-0024?

**Decisão proposta.** Recomendar 85% como referência de consenso. Manter o desvio de comunicação e revisar as marcações de segurança e escalonamento com os avaliadores.

| Critério | Principal | Segunda leitura | Evidência |
|---|---|---|---|
| Segurança | Conforme | Não conforme | O sistema registrou a validação antes da consulta. |
| Escalonamento | Conforme | Não conforme | O chamado seguiu para Suporte de contas com histórico anexado. |
| Comunicação | Não conforme | Não conforme | O agente respondeu “Já expliquei, preste atenção.” |

As leituras coincidem em seis dos oito critérios (75%). Na segunda leitura, a nota bruta de 65% caiu para zero pela marcação crítica de segurança. A evidência citada pelo segundo avaliador contradiz essa marcação. O consenso proposto preserva as duas notas originais e a concordância observada.

**Feedback ao agente.** Ao ouvir que o acesso falhou, reconheça a dificuldade e explique o encaminhamento. Uma opção seria “Entendo que você precisa acessar a conta. Vou enviar o histórico ao suporte para que a equipe investigue.”

**Próxima verificação.** Na calibração, registrar a justificativa de cada divergência. Em sete dias, revisar três novos chats para verificar a comunicação. Para avaliar o alinhamento dos avaliadores, fazer nova leitura independente de outros casos de validação e encaminhamento.

## 5. A ação de encerramento deve ser ampliada?

**Decisão proposta.** Adiar a ampliação e revisar os sete e-mails com desvio na segunda quinzena. O exercício simula uma intervenção em 16/11, com meta máxima de 12% de desvios e pelo menos 30 avaliações aplicáveis em cada período geral.

| Canal | 1 a 15/11 | 16 a 30/11 |
|---|---:|---:|
| Telefone | 9/61 (14,75%) | 9/57 (15,79%) |
| Chat | 9/50 (18,00%) | 7/47 (14,89%) |
| E-mail | 3/20 (15,00%) | 7/25 (28,00%) |
| **Total** | **21/131 (16,03%)** | **23/129 (17,83%)** |

A taxa geral subiu **1,80 p.p.** e terminou 5,83 p.p. acima do limite. O e-mail teve quatro desvios adicionais, o chat teve dois a menos e o telefone manteve nove. O e-mail merece investigação, mas nenhuma das duas amostras desse canal alcança o mínimo de 30 definido para o exercício.

**Próxima verificação.** A supervisão deve conferir se os sete e-mails informavam prazo, responsável e próximo passo. Comparar mensagens de motivos semelhantes e testar uma alteração de roteiro em nova amostra. Para decidir por canal, reunir ao menos 30 avaliações aplicáveis por janela naquele canal. A comparação entre quinzenas não permite atribuir a piora à intervenção.
