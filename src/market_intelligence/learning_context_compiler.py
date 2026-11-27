"""Cutoff-safe learning context compiler from the immutable Forecast Ledger."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib, json
from pathlib import Path
from .forecast_ledger import list_forecasts, load_outcomes

def _utc(v):
 d=datetime.fromisoformat(v.replace("Z","+00:00"))
 if d.tzinfo is None: raise ValueError("timestamp must be timezone-aware")
 return d.astimezone(timezone.utc)

def build_learning_context(root, *, instrument:str, as_of:str, limit:int=250):
 cutoff=_utc(as_of); records=[]; outcomes=[]; excluded=0; no_trade=[]
 forecasts=list_forecasts(root)
 for f in forecasts:
  if f.get("instrument","").upper()!=instrument.upper(): continue
  try:
   if _utc(f["information_cutoff"])>cutoff or _utc(f["issued_at"])>cutoff: excluded+=1; continue
  except Exception: excluded+=1; continue
  records.append(f)
  if f.get("record_type")=="NO_TRADE": no_trade.append({"forecast_id":f["forecast_id"],"issued_at":f["issued_at"],"cutoff":f["information_cutoff"],"reason":f.get("no_trade_reason"),"methodology_versions":f.get("methodology_versions",{})})
  for o in load_outcomes(root,f["forecast_id"]):
   try:
    if _utc(o["evaluated_at"])>cutoff: excluded+=1; continue
   except Exception: excluded+=1; continue
   outcomes.append({"forecast":f,"outcome":o})
 by_method={}
 for item in outcomes:
  f=item["forecast"]; o=item["outcome"]; meth=f.get("methodology_versions") or {"methodology":"UNSPECIFIED"}
  result=o.get("result",{}); met=result.get("threshold_condition_met")
  status="SUCCESS" if met is True else "FAILURE" if met is False else "INCONCLUSIVE"
  evaluated=o.get("evaluated_at")
  for key,val in (meth.items() if isinstance(meth,dict) else [("methodology","UNSPECIFIED")]):
   pass
  method_name=(meth.get("methodology") or meth.get("primary") or "UNSPECIFIED") if isinstance(meth,dict) else "UNSPECIFIED"
  timeframe=f.get("timeframe","UNKNOWN"); bucket=by_method.setdefault((method_name,timeframe),{"success":0,"failure":0,"inconclusive":0,"records":[]})
  bucket[status.lower()]+=1; bucket["records"].append({"forecast_id":f["forecast_id"],"evaluated_at":evaluated,"outcome_id":o.get("outcome_id"),"outcome_status":o.get("outcome_status"),"threshold_condition_met":met})
 summaries=[]
 for (method,timeframe),b in sorted(by_method.items()):
  den=b["success"]+b["failure"]
  summaries.append({"methodology":method,"timeframe":timeframe,"success":b["success"],"failure":b["failure"],"inconclusive":b["inconclusive"],"decisive_sample":den,"descriptive_success_rate":b["success"]/den if den else None,"examples":b["records"][-20:]})
 payload={"schema_version":"learning-context/0.1.0","instrument":instrument.upper(),"as_of":as_of,"eligible_forecasts":len(records),"eligible_evaluations":len(outcomes),"excluded_records":excluded,"methodology_summary":summaries,"closed_no_trade_decisions":no_trade[-limit:],"recent_evaluations":outcomes[-limit:],"semantics":"Historical context only; no rule modification, causal claim, optimization or execution authorization."}
 payload["context_hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
 return payload
