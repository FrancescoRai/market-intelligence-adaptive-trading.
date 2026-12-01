"""Read-only integrity diagnostics for persisted opportunity history events."""
from __future__ import annotations
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path

def _utc(v):
 if not isinstance(v,str):raise ValueError("timestamp required")
 d=datetime.fromisoformat(v.replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone required")
 return d.astimezone(timezone.utc)
def _hash(v):
 return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def audit_opportunity_history(root,*,as_of):
 cutoff=_utc(as_of);errors=[];events=[];seen_ids=set();latest={}
 root=Path(root)
 for path in sorted(root.glob("OPH-*.json")):
  try:
   record=json.loads(path.read_text(encoding="utf-8"))
   ts=_utc(record.get("as_of"))
   if ts>cutoff:continue
   eid=record.get("event_id");oid=record.get("opportunity_id")
   if not isinstance(eid,str) or not isinstance(oid,str):errors.append({"file":path.name,"code":"IDENTITY_INVALID"});continue
   if eid in seen_ids:errors.append({"file":path.name,"code":"DUPLICATE_EVENT_ID"});continue
   seen_ids.add(eid)
   claimed=record.get("event_hash");payload={k:v for k,v in record.items() if k!="event_hash"}
   if not isinstance(claimed,str) or claimed!=_hash(payload):errors.append({"file":path.name,"code":"HASH_INVALID"})
   previous=latest.get(oid)
   if previous and ts<previous["time"]:errors.append({"file":path.name,"code":"EVENT_TIME_REGRESSION"})
   if record.get("event_type")=="STATE_TRANSITION" and previous:
    # Transition links the preceding event in the opportunity stream.
    if record.get("previous_event_hash") not in {previous["hash"],previous.get("observation_hash")}:
     errors.append({"file":path.name,"code":"LINKAGE_MISMATCH"})
   latest[oid]={"time":ts,"hash":claimed,"observation_hash":claimed if record.get("event_type")=="ASSESSMENT_OBSERVATION" else previous.get("observation_hash") if previous else None}
   events.append({"event_id":eid,"opportunity_id":oid,"event_type":record.get("event_type"),"as_of":ts.isoformat(),"event_hash_valid":claimed==_hash(payload)})
  except (OSError,ValueError,TypeError,json.JSONDecodeError) as exc:errors.append({"file":path.name,"code":"PARSE_OR_SCHEMA_ERROR","error_type":type(exc).__name__})
 events.sort(key=lambda x:(x["as_of"],x["event_id"]))
 result={"schema_version":"opportunity-history-integrity/0.1.0","as_of":cutoff.isoformat(),"checked_event_count":len(events),"valid":not errors,"errors":errors,"events":events,"latest_by_opportunity":{k:{"as_of":v["time"].isoformat(),"event_hash":v["hash"]} for k,v in latest.items()},"execution_authorized":False}
 result["integrity_hash"]=_hash(result);return result
