"""Config-to-snapshot candidate risk review. Fail-closed and review-only."""
from __future__ import annotations
from pathlib import Path
import json
from .explicit_risk_controls_loader import load_explicit_risk_controls

def review_snapshot_with_explicit_config(*,snapshot_path,controls_path,decision,expected_account_scope=None,pipeline_options=None):
 base={"status":"BLOCKED","execution_authorized":False,"order_submission_allowed":False}
 if not isinstance(decision,dict) or decision.get("classification")!="TRADE_CANDIDATE":
  return {**base,"reason_codes":["DECISION_NOT_TRADE_CANDIDATE"]}
 try: controls=load_explicit_risk_controls(controls_path,expected_account_scope=expected_account_scope)
 except Exception as exc:
  return {**base,"reason_codes":["EXPLICIT_RISK_CONFIG_INVALID"],"error_type":type(exc).__name__}
 # Raw optional control values are not silently promoted to pipeline kwargs.
 optional=controls["optional_controls"]
 if optional:
  return {**base,"reason_codes":["OPTIONAL_CONTROL_RECONSTRUCTION_NOT_IMPLEMENTED"],"config_hash":controls["config_hash"]}
 from .runtime_verified_snapshot_risk_review import review_verified_snapshot_package
 result=review_verified_snapshot_package(snapshot_path=snapshot_path,decision=decision,policy=controls["policy"],proposal=controls["proposal"],exposure_policy=controls["exposure_policy"],expected_account_scope=expected_account_scope,expected_symbol=controls["proposal"].symbol,pipeline_options=pipeline_options)
 result["config_hash"]=controls["config_hash"]
 result["config_schema"]=controls["schema"]
 result["approval_metadata"]=controls["approval_metadata"]
 result["execution_authorized"]=False
 result["order_submission_allowed"]=False
 result["limitations"]=list(result.get("limitations",[]))+controls["limitations"]
 return result

def review_from_files(*,snapshot_path,controls_path,decision_path,expected_account_scope=None):
 decision=json.loads(Path(decision_path).read_text(encoding="utf-8"))
 return review_snapshot_with_explicit_config(snapshot_path=snapshot_path,controls_path=controls_path,decision=decision,expected_account_scope=expected_account_scope)
