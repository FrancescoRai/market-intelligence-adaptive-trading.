"""Currency exposure aggregation with explicit FX provenance and no implicit conversions."""
from dataclasses import dataclass
from decimal import Decimal,InvalidOperation
from datetime import datetime,timezone
from typing import Mapping

@dataclass(frozen=True)
class FxConversionSnapshot:
    base_currency: str
    quote_currency: str
    rate: Decimal
    observed_at: str
    source: str
    snapshot_id: str
    quality_status: str="VALID"
    freshness_status: str="FRESH"

@dataclass(frozen=True)
class CurrencyExposureResult:
    status: str
    reason_codes: tuple[str,...]
    native_exposure: Mapping[str,Decimal]
    converted_account_exposure: Decimal|None
    account_currency: str
    used_fx_snapshot_ids: tuple[str,...]
    execution_authorized: bool=False

def _aware(v):
    if not isinstance(v,str):return None
    try:d=datetime.fromisoformat(v.replace("Z","+00:00"))
    except ValueError:return None
    if d.tzinfo is None:return None
    return d.astimezone(timezone.utc)

def _d(v):
    if isinstance(v,bool) or v is None:return None
    try:x=Decimal(str(v))
    except (InvalidOperation,TypeError,ValueError):return None
    return x if x.is_finite() else None

def convert_currency_exposure(native:Mapping[str,Decimal],account_currency:str,fx_snapshots:tuple[FxConversionSnapshot,...],decision_at:str,*,max_age_seconds:int=300)->CurrencyExposureResult:
    reasons=[];total=Decimal("0");ids=[]
    dt=_aware(decision_at)
    if not isinstance(account_currency,str) or not account_currency.strip():reasons.append("ACCOUNT_CURRENCY_REQUIRED")
    if dt is None:reasons.append("DECISION_TIMESTAMP_INVALID")
    if not isinstance(max_age_seconds,int) or isinstance(max_age_seconds,bool) or max_age_seconds<0:reasons.append("FX_MAX_AGE_POLICY_INVALID")
    if not isinstance(native,Mapping):reasons.append("NATIVE_EXPOSURE_MAP_INVALID")
    if reasons:return CurrencyExposureResult("BLOCKED",tuple(sorted(set(reasons))),{},None,account_currency or "",())
    normalized={}
    for c,v in native.items():
        if not isinstance(c,str) or not c.strip():reasons.append("EXPOSURE_CURRENCY_INVALID");continue
        d=_d(v)
        if d is None:reasons.append("NATIVE_EXPOSURE_VALUE_INVALID");continue
        normalized[c.upper()]=normalized.get(c.upper(),Decimal("0"))+d
    if reasons:return CurrencyExposureResult("BLOCKED",tuple(sorted(set(reasons))),normalized,None,account_currency,())
    acc=account_currency.upper()
    # Rates are expressed quote units per one base unit. Direct and inverse are accepted.
    lookup={}
    for fx in fx_snapshots:
        rate=_d(fx.rate);obs=_aware(fx.observed_at)
        if not fx.base_currency or not fx.quote_currency or not fx.source or not fx.snapshot_id or rate is None or rate<=0 or obs is None or dt is None:
            continue
        age=(dt-obs).total_seconds()
        if age<0 or age>max_age_seconds or fx.quality_status!="VALID" or fx.freshness_status!="FRESH":continue
        lookup[(fx.base_currency.upper(),fx.quote_currency.upper())]=(rate,fx.snapshot_id)
    for currency,value in normalized.items():
        if currency==acc:total+=value;continue
        direct=lookup.get((currency,acc));inverse=lookup.get((acc,currency))
        if direct:
            total+=value*direct[0];ids.append(direct[1])
        elif inverse:
            total+=value/inverse[0];ids.append(inverse[1])
        else:reasons.append("FX_CONVERSION_UNAVAILABLE_OR_STALE")
    status="PASS_FOR_RISK_REVIEW" if not reasons else "BLOCKED"
    return CurrencyExposureResult(status,tuple(sorted(set(reasons))),normalized,total if not reasons else None,acc,tuple(sorted(set(ids))))
