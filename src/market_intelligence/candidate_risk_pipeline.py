"""Composable risk review pipeline: deterministic sizing followed by portfolio gate."""
from __future__ import annotations
from dataclasses import asdict
from decimal import Decimal
from typing import Any
from .risk_engine import calculate_candidate_position_size, RiskPolicy, TradeProposal
from .risk_portfolio_guard import PortfolioExposurePolicy, assess_portfolio_exposure

def assess_candidate_risk(account: Any, instrument: Any, policy: RiskPolicy, proposal: TradeProposal, exposure_snapshot: Any, exposure_policy: PortfolioExposurePolicy, *, audit_path: str | None = None, recorded_at: str | None = None) -> dict:
    """Produce combined review-only sizing/exposure output; never authorizes execution."""
    sizing=calculate_candidate_position_size(account,instrument,policy,proposal)
    portfolio=assess_portfolio_exposure(exposure_snapshot,sizing,exposure_policy,symbol=proposal.symbol)
    combined="BLOCKED" if sizing.status!="SIZED_CANDIDATE" or portfolio.status!="PASS_FOR_RISK_REVIEW" else "PASS_FOR_RISK_REVIEW"
    result = {
      "schema_version":"candidate-risk-review/0.1.0",
      "classification":combined,
      "sizing":asdict(sizing),
      "portfolio_exposure":asdict(portfolio),
      "execution_authorized":False,
      "limitations":["Sizing is candidate-only; portfolio gate checks position counts and same-symbol volume only.","This review does not assess correlated risk, margin headroom, daily loss, drawdown, spread, slippage or execution.","PASS_FOR_RISK_REVIEW is not an order authorization."]
    }

    if audit_path is not None:
        from .risk_review_audit import append_risk_review
        result["audit_record"] = append_risk_review(audit_path, result, recorded_at=recorded_at)
    return result
