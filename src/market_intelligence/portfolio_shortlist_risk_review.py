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

def apply_portfolio_risk_budget_review(*,portfolio_review,risk_inputs,as_of,margin_reviews=None,daily_loss_reviews=None):
 if not isinstance(portfolio_review,dict) or not isinstance(risk_inputs,dict):raise ValueError("review and risk input mappings required")
 if portfolio_review.get("as_of")!=as_of:raise ValueError("review cutoff mismatch")
 cutoff_time=_snapshot_time(as_of)
 if cutoff_time is None:raise ValueError("portfolio risk cutoff must be timezone-aware")
 selected=portfolio_review.get("selected",[])
 margin_requested=bool(isinstance(margin_reviews,dict) and any(margin_reviews.get(c.get("instrument")) is not None for c in selected if isinstance(c,dict)))
 daily_loss_requested=bool(isinstance(daily_loss_reviews,dict) and any(daily_loss_reviews.get(c.get("instrument")) is not None for c in selected if isinstance(c,dict)))
 rows=[];eligible=[];margin_configured=margin_requested
 daily_loss_configured=daily_loss_requested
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
  margin=(margin_reviews or {}).get(sym) if isinstance(margin_reviews,dict) else None
  daily=(daily_loss_reviews or {}).get(sym) if isinstance(daily_loss_reviews,dict) else None
  eligible.append((candidate,inputs,margin,daily))

 fingerprints=set();invalid_snapshot_numbers=False
 for _,inputs,_,_ in eligible:
  numeric=tuple(_snapshot_number(inputs.get(key)) for key in ("equity","open_risk","max_total_risk_fraction"))
  if any(value is None for value in numeric):
   invalid_snapshot_numbers=True
   fingerprints.add(("INVALID_NUMERIC_PORTFOLIO_SNAPSHOT",))
  else:
   fingerprints.add((inputs["portfolio_snapshot_id"],inputs["account_scope"],inputs["source"],_snapshot_time(inputs["observed_at"]),inputs["max_snapshot_age_seconds"],*numeric))
 if len(fingerprints)>1:
  for candidate,inputs,_,_ in eligible:
   rows.append({"instrument":candidate.get("instrument"),"opportunity_id":candidate.get("opportunity_id"),"status":"BLOCKED",
    "reason_codes":["PORTFOLIO_RISK_SNAPSHOT_INCONSISTENT"],"risk_gate":None,
    "portfolio_snapshot_id":inputs["portfolio_snapshot_id"],"account_scope":inputs["account_scope"]})
 else:
  margin_fingerprints=set();margin_invalid=False
  if margin_configured:
   for candidate,inputs,margin,_ in eligible:
    review=margin.get("review") if isinstance(margin,dict) else None
    policy=margin.get("policy") if isinstance(margin,dict) else None
    vals=tuple(_snapshot_number(review.get(key)) for key in ("current_margin","candidate_margin_requirement","free_margin_before")) if isinstance(review,dict) else ()
    min_free=_snapshot_number(policy.get("minimum_free_margin_after")) if isinstance(policy,dict) else None
    min_level=_snapshot_number(policy.get("minimum_margin_level_percent_after")) if isinstance(policy,dict) and policy.get("minimum_margin_level_percent_after") is not None else None
    if (not isinstance(review,dict) or review.get("status")!="PASS_FOR_RISK_REVIEW"
        or not isinstance(policy,dict) or not all(isinstance(v,str) and v.strip() for v in (review.get("evidence_snapshot_id"),review.get("evidence_source"),review.get("calculation_basis")))
        or review.get("evidence_snapshot_id")!=inputs.get("portfolio_snapshot_id")
        or any(v is None or v<0 for v in vals) or min_free is None or min_free<0
        or (policy.get("minimum_margin_level_percent_after") is not None and (min_level is None or min_level<0))):
     margin_invalid=True
     continue
    equity=_snapshot_number(inputs.get("equity")); current,req,free=vals
    used=_snapshot_number(review.get("projected_margin_used"));projected_free=_snapshot_number(review.get("projected_free_margin"));level=_snapshot_number(review.get("projected_margin_level_percent"))
    if (used!=current+req or projected_free!=free-req or (current+req>0 and (level is None or abs(level-(equity/(current+req)*Decimal(100)))>Decimal("0.000001")))
        or (current+req<=0 and level is not None)):
     margin_invalid=True;continue
    currency=inputs.get("account_currency")
    if not isinstance(currency,str) or len(currency)!=3 or not currency.isalpha():
     margin_invalid=True;continue
    margin_fingerprints.add((inputs.get("portfolio_snapshot_id"),inputs.get("account_scope"),inputs.get("source"),currency.upper(),equity,current,free,min_free,min_level,review.get("calculation_basis"),review.get("evidence_source")))
   if margin_invalid or len(margin_fingerprints)!=1:
    for candidate,inputs,_,_ in eligible:
     rows.append({"instrument":candidate.get("instrument"),"opportunity_id":candidate.get("opportunity_id"),"status":"BLOCKED","reason_codes":["PORTFOLIO_MARGIN_EVIDENCE_INCOMPLETE_OR_INCONSISTENT"],"risk_gate":None})
    margin_configured=False
  daily_fingerprints=set();daily_invalid=False
  if daily_loss_configured:
   for candidate,inputs,_,daily in eligible:
    review=daily.get("review") if isinstance(daily,dict) else None
    policy=daily.get("policy") if isinstance(daily,dict) else None
    if not isinstance(review,dict) or not isinstance(policy,dict) or review.get("status")!="PASS_DAILY_LOSS_REVIEW":
     daily_invalid=True;continue
    baseline=_snapshot_number(review.get("baseline_equity"));current=_snapshot_number(review.get("current_equity"));loss=_snapshot_number(review.get("loss_amount"));fraction=_snapshot_number(review.get("loss_fraction"))
    max_fraction=_snapshot_number(policy.get("max_loss_fraction"));max_amount=_snapshot_number(policy.get("max_loss_amount")) if policy.get("max_loss_amount") is not None else None
    expected_loss=max(Decimal("0"),baseline-current) if baseline is not None and current is not None else None
    expected_fraction=expected_loss/baseline if expected_loss is not None and baseline is not None and baseline>0 else None
    session_date=review.get("session_date_utc")
    currency=inputs.get("account_currency")
    if (baseline is None or baseline<=0 or current is None or current<=0 or loss!=expected_loss or fraction!=expected_fraction
        or max_fraction is None or max_fraction<=0 or max_fraction>1 or (policy.get("max_loss_amount") is not None and (max_amount is None or max_amount<=0))
        or review.get("current_snapshot_id")!=inputs.get("portfolio_snapshot_id") or current!=_snapshot_number(inputs.get("equity"))
        or not isinstance(review.get("baseline_snapshot_id"),str) or not review.get("baseline_snapshot_id").strip()
        or session_date!=_snapshot_time(as_of)[:10] or not isinstance(currency,str) or len(currency)!=3 or not currency.isalpha()):
     daily_invalid=True;continue
    daily_fingerprints.add((review.get("baseline_snapshot_id"),review.get("current_snapshot_id"),session_date,baseline,current,currency.upper(),max_fraction,max_amount))
   if daily_invalid or len(daily_fingerprints)!=1:
    for candidate,inputs,_,_ in eligible:
     rows.append({"instrument":candidate.get("instrument"),"opportunity_id":candidate.get("opportunity_id"),"status":"BLOCKED","reason_codes":["PORTFOLIO_DAILY_LOSS_EVIDENCE_INCOMPLETE_OR_INCONSISTENT"],"risk_gate":None})
    daily_loss_configured=False
  reserved=_snapshot_number(eligible[0][1].get("open_risk")) if eligible else Decimal("0")
  margin_reserved=Decimal("0")
  daily_loss_reserved=Decimal("0")
  for candidate,inputs,margin,daily in ([] if rows and (margin_requested or daily_loss_requested) else eligible):
   sym=candidate.get("instrument");before=reserved
   gate=evaluate_risk(equity=inputs["equity"],open_risk=float(before) if before is not None else inputs["open_risk"],
    proposed_risk=inputs["proposed_risk"],max_risk_fraction=inputs["max_risk_fraction"],
    max_total_risk_fraction=inputs["max_total_risk_fraction"],exposure_by_asset=inputs.get("exposure_by_asset"),asset_limits=inputs.get("asset_limits"))
   passed=gate.get("passed") is True
   proposed=_snapshot_number(inputs.get("proposed_risk"))
   daily_result=None
   if daily_loss_requested:
    review=daily.get("review") if isinstance(daily,dict) else {}
    policy=daily.get("policy") if isinstance(daily,dict) else {}
    base=_snapshot_number(review.get("baseline_equity")) if isinstance(review,dict) else None
    current_loss=_snapshot_number(review.get("loss_amount")) if isinstance(review,dict) else None
    max_fraction=_snapshot_number(policy.get("max_loss_fraction")) if isinstance(policy,dict) else None
    max_amount=_snapshot_number(policy.get("max_loss_amount")) if isinstance(policy,dict) and policy.get("max_loss_amount") is not None else None
    daily_cap=min(base*max_fraction,max_amount) if base is not None and max_fraction is not None and max_amount is not None else (base*max_fraction if base is not None and max_fraction is not None else None)
    projected_daily_loss=current_loss+daily_loss_reserved+proposed if current_loss is not None and proposed is not None else None
    daily_pass=(daily_loss_configured and daily_cap is not None and projected_daily_loss is not None and projected_daily_loss<=daily_cap)
    daily_result={"status":"PASS_DAILY_LOSS_REVIEW" if daily_pass else "BLOCKED","current_loss":str(current_loss) if current_loss is not None else None,"reserved_candidate_loss_before":str(daily_loss_reserved),"proposed_stop_risk":str(proposed) if proposed is not None else None,"projected_daily_loss":str(projected_daily_loss) if projected_daily_loss is not None else None,"daily_loss_cap":str(daily_cap) if daily_cap is not None else None,"reason_codes":[] if daily_pass else ["AGGREGATE_DAILY_LOSS_POLICY_BREACH"]}
    passed=passed and daily_pass
   margin_result=None
   if margin_requested:
    review=margin.get("review") if isinstance(margin,dict) else {}
    policy=margin.get("policy") if isinstance(margin,dict) else {}
    req=_snapshot_number(review.get("candidate_margin_requirement")) if isinstance(review,dict) else None
    current=_snapshot_number(review.get("current_margin")) if isinstance(review,dict) else None
    free=_snapshot_number(review.get("free_margin_before")) if isinstance(review,dict) else None
    equity=_snapshot_number(inputs.get("equity"))
    projected_used=current+margin_reserved+req if req is not None and current is not None else None
    projected_free=free-margin_reserved-req if req is not None and free is not None else None
    level=(equity/projected_used*Decimal(100)) if projected_used is not None and projected_used>0 and equity is not None else None
    min_free=_snapshot_number(policy.get("minimum_free_margin_after")) if isinstance(policy,dict) else None
    min_level=_snapshot_number(policy.get("minimum_margin_level_percent_after")) if isinstance(policy,dict) and policy.get("minimum_margin_level_percent_after") is not None else None
    margin_pass=(margin_configured and review.get("status")=="PASS_FOR_RISK_REVIEW" and projected_free is not None and projected_free>=min_free and (min_level is None or (level is not None and level>=min_level)))
    margin_result={"status":"PASS_FOR_RISK_REVIEW" if margin_pass else "BLOCKED","candidate_margin_requirement":str(req) if req is not None else None,"reserved_margin_before":str(margin_reserved),"projected_margin_used":str(projected_used) if projected_used is not None else None,"projected_free_margin":str(projected_free) if projected_free is not None else None,"projected_margin_level_percent":str(level) if level is not None else None,"reason_codes":[] if margin_pass else ["AGGREGATE_PROJECTED_MARGIN_POLICY_BREACH"]}
    passed=passed and margin_pass
   if passed and proposed is not None:reserved+=proposed
   if passed and margin_result is not None:margin_reserved+=req
   if passed and daily_result is not None:daily_loss_reserved+=proposed
   reason_codes=list(gate.get("errors",[]))
   if margin_result is not None and margin_result["status"]!="PASS_FOR_RISK_REVIEW":reason_codes.extend(margin_result["reason_codes"])
   if daily_result is not None and daily_result["status"]!="PASS_DAILY_LOSS_REVIEW":reason_codes.extend(daily_result["reason_codes"])
   rows.append({"instrument":sym,"opportunity_id":candidate.get("opportunity_id"),
    "status":"PASS_FOR_RISK_REVIEW" if passed else "BLOCKED","reason_codes":reason_codes,"risk_gate":gate,
    "portfolio_snapshot_id":inputs["portfolio_snapshot_id"],"account_scope":inputs["account_scope"],
    "reserved_risk_before":str(before) if before is not None else None,
    "reserved_risk_after":str(reserved) if reserved is not None else None,"aggregate_margin_review":margin_result,"aggregate_daily_loss_review":daily_result})
 result={"schema_version":"portfolio-shortlist-risk-review/0.2.0","as_of":as_of,"reviewed_count":len(rows),"risk_review_results":rows,
  "portfolio_snapshot_consistency":"BLOCKED" if invalid_snapshot_numbers or len(fingerprints)>1 else ("PASS" if eligible else "NOT_CONFIGURED"),
  "portfolio_snapshot_provenance":({"snapshot_id":eligible[0][1]["portfolio_snapshot_id"],"account_scope":eligible[0][1]["account_scope"],"source":eligible[0][1]["source"],"observed_at":_snapshot_time(eligible[0][1]["observed_at"]),"max_snapshot_age_seconds":eligible[0][1]["max_snapshot_age_seconds"]} if eligible and len(fingerprints)==1 else None),
  "portfolio_margin_consistency":"BLOCKED" if margin_requested and (not margin_configured or invalid_snapshot_numbers or len(fingerprints)>1) else ("PASS" if margin_configured else "NOT_CONFIGURED"),
  "portfolio_daily_loss_consistency":"BLOCKED" if daily_loss_requested and (not daily_loss_configured or invalid_snapshot_numbers or len(fingerprints)>1) else ("PASS" if daily_loss_configured else "NOT_CONFIGURED"),
  "limitations":["Deterministic budget checks require caller-supplied, account-scope-matched portfolio snapshot values; no account or broker data is fetched.","Snapshot source and observed time are recorded but are not independently authenticated by this gate.","Proposed candidate stop-risk and margin are reserved in selection order so later candidates cannot reuse the same budget.","Passing the budget gate is not trade authorization.","Risk gate cannot override data, execution, or account-level protective controls."],"execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False}
 result["review_hash"]=_hash(result);return result
