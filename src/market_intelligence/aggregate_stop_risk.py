"""Explicit stop-defined monetary risk aggregation for portfolio positions and candidate.

Requires trusted instrument tick-loss values in the account currency. Positions without
valid stops or instrument metadata produce INSUFFICIENT_DATA; floating P/L is not risk.
Candidate admission requires verified pending-order evidence. Supported BUY/SELL limit
orders include remaining quantity, entry limit and protective stop; market/stop orders
remain unsupported because gap and fill-price risk are not bounded here.
"""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Mapping, Any
from datetime import datetime, timezone

@dataclass(frozen=True)
class AggregateRiskResult:
    status: str
    reason_codes: tuple[str,...]
    existing_stop_risk: Decimal|None
    pending_order_stop_risk: Decimal|None
    candidate_stop_risk: Decimal|None
    combined_stop_risk: Decimal|None
    account_currency: str|None
    evaluated_positions: int
    execution_authorized: bool=False

@dataclass(frozen=True)
class PendingOrderStopRiskInput:
    order_id: str
    symbol: str
    side: str
    order_type: str
    entry_price: Decimal
    stop_loss: Decimal
    remaining_quantity: Decimal
    observed_at: str
    source: str
    snapshot_id: str

def _d(x):
    if isinstance(x,bool) or x is None:return None
    try:v=Decimal(str(x))
    except (InvalidOperation,TypeError,ValueError):return None
    return v if v.is_finite() else None

