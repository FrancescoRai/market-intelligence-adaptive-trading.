import hashlib
import json
from datetime import datetime, timezone
import pytest
from market_intelligence.macro_source_refresh import (
    MacroSourceRefreshError, load_macro_refresh_state, macro_refresh_due, record_macro_refresh_attempt,
)

def test_macro_refresh_state_enforces_interval_and_integrity(tmp_path):
    now="2026-12-18T12:00:00Z"
    assert macro_refresh_due(tmp_path,as_of=now,interval_seconds=3600)==(True,None)
    state=record_macro_refresh_attempt(tmp_path,attempted_at=now,source_status={"bls":{"status":"SUCCESS"}})
    due,loaded=macro_refresh_due(tmp_path,as_of="2026-12-18T12:30:00Z",interval_seconds=3600)
    assert due is False and loaded==state
    assert macro_refresh_due(tmp_path,as_of="2026-12-18T13:00:00Z",interval_seconds=3600)[0] is True
    assert load_macro_refresh_state(tmp_path)["source_status"]["bls"]["status"]=="SUCCESS"
    state_path=tmp_path/"macro_source_refresh_state.json"
    payload=json.loads(state_path.read_text());payload["source_status"]["bls"]["status"]="FAILED"
    state_path.write_text(json.dumps(payload))
    with pytest.raises(MacroSourceRefreshError,match="integrity"):
        load_macro_refresh_state(tmp_path)

def test_macro_refresh_rejects_bad_interval_and_future_state(tmp_path):
    with pytest.raises(MacroSourceRefreshError,match="at least 300"):
        macro_refresh_due(tmp_path,as_of="2026-12-18T12:00:00Z",interval_seconds=299)
    record_macro_refresh_attempt(tmp_path,attempted_at="2026-12-18T13:00:00Z",source_status={"x":{"status":"SUCCESS"}})
    with pytest.raises(MacroSourceRefreshError,match="after current"):
        macro_refresh_due(tmp_path,as_of="2026-12-18T12:00:00Z",interval_seconds=300)
