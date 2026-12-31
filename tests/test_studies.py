from pathlib import Path
from streamlit.testing.v1 import AppTest
from ccqi.studies import evidence, studies


def test_reference_cases():
    assert [int(t.split(".")[0]) for t in studies()] == [1, 2, 3, 4, 5]
    all_rows, critical, team, pair, closure = map(evidence, range(1, 6))
    assert len(all_rows) == all_rows.Atendimento.nunique() == 260
    assert round(all_rows["QA bruto (%)"].mean(), 2) == 92.79
    assert round(all_rows["QA final (%)"].mean(), 2) == 87.83
    assert (all_rows["QA final (%)"] < 90).sum() == 75
    assert critical.Canal.value_counts().to_dict() == {"Telefone":9, "Chat":8}
    assert (critical["Segurança e privacidade"] == "Não conforme").sum() == 6
    assert (critical["Procedimento e solução"] == "Não conforme").sum() == 11
    assert len(team) == 88 and round(team["QA final (%)"].mean(), 2) == 85.43
    calls = team[team.Canal == "Telefone"]
    assert (len(calls), (calls["QA final (%)"] < 90).sum(), (calls["Falha crítica"] == "Sim").sum()) == (43,15,5)
    assert len(pair) == 8 and set(pair.loc[pair.Divergência == "Sim", "Critério"]) == {
        "Segurança e privacidade", "Escalonamento adequado"}
    assert closure.groupby("Período").size().tolist() == [131,129]
    errors = closure[closure.Encerramento != "Conforme"]
    assert errors.groupby(["Período", "Canal"]).size().to_dict() == {
        ("Antes","Chat"):9, ("Antes","Telefone"):9, ("Antes","E-mail"):3,
        ("Depois","Chat"):7, ("Depois","Telefone"):9, ("Depois","E-mail"):7}


def test_studies_ignore_filters_and_preserve_selection():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "demo.py"), default_timeout=30).run()
    app.multiselect(key="channels").set_value(["Chat"]).run()
    app.radio(key="navigation").set_value("Estudos de caso").run()
    for title, size in zip(studies(), [260,17,88,8,260]):
        app.radio(key="study").set_value(title).run()
        assert not app.exception and app.multiselect(key="channels").disabled
        assert len(app.dataframe[0].value) == size
    app.radio(key="navigation").set_value("Visão geral").run()
    assert app.multiselect(key="channels").value == ["Chat"]
