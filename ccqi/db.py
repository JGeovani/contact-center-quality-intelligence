"""Repositório SQLite: um scorecard principal e uma segunda leitura por interação."""
from pathlib import Path
import sqlite3
from datetime import datetime, timezone
from contextlib import contextmanager
import pandas as pd
from .consensus import SCHEMA as CONSENSUS_SCHEMA
from .improvement import SCHEMA as PLAN_SCHEMA
from .scoring import RUBRIC, RUBRIC_VERSION, score

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS interactions (
  id TEXT PRIMARY KEY, occurred_at TEXT NOT NULL, channel TEXT NOT NULL CHECK(channel IN ('Telefone','Chat','E-mail')),
  agent TEXT NOT NULL, team TEXT NOT NULL, reason TEXT NOT NULL, duration_seconds INTEGER NOT NULL,
  sla_met INTEGER NOT NULL CHECK(sla_met IN (0,1)), fcr INTEGER NOT NULL CHECK(fcr IN (0,1)),
  csat INTEGER CHECK(csat BETWEEN 1 AND 5), escalation_needed INTEGER NOT NULL CHECK(escalation_needed IN (0,1)),
  transcript TEXT NOT NULL, record TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audits(
  id INTEGER PRIMARY KEY AUTOINCREMENT, interaction_id TEXT NOT NULL REFERENCES interactions(id),
  kind TEXT NOT NULL CHECK(kind IN ('primary','calibration')), evaluator TEXT NOT NULL,
  reviewed_at TEXT NOT NULL, rubric_version TEXT NOT NULL, raw_score REAL NOT NULL,
  final_score REAL NOT NULL, critical_failure INTEGER NOT NULL, applicable_weight INTEGER NOT NULL,
  feedback TEXT NOT NULL DEFAULT '', UNIQUE(interaction_id,kind)
);
CREATE TABLE IF NOT EXISTS ratings(
  audit_id INTEGER NOT NULL REFERENCES audits(id) ON DELETE CASCADE,
  criterion TEXT NOT NULL, value REAL CHECK(value IN (0,0.5,1)), evidence TEXT NOT NULL DEFAULT '',
  PRIMARY KEY(audit_id,criterion)
);
CREATE TABLE IF NOT EXISTS actions(
  id INTEGER PRIMARY KEY AUTOINCREMENT, criterion TEXT NOT NULL, title TEXT NOT NULL,
  hypothesis TEXT NOT NULL, measure TEXT NOT NULL, owner TEXT NOT NULL, due_date TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN ('Aberta','Em andamento','Concluída')), created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_audit_kind ON audits(kind,interaction_id);
CREATE INDEX IF NOT EXISTS idx_interaction_date ON interactions(occurred_at,channel,team);
"""

class Database:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self):
        with sqlite3.connect(self.path, timeout=20) as con:
            con.row_factory = sqlite3.Row
            con.execute("PRAGMA foreign_keys=ON")
            con.execute("PRAGMA journal_mode=WAL")
            yield con

    def initialize(self):
        with self.connect() as con:
            con.executescript(SCHEMA + PLAN_SCHEMA + CONSENSUS_SCHEMA)

    def has_data(self) -> bool:
        with self.connect() as con:
            return con.execute("SELECT COUNT(*) FROM interactions").fetchone()[0] > 0

    def query(self, sql, params=()) -> pd.DataFrame:
        with self.connect() as con:
            return pd.read_sql_query(sql, con, params=params)

    def interactions(self) -> pd.DataFrame:
        return self.query("""
           SELECT i.*, a.id AS audit_id,a.final_score,a.raw_score,a.critical_failure,a.evaluator,
             CASE WHEN a.id IS NULL THEN 'Pendente' ELSE 'Avaliado' END AS audit_status
           FROM interactions i LEFT JOIN audits a ON i.id=a.interaction_id AND a.kind='primary'
           ORDER BY occurred_at DESC,id
        """)

    def get_audit(self, interaction_id, kind="primary"):
        with self.connect() as con:
            return self.read_audit(con, interaction_id, kind)

    @staticmethod
    def read_audit(con, interaction_id, kind):
        row = con.execute("SELECT * FROM audits WHERE interaction_id=? AND kind=?", (interaction_id,kind)).fetchone()
        if not row:
            return None
        ratings = con.execute("SELECT criterion,value,evidence FROM ratings WHERE audit_id=?", (row["id"],)).fetchall()
        return {**dict(row), "ratings": {r["criterion"]:r["value"] for r in ratings},
                "evidence": {r["criterion"]:r["evidence"] for r in ratings}}

    def save_audit(self, interaction_id: str, kind: str, evaluator: str, ratings: dict,
                   evidence: dict, feedback: str = "", reviewed_at: str | None = None):
        evaluator = evaluator.strip()
        if not evaluator:
            raise ValueError("Informe o avaliador.")
        if kind not in ("primary","calibration"):
            raise ValueError("Tipo de avaliação inválido.")
        result = score(ratings)
        for c in RUBRIC:
            if ratings[c.key] is not None and ratings[c.key] < 1 and not evidence.get(c.key,"").strip():
                raise ValueError(f"Descreva a evidência para: {c.name}.")
        reviewed_at = reviewed_at or datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self.connect() as con:
            con.execute("BEGIN IMMEDIATE")
            inter = con.execute("SELECT escalation_needed FROM interactions WHERE id=?",(interaction_id,)).fetchone()
            if not inter:
                raise ValueError("Interação inexistente.")
            if (ratings["escalation"] is None) == bool(inter["escalation_needed"]):
                raise ValueError("Escalonamento: aplicabilidade inconsistente com a interação.")
            other = con.execute("SELECT evaluator FROM audits WHERE interaction_id=? AND kind=?",(
                interaction_id,"primary" if kind=="calibration" else "calibration")).fetchone()
            if kind == "calibration" and not other:
                raise ValueError("Registre a avaliação principal antes da calibração.")
            if other and other["evaluator"].strip().casefold()==evaluator.casefold():
                raise ValueError("A calibração exige um segundo avaliador diferente.")
            con.execute("""
                INSERT INTO audits(interaction_id,kind,evaluator,reviewed_at,rubric_version,raw_score,final_score,critical_failure,applicable_weight,feedback)
                VALUES(?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(interaction_id,kind) DO UPDATE SET evaluator=excluded.evaluator,
                  reviewed_at=excluded.reviewed_at,rubric_version=excluded.rubric_version,
                  raw_score=excluded.raw_score,final_score=excluded.final_score,critical_failure=excluded.critical_failure,
                  applicable_weight=excluded.applicable_weight,feedback=excluded.feedback
            """,(interaction_id,kind,evaluator,reviewed_at,RUBRIC_VERSION,result.raw,result.final,int(result.critical_failure),result.applicable_weight,feedback))
            aid=con.execute("SELECT id FROM audits WHERE interaction_id=? AND kind=?",(interaction_id,kind)).fetchone()[0]
            con.execute("DELETE FROM ratings WHERE audit_id=?",(aid,))
            con.executemany("INSERT INTO ratings(audit_id,criterion,value,evidence) VALUES(?,?,?,?)",
               [(aid,c.key,ratings[c.key],evidence.get(c.key,"")) for c in RUBRIC])
        return result

    def all_ratings(self):
        return self.query("""SELECT a.interaction_id,a.kind,a.evaluator,r.criterion,r.value,r.evidence
                             FROM ratings r JOIN audits a ON a.id=r.audit_id""")

    def audits(self):
        return self.query("SELECT * FROM audits ORDER BY reviewed_at DESC")

    def actions(self):
        return self.query("SELECT * FROM actions ORDER BY status='Concluída', due_date,id")

    def add_action(self, criterion,title,hypothesis,measure,owner,due_date,status="Aberta"):
        if criterion not in {c.key for c in RUBRIC}: raise ValueError("Critério inválido.")
        if not all(str(s).strip() for s in (title,hypothesis,measure,owner,due_date)):
            raise ValueError("Preencha os campos do plano.")
        with self.connect() as con:
            con.execute("INSERT INTO actions(criterion,title,hypothesis,measure,owner,due_date,status,created_at) VALUES(?,?,?,?,?,?,?,?)",
                        (criterion,title,hypothesis,measure,owner,str(due_date),status,datetime.now(timezone.utc).isoformat(timespec="seconds")))

    def update_action(self, action_id,status):
        if status not in ("Aberta","Em andamento","Concluída"): raise ValueError("Status inválido.")
        with self.connect() as con:
            con.execute("UPDATE actions SET status=? WHERE id=?",(status,int(action_id)))
