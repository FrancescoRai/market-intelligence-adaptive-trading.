"""A-312 descriptive aggregation of shadow-session lifecycle/linkage records."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
from .shadow_session_engine import build_session_review
from .shadow_session_decision_links import audit_session_decision_links
def aggregate_shadow_sessions(root,*,instrument):
 base=Path(root)/instrument.upper();sessions=[];errors=[]
 if base.exists():
  for d in sorted(x for x in base.iterdir() if x.is_dir()):
   try:
    review=build_session_review(root,instrument=instrument,session_id=d.name);links=audit_session_decision_links(root,instrument=instrument,session_id=d.name)
    sessions.append({"session_id":d.name,"state":review["state_review"]["state"],"event_count":review["state_review"]["event_count"],"blockers":review["state_review"]["blockers"],"decision_link_count":len(links["links"]),"link_audit_status":links["status"]})
   except Exception as e:errors.append({"session_id":d.name,"error_type":type(e).__name__,"error":str(e)})
 counts={}
 for s in sessions:counts[s["state"]]=counts.get(s["state"],0)+1
 payload={"schema_version":"shadow-session-aggregate/0.1.0","instrument":instrument.upper(),"session_count":len(sessions),"state_counts":counts,"sessions":sessions,"errors":errors,"review_only":True,"execution_authorized":False,"limitations":["Descriptive aggregate only; does not prove completeness of the session archive.","Session lifecycle events are not broker execution evidence."]}
 payload["aggregate_hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest();return payload
