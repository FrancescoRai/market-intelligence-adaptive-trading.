from datetime import datetime, timezone, timedelta
import pytest
from src.market_intelligence.opportunity_monitor import monitor_opportunity

def test_monitor_current_valid_observation():
    result=monitor_opportunity(opportunity={"opportunity_id":"x","state":"DEVELOPING","direction":"BULLISH","invalidation_price":95},observation={"as_of":"2026-01-01T00:00:00Z","data_quality":"VALID"},as_of="2026-01-01T00:01:00Z",max_age_seconds=120,current_price=100)
    assert result["monitor_status"]=="MONITORING"
    assert result["execution_authorized"] is False

def test_monitor_stale_observation():
    result=monitor_opportunity(opportunity={"opportunity_id":"x","state":"REVIEWABLE"},observation={"as_of":"2026-01-01T00:00:00Z","data_quality":"VALID"},as_of="2026-01-01T00:10:00Z",max_age_seconds=30)
    assert result["monitor_status"]=="STALE"

def test_monitor_price_invalidation():
    result=monitor_opportunity(opportunity={"opportunity_id":"x","state":"DEVELOPING","direction":"BULLISH","invalidation_price":95},observation={"as_of":"2026-01-01T00:00:00Z","data_quality":"VALID"},as_of="2026-01-01T00:01:00Z",max_age_seconds=120,current_price=94)
    assert result["monitor_status"]=="INVALIDATED"

def test_monitor_rejects_future_observation():
    with pytest.raises(ValueError):
        monitor_opportunity(opportunity={"opportunity_id":"x"},observation={"as_of":"2026-01-02T00:00:00Z","data_quality":"VALID"},as_of="2026-01-01T00:00:00Z",max_age_seconds=60)

def test_monitor_fail_closed_quality():
    result=monitor_opportunity(opportunity={"opportunity_id":"x","state":"DEVELOPING"},observation={"as_of":"2026-01-01T00:00:00Z","data_quality":"UNKNOWN"},as_of="2026-01-01T00:01:00Z",max_age_seconds=120)
    assert result["monitor_status"]=="DATA_QUALITY_BLOCKED"

from src.market_intelligence.opportunity_monitor import monitor_opportunity_batch

def test_batch_monitor_isolates_errors_and_duplicate_ids():
    row={"opportunity":{"opportunity_id":"a","state":"DEVELOPING"},"observation":{"as_of":"2026-01-01T00:00:00Z","data_quality":"VALID"}}
    result=monitor_opportunity_batch(rows=[row,row,{"opportunity":{"opportunity_id":"b"},"observation":{"as_of":"bad"}}],as_of="2026-01-01T00:01:00Z",max_age_seconds=120)
    assert result["monitored_count"]==1
    assert result["error_count"]==2
    assert result["execution_authorized"] is False
