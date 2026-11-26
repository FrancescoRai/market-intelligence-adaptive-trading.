from datetime import datetime,timezone,timedelta
from decimal import Decimal
from market_intelligence.correlation_snapshot_contract import ReturnObservation,CorrelationDataSnapshot,CorrelationPolicy,review_point_in_time_correlation

def _snap(n=40):
    stamps=[(datetime(2026,11,26,8,tzinfo=timezone.utc)+timedelta(minutes=i)).isoformat() for i in range(n)]
    a=[ReturnObservation(t,Decimal(i)) for i,t in enumerate(stamps)]
    b=[ReturnObservation(t,Decimal(i)*2) for i,t in enumerate(stamps)]
    return CorrelationDataSnapshot("feed","api","snap-1",stamps[-1],stamps[-1],"VALID","FRESH",{"A":Decimal(10),"B":Decimal(20)},{"A":a,"B":b})

def test_contract_aligned_valid_snapshot_flags_pair():
    s=_snap()
    r=review_point_in_time_correlation(s,CorrelationPolicy(),decision_at="2026-11-26T09:00:00Z")
    assert r["status"]=="REVIEW_REQUIRED" and r["execution_authorized"] is False

def test_future_snapshot_fails():
    s=_snap()
    r=review_point_in_time_correlation(s,CorrelationPolicy(),decision_at="2026-11-26T08:30:00Z")
    assert r["status"]=="INSUFFICIENT_DATA"
    assert "OBSERVATION_AFTER_DECISION" in r["reason_codes"]

def test_misaligned_timestamps_fail():
    s=_snap()
    b=list(s.observations_by_symbol["B"])
    b[-1]=ReturnObservation("2026-11-26T08:39:59+00:00",b[-1].value)
    s=CorrelationDataSnapshot(s.source,s.source_api,s.snapshot_id,s.observed_at,s.received_at,s.quality_status,s.freshness_status,s.stop_risk_by_symbol,{"A":s.observations_by_symbol["A"],"B":b})
    r=review_point_in_time_correlation(s,CorrelationPolicy(),decision_at="2026-11-26T09:00:00Z")
    assert "OBSERVATION_TIMESTAMP_ALIGNMENT_MISMATCH" in r["reason_codes"]

def test_partial_or_stale_snapshot_fail():
    s=_snap()
    s=CorrelationDataSnapshot(s.source,s.source_api,s.snapshot_id,s.observed_at,s.received_at,"PARTIAL","STALE",s.stop_risk_by_symbol,s.observations_by_symbol)
    r=review_point_in_time_correlation(s,CorrelationPolicy(),decision_at="2026-11-26T09:00:00Z")
    assert "SNAPSHOT_QUALITY_NOT_VALID" in r["reason_codes"]
    assert "SNAPSHOT_NOT_FRESH" in r["reason_codes"]

def test_old_return_window_fails_even_if_envelope_recent():
    s=_snap()
    r=review_point_in_time_correlation(s,CorrelationPolicy(max_age_seconds=30),decision_at="2026-11-26T09:00:00Z")
    assert "RETURN_WINDOW_STALE" in r["reason_codes"]
