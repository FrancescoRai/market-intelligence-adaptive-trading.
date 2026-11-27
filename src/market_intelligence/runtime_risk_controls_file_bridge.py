"""Review a snapshot package using an explicit controls file; review-only."""
from __future__ import annotations
def review_snapshot_with_controls_file(*,snapshot_path,controls_path,expected_account_scope=None,pipeline_options=None,decision=None):
 base={"status":"BLOCKED","execution_authorized":False,"order_submission_allowed":False}
 from .explicit_risk_controls_loader import load_explicit_risk_controls
 try:
  controls=load_explicit_risk_controls(controls_path,expected_account_scope=expected_account_scope)
 except Exception as exc:
  return {**base,"reason_codes":["RISK_CONTROLS_FILE_INVALID"],"error_type":type(exc).__name__}
 if decision is None or not isinstance(decision,dict):
  return {**base,"reason_codes":["DECISION_OBJECT_REQUIRED"],"controls_hash":controls["config_hash"]}
 from .runtime_verified_snapshot_risk_review import review_verified_snapshot_package
 options=pipeline_options or {}
 if not isinstance(options,dict):return {**base,"reason_codes":["PIPELINE_OPTIONS_MUST_BE_MAPPING"],"controls_hash":controls["config_hash"]}
 if set(options).intersection({"account","instrument","policy","proposal","exposure_snapshot","exposure_policy"}):
  return {**base,"reason_codes":["PIPELINE_OPTIONS_OVERRIDE_REQUIRED_INPUTS"],"controls_hash":controls["config_hash"]}
 r=review_verified_snapshot_package(snapshot_path=snapshot_path,decision=decision,policy=controls["policy"],proposal=controls["proposal"],exposure_policy=controls["exposure_policy"],expected_account_scope=expected_account_scope,pipeline_options=options)
 r["controls_hash"]=controls["config_hash"]
 r["controls_validation_status"]=controls["status"]
 r["approval_metadata"]=controls["approval_metadata"]
 r["optional_controls_not_applied"]=sorted(controls["optional_controls"])
 r["limitations"]=list(r.get("limitations",[]))+["Optional raw configuration entries are intentionally not activated by this bridge."]
 return r
