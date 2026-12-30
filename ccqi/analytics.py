"""Indicadores com denominadores explícitos e cálculos reproduzíveis."""
import random
import math
import pandas as pd
from .scoring import RUBRIC, TARGET_QA, agreement

def pct(x,y):
    return None if not y else 100*x/y

def kpis(frame: pd.DataFrame):
    qa=frame[frame.audit_id.notna()]
    answered=frame[frame.csat.notna()]
    n=len(frame); m=len(qa)
    return {"interactions":n,"audited":m,"coverage":pct(m,n),
            "qa":None if not m else qa.final_score.mean(),
            "pass_rate":pct((qa.final_score>=TARGET_QA).sum(),m),
            "critical_rate":pct(qa.critical_failure.sum(),m),
            "csat":pct((answered.csat>=4).sum(),len(answered)),
            "csat_n":len(answered),"sla":pct(frame.sla_met.sum(),n),
            "fcr":pct(frame.fcr.sum(),n),
            "aht":None if not n else frame.duration_seconds.mean()/60}

def pareto(ratings, ids):
    rr=ratings[(ratings.kind=="primary") & ratings.interaction_id.isin(ids)]
    rr=rr[rr.value.notna()]
    out=[]
    for c in RUBRIC:
        subset=rr[rr.criterion==c.key]
        n=len(subset);fail=int((subset.value<1).sum())
        out.append(dict(key=c.key,criterion=c.name,critical=c.critical,applicable=n,nonconformities=fail,rate=pct(fail,n)))
    df=pd.DataFrame(out).sort_values(["nonconformities","criterion"],ascending=[False,True]).reset_index(drop=True)
    total=df.nonconformities.sum()
    df["cumulative_pct"] = 100*df.nonconformities.cumsum()/total if total else 0
    return df

def sample_interactions(frame,n,seed=42, proportional=True):
    """Amostra sem reposição, proporcional ao canal pelo maior resto."""
    n=min(max(0,int(n)),len(frame))
    if n==0: return frame.iloc[0:0].copy()
    if not proportional: return frame.sample(n=n,random_state=int(seed))
    sizes=frame.groupby("channel").size()
    quota={k:n*v/len(frame) for k,v in sizes.items()}
    counts={k:math.floor(v) for k,v in quota.items()}
    for k in sorted(quota,key=lambda k:(-(quota[k]-counts[k]),k))[:n-sum(counts.values())]:
        counts[k]+=1
    rng=random.Random(seed)
    selected=[frame[frame.channel==k].sample(n=c,random_state=rng.randrange(2**32-1)) for k,c in counts.items() if c]
    return pd.concat(selected,ignore_index=True).sort_values(["channel","id"])

def calibration_summary(ratings, ids):
    rr=ratings[ratings.interaction_id.isin(ids)]
    prim=rr[rr.kind=="primary"]; cal=rr[rr.kind=="calibration"]
    paired=prim.merge(cal,on=["interaction_id","criterion"],suffixes=("_primary","_calibration"))
    out=[]
    for ident,g in paired.groupby("interaction_id"):
        p={r.criterion:(None if pd.isna(r.value_primary) else r.value_primary) for r in g.itertuples()}
        c={r.criterion:(None if pd.isna(r.value_calibration) else r.value_calibration) for r in g.itertuples()}
        out.append({"id":ident,**agreement(p,c)})
    return pd.DataFrame(out,columns=["id","n","agreement","kappa","na_disagreement","matches"])
