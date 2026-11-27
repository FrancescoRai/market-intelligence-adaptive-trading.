"""Roll-up evaluator for prior immutable shadow-cycle forecast bundles."""
from __future__ import annotations
import json
from datetime import datetime
from pathlib import Path
from .forecast_outcome_tracker import evaluate_forecast_outcomes

def _utc(value):
 d=datetime.fromisoformat(str(value).replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None: raise ValueError("timezone required")
 return d.astimezone()

def evaluate_saved_shadow_forecasts(*,root,bars_by_timeframe,as_of,instrument=None):
 root=Path(root);reports=[];errors=[]
 cutoff=_utc(as_of)
 if not root.exists():return {"status":"EMPTY","reports":[],"errors":[],"evaluated_total":0,"execution_authorized":False}
 for path in sorted(root.glob("*.json")):
  try:packet=json.loads(path.read_text(encoding="utf-8"))
  except Exception:errors.append({"file":path.name,"reason":"READ_ERROR"});continue
  if instrument and packet.get("instrument")!=instrument:continue
  forecasts=packet.get("conditional_forecasts")
  if not isinstance(forecasts,dict) or not forecasts.get("forecasts"):continue
  try:
   if _utc(packet.get("as_of"))>=cutoff:continue
   report=evaluate_forecast_outcomes(forecasts,bars_by_timeframe=bars_by_timeframe,as_of=cutoff.isoformat())
   reports.append({"packet_hash":packet.get("packet_hash"),"source_file":path.name,"report":report})
  except Exception as e:errors.append({"file":path.name,"reason":type(e).__name__})
 return {"status":"AVAILABLE" if reports else "EMPTY","reports":reports,"errors":errors,"evaluated_total":sum(r["report"].get("evaluated",0) for r in reports),"execution_authorized":False}
