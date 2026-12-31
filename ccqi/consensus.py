"""Decisões humanas de calibração, independentes da nota de produção."""
from datetime import datetime, timezone
import json
import pandas as pd
from .scoring import RUBRIC, LEVELS, score

SCHEMA = """
CREATE TABLE IF NOT EXISTS consensus (
    id INTEGER PRIMARY KEY, interaction_id TEXT NOT NULL REFERENCES interactions(id),
    recorded TEXT NOT NULL, facilitator TEXT NOT NULL, snapshot TEXT NOT NULL,
    decisions TEXT NOT NULL, final REAL NOT NULL, critical INTEGER NOT NULL,
    observation TEXT NOT NULL, guidance TEXT NOT NULL, followup TEXT NOT NULL,
    current INTEGER NOT NULL DEFAULT 1
);
CREATE UNIQUE INDEX IF NOT EXISTS active_consensus ON consensus(interaction_id) WHERE current=1;
CREATE TRIGGER IF NOT EXISTS archive_consensus AFTER UPDATE ON audits
BEGIN
    UPDATE consensus SET current=0 WHERE interaction_id=NEW.interaction_id AND current=1;
END;
"""


def differences(pair):
    return [c for c in RUBRIC if pair[0]["ratings"][c.key] != pair[1]["ratings"][c.key]]


def save(db, sid, pair, decisions, facilitator, observation, guidance, followup, previous):
    fields = [s.strip() for s in (facilitator, observation, guidance, followup)]
    if not all(fields):
        raise ValueError("Preencha o responsável e os três campos de feedback.")
    with db.connect() as con:
        con.execute("BEGIN IMMEDIATE")
        actual = tuple(db.read_audit(con, sid, kind) for kind in ("primary", "calibration"))
        last = con.execute("SELECT MAX(id) FROM consensus WHERE interaction_id=?", (sid,)).fetchone()[0]
        if not all(actual) or actual != pair or last != previous:
            raise ValueError("As leituras ou o histórico mudaram. Reabra o atendimento para revisar.")
        diffs = differences(actual)
        if not diffs or set(decisions) != {c.key for c in diffs}:
            raise ValueError("Decida todos e somente os critérios divergentes.")
        values = actual[0]["ratings"].copy()
        for c in diffs:
            value, reason = decisions[c.key]
            if value is None or value not in LEVELS or not reason.strip():
                raise ValueError(f"{c.name} exige classificação e justificativa com evidência.")
            values[c.key] = value
        result = score(values)
        con.execute("UPDATE consensus SET current=0 WHERE interaction_id=? AND current=1", (sid,))
        con.execute("""INSERT INTO consensus
            (interaction_id, recorded, facilitator, snapshot, decisions, final, critical,
             observation, guidance, followup) VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (sid, datetime.now(timezone.utc).isoformat(timespec="seconds"), fields[0],
             json.dumps(actual), json.dumps(decisions), result.final, int(result.critical_failure), *fields[1:]))
    return result


def history(db, sid):
    with db.connect() as con:
        return [dict(r) for r in con.execute(
            "SELECT * FROM consensus WHERE interaction_id=? ORDER BY id DESC", (sid,))]


def export(rows):
    records = []
    for row in rows:
        pair = json.loads(row["snapshot"])
        choices = json.loads(row["decisions"])
        for c in differences(pair):
            value, reason = choices[c.key]
            item = {"Atendimento": row["interaction_id"], "Decisão": row["id"],
                    "Data UTC": row["recorded"], "Responsável": row["facilitator"],
                    "Situação": "Vigente" if row["current"] else "Histórica",
                    "Critério": c.name, "Rubrica": pair[0]["rubric_version"]}
            for audit, label in zip(pair, ("principal", "segunda leitura")):
                item[f"Avaliador · {label}"] = audit["evaluator"]
                item[f"Resultado · {label}"] = LEVELS[audit["ratings"][c.key]]
                item[f"Evidência · {label}"] = audit["evidence"][c.key]
            item.update({"Consenso": LEVELS[value], "Justificativa": reason,
                         "QA de consenso (%)": row["final"], "Falha crítica": "Sim" if row["critical"] else "Não",
                         "Observação": row["observation"], "Orientação": row["guidance"],
                         "Acompanhamento": row["followup"]})
            records.append(item)
    return pd.DataFrame(records)
