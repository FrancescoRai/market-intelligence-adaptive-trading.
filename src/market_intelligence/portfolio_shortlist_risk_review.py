"""Risk-budget review bridge for portfolio shortlist; no execution authority."""
from __future__ import annotations
import hashlib,json
from datetime import datetime,timezone
from decimal import Decimal,InvalidOperation
from .portfolio_risk_gate import evaluate_risk

def _hash(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def _snapshot_number(value):
 if isinstance(value,bool) or value is None:return None
 try:value=Decimal(str(value))
 except (InvalidOperation,TypeError,ValueError):return None
 return value if value.is_finite() else None

def _snapshot_time(value):
 if not isinstance(value,str):return None
 try:parsed=datetime.fromisoformat(value.replace("Z","+00:00"))
 except ValueError:return None
 if parsed.tzinfo is None or parsed.utcoffset() is None:return None
 return parsed.astimezone(timezone.utc).isoformat()

def apply_portfolio_risk_budget_review(*,portfolio_review,risk_inputs,as_of):
 if not isinstance(portfolio_review,dict) or not isinstance(risk_inputs,dict):raise ValueError("review and risk input mappings required")
 if portfolio_review.get("as_of")!=as_of:raise ValueError("review cutoff mismatch")
 cutoff_time=_snapshot_time(as_of)
 if cutoff_time is None:raise ValueError("portfolio risk cutoff must be timezone-aware")
 selected=portfolio_review.get("selected",[])
 rows=[];eligible=[]
 required=("equity","open_risk","proposed_risk","max_risk_fraction","max_total_risk_fraction","portfolio_snapshot_id","account_scope","source","observed_at","max_snapshot_age_seconds")
 for candidate in selected:
  sym=candidate.get("instrument")
  inputs=risk_inputs.get(sym)
  if not isinstance(inputs,dict) or inputs.get("as_of")!=as_of:
   rows.append({"instrument":sym,"opportunity_id":candidate.get("opportunity_id"),"status":"BLOCKED","reason_codes":["RISK_INPUTS_MISSING_OR_CUTOFF_MISMATCH"],"risk_gate":None});continue
  if any(k not in inputs for k in required):
   rows.append({"instrument":sym,"opportunity_id":candidate.get("opportunity_id"),"status":"BLOCKED","reason_codes":["RISK_INPUT_FIELDS_MISSING"],"risk_gate":None});continue
  observed_at=_snapshot_time(inputs["observed_at"])
  max_age=inputs["max_snapshot_age_seconds"]
  if (not isinstance(inputs["portfolio_snapshot_id"],str) or not inputs["portfolio_snapshot_id"].strip()
      or not isinstance(inputs["account_scope"],str) or not inputs["account_scope"].strip()
      or not isinstance(inputs["source"],str) or not inputs["source"].strip()
      or observed_at is None or observed_at>cutoff_time
      or isinstance(max_age,bool) or not isinstance(max_age,int) or max_age<0
      or (observed_at is not None and (datetime.fromisoformat(cutoff_time)-datetime.fromisoformat(observed_at)).total_seconds()>max_age)):
   rows.append({"instrument":sym,"opportunity_id":candidate.get("opportunity_id"),"status":"BLOCKED","reason_codes":["PORTFOLIO_SNAPSHOT_IDENTITY_OR_TIME_INVALID"],"risk_gate":None});continue
  eligible.append((candidate,inputs))

 fingerprints=set();invalid_snapshot_numbers=False
 for _,inputs in eligible:
  numeric=tuple(_snapshot_number(inputs.get(key)) for key in ("equity","open_risk","max_total_risk_fraction"))
  if any(value is None for value in numeric):
   invalid_snapshot_numbers=True
   fingerprints.add(("INVALID_NUMERIC_PORTFOLIO_SNAPSHOT",))
  else:
   fingerprints.add((inputs["portfolio_snapshot_id"],inputs["account_scope"],inputs["source"],observed_at,inputs["max_snapshot_age_seconds"],*numeric))
 if len(fingerprints)>1:
  for candidate,inputs in eligible:
   rows.append({"instrument":candidate.get("instrument"),"opportunity_id":candidate.get("opportunity_id"),"status":"BLOCKED",
    "reason_codes":["PORTFOLIO_RISK_SNAPSHOT_INCONSISTENT"],"risk_gate":None,
    "portfolio_snapshot_id":inputs["portfolio_snapshot_id"],"account_scope":inputs["account_scope"]})
 else:
  reserved=_snapshot_number(eligible[0][1].get("open_risk")) if eligible else Decimal("0")
  for candidate,inputs in eligible:
   sym=candidate.get("instrument");before=reserved
   gate=evaluate_risk(equity=inputs["equity"],open_risk=float(before) if before is not None else inputs["open_risk"],
    proposed_risk=inputs["proposed_risk"],max_risk_fraction=inputs["max_risk_fraction"],
    max_total_risk_fraction=inputs["max_total_risk_fraction"],exposure_by_asset=inputs.get("exposure_by_asset"),asset_limits=inputs.get("asset_limits"))
   passed=gate.get("passed") is True
   proposed=_snapshot_number(inputs.get("proposed_risk"))
   if passed and proposed is not None:reserved+=proposed
   rows.append({"instrument":sym,"opportunity_id":candidate.get("opportunity_id"),
    "status":"PASS_FOR_RISK_REVIEW" if passed else "BLOCKED","reason_codes":gate.get("errors",[]),"risk_gate":gate,
    "portfolio_snapshot_id":inputs["portfolio_snapshot_id"],"account_scope":inputs["account_scope"],
    "reserved_risk_before":str(before) if before is not None else None,
    "reserved_risk_after":str(reserved) if reserved is not None else None})
 result={"schema_version":"portfolio-shortlist-risk-review/0.2.0","as_of":as_of,"reviewed_count":len(rows),"risk_review_results":rows,
  "portfolio_snapshot_consistency":"BLOCKED" if invalid_snapshot_numbers or len(fingerprints)>1 else ("PASS" if eligible else "NOT_CONFIGURED"),
  "portfolio_snapshot_provenance":({"snapshot_id":eligible[0][1]["portfolio_snapshot_id"],"account_scope":eligible[0][1]["account_scope"],"source":eligible[0][1]["source"],"observed_at":_snapshot_time(eligible[0][1]["observed_at"]),"max_snapshot_age_seconds":eligible[0][1]["max_snapshot_age_seconds"]} if eligible and len(fingerprints)==1 else None),
  "limitations":["Deterministic budget checks require caller-supplied, account-scope-matched portfolio snapshot values; no account or broker data is fetched.","Snapshot source and observed time are recorded but are not independently authenticated by this gate.","Proposed candidate stop-risk is reserved in selection order so later candidates cannot reuse the same budget.","Passing the budget gate is not trade authorization.","Risk gate cannot override data, execution, or account-level protective controls."],"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 result["review_hash"]=_hash(result);return result
