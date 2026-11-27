"""Explicit risk-review integration using a verified snapshot package and caller-supplied controls."""
from __future__ import annotations

def review_verified_snapshot_package(*, snapshot_path, decision, policy, proposal, exposure_policy, expected_account_scope=None, expected_symbol=None, pipeline_options=None):
    """Reconstruct trusted snapshots, then run risk pipeline only with explicit policy/proposal.

    No policy or trade proposal is inferred from persisted snapshot data.
    """
    base={"status":"BLOCKED","execution_authorized":False,"order_submission_allowed":False}
    if not isinstance(decision,dict) or decision.get("classification")!="TRADE_CANDIDATE":
        return {**base,"reason_codes":["DECISION_NOT_TRADE_CANDIDATE"]}
    from .risk_snapshot_package_loader import load_verified_risk_snapshot
    loaded=load_verified_risk_snapshot(snapshot_path,expected_account_scope=expected_account_scope,expected_symbol=expected_symbol or getattr(proposal,"symbol",None))
    if loaded.get("status")!="SNAPSHOTS_RECONSTRUCTED_REVIEW_ONLY":
        return {**base,"reason_codes":loaded.get("reason_codes",["SNAPSHOT_PACKAGE_BLOCKED"]),"snapshot_load":{k:v for k,v in loaded.items() if k not in ("account","instruments","exposure_snapshot")}}
    from .risk_input_bundle_validator import validate_candidate_risk_input_bundle
    from .risk_snapshots import AccountSnapshot,OpenPositionExposureSnapshot
    from .risk_engine import RiskPolicy,TradeProposal
    from .risk_portfolio_guard import PortfolioExposurePolicy
    if not isinstance(policy,RiskPolicy) or not isinstance(proposal,TradeProposal) or not isinstance(exposure_policy,PortfolioExposurePolicy):
        return {**base,"reason_codes":["EXPLICIT_POLICY_PROPOSAL_OR_EXPOSURE_POLICY_TYPE_INVALID"]}
    instruments=[i for i in loaded["instruments"] if i.symbol.upper()==proposal.symbol.upper()]
    if len(instruments)!=1:
        return {**base,"reason_codes":["PROPOSAL_SYMBOL_NOT_UNIQUE_IN_SNAPSHOT_PACKAGE"]}
    inputs={"account":loaded["account"],"instrument":instruments[0],"policy":policy,"proposal":proposal,"exposure_snapshot":loaded["exposure_snapshot"],"exposure_policy":exposure_policy}
    options=pipeline_options or {}
    if not isinstance(options,dict):
        return {**base,"reason_codes":["PIPELINE_OPTIONS_MUST_BE_MAPPING"]}
    if set(inputs).intersection(options):
        return {**base,"reason_codes":["PIPELINE_OPTIONS_OVERRIDE_REQUIRED_INPUTS"]}
    inputs.update(options)
    validation=validate_candidate_risk_input_bundle(inputs)
    if validation.get("status")!="STRUCTURAL_PASS":
        return {**base,"reason_codes":validation.get("reason_codes",["RISK_BUNDLE_VALIDATION_FAILED"]),"input_validation":validation}
    # The loader is deliberately not a freshness/quality upgrade. The pipeline gates it.
    from .candidate_risk_pipeline import assess_candidate_risk
    try:
        risk_review=assess_candidate_risk(**inputs)
    except Exception as exc:
        return {**base,"reason_codes":["RISK_PIPELINE_EXCEPTION"],"error_type":type(exc).__name__,"input_validation":validation}
    from .risk_pipeline_adapter import adapt_risk_review
    adapted=adapt_risk_review(decision=decision,risk_review=risk_review,as_of=decision.get("as_of"))
    return {**base,"status":"PASS_FOR_SHADOW_REVIEW" if adapted.get("status")=="PASS_FOR_SHADOW_REVIEW" else "BLOCKED","reason_codes":[] if adapted.get("status")=="PASS_FOR_SHADOW_REVIEW" else adapted.get("adapter_blockers",[]),"snapshot_hash":loaded.get("snapshot_hash"),"input_validation":validation,"risk_review":risk_review,"bridge":adapted,"limitations":["Review-only: does not authorize execution or order submission."]}
