from src.market_intelligence.indicator_evidence_contract import validate_indicator_evidence,validate_indicator_batch,KNOWN

def record(indicator=KNOWN[0]):
    return {"indicator_id":indicator,"symbol":"XAUUSD","timeframe":"M15","indicator_version":"export-1",
      "observed_at":"2026-11-27T10:00:00Z","available_at":"2026-11-27T10:00:00Z",
      "source_reference":"manual export fixture","source_hash":"abc123","bar_closed":True,"output":{"state":"trend-context"}}

def test_valid_evidence_never_has_execution_authority():
    r=validate_indicator_evidence(record(),cutoff="2026-11-27T10:01:00Z")
    assert r["status"]=="VALID_EVIDENCE"
    assert r["execution_enabled"] is False and r["decision_authority"] is False

def test_future_timestamp_and_open_bar_fail():
    x=record();x["available_at"]="2026-11-27T10:02:00Z";x["bar_closed"]=False
    r=validate_indicator_evidence(x,cutoff="2026-11-27T10:01:00Z")
    assert r["status"]=="INVALID"
    assert "AVAILABLE_AT_AFTER_CUTOFF" in r["issues"]
    assert "BAR_NOT_CONFIRMED_CLOSED" in r["issues"]

def test_batch_requires_all_three_sources():
    r=validate_indicator_batch([record()],cutoff="2026-11-27T10:01:00Z")
    assert r["status"]=="INCOMPLETE"
    assert set(r["missing_indicators"])==set(KNOWN[1:])

def test_invalid_record_blocks_batch():
    x=record();x["source_hash"]=""
    r=validate_indicator_batch([x],cutoff="2026-11-27T10:01:00Z")
    assert r["status"]=="BLOCKED" and r["invalid_record_count"]==1

def test_naive_timestamp_rejected():
    x=record();x["observed_at"]="2026-11-27T10:00:00"
    r=validate_indicator_evidence(x,cutoff="2026-11-27T10:01:00Z")
    assert r["status"]=="INVALID"
