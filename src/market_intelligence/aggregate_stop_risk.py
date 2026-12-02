"""Explicit stop-defined monetary risk aggregation for portfolio positions and candidate.

Requires trusted instrument tick-loss values in the account currency. Positions without
valid stops or instrument metadata produce INSUFFICIENT_DATA; floating P/L is not risk.
Candidate admission also requires verified pending-order absence. Non-empty pending
orders are not quantified by this calculator and must remain blocked upstream.
"""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Mapping, Any

@dataclass(frozen=True)
class AggregateRiskResult:
    status: str
    reason_codes: tuple[str,...]
    existing_stop_risk: Decimal|None
    candidate_stop_risk: Decimal|None
    combined_stop_risk: Decimal|None
    account_currency: str|None
    evaluated_positions: int
    execution_authorized: bool=False

def _d(x):
    if isinstance(x,bool) or x is None:return None
    try:v=Decimal(str(x))
    except (InvalidOperation,TypeError,ValueError):return None
    return v if v.is_finite() else None

def assess_aggregate_stop_risk(account:Any, exposure:Any, instruments:Mapping[str,Any], candidate_sizing:Any=None, *, max_risk_amount:Decimal|None=None, pending_orders_verified_absent:bool=False, pending_orders_present:bool=False)->AggregateRiskResult:
    reasons=[]
    currency=getattr(account,"account_currency",None)
    env=getattr(exposure,"envelope",None)
    if not currency or not isinstance(currency,str): reasons.append("ACCOUNT_CURRENCY_REQUIRED")
    if env is None or getattr(env,"quality_status",None)!="VALID" or getattr(env,"freshness_status",None)!="FRESH": reasons.append("EXPOSURE_SNAPSHOT_NOT_VALID_AND_FRESH")
    if getattr(exposure,"query_status",None)!="SUCCESS" or getattr(exposure,"coverage",None)!="COMPLETE": reasons.append("EXPOSURE_COVERAGE_INCOMPLETE")
    if pending_orders_present is True: reasons.append("PENDING_ORDER_STOP_RISK_UNSUPPORTED")
    elif pending_orders_verified_absent is not True: reasons.append("PENDING_ORDER_RISK_NOT_VERIFIED")
    positions=tuple(getattr(exposure,"positions",()) or ())
    existing=Decimal("0");count=0
    for p in positions:
        sym=getattr(p,"symbol",None)
        if not isinstance(sym,str) or not sym.strip():reasons.append("POSITION_SYMBOL_INVALID");continue
        instrument=instruments.get(sym)
        if instrument is None: reasons.append("INSTRUMENT_METADATA_MISSING");continue
        ie=getattr(instrument,"envelope",None)
        if ie is None or ie.quality_status!="VALID" or ie.freshness_status!="FRESH":reasons.append("INSTRUMENT_METADATA_NOT_VALID_AND_FRESH");continue
        if getattr(instrument,"symbol",None)!=sym:reasons.append("INSTRUMENT_SYMBOL_MISMATCH");continue
        tvc=getattr(instrument,"tick_value_currency",None)
        tvu=getattr(instrument,"tick_value_unit",None)
        tick=_d(getattr(instrument,"trade_tick_size",None));tickval=_d(getattr(instrument,"trade_tick_value_loss",None))
        entry=_d(getattr(p,"price_current",None));stop=_d(getattr(p,"stop_loss",None));vol=_d(getattr(p,"volume",None))
        if tvc!=currency or tvu!=f"{currency}_PER_TICK_PER_LOT": reasons.append("TICK_VALUE_CURRENCY_OR_UNIT_UNVERIFIED");continue
        if getattr(p,"stop_loss_status",None)!="SET" or stop is None:reasons.append("POSITION_STOP_MISSING_OR_INVALID");continue
        if entry is None or vol is None or vol<=0 or tick is None or tick<=0 or tickval is None or tickval<=0:reasons.append("POSITION_RISK_INPUT_INVALID");continue
        side=getattr(p,"side",None)
        if side in {"BUY","LONG"} and stop>=entry:reasons.append("LONG_STOP_DIRECTION_INVALID");continue
        if side in {"SELL","SHORT"} and stop<=entry:reasons.append("SHORT_STOP_DIRECTION_INVALID");continue
        if side not in {"BUY","LONG","SELL","SHORT"}:reasons.append("POSITION_SIDE_INVALID");continue
        amount=abs(entry-stop)/tick*tickval*vol
        if not amount.is_finite() or amount<0:reasons.append("POSITION_RISK_CALC_INVALID");continue
        existing+=amount;count+=1
    candidate=_d(getattr(candidate_sizing,"estimated_loss_at_candidate",None)) if candidate_sizing is not None else Decimal("0")
    if candidate_sizing is not None and (getattr(candidate_sizing,"status",None)!="SIZED_CANDIDATE" or candidate is None or candidate<0):
        reasons.append("CANDIDATE_STOP_RISK_INVALID")
    if max_risk_amount is not None:
        limit=_d(max_risk_amount)
        if limit is None or limit<=0:reasons.append("AGGREGATE_RISK_LIMIT_INVALID")
        elif not reasons and existing+(candidate or Decimal(0))>limit:reasons.append("AGGREGATE_STOP_RISK_LIMIT_EXCEEDED")
    if reasons:
        return AggregateRiskResult("INSUFFICIENT_DATA" if not any(r.endswith("EXCEEDED") for r in reasons) else "BLOCKED",tuple(sorted(set(reasons))),None,None,None,currency,count)
    c=candidate or Decimal("0")
    return AggregateRiskResult("PASS_FOR_RISK_REVIEW",(),existing,c,existing+c,currency,count)
