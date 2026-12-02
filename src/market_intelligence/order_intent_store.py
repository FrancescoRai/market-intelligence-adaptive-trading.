"""Append-only SQLite event journal for offline order-intent lifecycle."""
from __future__ import annotations
import hashlib,json,sqlite3
from datetime import datetime,timezone
from pathlib import Path
from .offline_order_intent import SCHEMA,transition_intent
from .offline_order_intent_integrity import validate_intent_snapshot

class OrderIntentStoreError(ValueError):pass
def _json(v):
 try:return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
 except (TypeError,ValueError) as e:raise OrderIntentStoreError("strict JSON required") from e
def _hash(v):return hashlib.sha256(_json(v).encode("utf-8")).hexdigest()
def _time(v):
 if not isinstance(v,str):raise OrderIntentStoreError("timezone-aware timestamp required")
 try:d=datetime.fromisoformat(v.replace("Z","+00:00"))
 except ValueError as e:raise OrderIntentStoreError("invalid timestamp") from e
 if d.tzinfo is None or d.utcoffset() is None:raise OrderIntentStoreError("timezone-aware timestamp required")
 return d.astimezone(timezone.utc)
class OrderIntentEventStore:
 def __init__(self,path):
  self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
  with self._db() as c:
   c.execute("CREATE TABLE IF NOT EXISTS order_intent_events(event_id TEXT PRIMARY KEY,intent_id TEXT NOT NULL,version INTEGER NOT NULL,status TEXT NOT NULL,event_at TEXT NOT NULL,reason TEXT NOT NULL,snapshot TEXT NOT NULL,prev_hash TEXT NOT NULL,event_hash TEXT NOT NULL,UNIQUE(intent_id,version))")
   c.execute("CREATE INDEX IF NOT EXISTS idx_order_intent_events_intent ON order_intent_events(intent_id,version)")
   c.execute("CREATE TRIGGER IF NOT EXISTS order_intent_events_no_update BEFORE UPDATE ON order_intent_events BEGIN SELECT RAISE(ABORT,'append-only event journal'); END")
   c.execute("CREATE TRIGGER IF NOT EXISTS order_intent_events_no_delete BEFORE DELETE ON order_intent_events BEGIN SELECT RAISE(ABORT,'append-only event journal'); END")
 def _db(self):return sqlite3.connect(self.path,timeout=15)
 def _rows(self,c,intent_id):
  return c.execute("SELECT event_id,version,status,event_at,reason,snapshot,prev_hash,event_hash FROM order_intent_events WHERE intent_id=? ORDER BY version",(intent_id,)).fetchall()
 def _project(self,rows):
  if not rows:return None
  previous="GENESIS";version=0;events=[];snapshot=None
  for row in rows:
   eid,v,status,at,reason,raw,prev,event_hash=row
   try:snapshot=json.loads(raw)
   except ValueError as e:raise OrderIntentStoreError("stored snapshot JSON invalid") from e
   body={"event_id":eid,"intent_id":snapshot.get("intent_id"),"version":v,"status":status,"event_at":at,"reason":reason,"snapshot":snapshot,"prev_hash":prev}
   if v!=version+1 or prev!=previous:raise OrderIntentStoreError("event sequence or hash link invalid")
   if _hash(body)!=event_hash:raise OrderIntentStoreError("event hash mismatch")
   if snapshot.get("schema_version")!=SCHEMA or snapshot.get("version")!=v or snapshot.get("status")!=status:raise OrderIntentStoreError("snapshot projection mismatch")
   integrity=validate_intent_snapshot(snapshot,as_of=at)
   if not integrity.get("valid"):raise OrderIntentStoreError("snapshot integrity invalid: "+",".join(integrity.get("errors",[])))
   if events and _time(at)<_time(events[-1]["event_at"]):raise OrderIntentStoreError("event time regression")
   events.append({"event_id":eid,"version":v,"status":status,"event_at":at,"reason":reason,"event_hash":event_hash})
   previous=event_hash;version=v
  return {"intent_id":snapshot["intent_id"],"status":snapshot["status"],"version":version,"snapshot":snapshot,"events":events,"event_hash":previous,"integrity_status":"VALID","execution_authorized":False,"broker_submission_allowed":False}
 def get(self,intent_id):
  with self._db() as c:rows=self._rows(c,intent_id)
  return self._project(rows)
 def initialize(self,intent,*,reason="INITIAL_DRAFT"):
  if not isinstance(intent,dict) or intent.get("schema_version")!=SCHEMA or intent.get("status")!="DRAFT":raise OrderIntentStoreError("valid DRAFT intent required")
  if not isinstance(reason,str) or not reason.strip():raise OrderIntentStoreError("reason required")
  at=intent.get("created_at")
  _time(at)
  integrity=validate_intent_snapshot(intent,as_of=at)
  if not integrity.get("valid"):raise OrderIntentStoreError("initial intent integrity invalid")
  intent_id=intent["intent_id"];version=1;eid=intent_id+"-evt-000001";prev="GENESIS"
  body={"event_id":eid,"intent_id":intent_id,"version":version,"status":"DRAFT","event_at":at,"reason":reason.strip(),"snapshot":intent,"prev_hash":prev};event_hash=_hash(body)
  with self._db() as c:
   c.execute("BEGIN IMMEDIATE")
   try:c.execute("INSERT INTO order_intent_events VALUES(?,?,?,?,?,?,?,?,?)",(eid,intent_id,version,"DRAFT",at,reason.strip(),_json(intent),prev,event_hash))
   except sqlite3.IntegrityError as e:raise OrderIntentStoreError("intent already initialized or event collision") from e
  return self.get(intent_id)
 def transition(self,intent_id,*,to_status,at,reason,expected_version,reference=None):
  _time(at)
  if not isinstance(expected_version,int) or isinstance(expected_version,bool) or expected_version<1:raise OrderIntentStoreError("expected_version required")
  if not isinstance(reason,str) or not reason.strip():raise OrderIntentStoreError("reason required")
  with self._db() as c:
   c.execute("BEGIN IMMEDIATE")
   rows=self._rows(c,intent_id);current=self._project(rows)
   if current is None:raise OrderIntentStoreError("intent not found")
   if current["version"]!=expected_version:raise OrderIntentStoreError("version conflict")
   if _time(at)<_time(current["events"][-1]["event_at"]):raise OrderIntentStoreError("event time regression")
   updated=transition_intent(current["snapshot"],to_status=to_status,at=at,reason=reason,reference=reference)
   version=updated["version"];eid=intent_id+"-evt-"+str(version).zfill(6);prev=current["event_hash"]
   body={"event_id":eid,"intent_id":intent_id,"version":version,"status":updated["status"],"event_at":updated["history"][-1]["at"],"reason":reason.strip(),"snapshot":updated,"prev_hash":prev};event_hash=_hash(body)
   c.execute("INSERT INTO order_intent_events VALUES(?,?,?,?,?,?,?,?,?)",(eid,intent_id,version,updated["status"],body["event_at"],reason.strip(),_json(updated),prev,event_hash))
  return self.get(intent_id)
 def list_intents(self,*,instrument=None):
  with self._db() as c:ids=[x[0] for x in c.execute("SELECT DISTINCT intent_id FROM order_intent_events ORDER BY intent_id").fetchall()]
  result=[]
  for intent_id in ids:
   item=self.get(intent_id)
   if instrument and item["snapshot"].get("instrument")!=str(instrument).upper():continue
   result.append(item)
  return result
 def reconcile(self,*,as_of,instrument=None):
  cutoff=_time(as_of);items=self.list_intents(instrument=instrument);visible=[];future=[];issues=[]
  for item in items:
   created=_time(item["snapshot"]["created_at"])
   if created>cutoff:future.append(item["intent_id"]);continue
   if _time(item["events"][-1]["event_at"])>cutoff:
    visible_events=[e for e in item["events"] if _time(e["event_at"])<=cutoff]
    if not visible_events:future.append(item["intent_id"]);continue
    # Historical projections are recovered from the immutable journal at the requested version.
    visible.append(self._project_prefix(item["intent_id"],len(visible_events)))
   else:visible.append(item)
  states={}
  for item in visible:states[item["status"]]=states.get(item["status"],0)+1
  return {"schema_version":"order-intent-reconciliation/0.1.0","as_of":cutoff.isoformat(),"status":"RECONCILED","visible_count":len(visible),"future_count":len(future),"state_counts":dict(sorted(states.items())),"intents":visible,"future_intent_ids":future,"issues":issues,"execution_authorized":False,"order_submission_allowed":False}
 def _project_prefix(self,intent_id,count):
  with self._db() as c:rows=self._rows(c,intent_id)
  return self._project(rows[:count])
 def verify(self,intent_id):
  try:
   item=self.get(intent_id)
   return {"intent_id":intent_id,"status":"VALID" if item else "NOT_FOUND","version":item["version"] if item else 0,"event_hash":item["event_hash"] if item else None}
  except OrderIntentStoreError as e:return {"intent_id":intent_id,"status":"INVALID","reason":str(e)}
