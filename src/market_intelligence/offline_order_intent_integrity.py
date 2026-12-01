"""Integrity validator for offline order-intent lifecycle snapshots."""
from __future__ import annotations
from datetime import datetime
import hashlib,json
from .offline_order_intent import _ALLOWED,SCHEMA
VALIDATOR_SCHEMA="offline-order-intent-integrity/0.1.0"
def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def _time(v):
 if not isinstance(v,str):raise ValueError("timestamp must be string")
 d=datetime.fromisoformat(v.replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone required")
 return d
def validate_intent_snapshot(intent,*,as_of):
 cutoff=_time(as_of);errors=[];warnings=[]
 if not isinstance(intent,dict) or intent.get("schema_version")!=SCHEMA:return {"schema_version":VALIDATOR_SCHEMA,"valid":False,"errors":["SCHEMA_INVALID"],"execution_authorized":False}
 hist=intent.get("history")
 if not isinstance(hist,list) or not hist:errors.append("HISTORY_MISSING")
 else:
  state=None;previous=None;version=0
  for i,e in enumerate(hist):
   if not isinstance(e,dict):errors.append("EVENT_NOT_OBJECT:"+str(i));continue
   try:t=_time(e.get("at"))
   except Exception:errors.append("EVENT_TIMESTAMP_INVALID:"+str(i));continue
   if t>cutoff:errors.append("EVENT_AFTER_CUTOFF:"+str(i))
   target=e.get("status")
   if i==0:
    if target!="DRAFT":errors.append("INITIAL_STATE_NOT_DRAFT")
    state=target;version=1
   else:
    if target not in _ALLOWED.get(state,set()):errors.append("INVALID_TRANSITION:"+str(i))
    state=target;version+=1
    try:
     if previous and t<_time(previous):errors.append("EVENT_TIME_ORDER_INVALID:"+str(i))
    except Exception:errors.append("PREVIOUS_TIMESTAMP_INVALID:"+str(i))
   previous=e.get("at")
  if state!=intent.get("status"):errors.append("CURRENT_STATE_HISTORY_MISMATCH")
  if version!=intent.get("version"):errors.append("VERSION_HISTORY_MISMATCH")
 try:created=_time(intent.get("created_at"))
 except Exception:errors.append("CREATED_AT_INVALID");created=None
 if created and created>cutoff:errors.append("INTENT_AFTER_CUTOFF")
 if intent.get("execution_authorized") is not False:errors.append("EXECUTION_FLAG_NOT_FALSE")
 if intent.get("broker_submission_allowed") is not False:errors.append("BROKER_SUBMISSION_FLAG_NOT_FALSE")
 if intent.get("status") not in _ALLOWED:errors.append("STATUS_INVALID")
 if intent.get("quantity") is None:warnings.append("QUANTITY_MISSING")
 claimed=intent.get("intent_hash")
 body={k:v for k,v in intent.items() if k!="intent_hash"}
 if claimed!=_hash(body):errors.append("INTENT_HASH_INVALID")
 return {"schema_version":VALIDATOR_SCHEMA,"as_of":cutoff.isoformat(),"intent_id":intent.get("intent_id"),"status":intent.get("status"),"valid":not errors,"errors":errors,"warnings":warnings,"history_event_count":len(hist) if isinstance(hist,list) else 0,"version":intent.get("version"),"integrity_hash":_hash({"intent_id":intent.get("intent_id"),"history":hist,"status":intent.get("status"),"version":intent.get("version")}),"execution_authorized":False,"order_submission_allowed":False}
