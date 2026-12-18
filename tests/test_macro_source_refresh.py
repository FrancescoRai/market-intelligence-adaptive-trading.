import hashlib
import json
from datetime import datetime, timezone
import pytest
from market_intelligence.macro_source_refresh import (
    MacroSourceRefreshError, load_macro_refresh_state, macro_refresh_due, record_macro_refresh_attempt,
)

def test_macro_refresh_state_enforces_interval_profile_and_integrity(tmp_path):
    now="2026-12-18T12:00:00Z"
    profile={"lookback":5}
    assert macro_refresh_due(tmp_path,as_of=now,interval_seconds=3600,profile=profile)==(True,None)
    state=record_macro_refresh_attempt(tmp_path,attempted_at=now,
        source_status={"bls":{"status":"SUCCESS"}},status="COMPLETED",profile=profile)
    due,loaded=macro_refresh_due(tmp_path,as_of="2026-12-18T12:30:00Z",interval_seconds=3600,profile=profile)
    assert due is False and loaded==state
    assert macro_refresh_due(tmp_path,as_of="2026-12-18T13:00:00Z",interval_seconds=3600,profile=profile)[0] is True
    assert macro_refresh_due(tmp_path,as_of="2026-12-18T12:01:00Z",interval_seconds=3600,profile={"lookback":10})[0] is True
    assert load_macro_refresh_state(tmp_path)["source_status"]["bls"]["status"]=="SUCCESS"
    state_path=tmp_path/"macro_source_refresh_state.json"
    payload=json.loads(state_path.read_text());payload["source_status"]["bls"]["status"]="FAILED"
    state_path.write_text(json.dumps(payload))
    with pytest.raises(MacroSourceRefreshError,match="integrity"):
        load_macro_refresh_state(tmp_path)

def test_macro_refresh_rejects_bad_interval_and_future_state(tmp_path):
    with pytest.raises(MacroSourceRefreshError,match="at least 300"):
        macro_refresh_due(tmp_path,as_of="2026-12-18T12:00:00Z",interval_seconds=299)
    with pytest.raises(MacroSourceRefreshError,match="at least 300"):
        macro_refresh_due(tmp_path,as_of="2026-12-18T12:00:00Z",interval_seconds=float("nan"))
    record_macro_refresh_attempt(tmp_path,attempted_at="2026-12-18T13:00:00Z",source_status={"x":{"status":"SUCCESS"}})
    with pytest.raises(MacroSourceRefreshError,match="after current"):
        macro_refresh_due(tmp_path,as_of="2026-12-18T12:00:00Z",interval_seconds=300)

def test_partial_refresh_uses_short_retry_cooldown(tmp_path):
    record_macro_refresh_attempt(tmp_path,attempted_at="2026-12-18T12:00:00Z",
        source_status={"bls":{"status":"FAILED"}},status="PARTIAL",profile={"lookback":5})
    assert macro_refresh_due(tmp_path,as_of="2026-12-18T12:10:00Z",interval_seconds=86400,
        retry_seconds=900,profile={"lookback":5})[0] is False
    assert macro_refresh_due(tmp_path,as_of="2026-12-18T12:15:00Z",interval_seconds=86400,
        retry_seconds=900,profile={"lookback":5})[0] is True

def test_legacy_refresh_state_forces_profile_refresh(tmp_path):
    payload={"schema_version":"macro-source-refresh-state/0.1.0",
        "last_attempted_at":"2026-12-18T12:00:00Z",
        "source_status":{"bls":{"status":"SUCCESS"}},
        "execution_authorized":False,"order_submission_allowed":False,
        "live_trading_enabled":False}
    payload["state_hash"]=hashlib.sha256(json.dumps(payload,sort_keys=True,
        separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
    (tmp_path/"macro_source_refresh_state.json").write_text(json.dumps(payload))
    assert macro_refresh_due(tmp_path,as_of="2026-12-18T12:01:00Z",
        interval_seconds=86400,profile={"lookback":5})[0] is True
