"""Point-in-time correlation concentration contract and review (read-only)."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Mapping, Sequence
from .correlation_risk import assess_correlation_concentration, correlation_risk_to_dict

@dataclass(frozen=True)
class ReturnObservation:
    timestamp: str
    value: Decimal

@dataclass(frozen=True)
class CorrelationDataSnapshot:
    source: str
    source_api: str
    snapshot_id: str
    observed_at: str
    received_at: str
    quality_status: str
    freshness_status: str
    stop_risk_by_symbol: Mapping[str, Decimal]
    observations_by_symbol: Mapping[str, Sequence[ReturnObservation]]

@dataclass(frozen=True)
class CorrelationPolicy:
    threshold: Decimal = Decimal("0.80")
    min_observations: int = 30
    max_age_seconds: int = 3600
    fail_closed: bool = True

def _parse(value):
    if not isinstance(value,str): raise ValueError("timestamp must be string")
    dt=datetime.fromisoformat(value.replace("Z","+00:00"))
    if dt.tzinfo is None: raise ValueError("timestamp must be timezone-aware")
    return dt.astimezone(timezone.utc)

def review_point_in_time_correlation(snapshot: CorrelationDataSnapshot|None, policy: CorrelationPolicy, *, decision_at: str):
    reasons=[]
    try: decision=_parse(decision_at)
    except Exception: return {"status":"INSUFFICIENT_DATA","reason_codes":["DECISION_TIMESTAMP_INVALID"],"execution_authorized":False}
    if snapshot is None: return {"status":"INSUFFICIENT_DATA","reason_codes":["CORRELATION_SNAPSHOT_REQUIRED"],"execution_authorized":False}
    if snapshot.quality_status!="VALID": reasons.append("SNAPSHOT_QUALITY_NOT_VALID")
    if snapshot.freshness_status!="FRESH": reasons.append("SNAPSHOT_NOT_FRESH")
    for label,stamp in (("observed",snapshot.observed_at),("received",snapshot.received_at)):
        try:
            dt=_parse(stamp)
            if dt>decision: reasons.append(label.upper()+"_AFTER_DECISION")
            if label=="observed" and (decision-dt).total_seconds()>policy.max_age_seconds: reasons.append("SNAPSHOT_STALE_BY_POLICY")
        except Exception: reasons.append(label.upper()+"_TIMESTAMP_INVALID")
    if not snapshot.source or not snapshot.source_api or not snapshot.snapshot_id: reasons.append("PROVENANCE_REQUIRED")
    symbols=set(snapshot.stop_risk_by_symbol)
    if symbols != set(snapshot.observations_by_symbol): reasons.append("SYMBOL_SET_MISMATCH")
    aligned=None
    normalized={}
    for symbol, records in snapshot.observations_by_symbol.items():
        stamps=[]; vals=[]
        for record in records:
            try:
                dt=_parse(record.timestamp)
                if dt>decision: reasons.append("OBSERVATION_AFTER_DECISION"); continue
                stamps.append(dt); vals.append(record.value)
            except Exception: reasons.append("OBSERVATION_INVALID")
        if any(stamps[i]>=stamps[i+1] for i in range(len(stamps)-1)): reasons.append("OBSERVATIONS_NOT_STRICTLY_ORDERED")
        if aligned is None: aligned=stamps
        elif stamps!=aligned: reasons.append("OBSERVATION_TIMESTAMP_ALIGNMENT_MISMATCH")
        normalized[symbol]=vals
    if policy.max_age_seconds<1 or policy.min_observations<2: reasons.append("POLICY_INVALID")
    if aligned:
        try:
            if (decision-aligned[-1]).total_seconds()>policy.max_age_seconds: reasons.append("RETURN_WINDOW_STALE")
        except Exception: reasons.append("RETURN_WINDOW_AGE_INVALID")
    if reasons: return {"status":"INSUFFICIENT_DATA","reason_codes":sorted(set(reasons)),"snapshot_id":snapshot.snapshot_id,"execution_authorized":False}
    result=assess_correlation_concentration(snapshot.stop_risk_by_symbol,normalized,threshold=policy.threshold,min_observations=policy.min_observations)
    payload=correlation_risk_to_dict(result)
    payload.update({"snapshot_id":snapshot.snapshot_id,"source":snapshot.source,"source_api":snapshot.source_api,"observed_at":snapshot.observed_at,"received_at":snapshot.received_at,"decision_at":decision_at,"status":result.status,"execution_authorized":False})
    return payload
