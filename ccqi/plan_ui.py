"""Formulário de investigação e acompanhamento da execução."""
from datetime import date, timedelta

import pandas as pd
import streamlit as st

from . import improvement as imp
from .scoring import RUBRIC, LEVELS

LABELS = {c.key: c.name for c in RUBRIC}
EXAMPLE = {
    "criterion": "closure", "problem": "Próximos passos ausentes no encerramento.",
    "evidence": "Exercício simulado. Na primeira quinzena, 21 de 131 monitorias tiveram desvio de encerramento. Conferir os diálogos e o roteiro antes de validar a causa.",
    "porque_1": "O atendimento pode terminar sem confirmação do próximo passo.",
    "porque_2": "O agente pode considerar suficiente comunicar a solução.",
    "porque_3": "O roteiro pode não separar solução e orientação final.",
    "porque_4": "A revisão do roteiro pode ter priorizado apenas a resolução.",
    "porque_5": "O processo de revisão pode não exigir um teste do encerramento.",
    "hypothesis": "A revisão do roteiro pode omitir a confirmação dos próximos passos.",
    "title": "Testar uma pergunta de confirmação no encerramento",
    "owner": "Supervisão simulada", "location": "Roteiro de encerramento multicanal",
    "method": "Revisar diálogos, adaptar o roteiro e calibrar a equipe com três exemplos.",
    "due_date": "2026-11-16", "applied": "2026-11-16", "status": "Concluída",
    "measure": "Revisar as monitorias de cada quinzena e comparar o perfil dos canais.",
    "days": 15, "target": 12.0, "minimum": 30, "cost": 0.0,
}


def pct(value):
    return "Sem base" if pd.isna(value) else f"{value:.2f}%".replace(".", ",")


def triage(df, filtered, ratings):
    st.subheader("Prioridades de investigação")
    ranked = imp.priorities(df)
    if ranked.empty:
        st.info("Nenhum desvio registrado nos filtros atuais. Os planos abaixo usam seus próprios recortes.")
        return df.iloc[0]["key"]
    st.caption("Primeiro, critérios que zeram a nota. Em cada grupo, maior número de desvios primeiro. "
               "A taxa usa somente as avaliações em que o critério se aplica.")
    rows = ranked.set_index("key").to_dict("index")
    def label(key):
        item = rows[key]
        risk = "Crítico" if item["critical"] else "Não crítico"
        return (f'{risk} · {item["criterion"]} · {item["nonconformities"]} de '
                f'{item["applicable"]} ({pct(item["rate"])})')
    selected = st.selectbox("Investigar critério", list(rows), format_func=label)
    cases = ratings.loc[(ratings.kind == "primary") & (ratings.criterion == selected)
                        & (ratings.value < 1) & ratings.interaction_id.isin(filtered.id)]
    evidence = cases.merge(filtered[["id", "channel", "team"]], left_on="interaction_id",
                           right_on="id", validate="one_to_one")
    evidence["Resultado"] = evidence.value.map(LEVELS)
    with st.expander(f"Ver evidências de {len(evidence)} atendimento(s)"):
        st.dataframe(evidence[["id", "channel", "team", "Resultado", "evidence"]].rename(columns={
            "id": "Atendimento", "channel": "Canal", "team": "Equipe", "evidence": "Evidência"
        }), hide_index=True, width="stretch")
        sid = st.selectbox("Ler evidência completa", evidence.id.tolist())
        st.text(evidence.loc[evidence.id == sid, "evidence"].iloc[0] or "Sem registro.")
    st.caption("O critério selecionado é sugerido no novo plano. Confira canal e equipe antes de salvar.")
    return selected


def portfolio(records):
    reference = st.date_input("Data de referência dos prazos", date.today(), format="DD/MM/YYYY")
    table = imp.deadlines(records, reference)
    late = int(table.vencida.sum())
    closed = int(table.closed.sum())
    st.caption(f"{len(table) - closed} em aberto ou em andamento · {late} em atraso · {closed} concluída(s). "
               "A referência recalcula os prazos com a situação atual de cada plano.")
    st.dataframe(table.drop(columns=["vencida", "closed"]), hide_index=True, width="stretch",
                 column_config={"Prazo": st.column_config.DateColumn(format="DD/MM/YYYY")})


