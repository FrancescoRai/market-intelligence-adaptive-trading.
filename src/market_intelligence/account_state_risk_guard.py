"""Fail-closed account-state risk guard (current account state only; no margin projection)."""
from __future__ import annotations
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

@dataclass(frozen=True)
class AccountStateRiskPolicy:
    max_margin_used_fraction_of_equity: Decimal
    min_free_margin: Decimal = Decimal("0")
    min_margin_level_percent: Decimal | None = None

@dataclass(frozen=True)
class AccountStateRiskResult:
    status: str
    reason_codes: tuple[str, ...]
    equity: Decimal | None
    margin_used: Decimal | None
    free_margin: Decimal | None
    margin_used_fraction: Decimal | None
    margin_level_percent: Decimal | None
    execution_authorized: bool = False

def assess_account_state(account: Any, policy: AccountStateRiskPolicy) -> AccountStateRiskResult:
    reasons=[]
    env=getattr(account,"envelope",None)
    if env is None or getattr(env,"quality_status",None)!="VALID": reasons.append("ACCOUNT_SNAPSHOT_NOT_VALID")
    if env is None or getattr(env,"freshness_status",None)!="FRESH": reasons.append("ACCOUNT_SNAPSHOT_NOT_FRESH")
    equity=getattr(account,"equity",None); used=getattr(account,"margin_used",None); free=getattr(account,"margin_free",None); level=getattr(account,"margin_level_percent",None)
    for key,value in (("equity",equity),("margin_used",used),("margin_free",free)):
        if not isinstance(value,Decimal) or not value.is_finite(): reasons.append("ACCOUNT_"+key.upper()+"_INVALID")
    if isinstance(equity,Decimal) and equity.is_finite() and equity<=0: reasons.append("ACCOUNT_EQUITY_NONPOSITIVE")
    if isinstance(used,Decimal) and used.is_finite() and used<0: reasons.append("ACCOUNT_MARGIN_USED_NEGATIVE")
    if isinstance(free,Decimal) and free.is_finite() and free<0: reasons.append("ACCOUNT_FREE_MARGIN_NEGATIVE")
    cap=policy.max_margin_used_fraction_of_equity
    if not isinstance(cap,Decimal) or not cap.is_finite() or cap<=0 or cap>1: reasons.append("POLICY_MARGIN_FRACTION_INVALID")
    floor=policy.min_free_margin
    if not isinstance(floor,Decimal) or not floor.is_finite() or floor<0: reasons.append("POLICY_FREE_MARGIN_FLOOR_INVALID")
    if policy.min_margin_level_percent is not None and (not isinstance(policy.min_margin_level_percent,Decimal) or not policy.min_margin_level_percent.is_finite() or policy.min_margin_level_percent<0): reasons.append("POLICY_MARGIN_LEVEL_FLOOR_INVALID")
    fraction=None
    if isinstance(equity,Decimal) and equity.is_finite() and equity>0 and isinstance(used,Decimal) and used.is_finite() and used>=0: fraction=used/equity
    if fraction is not None and isinstance(cap,Decimal) and cap.is_finite() and 0<cap<=1 and fraction>cap: reasons.append("ACCOUNT_MARGIN_USAGE_LIMIT_EXCEEDED")
    if isinstance(free,Decimal) and free.is_finite() and isinstance(floor,Decimal) and floor.is_finite() and free<floor: reasons.append("ACCOUNT_FREE_MARGIN_BELOW_FLOOR")
    if policy.min_margin_level_percent is not None:
        if not isinstance(level,Decimal) or not level.is_finite(): reasons.append("ACCOUNT_MARGIN_LEVEL_UNKNOWN")
        elif level<policy.min_margin_level_percent: reasons.append("ACCOUNT_MARGIN_LEVEL_BELOW_FLOOR")
    return AccountStateRiskResult("BLOCKED" if reasons else "PASS_ACCOUNT_STATE_REVIEW",tuple(sorted(set(reasons))),equity if isinstance(equity,Decimal) else None,used if isinstance(used,Decimal) else None,free if isinstance(free,Decimal) else None,fraction,level if isinstance(level,Decimal) else None)
