"""Confere a entrada pública e os arquivos gerados antes do download."""
from io import BytesIO
from pathlib import Path

import pandas as pd
from pypdf import PdfReader
import streamlit as st
from streamlit.testing.v1 import AppTest


def test_demo_exports_and_filters(monkeypatch):
    files = {}
    download = st.download_button

    def capture(*args, **kwargs):
        files[kwargs["file_name"]] = kwargs["data"]
        return download(*args, **kwargs)

    monkeypatch.setattr(st, "download_button", capture)
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "demo.py"), default_timeout=30).run()
    assert not app.exception

    def visit(page):
        files.clear()
        app.radio(key="navigation").set_value(page).run()
        assert not app.exception

    def csv(name):
        return pd.read_csv(BytesIO(files[f"ccqi_{name}.csv"]))

    visit("Calibração")
    assert next(m.value for m in app.metric if m.label == "Concordância por item") == "91,24%"
    visit("Relatórios")
    assert len([k for k in files if k.endswith(".csv")]) == 7
    assert all(len(PdfReader(BytesIO(data)).pages) for key, data in files.items() if key.endswith(".pdf"))
    assert any(key.endswith(".pdf") for key in files)
    assert len(csv("interacoes")) == 360
    columns = list(csv("evidencias"))
    pairs = csv("calibracoes")
    assert (len(pairs), pairs.n.sum(), pairs.matches.sum()) == (53, 388, 354)
    case = pairs.set_index("id").loc["CC-0024"]
    assert (case.n, case.matches, case.agreement) == (8, 6, 75)

    for channel, total, audits in [("Chat", 132, 97), ("E-mail", 67, 45)]:
        app.multiselect[0].set_value([channel]).run()
        assert not app.exception
        rows = csv("interacoes")
        assert len(rows) == total and set(rows.channel) == {channel}
        assert rows.audit_id.count() == audits
        assert set(csv("evidencias").interaction_id) == set(rows.loc[rows.audit_id.notna(), "id"])

    app.multiselect[0].set_value([]).run()
    for page in ["Visão geral", "Monitoria", "Calibração", "Melhoria contínua", "Relatórios"]:
        visit(page)
    assert not any(key.endswith(".pdf") for key in files)
    assert csv("evidencias").empty and list(csv("evidencias")) == columns
    assert csv("calibracoes").empty
