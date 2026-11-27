"""Deterministic decision packet assembling explicit evidence and gates."""
from __future__ import annotations
import hashlib,json
SCHEMA="decision-audit-packet/0.1.0"
def build_decision_packet(*,instrument,as_of,market_context,scenarios,readiness,risk_checks,knowledge_refs=(),forecast_id=None):
 if not instrument or not as_of:raise ValueError("instrument and as_of required")
 packet={"schema_version":SCHEMA,"instrument":instrument,"as_of":as_of,"market_context":market_context,"scenarios":scenarios,"data_readiness":readiness,"risk_checks":risk_checks,"knowledge_refs":list(knowledge_refs),"forecast_id":forecast_id,"decision_status":"BLOCKED" if readiness.get("analysis_allowed") is not True or risk_checks.get("passed") is not True else "REVIEW_REQUIRED","execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 packet["packet_hash"]=hashlib.sha256(json.dumps(packet,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()).hexdigest()
 return packet
