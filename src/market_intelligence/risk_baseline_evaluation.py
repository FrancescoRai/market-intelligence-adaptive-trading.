"""Bridge durable risk baselines to the existing account loss-limit evaluator."""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime, timezone

from .account_loss_limits import AccountLimitResult, evaluate_account_loss_limits
from .risk_baseline_store import RiskBaseline


@dataclass(frozen=True)
class BaselineEvaluation:
    status: str
    reason: str
    baseline_version: int | None
    result: AccountLimitResult | None


def evaluate_with_persisted_baseline(*, baseline: RiskBaseline | None,
    account_scope: str, session_date_utc: str, current_equity,
    max_daily_loss_fraction, max_drawdown_fraction) -> BaselineEvaluation:
    """Return fail-closed status when persisted session baseline is unavailable."""
    if baseline is None:
        return BaselineEvaluation("INSUFFICIENT_DATA", "RISK_BASELINE_MISSING", None, None)
    if baseline.account_scope != account_scope or baseline.session_date_utc != session_date_utc:
        return BaselineEvaluation("INSUFFICIENT_DATA", "RISK_BASELINE_SCOPE_OR_DATE_MISMATCH", baseline.version, None)
    try:
        cutoff = datetime.now(timezone.utc).isoformat()
        result = evaluate_account_loss_limits(
            current_equity=current_equity,
            session_start_equity=baseline.session_start_equity,
            peak_equity=baseline.peak_equity,
            max_daily_loss_fraction=max_daily_loss_fraction,
            max_drawdown_fraction=max_drawdown_fraction,
            session_id=session_date_utc,
            baseline_session_id=baseline.session_date_utc,
        )
    except Exception:
        return BaselineEvaluation("INSUFFICIENT_DATA", "LIMIT_EVALUATION_ERROR", baseline.version, None)
    return BaselineEvaluation(result.status, "EVALUATED", baseline.version, result)
