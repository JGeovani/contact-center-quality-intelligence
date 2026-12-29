# Arquitetura e dicionário de dados

## Componentes

- **Apresentação — Streamlit e Plotly:** navegação, filtros, formulários, gráficos e exportações.
- **Domínio — Python:** rubrica ponderada e falha crítica, amostragem, indicadores e calibração.
- **Repositório — SQLite:** dados sintéticos, avaliação, evidências e planos.
- **Análise — Pandas:** agregações, Pareto e transformação de registros para relatórios.

## Modelo lógico

| Tabela | Campos principais | Relação |
|---|---|---|
| interactions | id, occurred_at, channel, team, agent, reason, duration_seconds, sla_met, fcr, csat, escalation_needed, transcript, record | Uma interação sintética |
| audits | id, interaction_id, kind, evaluator, reviewed_at, rubric_version, raw_score, final_score, critical_failure, applicable_weight, feedback | Um principal e um de calibração por interação |
| ratings | audit_id, criterion, value, evidence | Um resultado por critério da avaliação |
| actions | id, criterion, title, hypothesis, measure, owner, due_date, status, created_at | Dados básicos da ação |
| action_details | action_id, details | JSON com os porquês, evidências, campos complementares do 5W2H, escopo e meta |
| action_reviews | review_id, action_id, saved_at, snapshot | Registro da configuração e dos resultados no momento da verificação, com nota do analista e horário UTC |

IDs sintéticos servem para rastreabilidade. Avaliação e linhas de critérios são gravadas em transação. O esquema aplica chaves estrangeiras, restrições e unicidade. O sistema não mantém versões históricas das alterações dos scorecards.

## Definição de indicadores

| Indicador | Cálculo | Denominador |
|---|---|---|
| QA médio | Média de final_score | Auditorias principais no recorte |
| Aprovação QA | final_score ≥ 90 / total | Auditorias principais |
| Falha crítica | critical_failure=1 / total | Auditorias principais |
| Cobertura | Monitoradas / recebidas | Interações no recorte |
| CSAT | Respostas de 4 ou 5 / respostas válidas | Respostas não nulas |
| SLA | sla_met=1 / total | Interações no recorte |
| FCR | fcr=1 / total | Interações no recorte |
| AHT | Média duration_seconds / 60 | Interações no recorte |
| Não conformidade | valor menor que 1 / aplicáveis | Critérios aplicáveis (não N/A) |
| Concordância | classificações iguais / comparáveis | Itens aplicáveis em ambas as leituras |
| Kappa | (acordo observado − acordo esperado) / (1 − acordo esperado) | Categorias de itens comparáveis |

Todos os percentuais são expressos entre 0 e 100, exceto Kappa. Na ausência de denominador, o indicador é indefinido, não zero. O dashboard usa data da interação, não data da avaliação, para o filtro.

## Dataset

Gerado por semente 42, com canais Telefone, Chat e E-mail, 18 agentes fictícios em 3 equipes e motivos de atendimento simulados. Período de 1 a 30 de novembro de 2026. Os arquivos CSV exportados são tabela de interações, scorecards principais e de calibração, resultados dos critérios e planos de ação. Não possuem gravações, dados pessoais, procedimentos ou documentos reais.

A amostragem proporcional calcula n × proporção do canal e distribui o restante pela maior parte fracionária. A escolha dentro de cada estrato é aleatória sem reposição, segundo uma semente. Uma amostra pequena pode não conter todos os canais; aumentar o tamanho ou estabelecer mínimo por estrato é evolução futura.

O Pareto conta eventos de não conformidade (incluindo parcial): um contato pode aparecer mais de uma vez. A taxa por critério usa os aplicáveis, enquanto o acumulado do Pareto usa a soma dos desvios. Não são causas comprovadas.

## Segurança e privacidade

A aplicação roda localmente ou no Streamlit Community Cloud, sem enviar interações para modelos externos. Dados reais não devem ser utilizados no MVP. Produção exigiria controle de acesso, mascaramento/minimização, base legal, retenção e exclusão, logs de auditoria, governança dos critérios, segurança de integrações e validação das métricas.


## Verificação de eficácia

A inicialização cria as tabelas complementares sem substituir planos antigos. Para medir um plano anterior, complete os dados no formulário de edição. Os campos de investigação aceitam de um a cinco porquês consecutivos. A validação da hipótese é manual.

O sistema compara janelas de igual duração pela data do atendimento. O dia da implementação é o primeiro do segundo período. A contagem inclui somente avaliações principais com critério aplicável. Resultados parciais e não conformes contam como desvios. O filtro do plano prevalece sobre o painel lateral. Os canais e equipes são comparados pelo mesmo filtro em ambos os períodos.

A variação em pontos percentuais é a taxa posterior menos a anterior. A meta é o limite máximo da taxa posterior, antes do arredondamento. Se uma janela não atingir o mínimo, o resultado fica inconclusivo. Se exceder o intervalo da base com amostra suficiente, o período é indicado como incompleto. Não há imputação de dados nem teste de significância. Verifique lacunas internas e mudanças na composição das amostras.

O relatório de planos é recalculado com a base disponível. Cada verificação salva preserva os números daquele momento e a configuração usada. O histórico não é uma trilha imutável de auditoria. Na demonstração pública ele existe apenas durante a sessão.
