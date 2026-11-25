import pytest
from market_intelligence.session_gap_classifier import classify_gaps, GapClassificationError

def gap(): return {"from":"2026-01-01T00:00:00Z","to":"2026-01-01T02:00:00Z","duration_seconds":7200}

def test_unknown_without_calendar():
    assert classify_gaps([gap()])[0]["calendar_classification"]=="UNKNOWN"

def test_closed_overlap_classified():
    result=classify_gaps([gap()],expected_closed_intervals=[("2026-01-01T00:30:00Z","2026-01-01T01:30:00Z")])
    assert result[0]["calendar_classification"]=="EXPECTED_CLOSED_OVERLAP"

def test_expected_open_timestamp_overrides():
    result=classify_gaps([gap()],expected_open_timestamps=["2026-01-01T01:00:00Z"])
    assert result[0]["calendar_classification"]=="UNEXPECTED_CANDIDATE"

def test_naive_calendar_rejected():
    with pytest.raises(GapClassificationError): classify_gaps([gap()],expected_open_timestamps=["2026-01-01T01:00:00"])
