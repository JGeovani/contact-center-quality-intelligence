from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from ccqi import consensus
from ccqi.db import Database
from ccqi.seed import seed

CASE = "CC-0024"
CHOICES = {"security": (1., "Identidade validada antes da consulta."),
           "escalation": (1., "Histórico anexado ao chamado.")}


def record(db, pair, choices=CHOICES, previous=None):
    return consensus.save(db, CASE, pair, choices, "QA 12", "Tom acusatório", "Reformular", "Revisar em 7 dias", previous)


def test_decisions_keep_both_readings_and_archive_on_revision(tmp_path):
    db = Database(tmp_path / "demo.db")
    seed(db)
    db.initialize()
    def readings():
        return db.get_audit(CASE), db.get_audit(CASE, "calibration")
    pair = readings()
    for bad in [{}, dict(CHOICES, security=(.5, "Parcial")), dict(CHOICES, escalation=(0., " "))]:
        with pytest.raises(ValueError):
            record(db, pair, bad)
    assert not consensus.history(db, CASE)
    assert record(db, pair).final == 85
    with pytest.raises(ValueError):
        record(db, pair)
    assert record(db, pair, dict(CHOICES, security=(0., "Revisar validação")), 1).final == 0
    assert readings() == pair
    rows = consensus.history(db, CASE)
    assert [r["current"] for r in rows] == [1, 0]
    assert len(consensus.export(rows)) == 4
    a = pair[1]
    db.save_audit(CASE, "calibration", a["evaluator"], a["ratings"], a["evidence"], "Nova leitura")
    assert not any(r["current"] for r in consensus.history(db, CASE))
    with pytest.raises(ValueError):
        record(db, pair, previous=2)


def test_decision_form():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "demo.py"), default_timeout=30).run()
    app.radio(key="navigation").set_value("Calibração").run()
    app.selectbox(key="calibration-case").set_value(CASE).run()
    assert not app.exception
    assert any("Segurança e privacidade" in x.value for x in app.error)
    def submit():
        next(b for b in app.button if b.label == "Salvar consenso").click().run()
    submit()
    assert any("Preencha" in x.value for x in app.error)
    for radio in app.radio:
        if radio.label.startswith("Decisão sobre"):
            radio.set_value(1.)
    for widget in [*app.text_input, *app.text_area]:
        if (widget.key or "").startswith("decision-"):
            widget.set_value("Evidência simulada")
    submit()
    assert not app.exception
    assert app.selectbox(key="calibration-case").value == CASE
    metrics = {m.label: m.value for m in app.metric}
    assert metrics["QA de consenso"] == "85,00%" and metrics["QA principal"] == "85,0%"
    assert metrics["QA segunda leitura"] == "0,0%"
