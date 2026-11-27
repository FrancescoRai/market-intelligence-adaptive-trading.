"""Structural, temporal and safety validation for candidate decision packets."""
from datetime import datetime
from math import isfinite
import hashlib,json
SCHEMA="decision-packet-validator/0.2.0"
REQUIRED=("instrument","as_of","scenarios")
def _aware(value):
 try:
  d=datetime.fromisoformat(str(value).replace("Z","+00:00"))
  return d.tzinfo is not None and d.utcoffset() is not None
 except (TypeError,ValueError):return False
def validate_decision_packet(packet):
 errors=[];warnings=[]
 if not isinstance(packet,dict):return {"schema_version":SCHEMA,"valid":False,"errors":["packet must be object"],"execution_authorized":False,"order_submission_allowed":False}
 for k in REQUIRED:
  if k not in packet:errors.append("missing:"+k)
 decision=packet.get("decision",packet.get("decision_status"))
 if decision is not None and decision not in ("LONG","SHORT","NO_TRADE","WAIT","UNDECIDED","BLOCKED","REVIEW_REQUIRED","REVIEW","WATCH","DEFER"):errors.append("invalid decision enum")
 if decision=="NO_TRADE" and not packet.get("decision_reason"):errors.append("NO_TRADE requires decision_reason")
 if not _aware(packet.get("as_of")):errors.append("as_of must be timezone-aware ISO timestamp")
 readiness=packet.get("data_quality",packet.get("data_readiness"))
 if readiness is None:errors.append("data_quality/data_readiness gate missing")
 elif readiness is True:pass
 elif isinstance(readiness,dict):
  passed=readiness.get("passed") is True or readiness.get("analysis_allowed") is True
  if not passed:errors.append("data readiness gate not passed")
 else:errors.append("data readiness gate invalid")
 risk=packet.get("risk",packet.get("risk_checks"))
 if risk is None:errors.append("risk/risk_checks missing")
 elif isinstance(risk,dict):
  passed=risk.get("passed") is True or risk.get("status") in {"PASS","PASSED","READY"}
  if not passed:errors.append("risk gate not passed")
 else:errors.append("risk object required")
 scenarios=packet.get("scenarios")
 if not isinstance(scenarios,list) or not scenarios:errors.append("scenarios must be nonempty list")
 elif any(not isinstance(s,dict) for s in scenarios):errors.append("each scenario must be an object")
 for flag in ("execution_authorized","order_submission_allowed","live_trading_enabled"):
  if packet.get(flag) is True:errors.append("execution flag forbidden:"+flag)
 if packet.get("packet_hash"):
  field="packet_hash";body={k:v for k,v in packet.items() if k!=field}
  try:actual=hashlib.sha256(json.dumps(body,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
  except Exception as exc:errors.append("packet hash canonicalization failed:"+type(exc).__name__)
  else:
   if actual!=packet[field]:errors.append("packet_hash mismatch")
 if packet.get("probability") is not None:
  p=packet["probability"]
  if isinstance(p,bool) or not isinstance(p,(int,float)) or not isfinite(p) or not 0<=p<=1:errors.append("probability must be finite numeric in [0,1]")
 return {"schema_version":SCHEMA,"valid":not errors,"errors":errors,"warnings":warnings,"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
