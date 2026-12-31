# Demonstração em três minutos

Abra o [CCQI](https://contact-center-quality-intelligence.streamlit.app/) em uma sessão nova. Mantenha os filtros iniciais. O roteiro usa os dados sintéticos de novembro de 2026 e dispensa gravações no banco. Os tempos são uma sugestão de ensaio.

## 0:00 a 0:35 · Dimensionar o problema

Em **Visão geral**, aponte o QA e a cobertura.

> “Simulei uma operação de atendimento por telefone, chat e e-mail. Das 360 interações, 260 passaram por monitoria. A nota média ficou em 87,83%, pouco mais de dois pontos abaixo da meta. Eu começaria pelas 17 avaliações zeradas, porque uma marcação crítica muda toda a nota.”

![Visão geral com QA de 87,83% e cobertura de 72,22%](imagens/visao-geral.jpg)

## 0:35 a 1:35 · Conferir a evidência

Em **Calibração**, pesquise **CC-0024**. Mostre a tabela e abra **Consultar diálogo e registro operacional**. Leia o registro de identidade e o destino do chamado.

> “Um avaliador deu 85% e o outro deu zero. Os dois identificaram uma fala inadequada. A diferença está na segurança e no encaminhamento. O registro mostra que a identidade foi validada antes da consulta e que o histórico acompanhou o chamado. Eu proporia 85% como referência e manteria o feedback sobre a forma de falar com o cliente. As duas avaliações originais continuam disponíveis.”

![CC-0024 com duas divergências e concordância de 75%](imagens/calibracao.jpg)

## 1:35 a 2:10 · Escolher a prioridade

Em **Melhoria contínua**, compare a lista **Investigar critério** com o Pareto.

> “Encerramento aparece 44 vezes. Procedimento aparece 11, mas uma falha nesse critério zera a nota. Eu revisaria primeiro essas marcações com os avaliadores e trataria o encerramento em uma ação separada.”

![Triagem por criticidade e Pareto por quantidade de desvios](imagens/pareto.jpg)

## 2:10 a 3:00 · Recomendar uma decisão

Em **Estudos de caso**, escolha **5. A ação de encerramento deve ser ampliada?**. Compare as duas quinzenas e mostre **Exportar base deste estudo**.

> “A taxa de desvios subiu de 16,03% para 17,83%. A meta era ficar em até 12%. Eu adiaria a ampliação da ação. Começaria revisando os sete e-mails com desvio na segunda quinzena. A amostra de e-mail ainda é pequena. Para decidir, eu compararia atendimentos de motivos semelhantes em uma nova medição.”

![Seletor dos cinco estudos e exemplo de análise do QA abaixo da meta](imagens/estudos.jpg)

## Se houver tempo para perguntas

**Como você selecionaria atendimentos?** Em **Monitoria**, mantenha 12 casos, **Proporcional por canal** e semente 42. Clique em **Gerar amostra**. A aba **Avaliar interação** permite conferir o diálogo e registrar evidências. A amostra ativa fica na sessão.

![Amostra de 12 entre 100 pendências](imagens/monitoria.jpg)

**Como registrar a decisão?** No [exercício de calibração](calibracao.md), justifique os dois critérios e inclua a orientação ao agente. Exporte o histórico antes de sair. Salvar uma leitura novamente arquiva o consenso vigente.

**Como reproduzir a medição?** Em uma sessão nova, acesse **Melhoria contínua → Criar ou editar → Exemplo guiado · Encerramento**. Clique em **Registrar ação**. Confira a meta de 12% e o mínimo de 30 avaliações aplicáveis por período. Registre sua interpretação e o próximo passo em **Registrar verificação**.

**O que entregar à liderança?** Em **Relatórios**, baixe o PDF e a planilha CSV de evidências. Os filtros delimitam os indicadores e o Pareto. O PDF inclui todos os planos, cada um com seus próprios períodos e filtros. Confira o escopo antes de compartilhar.

![Consolidado gerencial com valores, denominadores e exportação do PDF](imagens/relatorios.jpg)

[Voltar ao projeto](../README.md) · [Consultar a metodologia](metodologia.md)
