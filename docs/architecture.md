# Arquitetura e dicionário de dados

## De onde vêm os resultados?

| Ambiente | Fonte e processamento | O que muda ao salvar uma avaliação |
|---|---|---|
| [Demonstração](../demo.py) | Streamlit cria uma base SQLite temporária por sessão. | Atualiza o painel e as exportações da sessão. |
| [Execução local](../app.py) | SQLite persiste no arquivo configurado por `CCQI_DB_PATH`. | Uma nova execução com o mesmo arquivo mantém as edições. |
| [Estudos de caso](../ccqi/studies.py) | Os textos de [estudos.md](estudos.md) acompanham as tabelas montadas a partir dos CSVs versionados. | A base permanece fixa. |
| [Power BI](../powerbi/README.md) | O [gerador do projeto](../powerbi/build.py) incorpora os dados ao modelo. | Atualizar no Desktop recarrega a base incorporada. Não há conexão com o SQLite da sessão. |

Na primeira execução, [seed.py](../ccqi/seed.py) gera as interações, avaliações e planos com a semente 42. O cenário inicial tem 18 agentes fictícios em três equipes. A fila de pendentes e os indicadores usam a data da interação.

## Fluxo de uma avaliação

1. A interface em Streamlit apresenta o diálogo sintético e a regra operacional. Plotly exibe as séries diárias e o Pareto.
2. [scoring.py](../ccqi/scoring.py) calcula a nota. [db.py](../ccqi/db.py) valida o avaliador, as evidências, a aplicabilidade e a existência da leitura principal antes de aceitar uma segunda leitura.
3. [analytics.py](../ccqi/analytics.py) usa pandas para calcular indicadores, amostras e pares comparáveis. A chave da comparação é o atendimento junto com o critério.
4. [consensus.py](../ccqi/consensus.py) confere se as leituras e a última decisão ainda correspondem ao formulário. Em uma transação, arquiva a decisão vigente e grava a nova versão.
5. [improvement.py](../ccqi/improvement.py) acompanha os planos. [executive.py](../ccqi/executive.py) gera o PDF com ReportLab. A interface exporta CSV em UTF-8 com BOM para facilitar a abertura em planilhas.

## Modelo lógico

| Tabela | Campos principais | Relação |
|---|---|---|
| interactions | id, occurred_at, channel, team, agent, reason, duration_seconds, sla_met, fcr, csat, escalation_needed, transcript, record | Uma interação sintética |
| audits | id, interaction_id, kind, evaluator, reviewed_at, rubric_version, raw_score, final_score, critical_failure, applicable_weight, feedback | Um principal e um de calibração por interação |
| ratings | audit_id, criterion, value, evidence | Um resultado por critério da avaliação |
| consensus | id, interaction_id, recorded, facilitator, snapshot, decisions, final, critical, observation, guidance, followup, current | Histórico por atendimento com no máximo uma decisão vigente |
| actions | id, criterion, title, hypothesis, measure, owner, due_date, status, created_at | Dados básicos da ação |
| action_details | action_id, details | JSON com os porquês, evidências, campos complementares do 5W2H, escopo e meta |
| action_reviews | review_id, action_id, saved_at, snapshot | Registro da configuração e dos resultados no momento da verificação, com nota do analista e horário UTC |

IDs sintéticos servem para rastreabilidade. Avaliação e linhas de critérios são gravadas em transação. O esquema aplica chaves estrangeiras, restrições e unicidade. Editar uma leitura substitui suas notas e evidências e arquiva o consenso vigente. Cada consenso guarda uma cópia das duas leituras usadas na decisão. Esse histórico não cobre todas as edições das avaliações.

[Fórmulas, exemplos e metodologia](metodologia.md)

## Segurança e privacidade

O protótipo não oferece autenticação, autorização por função ou trilha imutável. Os nomes de avaliadores e responsáveis são informados na interface. As transcrições de telefone são fictícias. O feedback sugerido usa regras locais. A aplicação roda localmente ou no Streamlit Community Cloud, sem enviar interações para modelos externos. Dados reais não devem ser utilizados no MVP. Produção exigiria controle de acesso, mascaramento/minimização, base legal, retenção e exclusão, logs de auditoria, governança dos critérios, segurança de integrações e validação das métricas.


## Verificação de eficácia

A inicialização cria as tabelas complementares sem substituir planos antigos. Para medir um plano anterior, complete os dados no formulário de edição. Os campos de investigação aceitam de um a cinco porquês consecutivos. A validação da hipótese é manual.

O sistema compara janelas de igual duração pela data do atendimento. O dia da implementação é o primeiro do segundo período. A contagem inclui somente avaliações principais com critério aplicável. Resultados parciais e não conformes contam como desvios. O filtro do plano prevalece sobre o painel lateral. Os canais e equipes são comparados pelo mesmo filtro em ambos os períodos.

A variação em pontos percentuais é a taxa posterior menos a anterior. A meta é o limite máximo da taxa posterior, antes do arredondamento. Se uma janela não atingir o mínimo, o resultado fica inconclusivo. Se exceder o intervalo da base com amostra suficiente, o período é indicado como incompleto. Não há imputação de dados nem teste de significância. Verifique lacunas internas e mudanças na composição das amostras.

O relatório de planos é recalculado com a base disponível. Cada verificação salva preserva os números daquele momento e a configuração usada. O histórico não é uma trilha imutável de auditoria. Na demonstração pública ele existe apenas durante a sessão.

## Executar localmente

Use Python 3.11 ou 3.12 com acesso ao repositório de pacotes Python para a instalação inicial. Não há chave de API nem serviço externo obrigatório.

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

Para reproduzir o isolamento da demonstração pública, use `python -m streamlit run demo.py`. Não use dados de clientes.

## Integração contínua

O [fluxo de qualidade](../.github/workflows/ci.yml) executa a suíte em Python 3.11 e 3.12 no Linux, em ambientes separados. Ele roda em atualizações de `main`, em pull requests e por acionamento manual no [GitHub Actions](https://github.com/JGeovani/contact-center-quality-intelligence/actions/workflows/ci.yml). Uma falha em uma versão não interrompe a outra.

O relatório do pytest identifica cada teste. A suíte compara indicadores com os CSVs, verifica o pacote e as referências do Power BI e percorre links locais, imagens e âncoras Markdown dos arquivos README e de `docs/`. Ela não acessa endereços externos nem executa o Power BI Desktop. O selo no README acompanha a execução de `main`.

## Testar

Na raiz do projeto, com o ambiente virtual ativo, execute os comandos.

```bash
python -m pip install -r requirements-dev.txt
python -m pip check
python -m pytest -v --tb=short
```

Os [testes](../tests/) cobrem cálculos, banco, interface, estudos, exportações e estrutura do Power BI. A execução do DAX no Desktop é uma [validação separada](../powerbi/README.md#validação).

[Voltar ao projeto](../README.md) · [Próximos incrementos](backlog.md)
