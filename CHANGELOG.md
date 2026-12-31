# Histórico de versões

## 1.0.0 · 31 de dezembro de 2026

Primeira versão estável para demonstração e estudo. O CCQI usa uma operação fictícia com 360 atendimentos, 260 monitorias e 53 pares de avaliações. O projeto é independente e não tem vínculo com a Concentrix.

### O que está incluído

- Painel de qualidade com meta, cobertura e resultados por equipe e canal.
- Amostragem sem reposição, avaliação por oito critérios e registro de evidências.
- Calibração com segunda leitura, divergências e histórico de consenso.
- Investigação com 5 Porquês, plano 5W2H e comparação de períodos.
- Relatório executivo em PDF, exportações CSV e cinco estudos de caso.
- Projeto Power BI com duas páginas, 24 medidas e consulta com 36 verificações DAX.
- Testes automatizados em Python 3.11 e 3.12.

### Como começar

Extraia o pacote CCQI-v1.0.0.zip e siga o README. Para uma visita rápida, abra o PDF executivo ou siga o roteiro em docs/demo.md. Para o Power BI Desktop, extraia o ZIP específico e abra CCQI.pbip. O arquivo SHA256SUMS permite conferir os três downloads.

### Dados e compatibilidade

A rubrica continua em 1.0-simulado. A aplicação local conserva o caminho data/ccqi_v02.sqlite para reutilizar bases anteriores. Faça uma cópia da base antes de atualizar. A demonstração pública usa uma base temporária por sessão. O Power BI e os estudos usam dados fixos.

### Limites de uso

Use somente dados fictícios. A aplicação não possui autenticação, controle de acesso por função nem trilha de auditoria imutável. As transcrições de telefone são simuladas. A verificação dos downloads na aplicação pública ficou inconclusiva. O PDF e a base de indicadores também estão disponíveis no pacote.
