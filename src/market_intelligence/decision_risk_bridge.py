"""A-308 fail-closed decision/risk observation bridge."""
from __future__ import annotations
import hashlib,json

def _canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)
def build_bridge(*,as_of:str,review:dict,risk_observation:dict,decision_observation:dict|None=None)->dict:
 if not isinstance(review,dict) or not isinstance(risk_observation,dict):raise ValueError("review and risk_observation must be objects")
 ref=review.get("review_id") or review.get("review_hash") or review.get("input_fingerprint"); blockers=[]
 if not ref:blockers.append("REVIEW_ID_MISSING")
 if review.get("execution_authorized") is True:blockers.append("REVIEW_CANNOT_AUTHORIZE_EXECUTION")
 if risk_observation.get("status") not in {"PASS","WITHIN_LIMIT","APPROVED"}:blockers.append("RISK_NOT_PASS")
 if risk_observation.get("hard_veto") is True:blockers.append("RISK_HARD_VETO")
 if risk_observation.get("data_integrity") not in {"PASS","VERIFIED"}:blockers.append("RISK_DATA_INTEGRITY_UNVERIFIED")
 if risk_observation.get("point_in_time_valid") is not True:blockers.append("PIT_VALIDITY_UNVERIFIED")
 if decision_observation and decision_observation.get("classification") not in {"TRADE_CANDIDATE","NO_TRADE","DEFER"}:blockers.append("DECISION_CLASSIFICATION_UNSUPPORTED")
 packet={"schema_version":"decision-risk-bridge/0.1.0","as_of":as_of,"review_ref":str(ref),"decision_observation":decision_observation or review.get("decision_assessment",{}),"risk_observation":risk_observation,"blockers":sorted(set(blockers)),"status":"BLOCKED" if blockers else "REVIEW_PASS","execution_authorized":False,"paper_execution_enabled":False,"live_trading_enabled":False,"limitations":["Risk observations are inputs and are not independently authenticated here.","REVIEW_PASS is not execution authorization; broker/account checks remain outside this bridge."]}
 packet["packet_hash"]=hashlib.sha256(_canonical(packet).encode()).hexdigest();return packet

def build_decision_risk_bridge(*,decision:dict,risk_review:dict,as_of:str)->dict:
 if not isinstance(decision,dict) or not isinstance(risk_review,dict):raise ValueError("decision and risk_review must be objects")
 blockers=[]
 if not decision.get("decision_id"):blockers.append("DECISION_ID_MISSING")
 if decision.get("decision_type")!="TRADE_CANDIDATE":blockers.append("DECISION_NOT_TRADE_CANDIDATE")
 if risk_review.get("classification")!="PASS_FOR_RISK_REVIEW":blockers.append("RISK_PIPELINE_NOT_PASS")
 if risk_review.get("execution_authorized") is not False:blockers.append("RISK_EXECUTION_FLAG_INVALID")
 summary=risk_review.get("risk_review_summary")
 if not isinstance(summary,dict) or summary.get("classification")!="PASS_FOR_RISK_REVIEW":blockers.append("RISK_SUMMARY_NOT_PASS")
 if not isinstance(summary,dict) or summary.get("blocked_components"):blockers.append("RISK_COMPONENTS_BLOCKED")
 payload={"schema_version":"decision-risk-bridge/0.1.0","decision_id":decision.get("decision_id"),"instrument":decision.get("instrument"),"as_of":as_of,"decision_type":decision.get("decision_type"),"risk_classification":risk_review.get("classification"),"candidate_volume":risk_review.get("sizing",{}).get("candidate_volume") if isinstance(risk_review.get("sizing"),dict) else None,"risk_reason_codes":summary.get("reason_codes",[]) if isinstance(summary,dict) else [],"status":"BLOCKED" if blockers else "PASS_FOR_SHADOW_REVIEW","blockers":sorted(set(blockers)),"execution_authorized":False,"order_submission_allowed":False,"limitations":["PASS is only a shadow-review candidate and does not authorize execution.","Risk input snapshots and policies are caller-supplied and not independently fetched."]}
 payload["bridge_hash"]=hashlib.sha256(_canonical(payload).encode()).hexdigest();return payload
