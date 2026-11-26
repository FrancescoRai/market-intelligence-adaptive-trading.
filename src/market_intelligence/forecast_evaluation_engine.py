"""Cutoff-aware descriptive forecast evaluation, never profitability or execution advice."""
from __future__ import annotations
from collections import Counter,defaultdict
from datetime import datetime,timezone
import json
from .forecast_ledger import list_forecasts,load_outcomes

_SUCCESS={"CONFIRMED","CONDITION_MET"}
_FAILURE={"INVALIDATED","CONDITION_NOT_MET"}
_UNRESOLVED={"MIXED","INDETERMINATE","EXPIRED"}

def _dt(s):
 d=datetime.fromisoformat(s.replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timestamp must be timezone aware")
 return d.astimezone(timezone.utc)
def _key(d):return json.dumps(d,sort_keys=True,separators=(",",":"),ensure_ascii=False)

def build_evaluation_report(root,*,as_of=None,instrument=None,timeframe=None,model_version=None):
 cutoff=_dt(as_of) if as_of else None
 selected=[f for f in list_forecasts(root) if f.get("record_type")=="FORECAST"
  and (cutoff is None or _dt(f["issued_at"])<=cutoff)
  and (instrument is None or f["instrument"].upper()==instrument.upper())
  and (timeframe is None or f["timeframe"].upper()==timeframe.upper())
  and (model_version is None or f["model_version"]==model_version)]
 rows=[];counts=Counter();groups=defaultdict(Counter)
 for f in selected:
  outcomes=[o for o in load_outcomes(root,f["forecast_id"]) if cutoff is None or _dt(o["evaluated_at"])<=cutoff]
  outcomes.sort(key=lambda o:(_dt(o["evaluated_at"]),o["outcome_id"]))
  o=outcomes[-1] if outcomes else None;status=o["outcome_status"] if o else "NO_OUTCOME"
  category="SUCCESS" if status in _SUCCESS else "FAILURE" if status in _FAILURE else "UNRESOLVED"
  counts[category]+=1
  context=f.get("context_labels",{});method=f.get("methodology_versions",{})
  dims={"instrument":f["instrument"],"timeframe":f["timeframe"],"model_version":f["model_version"],"hypothesis":f.get("scenario",{}).get("hypothesis"),"methodology_versions":method,"context_labels":context}
  g=groups[_key(dims)];g[category]+=1;g["TOTAL"]+=1
  rows.append({"forecast_id":f["forecast_id"],"instrument":f["instrument"],"timeframe":f["timeframe"],"model_version":f["model_version"],"hypothesis":f.get("scenario",{}).get("hypothesis"),"status":status,"classification":category,"issued_at":f["issued_at"],"horizon_end_at":f["horizon_end_at"],"evaluated_at":o.get("evaluated_at") if o else None,"outcome_id":o.get("outcome_id") if o else None,"dimensions":dims})
 resolved=counts["SUCCESS"]+counts["FAILURE"]
 return {"schema_version":"cutoff-aware-forecast-evaluation/0.1.0","as_of":cutoff.isoformat().replace("+00:00","Z") if cutoff else None,"filters":{"instrument":instrument,"timeframe":timeframe,"model_version":model_version},"summary":{"forecast_count":len(selected),"resolved_count":resolved,"success_count":counts["SUCCESS"],"failure_count":counts["FAILURE"],"unresolved_count":counts["UNRESOLVED"],"no_outcome_count":sum(1 for r in rows if r["status"]=="NO_OUTCOME"),"resolution_coverage":resolved/len(selected) if selected else None,"success_rate":counts["SUCCESS"]/resolved if resolved else None,"failure_rate":counts["FAILURE"]/resolved if resolved else None},"cohorts":[{"dimensions":json.loads(k),"total":v["TOTAL"],"success":v["SUCCESS"],"failure":v["FAILURE"],"unresolved":v["UNRESOLVED"],"success_rate":v["SUCCESS"]/(v["SUCCESS"]+v["FAILURE"]) if v["SUCCESS"]+v["FAILURE"] else None} for k,v in sorted(groups.items())],"records":rows,"limitations":["Descriptive outcome-status evaluation, not profitability, expectancy, or causal proof.","Only forecasts issued and outcomes evaluated at or before as_of are visible.","Unresolved and no-outcome records are retained separately; they are not silently counted as failures.","No execution authorization or trading action is produced."]}
