# Contact Center Quality Intelligence (CCQI)

[**Abrir demonstração interativa**](https://contact-center-quality-intelligence.streamlit.app/) · [Power BI](powerbi/README.md) · [Relatório executivo em PDF](docs/CCQI-2026-11.pdf) · [Explorar o caso CC-0024](docs/calibracao.md) · [Executar localmente](#executar-localmente)

O CCQI simula a rotina de um analista de qualidade em atendimentos por telefone, chat e e-mail. O analista seleciona uma amostra, compara avaliações com as evidências do atendimento e registra ações de melhoria.

Projeto independente, sem vínculo com a Concentrix. **Todos os dados, procedimentos e metas são fictícios.** Use apenas informações simuladas. As alterações na demonstração pública ficam na sessão do visitante.

## [Cinco decisões de qualidade](docs/estudos.md)

Por onde começar quando o QA fica abaixo da meta? Os estudos investigam as penalidades críticas, comparam canais, examinam a Equipe B, discutem o consenso do CC-0024 e avaliam uma ação de encerramento. Em **Estudos de caso** na demonstração, escolha uma decisão e exporte os registros usados na análise. A base de novembro de 2026 permanece fixa para facilitar a reprodução.

## Visão geral

Em novembro de 2026, **260 das 360 interações** receberam uma avaliação principal. A nota média de qualidade (QA) foi **87,83%**, 2,17 pontos percentuais abaixo da meta de 90%. As 53 segundas leituras servem para calibração e ficam fora dessa média.

![Painel de novembro com QA, monitorias, cobertura, falhas críticas, aprovação, satisfação, SLA e resolução no primeiro contato](docs/imagens/visao-geral.jpg)

Das 260 avaliações, 185 atingiram a meta e 17 receberam zero por falha crítica. Uma primeira ação seria revisar as evidências desses 17 casos antes de recomendar treinamento.

## Painel complementar no Power BI

[Baixar o projeto para Windows](https://github.com/JGeovani/contact-center-quality-intelligence/raw/main/powerbi/CCQI-PowerBI.zip) · [Ver instruções e resultados de referência](powerbi/README.md)

O projeto PBIP contém 24 medidas DAX e duas páginas. **Visão executiva** acompanha as 260 monitorias. **Desvios e calibração** compara as duas notas dos mesmos 53 atendimentos com segunda leitura e permite investigar o caso CC-0024. Os dados sintéticos estão incorporados. Extraia a pasta inteira, abra `CCQI.pbip` e clique em **Atualizar**. As 36 verificações da [consulta DAX](powerbi/validar.dax) retornaram OK no Desktop. Os filtros de E-mail, Chat e CC-0024 também foram conferidos. Veja os resultados no [roteiro de validação](powerbi/README.md#validação).

Na base inicial, as duas leituras coincidem em 354 dos 388 itens comparáveis (91,24%). No Streamlit, **Concordância por item** usa essa mesma conta. **Média por atendimento** calcula a média dos percentuais dos pares, com peso igual para cada atendimento. O Power BI usa uma base fixa e não acompanha alterações da sessão do Streamlit.

## Calibração · Como o mesmo atendimento recebeu 85% e 0%?

Na demonstração, abra **Calibração**, selecione **Com segunda leitura** e procure **CC-0024**. Os dois avaliadores concordaram em seis dos oito critérios. Ambos descontaram 15 pontos pela resposta “Já expliquei, preste atenção”.

![Chat CC-0024 com nota principal de 85%, segunda leitura de 0% e concordância de 75%](docs/imagens/calibracao.jpg)

| Critério em discussão | Evidência do atendimento | Decisão sugerida |
|---|---|---|
| Segurança e privacidade | O sistema registrou a validação da identidade antes da consulta. | Retirar a falha crítica da segunda leitura. |
| Escalonamento | O chamado seguiu para Suporte de contas com o histórico anexado. | Manter o encaminhamento como conforme. |

A segunda leitura somou 65 pontos brutos. A marcação de falha crítica em segurança zerou a nota final. **A recomendação é manter 85%** e orientar o agente sobre como responder ao cliente. A decisão de consenso cabe aos avaliadores.

[Consultar o diálogo e o registro do caso no CSV](data/demo_interactions.csv) · [Ver a proposta de feedback e acompanhamento](docs/calibracao.md)

## Monitoria · Como selecionar os casos?

Entre os 100 atendimentos pendentes, a amostra abaixo seleciona 12 sem reposição. O método distribui os casos proporcionalmente por canal. Para reproduzir a seleção, mantenha os filtros iniciais e use a semente 42.

![Fila com 100 pendências e parte da amostra de 12 casos de telefone, chat e e-mail](docs/imagens/monitoria.jpg)

## Melhoria contínua · O que investigar primeiro?

O critério de encerramento e próximos passos concentrou **44 dos 211 desvios**. Já o escalonamento apresentou a maior taxa de desvio, **12 em 68 casos aplicáveis (17,6%)**. Um atendimento pode ter mais de um desvio.

![Pareto em tabela com a quantidade de casos aplicáveis, desvios, taxa e percentual acumulado de oito critérios](docs/imagens/pareto.jpg)

Para reduzir o volume de desvios, a primeira hipótese a testar é se os agentes deixam de informar os próximos passos. Revise os 44 registros, classifique as omissões e compare a taxa de encerramento inadequado em uma nova amostra com composição semelhante por canal. A referência inicial é 44 em 260 (16,9%).

### Exercício de eficácia · 5 Porquês e 5W2H

Em **Melhoria contínua**, abra **Investigar critério**. A fila sugere primeiro os desvios que zeram a nota, por frequência dentro de cada grupo. Na base inicial, Procedimento e solução tem 11 desvios e Segurança e privacidade tem 6. Já o Pareto ordena todos os desvios pelo volume e começa por Encerramento e próximos passos, com 44. Uma interação pode ter vários desvios.

Abra as evidências e escolha um atendimento. No novo plano, confira o critério sugerido, o canal e a equipe. Os filtros laterais afetam a investigação e o Pareto. Cada plano mantém seu próprio recorte. Registre os porquês enquanto houver evidências. Para validar ou refutar a hipótese, descreva o teste e o resultado. O aplicativo exige o registro, e a avaliação da evidência cabe ao responsável.

Para testar a medição, escolha **Exemplo guiado · Encerramento** em **Criar ou editar**. Revise as hipóteses, confira o plano e clique em **Registrar ação**. A simulação considera 16 de novembro como data de implementação. A meta ilustrativa é ficar em até 12% de desvios, com pelo menos 30 avaliações aplicáveis em cada período.

| Período | Desvios | Avaliações aplicáveis | Taxa |
|---|---:|---:|---:|
| 1 a 15 de novembro | 21 | 131 | 16,03% |
| 16 a 30 de novembro | 23 | 129 | 17,83% |

No acompanhamento, confira o responsável, o prazo e a situação do plano. A data de referência, inicialmente a data do servidor, permite simular prazos com a situação atual das ações. O cálculo de atraso exclui ações concluídas. O quadro não reconstrói o histórico de cada data.

A ação simulada foi concluída, mas **a meta não foi atingida**. A taxa subiu 1,80 ponto percentual. Antes de rever o roteiro, compare o perfil dos atendimentos e confira as evidências dos 23 desvios. A intervenção é hipotética e a comparação não demonstra causalidade.

A variação descreve a direção da taxa de desvios. A meta depende da taxa final. Se faltar amostra ou se a base não cobrir as datas extremas das duas janelas, a direção é classificada como inconclusiva. O histórico registra a distribuição das avaliações aplicáveis por canal, a interpretação e o próximo passo. Em **Relatórios**, use **Exportar histórico de verificações**.

Registre sua interpretação em **Registrar verificação**. Em **Relatórios**, exporte o histórico antes de encerrar a sessão. Os resultados acima correspondem à base inicial sem alterações.

## Relatórios · Como conferir os resultados?

Em **Relatórios**, selecione **Baixar relatório executivo (PDF)**. A primeira página compara o QA dos canais com a meta e indica prioridades de investigação. A segunda detalha os desvios por critério e os planos de ação. O documento ganha páginas adicionais quando há mais de dois planos.

O período, os canais e as equipes selecionados delimitam os indicadores e o Pareto. A seção global inclui todos os planos, inclusive os de outras equipes. Cada plano usa suas próprias janelas de medição. Confira os responsáveis e os textos cadastrados antes de compartilhar o arquivo.

[Ver o relatório inicial de novembro de 2026](docs/CCQI-2026-11.pdf)

O QA médio considera 260 monitorias. A satisfação (CSAT) considera as 270 respostas válidas à pesquisa. A cobertura usa as 360 interações. Os cartões da visão geral e o consolidado exibem duas casas decimais. Use **Restaurar filtros** para voltar à seleção completa.

![Consolidado gerencial com os valores e as bases de cálculo dos indicadores](docs/imagens/relatorios.jpg)

[Indicadores](data/demo_kpis.csv) · [Avaliações](data/demo_audits.csv) · [Evidências por critério](data/demo_ratings.csv) · [Planos de ação](data/demo_actions.csv) · [Roteiro de demonstração](docs/demo.md)

## Demonstração por sessão

Para testar a versão pública em sua máquina, siga a instalação abaixo e execute `python -m streamlit run demo.py`. Cada sessão usa um diretório temporário próprio e começa com os mesmos dados sintéticos. As alterações ficam disponíveis durante a sessão. Exporte os relatórios antes de recarregar a página. Use apenas informações fictícias.

## Executar localmente

Requisitos: Python 3.11 ou 3.12 e acesso ao repositório de pacotes Python para a instalação inicial. Não há chave de API nem serviço externo obrigatório.

Clone o projeto e entre no diretório.

```bash
git clone https://github.com/JGeovani/contact-center-quality-intelligence.git
cd contact-center-quality-intelligence
```

### Windows (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

### macOS e Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Abra o endereço informado no terminal (normalmente http://localhost:8501). No primeiro acesso, o sistema gera a base SQLite automaticamente em `data/ccqi_v02.sqlite` com 360 interações fictícias de novembro de 2026. Avaliações, evidências e planos de ação persistem localmente entre sessões. Se quiser iniciar uma nova base, defina `CCQI_DB_PATH` apontando para um arquivo SQLite ainda inexistente. Os arquivos CSV de demonstração em `data/` são independentes da base editável e podem ser utilizados no Excel ou Power BI.

## Funcionalidades

| Área | Entrega |
|---|---|
| Visão geral | QA médio, aprovação, cobertura, falhas críticas, CSAT, SLA e FCR; evolução diária, comparação por canal/equipe; filtros por data, canal e equipe |
| Monitoria | Fila de pendentes, amostra aleatória simples ou proporcional por canal com semente, registros sintéticos, scorecards com pesos, evidências obrigatórias para desvios e rascunho de feedback baseado em regras |
| Calibração | Segunda avaliação independente, diferença de notas, divergências por critério, concordância exata, Kappa de Cohen, consenso justificado, feedback e histórico em CSV |
| Melhoria contínua | Pareto, 5 Porquês, plano 5W2H, comparação antes e depois e histórico de verificações |
| Estudos de caso | Cinco decisões gerenciais com evidências da base sintética inicial e exportação por estudo |
| Relatórios | PDF executivo, consolidação de indicadores e exportações CSV de interações, evidências, Pareto, calibrações e ações |

## Rubrica e regras de cálculo

| Critério | Peso | Crítico |
|---|---:|---|
| Segurança e privacidade | 15% | Sim |
| Procedimento e solução | 20% | Sim |
| Compreensão da demanda | 10% | Não |
| Precisão da informação | 15% | Não |
| Comunicação e empatia | 15% | Não |
| Registro e evidências | 10% | Não |
| Encerramento e próximos passos | 10% | Não |
| Escalonamento adequado | 5% | Não |

Conforme = 1; parcial = 0,5; não conforme = 0; N/A = excluído do denominador. Critérios críticos são binários; N/A é admitido apenas para escalonamento quando não exigido. QA bruto = soma de (peso × resultado) / soma dos pesos aplicáveis × 100. QA final = 0 se algum critério crítico falhar, senão QA bruto. Meta simulada = 90%.

Exemplo: escalonamento N/A, registro não conforme, demais critérios conformes. Peso aplicável 95; pontos obtidos 85; QA bruto e final = 89,47%. Se segurança falhar, QA final será zero, mesmo que o QA bruto permaneça alto.

A avaliação de calibração não entra no QA médio, evitando dupla contagem. Concordância e Kappa de Cohen (não ponderado) comparam categorias de critérios aplicáveis nas duas avaliações. Se não houver variabilidade suficiente, Kappa é indefinido; divergências de N/A são relatadas separadamente. Não se trata de concordância estatística consolidada de uma equipe real.

## Arquitetura

```text
app.py                 Streamlit, páginas, visualizações e interações
ccqi/
  improvement.py       Validação dos planos, comparação de períodos e histórico
  plan_ui.py           Investigação, edição, acompanhamento e relatórios
  scoring.py           Rubrica, cálculo de QA e concordância
  db.py                SQLite, validações, persistência e consultas
  seed.py              Gerador determinístico de cenários sintéticos
  executive.py         Geração do relatório executivo em PDF
  analytics.py         Indicadores, Pareto, amostragem e calibrações
tests/
  test_core.py         Testes de lógica e armazenamento
  test_demo.py         Reprodução dos indicadores e do caso CC-0024
  test_ui.py           Testes de navegação e fluxos de gravação
data/                  CSVs sintéticos; SQLite criado na primeira execução
docs/                  Arquitetura, dicionário de dados e roteiro de demonstração
```

## Testes

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Os testes usam bancos SQLite temporários para não modificar a demonstração. O ambiente de desenvolvimento utilizado foi Python 3.12, Streamlit 1.69, Pandas 2.2.3 e Plotly 7.3.

## Limitações e próximos incrementos

- O MVP possui uma avaliação principal e uma segunda leitura por interação. Editar uma avaliação substitui o registro anterior; não há trilha de auditoria imutável.
- O conteúdo de telefone é uma transcrição fictícia, não uma gravação. A interface não transcreve áudio.
- O Pareto indica prioridades de investigação, não causa-raiz comprovada. A validação é manual.
- Regras, scorecards e dados são sintéticos e simplificados. O sistema não avalia automaticamente atendimentos com IA nem utiliza LLM. Sugestões futuras devem manter revisão humana, validação e controles de privacidade.
- Sem autenticação, permissões, CI/CD, integração com CRM/CCaaS, sincronização multiusuário ou infraestrutura de produção.
- A amostra ativa fica na sessão; o CSV permite exportá-la. Não é persistida como campanha de auditoria no banco.
- O conjunto CSV é pequeno e não representativo de desempenho real. A solução não é um produto pronto para implantação corporativa.

Veja [o roteiro de demonstração](docs/demo.md), [o dicionário de dados e arquitetura](docs/architecture.md) e o [backlog recomendado](docs/backlog.md).

## Versão 0.2 • Calibração com evidências

Para uma demonstração guiada, abra [o exercício CC-0024](docs/calibracao.md). O novo formulário exige classificação explícita de todos os itens aplicáveis. A segunda leitura simulada pode divergir propositalmente. Os trechos citados nas avaliações geradas vêm do próprio caso. Em **Calibração**, procure CC-0024, confira o registro operacional e decida cada divergência. O formulário exige responsável, justificativa por critério, observação, orientação e acompanhamento. A nota de consenso reutiliza a rubrica e não altera as leituras, o QA da operação ou a concordância.

**Histórico de decisões** preserva as versões anteriores. Salvar novamente qualquer leitura arquiva o consenso vigente, mesmo que a nota permaneça igual. A exportação CSV por atendimento inclui uma linha por critério divergente de cada versão, com as evidências das leituras da época. Na demonstração pública, exporte antes de encerrar a sessão. O responsável é informado pelo usuário, sem autenticação ou aprovação eletrônica.

A base nova é criada em data/ccqi_v02.sqlite. A base antiga permanece separada, sem migração automática. Para consultar a base antiga, aponte CCQI_DB_PATH para o arquivo anterior após fazer uma cópia de segurança. Nesse caso, os registros existentes são usados como estão, sem a nova geração de cenários. Se já tiver definido essa variável, remova-a da sessão antes de executar a demonstração nova.

Os exercícios usam regras fictícias. Os avaliadores de exemplo são simulados e as divergências são geradas por sorteio. O modo de segunda leitura oculta a nota na tela, mas não isola usuários ou permissões. O consenso é discutido manualmente.
