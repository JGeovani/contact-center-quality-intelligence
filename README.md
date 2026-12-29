# Contact Center Quality Intelligence (CCQI)

**[Abrir demonstração interativa](https://contact-center-quality-intelligence.streamlit.app/)** · Dados sintéticos · Alterações temporárias por sessão

Como dois avaliadores chegam a **85% e 0%** para o mesmo atendimento? No [caso CC-0024](docs/calibracao.md), ambos identificam uma falha de comunicação. A segunda leitura também aponta uma falha crítica de segurança. O registro do sistema mostra que a validação ocorreu antes da consulta. Essa evidência permite discutir a divergência sem confundir a nota de calibração com a nota da operação.

O CCQI simula a monitoria de atendimentos por telefone, chat e e-mail. Com Python, Streamlit, Pandas e SQLite, é possível selecionar uma amostra, avaliar cada atendimento, comparar leituras e acompanhar planos de ação.

## Resultados da demonstração

| Indicador | Novembro de 2026 · dados sintéticos |
|---|---:|
| Interações | 360 |
| Monitorias principais | 260 |
| Cobertura | 72,22% |
| Segundas leituras | 53 |
| QA médio | 87,83% |
| Aprovação com meta de 90% | 71,15% |
| Falhas críticas | 17 de 260 (6,54%) |

O QA médio ficou 2,17 pontos percentuais abaixo da meta. Uma primeira investigação seria revisar os 17 casos zerados e conferir quais evidências sustentam cada falha crítica. As 53 segundas leituras ficam fora da média.

[Indicadores em CSV](data/demo_kpis.csv) · [Avaliações](data/demo_audits.csv) · [Roteiro de demonstração](docs/demo.md)

**Dados inteiramente sintéticos.** Este é um projeto independente, sem vínculo com a Concentrix. As políticas simuladas, pesos, metas, interações, resultados e nomes de agentes não são dados corporativos. Não utilize informações reais de clientes.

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
| Calibração | Segunda avaliação independente, diferença de notas, divergências por critério, concordância exata e Kappa de Cohen |
| Melhoria contínua | Pareto de não conformidades, hipóteses de causa a validar, planos de ação com responsável, prazo, indicador e status |
| Relatórios | Consolidação de indicadores e exportações CSV de interações, evidências, Pareto, calibrações e ações |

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
  scoring.py           Rubrica, cálculo de QA e concordância
  db.py                SQLite, validações, persistência e consultas
  seed.py              Gerador determinístico de cenários sintéticos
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

Para uma demonstração guiada, abra [o exercício CC-0024](docs/calibracao.md). O novo formulário exige classificação explícita de todos os itens aplicáveis. A segunda leitura simulada pode divergir propositalmente. Os trechos citados nas avaliações geradas vêm do próprio caso. Na tela Calibração, filtre a fila, compare evidências e exporte o CSV de divergências pelo ID do caso.

A base nova é criada em data/ccqi_v02.sqlite. A base antiga permanece separada, sem migração automática. Para consultar a base antiga, aponte CCQI_DB_PATH para o arquivo anterior após fazer uma cópia de segurança. Nesse caso, os registros existentes são usados como estão, sem a nova geração de cenários. Se já tiver definido essa variável, remova-a da sessão antes de executar a demonstração nova.

Os exercícios usam regras fictícias. Os avaliadores de exemplo são simulados e as divergências são geradas por sorteio. O modo de segunda leitura oculta a nota na tela, mas não isola usuários ou permissões. O consenso é discutido manualmente.
