from pathlib import Path
from streamlit.testing.v1 import AppTest
from ccqi.overview import balance


def test_balance_limits():
    assert balance(None) == ("Sem monitorias", "neutral")
    assert balance(90) == ("Na meta", "good")
    assert balance(0) == ("90,00 p.p. abaixo", "low")


def test_overview_slices_and_reset():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "demo.py"), default_timeout=30).run()
    for channel, qa, delta in [
        ("Chat", "86,09%", "3,91 p.p. abaixo"),
        ("E-mail", "93,77%", "3,77 p.p. acima"),
        (None, "—", "Sem monitorias"),
    ]:
        app.multiselect(key="channels").set_value([channel] if channel else []).run()
        assert not app.exception
        cards = next(x.value for x in app.markdown if 'class="cc-grid"' in x.value)
        assert qa in cards and delta in cards
    app.multiselect(key="teams").set_value(["Equipe B"]).run()
    next(b for b in app.button if b.label == "Restaurar filtros").click().run()
    assert not app.exception
    assert len(app.multiselect(key="teams").value) == 3
    assert any("87,83%" in m.value and "260 de 360" in m.value for m in app.markdown)
    assert list(app.dataframe[0].value["Equipe"]) == ["Equipe B", "Equipe C", "Equipe A"]
