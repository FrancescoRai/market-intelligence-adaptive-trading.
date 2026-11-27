"""Fail-closed freshness/coverage gate for data packets."""
from datetime import datetime
SCHEMA="data-freshness-gate/0.1.0"
def _dt(s):
 d=datetime.fromisoformat(str(s).replace("Z","+00:00"))
 if d.tzinfo is None:raise ValueError("timestamps must be timezone-aware")
 return d
def evaluate_freshness(*,sources,as_of,required_sources,max_age_seconds):
 cutoff=_dt(as_of);rows=[];missing=[];stale=[]
 for name in required_sources:
  src=sources.get(name)
  if not isinstance(src,dict):missing.append(name);rows.append({"source":name,"status":"MISSING"});continue
  ts=_dt(src["available_at"]);age=(cutoff-ts).total_seconds()
  status="FUTURE" if age<0 else ("STALE" if age>max_age_seconds.get(name,0) else "FRESH")
  rows.append({"source":name,"status":status,"age_seconds":age,"available_at":ts.isoformat()})
  if status!="FRESH":stale.append(name)
 return {"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"required_sources":list(required_sources),"checks":rows,"missing":missing,"stale_or_future":stale,"passed":not missing and not stale,"execution_authorized":False}
