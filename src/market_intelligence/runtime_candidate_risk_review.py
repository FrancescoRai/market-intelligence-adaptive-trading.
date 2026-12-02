"""Explicit-input risk review entrypoint for shadow decisions; fail-closed."""
from __future__ import annotations
def run_candidate_risk_review(*,decision,inputs=None):
 if not isinstance(decision,dict):raise ValueError("decision must be object")
 base={"schema_version":"runtime-risk-review/0.2.0","decision_id":decision.get("decision_id"),"execution_authorized":False,"order_submission_allowed":False}
 if decision.get("classification")!="TRADE_CANDIDATE":
  return {**base,"status":"NOT_APPLICABLE","reason_codes":["DECISION_NOT_TRADE_CANDIDATE"]}
 if isinstance(inputs,dict) and inputs.get("_loader_error"):
  return {**base,"status":"BLOCKED","reason_codes":["RISK_INPUT_PACKAGE_LOAD_FAILED"],"input_error":str(inputs["_loader_error"])}
 from .risk_input_bundle_validator import validate_candidate_risk_input_bundle
 validation=validate_candidate_risk_input_bundle(inputs,as_of=decision.get("as_of"),instrument=decision.get("instrument") or decision.get("symbol"))
 if validation["status"]!="STRUCTURAL_PASS":
  return {**base,"status":"BLOCKED","reason_codes":validation["reason_codes"],"input_validation":validation}
 from .candidate_risk_pipeline import assess_candidate_risk
 try:
  review=assess_candidate_risk(**inputs)
 except Exception as exc:
  return {**base,"status":"BLOCKED","reason_codes":["RISK_PIPELINE_EXCEPTION"],"error_type":type(exc).__name__,"input_validation":validation}
 from .risk_pipeline_adapter import adapt_risk_review
 adapted=adapt_risk_review(decision=decision,risk_review=review,as_of=decision.get("as_of"))
 return {**base,"status":"PASS_FOR_SHADOW_REVIEW" if adapted["status"]=="PASS_FOR_SHADOW_REVIEW" else "BLOCKED","reason_codes":[] if adapted["status"]=="PASS_FOR_SHADOW_REVIEW" else adapted.get("adapter_blockers",[]),"input_validation":validation,"risk_review":review,"bridge":adapted}
