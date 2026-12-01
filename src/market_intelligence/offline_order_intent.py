"""Offline order-intent lifecycle ledger; deliberately not connected to brokers."""
from __future__ import annotations
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
SCHEMA="offline-order-intent/0.1.0"
_ALLOWED={"DRAFT":{"REVIEWED","REJECTED","CANCELLED"},"REVIEWED":{"PAPER_QUEUED","REJECTED","CANCELLED"},"PAPER_QUEUED":{"PAPER_OPEN","CANCELLED","EXPIRED"},"PAPER_OPEN":{"PAPER_PARTIAL","PAPER_FILLED","CANCELLED","EXPIRED"},"PAPER_PARTIAL":{"PAPER_FILLED","CANCELLED","EXPIRED"},"PAPER_FILLED":{"PAPER_CLOSED"},"PAPER_CLOSED":set(),"REJECTED":set(),"CANCELLED":set(),"EXPIRED":set()}
class OrderIntentError(ValueError):pass
def _ts(v):
 if not isinstance(v,str):raise OrderIntentError("timestamp must be ISO string")
 try:d=datetime.fromisoformat(v.replace("Z","+00:00"))
 except ValueError as e:raise OrderIntentError("invalid timestamp") from e
 if d.tzinfo is None or d.utcoffset() is None:raise OrderIntentError("timestamp must include timezone")
 return d.astimezone(timezone.utc).isoformat().replace("+00:00","Z")
def _canon(v):
 try:return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
 except (TypeError,ValueError) as e:raise OrderIntentError("payload must be strict JSON") from e
def _hash(v):return hashlib.sha256(_canon(v).encode()).hexdigest()
def create_intent(*,intent_id,instrument,side,created_at,decision_id,scenario_id,order_type,quantity,limit_price=None,stop_price=None,target_price=None,expiry=None,metadata=None):
 if not all(isinstance(x,str) and x.strip() for x in (intent_id,instrument,decision_id,scenario_id,order_type)):raise OrderIntentError("intent and trace identifiers required")
 side=str(side).upper()
 if side not in {"BUY","SELL"}:raise OrderIntentError("side must be BUY or SELL")
 try:q=float(quantity)
 except (TypeError,ValueError):raise OrderIntentError("quantity must be numeric")
 if not q>0 or not __import__('math').isfinite(q):raise OrderIntentError("quantity must be positive finite")
 prices={}
 for name,v in (("limit_price",limit_price),("stop_price",stop_price),("target_price",target_price)):
  if v is not None:
   try:f=float(v)
   except (TypeError,ValueError):raise OrderIntentError(name+" invalid")
   if not __import__('math').isfinite(f) or f<=0:raise OrderIntentError(name+" must be positive finite")
   prices[name]=f
 if order_type.upper() not in {"MARKET_REVIEW","LIMIT_REVIEW","STOP_REVIEW","STOP_LIMIT_REVIEW"}:raise OrderIntentError("unsupported review order type")
 if order_type.upper() in {"LIMIT_REVIEW","STOP_LIMIT_REVIEW"} and "limit_price" not in prices:raise OrderIntentError("limit review requires limit price")
 if expiry:_ts(expiry)
 body={"schema_version":SCHEMA,"intent_id":intent_id.strip(),"instrument":instrument.strip().upper(),"side":side,"created_at":_ts(created_at),"decision_id":decision_id,"scenario_id":scenario_id,"order_type":order_type.upper(),"quantity":q,**prices,"expiry":_ts(expiry) if expiry else None,"metadata":metadata or {},"status":"DRAFT","version":1,"history":[{"status":"DRAFT","at":_ts(created_at)}],"execution_authorized":False,"broker_submission_allowed":False}
 body["intent_hash"]=_hash(body);return body
def transition_intent(intent,*,to_status,at,reason,reference=None):
 if not isinstance(intent,dict) or intent.get("schema_version")!=SCHEMA:raise OrderIntentError("invalid intent schema")
 current=intent.get("status")
 if to_status not in _ALLOWED.get(current,set()):raise OrderIntentError("illegal transition "+str(current)+"->"+str(to_status))
 if not isinstance(reason,str) or not reason.strip():raise OrderIntentError("transition reason required")
 out=dict(intent);history=list(out.get("history",[]));event={"status":to_status,"at":_ts(at),"reason":reason.strip()}
 if reference is not None:event["reference"]=_canon(reference)
 history.append(event);out["history"]=history;out["status"]=to_status;out["version"]=int(out.get("version",0))+1
 out["execution_authorized"]=False;out["broker_submission_allowed"]=False;out["intent_hash"]=_hash({k:v for k,v in out.items() if k!="intent_hash"});return out
def persist_intent(directory,intent):
 if intent.get("schema_version")!=SCHEMA:raise OrderIntentError("invalid schema")
 path=Path(directory);path.mkdir(parents=True,exist_ok=True);target=path/(intent["intent_id"]+".json")
 data=_canon(intent)+"\n"
 if target.exists():
  existing=target.read_text(encoding="utf-8")
  if existing==data:return {"status":"IDEMPOTENT","path":str(target)}
  raise OrderIntentError("immutable intent exists with different content")
 tmp=target.with_suffix(".tmp");tmp.write_text(data,encoding="utf-8");tmp.replace(target)
 return {"status":"PERSISTED","path":str(target)}
