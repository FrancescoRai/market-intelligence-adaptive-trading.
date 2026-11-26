"""Composable review-only risk pipeline; no execution authorization."""
from __future__ import annotations
from dataclasses import asdict
from typing import Any
from .risk_engine import calculate_candidate_position_size, RiskPolicy, TradeProposal
from .risk_portfolio_guard import PortfolioExposurePolicy, assess_portfolio_exposure
from .account_state_risk_guard import AccountStateRiskPolicy, assess_account_state
from .daily_loss_risk_guard import DailyLossPolicy, assess_daily_loss
from .drawdown_risk_guard import DrawdownPolicy, assess_drawdown

def assess_candidate_risk(account: Any, instrument: Any, policy: RiskPolicy, proposal: TradeProposal, exposure_snapshot: Any, exposure_policy: PortfolioExposurePolicy, *, account_state_policy: AccountStateRiskPolicy | None = None, daily_loss_policy: DailyLossPolicy | None = None, daily_loss_baseline: Any = None, drawdown_policy: DrawdownPolicy | None = None, high_water_snapshot: Any = None, risk_reference_store_path: str | None = None, capture_daily_baseline_if_missing: bool = False, audit_path: str | None = None, recorded_at: str | None = None) -> dict:
    """Evaluate sizing and configured risk controls; returns review, never an order."""
    reference_store = None\n    reference_store_errors = []\n    if risk_reference_store_path is not None:\n        from .risk_reference_store import RiskReferenceStore, RiskReferenceStoreError\n        reference_store = RiskReferenceStore(risk_reference_store_path)\n        try:\n            if daily_loss_policy is not None and daily_loss_baseline is None:\n                daily_loss_baseline = reference_store.get_daily_baseline(account)\n                if daily_loss_baseline is None and capture_daily_baseline_if_missing:\n                    daily_loss_baseline = reference_store.capture_daily_baseline(account, recorded_at=recorded_at)\n            if drawdown_policy is not None and high_water_snapshot is None:\n                high_water_snapshot = reference_store.update_high_water(account, recorded_at=recorded_at)\n                high_water_snapshot = reference_store.get_high_water(account)\n        except RiskReferenceStoreError as exc:\n            reference_store_errors.append(str(exc))\n    sizing = calculate_candidate_position_size(account, instrument, policy, proposal)
    portfolio = assess_portfolio_exposure(exposure_snapshot, sizing, exposure_policy, symbol=proposal.symbol)
    account_state = assess_account_state(account, account_state_policy) if account_state_policy is not None else None
    daily_loss = assess_daily_loss(account, daily_loss_baseline, daily_loss_policy) if daily_loss_policy is not None and daily_loss_baseline is not None else None
    if daily_loss_policy is not None and daily_loss_baseline is None:
        from .daily_loss_risk_guard import DailyLossResult
        daily_loss = DailyLossResult("BLOCKED", ("DAILY_BASELINE_REQUIRED",), None, getattr(account, "equity", None), None, None, None, getattr(getattr(account, "envelope", None), "snapshot_id", None), None)
    drawdown = assess_drawdown(account, high_water_snapshot, drawdown_policy) if drawdown_policy is not None and high_water_snapshot is not None else None
    if drawdown_policy is not None and high_water_snapshot is None:
        from .drawdown_risk_guard import DrawdownResult
        drawdown = DrawdownResult("BLOCKED", ("HIGH_WATER_SNAPSHOT_REQUIRED",), None, getattr(account, "equity", None), None, None, None, getattr(getattr(account, "envelope", None), "snapshot_id", None))
    configured_reviews = [r.status for r in (account_state, daily_loss, drawdown) if r is not None]
    blocked = sizing.status != "SIZED_CANDIDATE" or portfolio.status != "PASS_FOR_RISK_REVIEW" or any(s != "PASS_ACCOUNT_STATE_REVIEW" for s in [account_state.status] if account_state is not None) or any(s != "PASS_DAILY_LOSS_REVIEW" for s in [daily_loss.status] if daily_loss is not None) or any(s != "PASS_DRAWDOWN_REVIEW" for s in [drawdown.status] if drawdown is not None)
    result = {
        "schema_version": "candidate-risk-review/0.2.0",
        "classification": "BLOCKED" if blocked else "PASS_FOR_RISK_REVIEW",
        "sizing": asdict(sizing),
        "portfolio_exposure": asdict(portfolio),
        "account_state_review": asdict(account_state) if account_state is not None else None,
        "daily_loss_review": asdict(daily_loss) if daily_loss is not None else None,
        "drawdown_review": asdict(drawdown) if drawdown is not None else None,
        "risk_reference_store_errors": reference_store_errors,\n        "execution_authorized": False,
        "limitations": ["Review-only pipeline; never authorizes or places orders.", "Account-state review assesses current values only; candidate margin projection is not implemented.", "Daily loss and drawdown guards require externally supplied validated baselines/high-water snapshots.", "Correlation, aggregate monetary risk, spread, slippage and execution controls remain incomplete."]
    }
    if audit_path is not None:
        from .risk_review_audit import append_risk_review
        result["audit_record"] = append_risk_review(audit_path, result, recorded_at=recorded_at)
    return result
