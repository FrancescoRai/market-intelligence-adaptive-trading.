"""Cross-artifact scenario/forecast/decision consistency diagnostics."""
from __future__ import annotations
from datetime import datetime,timezone

def _dt(v):
 d=datetime.fromisoformat(v.replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone required")
 return d.astimezone(timezone.utc)
def audit_scenario_forecast_consistency(*,as_of,decisions,scenarios,forecasts):
 cutoff=_dt(as_of);issues=[];visible=[]
 if not all(isinstance(x,list) for x in (decisions,scenarios,forecasts)):raise ValueError("inputs must be lists")
 sm={x.get("scenario_id"):x for x in scenarios if isinstance(x,dict) and x.get("scenario_id")}
 fm={x.get("forecast_id"):x for x in forecasts if isinstance(x,dict) and x.get("forecast_id")}
 for d in decisions:
  if not isinstance(d,dict):issues.append("DECISION_MALFORMED");continue
  try:dt=_dt(d.get("decision_at"))
  except Exception:issues.append("DECISION_TIMESTAMP_INVALID");continue
  if dt>cutoff:continue
  visible.append(d)
  for ref in d.get("forecast_refs",[]):
   fid=ref.get("forecast_id") if isinstance(ref,dict) else None;f=fm.get(fid)
   if not f:issues.append({"type":"FORECAST_LINK_MISSING","decision_id":d.get("decision_id"),"forecast_id":fid});continue
   try:
    if _dt(f["issued_at"])>cutoff:issues.append({"type":"FORECAST_NOT_VISIBLE","forecast_id":fid})
    if _dt(f["issued_at"])>dt:issues.append({"type":"FORECAST_POST_DECISION","forecast_id":fid})
    if _dt(f["information_cutoff"])>_dt(d.get("information_cutoff",d["decision_at"])):issues.append({"type":"PIT_CUTOFF_MISMATCH","forecast_id":fid})
   except Exception:issues.append({"type":"FORECAST_TEMPORAL_FIELDS_INVALID","forecast_id":fid})
   sid=f.get("scenario",{}).get("scenario_id") if isinstance(f.get("scenario"),dict) else None
   if sid and sid not in {x.get("scenario_id") for x in d.get("scenario_refs",[]) if isinstance(x,dict)}:issues.append({"type":"SCENARIO_LINK_MISMATCH","forecast_id":fid,"scenario_id":sid})
 for f in forecasts:
  if not isinstance(f,dict):issues.append("FORECAST_MALFORMED");continue
  try:
   if _dt(f.get("issued_at"))>cutoff:continue
  except Exception:issues.append("FORECAST_TIMESTAMP_INVALID");continue
  sid=f.get("scenario",{}).get("scenario_id") if isinstance(f.get("scenario"),dict) else None
  if sid and sid not in sm:issues.append({"type":"SCENARIO_NOT_IN_SUPPLIED_SET","forecast_id":f.get("forecast_id"),"scenario_id":sid})
 visible_forecasts=0
 for f in forecasts:
  if not isinstance(f,dict):continue
  try:
   if _dt(f.get("issued_at"))<=cutoff:visible_forecasts+=1
  except Exception:pass
 return {"schema_version":"scenario-forecast-consistency/0.1.0","status":"PASS" if not issues else "REVIEW_REQUIRED","as_of":as_of,"visible_decision_count":len(visible),"visible_forecast_count":visible_forecasts,"issues":issues,"execution_authorized":False,"limitations":["Checks supplied records and links only; not a strategy validation or profitability estimate."]}
