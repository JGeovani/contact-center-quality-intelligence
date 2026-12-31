from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from ccqi import improvement as imp
from ccqi.db import Database
from ccqi.plan_ui import EXAMPLE, report
from ccqi.seed import seed


@pytest.fixture
def db(tmp_path):
    db = Database(tmp_path / "test.sqlite")
    seed(db, n=12)
    with db.connect() as con:
        con.executescript(imp.SCHEMA)
    return db


@pytest.fixture
def plan():
    return dict(EXAMPLE, channel="Todos", team="Todos", validation="Em investigação")


def test_edit_legacy(db, plan):
    old = db.actions()
    ident = int(old.iloc[0].id)
    assert imp.save_plan(db, plan, ident) == ident
    assert len(db.actions()) == len(old)
    assert imp.plans(db).set_index("id").loc[ident, "porque_5"] == plan["porque_5"]
    pd.testing.assert_frame_equal(db.actions().query("id != @ident").reset_index(drop=True), old.query("id != @ident").reset_index(drop=True))


@pytest.mark.parametrize("bad", [dict(porque_2=" "), dict(cost=-1), dict(minimum=0),
                                 dict(target=101), dict(applied=None), dict(evidence=" ")])
def test_invalid(db, plan, bad):
    with pytest.raises(ValueError):
        imp.save_plan(db, {**plan, **bad})
    assert len(db.actions()) == 2


def test_window_and_denominators(plan):
    interactions = pd.DataFrame(dict(id=list("abcdefg"), channel=["Chat"]*6+["E-mail"],
        team=["A"]*7, occurred_at=["2026-11-01","2026-11-15","2026-11-16",
        "2026-11-30","2026-12-01","2026-11-18","2026-11-19"]))
    ratings = pd.DataFrame(dict(interaction_id=list("abcdefga"), criterion=["closure"]*8,
        kind=["primary"]*7+["calibration"], value=[0.5, 1, 1, 1, 0, None, 0, 0]))
    plan.update(channel="Chat", minimum=2, target=0)
    x = imp.compare(plan, interactions, ratings)
    assert (x["before_n"], x["after_n"], x["delta_pp"]) == (2, 2, -50)
    assert x["result"] == "Meta atingida"
    plan.update(minimum=3)
    assert imp.compare(plan, interactions, ratings)["result"] == "Amostra insuficiente"
    plan.update(team="B")
    x = imp.compare(plan, interactions, ratings)
    assert x["after_rate"] is None and x["delta_pp"] is None


def test_snapshot(db, plan):
    ident = imp.save_plan(db, plan)
    saved = imp.plans(db).to_dict("records")[0]
    out = imp.compare(saved, db.interactions(), db.all_ratings())
    assert out["result"] == "Amostra insuficiente"
    imp.save_review(db, saved, out, "Coletar nova amostra")
    imp.save_plan(db, dict(plan, target=8), ident)
    assert imp.history(db).iloc[0].target == 12
    assert report(db, db.interactions(), db.all_ratings()).iloc[0].target == 8


def test_guided_demo(tmp_path, monkeypatch):
    monkeypatch.setenv("CCQI_DB_PATH", str(tmp_path / "guided.sqlite"))
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app.py")).run(timeout=15)
    app.radio(key="navigation").set_value("Melhoria contínua").run()
    def find(items, label):
        return next(item for item in items if item.label == label)
    find(app.selectbox,"Criar ou editar").set_value("example").run()
    find(app.button,"Registrar ação").click().run()
    assert not app.exception
    assert find(app.metric,"Antes").value == "16,03%"
    assert find(app.metric,"Depois").value == "17,83%"
    assert any("Meta não atingida" in m.value for m in app.markdown)
    assert any("+1,80 p.p." in m.value for m in app.markdown)
    find(app.text_area,"Interpretação e próximo passo").set_value("Revisar o roteiro")
    find(app.button,"Registrar verificação").click().run()
    assert not app.exception and any("Verificação #1" in e.label for e in app.expander)
    app.radio(key="navigation").set_value("Relatórios").run()
    assert not app.exception


def test_incomplete_period(db, plan):
    plan.update(minimum=1, days=40, applied="2026-11-02")
    out = imp.compare(plan, db.interactions(), db.all_ratings())
    assert out["result"] == "Período incompleto"


def test_critical_first_without_changing_pareto():
    frame = pd.DataFrame({"critical": [False, True, True, True],
                          "nonconformities": [44, 11, 6, 0],
                          "criterion": ["Encerramento", "Procedimento", "Segurança", "Outro"]})
    ranked = imp.priorities(frame)
    assert ranked.nonconformities.tolist() == [11, 6, 44]
    assert frame.nonconformities.tolist() == [44, 11, 6, 0]


@pytest.mark.parametrize("state", ["Validada por evidências", "Refutada"])
def test_conclusion_requires_finding(db, plan, state):
    plan.update(validation=state, finding=" ")
    with pytest.raises(ValueError, match="teste"):
        imp.save_plan(db, plan)
    plan.update(finding="Comparação documentada dos registros e do roteiro.")
    ident = imp.save_plan(db, plan)
    assert imp.plans(db).set_index("id").loc[ident, "finding"] == plan["finding"]


def test_deadlines_do_not_count_closed_as_late():
    from datetime import date
    records = [dict(id=i, due_date=f"2026-12-{day}", title="Revisar", owner="QA", status=status)
               for i, (day, status) in enumerate([(14, "Concluída"), (16, "Aberta"),
                                                  (15, "Em andamento"), (13, "Aberta")])]
    report = imp.deadlines(records, date(2026, 12, 15))
    assert list(report.ID) == [3, 2, 1, 0]
    assert list(report.vencida) == [True, False, False, False]
    assert report.iloc[1]["Prazo da ação"] == "Vence hoje"


def test_target_and_variation_are_independent(plan):
    base = pd.DataFrame(dict(id=list("abcd"), channel=["Chat", "Chat", "Chat", "E-mail"],
        team=["A"]*4, occurred_at=["2026-11-01", "2026-11-15", "2026-11-16", "2026-11-30"]))
    ratings = pd.DataFrame(dict(interaction_id=list("abcd"), criterion=["closure"]*4,
        kind=["primary"]*4, value=[0, 0, 1, 0]))
    plan.update(minimum=2, target=10)
    outcome = imp.compare(plan, base, ratings)
    assert (outcome["trend"], outcome["result"]) == ("Redução", "Meta não atingida")
    assert outcome["after_channels"] == "Chat 1/2 · E-mail 1/2"
    ratings["value"] = [1, 1, 1, 0]
    plan.update(target=50)
    outcome = imp.compare(plan, base, ratings)
    assert (outcome["trend"], outcome["result"]) == ("Aumento", "Meta atingida")
    plan.update(minimum=3)
    assert imp.compare(plan, base, ratings)["trend"] == "Inconclusiva"
