import pytest
import pandas as pd
from ccqi.scoring import RUBRIC,score,agreement
from ccqi.db import Database
from ccqi.seed import seed
from ccqi.analytics import kpis,pareto,sample_interactions,calibration_summary

@pytest.fixture
def all_pass():
    return {c.key:1.0 for c in RUBRIC}

def test_weights_total():
    assert sum(c.weight for c in RUBRIC)==100

def test_perfect(all_pass):
    assert score(all_pass).final==100

def test_n_a_excludes_weight(all_pass):
    all_pass["escalation"]=None
    s=score(all_pass)
    assert s.applicable_weight==95 and s.final==100
    all_pass["documentation"]=0.
    assert score(all_pass).raw==round(85/95*100,2)

def test_partial_weight(all_pass):
    all_pass["documentation"]=.5
    assert score(all_pass).final==95

def test_critical_gate(all_pass):
    all_pass["security"]=0.
    s=score(all_pass)
    assert s.raw==85 and s.final==0 and s.critical_failure

def test_critical_partial_rejected(all_pass):
    all_pass["sop"]=.5
    with pytest.raises(ValueError):score(all_pass)

def test_invalid_na(all_pass):
    all_pass["security"]=None
    with pytest.raises(ValueError):score(all_pass)

def test_unknown_criterion(all_pass):
    all_pass["bad"]=1.
    with pytest.raises(ValueError):score(all_pass)

def test_calibration_perfect_mixed(all_pass):
    all_pass["documentation"]=.5
    x=agreement(all_pass,all_pass)
    assert x["agreement"]==100 and x["kappa"]==1

def test_kappa_degenerate(all_pass):
    assert agreement(all_pass,all_pass)["kappa"] is None

def test_applicability_difference(all_pass):
    other=all_pass.copy();other["escalation"]=None
    s=agreement(all_pass,other)
    assert s["na_disagreement"]==1 and s["n"]==7

@pytest.fixture
def db(tmp_path):
    d=Database(tmp_path/"demo.sqlite")
    seed(d,n=40)
    return d

def test_seed_idempotent(db):
    before=db.interactions()
    seed(db,n=80)
    assert len(db.interactions())==len(before)==40

def test_save_primary_and_second(db,all_pass):
    row=db.interactions().iloc[0]
    if not row.escalation_needed:all_pass["escalation"]=None
    old=db.get_audit(row.id,"primary")
    second=db.get_audit(row.id,"calibration")
    evaluator="QA teste A"
    before=len(db.audits())
    db.save_audit(row.id,"primary",evaluator,all_pass,{},"Bom atendimento")
    assert db.get_audit(row.id)["feedback"]=="Bom atendimento"
    db.save_audit(row.id,"calibration","QA teste B",all_pass,{},"Segunda leitura")
    assert db.get_audit(row.id,"calibration")["final_score"]==100
    assert len(db.audits())==before+int(old is None)+int(second is None)
    assert len(db.interactions())==40

def test_evidence_required(db,all_pass):
    row=db.interactions().iloc[0]
    if not row.escalation_needed:all_pass["escalation"]=None
    all_pass["documentation"]=0.
    with pytest.raises(ValueError,match="evidência"):db.save_audit(row.id,"primary","QA teste",all_pass,{})

def test_same_evaluator_rejected(db,all_pass):
    row=db.interactions().iloc[0]
    if not row.escalation_needed:all_pass["escalation"]=None
    db.save_audit(row.id,"primary","QA teste A",all_pass,{})
    with pytest.raises(ValueError):db.save_audit(row.id,"calibration","qa teste a",all_pass,{})

def test_calibration_without_primary(db,all_pass):
    row=db.interactions().query("audit_status=='Pendente'").iloc[0]
    if not row.escalation_needed:all_pass["escalation"]=None
    with pytest.raises(ValueError,match="principal"):db.save_audit(row.id,"calibration","QA teste",all_pass,{})

def test_sample_proportional(db):
    f=db.interactions()
    a=sample_interactions(f,12,42)
    b=sample_interactions(f,12,42)
    assert len(a)==len(a.id.unique())==12
    assert a.id.tolist()==b.id.tolist()
    for ch,n in f.groupby("channel").size().items():
        assert abs((a.channel==ch).sum()-12*n/len(f))<1

def test_empty_indicators(db):
    k=kpis(db.interactions().iloc[:0])
    assert k["qa"] is None and k["coverage"] is None

def test_pareto_denominator(db):
    f=db.interactions();p=pareto(db.all_ratings(),f.id)
    assert (p.nonconformities<=p.applicable).all()
    if p.nonconformities.sum():assert abs(p.cumulative_pct.iloc[-1]-100)<1e-6

def test_calibrations_do_not_double_kpi(db):
    f=db.interactions();k=kpis(f)
    assert len(f)==40
    assert k["audited"]==len(db.audits().query("kind=='primary'"))
    assert len(calibration_summary(db.all_ratings(),f.id))==len(db.audits().query("kind=='calibration'"))

def test_action(db):
    db.add_action("documentation","Melhorar","Hipótese","Medir","Responsável","2027-01-10")
    a=db.actions().query("title=='Melhorar'").iloc[0]
    db.update_action(a.id,"Concluída")
    assert db.actions().query("title=='Melhorar'").iloc[0].status=="Concluída"

def test_feedback_uses_only_recorded_evidence(all_pass):
    from ccqi.scoring import feedback_suggestion
    all_pass["documentation"]=.5
    r=feedback_suggestion(all_pass,{"documentation":"Faltou motivo no registro."})
    assert len(r)==1 and r[0]["observation"]=="Faltou motivo no registro."
    assert not r[0]["critical"]

def test_citations_are_verbatim(db):
    f=db.interactions().set_index("id")
    for row in db.all_ratings().itertuples():
        if row.value<1:
            case=f.loc[row.interaction_id]
            assert row.evidence and row.evidence in case.transcript+" "+case.record

def test_independent_sop_and_accuracy_evidence(all_pass):
    from ccqi.scenarios import render_case
    all_pass.update(sop=0,accuracy=0,escalation=None)
    text,record=render_case("Status de entrega","Onde está?","Chat",all_pass)
    assert "cancelar" in text and "24 horas" in text
