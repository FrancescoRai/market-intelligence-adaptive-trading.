"""Controlled bridge from a reviewed decision lifecycle to durable offline order intent."""
from __future__ import annotations
import hashlib,json
from datetime import datetime,timezone
from .decision_lifecycle_manager import DecisionLifecycleStore
from .offline_order_intent import _hash as intent_hash
from .order_intent_store import OrderIntentEventStore,OrderIntentStoreError
from .review_to_order_intent_bridge import bridge_review_to_order_intent
SCHEMA="decision-order-intent-coordination/0.1.0"
def _instant(value):
 if not isinstance(value,str):raise ValueError("timezone-aware timestamp required")
 d=datetime.fromisoformat(value.replace("Z","+00:00"))
 if d.tzinfo is None or d.utcoffset() is None:raise ValueError("timezone-aware timestamp required")
 return d.astimezone(timezone.utc)
def _digest(value):
 return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def coordinate_decision_to_order_intent(*,opportunity_assessment,decision,consistency_bridge,as_of,intent_id,quantity,order_type,decision_lifecycle_path,order_intent_store_path,operator_actor,limit_price=None,stop_price=None,target_price=None,expiry=None,metadata=None):
 cutoff=_instant(as_of)
 if not isinstance(decision,dict) or not isinstance(opportunity_assessment,dict) or not isinstance(consistency_bridge,dict):raise ValueError("review packets must be objects")
 decision_id=decision.get("decision_id")
 if not isinstance(decision_id,str) or not decision_id.strip():raise ValueError("decision_id required")
 if not isinstance(operator_actor,str) or not operator_actor.strip():raise ValueError("operator actor required")
 for name,packet in (("decision",decision),("opportunity",opportunity_assessment),("consistency_bridge",consistency_bridge)):
  stamp=packet.get("as_of")
  if stamp and _instant(stamp)!=cutoff:raise ValueError(name+" cutoff mismatch")
 lifecycle=DecisionLifecycleStore(decision_lifecycle_path)
 current=lifecycle.get(decision_id)
 decision_snapshot_hash=_digest(decision)
 if current is None:
  current=lifecycle.initialize(decision_id,at=cutoff.isoformat(),actor=operator_actor,reason="Decision admitted to administrative order review",payload={"instrument":decision.get("instrument"),"scenario_id":decision.get("selected_scenario_id"),"decision_snapshot_hash":decision_snapshot_hash,"source":"DECISION_ORDER_INTENT_COORDINATOR"})
 else:
  if current["state"] not in {"OPEN","REVISED"}:return {"schema_version":SCHEMA,"status":"BLOCKED","reason":"DECISION_LIFECYCLE_NOT_OPEN","decision_state":current["state"],"decision_id":decision_id,"order_intent":None,"execution_authorized":False,"order_submission_allowed":False}
  payload=current.get("latest_payload",{})
  if payload.get("instrument") and decision.get("instrument") and payload["instrument"]!=decision["instrument"]:return {"schema_version":SCHEMA,"status":"BLOCKED","reason":"DECISION_INSTRUMENT_MISMATCH","decision_id":decision_id,"order_intent":None,"execution_authorized":False,"order_submission_allowed":False}
  if payload.get("scenario_id") and decision.get("selected_scenario_id") and payload["scenario_id"]!=decision["selected_scenario_id"]:return {"schema_version":SCHEMA,"status":"BLOCKED","reason":"DECISION_SCENARIO_MISMATCH","decision_id":decision_id,"order_intent":None,"execution_authorized":False,"order_submission_allowed":False}
 normalized_opportunity=dict(opportunity_assessment);normalized_decision=dict(decision);normalized_bridge=dict(consistency_bridge)
 for packet in (normalized_opportunity,normalized_decision,normalized_bridge):
  if packet.get("as_of"):packet["as_of"]=cutoff.isoformat()
 bridge=bridge_review_to_order_intent(opportunity_assessment=normalized_opportunity,decision=normalized_decision,bridge=normalized_bridge,as_of=cutoff.isoformat(),intent_id=intent_id,quantity=quantity,order_type=order_type,limit_price=limit_price,stop_price=stop_price,target_price=target_price,expiry=expiry,metadata=metadata)
 if bridge.get("status")!="DRAFT_CREATED":
  return {"schema_version":SCHEMA,"status":"BLOCKED","reason":"REVIEW_TO_INTENT_BRIDGE_REJECTED","bridge_result":bridge,"decision_lifecycle":current,"order_intent":None,"execution_authorized":False,"order_submission_allowed":False}
 store=OrderIntentEventStore(order_intent_store_path)
 existing=store.get(intent_id)
 if existing:
  if intent_hash(existing["snapshot"])!=intent_hash(bridge["order_intent"]):
   return {"schema_version":SCHEMA,"status":"BLOCKED","reason":"INTENT_ID_COLLISION","decision_id":decision_id,"order_intent":None,"execution_authorized":False,"order_submission_allowed":False}
  persisted=existing;persist_status="IDEMPOTENT"
 else:
  persisted=store.initialize(bridge["order_intent"],reason="Created from validated decision and opportunity review")
  persist_status="PERSISTED"
 result={"schema_version":SCHEMA,"status":persist_status,"as_of":cutoff.isoformat(),"decision_id":decision_id,"decision_lifecycle_state":current["state"],"decision_lifecycle_version":current["version"],"decision_lifecycle_hash":current["lifecycle_hash"],"opportunity_id":bridge.get("opportunity_id"),"scenario_id":bridge.get("scenario_id"),"intent_id":intent_id,"intent_status":persisted["status"],"intent_version":persisted["version"],"intent_event_hash":persisted["event_hash"],"warnings":bridge.get("warnings",[]),"policy":{"administrative_review_only":True,"execution_authorized":False,"order_submission_allowed":False,"broker_connection_allowed":False,"live_trading_enabled":False}}
 result["coordination_hash"]=_digest(result);return result
