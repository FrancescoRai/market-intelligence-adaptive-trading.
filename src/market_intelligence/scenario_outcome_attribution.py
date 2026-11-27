"""Causal, descriptive retrospective attribution for scenario directional hypotheses."""
from __future__ import annotations
from datetime import datetime,timezone,timedelta
import hashlib,json,math
TF_SECONDS={"M1":60,"M5":300,"M15":900,"M30":1800,"H1":3600,"H4":14400,"D1":86400,"W1":604800}
HORIZON={"1_BAR":1,"3_BARS":3,"5_BARS":5,"10_BARS":10}
def _utc(v):
 d=datetime.fromisoformat(str(v).replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone required")
 return d.astimezone(timezone.utc)
def _hash(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def attribute_scenario_outcomes(scenarios,bars_by_timeframe,*,as_of,horizons=("1_BAR","3_BARS","5_BARS")):
 cutoff=_utc(as_of)
 if not isinstance(scenarios,dict) or scenarios.get("schema_version")!="conditional-scenarios/0.1.0":raise ValueError("scenario schema mismatch")
 if _utc(scenarios.get("as_of"))>cutoff:raise ValueError("scenario bundle exceeds cutoff")
 rows=[]
 for s in scenarios.get("candidates",[]):
  tf=s.get("timeframe"); direction=s.get("direction"); sign=1 if direction=="BULLISH" else -1 if direction=="BEARISH" else 0
  if not sign or tf not in TF_SECONDS:continue
  try: ref=_utc(s["as_of"])
  except Exception:continue
  bars=[];seen=set()
  for b in bars_by_timeframe.get(tf,[]):
   try:dt=_utc(b["time"])
   except Exception:continue
   if dt>ref and dt+timedelta(seconds=TF_SECONDS[tf])<=cutoff and dt not in seen:seen.add(dt);bars.append(b)
  bars.sort(key=lambda x:_utc(x["time"]))
  for horizon in horizons:
   n=HORIZON.get(horizon)
   if not n:continue
   if len(bars)<n:rows.append({"scenario_id":s.get("scenario_id"),"timeframe":tf,"horizon":horizon,"status":"NOT_MATURE","observed_closed_bars":len(bars),"required":n});continue
   window=bars[:n]
   try:
    reference=float(s["evidence"][0].get("quantitative_context",{}).get("close",s.get("reference_price")))
    close=float(window[-1]["close"]);high=max(float(x["high"]) for x in window);low=min(float(x["low"]) for x in window)
    if not all(math.isfinite(x) for x in (reference,close,high,low)) or high<low:raise ValueError()
   except Exception:
    rows.append({"scenario_id":s.get("scenario_id"),"timeframe":tf,"horizon":horizon,"status":"INVALID_DATA"});continue
   delta=close-reference;score=sign*delta;result={"scenario_id":s.get("scenario_id"),"timeframe":tf,"direction":direction,"horizon":horizon,"status":"EVALUATED","reference_price":reference,"endpoint_close":close,"signed_change":delta,"directional_change":score,"directional_endpoint_alignment":score>0,"observed_high":high,"observed_low":low,"endpoint_time":window[-1].get("time"),"as_of":cutoff.isoformat(),"method":"CLOSED_BAR_FORWARD","probability":None,"execution_authorized":False}
   result["attribution_id"]="ATTR-"+_hash(result)[:20];rows.append(result)
 summary={}
 for key in sorted(set((r.get("timeframe"),r.get("horizon"),r.get("direction")) for r in rows if r.get("status")=="EVALUATED")):
  group=[r for r in rows if r.get("status")=="EVALUATED" and (r.get("timeframe"),r.get("horizon"),r.get("direction"))==key]
  summary["|".join(key)]={"n":len(group),"directional_alignment_rate":sum(r["directional_endpoint_alignment"] for r in group)/len(group),"mean_directional_change":sum(r["directional_change"] for r in group)/len(group),"classification":"DESCRIPTIVE_ONLY"}
 result={"schema_version":"scenario-outcome-attribution/0.1.0","as_of":cutoff.isoformat(),"results":rows,"summary_by_timeframe_horizon_direction":summary,"limitations":["Scenarios are evaluated from their issuance reference using closed bars; no execution/fills, spread, slippage or costs are modeled.","Endpoint directional alignment is descriptive and not predictive skill, calibration, or profitability.","Only matured windows and cutoff-closed bars are evaluated."],"execution_authorized":False,"order_submission_allowed":False}
 result["attribution_hash"]=_hash(result);return result
