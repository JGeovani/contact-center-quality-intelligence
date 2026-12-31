"""Discussão, registro e consulta por atendimento."""
import json
import streamlit as st
from . import consensus
from .scoring import LEVELS, RUBRIC


def render(db, sid, pair, download):
    rows = consensus.history(db, sid)
    last = rows[0]["id"] if rows else None
    current = bool(rows and rows[0]["current"])
    diffs = consensus.differences(pair)
    if current:
        row = rows[0]
        grade = f"{row['final']:.2f}%".replace(".", ",")
        st.metric("QA de consenso", grade)
        if row["critical"]:
            st.error("O consenso manteve ou atribuiu falha crítica. A nota de consenso foi zerada.")
    elif diffs:
        st.info(f"Consenso pendente em {len(diffs)} critério(s).")
    if diffs:
        st.caption("O consenso registra uma referência para treinamento. As notas originais e os indicadores permanecem iguais.")
        with st.expander("Revisar consenso" if current else "Registrar consenso", expanded=not current):
            version = "-".join(a["reviewed_at"] for a in pair)
            key = f"decision-{sid}-{last}-{version}"
            # Preserve the submitted context across a rerun, even if another session edited the pair.
            with st.form(key):
                facilitator = st.text_input("Responsável pela calibração", key=key+"-owner")
                choices = {}
                for c in diffs:
                    st.markdown(f"**{c.name}**" + (" · Falha zera a nota" if c.critical else ""))
                    levels = [1., 0.] if c.critical else [1., .5, 0.]
                    value = st.radio("Decisão sobre " + c.name, levels, index=None, horizontal=True,
                                     format_func=LEVELS.get, key=key+c.key)
                    reason = st.text_input("Justificativa e evidência · " + c.name, key=key+c.key+"-why")
                    choices[c.key] = (value, reason.strip())
                st.markdown("**Feedback e acompanhamento**")
                observation = st.text_area("Comportamento observado e impacto", key=key+"-obs")
                guidance = st.text_area("Orientação para o próximo atendimento", key=key+"-guide")
                followup = st.text_input("Como e quando verificar a melhoria", key=key+"-check")
                if st.form_submit_button("Salvar consenso", type="primary"):
                    try:
                        consensus.save(db, sid, pair, choices, facilitator, observation, guidance, followup, last)
                    except ValueError as exc:
                        st.error(str(exc))
                    else:
                        st.session_state["notice"] = f"Consenso registrado para {sid}."
                        st.rerun()
    if rows:
        st.subheader("Histórico de decisões")
        if not current:
            st.warning("Uma leitura foi salva novamente. As decisões anteriores ficam disponíveis apenas para consulta.")
        for row in rows:
            status = "Vigente" if row["current"] else "Histórica"
            date = row["recorded"][:19].replace("T", " ")
            with st.expander(f"{status} · {date} UTC · #{row['id']}", expanded=bool(row["current"])):
                st.text(f"Responsável: {row['facilitator']} · QA de consenso: {row['final']:g}%")
                choices = json.loads(row["decisions"])
                for c in RUBRIC:
                    if c.key in choices:
                        value, reason = choices[c.key]
                        st.text(f"{c.name} · {LEVELS[value]}\n{reason}")
                for label, field in [("Observação", "observation"), ("Orientação", "guidance"), ("Acompanhamento", "followup")]:
                    st.text(f"{label}: {row[field]}")
        download("Exportar histórico de decisões", consensus.export(rows), f"consenso_{sid}.csv", f"history-{sid}")
