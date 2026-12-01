"""Strict opportunity/decision bridge into a review-only order intent draft."""
from __future__ import annotations
from .offline_order_intent import create_intent
SCHEMA="review-to-order-intent-bridge/0.1.0"
def bridge_review_to_order_intent(*,opportunity_assessment,decision,bridge,as_of,intent_id,quantity,order_type,limit_price=None,stop_price=None,target_price=None,expiry=None,metadata=None):
 if not all(isinstance(x,dict) for x in (opportunity_assessment,decision,bridge)):raise ValueError("review artifacts must be objects")
 cutoff=str(as_of)
 checks={"assessment_cutoff":opportunity_assessment.get("as_of"),"decision_cutoff":decision.get("as_of"),"bridge_cutoff":bridge.get("as_of")}
 blockers=[]
 for name,t in checks.items():
  if t and t!=cutoff:blockers.append(name.upper()+"_MISMATCH")
 if bridge.get("status")!="CONSISTENT_FOR_REVIEW":blockers.append("BRIDGE_NOT_CONSISTENT_FOR_REVIEW")
 if bridge.get("execution_authorized") is True or bridge.get("order_submission_allowed") is True:blockers.append("BRIDGE_UNSAFE_AUTHORIZATION_FLAG")
 selected=opportunity_assessment.get("selected_opportunity_id")
 row=next((x for x in opportunity_assessment.get("opportunities",[]) if isinstance(x,dict) and x.get("opportunity_id")==selected),None)
 if not selected or not row:blockers.append("NO_SELECTED_OPPORTUNITY")
 if decision.get("classification")!="TRADE_CANDIDATE":blockers.append("DECISION_NOT_TRADE_CANDIDATE")
 if row and row.get("scenario_id")!=decision.get("selected_scenario_id"):blockers.append("SCENARIO_ID_MISMATCH")
 if row and row.get("classification") not in {"REVIEWABLE","SELECTED","ACTIVE_REVIEW"}:blockers.append("OPPORTUNITY_NOT_REVIEWABLE")
 if row and (row.get("blockers") or row.get("conflicts")):blockers.append("OPPORTUNITY_HAS_BLOCKERS_OR_CONFLICTS")
 if blockers:return {"schema_version":SCHEMA,"status":"BLOCKED","as_of":cutoff,"opportunity_id":selected,"decision_id":decision.get("decision_id"),"scenario_id":decision.get("selected_scenario_id"),"blockers":sorted(set(blockers)),"order_intent":None,"execution_authorized":False,"order_submission_allowed":False}
 if not row.get("direction") and not decision.get("direction"):return {"schema_version":SCHEMA,"status":"BLOCKED","as_of":cutoff,"blockers":["DIRECTION_MISSING"],"order_intent":None,"execution_authorized":False,"order_submission_allowed":False}
 direction=str(row.get("direction") or decision.get("direction")).upper()
 if direction not in {"BUY","SELL"}:return {"schema_version":SCHEMA,"status":"BLOCKED","as_of":cutoff,"blockers":["DIRECTION_INVALID"],"order_intent":None,"execution_authorized":False,"order_submission_allowed":False}
 intent=create_intent(intent_id=intent_id,instrument=decision.get("instrument") or opportunity_assessment.get("instrument"),side=direction,created_at=cutoff,decision_id=decision.get("decision_id"),scenario_id=row.get("scenario_id"),order_type=order_type,quantity=quantity,limit_price=limit_price,stop_price=stop_price,target_price=target_price,expiry=expiry,metadata={"bridge_schema":SCHEMA,"opportunity_id":selected,"review_bridge_hash":bridge.get("bridge_hash"),"operator_supplied_metadata":metadata or {}})
 return {"schema_version":SCHEMA,"status":"DRAFT_CREATED","as_of":cutoff,"opportunity_id":selected,"decision_id":decision.get("decision_id"),"scenario_id":row.get("scenario_id"),"order_intent":intent,"warnings":["Draft is administrative only and is not paper/live execution.","Quantity and order parameters are supplied explicitly; this bridge does not calculate sizing."],"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
