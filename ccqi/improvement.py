"""Análise de causa, plano e medições de desvios em duas janelas consecutivas."""
import json
from datetime import date, timedelta
from math import isfinite

import pandas as pd

from .scoring import RUBRIC

SCHEMA = """
CREATE TABLE IF NOT EXISTS action_details(
    action_id INTEGER PRIMARY KEY REFERENCES actions(id), details TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS action_reviews(
    review_id INTEGER PRIMARY KEY, action_id INTEGER NOT NULL REFERENCES actions(id),
    saved_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, snapshot TEXT NOT NULL
);
"""
STATES = ["Aberta", "Em andamento", "Concluída"]
VALIDATIONS = ["Em investigação", "Validada por evidências", "Refutada"]
WHY = [f"porque_{n}" for n in range(1, 6)]
FIELDS = ["problem", "evidence", "location", "method", "cost", "channel",
          "team", "target", "minimum", "days", "applied", "validation", "finding", *WHY]


def plans(db):
    frame = db.query("""SELECT a.*, d.details FROM actions a
        LEFT JOIN action_details d ON a.id=d.action_id ORDER BY a.id DESC""")
    extra = [json.loads(s) if s else {} for s in frame.pop("details")]
    return frame.join(pd.DataFrame(extra, columns=FIELDS))


def save_plan(db, plan, action_id=None):
    columns = ["criterion", "title", "hypothesis", "measure", "owner", "due_date", "status"]
    data = {k: v.strip() if isinstance(v, str) else v for k, v in plan.items()}
    data.setdefault("finding", "")
    if data.get("validation") not in VALIDATIONS:
        raise ValueError("Informe a situação da causa.")
    if data["validation"] != VALIDATIONS[0] and not data["finding"]:
        raise ValueError("Documente o teste e o resultado que sustentam a conclusão sobre a causa.")
    if any(data.get(k) in ("", None) for k in columns + FIELDS if k not in WHY[1:] + ["applied", "finding"]):
        raise ValueError("Preencha o problema, o primeiro porquê, a evidência e todos os campos do plano.")
    for previous, current in zip(WHY, WHY[1:]):
        if data.get(current) and not data.get(previous):
            raise ValueError("Responda aos porquês em sequência, sem pular etapas.")
    if data["criterion"] not in {c.key for c in RUBRIC} or data["status"] not in STATES:
        raise ValueError("Critério ou situação inválida.")
    if not isfinite(data["cost"]) or data["cost"] < 0 or not 0 <= data["target"] <= 100:
        raise ValueError("Confira o custo e a meta de desvios.")
    for key in ("days", "minimum"):
        if not isinstance(data[key], int) or not 1 <= data[key] <= 10000:
            raise ValueError("Informe uma janela e uma amostra mínima positivas.")
    data["due_date"] = date.fromisoformat(str(data["due_date"])).isoformat()
    if data.get("applied"):
        data["applied"] = date.fromisoformat(str(data["applied"])).isoformat()
    elif data["status"] == "Concluída":
        raise ValueError("Informe a data de implementação da ação concluída.")
    values = [data[k] for k in columns]
    payload = json.dumps({k: data.get(k) for k in FIELDS}, ensure_ascii=False)
    with db.connect() as con:
        if action_id is None:
            action_id = con.execute("""INSERT INTO actions
                (criterion,title,hypothesis,measure,owner,due_date,status,created_at)
                VALUES(?,?,?,?,?,?,?,CURRENT_TIMESTAMP)""", values).lastrowid
        else:
            changed = con.execute("""UPDATE actions SET criterion=?,title=?,hypothesis=?,
                measure=?,owner=?,due_date=?,status=? WHERE id=?""", [*values, int(action_id)])
            if not changed.rowcount:
                raise ValueError("Plano não encontrado.")
        con.execute("INSERT OR REPLACE INTO action_details VALUES(?,?)", (int(action_id), payload))
    return int(action_id)


