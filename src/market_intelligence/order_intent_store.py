"""Append-only SQLite event journal for offline order-intent lifecycle."""
from __future__ import annotations
import hashlib,json,sqlite3
from contextlib import contextmanager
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
 def __init__(self,path,*,initialize=True,readonly=False):
  self.path=Path(path);self.readonly=readonly
  if initialize:self.path.parent.mkdir(parents=True,exist_ok=True)
  if initialize:
   with self._db() as c:
    c.execute("CREATE TABLE IF NOT EXISTS order_intent_events(event_id TEXT PRIMARY KEY,intent_id TEXT NOT NULL,version INTEGER NOT NULL,status TEXT NOT NULL,event_at TEXT NOT NULL,reason TEXT NOT NULL,snapshot TEXT NOT NULL,prev_hash TEXT NOT NULL,event_hash TEXT NOT NULL,UNIQUE(intent_id,version))")
    c.execute("CREATE INDEX IF NOT EXISTS idx_order_intent_events_intent ON order_intent_events(intent_id,version)")
    c.execute("CREATE TRIGGER IF NOT EXISTS order_intent_events_no_update BEFORE UPDATE ON order_intent_events BEGIN SELECT RAISE(ABORT,'append-only event journal'); END")
    c.execute("CREATE TRIGGER IF NOT EXISTS order_intent_events_no_delete BEFORE DELETE ON order_intent_events BEGIN SELECT RAISE(ABORT,'append-only event journal'); END")
 @contextmanager
 def _db(self):
  if self.readonly:
   c=sqlite3.connect(self.path.as_uri()+"?mode=ro",uri=True,timeout=15)
   c.execute("PRAGMA query_only=ON")
  else:c=sqlite3.connect(self.path,timeout=15)
  try:
   yield c
   c.commit()
  except Exception:
   c.rollback()
   raise
  finally:
   c.close()
 def _rows(self,c,intent_id):
  return c.execute("SELECT event_id,intent_id,version,status,event_at,reason,snapshot,prev_hash,event_hash FROM order_intent_events WHERE intent_id=? ORDER BY version",(intent_id,)).fetchall()
 def _project(self,rows):
  if not rows:return None
  previous="GENESIS";version=0;events=[];snapshot=None
  for row in rows:
   eid,row_intent_id,v,status,at,reason,raw,prev,event_hash=row
   try:snapshot=json.loads(raw)
   except ValueError as e:raise OrderIntentStoreError("stored snapshot JSON invalid") from e
   body={"event_id":eid,"intent_id":snapshot.get("intent_id"),"version":v,"status":status,"event_at":at,"reason":reason,"snapshot":snapshot,"prev_hash":prev}
   if v!=version+1 or prev!=previous:raise OrderIntentStoreError("event sequence or hash link invalid")
   if _hash(body)!=event_hash:raise OrderIntentStoreError("event hash mismatch")
   if snapshot.get("schema_version")!=SCHEMA or snapshot.get("version")!=v or snapshot.get("status")!=status or row_intent_id!=snapshot.get("intent_id") or eid!=str(snapshot.get("intent_id"))+"-evt-"+str(v).zfill(6):raise OrderIntentStoreError("snapshot projection mismatch")
   integrity=validate_intent_snapshot(snapshot,as_of=at)
   if not integrity.get("valid"):raise OrderIntentStoreError("snapshot integrity invalid: "+",".join(integrity.get("errors",[])))
   if not isinstance(snapshot.get("history"),list) or not snapshot["history"] or not isinstance(snapshot["history"][-1],dict) or _time(snapshot["history"][-1].get("at"))!=_time(at):raise OrderIntentStoreError("event timestamp and snapshot history mismatch")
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

 def review_book(self,*,as_of,instrument=None):
  projection=self.reconcile(as_of=as_of,instrument=instrument)
  rows=[];actions=[]
  for item in projection["intents"]:
   snap=item["snapshot"];expiry=snap.get("expiry");expired=False
   if expiry and snap.get("status") in {"DRAFT","REVIEWED","PAPER_QUEUED"}:expired=_time(expiry)<=_time(as_of)
   rows.append({"intent_id":item["intent_id"],"instrument":snap.get("instrument"),"side":snap.get("side"),"status":item["status"],"version":item["version"],"created_at":snap.get("created_at"),"decision_id":snap.get("decision_id"),"scenario_id":snap.get("scenario_id"),"quantity":snap.get("quantity"),"order_type":snap.get("order_type"),"expiry":expiry,"expired_pending_review":expired,"integrity_valid":True,"integrity_errors":[],"integrity_hash":snap.get("intent_hash"),"event_hash":item.get("event_hash"),"history_event_count":len(item.get("events",[]))})
  queue=[x for x in rows if x["status"] in {"DRAFT","REVIEWED","PAPER_QUEUED","PAPER_OPEN","PAPER_PARTIAL"}]
  counts={"total":len(rows)+projection["future_count"],"visible":len(rows),"future":projection["future_count"],"invalid":0,"draft":sum(x["status"]=="DRAFT" for x in rows),"reviewed":sum(x["status"]=="REVIEWED" for x in rows),"paper_queued":sum(x["status"]=="PAPER_QUEUED" for x in rows),"paper_open":sum(x["status"]=="PAPER_OPEN" for x in rows),"paper_partial":sum(x["status"]=="PAPER_PARTIAL" for x in rows),"terminal":sum(x["status"] in {"PAPER_CLOSED","REJECTED","CANCELLED","EXPIRED"} for x in rows),"expired_pending_review":sum(x["expired_pending_review"] for x in rows)}
  if counts["draft"]:actions.append({"priority":"P1","action":"REVIEW_DRAFT_INTENTS","count":counts["draft"]})
  if counts["expired_pending_review"]:actions.append({"priority":"P1","action":"CANCEL_OR_REASSESS_EXPIRED_INTENTS","count":counts["expired_pending_review"]})
  if counts["paper_open"] or counts["paper_partial"]:actions.append({"priority":"P1","action":"RECONCILE_OPEN_PAPER_INTENTS","count":counts["paper_open"]+counts["paper_partial"]})
  result={"schema_version":"offline-order-intent-book/0.1.0","as_of":projection["as_of"],"instrument_filter":str(instrument).upper() if instrument else None,"status":"BOOK_READY" if rows else "EMPTY","read_only":True,"intents":rows,"queue":queue,"counts":counts,"issues":[],"next_actions":actions,"execution_authorized":False,"broker_submission_allowed":False,"live_trading_enabled":False,"source":"APPEND_ONLY_SQLITE_EVENT_STORE"}
  result["book_hash"]=_hash(result);return result
