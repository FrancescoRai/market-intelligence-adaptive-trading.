"""A-314: fail-closed unified decision packet over frozen intelligence inputs."""
from __future__ import annotations
import hashlib,json
from typing import Any

def _canon(x): return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
def _hash(x): return hashlib.sha256(_canon(x).encode()).hexdigest()
def _valid_cutoff(v):
 from datetime import datetime
 if not isinstance(v,str): return False
 try: d=datetime.fromisoformat(v.replace("Z","+00:00"))
 except ValueError: return False
 return d.tzinfo is not None and d.utcoffset() is not None

def build_unified_decision(*, intelligence:dict, decision_assessment:dict, as_of:str)->dict:
 if not isinstance(intelligence,dict) or not isinstance(decision_assessment,dict): raise ValueError("inputs must be objects")
 blockers=[]
 if not _valid_cutoff(as_of): blockers.append("AS_OF_INVALID_OR_TIMEZONE_MISSING")
 if intelligence.get("execution_authorized") is True or intelligence.get("live_trading_enabled") is True: blockers.append("INTELLIGENCE_EXECUTION_FLAGS_UNSAFE")
 if intelligence.get("instrument") is None: blockers.append("INSTRUMENT_MISSING")
 if intelligence.get("as_of") and _valid_cutoff(as_of) and intelligence["as_of"]!=as_of: blockers.append("CUTOFF_MISMATCH")
 status=intelligence.get("status") or intelligence.get("review_summary",{}).get("cognition_status") or intelligence.get("cognition_cycle",{}).get("status")
 if status not in {"PASS","COMPOSED_REQUIRES_RUNTIME_VALIDATION","REVIEW_PASS","VALID","READY_FOR_REVIEW"}: blockers.append("INTELLIGENCE_STATUS_UNSUPPORTED")
 lineage=intelligence.get("lineage_verification") or intelligence.get("cognition_cycle",{}).get("lineage_verification")
 if isinstance(lineage,dict) and lineage.get("status") not in {"PASS","VERIFIED"}: blockers.append("LINEAGE_NOT_VERIFIED")
 classification=decision_assessment.get("classification")
 if classification not in {"TRADE_CANDIDATE","NO_TRADE","DEFER","ESCALATE"}: blockers.append("DECISION_CLASSIFICATION_INVALID")
 if not decision_assessment.get("decision_id"): blockers.append("DECISION_ID_MISSING")
 payload={"schema_version":"unified-decision/0.1.0","instrument":str(intelligence.get("instrument","")).upper(),"as_of":as_of,"intelligence_ref":intelligence.get("packet_hash") or intelligence.get("review_hash") or intelligence.get("lineage_manifest",{}).get("manifest_hash"),"intelligence_status":status,"lineage_status":lineage.get("status") if isinstance(lineage,dict) else "NOT_PROVIDED","decision_assessment":decision_assessment,"classification":classification,"status":"BLOCKED" if blockers else "DECISION_REVIEW_READY","blockers":sorted(set(blockers)),"execution_authorized":False,"order_submission_allowed":False,"limitations":["Assessment composition only; no risk approval, broker interaction, or execution.","Caller-provided decision assessment is not independently authenticated."]}
 payload["packet_hash"]=_hash(payload); return payload
