"""Deterministic account-level loss and drawdown vetoes (pure inputs)."""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True)
class AccountLimitResult:
    status: str
    reasons: tuple[str, ...]
    daily_loss_amount: Decimal | None
    daily_loss_fraction: Decimal | None
    drawdown_amount: Decimal | None
    drawdown_fraction: Decimal | None


def _d(v):
    if v is None or isinstance(v, bool):
        return None
    try:
        x=Decimal(str(v))
    except (InvalidOperation,ValueError,TypeError):
        return None
    return x if x.is_finite() else None


def evaluate_account_loss_limits(*, current_equity, session_start_equity,
        peak_equity, max_daily_loss_fraction, max_drawdown_fraction,
        session_id, baseline_session_id) -> AccountLimitResult:
    """Evaluate session loss and peak drawdown; caller supplies point-in-time baselines.

    No reset clock, broker calendar or baseline persistence is inferred here.
    Loss fractions are positive caps (e.g. Decimal('0.03') for 3%).
    """
    vals=[_d(v) for v in (current_equity,session_start_equity,peak_equity,
                           max_daily_loss_fraction,max_drawdown_fraction)]
    equity, start, peak, daily_cap, dd_cap=vals
    reasons=[]
    if not isinstance(session_id,str) or not session_id.strip() or session_id!=baseline_session_id:
        reasons.append("SESSION_BASELINE_ID_MISMATCH")
    if any(v is None for v in vals):
        reasons.append("LIMIT_INPUT_MISSING_OR_INVALID")
    else:
        if equity<=0 or start<=0 or peak<=0:
            reasons.append("EQUITY_BASELINE_NONPOSITIVE")
        if daily_cap<=0 or daily_cap>1 or dd_cap<=0 or dd_cap>1:
            reasons.append("LOSS_LIMIT_FRACTION_INVALID")
        if equity>peak:
            reasons.append("PEAK_EQUITY_BASELINE_STALE")
    daily_loss=max(Decimal("0"),start-equity) if equity is not None and start is not None else None
    daily_fraction=daily_loss/start if daily_loss is not None and start is not None and start>0 else None
    drawdown=max(Decimal("0"),peak-equity) if equity is not None and peak is not None else None
    dd_fraction=drawdown/peak if drawdown is not None and peak is not None and peak>0 else None
    if daily_fraction is not None and daily_cap is not None and daily_fraction>=daily_cap:
        reasons.append("DAILY_LOSS_LIMIT_REACHED")
    if dd_fraction is not None and dd_cap is not None and dd_fraction>=dd_cap:
        reasons.append("ACCOUNT_DRAWDOWN_LIMIT_REACHED")
    status="INSUFFICIENT_DATA" if any(r in reasons for r in (
        "SESSION_BASELINE_ID_MISMATCH","LIMIT_INPUT_MISSING_OR_INVALID",
        "EQUITY_BASELINE_NONPOSITIVE","LOSS_LIMIT_FRACTION_INVALID",
        "PEAK_EQUITY_BASELINE_STALE")) else ("BLOCKED" if reasons else "WITHIN_LIMIT")
    return AccountLimitResult(status,tuple(sorted(set(reasons))),daily_loss,
                             daily_fraction,drawdown,dd_fraction)
