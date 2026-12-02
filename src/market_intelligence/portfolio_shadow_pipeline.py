"""Unified portfolio shadow pipeline: shortlist, budget review and veto controls."""
from __future__ import annotations
import hashlib, json
from .portfolio_shadow_review import build_portfolio_opportunity_review
from .portfolio_shortlist_risk_review import apply_portfolio_risk_budget_review

def _hash(v):
    return hashlib.sha256(json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()).hexdigest()

def run_portfolio_shadow_pipeline(*, shadow_packets, as_of, risk_inputs, correlation_matrix=None,
    max_candidates=3, max_per_instrument=1, instrument_exposure=None, exposure_limits=None,
    defer_unknown_correlation=False, correlation_threshold=.85, account_exposure_gate=None,
    margin_reviews=None, daily_loss_reviews=None):
    """Compose portfolio selection and deterministic budget review.

    Optional account_exposure_gate is a caller-provided serialized gate result;
    it is never fetched or interpreted as broker authority. Anything except an
    explicit PASS status blocks risk-review results from being considered clear.
    """
    review = build_portfolio_opportunity_review(shadow_packets=shadow_packets, as_of=as_of,
        correlation_matrix=correlation_matrix, max_candidates=max_candidates,
        max_per_instrument=max_per_instrument, instrument_exposure=instrument_exposure,
        exposure_limits=exposure_limits, defer_unknown_correlation=defer_unknown_correlation,
        correlation_threshold=correlation_threshold)
    budget = apply_portfolio_risk_budget_review(portfolio_review=review, risk_inputs=risk_inputs,
        as_of=review["as_of"], margin_reviews=margin_reviews, daily_loss_reviews=daily_loss_reviews)
    account_gate = account_exposure_gate
    gate_pass = isinstance(account_gate, dict) and account_gate.get("status") in {"PASS", "PASS_FOR_REVIEW", "CLEAR"}
    rows=[]
    for row in budget.get("risk_review_results", []):
        status=row.get("status")
        if status=="PASS_FOR_RISK_REVIEW" and account_gate is not None and not gate_pass:
            rows.append({**row, "status":"BLOCKED", "reason_codes":list(row.get("reason_codes",[]))+["ACCOUNT_EXPOSURE_GATE_NOT_PASS"]})
        elif status=="PASS_FOR_RISK_REVIEW" and account_gate is None:
            rows.append({**row, "status":"REVIEW_ONLY_ACCOUNT_GATE_NOT_SUPPLIED"})
        else:
            rows.append(row)
    summary={"selected":review.get("selected",[]),"risk_review_results":rows,
        "account_exposure_gate_supplied":account_gate is not None,
        "account_exposure_gate_passed":gate_pass,
        "portfolio_margin_consistency":budget.get("portfolio_margin_consistency","NOT_CONFIGURED"),
        "portfolio_daily_loss_consistency":budget.get("portfolio_daily_loss_consistency","NOT_CONFIGURED"),
        "status":"BLOCKED" if any(r.get("status")=="BLOCKED" for r in rows) else ("REVIEW_ONLY" if rows else "NO_CANDIDATES"),
        "as_of":review["as_of"],"selection":review,"budget_review":budget,
        "execution_authorized":False,"order_submission_allowed":False,"live_trading_enabled":False,
        "limitations":["Portfolio pipeline is shadow/advisory only.","A missing account gate is not assumed to pass.","Passing deterministic checks does not authorize trading or order placement."]}
    summary["pipeline_hash"]=_hash(summary)
    return summary
