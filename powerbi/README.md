# CCQI no Power BI Desktop

Projeto independente com dados sintéticos de novembro de 2026. O relatório usa a amostra inicial do CCQI. Não recebe alterações feitas em sessões do Streamlit.

## Abrir no Windows

1. Extraia todo o conteúdo de [CCQI-PowerBI.zip](https://github.com/JGeovani/contact-center-quality-intelligence/raw/main/powerbi/CCQI-PowerBI.zip) em uma pasta curta, como `C:\CCQI`. Mantenha `CCQI.pbip`, `CCQI.Report` e `CCQI.SemanticModel` juntos.
2. Abra `CCQI.pbip` em uma versão atual do Power BI Desktop compatível com PBIP e PBIR. Se a versão exigir habilitação, procure os formatos de projeto e de relatório nas funcionalidades de visualização das opções e reinicie o Desktop.
3. Em **Página Inicial**, clique em **Atualizar** para carregar os dados. As consultas M leem uma cópia incorporada. Não há caminho local, fonte externa, credencial ou cache de dados no pacote.
4. Confira os valores abaixo antes de apresentar. Se desejar um arquivo único, use **Salvar como** no Desktop e escolha PBIX.

## Roteiro de demonstração

**Visão executiva.** Comece sem filtros. O QA médio de 87,83% está 2,17 pontos percentuais abaixo da meta simulada de 90%. Há 17 monitorias com falha crítica. Selecione Chat e compare 86,09% em 97 monitorias com a média geral. Confira também o perfil das equipes antes de interpretar a diferença. Limpe os filtros.

**Desvios e calibração.** Compare 44 desvios de encerramento em 260 itens aplicáveis com 12 desvios de escalonamento em 68. Encerramento concentra mais ocorrências, mas a taxa de escalonamento é maior. Verifique as evidências de cada caso antes de propor mudanças.

No filtro **Atendimento**, escolha **CC-0024**. A nota principal de 85% e a segunda nota de 0% correspondem a seis concordâncias em oito critérios. Confira segurança e escalonamento. A regra simulada de falha crítica explica o zero. Os cartões de QA desta página comparam apenas atendimentos que têm as duas leituras. O gráfico de desvios considera os itens da leitura principal no recorte selecionado, inclusive atendimentos sem segunda leitura.

## Conferência da base inicial

| Medida | Referência | Base |
|---|---:|---|
| Interações | 360 | Uma linha por atendimento |
| Monitorias | 260 | Notas principais, inclusive zero |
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

Use `conferencia.dax` na exibição de consulta DAX do Desktop. As 20 medidas estão em `CCQI.SemanticModel/model.bim`. A partir da raiz do repositório, execute `python powerbi/build.py` para regenerar o projeto com os CSVs sintéticos versionados e `python -m pytest tests/test_powerbi.py -q` para testar a referência inicial. O gerador sobrescreve os arquivos de definição e o ZIP. Preserve edições manuais antes de usá-lo.

**Validação.** Os testes verificam a cópia incorporada, as chaves, os controles, a geometria e as referências. Os esquemas da Microsoft validaram os arquivos de definição. A biblioteca Tabular Object Model leu o modelo. Após a atualização no Power BI Desktop, as duas páginas exibiram os dados e as 28 verificações de [validar.dax](validar.dax) retornaram **OK**.

### Como reproduzir a validação

Abra a exibição de consulta DAX, cole o conteúdo de `validar.dax` e clique em **Executar**. A consulta verifica 20 medidas gerais e oito resultados filtrados (Chat, CC-0024 e escalonamento). Ela compara valores antes do arredondamento de exibição, com tolerância absoluta de 0,000001. Uma célula em branco não equivale a zero.

No caso CC-0024, os resultados foram 85% na leitura principal, 0% na segunda leitura, 75% de concordância e duas divergências. Os filtros foram verificados em DAX. A interação manual com cada seletor da interface ainda não foi confirmada. Dois rótulos do gráfico de desvios apareceram abreviados na resolução observada. Os nomes completos estão na tabela ao lado.

[Documentação do projeto de relatório](https://learn.microsoft.com/pt-br/power-bi/developer/projects/projects-report) · [Documentação do modelo semântico](https://learn.microsoft.com/pt-br/power-bi/developer/projects/projects-dataset)
