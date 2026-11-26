"""Fail-closed equity drawdown guard from an explicit high-water-mark snapshot."""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

@dataclass(frozen=True)
class DrawdownPolicy:
    max_drawdown_fraction: Decimal
    max_drawdown_amount: Decimal | None = None

@dataclass(frozen=True)
class DrawdownResult:
    status: str
    reason_codes: tuple[str, ...]
    high_water_equity: Decimal | None
    current_equity: Decimal | None
    drawdown_amount: Decimal | None
    drawdown_fraction: Decimal | None
    high_water_snapshot_id: str | None
    current_snapshot_id: str | None
    execution_authorized: bool = False

def assess_drawdown(current: Any, high_water: Any, policy: DrawdownPolicy) -> DrawdownResult:
    reasons=[]; ce=getattr(current,"envelope",None); he=getattr(high_water,"envelope",None)
    for label,env in (("CURRENT",ce),("HIGH_WATER",he)):
        if env is None or getattr(env,"quality_status",None)!="VALID": reasons.append(label+"_SNAPSHOT_INVALID")
        if env is None or getattr(env,"freshness_status",None)!="FRESH": reasons.append(label+"_SNAPSHOT_NOT_FRESH")
    if ce is not None and he is not None:
        if ce.account_scope!=he.account_scope: reasons.append("ACCOUNT_SCOPE_MISMATCH")
        if (ce.broker,ce.server)!=(he.broker,he.server): reasons.append("BROKER_SERVER_MISMATCH")
        if he.observed_at>ce.observed_at: reasons.append("HIGH_WATER_SNAPSHOT_AFTER_CURRENT")
    peak=getattr(high_water,"equity",None); equity=getattr(current,"equity",None)
    for label,value in (("CURRENT",equity),("HIGH_WATER",peak)):
        if not isinstance(value,Decimal) or not value.is_finite(): reasons.append(label+"_EQUITY_INVALID")
        elif value<=0: reasons.append(label+"_EQUITY_NONPOSITIVE")
    cap=policy.max_drawdown_fraction
    if not isinstance(cap,Decimal) or not cap.is_finite() or cap<=0 or cap>1: reasons.append("DRAWDOWN_FRACTION_POLICY_INVALID")
    amount_cap=policy.max_drawdown_amount
    if amount_cap is not None and (not isinstance(amount_cap,Decimal) or not amount_cap.is_finite() or amount_cap<=0): reasons.append("DRAWDOWN_AMOUNT_POLICY_INVALID")
    amount=None; fraction=None
    if isinstance(peak,Decimal) and peak.is_finite() and peak>0 and isinstance(equity,Decimal) and equity.is_finite():
        amount=max(Decimal("0"),peak-equity); fraction=amount/peak
        if isinstance(cap,Decimal) and cap.is_finite() and 0<cap<=1 and fraction>cap: reasons.append("DRAWDOWN_FRACTION_LIMIT_EXCEEDED")
        if isinstance(amount_cap,Decimal) and amount_cap.is_finite() and amount_cap>0 and amount>amount_cap: reasons.append("DRAWDOWN_AMOUNT_LIMIT_EXCEEDED")
    return DrawdownResult("BLOCKED" if reasons else "PASS_DRAWDOWN_REVIEW",tuple(sorted(set(reasons))),peak if isinstance(peak,Decimal) else None,equity if isinstance(equity,Decimal) else None,amount,fraction,getattr(he,"snapshot_id",None),getattr(ce,"snapshot_id",None))
