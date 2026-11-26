"""A-315: strict adapter from risk-review observations to shadow bridge packets."""
from __future__ import annotations
from .decision_risk_bridge import build_decision_risk_bridge

def adapt_risk_review(*, decision:dict, risk_review:dict, as_of:str)->dict:
 if not isinstance(decision,dict) or not isinstance(risk_review,dict): raise ValueError("decision and risk_review must be objects")
 required=("classification","risk_review_summary","execution_authorized")
 missing=[k for k in required if k not in risk_review]
 blockers=[]
 if missing: blockers.extend("RISK_FIELD_MISSING:"+k for k in missing)
 summary=risk_review.get("risk_review_summary")
 if not isinstance(summary,dict): blockers.append("RISK_SUMMARY_NOT_OBJECT")
 if risk_review.get("execution_authorized") is not False: blockers.append("RISK_EXECUTION_FLAG_NOT_FALSE")
 bridge_decision={**decision,"decision_type":decision.get("decision_type") or decision.get("classification")}
 bridge=build_decision_risk_bridge(decision=bridge_decision,risk_review=risk_review,as_of=as_of)
 result={"schema_version":"risk-pipeline-adapter/0.1.0","decision_id":decision.get("decision_id"),"bridge":bridge,"adapter_blockers":sorted(set(blockers)),"status":"BLOCKED" if blockers or bridge.get("status")=="BLOCKED" else "PASS_FOR_SHADOW_REVIEW","execution_authorized":False,"order_submission_allowed":False,"limitations":["Adapter validates declared risk-review shape and bridge rules only; it does not independently calculate or authenticate risk."]}
 return result
