"""A-311 explicit linkage helpers between decision bridge and shadow sessions."""
from __future__ import annotations
from .shadow_session_engine import append_event,build_session_review

def record_decision_checkpoint(root,*,instrument,session_id,event_id,occurred_at,recorded_at,decision_id,bridge_hash,bridge_status):
 if bridge_status not in {"PASS_FOR_SHADOW_REVIEW","BLOCKED"}:raise ValueError("unsupported bridge status")
 if not isinstance(bridge_hash,str) or len(bridge_hash)!=64:raise ValueError("bridge hash must be SHA-256")
 payload={"decision_id":decision_id,"bridge_hash":bridge_hash,"bridge_status":bridge_status,"linkage_type":"DECISION_RISK_BRIDGE"}
 return append_event(root,{"event_id":event_id,"session_id":session_id,"instrument":instrument,"event_type":"CHECKPOINT","occurred_at":occurred_at,"recorded_at":recorded_at,"payload":payload})
def audit_session_decision_links(root,*,instrument,session_id):
 review=build_session_review(root,instrument=instrument,session_id=session_id);links=[];issues=[]
 for e in review["events"]:
  p=e.get("payload",{})
  if p.get("linkage_type")!="DECISION_RISK_BRIDGE":continue
  if not p.get("decision_id") or not isinstance(p.get("bridge_hash"),str) or len(p["bridge_hash"])!=64:issues.append({"event_id":e["event_id"],"code":"LINK_FIELDS_INVALID"})
  else:links.append({"event_id":e["event_id"],"decision_id":p["decision_id"],"bridge_hash":p["bridge_hash"],"bridge_status":p.get("bridge_status")})
 ids=[x["decision_id"] for x in links]
 if len(ids)!=len(set(ids)):issues.append({"code":"DUPLICATE_DECISION_LINK"})
 return {"schema_version":"session-decision-link-audit/0.1.0","instrument":instrument.upper(),"session_id":session_id,"links":links,"issues":issues,"status":"PASS" if not issues else "BLOCKED","execution_authorized":False}
