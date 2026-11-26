"""Composable risk review pipeline: deterministic sizing followed by portfolio gate."""
from __future__ import annotations
from dataclasses import asdict
from decimal import Decimal
from typing import Any
from .risk_engine import calculate_candidate_position_size, RiskPolicy, TradeProposal
from .risk_portfolio_guard import PortfolioExposurePolicy, assess_portfolio_exposure\nfrom .account_state_risk_guard import AccountStateRiskPolicy, assess_account_state\nfrom .daily_loss_risk_guard import DailyLossPolicy, assess_daily_loss

def assess_candidate_risk(account: Any, instrument: Any, policy: RiskPolicy, proposal: TradeProposal, exposure_snapshot: Any, exposure_policy: PortfolioExposurePolicy, *, account_state_policy: AccountStateRiskPolicy | None = None, daily_loss_policy: DailyLossPolicy | None = None, daily_loss_baseline: Any = None, audit_path: str | None = None, recorded_at: str | None = None) -> dict:
    """Produce combined review-only sizing/exposure output; never authorizes execution."""
    sizing=calculate_candidate_position_size(account,instrument,policy,proposal)
    portfolio=assess_portfolio_exposure(exposure_snapshot,sizing,exposure_policy,symbol=proposal.symbol)
    account_state = assess_account_state(account, account_state_policy) if account_state_policy is not None else None\n    daily_loss = assess_daily_loss(account, daily_loss_baseline, daily_loss_policy) if daily_loss_policy is not None else None\n    if daily_loss_policy is not None and daily_loss_baseline is None:\n        from .daily_loss_risk_guard import DailyLossResult\n        daily_loss = DailyLossResult("BLOCKED", ("DAILY_BASELINE_REQUIRED",), None, getattr(account, "equity", None), None, None, None, getattr(getattr(account, "envelope", None), "snapshot_id", None), None, False)\n    combined="BLOCKED" if sizing.status!="SIZED_CANDIDATE" or portfolio.status!="PASS_FOR_RISK_REVIEW" or (account_state is not None and account_state.status!="PASS_ACCOUNT_STATE_REVIEW") or (daily_loss is not None and daily_loss.status!="PASS_DAILY_LOSS_REVIEW") else "PASS_FOR_RISK_REVIEW"
    result = {
      "schema_version":"candidate-risk-review/0.1.0",
      "classification":combined,
      "sizing":asdict(sizing),
      "portfolio_exposure":asdict(portfolio),\n      "account_state_review":asdict(account_state) if account_state is not None else None,\n      "daily_loss_review":asdict(daily_loss) if daily_loss is not None else None,
      "execution_authorized":False,
      "limitations":["Sizing is candidate-only; portfolio gate checks position counts and volume caps.","Account-state margin review, if configured, checks current account values only and does not estimate margin for the candidate.","Correlation, drawdown, spread, slippage and execution remain outside this review.","Daily loss guard only runs when configured with a baseline snapshot.","PASS_FOR_RISK_REVIEW is not an order authorization."]
    }

    if audit_path is not None:
        from .risk_review_audit import append_risk_review
        result["audit_record"] = append_risk_review(audit_path, result, recorded_at=recorded_at)
    return result
