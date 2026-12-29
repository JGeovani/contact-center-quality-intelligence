"""Dados inteiramente sintéticos, reprodutíveis e sem informações pessoais."""
import random
from datetime import datetime, timedelta
from .scoring import RUBRIC
from .scenarios import render_case, excerpts

CASES = {
    "Status de entrega": ("Gostaria de saber onde está meu pedido.","Consulto o status e informo a previsão conforme o rastreamento.", "Encaminhar para logística se houver atraso fora do prazo."),
    "Reembolso": ("Solicitei o reembolso e não recebi confirmação.","Verifico a elegibilidade e oriento o prazo previsto na política.", "Escalonar exceções sem conceder valores fora da alçada."),
    "Acesso à conta": ("Não consigo acessar minha conta.","Oriento o fluxo de recuperação e valido o acesso.", "Encaminhar para suporte de conta se a validação falhar."),
    "Cobrança": ("Apareceu uma cobrança que não reconheço.","Verifico o histórico e registro a contestação.", "Escalonar contestação que exija investigação."),
    "Alteração cadastral": ("Preciso atualizar um dado da minha conta.","Explico como alterar o cadastro pelos canais autorizados.", "Encaminhar se o fluxo de validação não puder ser concluído."),
    "Orientação de serviço": ("Tenho dúvidas sobre como funciona o serviço.","Explico as regras aplicáveis e confirmo a compreensão.", "Resolver no primeiro contato quando possível."),
}
def generate_ratings(rng, agent_idx, channel, escalation):
    out = {}
    for c in RUBRIC:
        if c.key=="escalation" and not escalation:
            out[c.key]=None;continue
        p={"security":.025,"sop":.025,"understanding":.11,"accuracy":.12,"empathy":.16,"documentation":.2,"closure":.17,"escalation":.16}[c.key]
        p *= 0.65 + (agent_idx%6)*0.145
        if channel=="E-mail" and c.key=="closure": p*=1.3
        v=rng.random()
        out[c.key]= (0.0 if c.critical or rng.random()<.33 else .5) if v<p else 1.0
    return out

def seed(db, n=360, seed_value=42):
    db.initialize()
    if db.has_data(): return
    rng=random.Random(seed_value)
    rows, audits = [], []
    base=datetime(2026,11,1,8,0)
    teams=["Equipe A","Equipe B","Equipe C"]
    for i in range(n):
        ident=f"CC-{i+1:04d}"
        agent_idx=i%18
        agent=f"Agente {agent_idx+1:02d}"
        team=teams[agent_idx//6]
        channel=rng.choices(["Telefone","Chat","E-mail"],weights=[45,35,20])[0]
        reason=rng.choice(list(CASES))
        escalation=reason in ("Acesso à conta","Cobrança","Reembolso") and rng.random()<.48
        values=generate_ratings(rng,agent_idx,channel,escalation)
        transcript,record=render_case(reason,CASES[reason][0],channel,values)
        stamp=base+timedelta(days=i*29//max(n-1,1),minutes=rng.randint(0,540))
        duration=max(45,int(rng.gauss({"Telefone":440,"Chat":570,"E-mail":680}[channel],120)))
        fail=sum(v is not None and v<1 for v in values.values())
        csat=None if rng.random()<.24 else min(5,max(1,int(round(rng.gauss(4.8-.43*fail,.8)))))
        sla=int(rng.random()<max(.55,.95-.07*fail))
        fcr=int(not escalation and rng.random()<max(.42,.93-.12*fail))
        rows.append((ident,stamp.isoformat(timespec="minutes"),channel,agent,team,reason,duration,sla,fcr,csat,int(escalation),transcript,record))
        if rng.random()<.72:
            audits.append((ident,reason,"primary",rng.choice(["QA 01","QA 02","QA 03"]),values,stamp+timedelta(days=1)))
    with db.connect() as con:
        con.executemany("INSERT INTO interactions VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",rows)
    for ident,reason,kind,evaluator,values,stamp in audits:
        evidence=excerpts(reason,values,values)
        db.save_audit(ident,kind,evaluator,values,evidence,"Avaliação simulada de referência.",stamp.isoformat(timespec="minutes"))
        if rng.random()<.22:
            second=values.copy()
            for c in RUBRIC:
                if second[c.key] is not None and rng.random()<.1:
                    opts=[0.,1.] if c.critical else [0.,.5,1.]
                    second[c.key]=rng.choice([x for x in opts if x!=second[c.key]])
            evid=excerpts(reason,values,second)
            db.save_audit(ident,"calibration","QA Calibração",second,evid,"Segunda leitura simulada.",(stamp+timedelta(days=1)).isoformat(timespec="minutes"))
    db.add_action("documentation","Padronizar registro de encaminhamentos","Hipótese: campos essenciais pouco visíveis no checklist.","Revisar 20 registros após treinamento e comparar taxa de não conformidade.","Liderança simulada","2026-12-15","Em andamento")
    db.add_action("closure","Reforçar confirmação dos próximos passos","Hipótese: encerramento apressado em picos de demanda.","Monitorar aderência ao encerramento em nova amostra de 20 contatos.","QA simulada","2026-12-20")
