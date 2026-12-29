"""Smoke test e fluxo de gravação UI com base isolada."""
from pathlib import Path
from streamlit.testing.v1 import AppTest
from ccqi.db import Database
from ccqi.seed import seed

APP=Path(__file__).resolve().parent.parent/"app.py"

def by_label(items,label):
    return next(x for x in items if x.label==label)

def complete(at, prefix):
    for r in at.radio:
        if r.key and r.key.startswith(prefix):
            r.set_value(1.0)

def test_pages_and_monitoring_flow(tmp_path,monkeypatch):
    db=Database(tmp_path/"ui.sqlite");seed(db,n=45)
    monkeypatch.setenv("CCQI_DB_PATH",str(db.path))
    at=AppTest.from_file(str(APP),default_timeout=30).run()
    assert not at.exception
    at.radio(key="navigation").set_value("Monitoria").run()
    assert not at.exception
    by_label(at.radio,"Fila").set_value("Todos os pendentes").run()
    assert not at.exception
    sid=by_label(at.selectbox,"Interação").value
    assert db.get_audit(sid) is None
    by_label(at.button,"Salvar avaliação").click().run()
    assert at.error and db.get_audit(sid) is None
    complete(at,"primary-")
    by_label(at.button,"Salvar avaliação").click().run()
    assert not at.exception and db.get_audit(sid)["final_score"]==100
    at.radio(key="navigation").set_value("Calibração").run()
    by_label(at.selectbox,"Selecione uma interação avaliada").set_value(sid).run()
    assert not at.exception
    complete(at,"calibration-")
    by_label(at.button,"Salvar avaliação").click().run()
    assert not at.exception
    assert db.get_audit(sid,"calibration") is not None
    assert by_label(at.metric,"Concordância").value=="100,0%"
    at.radio(key="navigation").set_value("Melhoria contínua").run()
    assert not at.exception
    by_label(at.text_input,"O que será feito?").set_value("Revisar registros")
    by_label(at.text_area,"Por quê? Hipótese de causa a validar").set_value("Hipótese: checklist pouco claro")
    by_label(at.text_area,"Como medir o efeito? Indicador e critério de sucesso").set_value("Acompanhar taxa de desvio")
    by_label(at.text_input,"Responsável").set_value("QA teste")
    for label in ["Qual problema foi observado?", "1º porquê", "Onde será aplicado?", "Como será executado?"]:
        by_label(at.text_input,label).set_value("Teste simulado")
    by_label(at.text_area,"Evidências e verificações pendentes").set_value("Registro fictício")
    by_label(at.button,"Registrar ação").click().run()
    assert not at.exception
    assert "Revisar registros" in db.actions().title.tolist()
    at.radio(key="navigation").set_value("Relatórios").run()
    assert not at.exception
