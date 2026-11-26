"""Immutable shadow-session lifecycle ledger with UTC chronology checks."""
from __future__ import annotations
import hashlib,json,os
from datetime import datetime
from pathlib import Path
from typing import Any
SCHEMA="shadow-session/0.1.0"
STATES={"CREATED","RUNNING","PAUSED","CLOSED","ABORTED"}
def _canonical(obj:Any)->bytes:return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")
def _id(value:str,name:str)->str:
 if not isinstance(value,str) or not value.strip() or len(value)>160 or "/" in value or "\\" in value:raise ValueError(f"invalid {name}")
 return value.strip()
def _timestamp(value:str,name:str):
 if not isinstance(value,str):raise ValueError(f"invalid {name}")
 try:dt=datetime.fromisoformat(value.replace("Z","+00:00"))
 except ValueError as exc:raise ValueError(f"invalid {name}") from exc
 if dt.tzinfo is None or dt.utcoffset() is None:raise ValueError(f"timezone required for {name}")
 return dt
def _atomic_write(path:Path,payload:dict):
 path.parent.mkdir(parents=True,exist_ok=True);data=_canonical(payload)+b"\n"
 if path.exists():
  if path.read_bytes()!=data:raise FileExistsError(f"immutable record conflict: {path}")
  return
 temp=path.with_suffix(path.suffix+".tmp")
 with temp.open("xb") as f:f.write(data);f.flush();os.fsync(f.fileno())
 try:temp.replace(path)
 except OSError:
  if path.exists() and path.read_bytes()==data:temp.unlink(missing_ok=True);return
  raise
def _record_hash(record:dict)->str:
 x=dict(record);x.pop("record_hash",None);return hashlib.sha256(_canonical(x)).hexdigest()
def validate_event(event:dict)->dict:
 if not isinstance(event,dict):raise ValueError("event must be object")
 req=("event_id","session_id","instrument","event_type","occurred_at","recorded_at","payload")
 if any(k not in event for k in req):raise ValueError("event missing required fields")
 e=dict(event);e["event_id"]=_id(e["event_id"],"event_id");e["session_id"]=_id(e["session_id"],"session_id");e["instrument"]=_id(e["instrument"],"instrument").upper()
 if e["event_type"] not in {"START","PAUSE","RESUME","CHECKPOINT","CLOSE","ABORT"}:raise ValueError("unsupported event_type")
 for k in ("occurred_at","recorded_at"):_timestamp(e[k],k)
 if not isinstance(e["payload"],dict):raise ValueError("payload must be object")
 e["schema_version"]="shadow-session-event/0.1.0";e["execution_authorized"]=False;e["record_hash"]=_record_hash(e);return e
def append_event(root:str|Path,event:dict)->Path:
 e=validate_event(event);p=Path(root)/e["instrument"]/e["session_id"]/f'{e["event_id"]}.json';_atomic_write(p,e);return p
def load_events(root:str|Path,*,instrument:str,session_id:str)->list[dict]:
 d=Path(root)/_id(instrument,"instrument").upper()/_id(session_id,"session_id")
 if not d.exists():return []
 events=[]
 for p in d.glob("*.json"):
  e=json.loads(p.read_text(encoding="utf-8"))
  stripped={k:v for k,v in e.items() if k not in {"schema_version","execution_authorized","record_hash"}}
  if validate_event(stripped)!=e:raise ValueError(f"event normalization/hash mismatch: {p}")
  events.append(e)
 events.sort(key=lambda e:(_timestamp(e["occurred_at"],"occurred_at"),_timestamp(e["recorded_at"],"recorded_at"),e["event_id"]))
 rec=[_timestamp(e["recorded_at"],"recorded_at") for e in events]
 if any(rec[i]>rec[i+1] for i in range(len(rec)-1)):raise ValueError("recorded_at chronology conflicts with occurred_at ordering")
 return events
def derive_session_state(events:list[dict])->dict:
 state="CREATED";last=None;blockers=[]
 for e in events:
  t=e["event_type"]
  if t=="START":
   if state!="CREATED":blockers.append("START_NOT_ALLOWED_FROM_STATE")
   else:state="RUNNING"
  elif t=="PAUSE":
   if state!="RUNNING":blockers.append("PAUSE_NOT_ALLOWED_FROM_STATE")
   else:state="PAUSED"
  elif t=="RESUME":
   if state!="PAUSED":blockers.append("RESUME_NOT_ALLOWED_FROM_STATE")
   else:state="RUNNING"
  elif t=="CHECKPOINT":
   if state not in {"RUNNING","PAUSED"}:blockers.append("CHECKPOINT_NOT_ALLOWED_FROM_STATE")
  elif t=="CLOSE":
   if state not in {"RUNNING","PAUSED"}:blockers.append("CLOSE_NOT_ALLOWED_FROM_STATE")
   else:state="CLOSED"
  elif t=="ABORT":
   if state in {"CLOSED","ABORTED"}:blockers.append("ABORT_NOT_ALLOWED_FROM_TERMINAL_STATE")
   else:state="ABORTED"
  last=e
 return {"state":state,"event_count":len(events),"last_event_id":last.get("event_id") if last else None,"blockers":sorted(set(blockers)),"execution_authorized":False}
def build_session_review(root:str|Path,*,instrument:str,session_id:str)->dict:
 events=load_events(root,instrument=instrument,session_id=session_id);state=derive_session_state(events)
 payload={"schema_version":SCHEMA,"instrument":instrument.upper(),"session_id":session_id,"events":events,"state_review":state,"review_only":True,"execution_authorized":False,"limitations":["State is derived from declared events; it is not proof of market-data completeness or broker execution.","No orders are placed or reconciled by this ledger."]}
 payload["review_hash"]=hashlib.sha256(_canonical(payload)).hexdigest();return payload