def edit(db, records, interactions, default):
    options = {"new": "Novo plano", "example": "Exemplo guiado · Encerramento"}
    options.update({p["id"]: f'Editar #{p["id"]} · {p["title"]}' for p in records})
    choice = st.selectbox("Criar ou editar", list(options), format_func=options.get)
    source = next((p for p in records if p["id"] == choice), EXAMPLE if choice == "example" else {})
    if choice == "example":
        st.info("Cenário hipotético. A data de 16/11 divide a base em duas quinzenas. "
                "A intervenção é fictícia. Salve o plano para conferir o resultado.")
    p = {k: v for k, v in source.items() if pd.notna(v)}
    with st.form(f"plan-{choice}"):
        def pick(label, field, values, fallback, fmt=str):
            value = p.get(field, fallback)
            return st.selectbox(label, values, index=values.index(value), format_func=fmt)

        def line(label, field):
            return st.text_input(label, p.get(field, ""))

        st.markdown("#### 1. Investigar o desvio")
        criterion = pick("Critério", "criterion", list(LABELS), default, LABELS.get)
        problem = line("Qual problema foi observado?", "problem")
        st.caption("Comece pelo fato observado e questione cada resposta. Pare quando faltarem evidências.")
        why = {k: line(f"{i}º porquê" + (" (opcional)" if i > 1 else ""), k)
               for i, k in enumerate(imp.WHY, 1)}
        evidence = st.text_area("Evidências e verificações pendentes", p.get("evidence", ""))
        validation = pick("Situação da causa", "validation",
                          imp.VALIDATIONS, "Em investigação")
        finding = st.text_area("Teste da hipótese e resultado", p.get("finding", ""),
                               placeholder="Obrigatório para validar ou refutar. Cite o registro conferido e o resultado.")
        st.caption("A conclusão é de quem investiga. Uma sequência de porquês, por si só, não confirma a causa.")
        st.markdown("#### 2. Planejar a ação · 5W2H")
        title = line("O que será feito?", "title")
        hypothesis = st.text_area("Por quê? Hipótese de causa a validar", p.get("hypothesis", ""))
        left, right = st.columns(2)
        with left:
            owner = line("Responsável", "owner")
            location = line("Onde será aplicado?", "location")
            due = st.date_input("Prazo", date.fromisoformat(p["due_date"]) if "due_date" in p
                                else date.today() + timedelta(days=14), format="DD/MM/YYYY")
        with right:
            method = line("Como será executado?", "method")
            cost = st.number_input("Custo estimado (R$)", 0.0, value=float(p.get("cost", 0)))
            status = pick("Status da ação", "status", imp.STATES, "Aberta")
        st.markdown("#### 3. Verificar a eficácia")
        st.caption("Indicador fixo · percentual de avaliações principais com desvio no critério aplicável. "
                   "O dia de implementação inicia a segunda janela. Deixe a data em branco até executar a ação.")
        applied = st.date_input("Data de implementação", date.fromisoformat(p["applied"])
                                if p.get("applied") else None, format="DD/MM/YYYY")
        left, right = st.columns(2)
        with left:
            channel = pick("Canal do plano", "channel", ["Todos", *sorted(interactions.channel.unique())], "Todos")
            team = pick("Equipe do plano", "team", ["Todos", *sorted(interactions.team.unique())], "Todos")
        with right:
            days = st.number_input("Dias por período", 1, 365, int(p.get("days", 15)))
            minimum = st.number_input("Mínimo de avaliações por período", 1, 10000, int(p.get("minimum", 30)))
        target = st.number_input("Meta máxima de desvios (%)", 0.0, 100.0, float(p.get("target", 10)))
        measure = st.text_area("Como medir o efeito? Indicador e critério de sucesso", p.get("measure", ""))
        if st.form_submit_button("Salvar alterações" if isinstance(choice, int) else "Registrar ação", type="primary"):
            try:
                ident = imp.save_plan(db, dict(criterion=criterion, problem=problem, evidence=evidence,
                    validation=validation, finding=finding, title=title, hypothesis=hypothesis, owner=owner,
                    location=location, due_date=due, method=method, cost=cost, status=status,
                    applied=applied, channel=channel, team=team, days=days, minimum=minimum,
                    target=target, measure=measure, **why), source.get("id"))
            except ValueError as exc:
                st.error(str(exc))
            else:
                st.session_state["notice"] = f"Plano #{ident} salvo. Consulte o acompanhamento."
                st.session_state["focus_plan"] = ident
                st.rerun()


def report(db, interactions, ratings):
    rows = imp.plans(db).to_dict("records")
    return pd.DataFrame([{**p, **imp.compare(p, interactions, ratings)} if pd.notna(p["problem"])
                         else {**p, "result": "Completar plano anterior"} for p in rows])


