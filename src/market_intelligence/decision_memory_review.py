"""Decision Memory operational review with forecast linkage and no-trade session coverage."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
from .decision_memory import list_decisions,list_no_trade_sessions
SCHEMA="decision-memory-review/0.1.0"

def review_decision_memory(*,root,forecast_root=None,instrument=None):
    base=Path(root); records=list_decisions(base,instrument=instrument,forecast_root=forecast_root)
    sessions=list_no_trade_sessions(base,instrument=instrument,forecast_root=forecast_root)
    decision_types={};risk={};auth={};linked=unlinked=0;refs=set()
    for d in records:
        dt=d.get("decision_type","UNSPECIFIED");decision_types[dt]=decision_types.get(dt,0)+1
        rs=d.get("risk_assessment",{}).get("status","UNSPECIFIED");risk[rs]=risk.get(rs,0)+1
        au=d.get("authorization",{}).get("status","UNSPECIFIED");auth[au]=auth.get(au,0)+1
        fs=d.get("forecast_refs",[])
        if fs:linked+=1
        else:unlinked+=1
        refs.update(x.get("forecast_id") for x in fs if isinstance(x,dict))
    body={"schema_version":SCHEMA,"instrument_filter":instrument,"decision_count":len(records),"no_trade_session_count":len(sessions),
      "decision_type_counts":dict(sorted(decision_types.items())),"risk_status_counts":dict(sorted(risk.items())),
      "authorization_status_counts":dict(sorted(auth.items())),"decisions_with_forecast_refs":linked,
      "decisions_without_forecast_refs":unlinked,"unique_referenced_forecast_ids":len(refs),
      "referenced_forecast_ids":sorted(refs),"status":"READ_ONLY_REVIEW",
      "limitations":["Counts describe immutable records and explicit references, not execution or outcomes.","No causal performance or strategy efficacy is inferred.","No authorization or order execution is produced."],
      "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
    body["review_hash"]=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    return body
