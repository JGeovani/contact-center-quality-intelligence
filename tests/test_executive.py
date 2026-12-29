from datetime import date
from io import BytesIO
from pathlib import Path

import pandas as pd
import pytest
from pypdf import PdfReader
from streamlit.testing.v1 import AppTest

from ccqi.db import Database
from ccqi.executive import executive_pdf
from ccqi.improvement import save_plan
from ccqi.plan_ui import EXAMPLE, report
from ccqi.seed import seed


@pytest.fixture(scope="module")
def source(tmp_path_factory):
    db = Database(tmp_path_factory.mktemp("executive") / "test.sqlite")
    seed(db)
    frame, ratings = db.interactions(), db.all_ratings()
    initial = report(db, frame, ratings)
    save_plan(db, dict(EXAMPLE, team="Todos", channel="Todos", validation="Em investigação"))
    return frame, ratings, initial, report(db, frame, ratings)


def pages(frame, ratings, plans):
    pdf = executive_pdf(frame, ratings, plans, date(2026, 11, 1), date(2026, 11, 30),
                        sorted(frame.channel.unique()), sorted(frame.team.unique()))
    return [p.extract_text() for p in PdfReader(BytesIO(pdf)).pages]


def test_full_report(source):
    frame, ratings, initial, _ = source
    first, second = pages(frame, ratings, initial)
    assert all(v in first for v in ("87,83%", "2,17 p.p.", "185 de 260", "17 monitorias zeradas"))
    assert all(v in second for v in ("211 ocorrências", "12 de 68", "Prazo 20/12/2026"))
    assert "CC-0024" not in first + second


def test_filtered_scope_and_global_actions(source):
    frame, ratings, _, extended = source
    first, second, third = pages(frame.query("channel == 'Chat'"), ratings, extended)
    assert "86,09%" in first and "E-mail" not in first and "97 monitorias" in first
    assert all(v in second for v in ("Meta não atingida", "16,03%", "17,83%", "Acompanhamento global"))
    assert "#1 " in third


def test_missing_data(source):
    frame, ratings, initial, _ = source
    pending = frame[frame.audit_id.isna()].copy()
    pending["csat"] = None
    first, second = pages(pending, ratings, initial.iloc[:0])
    assert "Sem monitorias" in first and "Sem base" in first
    assert "Nenhum plano" in second and "nan" not in first + second
    with pytest.raises(ValueError):
        pages(frame.iloc[:0], ratings, initial)


def test_all_plans_paginated(source):
    frame, ratings, _, extended = source
    plans = pd.concat([extended]*3, ignore_index=True)
    plans["id"] = range(1, 10)
    plans["title"] = "Texto muito longo " * 100
    output = pages(frame, ratings, plans)
    assert len(output) == 4
    assert all("".join(output).count(f"#{i} ") == 1 for i in range(1, 10))


def test_download_control(tmp_path, monkeypatch):
    monkeypatch.setenv("CCQI_DB_PATH", str(tmp_path / "temp.sqlite"))
    app = AppTest.from_file(str(Path(__file__).parents[1]/"app.py")).run(timeout=15)
    app.radio(key="navigation").set_value("Relatórios").run()
    assert not app.exception
    assert any("PDF" in b.label for b in app.get("download_button"))
    next(x for x in app.multiselect if x.label == "Canal").set_value([]).run()
    assert not app.exception
    assert not any("PDF" in b.label for b in app.get("download_button"))
