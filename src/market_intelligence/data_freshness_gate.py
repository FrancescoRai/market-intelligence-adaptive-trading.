"""Fail-closed freshness/coverage gate for data packets."""
from datetime import datetime
from math import isfinite
SCHEMA="data-freshness-gate/0.1.1"
def _dt(s):
    d=datetime.fromisoformat(str(s).replace("Z","+00:00"))
    if d.tzinfo is None:raise ValueError("timestamps must be timezone-aware")
    return d
def evaluate_freshness(*,sources,as_of,required_sources,max_age_seconds):
    cutoff=_dt(as_of);rows=[];missing=[];stale=[];config_errors=[]
    if not isinstance(sources,dict):raise ValueError("sources must be a mapping")
    if not isinstance(max_age_seconds,dict):raise ValueError("max_age_seconds must be a mapping")
    for name in required_sources:
        src=sources.get(name);threshold=max_age_seconds.get(name)
        if isinstance(threshold,bool) or not isinstance(threshold,(int,float)) or not isfinite(threshold) or threshold<0:
            config_errors.append(name);rows.append({"source":name,"status":"INVALID_THRESHOLD"});stale.append(name);continue
        if not isinstance(src,dict) or not src.get("available_at"):
            missing.append(name);rows.append({"source":name,"status":"MISSING"});continue
        ts=_dt(src["available_at"]);age=(cutoff-ts).total_seconds()
        status="FUTURE" if age<0 else ("STALE" if age>threshold else "FRESH")
        rows.append({"source":name,"status":status,"age_seconds":age,"available_at":ts.isoformat()})
        if status!="FRESH":stale.append(name)
    return {"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"required_sources":list(required_sources),"checks":rows,"missing":missing,"stale_or_future":stale,"invalid_thresholds":config_errors,"passed":not missing and not stale and not config_errors,"execution_authorized":False,"order_submission_allowed":False}
