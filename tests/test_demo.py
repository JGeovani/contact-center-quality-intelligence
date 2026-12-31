"""Confere a reprodução dos resultados publicados para a base de demonstração."""
from pathlib import Path

import pandas as pd
import pytest

from ccqi.analytics import kpis
from ccqi.db import Database
from ccqi.scoring import agreement
from ccqi.seed import seed


@pytest.fixture(scope="module")
def demo(tmp_path_factory):
    db = Database(tmp_path_factory.mktemp("ccqi") / "demo.sqlite")
    seed(db)
    return db


def test_published_kpis(demo):
    csv = Path(__file__).resolve().parents[1] / "data" / "demo_kpis.csv"
    expected = pd.read_csv(csv).iloc[0].to_dict()
    assert kpis(demo.interactions()) == pytest.approx(expected, abs=1e-8)


def test_monitoring_denominators(demo):
    audits = demo.audits()
    primary = audits[audits.kind == "primary"]
    second = audits[audits.kind == "calibration"]
    assert len(primary) == primary.interaction_id.nunique() == 260
    assert len(second) == second.interaction_id.nunique() == 53
    assert set(second.interaction_id) <= set(primary.interaction_id)
    assert primary.critical_failure.sum() == 17
    assert kpis(demo.interactions())["qa"] == pytest.approx(primary.final_score.mean())


def test_calibration_example(demo):
    first = demo.get_audit("CC-0024")
    second = demo.get_audit("CC-0024", "calibration")
    assert first["final_score"] == 85
    assert (second["raw_score"], second["final_score"]) == (65, 0)
    a, b = first["ratings"], second["ratings"]
    assert {key for key in a if a[key] != b[key]} == {"security", "escalation"}
    assert a["security"] == 1 and b["security"] == 0
    assert a["empathy"] == b["empathy"] == 0
    comparison = agreement(a, b)
    assert comparison["n"] == 8 and comparison["agreement"] == 75
