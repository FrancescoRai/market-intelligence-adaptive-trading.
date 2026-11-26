"""Append-only decision lifecycle event store and projection (review-only).

Lifecycle events revise/defer/cancel/close decisions without rewriting the
original Decision Memory record. Optimistic version checks prevent lost updates.
"""
from __future__ import annotations
import json, hashlib, sqlite3
from pathlib import Path
from datetime import datetime, timezone

class DecisionLifecycleError(ValueError): pass

_STATES={"OPEN","DEFERRED","REVISED","CANCELLED","CLOSED"}
_ALLOWED={
 "OPEN":{"DEFERRED","REVISED","CANCELLED","CLOSED"},
 "DEFERRED":{"OPEN","REVISED","CANCELLED","CLOSED"},
 "REVISED":{"OPEN","DEFERRED","REVISED","CANCELLED","CLOSED"},
 "CANCELLED":set(),"CLOSED":set()
}
_TYPES={"DEFER","REVISE","CANCEL","CLOSE","REOPEN"}

def _ts(v):
 if not isinstance(v,str) or not v.strip(): raise DecisionLifecycleError("timestamp required")
 try:d=datetime.fromisoformat(v.replace("Z","+00:00"))
 except ValueError as e: raise DecisionLifecycleError("timestamp invalid") from e
 if d.tzinfo is None or d.utcoffset() is None: raise DecisionLifecycleError("timestamp must be timezone-aware")
 return d.astimezone(timezone.utc).isoformat().replace("+00:00","Z")

def _json(v):
 try:return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
 except (TypeError,ValueError) as e:raise DecisionLifecycleError("event payload must be strict JSON") from e

def _seal(body):
 return hashlib.sha256(_json(body).encode("utf-8")).hexdigest()

class DecisionLifecycleStore:
 def __init__(self,path):
  self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
  with self._db() as c:
   c.execute("CREATE TABLE IF NOT EXISTS decision_lifecycle_events (event_id TEXT PRIMARY KEY, decision_id TEXT NOT NULL, version INTEGER NOT NULL, event_type TEXT NOT NULL, event_at TEXT NOT NULL, actor TEXT NOT NULL, reason TEXT NOT NULL, payload TEXT NOT NULL, prev_hash TEXT NOT NULL, event_hash TEXT NOT NULL, UNIQUE(decision_id,version))")
 def _db(self):return sqlite3.connect(self.path,timeout=10)
 def _events(self,c,decision_id):
  return c.execute("SELECT event_id,version,event_type,event_at,actor,reason,payload,prev_hash,event_hash FROM decision_lifecycle_events WHERE decision_id=? ORDER BY version",(decision_id,)).fetchall()
 def get(self,decision_id):
  with self._db() as c:rows=self._events(c,decision_id)
  if not rows:return None
  projected=self._project(rows)
  return projected
 def _project(self,rows):
  state="OPEN"; version=0; previous="GENESIS"; events=[]
  for row in rows:
   eid,v,typ,at,actor,reason,payload,prev,h=row
   original_payload=json.loads(payload)
   envelope=dict(original_payload)
   decision_id=envelope.get("_decision_id")
   body={"event_id":eid,"decision_id":decision_id,"version":v,"event_type":typ,"event_at":at,"actor":actor,"reason":reason,"payload":original_payload,"prev_hash":prev}
   if v!=version+1 or prev!=previous:raise DecisionLifecycleError("event chain sequence/link integrity failure")
   if _seal(body)!=h:raise DecisionLifecycleError("event chain hash mismatch")
   new_state=envelope.get("state")
   if new_state not in _STATES or (typ=="INITIALIZE" and v==1 and new_state!="OPEN") or (not (typ=="INITIALIZE" and v==1) and new_state not in _ALLOWED[state]):raise DecisionLifecycleError("event transition invalid in stored history")
   envelope.pop("_decision_id",None)
   state=new_state;version=v;previous=h
   events.append({"event_id":eid,"version":v,"event_type":typ,"event_at":at,"actor":actor,"reason":reason,"payload":envelope,"event_hash":h})
  return {"decision_id":decision_id,"state":state,"version":version,"events":events,"latest_payload":events[-1]["payload"],"lifecycle_hash":previous,"execution_authorized":False}
 def initialize(self,decision_id,*,at,actor,reason,payload=None):
  if not isinstance(decision_id,str) or not decision_id.strip():raise DecisionLifecycleError("decision_id required")
  return self._append(decision_id,"INITIALIZE", "OPEN",at,actor,reason,payload or {},expected_version=0)
 def transition(self,decision_id,*,event_type,at,actor,reason,payload=None,expected_version=None):
  if event_type not in _TYPES:raise DecisionLifecycleError("unsupported event_type")
  cur=self.get(decision_id)
  if not cur:raise DecisionLifecycleError("decision lifecycle not initialized")
  if expected_version is not None and expected_version!=cur["version"]:raise DecisionLifecycleError("version conflict")
  mapping={"DEFER":"DEFERRED","REVISE":"REVISED","CANCEL":"CANCELLED","CLOSE":"CLOSED","REOPEN":"OPEN"}
  return self._append(decision_id,event_type,mapping[event_type],at,actor,reason,payload or {},expected_version=cur["version"])
 def _append(self,decision_id,event_type,new_state,at,actor,reason,payload,expected_version):
  at=_ts(at)
  if not isinstance(actor,str) or not actor.strip() or not isinstance(reason,str) or not reason.strip():raise DecisionLifecycleError("actor and reason required")
  if not isinstance(payload,dict):raise DecisionLifecycleError("payload must be object")
  with self._db() as c:
   c.execute("BEGIN IMMEDIATE")
   rows=self._events(c,decision_id)
   if not rows:
    if expected_version!=0 or event_type!="INITIALIZE":raise DecisionLifecycleError("lifecycle not initialized")
    old="";version=0;prev="GENESIS"
   else:
    projection=self._project(rows);old=projection["state"];version=projection["version"];prev=projection["lifecycle_hash"]
    if expected_version!=version:raise DecisionLifecycleError("version conflict")
    if new_state not in _ALLOWED[old]:raise DecisionLifecycleError(f"transition {old}->{new_state} not permitted")
   v=version+1;eid=f"{decision_id}-evt-{v:06d}"
   stored_payload={**payload,"state":new_state,"_decision_id":decision_id}
   body={"event_id":eid,"decision_id":decision_id,"version":v,"event_type":event_type,"event_at":at,"actor":actor.strip(),"reason":reason.strip(),"payload":stored_payload,"prev_hash":prev}
   h=_seal(body)
   c.execute("INSERT INTO decision_lifecycle_events VALUES(?,?,?,?,?,?,?,?,?,?)",(eid,decision_id,v,event_type,at,actor.strip(),reason.strip(),_json(stored_payload),prev,h))
  return self.get(decision_id)
 def verify(self,decision_id):
  projection=self.get(decision_id)
  return {"decision_id":decision_id,"status":"VALID" if projection else "NOT_FOUND","version":projection["version"] if projection else 0,"lifecycle_hash":projection["lifecycle_hash"] if projection else None,"execution_authorized":False}
