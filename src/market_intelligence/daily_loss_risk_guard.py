"""Fail-closed daily equity-loss guard comparing immutable account snapshots."""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

@dataclass(frozen=True)
class DailyLossPolicy:
    max_loss_fraction: Decimal
    max_loss_amount: Decimal | None = None

@dataclass(frozen=True)
class DailyLossResult:
    status: str
    reason_codes: tuple[str, ...]
    baseline_equity: Decimal | None
    current_equity: Decimal | None
    loss_amount: Decimal | None
    loss_fraction: Decimal | None
    baseline_snapshot_id: str | None
    current_snapshot_id: str | None
    session_date_utc: str | None
    execution_authorized: bool = False

def assess_daily_loss(current: Any, baseline: Any, policy: DailyLossPolicy) -> DailyLossResult:
    reasons=[]
    ce=getattr(current,"envelope",None); be=getattr(baseline,"envelope",None)
    if ce is None or getattr(ce,"quality_status",None)!="VALID": reasons.append("CURRENT_ACCOUNT_SNAPSHOT_INVALID")
    if ce is None or getattr(ce,"freshness_status",None)!="FRESH": reasons.append("CURRENT_ACCOUNT_SNAPSHOT_NOT_FRESH")
    if be is None or getattr(be,"quality_status",None)!="VALID": reasons.append("BASELINE_ACCOUNT_SNAPSHOT_INVALID")
    if be is None or getattr(be,"freshness_status",None)!="FRESH": reasons.append("BASELINE_ACCOUNT_SNAPSHOT_NOT_FRESH")
    if ce is not None and be is not None:
        if ce.account_scope != be.account_scope: reasons.append("ACCOUNT_SCOPE_MISMATCH")
        if (ce.broker,ce.server)!=(be.broker,be.server): reasons.append("BROKER_SERVER_MISMATCH")
        try:
            cdate=ce.observed_at[:10]; bdate=be.observed_at[:10]
            if cdate != bdate: reasons.append("DAILY_BASELINE_DATE_MISMATCH")
        except (TypeError,AttributeError): cdate=None; reasons.append("SNAPSHOT_DATE_INVALID")
    else: cdate=None
    current_equity=getattr(current,"equity",None); baseline_equity=getattr(baseline,"equity",None)
    for label,value in (("CURRENT",current_equity),("BASELINE",baseline_equity)):
        if not isinstance(value,Decimal) or not value.is_finite(): reasons.append(label+"_EQUITY_INVALID")
        elif value<=0: reasons.append(label+"_EQUITY_NONPOSITIVE")
    cap=policy.max_loss_fraction
    if not isinstance(cap,Decimal) or not cap.is_finite() or cap<=0 or cap>1: reasons.append("DAILY_LOSS_FRACTION_POLICY_INVALID")
    amount_cap=policy.max_loss_amount
    if amount_cap is not None and (not isinstance(amount_cap,Decimal) or not amount_cap.is_finite() or amount_cap<=0): reasons.append("DAILY_LOSS_AMOUNT_POLICY_INVALID")
    loss=None; fraction=None
    if isinstance(current_equity,Decimal) and current_equity.is_finite() and isinstance(baseline_equity,Decimal) and baseline_equity.is_finite() and baseline_equity>0:
        loss=max(Decimal("0"),baseline_equity-current_equity)
        fraction=loss/baseline_equity
        if isinstance(cap,Decimal) and cap.is_finite() and 0<cap<=1 and fraction>cap: reasons.append("DAILY_LOSS_FRACTION_LIMIT_EXCEEDED")
        if isinstance(amount_cap,Decimal) and amount_cap.is_finite() and amount_cap>0 and loss>amount_cap: reasons.append("DAILY_LOSS_AMOUNT_LIMIT_EXCEEDED")
    status="BLOCKED" if reasons else "PASS_DAILY_LOSS_REVIEW"
    return DailyLossResult(status,tuple(sorted(set(reasons))),baseline_equity if isinstance(baseline_equity,Decimal) else None,current_equity if isinstance(current_equity,Decimal) else None,loss,fraction,getattr(be,"snapshot_id",None),getattr(ce,"snapshot_id",None),cdate)
