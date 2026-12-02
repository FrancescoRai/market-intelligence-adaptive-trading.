"""Roll-up evaluator and descriptive stratification for prior immutable forecasts."""
from __future__ import annotations
import json,hashlib
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
from .forecast_outcome_tracker import evaluate_forecast_outcomes

def _reject_json_constant(value):
 raise ValueError(f"non-standard JSON constant: {value}")


def _reject_duplicate_pairs(pairs):
 result={}
 for key,value in pairs:
  if key in result: raise ValueError(f"duplicate JSON key: {key}")
  result[key]=value
 return result


def _utc(value):
 if not isinstance(value,str) or not value.strip(): raise ValueError("timezone-aware timestamp required")
 d=datetime.fromisoformat(value.replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None: raise ValueError("timezone required")
 return d.astimezone(timezone.utc)

def _stats(rows):
 n=len(rows);inside=sum(bool(x.get("endpoint_inside_forecast_range")) for x in rows)
 errors=[float(x["absolute_error"]) for x in rows if isinstance(x.get("absolute_error"),(int,float))]
 directional=[]
 for x in rows:
  bias=x.get("directional_bias",x.get("bias"))
  delta=x.get("signed_change")
  if bias in {"BULLISH","BEARISH"} and isinstance(delta,(int,float)):
   directional.append((bias=="BULLISH" and delta>0) or (bias=="BEARISH" and delta<0))
 return {"evaluated":n,"endpoint_range_coverage_count":inside,"endpoint_range_coverage_rate":inside/n if n else None,"mean_absolute_error":sum(errors)/len(errors) if errors else None,"directional_observations":len(directional),"directional_endpoint_hit_rate":sum(directional)/len(directional) if directional else None,"disclaimer":"Descriptive retrospective statistics; overlapping forecasts, costs and selection bias are not corrected."}

def evaluate_saved_shadow_forecasts(*,root,bars_by_timeframe,as_of,instrument=None):
 root=Path(root);reports=[];errors=[];groups=defaultdict(list)
 cutoff=_utc(as_of)
 if not root.exists():return {"status":"EMPTY","reports":[],"errors":[],"evaluated_total":0,"stratified_summary":[],"execution_authorized":False}
 for path in sorted(root.glob("*.json")):
  try:
   packet=json.loads(path.read_text(encoding="utf-8"),parse_constant=_reject_json_constant,object_pairs_hook=_reject_duplicate_pairs)
   if not isinstance(packet,dict): raise ValueError("packet root must be an object")
  except (OSError,ValueError,json.JSONDecodeError) as exc:
   errors.append({"file":path.name,"reason":"INVALID_OR_UNREADABLE_PACKET","error_type":type(exc).__name__});continue
  if instrument and packet.get("instrument")!=instrument:continue
  forecasts=packet.get("conditional_forecasts")
  if not isinstance(forecasts,dict) or not forecasts.get("forecasts"):continue
  try:
   if _utc(packet.get("as_of"))>=cutoff:continue
   report=evaluate_forecast_outcomes(forecasts,bars_by_timeframe=bars_by_timeframe,as_of=cutoff.isoformat())
   reports.append({"packet_hash":packet.get("packet_hash"),"source_file":path.name,"report":report})
   meta={f.get("forecast_id"):f for f in forecasts.get("forecasts",[])}
   for result in report.get("results",[]):
    if result.get("status")!="EVALUATED":continue
    f=meta.get(result.get("forecast_id"),{})
    for key,val in (("timeframe",f.get("timeframe","UNKNOWN")),("horizon",f.get("horizon","UNKNOWN")),("regime",f.get("regime","UNKNOWN")),("bias",f.get("directional_bias","UNKNOWN"))):
     result[key]=val
    groups[(result.get("timeframe"),result.get("horizon"),result.get("regime"),result.get("bias"))].append(result)
  except Exception as e:errors.append({"file":path.name,"reason":type(e).__name__})
 strat=[{"timeframe":k[0],"horizon":k[1],"regime":k[2],"bias":k[3],**_stats(v)} for k,v in sorted(groups.items())]
 body={"status":"AVAILABLE" if reports else "EMPTY","reports":reports,"errors":errors,"evaluated_total":sum(r["report"].get("evaluated",0) for r in reports),"stratified_summary":strat,"execution_authorized":False}
 body["rollup_hash"]=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
 return body
