"""A-316: compose unified assessment, risk adapter and optional session checkpoint."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
from .unified_decision_pipeline import build_unified_decision
from .risk_pipeline_adapter import adapt_risk_review
from .shadow_session_decision_links import record_decision_checkpoint

def _canonical(x): return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
def run_shadow_decision_cycle(*, intelligence:dict, decision_assessment:dict, risk_review:dict, as_of:str, session_root=None, instrument=None, session_id=None, event_id=None, recorded_at=None):
 decision=build_unified_decision(intelligence=intelligence,decision_assessment=decision_assessment,as_of=as_of)
 risk=adapt_risk_review(decision=decision_assessment,risk_review=risk_review,as_of=as_of)
 blockers=list(decision.get("blockers",[]))+list(risk.get("adapter_blockers",[]))+list(risk.get("bridge",{}).get("blockers",[]))
 status="BLOCKED" if blockers or decision.get("status")=="BLOCKED" or risk.get("status")=="BLOCKED" else "SHADOW_REVIEW_READY"
 linkage={"status":"NOT_RECORDED","reason":"session linkage inputs not provided"}
 if session_root is not None:
  if not all(isinstance(x,str) and x.strip() for x in (instrument,session_id,event_id,recorded_at)): blockers.append("SESSION_LINK_INPUTS_INCOMPLETE")
  else:
   event=record_decision_checkpoint(decision_id=decision_assessment.get("decision_id"),bridge_hash=risk.get("bridge",{}).get("bridge_hash"),bridge_status=risk.get("bridge",{}).get("status"),instrument=instrument,session_id=session_id,event_id=event_id,occurred_at=as_of,recorded_at=recorded_at)
   from .shadow_session_engine import append_event
   path=append_event(session_root,event);linkage={"status":"RECORDED","event_path":str(path),"event_id":event_id}
 if blockers: status="BLOCKED"
 packet={"schema_version":"shadow-decision-cycle/0.1.0","as_of":as_of,"instrument":str(instrument or intelligence.get("instrument","")).upper(),"unified_decision":decision,"risk_adapter":risk,"session_linkage":linkage,"blockers":sorted(set(blockers)),"status":status,"review_only":True,"execution_authorized":False,"order_submission_allowed":False,"limitations":["Cycle composition is shadow-only. Session checkpoint persistence is append-only when requested; this function never executes orders."]}
 packet["packet_hash"]=hashlib.sha256(_canonical(packet).encode()).hexdigest();return packet
