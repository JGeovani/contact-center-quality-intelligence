# Contact Center Quality Intelligence · v1.0.0

[Baixar a versão 1.0.0](https://github.com/JGeovani/contact-center-quality-intelligence/releases/tag/v1.0.0) · [Histórico de versões](CHANGELOG.md)

[![Testes do CCQI](https://github.com/JGeovani/contact-center-quality-intelligence/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/JGeovani/contact-center-quality-intelligence/actions/workflows/ci.yml)

[**Abrir o CCQI**](https://contact-center-quality-intelligence.streamlit.app/) · [Relatório executivo em PDF](docs/CCQI-2026-11.pdf) · [Power BI](powerbi/README.md) · [Demonstração em 3 minutos](docs/demo.md)

**Quais atendimentos revisar primeiro quando a qualidade fica abaixo da meta?** O CCQI permite selecionar atendimentos de telefone, chat e e-mail, conferir o que cada avaliador registrou e acompanhar uma ação corretiva.

Projeto independente de portfólio, sem vínculo com a Concentrix. A operação, as metas e os atendimentos são fictícios. Use apenas dados sintéticos.

## Resumo executivo · novembro de 2026

O QA médio ficou em **87,83%**, 2,17 pontos percentuais abaixo da meta de 90%. Das 360 interações, 260 receberam uma avaliação principal. Das 75 avaliações abaixo da meta, 17 tiveram a nota zerada por falha crítica. As outras 58 pedem uma investigação separada.

| Decisão proposta | Evidência | Como verificar |
|---|---|---|
| Revisar as 17 marcações críticas antes de recomendar treinamento geral | O telefone teve 9 falhas em 118 monitorias. O chat teve 8 em 97. | Confrontar o registro e a regra aplicada em cada caso. |
| Começar a investigação da Equipe B pelas ligações | O telefone concentrou 5 das 7 falhas críticas da equipe. | Comparar atendimentos de motivos semelhantes nas três equipes. |
| Adiar a ampliação da mudança no encerramento | Na simulação, os desvios passaram de 16,03% para 17,83%. O limite era 12%. | Revisar os 7 e-mails com desvio na segunda quinzena e acompanhar outra amostra. |

![Visão geral do CCQI com QA médio, cobertura, evolução diária, canais e resultados por equipe](docs/imagens/visao-geral.jpg)

[Conferir os cinco estudos e as bases de cálculo](docs/estudos.md) · [Consultar os indicadores e a rubrica](docs/metodologia.md)

## Como uma avaliação de 85% virou zero?

No chat **CC-0024**, os avaliadores concordaram em seis dos oito critérios. Ambos identificaram a fala inadequada do agente. Na segunda leitura, o avaliador também marcou uma falha crítica de segurança, embora o registro mostrasse que a validação ocorreu antes da consulta.

A proposta de consenso é manter o desconto de comunicação e corrigir as marcações de segurança e escalonamento. A referência de 85% preserva a nota de produção e permite discutir o erro de interpretação com os avaliadores.

![Calibração do CC-0024 com notas de 85% e 0%, alerta de falha crítica e comparação dos critérios](docs/imagens/calibracao.jpg)

[Revisar as evidências e o feedback proposto](docs/calibracao.md)

## Explorar o projeto

| Para quem quer… | Onde começar |
|---|---|
| Conhecer a rotina de Qualidade | [Percurso pelas seis telas e roteiro de apresentação](docs/demo.md) |
| Reproduzir uma medição | [Amostragem, pontuação, fórmulas e limites da análise](docs/metodologia.md) |
| Analisar os dados no Windows | [Baixar o projeto Power BI](powerbi/CCQI-PowerBI.zip) · [Conferir as 36 verificações DAX](powerbi/README.md#validação) |
| Examinar o código e os dados | [Arquitetura, tabelas e execução local](docs/architecture.md) · [Testes](tests/) |
| Avaliar próximos incrementos | [Melhorias previstas](docs/backlog.md) |

A demonstração pública começa com uma base temporária por sessão. Exporte as alterações antes de recarregar a página. Os estudos de caso, o PDF deste repositório e o Power BI usam a base inicial. As transcrições são simuladas e o consenso depende de revisão humana.

## Executar localmente

Com Python 3.11 ou 3.12, em um ambiente virtual ativo, execute os comandos abaixo na raiz do projeto.

```bash
python -m pip install -r requirements.txt
python -m streamlit run demo.py
```

Para manter edições em SQLite entre sessões, use `app.py` no lugar de `demo.py`. Consulte a [instalação por sistema operacional](docs/architecture.md#executar-localmente).