def assess_aggregate_stop_risk(account:Any, exposure:Any, instruments:Mapping[str,Any], candidate_sizing:Any=None, *, max_risk_amount:Decimal|None=None, pending_orders_verified_absent:bool=False, pending_orders:tuple[PendingOrderStopRiskInput,...]=(), as_of:str|None=None, pending_order_max_age_seconds:int|None=None)->AggregateRiskResult:
    reasons=[]
    currency=getattr(account,"account_currency",None)
    env=getattr(exposure,"envelope",None)
    if not currency or not isinstance(currency,str): reasons.append("ACCOUNT_CURRENCY_REQUIRED")
    if env is None or getattr(env,"quality_status",None)!="VALID" or getattr(env,"freshness_status",None)!="FRESH": reasons.append("EXPOSURE_SNAPSHOT_NOT_VALID_AND_FRESH")
    if getattr(exposure,"query_status",None)!="SUCCESS" or getattr(exposure,"coverage",None)!="COMPLETE": reasons.append("EXPOSURE_COVERAGE_INCOMPLETE")
    if not isinstance(pending_orders,tuple) or any(not isinstance(order,PendingOrderStopRiskInput) for order in pending_orders):
        reasons.append("PENDING_ORDER_RISK_INPUTS_UNTYPED")
        pending_orders=()
    if pending_orders and pending_orders_verified_absent is True: reasons.append("PENDING_ORDER_STATE_CONFLICT")
    if not pending_orders and pending_orders_verified_absent is not True: reasons.append("PENDING_ORDER_RISK_NOT_VERIFIED")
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
    pending_risk=Decimal("0");pending_count=0;seen_order_ids=set()
    for order in pending_orders:
        order_id,symbol=order.order_id,order.symbol
        if not isinstance(order_id,str) or not order_id.strip() or order_id in seen_order_ids:
            reasons.append("PENDING_ORDER_ID_MISSING_OR_DUPLICATE");continue
        seen_order_ids.add(order_id)
        if not isinstance(symbol,str) or not symbol.strip():reasons.append("PENDING_ORDER_SYMBOL_INVALID");continue
        if not isinstance(order.source,str) or not order.source.strip() or not isinstance(order.snapshot_id,str) or not order.snapshot_id.strip():
            reasons.append("PENDING_ORDER_PROVENANCE_MISSING");continue
        try:
            cutoff=datetime.fromisoformat(as_of.replace("Z","+00:00")) if isinstance(as_of,str) else None
            observed=datetime.fromisoformat(order.observed_at.replace("Z","+00:00")) if isinstance(order.observed_at,str) else None
            if cutoff is None or cutoff.tzinfo is None or observed is None or observed.tzinfo is None:raise ValueError
            age=(cutoff.astimezone(timezone.utc)-observed.astimezone(timezone.utc)).total_seconds()
            if (isinstance(pending_order_max_age_seconds,bool) or not isinstance(pending_order_max_age_seconds,int)
                or pending_order_max_age_seconds<=0 or age<0 or age>pending_order_max_age_seconds):
                raise ValueError
        except (TypeError,ValueError,OverflowError):
            reasons.append("PENDING_ORDER_TIMESTAMP_INVALID_OR_STALE");continue
        if order.side not in {"BUY","SELL"} or order.order_type!="LIMIT" or order.order_type not in {"LIMIT"}:
            reasons.append("PENDING_ORDER_TYPE_OR_SIDE_UNSUPPORTED");continue
        instrument=instruments.get(symbol)
        if instrument is None:
            reasons.append("PENDING_ORDER_INSTRUMENT_MISSING");continue
        ie=getattr(instrument,"envelope",None)
        if ie is None or ie.quality_status!="VALID" or ie.freshness_status!="FRESH" or getattr(instrument,"symbol",None)!=symbol:
            reasons.append("PENDING_ORDER_INSTRUMENT_NOT_VALID_AND_FRESH");continue
        account_env=getattr(account,"envelope",None)
        if account_env is None or (ie.broker,ie.server,ie.account_scope)!=(account_env.broker,account_env.server,account_env.account_scope):
            reasons.append("PENDING_ORDER_INSTRUMENT_IDENTITY_MISMATCH");continue
        tick=_d(getattr(instrument,"trade_tick_size",None));tickval=_d(getattr(instrument,"trade_tick_value_loss",None))
        entry=_d(order.entry_price);stop=_d(order.stop_loss);qty=_d(order.remaining_quantity)
        if getattr(instrument,"tick_value_currency",None)!=currency or getattr(instrument,"tick_value_unit",None)!=f"{currency}_PER_TICK_PER_LOT":
            reasons.append("PENDING_ORDER_TICK_VALUE_CURRENCY_OR_UNIT_UNVERIFIED");continue
        if tick is None or tick<=0 or tickval is None or tickval<=0 or entry is None or entry<=0 or stop is None or stop<=0 or qty is None or qty<=0:
            reasons.append("PENDING_ORDER_RISK_INPUT_INVALID");continue
        if (order.side=="BUY" and stop>=entry) or (order.side=="SELL" and stop<=entry):
            reasons.append("PENDING_ORDER_STOP_NOT_PROTECTIVE");continue
        amount=abs(entry-stop)/tick*tickval*qty
        if not amount.is_finite() or amount<0:reasons.append("PENDING_ORDER_RISK_CALC_INVALID");continue
        pending_risk+=amount;pending_count+=1
    if pending_count!=len(pending_orders) and not any(code.startswith("PENDING_ORDER_") for code in reasons):
        reasons.append("PENDING_ORDER_RISK_INCOMPLETE")
    if max_risk_amount is not None:
        limit=_d(max_risk_amount)
        if limit is None or limit<=0:reasons.append("AGGREGATE_RISK_LIMIT_INVALID")
        elif not reasons and existing+pending_risk+(candidate or Decimal(0))>limit:reasons.append("AGGREGATE_STOP_RISK_LIMIT_EXCEEDED")
    if reasons:
        return AggregateRiskResult("INSUFFICIENT_DATA" if not any(r.endswith("EXCEEDED") for r in reasons) else "BLOCKED",tuple(sorted(set(reasons))),None,None,None,None,currency,count)
    c=candidate or Decimal("0")
    return AggregateRiskResult("PASS_FOR_RISK_REVIEW",(),existing,pending_risk,c,existing+pending_risk+c,currency,count)
