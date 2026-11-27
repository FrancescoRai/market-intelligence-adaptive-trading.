"""Structural, temporal and safety validation for candidate decision packets."""
from datetime import datetime
from math import isfinite
SCHEMA="decision-packet-validator/0.1.1"
REQUIRED=("instrument","as_of","data_quality","risk","scenarios","decision")
def _aware(value):
 try:
  d=datetime.fromisoformat(str(value).replace("Z","+00:00"))
  return d.tzinfo is not None
 except (TypeError,ValueError):return False
def validate_decision_packet(packet):
 errors=[];warnings=[]
 if not isinstance(packet,dict):return {"schema_version":SCHEMA,"valid":False,"errors":["packet must be object"],"execution_authorized":False,"order_submission_allowed":False}
 for k in REQUIRED:
  if k not in packet:errors.append("missing:"+k)
 if packet.get("decision") not in ("LONG","SHORT","NO_TRADE","WAIT","UNDECIDED"):errors.append("invalid decision enum")
 if packet.get("decision")=="NO_TRADE" and not packet.get("decision_reason"):errors.append("NO_TRADE requires decision_reason")
 if packet.get("data_quality") is not True:errors.append("data_quality gate not passed")
 if not _aware(packet.get("as_of")):errors.append("as_of must be timezone-aware ISO timestamp")
 risk=packet.get("risk")
 if not isinstance(risk,dict):errors.append("risk object required")
 elif risk.get("passed") is not True:errors.append("risk gate not passed")
 for flag in ("execution_authorized","order_submission_allowed","live_trading_enabled"):
  if packet.get(flag) is True:errors.append("execution flag forbidden:"+flag)
 scenarios=packet.get("scenarios")
 if not isinstance(scenarios,list) or not scenarios:errors.append("scenarios must be nonempty list")
 elif any(not isinstance(s,dict) for s in scenarios):errors.append("each scenario must be an object")
 if packet.get("probability") is not None:
  p=packet["probability"]
  if isinstance(p,bool) or not isinstance(p,(int,float)) or not isfinite(p) or not 0<=p<=1:errors.append("probability must be finite numeric in [0,1]")
 return {"schema_version":SCHEMA,"valid":not errors,"errors":errors,"warnings":warnings,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
