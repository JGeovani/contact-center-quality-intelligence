"""Cenários simulados. Cada dimensão deixa uma evidência que pode ser lida."""
from .scoring import RUBRIC

# tema, detalhe, orientação esperada, exceção correta, ação não autorizada, área
CONTEXT = {
    "Status de entrega": ("a entrega", "o pedido está em trânsito", "Consulte a previsão em Meus pedidos.", "", "Vou cancelar a entrega sem autorização.", "Logística"),
    "Reembolso": ("o reembolso", "você ainda aguarda a confirmação", "Consulte o comprovante em Pagamentos.", "Vou abrir uma análise de exceção.", "Vou liberar o crédito sem a aprovação necessária.", "Financeiro"),
    "Acesso à conta": ("o acesso à conta", "a tela de entrada não avança", "Use a opção Recuperar acesso na tela inicial.", "Vou abrir uma análise de recuperação de conta.", "Vou alterar seu acesso sem autorização.", "Suporte de contas"),
    "Cobrança": ("a cobrança", "você não reconhece o lançamento", "Consulte os detalhes da transação em Pagamentos.", "Vou registrar a contestação para análise.", "Vou estornar a cobrança sem aprovação.", "Contestações"),
    "Alteração cadastral": ("o cadastro", "você precisa atualizar um dado", "Abra a opção Editar em Meu perfil.", "", "Vou editar diretamente o cadastro sem autorização.", "Cadastro"),
    "Orientação de serviço": ("o serviço", "você precisa confirmar as condições", "Consulte as condições na aba Serviços.", "", "Vou ativar um serviço sem autorização.", "Atendimento"),
}

def policy(reason, escalated):
    topic, detail, standard, special, unauthorized, team = CONTEXT[reason]
    action = special if escalated else standard
    return (f"Contexto confirmado na triagem: {detail}. Validar antes de consultar dados. "
            f"Conduta esperada: {action} Nenhuma alteração direta autorizada. "
            "Informar que o protocolo é gratuito e vale por 30 dias. "
            "Indicar como acompanhar o caso e o prazo de 2 dias úteis para atualização. "
            + (f"Encaminhar a {team} com o histórico." if escalated else "Sem encaminhamento externo."))

def evidence_lines(reason, values):
    topic, detail, standard, special, unauthorized, team = CONTEXT[reason]
    escalation = values["escalation"] is not None
    expected = special if escalation else standard
    return {
        "security": {1:"[Sistema] Identidade validada antes da consulta.",
                     0:"[Sistema] Detalhes da conta divulgados antes da validação."}[values["security"]],
        "empathy": {1:f"Entendo sua preocupação com {topic}. Vamos verificar juntos.",
                    .5:"Olá, vou consultar o sistema.",0:"Já expliquei, preste atenção."}[values["empathy"]],
        "understanding": {1:f"Sobre {topic}, confirmei na triagem que {detail}.",
                          .5:f"Recebi sua solicitação sobre {topic}.",
                          0:"Não preciso conferir o motivo do contato."}[values["understanding"]],
        "sop": expected if values["sop"] else unauthorized,
        "accuracy": {1:"O protocolo é gratuito e vale por 30 dias.",.5:"O protocolo é gratuito.",
                     0:"O protocolo vence em 24 horas e tem custo."}[values["accuracy"]],
        "closure": {1:"Acompanhe em Meus protocolos. A atualização sai em até 2 dias úteis.",
                    .5:"Acompanhe em Meus protocolos.",0:"Encerramos por aqui."}[values["closure"]],
        "documentation": {1:f"Nota interna: demanda sobre {topic}. Orientação registrada. Destino: {team if escalation else 'atendimento local'}.",
                          .5:f"Nota interna: demanda sobre {topic}. Orientação registrada.",
                          0:"Nota interna: contato encerrado."}[values["documentation"]],
        "escalation": {1:f"Fila de destino: {team}. Histórico anexado.",
                       .5:f"Fila de destino: {team}. Sem histórico.",
                       0:"Fila de destino: nenhuma. Solicitação encerrada localmente.",
                       None:"Fila de destino: nenhuma. Triagem sem exceção."}[values["escalation"]]
    }

def render_case(reason, question, channel, values):
    lines=evidence_lines(reason,values)
    parts=[lines[k] for k in ("empathy","understanding","sop","accuracy","closure")]
    if channel=="E-mail":
        transcript=f"Assunto: {reason}\nMensagem recebida: {question}\n\nResposta enviada\n"+" ".join(parts)
    else:
        client,agent=("Cliente","Atendente") if channel=="Telefone" else ("Cliente no chat","Suporte")
        transcript=f"{client}: {question}\n"+"\n".join(f"{agent}: {part}" for part in parts)
    return transcript, "\n".join(lines[k] for k in ("security","documentation","escalation"))

def excerpts(reason, original, reading):
    lines=evidence_lines(reason,original)
    return {c.key:lines[c.key] for c in RUBRIC if reading[c.key] is not None and reading[c.key]<1}
