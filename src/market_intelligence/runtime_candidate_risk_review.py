"""Explicit-input risk review entrypoint for shadow decisions; fail-closed."""
from __future__ import annotations
from dataclasses import fields,is_dataclass
from decimal import Decimal
def run_candidate_risk_review(*,decision,inputs=None):
 if not isinstance(decision,dict):raise ValueError("decision must be object")
 if decision.get("classification")!="TRADE_CANDIDATE":
  return {"schema_version":"runtime-risk-review/0.1.0","status":"NOT_APPLICABLE","reason_codes":["DECISION_NOT_TRADE_CANDIDATE"],"execution_authorized":False}
 from .risk_input_bundle_validator import validate_candidate_risk_input_bundle\n validation=validate_candidate_risk_input_bundle(inputs)\n if validation["status"]=="BLOCKED":\n  return {"schema_version":"runtime-risk-review/0.1.0","status":"BLOCKED","reason_codes":validation["reason_codes"],"execution_authorized":False,"order_submission_allowed":False,"decision_id":decision.get("decision_id")}\n if not isinstance(inputs,dict):
  return {"schema_version":"runtime-risk-review/0.1.0","status":"BLOCKED","reason_codes":["RISK_INPUTS_NOT_SUPPLIED"],"execution_authorized":False,"decision_id":decision.get("decision_id")}
 required=("account","instrument","policy","proposal","exposure_snapshot","exposure_policy")
 missing=[k for k in required if k not in inputs or inputs[k] is None]
 if missing:return {"schema_version":"runtime-risk-review/0.1.0","status":"BLOCKED","reason_codes":["RISK_INPUT_MISSING:"+k for k in missing],"execution_authorized":False,"decision_id":decision.get("decision_id")}
 from .candidate_risk_pipeline import assess_candidate_risk
 try:
  review=assess_candidate_risk(**inputs)
 except Exception as exc:
  return {"schema_version":"runtime-risk-review/0.1.0","status":"BLOCKED","reason_codes":["RISK_PIPELINE_EXCEPTION"],"error_type":type(exc).__name__,"execution_authorized":False,"decision_id":decision.get("decision_id")}
 from .risk_pipeline_adapter import adapt_risk_review
 adapted=adapt_risk_review(decision=decision,risk_review=review,as_of=decision.get("as_of"))
 return {"schema_version":"runtime-risk-review/0.1.0","status":"PASS_FOR_SHADOW_REVIEW" if adapted["status"]=="PASS_FOR_SHADOW_REVIEW" else "BLOCKED","decision_id":decision.get("decision_id"),"risk_review":review,"bridge":adapted,"execution_authorized":False,"order_submission_allowed":False}
