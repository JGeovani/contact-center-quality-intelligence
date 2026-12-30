"""Valida o conteúdo incorporado, as ligações e os controles do relatório sem exigir Windows."""
import base64
import json
import re
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "powerbi"
REPORT = PROJECT / "CCQI.Report" / "definition"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


MODEL = read(PROJECT / "CCQI.SemanticModel/model.bim")["model"]


def extract(name):
    table = next(t for t in MODEL["tables"] if t["name"] == name)
    m = table["partitions"][0]["source"]["expression"]
    chunks = re.findall(r'"([a-zA-Z0-9+/=]+)"', m[1])
    rows = json.loads(base64.b64decode("".join(chunks), validate=True))
    return pd.DataFrame(rows, columns=[c["name"] for c in table["columns"]])


def test_powerbi_kpis():
    f = extract("Atendimentos")
    expected = pd.read_csv(ROOT / "data/demo_kpis.csv").iloc[0].to_dict()
    result = dict(interactions=len(f), audited=f.Nota.count(), coverage=100*f.Nota.notna().mean(),
                  qa=f.Nota.mean(), pass_rate=100*(f.Nota.dropna() >= 90).mean(),
                  critical_rate=100*f.Critica.mean(), csat=100*(f.Satisfacao.dropna() >= 4).mean(),
                  csat_n=f.Satisfacao.count(), sla=100*f.NoPrazo.mean(), fcr=100*f.Resolvido.mean(),
                  aht=f.Segundos.mean()/60)
    assert result == pytest.approx(expected, abs=1e-8)
    assert f.ID.is_unique and f.SegundaNota.count() == 53
    assert f.loc[f.SegundaNota.notna(), "Nota"].mean() == pytest.approx(85.568679245)
    assert f.SegundaNota.mean() == pytest.approx(70.804339623)
    assert f.loc[f.Canal == "Chat", "Nota"].mean() == pytest.approx(86.09, abs=.005)


def test_powerbi_criteria():
    f, items, dim = map(extract, ["Atendimentos", "Itens", "Criterios"])
    assert dim.Chave.is_unique
    assert set(items.Chave) == set(dim.Chave)
    assert set(items.Atendimento) == set(f.loc[f.Nota.notna(), "ID"])
    assert not items.duplicated(["Atendimento", "Chave"]).any()
    assert len(items) == 2080 and items.Desvio.sum() == 211
    assert items.loc[items.Chave == "escalation", "Desvio"].count() == 68
    case = items.query("Atendimento == 'CC-0024'")
    assert case.Acordo.mean() == .75
    assert set(case.loc[case.Acordo == 0, "Chave"]) == {"escalation", "security"}
    assert f.set_index("ID").loc["CC-0024", ["Nota", "SegundaNota"]].tolist() == [85, 0]


def test_powerbi_layout_and_references():
    folder = PROJECT / read(PROJECT / "CCQI.pbip")["artifacts"][0]["report"]["path"]
    modelpath = read(folder / "definition.pbir")["datasetReference"]["byPath"]["path"]
    assert (folder / modelpath / "model.bim").exists()
    fields = {(t["name"], kind, v["name"]) for t in MODEL["tables"]
              for kind, key in [("Column","columns"), ("Measure","measures")] for v in t[key]}
    for page in read(REPORT / "pages/pages.json")["pageOrder"]:
        directory = REPORT / "pages" / page
        meta = read(directory / "page.json")
        boxes = []
        for path in directory.glob("visuals/*/visual.json"):
            visual = read(path)
            assert visual["name"] == path.parent.name
            p = visual["position"]
            x, y, w, h = (p[k] for k in ("x","y","width","height"))
            assert 0 <= x < x+w <= meta["width"] and 0 <= y < y+h <= meta["height"]
            assert all(x+w <= a or x >= b or y+h <= c or y >= d for a,b,c,d in boxes)
            boxes.append((x,x+w,y,y+h))
            for role in visual["visual"].get("query", {}).get("queryState", {}).values():
                for projection in role["projections"]:
                    kind, spec = next(iter(projection["field"].items()))
                    assert (spec["Expression"]["SourceRef"]["Entity"],kind,spec["Property"]) in fields
        assert len(boxes) >= 11


def test_powerbi_labels_and_display():
    dim = extract("Criterios")
    assert dim["Rótulo"].is_unique and dim["Rótulo"].str.len().max() <= 14
    assert dim["Critério"].str.len().max() > 14
    assert read(REPORT / "report.json")["settings"]["locale"] == "pt-BR"
    visuals = [read(p)["visual"] for p in REPORT.glob("pages/*/visuals/*/visual.json")]
    def names(v):
        return [p["nativeQueryRef"] for role in v.get("query", {}).get("queryState", {}).values()
                for p in role["projections"]]
    assert any(v["visualType"] == "clusteredBarChart" and "Rótulo" in names(v) for v in visuals)
    assert any(v["visualType"] == "tableEx" and "Critério" in names(v) for v in visuals)
    cards = {names(v)[0] for v in visuals if v["visualType"] == "card"}
    assert {"Posição da meta", "Diferença dos pares", "Aplicáveis", "Comparáveis"} <= cards


def test_powerbi_signed_differences():
    rows = extract("Atendimentos")
    assert round(rows.Nota.mean() - 90, 2) == -2.17
    assert round(rows.loc[rows.Canal == "E-mail", "Nota"].mean() - 90, 2) == 3.77
    assert round(rows.loc[rows.Canal == "Chat", "Nota"].mean() - 90, 2) == -3.91
    pairs = rows.dropna(subset=["SegundaNota"])
    assert round((pairs.SegundaNota - pairs.Nota).mean(), 2) == -14.76
    case = pairs.set_index("ID").loc["CC-0024"]
    assert case.SegundaNota - case.Nota == -85


def test_powerbi_delivery():
    from zipfile import ZipFile
    with ZipFile(PROJECT / "CCQI-PowerBI.zip") as z:
        assert z.testzip() is None
        assert all(z.read(n) == (PROJECT/n).read_bytes() for n in z.namelist())
        assert z.read("validar.dax").count(b'ROW("Teste"') == 36
        assert not any(".pbi/" in n or n.endswith(".abf") for n in z.namelist())
        assert all(p.relative_to(PROJECT).as_posix() in z.namelist() for p in REPORT.rglob("*.json"))