def priorities(pareto):
    """Triagem por regra da rubrica, sem modificar o Pareto de frequência."""
    active = pareto.loc[pareto.nonconformities > 0]
    return active.sort_values(["critical", "nonconformities", "criterion"],
                              ascending=[False, False, True]).reset_index(drop=True)


def deadlines(records, reference):
    rows = []
    for p in records:
        due = date.fromisoformat(p["due_date"])
        days = (due - reference).days
        closed = p["status"] == "Concluída"
        if closed:
            label = "Concluída"
        elif days < 0:
            label = f"{-days} dia(s) de atraso"
        elif days == 0:
            label = "Vence hoje"
        else:
            label = f"Vence em {days} dia(s)"
        rows.append({"ID": p["id"], "Ação": p["title"], "Responsável": p["owner"],
                     "Prazo": due, "Situação": p["status"], "Prazo da ação": label,
                     "vencida": not closed and days < 0, "closed": closed})
    return pd.DataFrame(rows).sort_values(["closed", "Prazo", "ID"]) if rows else pd.DataFrame()


def compare(plan, interactions, ratings):
    if not plan.get("applied") or pd.isna(plan["applied"]):
        return {"result": "Aguardando implementação"}
    pivot = date.fromisoformat(plan["applied"])
    period = timedelta(days=int(plan["days"]))
    base = interactions
    for field in ("team", "channel"):
        if plan[field] != "Todos":
            base = base[base[field] == plan[field]]
    rows = ratings[(ratings.kind == "primary") & (ratings.criterion == plan["criterion"])
                   & ratings.value.notna()].merge(
        base[["id", "occurred_at", "channel"]], left_on="interaction_id", right_on="id", validate="one_to_one")
    dates = pd.to_datetime(rows.occurred_at).dt.date
    out = {}
    for prefix, start in (("before", pivot - period), ("after", pivot)):
        end = start + period - timedelta(days=1)
        sample = rows[dates.between(start, end)]
        n = len(sample)
        errors = int((sample.value < 1).sum())
        counts = sample.channel.value_counts()
        out[prefix + "_channels"] = " · ".join(
            f"{channel} {count}/{n}" for channel, count in counts.sort_index().items()
        ) or "Sem base"
        out.update({prefix + "_start": start.isoformat(), prefix + "_end": end.isoformat(),
                    prefix + "_n": n, prefix + "_errors": errors,
                    prefix + "_rate": 100 * errors / n if n else None})
    enough = min(out["before_n"], out["after_n"]) >= plan["minimum"]
    out["delta_pp"] = (out["after_rate"] - out["before_rate"]
                       if out["before_n"] and out["after_n"] else None)
    out["result"] = "Amostra insuficiente"
    coverage = pd.to_datetime(interactions.occurred_at).dt.date
    if enough and (coverage.min() > pivot - period or coverage.max() < pivot + period - timedelta(days=1)):
        out["result"] = "Período incompleto"
    elif enough:
        out["result"] = "Meta atingida" if out["after_rate"] <= plan["target"] else "Meta não atingida"
    out["trend"] = "Inconclusiva"
    if out["result"].startswith("Meta "):
        diff = out["after_errors"] * out["before_n"] - out["before_errors"] * out["after_n"]
        out["trend"] = "Redução" if diff < 0 else "Aumento" if diff > 0 else "Estabilidade"
    return out


def save_review(db, plan, outcome, note):
    if not note.strip() or "after_n" not in outcome:
        raise ValueError("Registre a interpretação e o próximo passo após a implementação.")
    fields = {**plan, **outcome, "note": note.strip()}
    snapshot = json.dumps({k: None if pd.isna(v) else v for k, v in fields.items()},
                          ensure_ascii=False, allow_nan=False)
    with db.connect() as con:
        con.execute("INSERT INTO action_reviews(action_id,snapshot) VALUES(?,?)",
                    (int(plan["id"]), snapshot))


def history(db):
    rows = db.query("SELECT * FROM action_reviews ORDER BY review_id DESC")
    return rows.join(pd.DataFrame([json.loads(v) for v in rows.pop("snapshot")]))
