"""Evidências da base de referência, independentes das edições na sessão."""
from pathlib import Path

import pandas as pd
import streamlit as st

from .scoring import LEVELS, RUBRIC

ROOT = Path(__file__).resolve().parents[1]
NAMES = {c.key: c.name for c in RUBRIC}


def studies():
    chapters = (ROOT / "docs/estudos.md").read_text(encoding="utf-8").split("\n## ")[1:]
    return dict(chapter.split("\n", 1) for chapter in chapters)


def evidence(case):
    def read(name):
        return pd.read_csv(ROOT / "data" / f"demo_{name}.csv", encoding="utf-8-sig")

    audits = read("audits")
    ratings = read("ratings")
    if case == 4:
        pair = audits.loc[audits.interaction_id == "CC-0024"].set_index("kind")
        result = pd.DataFrame({"Critério": NAMES})
        for kind, label in (("primary", "Principal"), ("calibration", "Segunda leitura")):
            items = ratings.loc[ratings.audit_id == pair.at[kind, "id"]].set_index("criterion")
            result[label] = items.value.map(LEVELS)
            result["Evidência · " + label] = items.evidence.fillna("")
        result["Divergência"] = result["Principal"].ne(result["Segunda leitura"]).map({True:"Sim", False:"Não"})
        return result.sort_values("Divergência", ascending=False).reset_index(drop=True)

    base = audits.loc[audits.kind == "primary"].rename(columns={"id": "audit_id"}).merge(
        read("interactions"), left_on="interaction_id", right_on="id", validate="one_to_one")
    cols = {"id":"Atendimento", "channel":"Canal", "team":"Equipe", "reason":"Motivo",
            "raw_score":"QA bruto (%)", "final_score":"QA final (%)", "critical_failure":"Falha crítica"}
    if case == 2:
        base = base.loc[base.critical_failure == 1].copy()
        for c in RUBRIC:
            if c.critical:
                items = ratings.loc[ratings.criterion == c.key].set_index("audit_id")
                base[c.key] = base.audit_id.map(items.value).map(LEVELS)
                cols[c.key] = c.name
    elif case == 3:
        base = base.loc[base.team == "Equipe B"]
    elif case == 5:
        items = ratings.loc[(ratings.criterion == "closure") & ratings.value.notna()]
        base = base.merge(items, on="audit_id", validate="one_to_one")
        base["Data"] = pd.to_datetime(base.occurred_at).dt.strftime("%d/%m/%Y")
        base["Período"] = (base.occurred_at < "2026-11-16").map({True:"Antes", False:"Depois"})
        base["Encerramento"] = base.value.map(LEVELS)
        cols = {k:cols[k] for k in ("id", "channel", "team", "reason")}
        cols.update({"Data":"Data", "Período":"Período", "Encerramento":"Encerramento", "evidence":"Evidência"})
    elif case != 1:
        raise ValueError("Estudo inexistente.")
    base["critical_failure"] = base.critical_failure.map({1:"Sim", 0:"Não"})
    return base[list(cols)].rename(columns=cols).reset_index(drop=True)


def render(download):
    chapters = studies()
    title = st.radio("Escolha uma decisão", list(chapters), key="study")
    case = int(title.split(".")[0])
    st.markdown(chapters[title])
    rows = evidence(case)
    st.subheader("Base da análise")
    st.caption(f"{len(rows)} registros · " + ("Uma linha por critério do CC-0024." if case == 4
                                            else "Uma linha por monitoria principal."))
    st.dataframe(rows, hide_index=True, width="stretch")
    download("Exportar base deste estudo", rows, f"CCQI_estudo_{case}.csv", f"study-{case}", on_click="ignore")
