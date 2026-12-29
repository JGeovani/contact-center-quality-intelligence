from pathlib import Path

from streamlit.testing.v1 import AppTest

from ccqi.db import Database


def test_public_sessions_are_isolated(tmp_path, monkeypatch):
    local_path = tmp_path / "local.sqlite"
    monkeypatch.setenv("CCQI_DB_PATH", str(local_path))
    entry = Path(__file__).resolve().parents[1] / "demo.py"

    def session_db(app):
        assert not app.exception
        return Database(Path(app.session_state["_demo_directory"].name) / "demo.sqlite")

    first = AppTest.from_file(str(entry)).run(timeout=20)
    one = session_db(first)
    with one.connect() as con:
        con.execute("UPDATE interactions SET agent='Teste' WHERE id='CC-0024'")
    first.run(timeout=20)
    assert session_db(first).path == one.path
    second = AppTest.from_file(str(entry)).run(timeout=20)
    two = session_db(second)
    assert one.path != two.path
    assert one.interactions().set_index("id").loc["CC-0024", "agent"] == "Teste"
    assert two.interactions().set_index("id").loc["CC-0024", "agent"] != "Teste"
    assert not local_path.exists()
