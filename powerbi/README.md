# CCQI no Power BI Desktop

Projeto independente com dados sintéticos de novembro de 2026. O relatório usa a amostra inicial do CCQI. Não recebe alterações feitas em sessões do Streamlit.

## Revisão visual

O cartão de meta informa a direção da diferença com texto e cor. Na tabela, **Saldo QA** é a nota média menos a meta, em pontos percentuais. A tabela começa pela equipe com menor nota. Em **Desvios e calibração**, o gráfico usa rótulos curtos e a tabela mantém os critérios completos. Os cartões distinguem os 1.888 itens aplicáveis nas monitorias dos 388 itens comparáveis entre avaliadores.

A diferença dos pares subtrai a nota principal da segunda leitura nos mesmos atendimentos. O cálculo usa os valores antes do arredondamento. Na amostra inicial, o saldo é de −14,76 p.p., embora a subtração das médias já arredondadas dê −14,77 p.p. Essa diferença não determina qual avaliador acertou.

## Abrir no Windows

1. Extraia todo o conteúdo de [CCQI-PowerBI.zip](https://github.com/JGeovani/contact-center-quality-intelligence/raw/main/powerbi/CCQI-PowerBI.zip) em uma pasta curta, como `C:\CCQI2`. Mantenha `CCQI.pbip`, `CCQI.Report` e `CCQI.SemanticModel` juntos.
2. Abra `CCQI.pbip` em uma versão atual do Power BI Desktop compatível com PBIP e PBIR. Se a versão exigir habilitação, procure os formatos de projeto e de relatório nas funcionalidades de visualização das opções e reinicie o Desktop.
3. Em **Página Inicial**, clique em **Atualizar** para carregar os dados. As consultas M leem uma cópia incorporada. Não há caminho local, fonte externa, credencial ou cache de dados no pacote.
4. Confira os valores abaixo antes de apresentar. Se desejar um arquivo único, use **Salvar como** no Desktop e escolha PBIX.

O relatório usa a localidade pt-BR e a definição de relatório 3.3.0. Extraia em uma pasta nova para preservar suas edições. Se a sua versão do Desktop não abrir o arquivo, mantenha a [versão anterior testada no Windows](https://github.com/JGeovani/contact-center-quality-intelligence/raw/afc3faf2080e48d5f85e5d4c6175ffed16e05311/powerbi/CCQI-PowerBI.zip).

## Roteiro de demonstração

**Visão executiva.** Comece sem filtros. O QA médio de 87,83% está 2,17 pontos percentuais abaixo da meta simulada de 90%. Há 17 monitorias com falha crítica. Selecione Chat e compare 86,09% em 97 monitorias com a média geral. Confira também o perfil das equipes antes de interpretar a diferença. Limpe os filtros.

**Desvios e calibração.** Compare 44 desvios de encerramento em 260 itens aplicáveis com 12 desvios de escalonamento em 68. Encerramento concentra mais ocorrências, mas a taxa de escalonamento é maior. Verifique as evidências de cada caso antes de propor mudanças.

No filtro **Atendimento**, escolha **CC-0024**. A nota principal de 85% e a segunda nota de 0% correspondem a seis concordâncias em oito critérios. Confira segurança e escalonamento. A regra simulada de falha crítica explica o zero. Os cartões de QA desta página comparam apenas atendimentos que têm as duas leituras. O gráfico de desvios considera os itens da leitura principal no recorte selecionado, inclusive atendimentos sem segunda leitura.

## Conferência da base inicial

| Medida | Referência | Base |
|---|---:|---|
| Interações | 360 | Uma linha por atendimento |
| Monitorias | 260 | Notas principais, inclusive zero |
| QA médio | 87,83% | 260 notas principais |
| Saldo QA | −2,17 p.p. | QA médio menos 90% |
| Diferença dos pares | −14,76 p.p. | 53 pares de notas |
| Cobertura | 72,22% | 260 de 360 |
| Aprovação | 71,15% | 185 de 260 |
| Falhas críticas | 6,54% | 17 de 260 |
| CSAT | 85,56% | 231 de 270 respostas |
| FCR | 63,06% | 227 de 360 |
| SLA | 89,72% | 323 de 360 |
| Tempo médio | 8,76 min | 360 atendimentos |
| Desvios | 211 | Um atendimento admite mais de um desvio |
| QA dos pares | 85,57% | 53 atendimentos com segunda leitura |
| QA da segunda leitura | 70,80% | Os mesmos 53 atendimentos |
| Concordância | 91,24% | 354 de 388 comparações aplicáveis |
| Divergências | 34 | 388 pares de itens |

As medidas usam proporções e preservam notas zero. Sem base aplicável, a taxa fica em branco. A concordância agregada pondera cada par de itens igualmente. Ela pode diferir da média simples das concordâncias por atendimento. A simulação não permite inferir desempenho real nem causalidade.

## Modelo e manutenção

- **Atendimentos** registra a interação e as duas notas em colunas distintas. Os filtros de data, canal, equipe e ID chegam a Itens pelo relacionamento de um para muitos.
- **Itens** possui 2.080 linhas, uma por combinação de monitoria principal e critério. Desvio inclui conformidade parcial. O acordo fica em branco quando alguma leitura é ausente ou não aplicável.
- **Criterios** identifica os oito critérios da rubrica. O filtro de critério atua sobre Itens, sem modificar os indicadores gerais da operação.

Use `conferencia.dax` na exibição de consulta DAX do Desktop. As 24 medidas estão em `CCQI.SemanticModel/model.bim`. A partir da raiz do repositório, execute `python powerbi/build.py` para regenerar o projeto com os CSVs sintéticos versionados e `python -m pytest tests/test_powerbi.py -q` para testar a referência inicial. O gerador sobrescreve os arquivos de definição e o ZIP. Preserve edições manuais antes de usá-lo.

## Validação

As 36 verificações de `validar.dax` retornaram OK no Power BI Desktop. A conferência visual das duas páginas e dos filtros abaixo usou a base sintética inicial.

| Filtro | Resultado observado |
| --- | --- |
| E-mail | 45 monitorias em 67 interações, QA de 93,77% (+3,77 p.p. frente à meta) |
| Chat | 97 monitorias em 132 interações, QA de 86,09% (−3,91 p.p.) |
| CC-0024 | 85% na primeira leitura e 0% na segunda (−85 p.p.). Houve divergência em segurança e escalonamento, com concordância de 6 em 8 itens (75%). |

Para repetir a validação, restaure os filtros entre os cenários.


1. Abra a exibição de consulta DAX e execute [validar.dax](validar.dax) por inteiro. O resultado esperado é de 36 linhas com OK. As oito últimas verificações cobrem as mudanças. Os valores são comparados com tolerância absoluta de 0,000001. Um campo em branco não equivale a zero.
2. Sem filtros, confira **2,17 p.p. abaixo**. Filtre E-mail e confira **3,77 p.p. acima**. Para Chat, confira **3,91 p.p. abaixo**. Limpe a seleção.
3. Em Desvios e calibração, filtre CC-0024. Confira 85% na avaliação principal, 0% na segunda, diferença de −85 p.p., concordância de 75% e duas divergências.
4. Confirme que os oito rótulos aparecem por inteiro e que todas as colunas são legíveis na sua resolução.

[Documentação do projeto de relatório](https://learn.microsoft.com/pt-br/power-bi/developer/projects/projects-report) · [Documentação do modelo semântico](https://learn.microsoft.com/pt-br/power-bi/developer/projects/projects-dataset)
