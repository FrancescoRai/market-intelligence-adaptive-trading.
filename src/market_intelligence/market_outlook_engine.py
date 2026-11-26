"""Horizon-separated, auditable market outlook cards (non-probabilistic).

This converts a thesis into explicit outlook horizons without fabricating odds,
price targets, entries or risk approvals. User-reviewed horizon configuration.
"""
from __future__ import annotations
import hashlib,json
from datetime import datetime,timezone

SCHEMA="market-outlook/0.1.0"
_ALLOWED={"BULLISH","BEARISH","NEUTRAL","MIXED","UNKNOWN"}

def _dt(v):
 if not isinstance(v,str):raise ValueError("timestamp required")
 d=datetime.fromisoformat(v.replace("Z","+00:00"))
 if d.tzinfo is None:raise ValueError("timestamp timezone required")
 return d.astimezone(timezone.utc)

def build_market_outlook(thesis, horizons, *, as_of=None):
 if not isinstance(thesis,dict) or thesis.get("schema_version")!="market-thesis-synthesis/0.1.0":raise ValueError("unsupported thesis schema")
 cutoff=_dt(as_of or thesis["as_of"])
 if _dt(thesis["as_of"])>cutoff:raise ValueError("thesis beyond cutoff")
 if not isinstance(horizons,list) or not horizons:raise ValueError("horizon definitions required")
 bias=thesis.get("market_directional_bias")
 if bias not in _ALLOWED:raise ValueError("invalid thesis bias")
 cards=[]
 seen=set()
 for h in horizons:
  if not isinstance(h,dict):raise ValueError("horizon must be object")
  name=h.get("horizon")
  tf=h.get("timeframe")
  if not isinstance(name,str) or not name.strip() or name in seen:raise ValueError("unique horizon name required")
  if not isinstance(tf,str) or not tf.strip():raise ValueError("timeframe required")
  seen.add(name)
  evidence=[r for r in thesis.get("timeframes",[]) if r.get("timeframe")==tf]
  state=evidence[0] if evidence else None
  direction=state.get("direction","UNKNOWN") if state else "UNKNOWN"
  regime=state.get("regime","UNKNOWN") if state else "UNKNOWN"
  # Explicitly avoid extending a short timeframe's direction into longer horizons.
  card={"horizon":name,"timeframe":tf,"directional_state":direction,"regime":regime,"source_thesis_bias":bias,"evidence_quality":thesis.get("evidence_quality_class","UNKNOWN"),"evidence":state,"conditions_to_monitor":h.get("monitor_conditions",[]),"invalidation_conditions":h.get("invalidation_conditions",[]),"status":"OBSERVATIONAL_OUTLOOK" if state and direction not in {"UNKNOWN","MIXED"} else "INSUFFICIENT_OR_CONFLICTING_EVIDENCE","probability":None,"price_target":None,"entry":None,"risk_sizing":None}
  cards.append(card)
 payload={"schema_version":SCHEMA,"instrument":thesis.get("instrument"),"as_of":cutoff.isoformat(),"thesis_hash":thesis.get("thesis_hash"),"horizons":cards,"overall_status":"OUTLOOK_ONLY_NOT_A_TRADE_DECISION","execution_authorized":False,"limitations":["Horizon timeframe labels are user-configured and not duration guarantees.","No calibrated probabilities or target prices are produced.","Evidence coverage, future macro events and cross-domain inputs can change this outlook.","This is not a trading signal or risk approval."]}
 payload["outlook_hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
 return payload
