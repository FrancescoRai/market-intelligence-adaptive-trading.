"""Regime-stratified descriptive cohorts over scenario attribution records."""
from __future__ import annotations
import hashlib,json
from collections import defaultdict

SCHEMA="scenario-regime-cohorts/0.1.0"
def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def summarize_regime_cohorts(attribution, *, regime_by_timeframe=None):
    regime_by_timeframe=regime_by_timeframe or {}
    rows=attribution.get("records",[]) if isinstance(attribution,dict) else []
    buckets=defaultdict(lambda:{"n":0,"aligned":0,"sum_change":0.0,"missing_regime":0})
    for r in rows:
        tf=str(r.get("timeframe","UNKNOWN")); regime=regime_by_timeframe.get(tf)
        regime=str(regime or "REGIME_UNAVAILABLE")
        key=(tf,str(r.get("horizon_bars","UNKNOWN")),str(r.get("direction","UNKNOWN")),regime)
        b=buckets[key]; b["n"]+=1
        aligned=r.get("directional_alignment")
        if aligned is True:b["aligned"]+=1
        change=r.get("directional_change_pct")
        if isinstance(change,(int,float)) and not isinstance(change,bool):b["sum_change"]+=change
        if regime=="REGIME_UNAVAILABLE":b["missing_regime"]+=1
    result=[]
    for (tf,horizon,direction,regime),b in sorted(buckets.items()):
        n=b["n"]
        result.append({"timeframe":tf,"horizon_bars":horizon,"direction":direction,"regime":regime,"sample_count":n,"alignment_rate":b["aligned"]/n if n else None,"mean_directional_change_pct":b["sum_change"]/n if n else None,"regime_missing_count":b["missing_regime"],"intervals_suppressed":True})
    payload={"schema_version":SCHEMA,"cohort_count":len(result),"cohorts":result,"interpretation":"DESCRIPTIVE_ONLY","limitations":["Regime labels are supplied externally and may be unavailable or misclassified.","Cohorts are not adjusted for selection, dependence, costs, or non-stationarity.","No probabilities, profitability claims or execution decisions."]}
    payload["cohort_hash"]=_hash(payload);return payload
