"""Risk-budget review bridge for portfolio shortlist; no execution authority."""
from __future__ import annotations
import hashlib,json
from .portfolio_risk_gate import evaluate_risk

def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def apply_portfolio_risk_budget_review(*,portfolio_review,risk_inputs,as_of):
 if not isinstance(portfolio_review,dict) or not isinstance(risk_inputs,dict):raise ValueError("review and risk input mappings required")
 if portfolio_review.get("as_of")!=as_of:raise ValueError("review cutoff mismatch")
 selected=portfolio_review.get("selected",[])
 rows=[];missing=[]
 for candidate in selected:
  sym=candidate.get("instrument")
  inputs=risk_inputs.get(sym)
  if not isinstance(inputs,dict) or inputs.get("as_of")!=as_of:
   rows.append({"instrument":sym,"opportunity_id":candidate.get("opportunity_id"),"status":"BLOCKED","reason_codes":["RISK_INPUTS_MISSING_OR_CUTOFF_MISMATCH"],"risk_gate":None});continue
  required=("equity","open_risk","proposed_risk","max_risk_fraction","max_total_risk_fraction")
  if any(k not in inputs for k in required):
   rows.append({"instrument":sym,"opportunity_id":candidate.get("opportunity_id"),"status":"BLOCKED","reason_codes":["RISK_INPUT_FIELDS_MISSING"],"risk_gate":None});continue
  gate=evaluate_risk(equity=inputs["equity"],open_risk=inputs["open_risk"],proposed_risk=inputs["proposed_risk"],max_risk_fraction=inputs["max_risk_fraction"],max_total_risk_fraction=inputs["max_total_risk_fraction"],exposure_by_asset=inputs.get("exposure_by_asset"),asset_limits=inputs.get("asset_limits"))
  rows.append({"instrument":sym,"opportunity_id":candidate.get("opportunity_id"),"status":"PASS_FOR_RISK_REVIEW" if gate.get("passed") else "BLOCKED","reason_codes":gate.get("errors",[]),"risk_gate":gate})
 result={"schema_version":"portfolio-shortlist-risk-review/0.1.0","as_of":as_of,"reviewed_count":len(rows),"risk_review_results":rows,"limitations":["Deterministic budget checks require caller-supplied values; no account or broker data is fetched.","Passing the budget gate is not trade authorization.","Risk gate cannot override data, execution, or account-level protective controls."],"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 result["review_hash"]=_hash(result);return result
