"""Attribution of shadow decisions to forward market observations; descriptive only."""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json,math

SCHEMA="decision-outcome-attribution/0.1.0"
def _utc(v):
 d=datetime.fromisoformat(str(v).replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone-aware timestamp required")
 return d.astimezone(timezone.utc)
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def _finite(v):
 if isinstance(v,bool):return None
 try:n=float(v)
 except (TypeError,ValueError):return None
 return n if math.isfinite(n) else None

def attribute_shadow_decisions(decisions,bars_by_timeframe,*,as_of,horizons=(1,3,5)):
 cutoff=_utc(as_of); records=[]; skipped=[]
 if not isinstance(decisions,list):raise ValueError("decisions must be list")
 for d in decisions:
  if not isinstance(d,dict):continue
  try:stamp=_utc(d.get("as_of"))
  except Exception:skipped.append({"decision_id":d.get("decision_id"),"reason":"INVALID_DECISION_TIMESTAMP"});continue
  if stamp>cutoff:skipped.append({"decision_id":d.get("decision_id"),"reason":"DECISION_AFTER_CUTOFF"});continue
  cls=d.get("classification"); direction=d.get("direction")
  tf=d.get("timeframe")
  if not tf:skipped.append({"decision_id":d.get("decision_id"),"reason":"TIMEFRAME_UNAVAILABLE"});continue
  rows=bars_by_timeframe.get(str(tf),[])
  parsed=[]
  for r in rows:
   try:bt=_utc(r.get("time"))
   except Exception:continue
   if bt<=cutoff and bt>stamp:
    close=_finite(r.get("close"))
    if close is not None and close>0:parsed.append((bt,r,close))
  parsed.sort(key=lambda x:x[0])
  reference=_finite(d.get("reference_price"))
  if reference is None or reference<=0:
   skipped.append({"decision_id":d.get("decision_id"),"reason":"REFERENCE_PRICE_UNAVAILABLE"});continue
  for h in horizons:
   if not isinstance(h,int) or h<1:continue
   if len(parsed)<h:
    records.append({"decision_id":d.get("decision_id"),"decision_as_of":stamp.isoformat(),"classification":cls,"direction":direction,"timeframe":tf,"horizon_bars":h,"status":"IMMATURE","reference_price":reference,"observed_close":None,"directional_change_pct":None,"alignment":None})
    continue
   target=parsed[h-1][2]; change=(target-reference)/reference*100
   align=(change>0 if direction=="BULLISH" else change<0 if direction=="BEARISH" else None)
   records.append({"decision_id":d.get("decision_id"),"decision_as_of":stamp.isoformat(),"classification":cls,"direction":direction,"timeframe":tf,"horizon_bars":h,"status":"MATURE","reference_price":reference,"observed_close":target,"directional_change_pct":round(change,8),"alignment":align,"observed_at":parsed[h-1][0].isoformat(),"descriptive_only":True})
 payload={"schema_version":SCHEMA,"as_of":cutoff.isoformat(),"record_count":len(records),"records":records,"skipped":skipped,"limitations":["Decision classification is not a trade or fill.","Forward price observations do not model execution, fees, spread or slippage.","No causal performance or profitability claim; selection and dependence biases remain.","Only decisions with a valid explicit reference price are scored."],"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 payload["attribution_hash"]=_hash(payload);return payload