def render(db, interactions, ratings, default):
    st.subheader("Análise de causa e plano de ação")
    st.caption("Os filtros laterais valem para as prioridades e o Pareto. Cada plano usa seu próprio canal, equipe e períodos.")
    records = imp.plans(db).to_dict("records")
    with st.expander("5 Porquês e plano 5W2H", expanded="focus_plan" not in st.session_state):
        edit(db, records, interactions, default)
    st.subheader("Acompanhamento da eficácia")
    if not records:
        st.info("Cadastre uma ação para começar.")
        return
    portfolio(records)
    lookup = {r["id"]: r for r in records}
    focus = st.session_state.get("focus_plan", records[0]["id"])
    ident = st.selectbox("Plano em acompanhamento", list(lookup), index=list(lookup).index(focus),
                         format_func=lambda i: f'#{i} · {lookup[i]["title"]}')
    p = lookup[ident]
    st.caption(f'{LABELS[p["criterion"]]} · {p["status"]} · {p["owner"]} · Prazo {p["due_date"]}')
    if pd.isna(p["problem"]):
        st.info("Plano anterior ao 5W2H completo. Use Criar ou editar para preencher os campos restantes.")
        st.text(p["hypothesis"])
        st.text(p["measure"])
        return
    st.text(f'{p["validation"]} · {p["hypothesis"]}')
    st.text(p["evidence"])
    if pd.notna(p["finding"]) and p["finding"]:
        st.text("Teste e resultado · " + p["finding"])
    elif p["validation"] != imp.VALIDATIONS[0]:
        st.warning("Plano anterior sem justificativa da conclusão. Complete o registro da investigação.")
    with st.expander("Consultar os porquês e o plano 5W2H"):
        st.text(p["problem"])
        for n, field in enumerate(imp.WHY, 1):
            if pd.notna(p[field]) and p[field]:
                st.text(f'{n}º porquê · {p[field]}')
        for field, label in (("title","O quê"), ("hypothesis","Por quê"), ("location","Onde"),
                             ("due_date","Prazo"), ("owner","Quem"), ("method","Como"),
                             ("measure","Verificação")):
            st.text(f'{label} · {p[field]}')
        st.text(f'Custo estimado · R$ {p["cost"]:.2f}'.replace(".", ","))
    out = imp.compare(p, interactions, ratings)
    if "after_n" not in out:
        st.info(out["result"])
    else:
        st.caption(f'Canal · {p["channel"]} | Equipe · {p["team"]} | Mínimo · {int(p["minimum"])} por período')
        cols = st.columns(2)
        for col, key, label in zip(cols, ("before", "after"), ("Antes", "Depois")):
            col.metric(label, pct(out[key+"_rate"]))
            col.caption(f'{out[key+"_errors"]} desvios em {out[key+"_n"]} avaliações aplicáveis · '
                        f'{out[key+"_start"]} a {out[key+"_end"]}')
            col.caption(out[key+"_channels"])
        delta = out["delta_pp"]
        variation = "Sem comparação" if delta is None else f"{delta:+.2f}".replace(".", ",") + " p.p."
        st.markdown(f'**{out["result"]}** · Meta ≤ {pct(p["target"])} · Variação {variation} · {out["trend"]}')
        if out["trend"] == "Inconclusiva":
            st.info("Complete os períodos e a amostra mínima antes de concluir se a meta foi atingida.")
        elif out["trend"] == "Aumento":
            st.warning("A taxa de desvios subiu. Revise as evidências e a composição das amostras antes de ampliar a ação.")
        elif out["result"] == "Meta não atingida":
            st.info("A taxa ainda supera o limite. Registre o próximo ajuste e programe uma nova verificação.")
        st.caption("Comparação descritiva. Confira a cobertura das datas e o perfil das amostras. "
                   "A variação isolada não comprova efeito da ação.")
        with st.form(f"review-{ident}", clear_on_submit=True):
            note = st.text_area("Interpretação e próximo passo")
            if st.form_submit_button("Registrar verificação"):
                try:
                    imp.save_review(db, p, out, note)
                except ValueError as exc:
                    st.error(str(exc))
                else:
                    st.success("Verificação registrada com os dados desta medição.")
    history = imp.history(db)
    for item in history[history.action_id == ident].to_dict("records"):
        with st.expander(f'Verificação #{item["review_id"]} · {item["saved_at"]} UTC · {item["result"]}'):
            st.text(f'{item["title"]} · Meta ≤ {pct(item["target"])}')
            st.text(f'Antes {pct(item["before_rate"])} · Depois {pct(item["after_rate"])}')
            if pd.notna(item.get("trend")):
                st.text(f'{item["trend"]} · Antes: {item["before_channels"]} · Depois: {item["after_channels"]}')
            st.text(item["note"])
