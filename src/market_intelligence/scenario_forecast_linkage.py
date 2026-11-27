"""Causal association layer between scenario hypotheses and forecast envelopes."""
from __future__ import annotations
import hashlib,json
from datetime import datetime,timezone

def _utc(v):
 if not isinstance(v,str):raise ValueError("timestamp text required")
 d=datetime.fromisoformat(v.replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone required")
 return d.astimezone(timezone.utc)
def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def _lifecycle_status(record):
 if not isinstance(record,dict):return "UNKNOWN"
 if isinstance(record.get("outcome"),dict):return str(record["outcome"].get("status","UNKNOWN"))
 return str(record.get("status","UNKNOWN"))

def link_scenarios_to_forecasts(scenarios,forecasts,lifecycle_by_scenario=None,*,as_of):
 """Link by timeframe and causal availability, without asserting forecast accuracy."""
 cutoff=_utc(as_of);lifecycle_by_scenario=lifecycle_by_scenario or {}
 if not isinstance(scenarios,dict) or scenarios.get("schema_version")!="conditional-scenarios/0.1.0":raise ValueError("scenario schema mismatch")
 if not isinstance(forecasts,dict) or forecasts.get("schema_version")!="conditional-forecasts/0.1.0":raise ValueError("forecast schema mismatch")
 if _utc(scenarios.get("as_of"))>cutoff or _utc(forecasts.get("as_of"))>cutoff:raise ValueError("bundle exceeds cutoff")
 valid=[];excluded_forecasts={"INVALID_RECORD":0,"MISSING_AVAILABLE_AT":0,"FUTURE_AVAILABLE":0,"INVALID_TIMESTAMP":0};seen=set()
 for f in forecasts.get("forecasts",[]):
  if not isinstance(f,dict):excluded_forecasts["INVALID_RECORD"]+=1;continue
  fid=str(f.get("forecast_id",""))
  if not fid or fid in seen:excluded_forecasts["INVALID_RECORD"]+=1;continue
  seen.add(fid)
  if not f.get("available_at"):excluded_forecasts["MISSING_AVAILABLE_AT"]+=1;continue
  try:
   issued=_utc(f.get("issued_at"));available=_utc(f.get("available_at"))
   if issued>cutoff or available>cutoff:excluded_forecasts["FUTURE_AVAILABLE"]+=1;continue
   if available<issued:excluded_forecasts["INVALID_TIMESTAMP"]+=1;continue
   valid.append(f)
  except (TypeError,ValueError):excluded_forecasts["INVALID_TIMESTAMP"]+=1;continue
 links=[]
 for s in scenarios.get("candidates",[]):
  if not isinstance(s,dict):continue
  sid=str(s.get("scenario_id",""))
  if not sid:continue
  state=_lifecycle_status(lifecycle_by_scenario.get(sid,{}))
  same_tf=[f for f in valid if f.get("timeframe")==s.get("timeframe")]
  excluded=state in {"INVALIDATED","EXPIRED","ERROR"};associations=[]
  for f in same_tf:
   bias=f.get("directional_bias")
   comparison="NOT_COMPARABLE" if s.get("direction") not in {"BULLISH","BEARISH"} or bias not in {"BULLISH","BEARISH"} else "ALIGNED" if s.get("direction")==bias else "OPPOSED"
   associations.append({"forecast_id":f.get("forecast_id"),"horizon":f.get("horizon"),"forecast_bias":bias,"scenario_direction":s.get("direction"),"directional_comparison":comparison,"range_reference":f.get("conditional_range"),"forecast_not_probability":True})
  links.append({"scenario_id":sid,"timeframe":s.get("timeframe"),"scenario_lifecycle_status":state,"scenario_excluded_from_review":excluded,"forecast_associations":associations,"association_count":len(associations),"status":"LIFECYCLE_EXCLUDED" if excluded else "LINKED" if associations else "NO_MATCHING_FORECAST","interpretation":"Association only; no forecast validation, confidence or execution permission."})
 result={"schema_version":"scenario-forecast-linkage/0.2.0","as_of":cutoff.isoformat(),"scenario_count":len(links),"linked_count":sum(x["association_count"]>0 for x in links),"links":links,"forecast_exclusion_counts":excluded_forecasts,"limitations":["Forecasts lacking explicit available_at are excluded to preserve point-in-time availability.","Forecast envelopes are not probabilities or targets.","Same-timeframe association is not causal validation of forecast quality.","Lifecycle exclusion is linkage only and does not authorize trading."],"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 result["linkage_hash"]=_hash(result);return result
