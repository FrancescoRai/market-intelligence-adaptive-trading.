"""Deterministic daily loss guard; calculation only, no execution side effects."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, localcontext


@dataclass(frozen=True)
class DailyLossGuardResult:
    status: str
    reason_codes: tuple[str, ...]
    account_scope: str
    session_date_utc: str
    session_start_equity: Decimal | None
    current_equity: Decimal | None
    loss_amount: Decimal | None
    loss_fraction: Decimal | None
    limit_amount: Decimal | None
    calculation_version: str = "1"


def _d(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        v = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None
    return v if v.is_finite() else None


def _ts(value):
    if not isinstance(value, str):
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None or dt.utcoffset() is None:
        return None
    return dt.astimezone(timezone.utc)


def evaluate_daily_loss_guard(*, account_scope: str, session_start_equity,
    current_equity, session_start_at: str, as_of: str,
    max_daily_loss_fraction: Decimal) -> DailyLossGuardResult:
    reasons=[]
    start=_d(session_start_equity)
    current=_d(current_equity)
    limit=_d(max_daily_loss_fraction)
    start_ts=_ts(session_start_at)
    cutoff=_ts(as_of)
    session_date=start_ts.date().isoformat() if start_ts else "UNKNOWN"
    if not isinstance(account_scope,str) or not account_scope.strip():
        reasons.append("ACCOUNT_SCOPE_MISSING")
    if start is None or start<=0:
        reasons.append("SESSION_START_EQUITY_INVALID")
    if current is None or current<=0:
        reasons.append("CURRENT_EQUITY_INVALID")
    if start_ts is None or cutoff is None:
        reasons.append("TIMESTAMP_INVALID_OR_UNAWARE")
    elif cutoff < start_ts:
        reasons.append("AS_OF_BEFORE_SESSION_START")
    elif cutoff.date() != start_ts.date():
        reasons.append("SESSION_DATE_MISMATCH")
    if limit is None or limit<=0 or limit>1:
        reasons.append("DAILY_LOSS_LIMIT_INVALID")
    if reasons:
        return DailyLossGuardResult("INSUFFICIENT_DATA",tuple(sorted(set(reasons))),
            account_scope if isinstance(account_scope,str) else "",session_date,
            start,current,None,None,None)
    with localcontext() as ctx:
        ctx.prec=50
        loss=max(Decimal("0"),start-current)
        frac=loss/start
        amount=start*limit
    status="BREACHED" if loss>=amount else "WITHIN_LIMIT"
    reason=("DAILY_LOSS_LIMIT_REACHED",) if status=="BREACHED" else ()
    return DailyLossGuardResult(status,reason,account_scope,session_date,start,current,loss,frac,amount)


def daily_loss_guard_to_dict(result: DailyLossGuardResult) -> dict:
    def s(v): return str(v) if v is not None else None
    return {"schema_version":"daily-loss-guard-1","status":result.status,
        "reason_codes":list(result.reason_codes),"account_scope":result.account_scope,
        "session_date_utc":result.session_date_utc,
        "session_start_equity":s(result.session_start_equity),
        "current_equity":s(result.current_equity),"loss_amount":s(result.loss_amount),
        "loss_fraction":s(result.loss_fraction),"limit_amount":s(result.limit_amount),
        "calculation_version":result.calculation_version}
